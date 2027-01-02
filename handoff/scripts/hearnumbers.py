#!/usr/bin/env python3
"""hearnumbers.py ID...: hears each sentence of a film that has a number, alone, and prints where the heard numbers are not the spoken ones (hearfilm.py leaves numbers out).
A number at the end of a sentence that is not heard often stands at the start of the next one: the cut between the two is at the wrong pause (os-07, step 17). Then record this step again.
Run it with ~/.cache/afz-redo/asr-venv/bin/python, after voice and time. A hit is a hint: listen to the sentence again with a larger model."""
import json, pathlib, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
U = {w: n for n, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
U |= {w: 10 * n for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}; M = {"hundred": 100, "thousand": 1000, "million": 10 ** 6, "billion": 10 ** 9}
def total(s):
    """All digits of a text as one string, and words as digits: 'twelve hundred' and '1,200' are the same."""
    s = re.sub(r"(?<=\d)[, ](?=\d{3}\b)", "", s.lower()).replace("-", " "); out = []; cur = None; big = 0
    def end():
        nonlocal cur, big
        if cur is not None or big: out.append(str(big + (cur or 0)))
        cur, big = None, 0
    for t in re.findall(r"\d+(?:\.\d+)?|[a-z]+|[.,:;!?]", s):
        if t in U: 
            n = U[t]
            if cur is not None and not (cur % 100 >= 20 and n < 10 and cur % 10 == 0 or cur >= 100 and cur % 100 == 0): end()
            cur = (cur or 0) + n
        elif re.fullmatch(r"\d+", t):
            if cur is not None: end()
            cur = int(t)
        elif t in M and (cur is not None or big):
            if t == "hundred": cur = (cur or 1) * 100
            else: big += (cur or 1) * M[t]; cur = None
        elif t in ("and",) and cur is not None and cur % 100 == 0 and cur: continue
        else: end()
    end(); return [x for x in out if int(x) > 9]      # small numbers are words of the daily language
m = None
for i in sys.argv[1:]:
    p = pathlib.Path(f"build/films/{i}/clip/timeline.json"); n = bad = 0
    if not p.exists(): print(i, "has no sound files here"); continue
    m = m or WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4)
    for s in json.loads(p.read_text())["scenes"]:
        for k, l in enumerate(s["lines"], 1):
            a = total(l["text"]); last = re.findall(r"[a-z]+", l["text"].lower())[-1:]; small = last[0] in U and U[last[0]] < 10 and not a; f = f"build/films/{i}/clip/lines/{l['wav']}"
            if not a and not small: continue
            x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], capture_output=True).stdout, np.float32)
            if x.size < 1600: print(i, "no sound file; the lines went after the render"); break
            h = " ".join(z.text.strip() for z in m.transcribe(x, beam_size=1, language="en")[0]); n += 1
            if small and re.findall(r"[a-z]+|\d+", h.lower())[-1:] not in ([last[0]], [str(U[last[0]])]): bad += 1; print(f"{i} {s['id']}.{k} ends with {last[0]}, heard: {h}", flush=True)
            if total(h) != a: bad += 1; print(f"{i} {s['id']}.{k} spoken {a}, heard {total(h)}: {h}", flush=True)
        else: continue
        break
    print(f"{i}: {n} sentences with a number, {bad} to look at", flush=True)
