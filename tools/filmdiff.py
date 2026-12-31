#!/usr/bin/env python3
"""filmdiff.py A.mp4 B.mp4 [fps]: two renders of the same film, block by block. It names the seconds where a small part of the picture is different, for example one broken letter (the average of a full frame does not show that)."""
import json, os, pathlib, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
try: import numpy as np
except ImportError:      # the Python of the film engine has it (videos/films/cv.json)
    if os.environ.get("FILMDIFF"): raise
    p = os.path.expanduser(json.loads((pathlib.Path(__file__).resolve().parents[1] / "videos/films/cv.json").read_text())["python"]["score"]); os.execve(p, [p, *sys.argv], {**os.environ, "FILMDIFF": "1"})
if len(sys.argv) < 3: sys.exit(__doc__)
A, B = sys.argv[1:3]; FPS = float(sys.argv[3]) if len(sys.argv) > 3 else 2; W, H, K = 1280, 720, 16
D = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A], capture_output=True, text=True).stdout)
def grab(f, t, n): return np.frombuffer(subprocess.run(["nice", "-n", "12", "ffmpeg", "-v", "error", "-ss", str(t), "-i", f, "-t", str(n), "-vf", f"fps={FPS},scale={W}:{H},format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, np.uint8).reshape(-1, H, W)
def part(t):
    a, b = grab(A, t, 60), grab(B, t, 60); n = min(len(a), len(b)); d = np.abs(a[:n].astype(np.int16) - b[:n]).reshape(n, H // K, K, W // K, K).mean((2, 4)); return [(round(t + i / FPS, 1), round(float(d[i].max()), 1), tuple(int(x) * K for x in np.unravel_index(d[i].argmax(), d[i].shape)[::-1])) for i in range(n)]
with ThreadPoolExecutor(4) as ex: R = [r for p in ex.map(part, np.arange(0, D, 60)) for r in p]
R.sort(key=lambda r: -r[1]); bad = [r for r in R if r[1] > 10]; print(f"{len(R)} frames, {len(bad)} with a different place; the largest: {R[:6]}")
