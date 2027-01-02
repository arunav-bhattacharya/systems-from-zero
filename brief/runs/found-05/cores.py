#!/usr/bin/env python3
"""Linux only: how busy is each core, second by second? It reads /proc/stat, as the tools top and mpstat do. Run: python3 cores.py <seconds>"""
import sys, time
def read(): return [list(map(int, l.split()[1:9])) for l in open("/proc/stat") if l[:3] == "cpu" and l[3].isdigit()]
a = read(); print("second " + "".join(f"  core {i + 1}" for i in range(len(a))) + "   together")
for i in range(int(sys.argv[1])):
    time.sleep(1); b = read(); busy = []
    for x, y in zip(a, b):
        d = [q - p for p, q in zip(x, y)]; busy.append(100 - 100 * (d[3] + d[4]) / max(1, sum(d)))
    print(f"{i + 1:6d} " + "".join(f"{v:7.0f}%" for v in busy) + f"{sum(busy) / len(busy):10.0f}%"); a = b
