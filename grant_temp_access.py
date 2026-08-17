"""
TEMPORARY ACCESS - Achievement 6
------------------------------------
Grants an agent access to a specific field for a limited time only,
instead of forever. Once the time runs out, the grant stops working
on its own - nobody has to remember to revoke it by hand.

This is the principle of least privilege applied to time, not just
to data: access should exist only as long as it's actually needed.

Usage:
    python grant_temp_access.py <agent_name> <field> <minutes>

Example:
    python grant_temp_access.py personal_agent health 10
"""

import json
import sys
from pathlib import Path
from datetime import datetime, timedelta

FOLDER = Path(__file__).parent
TEMP_GRANTS = FOLDER / "temporary_grants.json"


def _load() -> dict:
    if not TEMP_GRANTS.exists():
        return {}
    with open(TEMP_GRANTS, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(grants: dict):
    with open(TEMP_GRANTS, "w", encoding="utf-8") as f:
        json.dump(grants, f, indent=2)


def grant(agent_name: str, field: str, minutes: float):
    grants = _load()
    expires_at = (datetime.now() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M:%S")
    grants.setdefault(agent_name, {})[field] = expires_at
    _save(grants)
    print(f"[GRANTED] '{agent_name}' can access '{field}' until {expires_at} ({minutes} minute(s) from now).")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print("Usage: python grant_temp_access.py <agent_name> <field> <minutes>")
        sys.exit(1)
    grant(sys.argv[1], sys.argv[2], float(sys.argv[3]))
