#!/usr/bin/env python3
"""turn.py NAME N -- command ...: waits for one of N places with this name, runs the command, and gives the place back. Many helpers work on this computer at the same time, so heavy things stand in a line.
  python3 tools/turn.py kube 2 -- bash brief/runs/shard-02/run.sh      at most 2 large clusters at one time
  python3 tools/turn.py heavy 3 -- bash build.sh                       a large image, a Gradle build, a stack with some containers
  python3 tools/turn.py m2:6,here:3 0 -- cmd                           the first free place of two kinds; the command finds the kind in SFZ_PLACE
The places are files in ~/.cache/dfz-turn. All courses of this computer use this one folder, with the same names and numbers (m2:4, here:2, lab:5, labhere, kube 2, heavy 3), so together they never take more. Do not give this course a folder of its own."""
import fcntl, os, pathlib, subprocess, sys, time
if len(sys.argv) < 5 or sys.argv[3] != "--": sys.exit(__doc__)
name, n = sys.argv[1], int(sys.argv[2]); P = [(q.split(":")[0], i) for q in name.split(",") for i in range(int(q.split(":")[1]))] if ":" in name else [(name, i) for i in range(n)]; d = pathlib.Path.home() / ".cache/dfz-turn"; d.mkdir(parents=True, exist_ok=True); t0 = time.time()
# the one who waits longest goes first: each one takes a ticket with its time, and only the oldest living ticket may look for a place
Q = d / ("q-" + "-".join(sorted({k for k, _ in P}))); Q.mkdir(exist_ok=True); me = Q / f"{t0:.3f}-{os.getpid()}"; me.touch()
def first():
    for t in sorted(Q.iterdir()):
        if t == me: return True
        try: os.kill(int(t.name.rsplit("-", 1)[1]), 0); return False
        except (ProcessLookupError, ValueError): t.unlink(missing_ok=True)      # this one ended while it waited
        except PermissionError: return False
    return True
while True:
    if not first(): time.sleep(1); continue
    for k, i in P:
        f = open(d / f"{k}.{i}", "w")
        try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: f.close(); continue
        me.unlink(missing_ok=True)
        if time.time() - t0 > 2: print(f"[turn] waited {time.time() - t0:.0f} s for {name}", file=sys.stderr)
        sys.exit(subprocess.run(sys.argv[4:], env={**os.environ, "SFZ_PLACE": k, "DFZ_PLACE": k}).returncode)
    time.sleep(1.5)
