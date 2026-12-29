"""Start time and host memory for N runs at once: measure.py podman|msb N.

Source env-<tool>.sh first. WORK names a folder outside any repository that holds podman/ and msb/.

Memory is the summed PSS of every process a run owns: the client, its descendants, processes naming the run
(msb's VM), and for Podman the conmon and the processes in the container's cgroup.
"""

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

tool, n = sys.argv[1], int(sys.argv[2])
here = Path(__file__).parent
runs = Path(os.environ["WORK"]) / tool


def start(i, prompt):
    env = os.environ | {"RT_NAME": f"runner-test-m{i}"}
    return subprocess.Popen(
        [sys.executable, "-I", str(here / "drive.py"), prompt, str(here / f"in-{tool}.sh")],
        cwd=runs,
        env=env,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        text=True,
    )


def processes():
    table = {}
    for p in Path("/proc").glob("[0-9]*"):
        try:
            parent = int((p / "stat").read_text().rsplit(")", 1)[1].split()[1])
            table[int(p.name)] = (parent, (p / "cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace"))
        except OSError:
            pass
    return table


def pss(pid):
    try:
        for line in Path(f"/proc/{pid}/smaps_rollup").read_text().splitlines():
            if line.startswith("Pss:"):
                return int(line.split()[1]) / 1024
    except OSError:
        print("unreadable", pid)
    return 0.0


def owned(drivers):
    table = processes()
    mine = {p.pid for p in drivers}
    mine |= {pid for pid, (_, cmd) in table.items() if re.search(r"runner-test-m\d", cmd)}
    if tool == "podman":
        for i in range(n):
            state = json.loads(subprocess.check_output(["podman", "inspect", f"runner-test-m{i}"]))[0]["State"]
            mine.add(state["ConmonPid"])
            mine |= {int(x) for x in Path("/sys/fs/cgroup" + state["CgroupPath"], "cgroup.procs").read_text().split()}
    while True:
        more = {pid for pid, (parent, _) in table.items() if parent in mine} - mine
        if not more:
            return mine - {p.pid for p in drivers} - {os.getpid()}, table
        mine |= more


for round_ in (1, 2, 3):
    t = time.monotonic()
    outs = [p.communicate(timeout=120)[0].strip() for p in [start(i, "probe") for i in range(n)]]
    print(
        f"{tool} n={n} round {round_}: all done in {time.monotonic() - t:.2f}s; first run: {outs[0]}; ok={sum('success' in o for o in outs)}"
    )
drivers = [start(i, "HOLD") for i in range(n)]
time.sleep(12)
pids, table = owned(drivers)
sizes = sorted(((pss(p), table.get(p, (0, "?"))[1][:50]) for p in pids), reverse=True)
print(
    f"{tool} n={n} PSS total {sum(s for s, _ in sizes):.0f} MiB in {len(sizes)} processes; largest: {[(round(s), c) for s, c in sizes[:4]]}"
)
print("held runs ok:", sum("success" in p.communicate(timeout=90)[0] for p in drivers))
