"""
KILL SWITCH - Achievement 2
-------------------------------
A simple emergency control: instantly block or unblock an agent's
access to the Vault, without touching any other file by hand.

Usage:
    python kill_switch.py block <agent_name>
    python kill_switch.py unblock <agent_name>
    python kill_switch.py status
"""

import json
import sys
from pathlib import Path

FOLDER = Path(__file__).parent
BLOCKED_AGENTS = FOLDER / "blocked_agents.json"


def _load_blocked() -> list:
    if not BLOCKED_AGENTS.exists():
        return []
    with open(BLOCKED_AGENTS, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_blocked(blocked: list):
    with open(BLOCKED_AGENTS, "w", encoding="utf-8") as f:
        json.dump(blocked, f, indent=2)


def block(agent_name: str):
    blocked = _load_blocked()
    if agent_name in blocked:
        print(f"'{agent_name}' is already blocked.")
        return
    blocked.append(agent_name)
    _save_blocked(blocked)
    print(f"[BLOCKED] '{agent_name}' can no longer access the Vault, effective immediately.")


def unblock(agent_name: str):
    blocked = _load_blocked()
    if agent_name not in blocked:
        print(f"'{agent_name}' was not blocked.")
        return
    blocked.remove(agent_name)
    _save_blocked(blocked)
    print(f"[UNBLOCKED] '{agent_name}' can access the Vault again (subject to its normal permissions).")


def status():
    blocked = _load_blocked()
    if not blocked:
        print("No agents are currently blocked.")
    else:
        print("Currently blocked agents:")
        for agent in blocked:
            print(f"  - {agent}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python kill_switch.py [block <agent> | unblock <agent> | status]")
        sys.exit(1)

    command = sys.argv[1]

    if command == "block" and len(sys.argv) == 3:
        block(sys.argv[2])
    elif command == "unblock" and len(sys.argv) == 3:
        unblock(sys.argv[2])
    elif command == "status":
        status()
    else:
        print("Usage: python kill_switch.py [block <agent> | unblock <agent> | status]")
