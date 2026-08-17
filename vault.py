"""
SOVEREIGN VAULT
-----------------
The "gatekeeper" that sits between any agent and personal data.

Golden rule: NO data leaves the vault without passing through here.
And EVERY attempt (granted or denied) gets written to a log the
data owner can read at any time.

Access now goes through FOUR checks, in order:
  0. Kill switch    - has this agent been emergency-blocked?
  1. Identity       - is the token correct for this agent name?
  2. Permission     - is this a permanent OR a still-valid temporary grant?
  3. Pattern watch  - after any failure, has this agent racked up too
                       many failures recently? If so, auto-block it.

This mirrors a real security principle: a valid identity does not
automatically mean safe behavior. Identity, authorization, and
behavior over time are three separate things the Vault checks
separately - not one single "is this okay?" decision.
"""

import json
import re
from pathlib import Path
from datetime import datetime, timedelta

FOLDER = Path(__file__).parent
VAULT_DATA = FOLDER / "vault_data.json"
PERMISSIONS = FOLDER / "permissions.json"
IDENTITIES = FOLDER / "identities.json"
BLOCKED_AGENTS = FOLDER / "blocked_agents.json"
TEMP_GRANTS = FOLDER / "temporary_grants.json"
LOG = FOLDER / "access_log.log"

# --- Achievement 5 settings: pattern detection ---
FAILURE_THRESHOLD = 3        # this many failures...
FAILURE_WINDOW_SECONDS = 60  # ...within this many seconds -> auto-block

LOG_LINE_PATTERN = re.compile(
    r"\[(?P<timestamp>[^\]]+)\] Agent '(?P<agent>[^']+)' requested '(?P<field>[^']+)' -> (?P<result>.+)"
)


def _load_json(path: Path, default):
    if not path.exists():
        return default
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def _write_log(agent: str, field: str, result: str):
    """Every access attempt, granted or denied, gets written here. No exceptions."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] Agent '{agent}' requested '{field}' -> {result}\n"
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(line)


def _is_blocked(agent_name: str) -> bool:
    """
    Checks the emergency block list. This is the kill switch: if an
    agent is on this list, nothing else matters - not a valid token,
    not a valid permission. Blocked is blocked.
    """
    blocked = _load_json(BLOCKED_AGENTS, [])
    return agent_name in blocked


def _verify_identity(agent_name: str, token: str) -> bool:
    """
    Checks that the token matches the one on record for this agent name.
    An unknown agent name, or a wrong token, both fail here - before
    we even look at what permissions might exist.
    """
    identities = _load_json(IDENTITIES, {})
    real_token = identities.get(agent_name)
    return real_token is not None and real_token == token


def _has_temporary_access(agent_name: str, field: str) -> bool:
    """
    Checks for a time-limited grant (Achievement 6). A temporary grant
    that has already expired counts as if it never existed - nobody
    has to remember to revoke it by hand.
    """
    grants = _load_json(TEMP_GRANTS, {})
    expires_str = grants.get(agent_name, {}).get(field)
    if not expires_str:
        return False
    expires_at = datetime.strptime(expires_str, "%Y-%m-%d %H:%M:%S")
    return datetime.now() < expires_at


def _recent_failures(agent_name: str) -> int:
    """
    Counts how many non-granted attempts this agent has racked up in
    the last FAILURE_WINDOW_SECONDS, by reading the log. This is what
    lets the Vault notice a PATTERN, instead of judging every request
    in isolation with no memory of what came before it.
    """
    if not LOG.exists():
        return 0
    cutoff = datetime.now() - timedelta(seconds=FAILURE_WINDOW_SECONDS)
    count = 0
    with open(LOG, "r", encoding="utf-8") as f:
        for line in f:
            match = LOG_LINE_PATTERN.match(line.strip())
            if not match:
                continue
            data = match.groupdict()
            if data["agent"] != agent_name:
                continue
            if data["result"].startswith("GRANTED") or data["result"].startswith("AUTO-BLOCKED"):
                continue
            try:
                ts = datetime.strptime(data["timestamp"], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            if ts >= cutoff:
                count += 1
    return count


def _auto_block_if_suspicious(agent_name: str):
    """
    If an agent just crossed the failure threshold, block it
    automatically - the same kill switch a human would use, but
    triggered by the Vault noticing a pattern on its own.
    """
    failures = _recent_failures(agent_name)
    if failures < FAILURE_THRESHOLD:
        return
    blocked = _load_json(BLOCKED_AGENTS, [])
    if agent_name in blocked:
        return
    blocked.append(agent_name)
    with open(BLOCKED_AGENTS, "w", encoding="utf-8") as f:
        json.dump(blocked, f, indent=2)
    _write_log(
        agent_name, "*",
        f"AUTO-BLOCKED (suspicious pattern: {failures} failed attempts in {FAILURE_WINDOW_SECONDS}s)"
    )


def request_access(agent_name: str, field: str, token: str):
    """
    An agent calls this to request a field of data. It never reads
    vault_data.json directly - it always goes through here.

    Returns the data ONLY if every gate passes. Otherwise returns
    None, and the reason is written to the log either way.
    """
    if _is_blocked(agent_name):
        _write_log(agent_name, field, "BLOCKED (kill switch active)")
        return None

    if not _verify_identity(agent_name, token):
        _write_log(agent_name, field, "IDENTITY REJECTED (unknown agent or invalid token)")
        _auto_block_if_suspicious(agent_name)
        return None

    permissions = _load_json(PERMISSIONS, {})
    allowed_fields = permissions.get(agent_name, {}).get("can_access", [])
    has_permanent_access = field in allowed_fields
    has_temp_access = _has_temporary_access(agent_name, field)

    if not has_permanent_access and not has_temp_access:
        _write_log(agent_name, field, "DENIED (no permission)")
        _auto_block_if_suspicious(agent_name)
        return None

    vault = _load_json(VAULT_DATA, {})
    data = vault.get(field)
    result_label = "GRANTED" if has_permanent_access else "GRANTED (temporary access)"
    _write_log(agent_name, field, result_label)
    return data


def read_log() -> str:
    """Returns the full access history, for the data owner to review."""
    if not LOG.exists():
        return "(No access attempts logged yet)"
    with open(LOG, "r", encoding="utf-8") as f:
        return f.read()
