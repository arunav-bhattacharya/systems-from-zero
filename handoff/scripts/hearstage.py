#!/usr/bin/env python3
"""hearstage.py ID...: hears the voice of the lesson diagram (content/stage/ID/N.mp3) and prints each place where the heard words are not the written ones.
A number in digits or a name in another spelling is fine. A technical word that is heard as something else is not: then the voice said it wrong.
Run it with ~/.cache/afz-redo/asr-venv/bin/python (the Mac). About 2 seconds for each step."""
import difflib, json, pathlib, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=6)
w = lambda s: re.findall(r"[a-z0-9]+", s.lower().replace("’", "").replace("'", ""))
for i in sys.argv[1:]:
    for n, s in enumerate(json.load(open(f"content/lessons/{i}.json"))["stage"]["steps"], 1):
        f = pathlib.Path(f"content/stage/{i}/{n}.mp3")
        if not f.exists(): print(i, n, "no voice"); continue
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
        says = lambda o: ([o.get("voice") or o["say"]] if "say" in o else []) + [q for v in o.values() for q in says(v)] if isinstance(o, dict) else [q for v in o for q in says(v)] if isinstance(o, list) else []
        a, b = w(" ".join(says(s))), w(" ".join(q.text for q in m.transcribe(x, beam_size=5, language="en")[0]))
        d = [f"{' '.join(a[p:q]) or '-'} -> {' '.join(b[r:t]) or '-'}" for k, p, q, r, t in difflib.SequenceMatcher(None, a, b, False).get_opcodes() if k != "equal"]
        d = [x for x in d if x.split(" -> ")[0].replace(" ", "") != x.split(" -> ")[1].replace(" ", "")]
        print(i, n, len(a), "words;", " | ".join(d) or "all heard", flush=True)
