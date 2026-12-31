#!/usr/bin/env python3
"""uploadcheck.py [WEBFOLDER]: what a deploy would send, against the limits of Cloudflare: 25 MiB for one file (this tool stops at 24), and 20,000 files for one deployment on the free plan (SFZ_MAX_FILES for another plan). It knows the simple lines of .assetsignore (a path, or a path with a star).
It also stops when a film in pieces is not complete, when a page names a file of its film that is not there, or when a track of scores.json is missing."""
import collections, fnmatch, json, os, pathlib, sys
WEB = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parents[1] / "web").resolve(); MAX = int(os.environ.get("SFZ_MAX_FILES", 20000)); bad = []
ig = [l.strip().lstrip("/") for l in ((WEB / ".assetsignore").read_text().splitlines() if (WEB / ".assetsignore").exists() else []) if l.strip() and l[0] != "#"]
A = {}
for d, dirs, names in os.walk(WEB, followlinks=True):
    dirs[:] = [x for x in dirs if x != ".wrangler"]
    for n in names:
        r = os.path.relpath(os.path.join(d, n), WEB)
        if n in (".assetsignore", "_headers", "_redirects", ".DS_Store") or any(r == p or fnmatch.fnmatchcase(r, p) and r.count("/") == p.count("/") for p in ig): continue
        A[r] = os.stat(os.path.join(d, n)).st_size
for r, z in A.items():
    if z > 24 * 2 ** 20: bad.append(f"{r}: {z / 2 ** 20:.1f} MiB (24 at most)")
if len(A) > MAX: bad.append(f"{len(A)} files ({MAX} at most)")
P = json.loads((WEB / "film-pieces.json").read_text()) if (WEB / "film-pieces.json").exists() else {}
for f, z in P.items():
    if [A.get(f"{f[1:]}.p{k:02d}") for k in range(len(z))] != z: bad.append(f"{f}: the pieces do not fit film-pieces.json (tools/filmcut.py)")
if (WEB / "scores/scores.json").exists(): bad += [f"{s['src']} is missing" for s in json.loads((WEB / "scores/scores.json").read_text()) if s.get("src") and s["src"] not in A]
n = no = 0
for p in sorted((WEB / "lessons").glob("*.json")):
    f = json.loads(p.read_text()).get("film") or {}
    if not f: continue
    if not f.get("src"): no += 1; print(f"LOOK {p.stem}: the lesson has the key film, but its film is not made (or is older than its story), so the page has no film"); continue
    n += 1
    for u in [f[k] for k in ("src", "poster", "vtt", "audio") if f.get(k)] + [c["still"] for c in f.get("chapters", [])] + ([f["voice"].split("?")[0].replace(".voice.mp4", ".voice.bin"), f["voice"].split("?")[0].replace(".voice.mp4", ".voice.json")] if f.get("voice") else []):
        u = u.split("?")[0]
        if u not in A and "/" + u not in P: bad.append(f"{p.stem}: {u} is not in the upload")
K = collections.Counter("films" if r.startswith("video/film/") else r.split("/")[0] if "/" in r else "root" for r in A); print(f"upload: {len(A)} files ({MAX} at most), {sum(A.values()) / 2 ** 20:.0f} MiB; {', '.join(f'{k} {v}' for k, v in K.most_common())}; {n} pages with a film, {no} without theirs")
print("\n".join("STOP " + x for x in bad[:40])) if bad else print("upload: each file is under the limit"); sys.exit(bool(bad))
