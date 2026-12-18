import json
import os
import sys
import uuid
from pathlib import Path

APP_URI = "ui://tasks/app.html"
HTML_FILE = Path(__file__).parent / "app.html"

DEFAULT_TASKS = [
    {"id": "t1", "title": "Add Zod validation to API routes", "status": "todo", "priority": "high"},
    {"id": "t2", "title": "Run /browser mobile 390px QA check", "status": "in_progress", "priority": "med"},
    {"id": "t3", "title": "Verify build and unit tests pass", "status": "done", "priority": "low"},
]

VALID_STATUSES = {"todo", "in_progress", "done"}
VALID_PRIORITIES = {"high", "med", "low"}


def get_store_path() -> Path:
    custom = os.environ.get("TASKBOARD_FILE")
    if custom:
        return Path(custom)
    return Path.home() / ".quantascale" / "taskboard.json"


def load_tasks(store_path: Path | None = None) -> list[dict]:
    path = store_path or get_store_path()
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, list):
                return data
        except (OSError, json.JSONDecodeError):
            pass
    save_tasks(DEFAULT_TASKS, path)
    return [dict(t) for t in DEFAULT_TASKS]


def save_tasks(tasks: list[dict], store_path: Path | None = None) -> Path:
    path = store_path or get_store_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)
    return path


def handle_request(req: dict, store_path: Path | None = None) -> dict | None:
    rid = req.get("id")
    method = req.get("method", "")
    params = req.get("params") or {}
    path = store_path or get_store_path()

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "quantascale-taskboard-mcp", "version": "1.1.0"},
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
                        "description": "Open persistent TaskBoard MCP App in Auxiliary Pane or Global Sidebar.",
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
                        "name": "app_add_task",
                        "description": "Add a persistent task to the TaskBoard.",
                        "inputSchema": {
                            "type": "object",
                            "required": ["title"],
                            "properties": {
                                "title": {"type": "string"},
                                "priority": {"type": "string", "enum": ["high", "med", "low"]},
                            },
                        },
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                    {
                        "name": "app_update_status",
                        "description": "Update a task status (todo, in_progress, done).",
                        "inputSchema": {
                            "type": "object",
                            "required": ["id", "status"],
                            "properties": {
                                "id": {"type": "string"},
                                "status": {"type": "string", "enum": ["todo", "in_progress", "done"]},
                            },
                        },
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                    {
                        "name": "app_delete_task",
                        "description": "Delete a task from the TaskBoard.",
                        "inputSchema": {
                            "type": "object",
                            "required": ["id"],
                            "properties": {"id": {"type": "string"}},
                        },
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                    {
                        "name": "app_save_board",
                        "description": "Replace full TaskBoard state on disk.",
                        "inputSchema": {"type": "object", "properties": {"tasks": {"type": "array"}}},
                        "_meta": {"ui": {"visibility": ["app"]}},
                    },
                ]
            },
        }

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments") or {}
        tasks = load_tasks(path)

        if name == "open_tasks":
            return {
                "jsonrpc": "2.0",
                "id": rid,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"tasks": tasks, "store": str(path)})}]
                },
            }

        if name == "app_add_task":
            title = str(args.get("title", "")).strip()
            if not title:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "title is required"}}
            prio = str(args.get("priority", "med")).lower()
            if prio not in VALID_PRIORITIES:
                prio = "med"
            item = {"id": f"t-{uuid.uuid4().hex[:6]}", "title": title, "status": "todo", "priority": prio}
            tasks.insert(0, item)
            save_tasks(tasks, path)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"task": item, "tasks": tasks})}]}}

        if name == "app_update_status":
            tid = str(args.get("id", ""))
            status = str(args.get("status", ""))
            if status not in VALID_STATUSES:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": "Invalid status"}}
            updated = False
            for t in tasks:
                if t.get("id") == tid:
                    t["status"] = status
                    updated = True
                    break
            if not updated:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Task not found: {tid}"}}
            save_tasks(tasks, path)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"tasks": tasks})}]}}

        if name == "app_delete_task":
            tid = str(args.get("id", ""))
            before = len(tasks)
            tasks = [t for t in tasks if t.get("id") != tid]
            if len(tasks) == before:
                return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32602, "message": f"Task not found: {tid}"}}
            save_tasks(tasks, path)
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"tasks": tasks})}]}}

        if name == "app_save_board":
            if isinstance(args.get("tasks"), list):
                save_tasks(args["tasks"], path)
                tasks = args["tasks"]
            return {"jsonrpc": "2.0", "id": rid, "result": {"content": [{"type": "text", "text": json.dumps({"saved": len(tasks)})}]}}

        return {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": f"Unknown tool: {name}"}}

    if method == "resources/list":
        return {
            "jsonrpc": "2.0",
            "id": rid,
            "result": {
                "resources": [
                    {"uri": APP_URI, "name": "TaskBoard App UI", "mimeType": "text/html;profile=mcp-app"}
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
                        {"uri": APP_URI, "mimeType": "text/html;profile=mcp-app", "text": HTML_FILE.read_text(encoding="utf-8")}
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
