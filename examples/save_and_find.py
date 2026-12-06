#!/usr/bin/env python3
"""Save a memory with OpenViking, then find it again.

Usage (server running locally, api_key in ~/.openviking/ovcli.conf):

    python3 examples/save_and_find.py

This calls ov-mcp-client.py twice: once to remember a note, once to
search for it. Note that remember extraction runs in the background on
the server, so the script waits a few seconds before searching.
"""

import json
import subprocess
import sys
import time
from pathlib import Path

CLIENT = Path(__file__).resolve().parent.parent / "ov-mcp-client.py"


def call_tool(name, arguments):
    proc = subprocess.run(
        [sys.executable, str(CLIENT), "call-tool", "--name", name, "--arguments-file", "-"],
        input=json.dumps(arguments),
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        raise SystemExit(proc.returncode)
    return json.loads(proc.stdout)


def main():
    note = "The multi-AI team shares one workspace folder for scripts, storyboards, and reviews."
    print("remember:")
    print(json.dumps(
        call_tool("remember", {"messages": [{"role": "user", "content": note}]}),
        indent=2, ensure_ascii=False,
    ))
    time.sleep(5)  # let the server finish extracting the memory
    print("find:")
    print(json.dumps(
        call_tool("find", {"query": "multi-AI team workspace"}),
        indent=2, ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
