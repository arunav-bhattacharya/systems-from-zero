"""signs.txt -> parts-cues.js at once, as stages.py does it, with no pictures."""
import json, pathlib, sys
S = pathlib.Path(sys.argv[1]); G = {}
for l in (S / "signs.txt").read_text().split("\n"):
    if not l.strip() or l.startswith("#"): continue
    a = [q.strip() for q in l.split("|")]
    if a[2] == "draw": continue
    n, b = map(int, a[0].split(".")); w = a[1]; G.setdefault(n, []).append([b, w, a[2], a[3]] + ([1] if a[4] == "stay" else []))
(S / "parts-cues.js").write_text("// signs on the things that the voice explains, made from signs.txt by cv.py DIR signs\nKIT.cues = {" + ",\n ".join(json.dumps(str(z)) + ": " + json.dumps(G[z], ensure_ascii=False) for z in sorted(G)) + "};\n")
