import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parent.parent / "server.py"


def run_mcp(reqs: list[dict], store_file: Path) -> list[dict]:
    env = dict(os.environ)
    env["TASKBOARD_FILE"] = str(store_file)
    stdin_data = "\n".join(json.dumps(r) for r in reqs) + "\n"
    proc = subprocess.run(
        [sys.executable, str(SERVER)],
        input=stdin_data,
        text=True,
        capture_output=True,
        env=env,
        check=True,
    )
    return [json.loads(line) for line in proc.stdout.strip().splitlines()]


class TestMCPTaskBoard(unittest.TestCase):
    def test_stdio_protocol_and_persistence_across_restarts(self):
        with tempfile.TemporaryDirectory() as tmp:
            store_file = Path(tmp) / "board.json"
            # Session 1: initialize, inspect UI resource, add a new task, update status
            res1 = run_mcp(
                [
                    {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                    {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
                    {"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "ui://tasks/app.html"}},
                    {
                        "jsonrpc": "2.0",
                        "id": 4,
                        "method": "tools/call",
                        "params": {"name": "app_add_task", "arguments": {"title": "Ship real persistence", "priority": "high"}},
                    },
                ],
                store_file,
            )
            self.assertEqual(len(res1), 4)
            self.assertEqual(res1[1]["result"]["tools"][0]["_meta"]["ui"]["resourceUri"], "ui://tasks/app.html")
            self.assertEqual(res1[2]["result"]["contents"][0]["mimeType"], "text/html;profile=mcp-app")
            added = json.loads(res1[3]["result"]["content"][0]["text"])["task"]
            self.assertEqual(added["title"], "Ship real persistence")
            self.assertTrue(store_file.exists())

            # Session 2 (fresh subprocess): confirm added task survived restart, then cycle & delete it
            res2 = run_mcp(
                [
                    {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "open_tasks", "arguments": {}}},
                    {
                        "jsonrpc": "2.0",
                        "id": 6,
                        "method": "tools/call",
                        "params": {"name": "app_update_status", "arguments": {"id": added["id"], "status": "done"}},
                    },
                    {
                        "jsonrpc": "2.0",
                        "id": 7,
                        "method": "tools/call",
                        "params": {"name": "app_delete_task", "arguments": {"id": added["id"]}},
                    },
                ],
                store_file,
            )
            opened = json.loads(res2[0]["result"]["content"][0]["text"])["tasks"]
            self.assertTrue(any(t["id"] == added["id"] for t in opened))
            after_del = json.loads(res2[2]["result"]["content"][0]["text"])["tasks"]
            self.assertFalse(any(t["id"] == added["id"] for t in after_del))


if __name__ == "__main__":
    unittest.main()
