"""Optional ASGI middleware that logs MCP tool calls (name + arguments + timing).

Wraps the app returned by asgi_wrapper.create_app() without touching any tool
code. Fails open by design: any error while buffering/parsing/logging a
request is swallowed so the real request/response is never affected.
"""

import json
import time

from shared import database as db

MAX_ARGS_LEN = 4000
MAX_ERROR_LEN = 1000


def create_logging_middleware(base_app, service_prefix: str, service: str):
    async def app(scope, receive, send):
        if (
            scope["type"] != "http"
            or scope.get("method") != "POST"
            or scope.get("path") != service_prefix
        ):
            await base_app(scope, receive, send)
            return

        # Buffer the request body so we can inspect it, then replay it
        # unchanged to base_app.
        body_chunks = []
        try:
            more_body = True
            while more_body:
                message = await receive()
                body_chunks.append(message.get("body", b""))
                more_body = message.get("more_body", False)
        except Exception:
            await base_app(scope, receive, send)
            return

        body = b"".join(body_chunks)
        replayed = False

        async def replay_receive():
            nonlocal replayed
            if not replayed:
                replayed = True
                return {"type": "http.request", "body": body, "more_body": False}
            return {"type": "http.disconnect"}

        tool_name = None
        arguments = None
        try:
            payload = json.loads(body)
            if isinstance(payload, dict) and payload.get("method") == "tools/call":
                params = payload.get("params") or {}
                tool_name = params.get("name")
                arguments = json.dumps(params.get("arguments") or {})[:MAX_ARGS_LEN]
        except Exception:
            pass

        mcp_client_id = None
        user_email = None
        if tool_name:
            try:
                auth_header = ""
                for key, val in scope.get("headers", []):
                    if key == b"authorization":
                        auth_header = val.decode(errors="ignore")
                        break
                if auth_header.lower().startswith("bearer "):
                    row = db.get_mcp_token(auth_header[7:])
                    if row:
                        mcp_client_id = row.get("mcp_client_id")
                        user_email = row.get("user_email")
            except Exception:
                pass

        response_chunks = []

        async def capturing_send(message):
            try:
                if message["type"] == "http.response.body" and tool_name:
                    response_chunks.append(message.get("body", b""))
            except Exception:
                pass
            await send(message)

        start = time.monotonic()
        try:
            await base_app(scope, replay_receive, capturing_send)
        finally:
            if tool_name:
                duration_ms = int((time.monotonic() - start) * 1000)
                status = "ok"
                error_out = None
                try:
                    resp_json = json.loads(b"".join(response_chunks))
                    if isinstance(resp_json, dict):
                        if resp_json.get("error"):
                            status = "error"
                            error_out = json.dumps(resp_json["error"])[:MAX_ERROR_LEN]
                        result = resp_json.get("result")
                        if isinstance(result, dict) and result.get("isError"):
                            status = "error"
                except Exception:
                    pass
                try:
                    db.log_tool_call(
                        service=service,
                        mcp_client_id=mcp_client_id,
                        user_email=user_email,
                        tool_name=tool_name,
                        arguments=arguments,
                        status=status,
                        error=error_out,
                        duration_ms=duration_ms,
                    )
                except Exception:
                    pass

    return app
