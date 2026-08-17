"""
KERNEL v0.01 - Qualifier Agent
----------------------------------
This is the SECOND agent. It follows the exact same protocol as the
Research Agent: it exposes /capabilities and /execute.

This matters: because both agents "speak" the same format, the
orchestrator can treat them interchangeably, without needing to know
how each one is built internally.

This agent receives a list of companies and scores them (simulated),
keeping only the ones that qualify as a "good prospect".

Run this with (in ANOTHER terminal, with venv activated):
    uvicorn qualifier_agent:app --port 8002 --reload
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any
import random

app = FastAPI(title="Qualifier Agent")

CAPABILITIES = [
    {
        "name": "qualify_companies",
        "description": "Receives a list of companies and returns only the ones that qualify as good prospects",
        "parameters": {
            "companies": "list of objects with 'name' and 'city'"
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
    return {"agent": "Qualifier Agent", "capabilities": CAPABILITIES}


@app.post("/execute", response_model=Result)
def execute_task(task: Task):
    if task.capability == "qualify_companies":
        companies = task.parameters.get("companies", [])

        # Simulated score (0-100). In real life this would be a real
        # rule: company size, web presence, etc.
        scored = []
        for company in companies:
            score = random.randint(0, 100)
            scored.append({
                **company,
                "score": score,
                "good_prospect": score >= 50
            })

        good_prospects = [c for c in scored if c["good_prospect"]]

        return Result(
            ok=True,
            capability=task.capability,
            output={
                "total_received": len(companies),
                "total_qualified": len(good_prospects),
                "prospects": good_prospects
            }
        )

    else:
        return Result(
            ok=False,
            capability=task.capability,
            error=f"This agent doesn't know how to do '{task.capability}'"
        )
