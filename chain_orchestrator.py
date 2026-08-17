"""
KERNEL v0.01 - Chain Orchestrator (2 agents)
------------------------------------------------
This orchestrator coordinates TWO agents, one after the other:

  Research Agent (port 8001)
        |  returns a list of companies
        v
  Qualifier Agent (port 8002)
        |  returns only the good prospects
        v
   Final result

This is what really demonstrates "agent coordination": the
orchestrator doesn't know anything about how each agent works
internally - it just knows how to request tasks and pass results
from one to the other.

IMPORTANT: you need TWO agents running at the same time, in TWO
different terminals:
    Terminal 1: uvicorn research_agent:app --port 8001
    Terminal 2: uvicorn qualifier_agent:app --port 8002
And in a THIRD terminal, run this script:
    python chain_orchestrator.py
"""

import requests

RESEARCH_URL = "http://localhost:8001"
QUALIFIER_URL = "http://localhost:8002"


def request_task(url: str, capability: str, parameters: dict) -> dict:
    resp = requests.post(
        f"{url}/execute",
        json={"capability": capability, "parameters": parameters}
    )
    resp.raise_for_status()
    return resp.json()


if __name__ == "__main__":
    print("=== STEP 1: Ask the Research Agent to find companies ===")
    search_result = request_task(
        RESEARCH_URL,
        capability="search_companies",
        parameters={"industry": "dental clinic", "location": "Texas"}
    )
    companies_found = search_result["output"]
    print(f"Found: {len(companies_found)} companies")
    for c in companies_found:
        print(f"  - {c['name']} ({c['city']})")

    print("\n=== STEP 2: Pass that list to the Qualifier Agent ===")
    qualify_result = request_task(
        QUALIFIER_URL,
        capability="qualify_companies",
        parameters={"companies": companies_found}
    )
    output = qualify_result["output"]
    print(f"Received: {output['total_received']}, qualified: {output['total_qualified']}")

    print("\n=== FINAL RESULT: Prospects worth pursuing ===")
    if output["prospects"]:
        for p in output["prospects"]:
            print(f"  [OK] {p['name']} - score: {p['score']}")
    else:
        print("  (No company qualified this time - run the script again, the score is random)")
