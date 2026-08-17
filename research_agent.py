"""
KERNEL v0.01 - Research Agent
--------------------------------
This is an "agent": a minimal server that exposes two things:

1. GET /capabilities  -> tells anyone "here's what I know how to do"
2. POST /execute       -> receives a task and runs it

The core idea of the protocol is simple:
- An agent publishes its capabilities in a standard format (JSON)
- Any other agent/orchestrator can read that list and request a task
- The agent always responds using the same result format

Run this with:
    pip install fastapi uvicorn
    uvicorn research_agent:app --port 8001 --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any

app = FastAPI(title="Research Agent")

CAPABILITIES = [
    {
        "name": "search_companies",
        "description": "Searches for companies in a given industry/location",
        "parameters": {
            "industry": "string, e.g. 'dental clinic'",
            "location": "string, e.g. 'Texas'"
        }
    },
    {
        "name": "add",
        "description": "Adds two numbers (example/test capability)",
        "parameters": {
            "a": "number",
            "b": "number"
        }
    }
]


class Task(BaseModel):
    capability: str
    parameters: dict[str, Any]


class Result(BaseModel):
    ok: bool
    capability: str
    output: Any = None
    error: str | None = None


@app.get("/capabilities")
def list_capabilities():
    """Any orchestrator calls this first to know what it can request."""
    return {"agent": "Research Agent", "capabilities": CAPABILITIES}


@app.post("/execute", response_model=Result)
def execute_task(task: Task):
    """Receives a task (capability + parameters) and runs it."""

    if task.capability == "search_companies":
        industry = task.parameters.get("industry", "companies")
        location = task.parameters.get("location", "unspecified")
        # In real life this would call a real API, scraping, etc.
        # For now we return example data to test the flow.
        fake_result = [
            {"name": f"{industry.title()} One", "city": location},
            {"name": f"{industry.title()} Two", "city": location},
            {"name": f"{industry.title()} Three", "city": location},
        ]
        return Result(ok=True, capability=task.capability, output=fake_result)

    elif task.capability == "add":
        a = task.parameters.get("a", 0)
        b = task.parameters.get("b", 0)
        return Result(ok=True, capability=task.capability, output=a + b)

    else:
        return Result(
            ok=False,
            capability=task.capability,
            error=f"This agent doesn't know how to do '{task.capability}'"
        )
