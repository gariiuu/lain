# Lain

**A permission gate and identity layer for AI agents.**

## What it is

Lain sits between any AI agent and the personal data it might try to access. No agent gets data by default. Every request must pass identity verification, an explicit permission check, and behavior monitoring — and every attempt, granted or denied, is logged and viewable in a live dashboard.

## What it consists of

- **Identity verification** — every agent authenticates with a secret token before anything else is even considered. An agent that claims a name it can't prove is rejected immediately, before permissions are ever checked.
- **Permission gate** — data access is granted per field, per agent, explicitly. Nothing is accessible by default.
- **Kill switch** — any agent's access can be revoked instantly with a single command, overriding a valid identity and valid permissions.
- **Pattern detection** — an agent that racks up repeated failed attempts in a short window gets blocked automatically, without a human needing to be watching in real time.
- **Temporary access** — permissions can be granted with an expiration time, so access doesn't outlive the task it was meant for.
- **Full audit log** — every access attempt, successful or not, is recorded with a timestamp and displayed live in a web dashboard, filterable by outcome.

## What gap it fills

Most tools built for autonomous personal AI agents today treat security as something the developer configures correctly — or doesn't. Enterprise-scale platforms exist to solve access governance for large organizations, with the budget, complexity, and vendor lock-in that implies. There isn't a small, self-hosted, fully-readable equivalent built for an individual developer or a small team running their own agents.

Lain is that missing layer: small enough to read end-to-end in an afternoon, with no dependency on a corporate platform, an account, or a subscription.

## How it could help

- **Individual developers** building personal AI agents (assistants, automations) who want real, verifiable control over what those agents can touch — instead of building access control from scratch or skipping it entirely.
- **Small teams** experimenting with agentic workflows who need basic access governance but don't need, or can't justify, an enterprise security platform.
- **Anyone learning** how agent identity, authorization, and audit logging actually work, by reading a codebase small enough to fully understand in one sitting.

## How to run it

Requires Python 3. Set up a virtual environment and install dependencies:

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

- `python identity_test.py` — identity verification demo, no servers needed
- `python kill_switch_test.py` — emergency block/unblock demo
- `python pattern_test.py` — automatic blocking after repeated failures
- `python temp_access_test.py` — access that expires on its own
- `uvicorn research_agent:app --port 8001`, `uvicorn qualifier_agent:app --port 8002`, `uvicorn personal_agent:app --port 8003` — the three live agents (each in its own terminal)
- `uvicorn dashboard:app --port 8004` then open `http://localhost:8004` — the live access dashboard

## Current state

Early-stage prototype. Works end-to-end with simulated data. Not yet audited, not yet encrypted at rest, not yet tested at real scale.
