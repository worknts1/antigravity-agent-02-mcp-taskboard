# Agent 02 — Interactive Side-Pane TaskBoard (`ui://` MCP App, 100% Free Tier)

Part of the **QuantaScale 5 Free Antigravity Agents** collection.

## Why ChatGPT / Claude Web Can't Build This
ChatGPT Canvas and Claude Artifacts are isolated read/preview panes. They cannot mount an interactive **MCP App** (`ui://tasks/app.html`) as a live tab inside your IDE/App **Auxiliary Side Pane** + **Global Sidebar**, call hidden `visibility: ["app"]` backend tools, and inject clicked tasks back into your next coding agent turn via JSON-RPC.

## How It Works on Free Antigravity (`Gemini 4 Hydrogen`)
1. `server.py` exposes `open_tasks` with `_meta.ui.resourceUri = "ui://tasks/app.html"` and `com.google.antigravity/ui` entrypoints (`aux_pane` and `global`).
2. `app_save_board` uses `visibility: ["app"]` so only the UI calls it—keeping the model's tool list clean.
3. Add `mcp_config.sample.json` to `~/.gemini/antigravity/mcp_config.json` (using absolute path to `server.py`), open **TaskBoard** from the Auxiliary Pane `+` menu, and click **Ask Agent**.

## Verify Locally
```bash
python -m unittest discover -s tests -v
```
