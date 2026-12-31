#!/usr/bin/env python3
"""filmwatch.py [N]: waits for the first event of the film lanes that somebody must see, prints it and ends: a failed step, a lane that died, too little disk, N films that wait for their check (8 without a number), each 8 finished films, and the end."""
import shutil, sys, time
sys.path.insert(0, __file__.rsplit("/", 1)[0] if "/" in __file__ else "."); from films import *
NEED = int(sys.argv[1]) if len(sys.argv) > 1 else 8; F = [i for i in IDS if there(i)]
bad = lambda: {(i, k) for i in F for k in STEPS if not ok(i, k) and failed(i, k)}; ready = lambda: sum(ok(i, "render") for i in F)
seen, r, dead, low, E = bad(), ready() // 8, {p.stem for p in Q.glob("*.pid") if not alive(p)}, False, []
while True:
    F = [i for i in IDS if there(i)]; b = bad(); d = ready(); t = [i for i in F if ok(i, "time") and not closed(i)]
    E += [f"FAILED {k} of {i}: build/filmq/{i}.{k}.log" for i, k in sorted(b - seen)]; seen = b
    if len(t) >= NEED: E.append(f"{len(t)} films wait for their check: {' '.join(t)}")
    if d // 8 > r or d == len(IDS): E.append(f"{d} of {len(IDS)} films are finished"); r = d // 8
    for p in sorted(Q.glob("*.pid")):      # each lane that was started: voice, voice2 (second Mac), voiceb (--more), time ...
        k = p.stem; kind = next(x for x in STEPS if k.startswith(x))
        if alive(p): dead.discard(k)
        elif k not in dead and any(opened(i) and not ok(i, kind) and not failed(i, kind) for i in F): dead.add(k); E.append(f"the lane {k} is not running")
    f = shutil.disk_usage(T).free // 2 ** 30
    if f < 20 and not low: E.append(f"only {f} GB free disk"); low = True
    if E: print("\n".join(E)); break
    time.sleep(20)
