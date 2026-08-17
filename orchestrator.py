"""
KERNEL v0.01 - Orchestrator
------------------------------
The orchestrator is the "boss": it talks to one or more agents.

Flow:
1. Asks an agent what it knows how to do (GET /capabilities)
2. Decides what task to request
3. Sends the task (POST /execute)
4. Receives the result

Run this AFTER the agent is already running in another terminal:
    python orchestrator.py
"""

import requests

AGENT_URL = "http://localhost:8001"


def get_capabilities(url: str) -> dict:
    resp = requests.get(f"{url}/capabilities")
    resp.raise_for_status()
    return resp.json()


def request_task(url: str, capability: str, parameters: dict) -> dict:
    resp = requests.post(
        f"{url}/execute",
        json={"capability": capability, "parameters": parameters}
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    print("=== 1. Asking the agent what it knows how to do ===")
    info = get_capabilities(AGENT_URL)
    print(f"Agent: {info['agent']}")
    for cap in info["capabilities"]:
        print(f"  - {cap['name']}: {cap['description']}")

    print("\n=== 2. Requesting a real task ===")
    result = request_task(
        AGENT_URL,
        capability="search_companies",
        parameters={"industry": "dental clinic", "location": "Texas"}
    )
    print("Result:", result)

    print("\n=== 3. Testing a capability that does NOT exist (to see the error) ===")
    error_result = request_task(AGENT_URL, capability="fly", parameters={})
    print("Result:", error_result)
