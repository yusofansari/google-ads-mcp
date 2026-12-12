"""Checks the MCP tool annotations of every connector (2026-12-12).

Run from the project folder:   python tests/test_annotations.py [--env .env]

Each connector is imported in its own process (gsc and gsc_full share
gsc/server.py), with a throw-away database, and its registered tools are
checked:
  - every tool has a title (tool and annotations) and readOnlyHint/destructiveHint
  - exactly the tools in shared/annotations.WRITE_TOOLS are write tools, and
    no write tool is marked read-only
  - the explicit write list agrees with the naming/confirm_token rules
  - tool names are at most 64 characters ([A-Za-z0-9_-])
  - every title comes from the curated TITLES table and is unique per connector
  - no catch-all tool that takes a method/operation/action parameter
Exit code 0 = all passed.
"""

import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# entry module -> service key used in shared/annotations.py
CONNECTORS = {
    "gsc.run": "gsc",
    "gsc_full.run": "gsc-full",
    "ga4.run": "ga4",
    "google_ads.run": "gads",
}

CHILD = r"""
import asyncio, importlib, json, os, sys, tempfile
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import shared.config as cfg
cfg.DB_PATH = os.path.join(tempfile.mkdtemp(), "test.db")
import shared.database as db
db.DB_PATH = cfg.DB_PATH
try:
    importlib.import_module(MODULE)
except ModuleNotFoundError as e:
    if e.name != MODULE.split(".")[0]:
        raise
    print(json.dumps({"skip": "connector not in this copy"}))  # e.g. the GA4-only repo
    sys.exit(0)
run = sys.modules[MODULE]
from shared import annotations as A
mcp = run.server.mcp
listed = asyncio.run(mcp.list_tools())
reg = {t.name: t for t in mcp._tool_manager.list_tools()}
out = []
for t in listed:
    a = t.annotations
    out.append({
        "name": t.name,
        "title": t.title,
        "ann": a.model_dump(exclude_none=True) if a else None,
        "params": sorted((t.inputSchema or {}).get("properties", {})),
        "rule_write": A.looks_like_write(SERVICE, reg[t.name]),
        "curated_title": (t.name in A.TITLES or t.name in A.TITLE_OVERRIDES.get(SERVICE, {})),
    })
print(json.dumps({"tools": out, "write_list": sorted(A.WRITE_TOOLS.get(SERVICE, ()))}))
"""


def load_env(path):
    env = dict(os.environ)
    if path and os.path.exists(path):
        for line in open(path):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                env.setdefault(k.strip(), v.strip())
    return env


def check(module, service, env):
    code = f"ROOT={ROOT!r}\nMODULE={module!r}\nSERVICE={service!r}\n" + CHILD
    p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True,
                       env=env, cwd=ROOT, timeout=180)
    if p.returncode != 0:
        return [f"{service}: import failed:\n{p.stderr[-2000:]}"], None
    data = json.loads(p.stdout.strip().splitlines()[-1])
    if "skip" in data:
        return [], {"skipped": data["skip"]}
    errors = []
    tools = data["tools"]
    write_list = set(data["write_list"])
    names = {t["name"] for t in tools}
    titles = {}
    counts = {"total": len(tools), "read": 0, "write": 0}
    for t in tools:
        n, a = t["name"], t["ann"] or {}
        if not (0 < len(n) <= 64) or not all(c.isalnum() or c in "_-" for c in n):
            errors.append(f"{service}/{n}: bad tool name (length {len(n)})")
        if not t["title"] or not a.get("title") or t["title"] != a.get("title"):
            errors.append(f"{service}/{n}: missing or inconsistent title")
        if not t["curated_title"]:
            errors.append(f"{service}/{n}: title not in shared/annotations.TITLES")
        if a.get("readOnlyHint") is None and a.get("destructiveHint") is None:
            errors.append(f"{service}/{n}: no readOnlyHint/destructiveHint")
        if bool(a.get("readOnlyHint")) == bool(a.get("destructiveHint")):
            errors.append(f"{service}/{n}: readOnlyHint and destructiveHint must differ")
        if a.get("openWorldHint") is None:
            errors.append(f"{service}/{n}: no openWorldHint")
        is_write = bool(a.get("destructiveHint"))
        counts["write" if is_write else "read"] += 1
        if n in write_list and (a.get("readOnlyHint") or not is_write):
            errors.append(f"{service}/{n}: WRITE tool marked read-only")
        if t["rule_write"] and n not in write_list:
            errors.append(f"{service}/{n}: looks like a write tool but is not in WRITE_TOOLS")
        if n not in write_list and t["rule_write"] is False and is_write:
            errors.append(f"{service}/{n}: marked as write but not in WRITE_TOOLS")
        if n in write_list and not t["rule_write"]:
            errors.append(f"{service}/{n}: in WRITE_TOOLS but the naming/confirm_token rules disagree")
        if set(t["params"]) & {"method", "operation", "action", "http_method"}:
            errors.append(f"{service}/{n}: catch-all parameter {t['params']}")
        if a.get("title") in titles:
            errors.append(f"{service}/{n}: title {a.get('title')!r} also used by {titles[a.get('title')]}")
        titles[a.get("title")] = n
    missing = write_list - names
    if missing:
        errors.append(f"{service}: WRITE_TOOLS lists tools that are not registered: {sorted(missing)}")
    counts["tools"] = tools
    return errors, counts


def main():
    env_path = None
    if "--env" in sys.argv:
        env_path = sys.argv[sys.argv.index("--env") + 1]
    env = load_env(env_path)
    all_errors, summary = [], {}
    for module, service in CONNECTORS.items():
        errors, counts = check(module, service, env)
        all_errors += errors
        if counts and "skipped" in counts:
            print(f"{service:9s} skipped ({counts['skipped']})")
            continue
        if counts:
            summary[service] = {k: counts[k] for k in ("total", "read", "write")}
            print(f"{service:9s} total {counts['total']:3d}  read {counts['read']:3d}  "
                  f"write {counts['write']:3d}")
    if "--json" in sys.argv:
        print(json.dumps(summary))
    for e in all_errors:
        print("FAIL", e)
    print("PASS" if not all_errors else f"{len(all_errors)} problem(s)")
    return 0 if not all_errors else 1


if __name__ == "__main__":
    sys.exit(main())
