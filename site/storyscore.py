#!/usr/bin/env python3
"""A soft background score for each story video, as a track of its own that the page plays beside the video.
usage: python3 site/storyscore.py ID [ID...] [--below=19] [--force]

The method of AI Engineer from Zero (redo/pipeline/music.py): the voice stays in the MP4 and stays clean; the score is
web/video/story/<id>.score.mp3. The page plays it in step with the video, dips it while a sentence plays (the caption
cues give the times), and the reader turns it off or sets its level (Style menu, Audio and video). "As mixed" plays the
file as made.

1. The timeline: one scene for each step of content/story/<id>.json, with the times of its caption cues from
   web/video/story/<id>.vtt. The cues are matched to the steps in order, by their text.
2. The mood of each step (the harmony of score.py): the first step asks (QUESTION), the last one comes home (MORAL),
   a step about a failure is PAIN, a flat picture (sequence, terminal) is MAP, a step with a code panel is SHOW,
   other steps are ANALOGY in the first third and NAME after. A step can name its own mood with the key "music".
3. site/score.py writes the cinema style (string pad, cello-like bass, flute-like melody; all synthesized, so there is
   no licence to track). Then a dip near 2.5 kHz keeps the words clear, and the level is BELOW dB under the voice of the
   video (loudnorm -16 LUFS in videos/story/render.sh), so -35 LUFS by default.
numpy and scipy come from uv: uv run --with numpy --with scipy (this script calls it)."""
import json, re, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
args = [a for a in sys.argv[1:] if not a.startswith("--")]
opt = dict(a[2:].split("=", 1) if "=" in a else (a[2:], "1") for a in sys.argv[1:] if a.startswith("--"))
BELOW = float(opt.get("below", 19)); FORCE = "force" in opt
VOICE_LUFS = -16.0
PAIN = re.compile(r"\b(lost|lose|loses|gone|fail|fails|failed|faint|faints|wrong|mistake|refuse|refuses|crash|crashes|"
                  r"blocks|stuck|doubt|vanish|vanishes|error|cannot|does not|no error)\b", re.I)


def cues(vtt):
    out = []
    for b in vtt.strip().split("\n\n")[1:]:
        ln = b.strip().split("\n")
        m = re.match(r"(\d+):(\d+):([\d.]+) --> (\d+):(\d+):([\d.]+)", ln[0])
        if m:
            g = [float(x) for x in m.groups()]
            out.append({"start": g[0] * 3600 + g[1] * 60 + g[2], "end": g[3] * 3600 + g[4] * 60 + g[5], "text": " ".join(ln[1:])})
    return out


# a spelled acronym ("A W S") and its caption ("AWS") must compare the same
norm = lambda s: re.sub(r"\b([a-z]) (?=[a-z]\b)", r"\1", re.sub(r"[^a-z0-9]+", " ", re.sub(r"<[^>]+>|`", "", s).lower()).strip())


def mood(i, n, st):
    if st.get("music"): return st["music"]
    if i == 0: return "QUESTION"
    if i == n - 1: return "MORAL"
    if PAIN.search(st.get("title", "")) or any(isinstance(c, dict) and c.get("kind") == "warn" for c in (lambda x: x if isinstance(x, list) else [x])(st.get("callout") or {})): return "PAIN"
    if st.get("flat"): return "MAP"
    if st.get("code"): return "SHOW"
    return "ANALOGY" if i < n / 3 else "NAME"


def timeline(sid):
    story = json.loads((ROOT / f"content/story/{sid}.json").read_text())
    cs = cues((ROOT / f"web/video/story/{sid}.vtt").read_text())
    steps = story["steps"]; scenes = []; k = 0
    for i, st in enumerate(steps):
        said = norm(" ".join(b["say"] for b in st["beats"]))
        lines = []
        while k < len(cs) and (not lines or norm(cs[k]["text"])[:40] in said):
            if norm(cs[k]["text"])[:40] not in said and lines: break
            lines.append(cs[k]); k += 1
        if not lines: raise SystemExit(f"{sid}: no caption cue matches step {i + 1}")
        scenes.append({"id": f"s{i + 1}", "beat": mood(i, len(steps), st), "lines": lines, "start": lines[0]["start"], "end": lines[-1]["end"]})
    if k != len(cs): raise SystemExit(f"{sid}: {len(cs) - k} caption cues match no step")
    for a, b in zip(scenes, scenes[1:]): a["end"] = b["start"]                 # a scene lasts until the next one starts
    scenes[0]["start"] = 0.0
    dur = float(json.loads((ROOT / f"web/video/story/{sid}.json").read_text())["secs"])
    scenes[-1]["end"] = max(scenes[-1]["end"], dur)
    return {"slug": sid, "title": story.get("title", ""), "duration": dur, "scenes": scenes}


for sid in args:
    out = ROOT / f"web/video/story/{sid}.score.mp3"
    if out.exists() and not FORCE and out.stat().st_mtime > (ROOT / f"web/video/story/{sid}.vtt").stat().st_mtime:
        print(f"{sid}: score is up to date"); continue
    T = timeline(sid)
    with tempfile.TemporaryDirectory() as td:
        tl, wav = Path(td) / "tl.json", Path(td) / "score.wav"
        tl.write_text(json.dumps(T))
        subprocess.run(["uv", "run", "-q", "--with", "numpy", "--with", "scipy", "python", str(ROOT / "site/score.py"), str(tl), str(wav), "cinema", "7"], check=True)
        target = VOICE_LUFS - BELOW
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af", f"equalizer=f=2500:t=q:w=1.2:g=-5,loudnorm=I={target}:TP=-6:LRA=11",
                        "-c:a", "libmp3lame", "-b:a", "64k", "-ar", "44100", str(out)], check=True)
    moods = " ".join(s["beat"][:4] for s in T["scenes"])
    print(f"{sid}: {len(T['scenes'])} scenes, {T['duration']:.0f} s, {target:.0f} LUFS, {out.stat().st_size // 1024} KB -> {out.relative_to(ROOT)}\n  moods: {moods}")
