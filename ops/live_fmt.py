#!/usr/bin/env python3
"""Turn Claude Code's stream-json output (stdin) into a readable live log (stdout), line by line."""
import json
import sys
import time


def short(s, n=400):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n] + " ..."


for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    ts = time.strftime("%H:%M:%S")
    try:
        ev = json.loads(line)
    except ValueError:
        print(ts, short(line), flush=True)
        continue
    t = ev.get("type")
    if t == "assistant":
        for c in ev.get("message", {}).get("content", []):
            if c.get("type") == "text" and c.get("text", "").strip():
                print(ts, "AGENT:", short(c["text"], 800), flush=True)
            elif c.get("type") == "tool_use":
                inp = c.get("input", {})
                arg = inp.get("command") or inp.get("file_path") or inp.get("pattern") or json.dumps(inp)
                print(ts, "RUN %s:" % c.get("name"), short(arg, 600), flush=True)
    elif t == "user":
        for c in ev.get("message", {}).get("content", []):
            if isinstance(c, dict) and c.get("type") == "tool_result":
                out = c.get("content")
                if isinstance(out, list):
                    out = " ".join(x.get("text", "") for x in out if isinstance(x, dict))
                print(ts, "  ->", short(out, 300), flush=True)
    elif t == "result":
        print(ts, "DONE (%s, %s turns, %.0f s)" % (ev.get("subtype"), ev.get("num_turns"),
                                                  (ev.get("duration_ms") or 0) / 1000), flush=True)
        if ev.get("result"):
            print(ev["result"], flush=True)
