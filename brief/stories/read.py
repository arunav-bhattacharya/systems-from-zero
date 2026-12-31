#!/usr/bin/env python3
"""brief/stories/read.py <lesson id> [...]: the words of a lesson with no drawings, for the writer of a story."""
import json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent.parent; SKIP = {"stage", "svg", "figure", "figures", "legend", "alt", "format"}
def out(o, name="", deep=0):
    if name in SKIP or o in (None, "", [], {}): return
    if isinstance(o, dict):
        if name: print("  " * deep + name + ":")
        for k, v in o.items(): out(v, k, deep + 1)
    elif isinstance(o, list):
        for v in o: out(v, name, deep) if not isinstance(v, dict) else out(v, name, deep)
    else:
        t = str(o)
        if "<svg" in t: t = re.sub(r"<svg.*?</svg>", "[drawing]", t, flags=re.S)
        print("  " * deep + (name + ": " if name else "") + t)
for i in sys.argv[1:]: print(f"\n===== {i} ====="); out(json.loads((R / f"content/lessons/{i}.json").read_text()))
