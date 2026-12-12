"""Optional add-on modules (2026-12-12).

The hosted SaveYourClicks connectors add a few features that are not part of the
open-source core: the professional-help tool (shared/help.py), the AI visibility
check (shared/ai_visibility.py), the reconnect line (shared/reconnect_nudge.py),
the opt-in emails (shared/emails.py) and the optional "Connected" page after the
Google sign-in (shared/connect_page.py).

Each entry point loads them with load(): when the module file is not there, the
feature is simply off and the core server runs as before. Modules that also have
a flag in .env (AI_VISIBILITY_ENABLED, RECONNECT_NUDGE_ENABLED) stay off until
the flag is set.
"""

import importlib


def load(name: str):
    """Return the module shared.<name>, or None when that file does not exist.

    Only a missing add-on is treated as "feature off"; any other import error
    (a broken add-on or a missing dependency) is raised as usual."""
    full = f"shared.{name}"
    try:
        return importlib.import_module(full)
    except ModuleNotFoundError as e:
        if e.name == full:
            return None
        raise
