#!/usr/bin/env python3
"""chapters.py LESSON [WORKFOLDER]: the last work on a film after `cv.py ... publish` and before site/build.py.
  1. It compares the parts of the lesson (content/lessons/<id>.json: sections[].steps, sections[].still) with the steps of the film (build/films/<id>/clip/timeline.json) and prints the chapters with their times.
  2. It writes web/video/film/<id>.m4a, the voice alone, for "Listen to this lesson". It comes from <id>.voice.bin and <id>.voice.json, which `publish` makes.
site/build.py makes the chapters of the page and their pictures (web/video/film/<id>/part-N.jpg) by itself. Code 1: the parts and the film do not fit."""
import json, pathlib, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, need
from serve import plan_of      # the parts of <id>.voice.mp4
FILMS = ROOT / "web/video/film"; CUT = .15      # a chapter stops this many seconds before the next step starts (as in site/build.py)
clock = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"


def ffmpeg(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *map(str, a)], check=True)
def seconds(f): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout)


def chapters(lid, secs, scenes, D):
    """[(from, to, title)] for each part. The parts must use all steps of the film, in order."""
    out, last, N = [], 0, len(scenes)
    for i, s in enumerate(secs, 1):
        if not (isinstance(s.get("steps"), list) and len(s["steps"]) == 2): sys.exit(f'{lid}: part {i} "{s["h"]}" has no "steps": [from, to]')
        a, b = s["steps"]
        if a != last + 1 or not a <= b <= N: sys.exit(f'{lid}: part {i} "{s["h"]}" has the steps {a} to {b}. It must start with step {last + 1}, and the film has {N} steps')
        last = b; k = int(str(s.get("still") or f"{a}.8").split(".")[0])
        if not a <= k <= b: sys.exit(f'{lid}: the picture of part {i} is from step {k}, but the part has the steps {a} to {b}')
        out.append((0 if a == 1 else scenes[a - 1]["start"], D if b == N else scenes[b]["start"] - CUT, s["h"]))
    if last != N: sys.exit(f"{lid}: the parts use the steps 1 to {last}, but the film has {N} steps")
    return out


def main():
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    lid = need(sys.argv[1:2])[0]; work = pathlib.Path(sys.argv[2]).expanduser().resolve() if len(sys.argv) > 2 else ROOT / "build/films" / lid
    L = json.loads((ROOT / "content/lessons" / f"{lid}.json").read_text()); tl = work / "clip/timeline.json"; film = FILMS / f"{lid}.mp4"
    if L.get("film") != lid: sys.exit(f'{lid}: the key "film" of the lesson is {L.get("film")!r}, it must be {lid!r}')
    for f in (tl, film, FILMS / f"{lid}.json"):
        if not f.exists(): sys.exit(f"{f.relative_to(ROOT) if f.is_relative_to(ROOT) else f} is not there: publish the film first")
    T = json.loads(tl.read_text()); D = seconds(film)
    if abs(D - T["duration"]) > 1.5: sys.exit(f'{film.name} has {D:.1f} s, but the timeline has {T["duration"]:.1f} s: publish the film again')
    for i, (a, b, h) in enumerate(chapters(lid, L["sections"], T["scenes"], D), 1): print(f"  {i}. {clock(a)} to {clock(b)}  {h}")
    voice, parts = FILMS / f"{lid}.m4a", plan_of(str(FILMS / f"{lid}.voice.mp4"))
    if not parts: return print(f"no voice alone for this film ({lid}.voice.bin is missing or belongs to another film): the player has no note button" + (f", and {voice.name} is from an older film" if voice.exists() else ""))
    with tempfile.TemporaryDirectory() as t:
        q = pathlib.Path(t) / "v.mp4"
        with q.open("wb") as out:
            for f, a, n in parts:
                with open(f, "rb") as src: src.seek(a); out.write(src.read(n))
        new = pathlib.Path(t) / "v.m4a"; ffmpeg("-i", q, "-vn", "-c:a", "copy", "-movflags", "+faststart", new); voice.write_bytes(new.read_bytes())
    print(f"{voice.name}: {voice.stat().st_size / 2 ** 20:.1f} MiB, {clock(seconds(voice))}")


if __name__ == "__main__": main()
