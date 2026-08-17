"""
Personal Agent - Port 8003
-----------------------------
This agent follows the same protocol as the others (/capabilities,
/execute), but before returning any personal data, it must prove its
own identity to the Vault with a secret token - not just claim a name.

This is the piece that connects the two halves of the project: agent
coordination (the protocol) and data sovereignty (the vault).
"""

from fastapi import FastAPI
from pydantic import BaseModel
from typing import Any
from vault import request_access

app = FastAPI(title="Personal Agent")

THIS_AGENT_NAME = "personal_agent"
THIS_AGENT_TOKEN = "4481dec7f6038c9013b2551346909154"  # issued once, kept secret

CAPABILITIES = [
    {
        "name": "get_contacts",
        "description": "Returns the contact list, IF the Vault authorizes it",
        "parameters": {}
    },
    {
        "name": "get_health_data",
        "description": "Returns health data, IF the Vault authorizes it",
        "parameters": {}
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
    return {"agent": "Personal Agent", "capabilities": CAPABILITIES}


@app.post("/execute", response_model=Result)
def execute_task(task: Task):

    if task.capability == "get_contacts":
        # The key piece: instead of reading the field directly, we
        # ask the Vault. It decides, based on identity AND permission.
        data = request_access(THIS_AGENT_NAME, "contacts", THIS_AGENT_TOKEN)
        if data is None:
            return Result(
                ok=False,
                capability=task.capability,
                error="The Vault denied access to 'contacts' for this agent."
            )
        return Result(ok=True, capability=task.capability, output=data)

    elif task.capability == "get_health_data":
        data = request_access(THIS_AGENT_NAME, "health", THIS_AGENT_TOKEN)
        if data is None:
            return Result(
                ok=False,
                capability=task.capability,
                error="The Vault denied access to 'health' for this agent."
            )
        return Result(ok=True, capability=task.capability, output=data)

    else:
        return Result(
            ok=False,
            capability=task.capability,
            error=f"This agent doesn't know how to do '{task.capability}'"
        )
