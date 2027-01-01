#!/usr/bin/env python3
"""How long does each payment need until a copy shows it? One console pays again and again in the main database, one console for each copy asks for the
newest payment all the time. All clocks are the clock of the same computer. python3 brief/runs/repl-03/probe.py SECONDS [every] [copies] [command in the background...]"""
import subprocess, sys, threading, time
secs, every, copies = float(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "0.1", (sys.argv[3] if len(sys.argv) > 3 else "copy_a").split(",")
def psql(db, sql):
    p = subprocess.Popen(["docker", "exec", "-i", "sfz-repl03-" + db, "psql", "-X", "-U", "sfz", "-Atq", "-F", " "], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    p.stdin.write(sql); p.stdin.flush(); return p
seen = {c: {} for c in copies}; paid = {}; t0 = []
def reader(c, p):
    for l in p.stdout:
        f = l.split()
        if len(f) == 2: seen[c].setdefault(int(f[1]), float(f[0]))
R = []
for c in copies:
    p = psql(c, f"SELECT extract(epoch from clock_timestamp()), max(id) FROM payments \\watch i=0.005 c={int(secs / 0.005) + 2000}\n"); R.append(p)
    threading.Thread(target=reader, args=(c, p), daemon=True).start()
time.sleep(1)
w = psql("main", f"INSERT INTO payments (card, amount, at) VALUES (1, 0, clock_timestamp()) RETURNING id, extract(epoch from at) \\watch i={every} c={int(secs / float(every))}\n")
if len(sys.argv) > 4: time.sleep(1); bg = subprocess.Popen(sys.argv[4:], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
w.stdin.close()
for l in w.stdout:
    f = l.split()
    if len(f) == 2: paid[int(f[0])] = float(f[1])
time.sleep(1.5)
for c in copies:      # a payment is visible when the copy shows this id or a later one
    S = sorted(seen[c].items()); d = []
    for i, t in paid.items():
        v = [ts for k, ts in S if k >= i]
        d.append((t, (min(v) - t) * 1000 if v else float("inf")))
    x = sorted(m for _, m in d); n = len(x)
    print(f"{c}: {n} payments, visible after: middle {x[n // 2]:.1f} ms, 99 of 100 within {x[int(n * .99)]:.1f} ms, longest {x[-1]:.0f} ms")
    if len(sys.argv) > 4:
        b = min(t for t, _ in d)
        for s in range(int(secs) + 1):
            y = [m for t, m in d if s <= t - b < s + 1]
            if y: print(f"   second {s:2}: longest {max(y):6.0f} ms")
for p in R: p.kill()
