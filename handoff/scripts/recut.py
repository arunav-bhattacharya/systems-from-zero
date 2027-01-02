#!/usr/bin/env python3
"""recut.py ID STEP            lists the pauses of a take (from 150 ms on) with the words between them
recut.py ID STEP T1 T2 ...  cuts the take into its sentences in the middle of the pauses at these seconds (one less than the sentences)
For a step whose sentences end or begin with numbers: align.py can take the stop inside "twenty-four" for the end of the sentence (os-07, step 17). Run it after `cv.py DIR voice`, then `filmq.py time`.
Run it with ~/.cache/afz-redo/asr-venv/bin/python."""
import json, os, pathlib, sys
import numpy as np, soundfile as sf
i, n = sys.argv[1], f"s{int(sys.argv[2]):02d}"; V = pathlib.Path(f"build/films/{i}/voice"); j = next(x for x in json.loads((V / "jobs.json").read_text()) if x["id"] == n); wav = V / "takes" / f"{n}.wav"
a, sr = sf.read(wav, dtype="float32"); a = a if a.ndim == 1 else a.mean(axis=1); H = sr // 100
db = np.array([20 * np.log10(np.sqrt(float((a[k:k + 2 * H] ** 2).mean())) + 1e-9) for k in range(0, len(a) - 2 * H, H)])
P = []; s = None
for k, q in enumerate(list(db < -42) + [False]):
    if q and s is None: s = k
    if not q and s is not None:
        if k - s >= 15 and s > 0: P.append(((s + k) / 200, (k - s) * 10))
        s = None
if len(sys.argv) < 4:
    from faster_whisper import WhisperModel
    m = WhisperModel("medium.en", device="cpu", compute_type="int8", cpu_threads=6); b = [0] + [p for p, _ in P] + [len(a) / sr]
    for k in range(len(b) - 1):
        x = a[int(b[k] * sr):int(b[k + 1] * sr)]; x = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32); z = np.zeros(8000, np.float32)
        print(f"{b[k]:6.2f}", f"pause {P[k - 1][1]} ms" if k else "start       ", "|", "".join(t.text for t in m.transcribe(np.concatenate([z, x, z]), beam_size=5, language="en")[0]).strip())
    print(len(j["segs"]), "sentences:", *[f"\n   {t['text']}" for t in j["segs"]]); sys.exit()
T = [min(P, key=lambda p: abs(p[0] - float(t)))[0] for t in sys.argv[3:]]; assert len(T) == len(j["segs"]) - 1 and sorted(set(T)) == T, (T, len(j["segs"]))
c = [int(t * sr) for t in T]; b = [0] + c + [len(a)]; G = V / "segs"; G.mkdir(exist_ok=True); st = os.stat(wav)
raw = sf.read(wav, dtype="float32")[0]
for k, t in enumerate(j["segs"]): sf.write(G / f"{t['id']}.wav", raw[b[k]:b[k + 1]], sr)
(G / f"{n}.json").write_text(json.dumps({"text": j["text"], "size": st.st_size, "mtime": int(st.st_mtime), "segs": [t["id"] for t in j["segs"]], "cuts": T, "bad": [], "moved": [], "unsure": [], "release": [], "by": "recut.py"}, indent=1))
print(n, "cut at", T)
