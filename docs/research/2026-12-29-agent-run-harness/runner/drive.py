"""Talk to a launcher as the Agent SDK does: stream-json in on stdin, out on stdout. Prints times and the result."""

import json
import subprocess
import sys
import time

prompt, command = sys.argv[1], sys.argv[2:]
flags = [
    "-p",
    "--input-format",
    "stream-json",
    "--output-format",
    "stream-json",
    "--verbose",
    "--tools",
    "Bash",
    "--allowedTools",
    "Bash",
    "--max-turns",
    "3",
    "--no-session-persistence",
    "--strict-mcp-config",
    "--setting-sources",
    "project",
    "--permission-mode",
    "acceptEdits",
]
start = time.monotonic()
p = subprocess.Popen(command + flags, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": prompt}}) + "\n")
p.stdin.flush()
first = result = None
for line in p.stdout:
    first = first or time.monotonic() - start
    try:
        event = json.loads(line)
    except ValueError:
        print("stdout:", line.rstrip())
        continue
    if event.get("type") == "result":
        result = f"{event.get('subtype')} {event.get('result')!r}"
        p.stdin.close()
p.wait(timeout=60)
print(f"exit={p.returncode} first_line={first or -1:.2f}s total={time.monotonic() - start:.2f}s result={result}")
