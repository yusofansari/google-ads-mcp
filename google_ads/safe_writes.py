"""Two-step guard for the public Google Ads write tools (2026-12-12).

Every write tool runs in two calls:
  1. Without confirm_token: reads the current state from Google, checks the
     limits, asks Google to validate the change (validate_only, nothing is
     changed) and returns a preview plus a one-time confirm_token.
  2. With that confirm_token and the same arguments, after the user said yes:
     re-reads the state, refuses if anything changed since the preview,
     then makes the change once.

Every preview and change is kept in ads_changes (before/after, result, undo).
"""

import json
import secrets
import time

from google.ads.googleads.errors import GoogleAdsException
from mcp.server.auth.middleware.auth_context import get_access_token
from mcp.types import ToolAnnotations

from shared import database as db

CONFIRM_TTL_SECONDS = 600       # a preview's confirm_token lives 10 minutes
MAX_CHANGES_PER_DAY = 25        # executed changes per connection per 24 h
MAX_RAISE = 2.0                 # a budget/bid may at most double per change
MIN_LOWER = 0.5                 # ... and at most halve per change

WRITE_ANNOTATIONS = ToolAnnotations(
    readOnlyHint=False,
    destructiveHint=True,
    idempotentHint=False,
    openWorldHint=True,
)

WRITE_DOC = (
    "WRITE TOOL: changes the user's live Google Ads account. Works in two steps. "
    "Step 1: call it WITHOUT confirm_token; nothing is changed, you get a preview "
    "and a confirm_token. Show the preview to the user in plain words and ask for "
    "an explicit yes. Step 2: only after the user clearly approves, call it again "
    "with exactly the same arguments plus confirm_token. Never confirm on the "
    "user's behalf, never confirm in the same turn as the preview, and never "
    "reuse a token. customer_id is required."
)


class Refuse(Exception):
    """A change we will not make; the message is shown to the assistant."""


def clean_customer_id(customer_id: str) -> str:
    cid = (customer_id or "").replace("-", "").strip()
    if not (cid.isdigit() and len(cid) == 10):
        raise Refuse(
            "customer_id is required (10 digits, e.g. 123-456-7890). "
            "Use get_accessible_customers to find it."
        )
    return cid


def clean_id(name: str, value) -> str:
    v = str(value or "").strip()
    if not v.isdigit():
        raise Refuse(f"{name} must be a numeric ID.")
    return v


def money(micros: int) -> float:
    return round((micros or 0) / 1_000_000, 2)


def to_micros(amount: float) -> int:
    """Account-currency amount → micros, rounded to 0.01 (Google's usual unit)."""
    try:
        amount = float(amount)
    except (TypeError, ValueError):
        raise Refuse("The amount must be a number.")
    if amount <= 0:
        raise Refuse("The amount must be greater than 0.")
    return int(round(amount * 100)) * 10_000


def check_ratio(label: str, old_micros: int, new_micros: int, currency: str):
    if not old_micros:
        raise Refuse(f"The current {label} is unknown or 0, so the change cannot be checked. "
                     "Please make it in the Google Ads interface.")
    ratio = new_micros / old_micros
    if ratio > MAX_RAISE or ratio < MIN_LOWER:
        lo, hi = money(int(old_micros * MIN_LOWER)), money(int(old_micros * MAX_RAISE))
        raise Refuse(
            f"Safety limit: one change may move the {label} between half and double the "
            f"current value ({money(old_micros)} {currency}), i.e. {lo}–{hi} {currency}. "
            f"Requested {money(new_micros)} {currency}. Ask the user to confirm the amount "
            "(amounts are in the account's own currency, not USD); bigger changes can be "
            "made in steps or in the Google Ads interface."
        )


def google_error(e: GoogleAdsException) -> str:
    try:
        msgs = [err.message for err in e.failure.errors]
    except Exception:
        msgs = [str(e)]
    return "; ".join(m for m in msgs if m) + f" (request_id {getattr(e, 'request_id', '')})"


def _owner():
    at = get_access_token()
    if not at:
        raise PermissionError("Not authenticated. Please reconnect the MCP server to authorize.")
    row = db.get_mcp_token(at.token) or {}
    return row.get("mcp_client_id") or "", row.get("user_email") or ""


def _changes_last_day(client_id: str) -> int:
    with db.db() as conn:
        return conn.execute(
            "SELECT COUNT(*) FROM ads_changes WHERE mcp_client_id = ? AND status = 'done' "
            "AND executed_at >= ?",
            (client_id, time.time() - 86400),
        ).fetchone()[0]


def _set_status(row_id: int, status: str, **cols):
    fields = ", ".join(["status = ?"] + [f"{k} = ?" for k in cols])
    with db.db() as conn:
        conn.execute(f"UPDATE ads_changes SET {fields} WHERE id = ?",
                     (status, *cols.values(), row_id))


def _claim(row_id: int) -> bool:
    """pending → executing, exactly once."""
    with db.db() as conn:
        cur = conn.execute(
            "UPDATE ads_changes SET status = 'executing' WHERE id = ? AND status = 'pending'",
            (row_id,),
        )
        return cur.rowcount == 1


def _not_executed(reason: str) -> dict:
    return {
        "status": "not_executed",
        "reason": reason,
        "next_step": "Nothing was changed. Call the tool again without confirm_token for a "
                     "fresh preview, show it to the user and ask again.",
    }


def run_guarded(tool: str, args: dict, customer_id: str, confirm_token: str,
                plan_fn, client_factory) -> dict:
    """plan_fn(client, cid) → dict with keys:
    summary, before, after, warnings, fingerprint, execute(validate_only) → dict, undo,
    and optionally noop=True when the account is already in the requested state."""
    try:
        cid = clean_customer_id(customer_id)
        client_id, email = _owner()
        args_json = json.dumps({**args, "customer_id": cid}, sort_keys=True, default=str)
        token = (confirm_token or "").strip()

        row = None
        if token:
            with db.db() as conn:
                r = conn.execute("SELECT * FROM ads_changes WHERE confirm_token = ?",
                                 (token,)).fetchone()
            row = dict(r) if r else None
            if not row or row["mcp_client_id"] != client_id:
                return _not_executed("Unknown confirm_token.")
            if row["status"] != "pending":
                return _not_executed(f"This confirm_token was already used ({row['status']}).")
            if row["tool_name"] != tool or row["arguments"] != args_json:
                return _not_executed("The arguments differ from the preview this token belongs to.")
            if row["expires_at"] < time.time():
                _set_status(row["id"], "expired")
                return _not_executed("The confirm_token expired (10 minutes).")

        if _changes_last_day(client_id) >= MAX_CHANGES_PER_DAY:
            raise Refuse(f"Safety limit: at most {MAX_CHANGES_PER_DAY} changes per connection "
                         "in 24 hours. Please continue in the Google Ads interface.")

        client = client_factory(cid)   # cid → login through its manager if needed
        plan = plan_fn(client, cid)

        if plan.get("noop"):
            if row:
                _set_status(row["id"], "stale", error="already in the requested state")
            return {"status": "no_change_needed", "summary": plan["summary"],
                    "current": plan.get("before")}

        fingerprint = json.dumps(plan["fingerprint"], sort_keys=True, default=str)

        if not row:
            plan["execute"](True)           # Google validates; nothing changes
            new_token = secrets.token_urlsafe(18)
            with db.db() as conn:
                conn.execute(
                    """INSERT INTO ads_changes
                       (confirm_token, mcp_client_id, user_email, customer_id, tool_name,
                        arguments, before_json, after_json, fingerprint, status, expires_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)""",
                    (new_token, client_id, email, cid, tool, args_json,
                     json.dumps(plan["before"], default=str),
                     json.dumps(plan["after"], default=str),
                     fingerprint, time.time() + CONFIRM_TTL_SECONDS),
                )
            return {
                "status": "confirmation_required",
                "nothing_changed_yet": True,
                "summary": plan["summary"],
                "before": plan["before"],
                "after": plan["after"],
                "warnings": plan.get("warnings", []),
                "validated_by_google": True,
                "confirm_token": new_token,
                "expires_in_seconds": CONFIRM_TTL_SECONDS,
                "instructions": "Show the summary, before/after and warnings to the user and ask "
                                "for an explicit yes. Only after they approve, call this tool again "
                                "with the same arguments and this confirm_token.",
            }

        if fingerprint != row["fingerprint"]:
            _set_status(row["id"], "stale", error="state changed since preview")
            return _not_executed("The account changed since the preview (someone else edited it).")
        if not _claim(row["id"]):
            return _not_executed("This confirm_token was already used.")

        try:
            result = plan["execute"](False)
        except GoogleAdsException as e:
            _set_status(row["id"], "failed", error=google_error(e)[:1000], executed_at=time.time())
            return {"status": "error", "nothing_changed": True, "error": google_error(e)}

        undo = plan.get("undo")
        if callable(undo):
            undo = undo(result)
        _set_status(row["id"], "done", executed_at=time.time(),
                    result_json=json.dumps({"result": result, "undo": undo}, default=str))
        return {
            "status": "done",
            "summary": plan["summary"],
            "before": plan["before"],
            "after": plan["after"],
            "result": result,
            "undo": undo,
        }

    except Refuse as e:
        return {"status": "refused", "nothing_changed": True, "reason": str(e)}
    except GoogleAdsException as e:
        return {"status": "error", "nothing_changed": True, "error": google_error(e)}


# ─── Google Ads helpers used by the plans ────────────────────────────────────

def first_row(client, cid: str, gaql: str):
    for row in client.get_service("GoogleAdsService").search(customer_id=cid, query=gaql):
        return row
    return None


def all_rows(client, cid: str, gaql: str):
    return list(client.get_service("GoogleAdsService").search(customer_id=cid, query=gaql))


def mutate(client, cid: str, service: str, method: str, request_type: str, op,
           validate_only: bool) -> list:
    req = client.get_type(request_type)
    req.customer_id = cid
    req.operations.append(op)
    req.validate_only = validate_only
    resp = getattr(client.get_service(service), method)(request=req)
    return [r.resource_name for r in resp.results]
