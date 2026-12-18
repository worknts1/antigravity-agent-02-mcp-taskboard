import json
import subprocess
import sys
import unittest
from pathlib import Path

SERVER = Path(__file__).resolve().parent.parent / "server.py"


class TestMCPTaskBoard(unittest.TestCase):
    def test_stdio_protocol_and_ui_resource(self):
        reqs = [
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
            {"jsonrpc": "2.0", "id": 3, "method": "resources/read", "params": {"uri": "ui://tasks/app.html"}},
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "open_tasks", "arguments": {}}},
        ]
        stdin_data = "\n".join(json.dumps(r) for r in reqs) + "\n"
        proc = subprocess.run(
            [sys.executable, str(SERVER)],
            input=stdin_data,
            text=True,
            capture_output=True,
            check=True,
        )
        lines = [json.loads(line) for line in proc.stdout.strip().splitlines()]
        self.assertEqual(len(lines), 4)
        self.assertEqual(lines[1]["result"]["tools"][0]["_meta"]["ui"]["resourceUri"], "ui://tasks/app.html")
        self.assertEqual(lines[2]["result"]["contents"][0]["mimeType"], "text/html;profile=mcp-app")
        self.assertIn("QuantaScale Side-Pane TaskBoard", lines[2]["result"]["contents"][0]["text"])
        self.assertIn("PulseBoard", lines[3]["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
