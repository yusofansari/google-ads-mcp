"""Shared configuration for all MCP public services."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "mcp.db"

# Google OAuth2 client credentials (your app's credentials)
GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "")
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "")

# Per-service OAuth clients (2026-12-11): the public Google Ads connector has its
# own Cloud project and client. A service without its own client (ga4, gsc, or
# gads before GADS_GOOGLE_CLIENT_* is set) uses the shared client above.
GADS_GOOGLE_CLIENT_ID = os.environ.get("GADS_GOOGLE_CLIENT_ID", "")
GADS_GOOGLE_CLIENT_SECRET = os.environ.get("GADS_GOOGLE_CLIENT_SECRET", "")
# Search Console with write access (2026-12-12): separate connector /mcp/gsc-full on
# its own Cloud project, so the read-only /mcp/gsc connector stays unchanged.
GSCFULL_GOOGLE_CLIENT_ID = os.environ.get("GSCFULL_GOOGLE_CLIENT_ID", "")
GSCFULL_GOOGLE_CLIENT_SECRET = os.environ.get("GSCFULL_GOOGLE_CLIENT_SECRET", "")
GOOGLE_CLIENTS = {
    "gads": (GADS_GOOGLE_CLIENT_ID, GADS_GOOGLE_CLIENT_SECRET),
    "gsc-full": (GSCFULL_GOOGLE_CLIENT_ID, GSCFULL_GOOGLE_CLIENT_SECRET),
}


def google_client(service):
    """(client_id, client_secret) for a service, falling back to the shared client."""
    cid, secret = GOOGLE_CLIENTS.get(service or "", ("", ""))
    if cid and secret:
        return cid, secret
    return GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET

# Google Ads developer token (app-level, not per-user)
GADS_DEVELOPER_TOKEN = os.environ.get("GADS_DEVELOPER_TOKEN", "")

# Base URL for the public MCP server
BASE_URL = os.environ.get("MCP_BASE_URL", "https://saveyourclicks.com")

# Name shown to users in a few tool texts (e.g. the read-only sitemap tools point
# to "the <brand> Search Console connector with write access") and in the
# User-Agent of the sitemap check. Self-hosters set their own.
BRAND_NAME = os.environ.get("MCP_BRAND_NAME", "SaveYourClicks")

# Non-sensitive scope used to resolve which Google account authorized us
# (see shared/callback_handler.py). Requires the "email" scope to be added
# under OAuth consent screen -> Data access in Google Cloud Console first.
EMAIL_SCOPE = "https://www.googleapis.com/auth/userinfo.email"

# Google OAuth scopes per service
GOOGLE_SCOPES = {
    "gads": ["https://www.googleapis.com/auth/adwords"],
    "ga4": [
        "https://www.googleapis.com/auth/analytics.readonly",
        EMAIL_SCOPE,
    ],
    "gsc": ["https://www.googleapis.com/auth/webmasters.readonly"],
    "gsc-full": ["https://www.googleapis.com/auth/webmasters"],
}

# Scopes asked for at the Google consent step only. GOOGLE_SCOPES is also sent
# when a Google token is refreshed (shared/user_creds.py), and Google refuses a
# refresh that asks for a scope the user never granted (invalid_scope). So the
# email scope for gsc lives here, not in GOOGLE_SCOPES: connections made before
# 2026-12-11 keep refreshing with webmasters.readonly alone, and new ones also
# grant the email so tool calls can be tied to a user.
GOOGLE_AUTH_SCOPES = {
    **GOOGLE_SCOPES,
    "gsc": GOOGLE_SCOPES["gsc"] + [EMAIL_SCOPE],
    # consent only, like gsc: Ads users carry an email; refresh stays adwords-only
    "gads": GOOGLE_SCOPES["gads"] + [EMAIL_SCOPE],
    "gsc-full": GOOGLE_SCOPES["gsc-full"] + [EMAIL_SCOPE],
}

GOOGLE_TOKEN_URI = "https://accounts.google.com/o/oauth2/token"
GOOGLE_AUTH_URI = "https://accounts.google.com/o/oauth2/auth"
