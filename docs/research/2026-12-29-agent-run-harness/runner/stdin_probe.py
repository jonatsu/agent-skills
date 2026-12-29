"""Does the sandbox forward stdin line by line while it stays open? usage: stdin_probe.py COMMAND..."""

import select
import subprocess
import sys
import time

p = subprocess.Popen(sys.argv[1:], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
start = time.time()
p.stdin.write("one\n")
p.stdin.flush()
ready = select.select([p.stdout], [], [], 8)[0]
print("reply while open:", repr(p.stdout.readline()) if ready else "NONE within 8s", f"{time.time() - start:.2f}s")
try:
    out, err = p.communicate(timeout=20)
    print("after close:", out.split(), err[-200:], "rc", p.returncode)
except subprocess.TimeoutExpired:
    print("still running 20s after stdin closed")
    p.kill()
