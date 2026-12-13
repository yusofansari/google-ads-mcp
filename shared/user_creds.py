"""Per-request user credential helpers.

Tool handlers call these to get the current user's Google credentials.
"""

import os

from google.oauth2.credentials import Credentials

from mcp.server.auth.middleware.auth_context import get_access_token

from shared.config import GOOGLE_TOKEN_URI, google_client
from shared.database import get_google_creds_by_mcp_token


def get_current_google_refresh_token() -> str:
    """Get the current user's Google refresh token from the MCP access token."""
    return _current_creds()["refresh_token"]


def _current_creds() -> dict:
    """refresh_token, user_email and service of the current MCP access token."""
    access_token = get_access_token()
    if not access_token:
        local = _local_creds()
        if local:
            return local
        if os.environ.get("MCP_TRANSPORT") == "stdio":
            raise PermissionError(
                "Local (stdio) mode has no Google account yet: set GOOGLE_CLIENT_ID, "
                "GOOGLE_CLIENT_SECRET and GOOGLE_REFRESH_TOKEN (see the README), "
                "or use the free hosted connector instead."
            )
        raise PermissionError(
            "Not authenticated. Please reconnect the MCP server to authorize."
        )
    creds = get_google_creds_by_mcp_token(access_token.token)
    if not creds or not creds.get("refresh_token"):
        raise PermissionError(
            "No Google credentials found. Please re-authorize the MCP server."
        )
    return creds


def _local_creds() -> dict | None:
    """Local (stdio) mode: one Google account from the environment, no MCP OAuth.
    GOOGLE_REFRESH_TOKEN must belong to the OAuth client in GOOGLE_CLIENT_ID/SECRET."""
    token = os.environ.get("GOOGLE_REFRESH_TOKEN", "").strip()
    if not token:
        return None
    return {"refresh_token": token, "service": "", "user_email": None}


def get_current_google_credentials(scopes: list[str] | None = None) -> Credentials:
    """Build a google.oauth2.credentials.Credentials for the current user."""
    creds = _current_creds()
    client_id, client_secret = google_client(creds.get("service"))
    return Credentials(
        token=None,
        refresh_token=creds["refresh_token"],
        client_id=client_id,
        client_secret=client_secret,
        token_uri=GOOGLE_TOKEN_URI,
        scopes=scopes,
    )
