"""
Sovereign Orchestrator
-------------------------
Requests two things from the Personal Agent (port 8003):
  1. Contacts -> permission exists -> should succeed
  2. Health data -> permission does not exist for this agent -> should fail

A denial here isn't a bug - it's the Vault working exactly as
designed. A correct rejection is as valid a result as a success.

Needs the Personal Agent running first:
    uvicorn personal_agent:app --port 8003

Run this with:
    python sovereign_orchestrator.py
"""

import requests

PERSONAL_AGENT_URL = "http://localhost:8003"


def request_task(url: str, capability: str, parameters: dict) -> dict:
    resp = requests.post(
        f"{url}/execute",
        json={"capability": capability, "parameters": parameters}
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    print("=== Request 1: Contacts (Personal Agent DOES have permission) ===")
    result = request_task(PERSONAL_AGENT_URL, "get_contacts", {})
    if result["ok"]:
        print(f"[OK] Granted: {result['output']}")
    else:
        print(f"[X] Denied: {result['error']}")

    print("\n=== Request 2: Health data (Personal Agent does NOT have permission) ===")
    result = request_task(PERSONAL_AGENT_URL, "get_health_data", {})
    if result["ok"]:
        print(f"[OK] Granted: {result['output']}")
    else:
        print(f"[X] Denied: {result['error']}")

    print("\n(Check access_log.log to see these two requests logged)")
