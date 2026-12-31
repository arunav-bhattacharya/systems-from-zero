"""hear.py words WORK          words.json: each word of each sentence with its start in ms (speech to text, faster-whisper small.en)
hear.py listen WORK VIDEO   the finished sound against the script: words, pauses, place of the speech, levels"""
import difflib, json, os, pathlib, re, subprocess, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor
n = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())
def pcm(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
def model(k):
    from faster_whisper import WhisperModel
    try: return WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=k, local_files_only=True)
    except Exception: return WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=k)      # the first time: it downloads the model


def times(a):
    W, part = a; T = json.load(open(W / "clip/timeline.json")); m = model(3); out = {}; low = []
    for si in range(part, len(T["scenes"]), 4):
        row = []
        for l in T["scenes"][si]["lines"]:
            seg, _ = m.transcribe(pcm(W / "clip/lines" / l["wav"]), word_timestamps=True, language="en", initial_prompt=l["text"])
            h = [(n(w.word), w.start) for g in seg for w in g.words if n(w.word)]; a = [n(w) for w in l["text"].replace("-", " ").split() if n(w)]; t = [None] * len(a)
            for i, j, k in difflib.SequenceMatcher(None, a, [w for w, _ in h], autojunk=False).get_matching_blocks():
                for q in range(k): t[i + q] = h[j + q][1]
            got = [(i, x) for i, x in enumerate(t) if x is not None]; d = l["end"] - l["start"]
            if len(got) < .8 * len(a): low.append((l["text"], " ".join(w for w, _ in h)))
            for i, x in enumerate(t):
                if x is None:                                  # a word that it did not hear gets a place between its neighbours
                    p = max([g for g in got if g[0] < i], default=(-1, 0)); q = min([g for g in got if g[0] > i], default=(len(a), d)); t[i] = p[1] + (q[1] - p[1]) * (i - p[0]) / (q[0] - p[0])
            row.append([[w, round(x * 1000)] for w, x in zip(a, t)] + [["$end", round(d * 1000)]])
        out[si] = row
    return out, low


def words(w):
    W = pathlib.Path(w)
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(times, [(W, k) for k in range(4)]))
    out = {k: v for o, _ in R for k, v in o.items()}; out = [out[i] for i in range(len(out))]; low = [x for _, l in R for x in l]; json.dump(out, open(W / "words.json", "w"))
    print(f"{sum(len(r) - 1 for s in out for r in s)} words with a time"); [print(f"CHECK weak match: {a} | heard: {b}") for a, b in low]


def part(a):
    W, F, k = a; T = json.load(open(W / "clip/timeline.json")); m = model(4); x = pcm(F); out = []
    for s in T["scenes"][k::3]:
        seg, _ = m.transcribe(x[int(s["start"] * 16000):int(s["end"] * 16000)], word_timestamps=True, language="en"); out.append((s["id"], [(w.word, w.start + s["start"]) for g in seg for w in g.words]))
    return out


def listen(w, f):
    W = pathlib.Path(w); T = json.load(open(W / "clip/timeline.json")); N = lambda t: [y for y in (n(q) for q in t.replace("-", " ").split()) if y]
    with ProcessPoolExecutor(3) as ex: H = dict(r for p in ex.map(part, [(W, f, k) for k in range(3)]) for r in p)
    x = pcm(f); db = lambda y: 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-9); same = tot = 0; diff = []; off = []; gaps = []; quiet = []; loud = []
    for s in T["scenes"]:
        A = N(" ".join(l["text"] for l in s["lines"])); B = [k for w, _ in H[s["id"]] for k in N(w)]; m = difflib.SequenceMatcher(None, A, B, autojunk=False)
        same += sum(b.size for b in m.get_matching_blocks()); tot += len(A); diff += [f"  {s['id']}: {' '.join(A[i:j])} -> {' '.join(B[k:l])}" for o, i, j, k, l in m.get_opcodes() if o != "equal"]
        for p, l in enumerate(s["lines"]):
            off.append(min((w for _, w in H[s["id"]]), key=lambda t: abs(t - l["start"]), default=0) - l["start"]); loud.append(db(x[int(l["start"] * 16000):int(l["end"] * 16000)]))
            if p: q = s["lines"][p - 1]; gaps.append(l["start"] - q["end"]); quiet.append(db(x[int((q["end"] + .3) * 16000):int((l["start"] - .15) * 16000)]))
    L = [l for s in T["scenes"] for l in s["lines"]]; print(f"words heard {same} of {tot} = {100 * same / tot:.1f}%   (a number or a name that is only written in another way is fine)"); print("\n".join(diff))
    print(f"pauses {min(gaps):.2f} to {max(gaps):.2f} s; speech against the timeline {min(off):+.2f} to {max(off):+.2f} s"); print(f"speech {min(loud):.0f} to {max(loud):.0f} dB, score alone in the pauses {min(quiet):.0f} to {max(quiet):.0f} dB, peak {20 * np.log10(abs(x).max()):.1f} dB; {60 * tot / sum(l['end'] - l['start'] for l in L):.0f} words a minute inside the sentences")


if __name__ == "__main__": {"words": words, "listen": listen}[sys.argv[1]](*sys.argv[2:])
