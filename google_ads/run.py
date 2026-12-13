"""
Entry point for the public Google Ads MCP server.
Configures OAuth, ASGI wrapper, and launches uvicorn.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.config import BASE_URL
from shared.database import init_db
from shared.google_oauth_provider import GoogleOAuthProvider
from shared.callback_handler import handle_google_callback
from shared.optional import load
from shared import annotations, tool_design
from shared.tool_logging import create_logging_middleware
from shared.asgi_wrapper import create_app

# Optional add-ons of the hosted SaveYourClicks connectors; each is None when its
# file is absent (open-source copy), and the feature is then off.
help_tool = load("help")
ai_visibility = load("ai_visibility")
connect_page = load("connect_page")

# Initialize database
init_db()

SERVICE = "gads"
SERVICE_PREFIX = f"/mcp/{SERVICE}"
PORT = 8102

# Import the server module (triggers tool registration)
import google_ads.server as server  # noqa: E402

if help_tool:
    help_tool.apply_help(server.mcp, "Google Ads")
if ai_visibility:
    ai_visibility.install(server.mcp, "gads")   # no-op unless AI_VISIBILITY_ENABLED=1
tool_design.apply(server.mcp, SERVICE)   # consolidated tools, parameter docs, descriptions
annotations.apply(server.mcp, SERVICE)   # last: title + read/write hints on every tool

# Configure MCP with OAuth
from mcp.server.auth.settings import AuthSettings, ClientRegistrationOptions

server.mcp.settings.streamable_http_path = SERVICE_PREFIX
server.mcp.settings.json_response = True
server.mcp.settings.stateless_http = True
server.mcp.settings.transport_security.enable_dns_rebinding_protection = False

provider = GoogleOAuthProvider(SERVICE)
server.mcp._auth_server_provider = provider

# Create token verifier from provider
from mcp.server.auth.provider import ProviderTokenVerifier

server.mcp._token_verifier = ProviderTokenVerifier(provider)

server.mcp.settings.auth = AuthSettings(
    issuer_url=f"{BASE_URL}{SERVICE_PREFIX}",
    resource_server_url=f"{BASE_URL}{SERVICE_PREFIX}",
    client_registration_options=ClientRegistrationOptions(enabled=True),
)

# Add Google OAuth callback route
CALLBACK_URL = f"{BASE_URL}{SERVICE_PREFIX}/callback"


@server.mcp.custom_route("/callback", methods=["GET"])
async def google_callback(request):
    return await handle_google_callback(request, CALLBACK_URL)


# Optional "Connected" page form (2026-12-11): stores answers, then 303 to the client.
if connect_page:
    @server.mcp.custom_route("/connected", methods=["POST"])
    async def connected(request):
        return await connect_page.handle_connected(request)


if __name__ == "__main__":
    import uvicorn

    starlette_app = server.mcp.streamable_http_app()
    app = create_app(starlette_app, SERVICE_PREFIX)
    app = create_logging_middleware(app, SERVICE_PREFIX, SERVICE)

    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
