"""Checks the RFC-0008 plugin spike hook: `python test_spike_hook.py`."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).with_name("spike_hook.py")


def run(payload, *args, cwd):
    return subprocess.run(
        [sys.executable, str(HOOK), *args],
        input=json.dumps(payload), capture_output=True, text=True, cwd=cwd,
    )


class SpikeHookTest(unittest.TestCase):
    def test_first_stop_blocks_and_names_the_source(self):
        with tempfile.TemporaryDirectory() as d:
            r = run({"hook_event_name": "Stop", "stop_hook_active": False}, "plugin", cwd=d)
        self.assertEqual(r.returncode, 0)
        out = json.loads(r.stdout)
        self.assertEqual(out["decision"], "block")
        self.assertIn("PLUGIN-SPIKE-ACK plugin Stop", out["reason"])

    def test_second_stop_passes_silently(self):
        with tempfile.TemporaryDirectory() as d:
            r = run({"stop_hook_active": True}, "repo", cwd=d)
        self.assertEqual((r.returncode, r.stdout), (0, ""))

    def test_session_start_only_logs(self):
        with tempfile.TemporaryDirectory() as d:
            r = run({"hook_event_name": "SessionStart"}, "plugin", "--event", "SessionStart",
                    cwd=d)
            entry = json.loads((Path(d) / "plugin-spike-hook.log").read_text().splitlines()[0])
        self.assertEqual(r.stdout, "")
        self.assertEqual((entry["source"], entry["event"]), ("plugin", "SessionStart"))

    def test_every_run_appends_a_log_line_in_the_working_directory(self):
        with tempfile.TemporaryDirectory() as d:
            run({"hook_event_name": "Stop"}, "plugin", cwd=d)
            run({"hook_event_name": "Stop"}, "repo", cwd=d)
            lines = (Path(d) / "plugin-spike-hook.log").read_text().splitlines()
        self.assertEqual([json.loads(x)["source"] for x in lines], ["plugin", "repo"])

    def test_empty_stdin_still_blocks(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run([sys.executable, str(HOOK), "plugin"], input="",
                               capture_output=True, text=True, cwd=d)
        self.assertEqual(json.loads(r.stdout)["decision"], "block")


if __name__ == "__main__":
    unittest.main()
