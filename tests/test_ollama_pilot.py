import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OllamaPilotTests(unittest.TestCase):
    def test_guided_uses_large_model_only_for_editor_packet(self):
        events = []

        class Handler(BaseHTTPRequestHandler):
            def reply(self, data):
                body = json.dumps(data).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == "/api/version":
                    self.reply({"version": "fixture"})
                else:
                    self.reply({"models": [
                        {"name": "small:test", "digest": "a" * 64},
                        {"name": "large:test", "digest": "b" * 64},
                    ]})

            def do_POST(self):
                request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                events.append((self.path, request))
                if self.path == "/api/generate":
                    self.reply({"done": True, "done_reason": "unload"})
                else:
                    self.reply({
                        "done": True, "message": {"content": "{}"},
                        "prompt_eval_count": 13, "eval_count": 2,
                        "load_duration": 1_000_000, "eval_duration": 2_000_000,
                    })

            def log_message(self, *_):
                pass

        with HTTPServer(("127.0.0.1", 0), Handler) as server, tempfile.TemporaryDirectory() as temp:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                path = Path(temp) / "pilot.json"
                path.write_text(json.dumps({
                    "backend": "ollama", "purpose": "development",
                    "experiment_id": "ollama-test", "seed": 42,
                    "models": {
                        "port": server.server_port,
                        "target": {"name": "small:test", "revision": "a" * 64},
                        "guided": {"name": "large:test", "revision": "b" * 64},
                        "context_tokens": 4096, "target_max_new_tokens": 96,
                        "editor_max_new_tokens": 128,
                    },
                }), encoding="utf-8")
                result = subprocess.run(
                    [sys.executable, "-m", "prism", "pilot", "--config", str(path), "--arm", "guided"],
                    cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "src")},
                    capture_output=True, text=True, timeout=10,
                )
            finally:
                server.shutdown()
                thread.join()

        self.assertEqual(result.returncode, 0, result.stderr)
        calls = [request for route, request in events if route == "/api/chat"]
        self.assertEqual([call["model"] for call in calls], ["small:test"] * 2 + ["large:test"] + ["small:test"] * 4)
        self.assertIn("incumbent", json.loads(calls[2]["messages"][0]["content"]))
        self.assertEqual([request["model"] for route, request in events if route == "/api/generate"],
                         ["small:test", "large:test", "small:test"])
        report = json.loads(result.stdout)
        self.assertEqual(report["generations"][0]["prompt_tokens"], 13)
        self.assertIsNone(report["generations"][0]["cache_hit"])
