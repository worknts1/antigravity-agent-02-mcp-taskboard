# Agent 02 — Persistent Side-Pane TaskBoard (`ui://` MCP App, 100% Free Tier)

Part of the **QuantaScale 5 Free Antigravity Agents** toolkit.

## Why ChatGPT / Claude Web Can't Build This
ChatGPT Canvas and Claude Artifacts are isolated read/preview panes. They cannot mount a persistent **MCP App** (`ui://tasks/app.html`) as a live tab inside your IDE/App **Auxiliary Side Pane** + **Global Sidebar**, save state to disk via hidden `visibility: ["app"]` tools, and trigger coding agent turns via JSON-RPC.

## What Works Out of the Box
- **Disk Persistence (`~/.quantascale/taskboard.json`):** Tasks survive IDE/server restarts (`TASKBOARD_FILE` env var supported).
- **Hidden App Tools (`visibility: ["app"]`):** `app_add_task`, `app_update_status`, `app_delete_task`, `app_save_board` keep the AI model's tool list clean.
- **1-Click Agent Dispatch:** Click **Ask Agent** on any task card to inject it straight into your next coding turn.

## Setup & Ready Prompt
See [`PROMPT.md`](./PROMPT.md) and [`mcp_config.sample.json`](./mcp_config.sample.json).

## Verify Locally (Includes Restart Persistence Test)
```bash
python -m unittest discover -s tests -v
```
