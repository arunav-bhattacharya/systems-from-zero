#!/usr/bin/env python3
"""flash.py FILM.mp4 [...]: looks for a broken spot in a finished film: a small place that changes and is back as before after 1 to 8 frames, while the places around it stand still.
Why: on 1 January 2027, one picture of Mac 2 had one broken letter in a cell ("your snapshot"). Blinking cursors stay longer than 8 frames, and a thing that moves changes its neighbours too, so both are not named.
Run it with ~/.cache/afz-redo/asr-venv/bin/python (numpy). It writes one line for each spot: time, frames, place in the picture of 1280 x 720. --try puts a false spot into the pictures and must find it."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
W, H, FPS, G, P = 320, 180, 30, 8, 6          # one cell is 4 x 4 units of the picture; G frames at most; P parts side by side
def near(m, r):                                # cells with a marked cell within r
    o = m.copy()
    for a in (1, 2):
        b = o.copy()
        for s in range(1, r + 1): b |= np.roll(o, s, a) | np.roll(o, -s, a)
        o = b
    return o
def part(f, t, n, test):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-hwaccel", "videotoolbox", "-ss", f"{t:.3f}", "-i", f, "-t", f"{n + (G + 2) / FPS:.3f}", "-vf", f"scale={W}:{H}:flags=area,format=gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    out, keep, k0, N = [], None, 0, 600
    while True:
        b = p.stdout.read(W * H * N); x = np.frombuffer(b, np.uint8).reshape(-1, H, W).astype(np.int16)
        if test and k0 == 0 and len(x) > 200: x = x.copy(); x[100:103, 90:93, 150:152] -= 60
        x = x if keep is None else np.concatenate([keep, x]); off = k0 if keep is None else k0 - len(keep)
        if len(x) > G + 2:
            ch = np.abs(np.diff(x, axis=0)) > 9                               # ch[i]: changed between i and i + 1
            for g in range(1, G + 1):
                m = ch[:-g] & ch[g:]; m &= np.abs(x[g + 1:] - x[:-g - 1]) < 3     # away at i + 1, back at i + 1 + g
                if not m.any(): continue
                for i in np.flatnonzero(m.any((1, 2))):
                    c = m[i][None]; ring = near(c, 5)[0] & ~near(c, 1)[0]
                    if m[i].sum() <= 90 and not (ch[i:i + g + 1, ring]).any():
                        y, z = np.argwhere(m[i]).mean(0); out.append((round(t + (off + i + 1) / FPS, 2), g, int(z * 1280 / W), int(y * 720 / H), int(m[i].sum())))
        k0 += len(b) // (W * H)
        if len(b) < W * H * N: break
        keep = x[-(G + 2):]
    return out
test = "--try" in sys.argv
for f in [a for a in sys.argv[1:] if not a.startswith("--")]:
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f], capture_output=True, text=True).stdout); n = d / P
    with ThreadPoolExecutor(P) as e: R = sorted({r for o in e.map(lambda i: part(f, i * n, n, test and i == 1), range(P)) for r in o})
    far = lambda r, q: 0 < abs(r[0] - q[0]) <= .3 and 14 < ((r[2] - q[2]) ** 2 + (r[3] - q[3]) ** 2) ** .5 < 260
    R = [r for r in R if not any(far(r, q) for q in R)]            # a dot that flies is a chain of spots, from place to place; a broken spot stands still
    print(f.split("/")[-1], f"{d:.0f} s:", "no spot" if not R else f"{len(R)} spots")
    for r in R[:40]: print(f"   {int(r[0] // 60)}:{r[0] % 60:05.2f}  {r[1]} frames  at {r[2]},{r[3]}  {r[4]} cells")
