# Ready-to-Copy Setup & Prompt (Free Tier: Gemini 4 Hydrogen)

## 1. Install Into Antigravity (`mcp_config.json`)
Add this entry to `~/.gemini/antigravity/mcp_config.json` (replace `/ABSOLUTE/PATH/TO/server.py` with the full path on your machine):
```json
{
  "mcpServers": {
    "quantascale-taskboard": {
      "command": "python",
      "args": ["/ABSOLUTE/PATH/TO/server.py"]
    }
  }
}
```
Tasks save automatically to `~/.quantascale/taskboard.json` (or override via `TASKBOARD_FILE`).

---

## 2. Open in Antigravity Side Pane
1. Restart or reload MCP servers in Antigravity.
2. Click the `+` menu in the **Auxiliary Side Pane** (or Left Sidebar) -> select **TaskBoard**.
3. Add real tasks, cycle status (`Todo` -> `In Progress` -> `Done`), and click **Ask Agent** on any card.

---

## 3. Copy-Paste Companion Prompt
```text
Read my clicked TaskBoard task, inspect the relevant files in this workspace, implement the minimal clean fix with unit tests, and tell me once the task can be marked Done in TaskBoard.
```
