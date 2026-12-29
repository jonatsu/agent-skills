"""What is left after a launcher gets TERM or KILL mid-run, or hits its time limit? cleanend.py podman|msb

Source env-<tool>.sh first. WORK names a folder outside any repository that holds podman/ and msb/.
"""

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

tool = sys.argv[1]
here = Path(__file__).parent
name = "runner-test-k"


def leftovers():
    if tool == "podman":
        box = subprocess.check_output(
            ["podman", "ps", "-a", "--filter", f"name={name}", "--format", "{{.Names}}:{{.Status}}"], text=True
        ).split("\n")
    else:
        box = [
            f"{s['name']}:{s['status']}"
            for s in json.loads(subprocess.check_output(["msb", "ls", "--format", "json"], text=True))
            if s["name"].startswith(name)
        ]
    procs = []
    for p in Path("/proc").glob("[0-9]*"):
        try:
            words = (p / "cmdline").read_bytes().split(b"\0")
        except OSError:
            continue
        if name.encode() in words or name.encode() + b"-" in words:
            procs.append(Path(words[0].decode()).name)
    return [b for b in box if b], sorted(procs)


for case in ("TERM", "KILL", "limit"):
    env = os.environ | {"RT_NAME": name, "RT_LIMIT": "10" if case == "limit" else "1800"}
    p = subprocess.Popen(
        [
            str(here / f"in-{tool}.sh"),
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
        ],
        cwd=Path(os.environ["WORK"]) / tool,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        text=True,
    )
    p.stdin.write(json.dumps({"type": "user", "message": {"role": "user", "content": "HOLD"}}) + "\n")
    p.stdin.flush()
    time.sleep(6)
    print(tool, case, "before:", leftovers())
    start = time.monotonic()
    if case != "limit":
        p.send_signal(getattr(signal, "SIG" + case))
    try:
        p.wait(timeout=20)
        print(f"  launcher ended rc={p.returncode} after {time.monotonic() - start:.1f}s")
    except subprocess.TimeoutExpired:
        print("  launcher STILL RUNNING after 20s")
    time.sleep(3)
    print("  3s later:", leftovers())
    p.stdin.close()
    time.sleep(5)
    print("  after caller's stdin closed, 5s:", leftovers())
    if p.poll() is None:
        p.kill()
    subprocess.run(
        ["podman", "rm", "-f", "-t", "1", name] if tool == "podman" else ["msb", "rm", "-f", "-q", name],
        capture_output=True,
        check=False,
    )
