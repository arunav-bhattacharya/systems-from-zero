#!/usr/bin/env python3
"""Make the "Listen to this lesson" audio of one lesson, in the Algieba voice.

  python3 site/listenvoice.py conc-03          voice the paragraphs that changed, check them, and join the track
  python3 site/listenvoice.py conc-03 --check  no new audio: two listeners hear each paragraph and compare it with the script

The script is content/listen/<id>.json: one chapter for each part of the page, each chapter a list of paragraphs
(one take each, 90 words at most, no digit and no code symbol). The method and the voice are the ones of the stage
(site/stagevoice.py): one take for each paragraph, a speech-to-text check of each take, a bad take made again, the
sentences laid out with the pauses of a lecture. This script gives stagevoice.py the paragraphs as its "steps", then joins
the paragraph files into one track:
  - 0.6 s between two paragraphs of a chapter, 1.4 s between two chapters,
  - one loudnorm pass on the full track (-16 LUFS), MP3: one channel, 24 kHz, 48 kbit/s.
It writes content/listen/<id>.mp3 and content/listen/<id>.audio.json (the duration, the start of each chapter, the text).
site/build.py copies the MP3 to web/audio/<id>.mp3 and puts the times in the lesson as "listen".
The takes and the paragraph files stay in build/listenvoice/<id>/ (not in git), so a second run voices only what changed.
"""
import hashlib, json, os, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import stagevoice as SV   # noqa: E402  (the voice, the check and the MP3 writer)

PARA_GAP, CHAPTER_GAP, LEAD, TAIL = 0.6, 1.4, 0.4, 1.2


def takes_of(script):
    takes, owner = [], []
    for ci, ch in enumerate(script["chapters"]):
        for p in ch["paras"]:
            n = len(takes) + 1
            if len(p.split()) > 90 or re.search(r"\d|[`$%#*]", p):
                sys.exit(f"chapter {ci + 1}, paragraph {n}: over 90 words, or a digit or a symbol: {p[:80]}")
            takes.append({"id": f"p{n}", "file": f"{n}.mp3", "beats": [SV.sentences(p)], "text": p}); owner.append(ci)
    return takes, owner


def join(work, lid):
    """Run with ASR_PY (numpy and soundfile): the paragraph files become one track."""
    import numpy as np
    work = pathlib.Path(work); script = json.loads((ROOT / "content/listen" / f"{lid}.json").read_text())
    takes, owner = takes_of(script); parts = work / "parts"; v = json.loads((parts / "voice.json").read_text())
    buf, chapters, t = [np.zeros(int(LEAD * SV.SR), np.float32)], [], LEAD
    for i, (tk, st) in enumerate(zip(takes, v["steps"])):
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(parts / tk["file"]), "-ar", str(SV.SR), "-ac", "1", "-f", "f32le", "-"],
                                         capture_output=True, check=True).stdout, np.float32)
        a = a[int((SV.LEAD - 0.05) * SV.SR): len(a) - int((SV.TAIL - 0.1) * SV.SR)]   # the lead and tail of a step file
        if i == 0 or owner[i] != owner[i - 1]:
            if i: buf.append(np.zeros(int((CHAPTER_GAP - PARA_GAP) * SV.SR), np.float32)); t += CHAPTER_GAP - PARA_GAP
            chapters.append({"h": script["chapters"][owner[i]]["h"], "t": round(t, 2)})
        buf.append(a); t += len(a) / SV.SR
        buf.append(np.zeros(int(PARA_GAP * SV.SR), np.float32)); t += PARA_GAP
    buf.append(np.zeros(int((TAIL - PARA_GAP) * SV.SR), np.float32))
    track = np.concatenate(buf); out = ROOT / "content/listen" / f"{lid}.mp3"
    SV.write_mp3(track, out)
    meta = {"voice": SV.VOICE, "model": SV.TTS_MODEL, "format": "MP3, one channel, 24 kHz, 48 kbit/s, -16 LUFS",
            "dur": round(len(track) / SV.SR, 2), "sha": hashlib.sha1(out.read_bytes()).hexdigest()[:10],
            "text": hashlib.sha1(json.dumps(script["chapters"]).encode()).hexdigest()[:10], "chapters": chapters}
    (ROOT / "content/listen" / f"{lid}.audio.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print(f"{lid}: {meta['dur'] / 60:.1f} min, {len(chapters)} chapters, {out.stat().st_size // 1024} KB -> {out.relative_to(ROOT)}")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__.split("\n\n")[1]); sys.exit(2)
    lid = args[0]
    script = json.loads((ROOT / "content/listen" / f"{lid}.json").read_text())
    takes, _ = takes_of(script)
    work = ROOT / "build/listenvoice" / lid; parts = work / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    (work / "takes.json").write_text(json.dumps(takes, indent=1, ensure_ascii=False))
    me = str(pathlib.Path(SV.__file__).resolve())
    run = lambda py, *a: subprocess.run([py, me, *map(str, a)]).returncode
    if "--check" in sys.argv:
        sys.exit(run(SV.ASR_PY, "--hear", work, parts))
    for attempt in range(3):
        if run(SV.VOICE_PY, "--tts", work) != 0:
            sys.exit("the voice did not run")
        code = run(SV.ASR_PY, "--build", work, parts)
        if code == 0:
            break
        if code != 3 or attempt == 2:
            sys.exit(f"stopped: the build of the audio failed (code {code}). A bad take is deleted; listen and run again.")
        print("a take was bad, so the voice makes it again", flush=True)
    sys.exit(subprocess.run([SV.ASR_PY, str(pathlib.Path(__file__).resolve()), "--join", str(work), lid]).returncode)


if __name__ == "__main__":
    if "--join" in sys.argv:
        i = sys.argv.index("--join"); join(sys.argv[i + 1], sys.argv[i + 2])
    else:
        main()
