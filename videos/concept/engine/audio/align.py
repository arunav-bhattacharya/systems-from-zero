#!/usr/bin/env python3
"""Cut each voiced take back into its sentences.
Run with the speech-to-text venv:  ~/.cache/afz-redo/asr-venv/bin/python redo/pipeline/align.py JOBS.json TAKES_DIR SEGS_DIR
  JOBS.json   takes from voice.takes(): {"id", "text", "segs": [{"id", "text", ...}]}
  TAKES_DIR   <take id>.wav from tts_run.py
  SEGS_DIR    writes <sentence id>.wav for every sentence, and <take id>.json (what was cut, and where)
Speech-to-text (faster-whisper small.en, from the local cache) gives each word a time. The words are matched to the script,
and each cut goes in the middle of the longest quiet stretch between two sentences, so no word loses its last sound.
A quiet stretch under 200 ms can be the stop before a "p", "b" or "k" inside a word, so each side of such a cut is heard
alone (the edge test of joincheck.py). If a word moved across, the other dips near the gap are tried; if none is clean,
the cut stays and a CHECK line asks for a listen (the voice ran the two sentences on: voice the take again).
To cut one take again with this test, delete its <take id>.json in SEGS_DIR and run align again (no new voicing).
A take that drops or repeats words is bad: its WAV and .txt are deleted so the next tts run voices it again, and the
script exits with code 3. A take whose cut is up to date is skipped: the same text and WAV, the same sentence ids (they
are numbered across a whole paragraph, so an edit before a take moves its ids), and sentence clips that add up to the take.
Every check is also scored on the words that are not numbers, and the kinder score counts: the script says "fifteen
fifty" where Whisper writes "1,550" (one thousand five hundred fifty), or "forty" where it writes "$40", so a take
full of numbers can look wrong when it is right. A repeat or a dropped sentence still shows in the other words.

Set the venv up once, offline, from the uv cache:
  uv venv --offline --python 3.13 ~/.cache/afz-redo/asr-venv
  uv pip install --offline --python ~/.cache/afz-redo/asr-venv/bin/python faster-whisper==1.2.1 soundfile"""
import difflib, json, os, re, subprocess, sys
import numpy as np, soundfile as sf

os.environ.setdefault("HF_HUB_OFFLINE", "1")
SR, HOP = 24000, 240   # 10 ms frames
QUIET_DB = -45

ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
# number words, and the units Whisper adds to a bare amount ("payments of forty" comes back as "$40")
NUMW = set(ONES) | set(TENS[2:]) | {"hundred", "thousand", "million", "billion", "trillion", "point", "oh", "and",
                                     "dollar", "dollars", "cent", "cents", "percent"}
MIN_TEXT = 8   # score without the numbers only when a take has at least this many other words
ORD = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def words_of(n):
    """An integer as English words, the way the script spells numbers out."""
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    for d, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= d: return words_of(n // d) + " " + name + ("" if n % d == 0 else " " + words_of(n % d))


def ordinal(w):
    last = w.split()[-1]
    o = ORD.get(last) or (last[:-1] + "ieth" if last.endswith("y") else last + "th")
    return " ".join(w.split()[:-1] + [o])


# Whisper's spelling -> the script's tokens. The script says "Open A I" (open, ai); Whisper writes "OpenAI" or "Olama".
SAME = {"openai": ["open", "ai"], "olama": ["ollama"]}
MONTHS = "january|february|march|april|may|june|july|august|september|october|november|december"


def year_words(y):
    if 2000 <= y < 2010: return words_of(y)
    if y % 100 == 0: return words_of(y // 100) + " hundred"
    return words_of(y // 100) + " " + ("oh " + ONES[y % 100] if y % 100 < 10 else words_of(y % 100))


def tokens(text):
    """Lowercase words, numbers spelled out, letter runs joined (A P I and API both become api)."""
    t = text.lower().replace("%", " percent ").replace("&", " and ")
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    # money, as the script says it: $0.10 is "ten cents", $2 is "two dollars", $2 million is "two million dollars"
    t = re.sub(r"\$0?\.(\d\d)\b", lambda m: f" {int(m.group(1))} cents ", t)
    t = re.sub(r"\$(\d+)\.(\d\d)\b", lambda m: f" {m.group(1)} dollars {int(m.group(2))} cents ", t)
    t = re.sub(r"\$(\d+(?:\.\d+)?)(\s+(?:thousand|million|billion|trillion))?",
               lambda m: f" {m.group(1)}{m.group(2) or ''} {'dollar' if m.group(1) == '1' else 'dollars'} ", t)
    # a year after a month or "in": 2026 is "twenty twenty-six", 2005 is "two thousand five"
    t = re.sub(r"\b(" + MONTHS + r"|in|since|by|until|from|before|after|year)\s+(19|20)(\d\d)\b",
               lambda m: m.group(1) + " " + year_words(int(m.group(2) + m.group(3))), t)
    t = re.sub(r"(\d+)\.(\d+)",lambda m: m.group(1) + " point " + " ".join(ONES[int(c)] for c in m.group(2)), t)
    t = re.sub(r"\b(\d+)(st|nd|rd|th)\b", lambda m: ordinal(words_of(int(m.group(1)))), t)
    t = re.sub(r"(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])", " ", t)            # W01D2 is said "w zero one d two"
    t = re.sub(r"\b0\d+\b", lambda m: " ".join(ONES[int(c)] for c in m.group(0)), t)   # a leading zero: digit by digit
    t = re.sub(r"\b\d+\b", lambda m: words_of(int(m.group(0))) if len(m.group(0)) < 10 else m.group(0), t)
    t = re.sub(r"['’]s\b", "", t)                     # "Open A I's" and "OpenAI's" both lose the 's
    t = re.sub(r"[,;:!?.](?=\s|$)", " | ", t)        # clause punctuation ends a letter run: "S D K, a" is sdk, a
    out, run = [], []
    for w in re.findall(r"[a-z0-9]+|\|", t) + [""]:
        if len(w) == 1 and w != "|": run.append(w); continue
        if run: out += ["".join(run)] if len(run) > 1 else run; run = []
        if w and w != "|": out += SAME.get(w, [w])
    return out


def load16(path):
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32)


def quiet_cut(db, lo, hi):
    """The middle of the longest run of quiet frames between lo and hi (frame indices); the quietest frame if none."""
    lo, hi = max(0, lo), min(len(db), max(hi, lo + 1))
    q = np.where(db[lo:hi] < QUIET_DB)[0]
    if len(q):
        runs = np.split(q, np.where(np.diff(q) > 1)[0] + 1)
        r = max(runs, key=len); return lo + int(r.mean()), len(r) * 10
    return lo + int(np.argmin(db[lo:hi])), 0


def dips(db, lo, hi):
    """Places where the voice dips between frames lo and hi, quietest first: the middle of each stretch within 3 dB of a
    local low (3-frame mean). A real sentence gap can be a shallow dip (-30 dB) when the voice runs two sentences on."""
    lo, hi = max(1, lo), min(len(db) - 1, hi)
    s = np.convolve(db, np.ones(3) / 3, mode="same")
    out = {}
    for f in range(lo, hi):
        if s[f] <= s[f - 1] and s[f] < s[f + 1] and s[f] < -28:
            l = r = f
            while l > lo and s[l - 1] < s[f] + 3: l -= 1
            while r < hi - 1 and s[r + 1] < s[f] + 3: r += 1
            out.setdefault((l + r) // 2, s[f])
    return [f for f, _ in sorted(out.items(), key=lambda x: x[1])]


def past_release(db, f, run):
    """A final stop ("except.", "M C P.") ends in a quiet closure, then a faint release. Whisper can hear the release as the
    start of the next word, so the closure becomes the quiet run that is cut, and the release opens the next sentence
    (w09d6 buys_06: the cut at 8.19 s, the "t" at 8.27 s, the real pause 8.32 to 8.56 s). If only faint sound (under
    -30 dB, at most 150 ms) follows the cut's quiet run and a longer pause comes after it, cut in that pause instead.
    Returns (frame, quiet ms)."""
    j = f
    while j < len(db) and db[j] < QUIET_DB: j += 1        # the end of the quiet run that holds the cut
    k = j
    while k < min(len(db), j + 15):
        if db[k] >= -30: return f, run                    # a loud frame: a word, not a release
        if db[k] < QUIET_DB:
            m = k
            while m < len(db) and db[m] < QUIET_DB: m += 1
            if (m - k) * 10 >= max(100, 2 * run): return (k + m) // 2, (m - k) * 10
            k = m
        else: k += 1
    return f, run


SURE = 20   # a quiet run of 200 ms or more is the gap between sentences; a shorter one can be a stop inside a word


def align(model, take, wav):
    a, sr = sf.read(wav, dtype="float32")
    if a.ndim > 1: a = a.mean(axis=1)
    assert sr == SR, sr
    segs = take["segs"]
    want, owner = [], []
    for i, s in enumerate(segs):
        tk = tokens(s["text"]); want += tk; owner += [i] * len(tk)
    res, _ = model.transcribe(load16(wav), beam_size=5, word_timestamps=True, language="en", condition_on_previous_text=False)
    words = [w for r in res for w in r.words]
    got, gw = [], []
    for k, w in enumerate(words):
        for t in tokens(w.word): got.append(t); gw.append(k)
    def score(keep):
        """Match the kept script words to the kept heard words: (ratio, heard/script words, hits and size per sentence,
        first and last heard time per sentence)."""
        wi = [i for i, t in enumerate(want) if keep(t)]; gi = [j for j, t in enumerate(got) if keep(t)]
        sm = difflib.SequenceMatcher(None, [want[i] for i in wi], [got[j] for j in gi], autojunk=False)
        hit, size, first, last = [0] * len(segs), [0] * len(segs), {}, {}
        for i in wi: size[owner[i]] += 1
        for i0, j0, n in sm.get_matching_blocks():
            for d in range(n):
                si, w = owner[wi[i0 + d]], words[gw[gi[j0 + d]]]
                hit[si] += 1; first.setdefault(si, w.start); last[si] = max(last.get(si, 0), w.end)
        return sm.ratio(), len(gi) / max(1, len(wi)), hit, size, first, last
    ratio_all, extra, hit, size, first, last = score(lambda t: True)
    per = [hit[i] / max(1, size[i]) for i in range(len(segs))]
    ratio = ratio_all
    if sum(t not in NUMW for t in want) >= MIN_TEXT:      # the same checks on the words that are not numbers
        r2, x2, hit2, size2, first2, last2 = score(lambda t: t not in NUMW)
        ratio, extra = max(ratio, r2), min(extra, x2)
        per = [max(p, hit2[i] / size2[i]) if size2[i] else p for i, p in enumerate(per)]
        for si in first2:                                   # times for a sentence only the second pass heard
            if si not in first: first[si], last[si] = first2[si], last2[si]
    bad = []
    if ratio < .85: bad.append(f"match {ratio:.2f}")
    if extra > 1.2: bad.append(f"{extra:.2f}x the words (a repeat?)")
    for i, p in enumerate(per):
        if p < .5 and owner.count(i) > 2: bad.append(f"sentence {i} heard {p:.0%}: {segs[i]['text'][:50]}")
    # energy per 10 ms frame (20 ms window)
    e = np.sqrt(np.convolve(a ** 2, np.ones(2 * HOP) / (2 * HOP), mode="same"))[::HOP]
    db = 20 * np.log10(e + 1e-9)
    dur = len(a) / SR; cuts = []; moved, unsure, release = [], [], []
    from joincheck import toks, unit, same, start_ok   # the edge test that joincheck.py runs on the built lesson

    def hear(lo, hi):
        """The words in a[lo:hi] heard alone, with 0.5 s of silence around them."""
        x = a[max(0, lo):hi]
        x = np.interp(np.arange(0, len(x), SR / 16000), np.arange(len(x)), x).astype(np.float32)
        r, _ = model.transcribe(np.concatenate([np.zeros(8000, np.float32), x, np.zeros(8000, np.float32)]),
                                language="en", beam_size=5)
        return toks(" ".join(s.text.strip() for s in r))

    def clean(i, f):
        """A cut at frame f leaves sentence i ending on its last word and sentence i + 1 starting on its first."""
        c, prev = f * HOP, cuts[-1] if cuts else 0
        return same(unit(toks(segs[i]["text"]), True), hear(max(prev, c - 3 * SR), c), True) and \
            start_ok(toks(segs[i + 1]["text"]), hear(c, c + 3 * SR))

    for i in range(len(segs) - 1):
        # the gap between this sentence's last heard word and the next one's first; guess by word share if unheard
        share = sum(owner.count(k) for k in range(i + 1)) / max(1, len(want))
        e_t = last.get(i, share * dur - .2); s_t = first.get(i + 1, share * dur + .2)
        if s_t < e_t: e_t, s_t = s_t, e_t
        lo, hi = int((e_t - .08) * 100), int((s_t + .08) * 100)
        if hi - lo < 30: lo, hi = int((e_t + s_t) / 2 * 100) - 25, int((e_t + s_t) / 2 * 100) + 25
        f, run = quiet_cut(db, lo, hi)
        g, run2 = past_release(db, f, run)
        if g != f: release.append([i, round((g - f) / 100, 2)]); f, run = g, run2
        # a short dip is still a gap between words; only a voice that never drops between the sentences is bad
        if run == 0 and db[f] > -35: bad.append(f"no pause after sentence {i} (quietest {db[f]:.0f} dB)")
        # A short quiet run can be the stop before a "p", "b" or "k" inside a word: Whisper's word times are coarse, and
        # a voice that runs two sentences on leaves only a shallow dip between them. Hear both sides of such a cut; if a
        # word moved across, try the other dips near the gap, quietest first. With no clean dip, the take is bad: the voice says it again.
        elif run < SURE * 10 and not clean(i, f):
            for g in dips(db, int((e_t - .35) * 100), int((s_t + .35) * 100)):
                if g != f and g * HOP > (cuts[-1] if cuts else 0) + SR // 10 and clean(i, g):
                    moved.append([i, round((g - f) / 100, 2)]); f = g; break
            else:
                unsure.append(i); bad.append(f"no clean cut after sentence {i} (... {segs[i]['text'][-24:]}): a word is split or sits in the next sentence")
        cuts.append(f * HOP)
    if any(b <= a_ for a_, b in zip([0] + cuts, cuts)): bad.append("cuts out of order")
    return a, cuts, {"match": round(ratio, 3), "match_all": round(ratio_all, 3), "heard": [round(p, 2) for p in per], "bad": bad,
                     "moved": moved, "unsure": unsure, "release": release}


def fresh(take, wav, meta, segs_dir, key):
    """The cut on disk belongs to this take as it is now. Sentence ids shift when an earlier take of the paragraph gains or
    loses a sentence; the clips under the new ids then exist but hold the wrong audio (w14d4 played one sentence twice)."""
    if not os.path.exists(meta): return False
    m = json.load(open(meta)); ids = [s["id"] for s in take["segs"]]
    if any(m.get(k) != v for k, v in key.items()) or ("segs" in m and m["segs"] != ids): return False
    clips = [os.path.join(segs_dir, i + ".wav") for i in ids]
    if not all(os.path.exists(c) for c in clips): return False
    return sum(sf.info(c).frames for c in clips) == sf.info(wav).frames   # also catches an old meta with no ids


def main():
    jobs_path, takes_dir, segs_dir = sys.argv[1:4]
    os.makedirs(segs_dir, exist_ok=True)
    model, todo, bad = None, json.load(open(jobs_path)), []
    done = 0
    for take in todo:
        wav = os.path.join(takes_dir, take["id"] + ".wav"); meta = os.path.join(segs_dir, take["id"] + ".json")
        if not os.path.exists(wav): bad.append((take["id"], ["not voiced"])); continue
        st = os.stat(wav); key = {"text": take["text"], "size": st.st_size, "mtime": int(st.st_mtime)}
        if fresh(take, wav, meta, segs_dir, key): continue
        if model is None:
            from faster_whisper import WhisperModel
            model = WhisperModel("small.en", device="cpu", compute_type="int8")
        a, cuts, rep = align(model, take, wav)
        if rep["bad"]:
            bad.append((take["id"], rep["bad"]))
            for ext in (".wav", ".txt"):
                if os.path.exists(os.path.join(takes_dir, take["id"] + ext)): os.remove(os.path.join(takes_dir, take["id"] + ext))
            continue
        b = [0] + cuts + [len(a)]
        for i, s in enumerate(take["segs"]):
            sf.write(os.path.join(segs_dir, s["id"] + ".wav"), a[b[i]:b[i + 1]], SR)
        json.dump(dict(key, segs=[s["id"] for s in take["segs"]], cuts=[round(c / SR, 3) for c in cuts], **rep), open(meta, "w"), indent=1)
        for i, d in rep["release"]: print(f"  release {take['id']} cut {i} by {d:+.2f} s: past a faint stop release", flush=True)
        for i, d in rep["moved"]: print(f"  moved {take['id']} cut {i} by {d:+.2f} s: a word sat across it", flush=True)
        done += 1
        if done % 10 == 0: print(f"  aligned {done} takes", flush=True)
    print(f"aligned {done} takes, {len(todo) - done - len(bad)} up to date, {len(bad)} bad", flush=True)
    for tid, why in bad: print(f"  BAD {tid}: {'; '.join(why)}", flush=True)
    sys.exit(3 if bad else 0)


if __name__ == "__main__":
    main()
