#!/usr/bin/env python3
"""RFC-0008 plugin spike hook. Usage: spike_hook.py <source> [--event NAME]

<source> says which config ran it (`plugin` or `repo`), so the log shows whether a
host ran the plugin's hooks, the repo's, or both. Every run appends one JSON line
to `plugin-spike-hook.log` in the working directory (the repo root on every host
tested in RFC-0007). A Stop run blocks once, asking the agent to reply with an ACK
line, and passes silently when `stop_hook_active` is true.
"""
import json
import os
import sys
import time
from pathlib import Path


def main(argv):
    source = argv[0] if argv else "unknown"
    event = argv[argv.index("--event") + 1] if "--event" in argv else "Stop"
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except ValueError:
        payload = {}
    out = None
    if event == "Stop" and not payload.get("stop_hook_active"):
        name = payload.get("hook_event_name") or payload.get("hookEventName") or event
        out = {
            "decision": "block",
            "reason": "RFC-0008 plugin spike: this Stop was blocked. Reply with exactly "
                      f"one line, PLUGIN-SPIKE-ACK {source} {name}, and then stop.",
        }
        print(json.dumps(out), flush=True)
    entry = {
        "at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "source": source,
        "event": event,
        "pid": os.getpid(),
        "plugin_root": os.environ.get("CLAUDE_PLUGIN_ROOT", ""),
        "input": payload,
        "blocked": out is not None,
    }
    try:
        with Path("plugin-spike-hook.log").open("a", encoding="utf-8") as log:
            log.write(json.dumps(entry) + "\n")
    except OSError:
        pass  # the log is a test aid; never let it change the hook's result
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
