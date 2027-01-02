#!/usr/bin/env python3
"""The small night with a real file, real workers and a real clock: each case some times, and the middle of them.
Run from the folder labs: python3 ../brief/runs/found-05/night.py [runs] [workers ...]     (default: 7 runs, with 1 2 4 workers)
Close the other programs first. On Linux, the script also measures the other programs during each run, and a run counts only if they used less than 8% of the computer.
On a Mac it cannot measure this, so each run counts."""
import glob, os, platform, re, resource, statistics as st, subprocess, sys, time
runs, W = int((sys.argv[1:] or [7])[0]), [int(x) for x in sys.argv[2:] or [1, 2, 4]]
quietly = dict(stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
subprocess.run(["./gradlew", ":sim:demo", "--console=plain", "-q", "-P", "main=sfz.found.l05.demo.PayoutNightDemoKt", "-P", "args=cut 2"], **quietly)      # compiles the demo
jar = [x for x in sorted(glob.glob(os.path.expanduser("~/.gradle/caches/modules-2/files-2.1/org.jetbrains.kotlin/kotlin-stdlib/2*/*/kotlin-stdlib-2*.jar"))) if "sources" not in x][-1]
JAVA = ["java", "-cp", "sim/build/classes/kotlin/demo:" + jar, "sfz.found.l05.demo.PayoutNightDemoKt"]      # started without Gradle, so only the demo works
LINUX, N = os.path.exists("/proc/stat"), os.cpu_count()
def used():      # seconds of all cores that somebody used since the start of the computer
    d = list(map(int, open("/proc/stat").readline().split()[1:9])) if LINUX else [0] * 8; return (sum(d) - d[3] - d[4]) / 100
def mine(): r = resource.getrusage(resource.RUSAGE_CHILDREN); return r.ru_utime + r.ru_stime
def run(args, limit=8):      # one run, with the share of the computer that other programs used at the same time
    while True:
        while LINUX:
            a = used(); time.sleep(1)
            if used() - a < .08 * N: break
        u, m, t = used(), mine(), time.time(); o = subprocess.run(JAVA + args.split(), **quietly).stdout
        other = 100 * max(0, (used() - u) - (mine() - m)) / (N * (time.time() - t)) if LINUX else 0
        if other < limit: return o, other
        skipped.append(args)
skipped = []
version = re.search(r'version "([^"]+)', subprocess.run(["java", "-version"], stderr=subprocess.PIPE, text=True).stderr).group(1)
print(f"machine: {platform.system()} {platform.machine()}, {N} processors, JDK {version}", flush=True)
CASES, v = sorted({(1, n, 1) for n in W} | {(n, n, n) for n in W}) + [(n, n, 4 * n) for n in W if n > 1], {}      # the third number: pieces of the file
for i in range(1, runs + 1):      # all cases one after the other, and then again: a slow minute of the computer meets each case
    print(f"== round {i}: workers for the checks, for the reports, pieces of the file; checks, reports, together; the other programs at the same time", flush=True)
    for c in CASES:
        o, other = run("night %d %d %d" % c); assert "lines: 960, sum of all shops: 23,670,311" in o, o
        v.setdefault(c, []).append([float(x) for x in re.findall(r"([\d.]+) s$", o, re.M)]); print("%2d %2d %2d  %5.1f %5.1f %5.1f s   %.0f%%" % (*c, *v[c][-1], other), flush=True)
mid = {k: [st.median(c) for c in zip(*x)] for k, x in v.items()}
print(f"== the middle of {runs} rounds\nworkers   one worker checks          the file is cut\n          checks reports together    checks reports together")
for n in W: print("%4d %13.1f %7.1f %8.1f %9.1f %7.1f %8.1f" % (n, *mid[1, n, 1], *mid[n, n, n]))
for n in W:
    if n > 1: print("%d workers, %d pieces, each worker takes the next free one: %.1f %.1f %.1f" % (n, 4 * n, *mid[n, n, 4 * n]))
if 4 in W and LINUX:
    for a in ("1 4", "4 4"):
        p = None
        def both():
            d = subprocess.Popen(JAVA + ["night", *a.split()], **quietly); time.sleep(1)
            c = subprocess.run([sys.executable, "../brief/runs/found-05/cores.py", "13"], **quietly).stdout; return c, d.communicate()[0]
        while True:
            while True:
                x = used(); time.sleep(1)
                if used() - x < .08 * N: break
            u, m, t = used(), mine(), time.time(); c, o = both()
            if 100 * ((used() - u) - (mine() - m)) / (N * (time.time() - t)) < 8: break
        print(f"== night {a}, and the cores beside it\n{c}{o}", end="", flush=True)
for i in range(3): o, other = run("add 1 2 4"); print(f"== add 1 2 4, the other programs: {other:.0f}%\n{o}", end="", flush=True)
print(f"== {len(skipped)} runs did not count, because other programs worked too\n== end of night.py")
