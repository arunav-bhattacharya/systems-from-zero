#!/usr/bin/env python3
"""hearfilm.py ID [A B]: hears each sentence of a film alone (after voice and time, before the render) and prints where the heard words are not the spoken ones (the key "say" of story.json counts).
Numbers in digits are left out. A technical word that is heard as something else: give it a spoken form in "say", and record this step again. A B: only the part A of B (1 2 and 2 2 side by side take half the time).
Run it with ~/.cache/afz-redo/asr-venv/bin/python (the Mac)."""
import difflib, json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
i = sys.argv[1]; a, b = (int(x) for x in sys.argv[2:4]) if len(sys.argv) > 3 else (1, 1)
m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4); w = lambda s: re.findall(r"[a-z0-9]+", s.lower().replace("’", "").replace("'", ""))
say = json.load(open(f"videos/films/{i}/story.json")).get("say") or {}; L = [(s["id"], k, l) for s in json.load(open(f"build/films/{i}/clip/timeline.json"))["scenes"] for k, l in enumerate(s["lines"], 1)][a - 1::b]
for s, k, l in L:
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f"build/films/{i}/clip/lines/{l['wav']}", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32); t = l["text"]
    for p, q in say.items(): t = t.replace(p, q)
    if x.size < 1600: sys.exit(f"{s}.{k}: no sound file; do not run this while `time` runs, it cuts the lines again")
    p, q = w(t), w(" ".join(z.text for z in m.transcribe(x, beam_size=1, language="en")[0]))
    d = [f"{' '.join(p[c:d])} -> {' '.join(q[e:f])}" for o, c, d, e, f in difflib.SequenceMatcher(None, p, q, False).get_opcodes() if o != "equal" and not re.search(r"\d", " ".join(q[e:f])) and "".join(p[c:d]) != "".join(q[e:f])]
    if d: print(f"{s}.{k}", " | ".join(d), flush=True)
print("heard", len(L), "sentences")
