import json
import sys
from pathlib import Path

APP_URI = "ui://tasks/app.html"
HTML_FILE = Path(__file__).parent / "app.html"

BOARD_STATE = [
    {"id": "t1", "title": "Add Zod validation to /api/notes", "status": "todo"},
    {"id": "t2", "title": "Run /browser mobile 390px QA", "status": "in_progress"},
    {"id": "t3", "title": "Ship PulseBoard demo repo", "status": "done"},
]


def handle_request(req: dict) -> dict | None:
    rid = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "quantascale-taskboard-mcp", "version": "1.0.0"},
                "capabilities": {"tools": {}, "resources": {}},
            },
        }

    if method == "notifications/initialized":
        return None

    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "tools": [
                    {
                        "name": "open_tasks",
                        "description": "Open interactive TaskBoard MCP App in Auxiliary Pane or sidebar.",
                        "inputSchema": {"type": "object", "properties": {}},
                        "_meta": {
                            "ui": {"resourceUri": APP_URI},
                            "com.google.antigravity/ui": {
                                "entrypoints": [
                                    {"type": "aux_pane", "title": "TaskBoard"},
                                    {"type": "global", "title": "TaskBoard"},
                                ]
                            },
                        },
                    },
                    {
                        "name": "app_save_board",
                        "description": "Save updated Kanban task statuses from the UI.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"tasks": {"type": "array"}},
                        },
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                ]
            },
        }

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        if name == "open_tasks":
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"tasks": BOARD_STATE})}]
                },
            }
        if name == "app_save_board":
            if isinstance(args.get("tasks"), list):
                BOARD_STATE[:] = args["tasks"]
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"saved": len(BOARD_STATE)})}]
                },
            }
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "resources": [
                    {
                        "uri": APP_URI,
                        "name": "TaskBoard App UI",
                        "mimeType": "text/html;profile=mcp-app",
                    }
                ]
            },
        }

    if method == "resources/read":
        uri = params.get("uri")
        if uri == APP_URI:
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "contents": [
                        {
                            "uri": APP_URI,
                            "mimeType": "text/html;profile=mcp-app",
                            "text": HTML_FILE.read_text(encoding="utf-8"),
                        }
                    ]
                },
            }
        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Unknown resource: {uri}"}}

    if rid is None:
        return None
    return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Method not found: {method}"}}


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        req = json.loads(line)
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
