"""
DASHBOARD - Achievement 4 (visual panel)
---------------------------------------------
A small web panel that reads access_log.log and shows it as a
color-coded, filterable, live-updating timeline.

Run this with (in its own terminal, venv activated):
    uvicorn dashboard:app --port 8004 --reload

Then open in your browser:
    http://localhost:8004
"""

import re
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="Lain Dashboard")

FOLDER = Path(__file__).parent
LOG_FILE = FOLDER / "access_log.log"

LOG_PATTERN = re.compile(
    r"\[(?P<timestamp>[^\]]+)\] Agent '(?P<agent>[^']+)' requested '(?P<field>[^']+)' -> (?P<result>.+)"
)


def _classify(result: str) -> str:
    """Turns the raw result text into a short status category for coloring."""
    if result.startswith("GRANTED"):
        return "granted"
    if result.startswith("AUTO-BLOCKED"):
        return "auto_blocked"
    if result.startswith("BLOCKED"):
        return "blocked"
    if result.startswith("DENIED"):
        return "denied"
    if result.startswith("IDENTITY REJECTED"):
        return "identity_rejected"
    return "unknown"


def _parse_log() -> list[dict]:
    """Reads access_log.log and turns each line into a structured entry."""
    if not LOG_FILE.exists():
        return []

    entries = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            match = LOG_PATTERN.match(line.strip())
            if not match:
                continue
            data = match.groupdict()
            data["status"] = _classify(data["result"])
            entries.append(data)

    return list(reversed(entries))  # most recent first


@app.get("/api/log")
def get_log() -> JSONResponse:
    return JSONResponse(_parse_log())


@app.get("/", response_class=HTMLResponse)
def dashboard_page():
    return HTML_PAGE


HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Lain - Access Dashboard</title>
<style>
  :root {
    --bg: #090c12;
    --panel: #10141d;
    --panel-hover: #151a25;
    --border: #1f2733;
    --text: #cbd5e1;
    --muted: #64748b;
    --accent: #22c55e;
    --granted: #22c55e;
    --denied: #ef4444;
    --blocked: #f97316;
    --auto_blocked: #eab308;
    --identity_rejected: #a855f7;
    --unknown: #6b7280;
  }
  * { box-sizing: border-box; }
  body {
    background:
      radial-gradient(circle at 20% 0%, rgba(34,197,94,0.05), transparent 40%),
      var(--bg);
    color: var(--text);
    font-family: 'Courier New', monospace;
    margin: 0;
    padding: 2.5rem 2rem;
  }
  .header {
    display: flex;
    align-items: baseline;
    gap: 0.6rem;
    margin-bottom: 0.15rem;
  }
  h1 {
    font-size: 1.5rem;
    letter-spacing: 0.08em;
    margin: 0;
    font-weight: 700;
  }
  .live-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    background: var(--accent);
    box-shadow: 0 0 0 0 rgba(34,197,94,0.6);
    animation: pulse 2s infinite;
  }
  @keyframes pulse {
    0%   { box-shadow: 0 0 0 0 rgba(34,197,94,0.55); }
    70%  { box-shadow: 0 0 0 8px rgba(34,197,94,0); }
    100% { box-shadow: 0 0 0 0 rgba(34,197,94,0); }
  }
  .subtitle {
    color: var(--muted);
    margin-bottom: 1rem;
    font-size: 0.85rem;
  }
  .features {
    display: flex;
    flex-wrap: wrap;
    gap: 0.4rem;
    margin-bottom: 1.8rem;
  }
  .feature-tag {
    font-size: 0.7rem;
    color: var(--muted);
    border: 1px solid var(--border);
    border-radius: 999px;
    padding: 0.2rem 0.65rem;
    letter-spacing: 0.03em;
  }
  .summary {
    display: flex;
    gap: 0.9rem;
    margin-bottom: 1.2rem;
    flex-wrap: wrap;
  }
  .stat {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.7rem 1.1rem;
    min-width: 118px;
    cursor: pointer;
    transition: transform 0.12s ease, border-color 0.12s ease;
  }
  .stat:hover {
    transform: translateY(-2px);
    border-color: var(--muted);
  }
  .stat.active { border-color: var(--text); }
  .stat .n { font-size: 1.5rem; font-weight: bold; line-height: 1.1; }
  .stat .l { font-size: 0.72rem; color: var(--muted); margin-top: 0.1rem; }

  .filters {
    display: flex;
    gap: 0.5rem;
    margin-bottom: 1rem;
    flex-wrap: wrap;
  }
  .filter-btn {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
    font-family: inherit;
    font-size: 0.75rem;
    padding: 0.3rem 0.8rem;
    border-radius: 6px;
    cursor: pointer;
    transition: all 0.12s ease;
  }
  .filter-btn:hover { color: var(--text); border-color: var(--muted); }
  .filter-btn.active { background: var(--text); color: var(--bg); border-color: var(--text); font-weight: bold; }

  table {
    width: 100%;
    border-collapse: collapse;
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
  }
  th, td {
    text-align: left;
    padding: 0.6rem 0.9rem;
    border-bottom: 1px solid var(--border);
    font-size: 0.83rem;
  }
  th {
    color: var(--muted);
    font-weight: normal;
    text-transform: uppercase;
    font-size: 0.68rem;
    letter-spacing: 0.06em;
    background: rgba(255,255,255,0.02);
  }
  tbody tr { transition: background 0.1s ease; }
  tbody tr:hover { background: var(--panel-hover); }
  tr:last-child td { border-bottom: none; }
  .badge {
    display: inline-block;
    padding: 0.15rem 0.55rem;
    border-radius: 4px;
    font-size: 0.72rem;
    font-weight: bold;
    white-space: nowrap;
  }
  .badge.granted { background: rgba(34,197,94,0.15); color: var(--granted); }
  .badge.denied { background: rgba(239,68,68,0.15); color: var(--denied); }
  .badge.blocked { background: rgba(249,115,22,0.15); color: var(--blocked); }
  .badge.auto_blocked { background: rgba(234,179,8,0.15); color: var(--auto_blocked); }
  .badge.identity_rejected { background: rgba(168,85,247,0.15); color: var(--identity_rejected); }
  .empty { color: var(--muted); padding: 2.5rem; text-align: center; font-size: 0.85rem; }
</style>
</head>
<body>
  <div class="header">
    <h1>LAIN</h1>
    <div class="live-dot" title="Live"></div>
  </div>
  <div class="subtitle">Access Dashboard - live view of every request made to the Vault</div>
  <div class="features">
    <span class="feature-tag">Identity verification</span>
    <span class="feature-tag">Kill switch</span>
    <span class="feature-tag">Pattern detection</span>
    <span class="feature-tag">Temporary access</span>
    <span class="feature-tag">Full audit log</span>
  </div>

  <div class="summary" id="summary"></div>
  <div class="filters" id="filters"></div>

  <table>
    <thead>
      <tr><th>Time</th><th>Agent</th><th>Field</th><th>Result</th></tr>
    </thead>
    <tbody id="log-body">
      <tr><td colspan="4" class="empty">Loading...</td></tr>
    </tbody>
  </table>

<script>
const STATUS_LABELS = {
  all: 'All',
  granted: 'Granted',
  denied: 'Denied',
  blocked: 'Blocked',
  auto_blocked: 'Auto-blocked',
  identity_rejected: 'Identity rejected'
};
const STATUS_COLORS = {
  granted: '#22c55e',
  denied: '#ef4444',
  blocked: '#f97316',
  auto_blocked: '#eab308',
  identity_rejected: '#a855f7'
};

let currentFilter = 'all';
let latestEntries = [];

function setFilter(status) {
  currentFilter = status;
  render();
}

function render() {
  // Summary counts (always over ALL entries, regardless of filter)
  const counts = { granted: 0, denied: 0, blocked: 0, auto_blocked: 0, identity_rejected: 0 };
  latestEntries.forEach(e => { if (counts[e.status] !== undefined) counts[e.status]++; });

  document.getElementById('summary').innerHTML = Object.keys(counts).map(key => `
    <div class="stat ${currentFilter === key ? 'active' : ''}" onclick="setFilter('${key}')">
      <div class="n" style="color:${STATUS_COLORS[key]}">${counts[key]}</div>
      <div class="l">${STATUS_LABELS[key]}</div>
    </div>
  `).join('');

  // Filter chips
  document.getElementById('filters').innerHTML = Object.keys(STATUS_LABELS).map(key => `
    <button class="filter-btn ${currentFilter === key ? 'active' : ''}" onclick="setFilter('${key}')">
      ${STATUS_LABELS[key]}
    </button>
  `).join('');

  // Table
  const filtered = currentFilter === 'all'
    ? latestEntries
    : latestEntries.filter(e => e.status === currentFilter);

  const body = document.getElementById('log-body');
  if (filtered.length === 0) {
    body.innerHTML = '<tr><td colspan="4" class="empty">No matching access attempts.</td></tr>';
    return;
  }

  body.innerHTML = filtered.map(e => `
    <tr>
      <td>${e.timestamp}</td>
      <td>${e.agent}</td>
      <td>${e.field}</td>
      <td><span class="badge ${e.status}">${e.result}</span></td>
    </tr>
  `).join('');
}

async function refresh() {
  const res = await fetch('/api/log');
  latestEntries = await res.json();
  render();
}

refresh();
setInterval(refresh, 3000);
</script>
</body>
</html>
"""
