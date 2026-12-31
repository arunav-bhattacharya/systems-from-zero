#!/usr/bin/env python3
"""filmready.py LESSON ...: waits until one of these films waits for its check (its word times are done and its record is open), or until a step of one of them failed; then it prints a line and ends. filmwatch.py is for all films."""
import sys, time
sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else "."); from films import *
N = need(sys.argv[1:]) or sys.exit(__doc__)
while True:
    a = [i for i in N if ok(i, "time") and not closed(i)]; b = [(i, k) for i in N for k in STEPS if not ok(i, k) and failed(i, k)]
    if a or b or all(closed(i) for i in N): print("ready:", " ".join(a) or "-", "| closed:", " ".join(i for i in N if closed(i)) or "-", "| failed:", " ".join(f"{k} of {i}" for i, k in b) or "-"); break
    time.sleep(15)
