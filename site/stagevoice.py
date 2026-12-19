#!/usr/bin/env python3
"""Make the narration audio of the stage of one lesson (the key "stage"), in the Algieba voice.

  python3 site/stagevoice.py conc-03            voice the steps that changed, check them, and write the audio
  python3 site/stagevoice.py conc-03 --check    no new audio: hear each MP3 that is there and compare it with the script
                                                (two listeners, small.en and medium.en; a difference counts when the two agree)

It writes content/stage/<id>/<step>.mp3 (one file for each step) and content/stage/<id>/voice.json (the times of each
beat and each sentence, and the text that each file says). site/build.py copies the MP3 files to web/stage/<id>/ and
puts the times in the lesson as stage.voice. site/validate.py compares voice.json with the script of the record.

The method is the method of the course "AI Engineer from Zero" (redo/pipeline: voice.py, tts_run.py, align.py, tour.py):
  1. One take for each step. The voice reads the full step, because a sentence that is voiced alone has no flow.
  2. The voice is the clone Algieba of the skill my-clone-voices: Qwen3-TTS 1.7B on MLX with its reference clip.
  3. A speech-to-text model (faster-whisper small.en) hears each take and gives each word a time. The words are compared
     with the script. A take that drops or repeats words is made again (two times at most).
  4. Each take is cut into its sentences in the middle of the pause between them. The sentences go on a timeline with
     the pauses of a lecture: 0.55 s after a sentence, 0.75 s after a short one, 0.95 s after a question, 0.75 s between
     two beats, 0.5 s before the first word and 1.3 s after the last one.
  5. Two-pass loudnorm to -16 LUFS, then MP3: one channel, 24 kHz, 48 kbit/s.

The text that the voice says is "voice" of a beat, or "say" when the beat has no "voice". It has no digit and no code.

Needs (all on the Mac of the owner, nothing is sent to a service):
  VOICE_PY  a Python with mlx_audio     (default ~/voice-samples/.venv/bin/python)
  ASR_PY    a Python with faster_whisper (default ~/.cache/afz-redo/asr-venv/bin/python)
  ffmpeg, and the reference clip of the skill (~/.claude/skills/my-clone-voices/refs/algieba.wav)
The takes stay in build/stagevoice/<id>/ (not in git), so a second run voices only the steps with new text.
"""
import difflib, fcntl, hashlib, json, os, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
VOICE_PY = os.environ.get("VOICE_PY", os.path.expanduser("~/voice-samples/.venv/bin/python"))
ASR_PY = os.environ.get("ASR_PY", os.path.expanduser("~/.cache/afz-redo/asr-venv/bin/python"))
REFS = os.environ.get("VOICE_REFS", os.path.expanduser("~/.claude/skills/my-clone-voices/refs"))
VOICE, TTS_MODEL, ASR_MODEL = "algieba", "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16", "small.en"
SR, HOP, QUIET_DB = 24000, 240, -45
LEAD, BEAT_GAP, TAIL, SLACK = 0.5, 0.75, 1.3, 0.12
PIVOTS = ("So", "Now", "But", "Then", "Notice", "Next")
SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'`])")   # the same rule as site/validate.py and site/stage/player.js


def sentences(text):
    return [s.strip() for s in SPLIT.split(re.sub(r"\s+", " ", text.strip())) if s.strip()]


def script(stage):
    """The text that the voice says: for each step, for each beat, its sentences."""
    return [[sentences(b.get("voice") or b["say"]) for b in st["beats"]] for st in stage["steps"]]


def gap_after_sentence(s, nxt=None):
    w = len(re.findall(r"[A-Za-z0-9']+", s))
    g = 0.95 if s.rstrip().endswith("?") else 0.75 if w <= 4 else 0.55
    return g + (0.2 if nxt and nxt.split(" ", 1)[0].strip(",.:") in PIVOTS else 0)


# ---------------------------------------------------------------- words, for the comparison of script and speech
ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
SAME = {"ok": ["okay"], "ms": ["milliseconds"], "putifabsent": ["put", "if", "absent"], "atomicinteger": ["atomic", "integer"],
        # British and American spelling of one spoken word, and words that sound the same (the listener cannot tell them apart)
        "tyre": ["tire"], "tyres": ["tires"], "grey": ["gray"], "colour": ["color"], "colours": ["colors"],
        "traveller": ["traveler"], "travellers": ["travelers"], "theatre": ["theater"], "programme": ["program"],
        "neighbour": ["neighbor"], "neighbours": ["neighbors"], "inn": ["in"], "sonny": ["sunny"], "too": ["to"], "two": ["to"]}


def joined_letters(ts):
    """Letters said one by one ("J D K", "A O T") and an acronym that the listener writes as one word ("JDK") are the
    same. A run of two or more one-letter words is joined."""
    out, run = [], []
    for w in ts + [""]:
        if len(w) == 1: run.append(w); continue
        out += ["".join(run)] if len(run) > 1 else run; run = []
        if w: out.append(w)
    return out


# Words that sound the same. The check does not count one heard for the other; the build and the alignment do not use this.
SOUND = [("write", "right"), ("wait", "weight"), ("cache", "cash"), ("seen", "scene"), ("sync", "sink"), ("byte", "bite"),
         ("flo", "flow"), ("erica", "erika"), ("catalogue", "catalog"), ("main", "maine"), ("whole", "hole"), ("knew", "new"),
         ("their", "there"), ("tea", "t"), ("add", "ad"), ("minnie", "mini"), ("parlour", "parlor"), ("harbour", "harbor"),
         ("cathy", "kathy"), ("zack", "zach"), ("ferry", "fairy"), ("sweet", "suite"), ("hall", "haul"), ("vicky", "vicki"), ("for", "four"), ("by", "buy"), ("no", "know"), ("pair", "pear"), ("peek", "peak")]
SOUND = {frozenset(p) for p in SOUND}


def noise(a, b, at_end):
    """True when a difference between the script words a and the heard words b is the listener's spelling, not a wrong
    word: the same letters with other spaces ("for ever" and "forever", "a JDK" and "ajdk"), words that sound the same,
    or words added after the last word of the step (a listener writes "thank you" into the silence at the end)."""
    if not a and at_end: return True
    if "".join(a) == "".join(b): return True
    return len(a) == len(b) and all(x == y or frozenset((x, y)) in SOUND for x, y in zip(a, b))


def words_of(n):
    if n < 20: return ONES[n]
    if n < 100: return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    for d, name in ((10 ** 9, "billion"), (10 ** 6, "million"), (1000, "thousand"), (100, "hundred")):
        if n >= d: return words_of(n // d) + " " + name + ("" if n % d == 0 else " " + words_of(n % d))


def tokens(text):
    """Lowercase words. A number becomes its words, so "41" and "forty-one" are the same."""
    t = text.lower().replace("%", " percent ").replace("++", " plus plus ").replace("+", " plus ")
    t = re.sub(r"(\d),(\d{3})", r"\1\2", t)
    t = re.sub(r"(\d+)\.(\d+)", lambda m: m.group(1) + " point " + " ".join(ONES[int(c)] for c in m.group(2)), t)
    t = re.sub(r"(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])", " ", t)
    t = re.sub(r"\b\d+\b", lambda m: words_of(int(m.group(0))) if len(m.group(0)) < 10 else m.group(0), t)
    t = re.sub(r"['’]s\b", "", t)
    out = []
    for w in re.findall(r"[a-z0-9]+", t):
        out += SAME.get(w, [w])
    return out


# ---------------------------------------------------------------- the driver (standard library only)
def run(py, *args):
    r = subprocess.run([py, str(pathlib.Path(__file__).resolve()), *map(str, args)])
    return r.returncode


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__.split("\n\n")[1]); sys.exit(2)
    lid, check = args[0], "--check" in sys.argv
    L = json.loads((ROOT / "content/lessons" / f"{lid}.json").read_text())
    if not L.get("stage"):
        sys.exit(f"{lid} has no stage")
    work, out = ROOT / "build/stagevoice" / lid, ROOT / "content/stage" / lid
    work.mkdir(parents=True, exist_ok=True); out.mkdir(parents=True, exist_ok=True)
    S = script(L["stage"])
    takes = [{"id": f"s{i + 1}", "file": f"{i + 1}.mp3", "beats": beats, "text": " ".join(s for b in beats for s in b)} for i, beats in enumerate(S)]
    (work / "takes.json").write_text(json.dumps(takes, indent=1, ensure_ascii=False))
    for t in takes:
        n = len(t["text"].split())
        if re.search(r"\d|[`$%#*]", t["text"]):
            sys.exit(f"step {t['id'][1:]}: the text for the voice has a digit or a symbol. Write a 'voice' for that beat: {t['text'][:90]}")
        if n > 90:
            sys.exit(f"step {t['id'][1:]}: {n} words for the voice (90 at most in one take; make the step shorter)")
    # One speech model at a time on this Mac: a second run waits here. The lock goes away when the run ends.
    lock = open(ROOT / "build/stagevoice/.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("another run of stagevoice.py uses the voice; this run waits for it", flush=True)
        fcntl.flock(lock, fcntl.LOCK_EX)
    if check:
        sys.exit(run(ASR_PY, "--hear", work, out))
    for p in (VOICE_PY, ASR_PY):
        if not os.path.exists(p):
            sys.exit(f"not found: {p} (see the note at the top of site/stagevoice.py)")
    for attempt in range(3):
        if run(VOICE_PY, "--tts", work) != 0:
            sys.exit("the voice did not run")
        code = run(ASR_PY, "--build", work, out)
        if code == 0:
            break
        if code != 3 or attempt == 2:
            sys.exit(f"stopped: the build of the audio failed (code {code}). A bad take is deleted; listen and run again.")
        print("a take was bad, so the voice makes it again", flush=True)
    print(f"audio of {lid} -> {out.relative_to(ROOT)}  ({sum(f.stat().st_size for f in out.glob('*.mp3')) // 1024} KB). "
          f"Now run the generator of the lesson (or site/validate.py) and look at the durations.")


# ---------------------------------------------------------------- worker 1: the voice (run with VOICE_PY)
def tts(work):
    import numpy as np, soundfile as sf
    work = pathlib.Path(work); takes = json.loads((work / "takes.json").read_text()); d = work / "takes"; d.mkdir(exist_ok=True)
    todo = [t for t in takes if not ((d / (t["id"] + ".wav")).exists() and (d / (t["id"] + ".txt")).exists() and (d / (t["id"] + ".txt")).read_text() == t["text"])]
    print(f"{VOICE}: {len(todo)} of {len(takes)} takes to make", flush=True)
    if not todo:
        return
    from mlx_audio.tts.utils import load_model
    ref, ref_text = os.path.join(REFS, VOICE + ".wav"), open(os.path.join(REFS, "ref_text.txt")).read().strip()
    m = load_model(TTS_MODEL)
    for t in todo:
        parts, sr = [], SR
        for r in m.generate(text=t["text"], ref_audio=ref, ref_text=ref_text):
            parts.append(np.array(r.audio, dtype=np.float32).squeeze()); sr = getattr(r, "sample_rate", SR)
        a = np.concatenate(parts); p = d / (t["id"] + ".wav")
        sf.write(str(p) + ".part.wav", a, sr); os.replace(str(p) + ".part.wav", p)   # a take appears only when it is complete
        (d / (t["id"] + ".txt")).write_text(t["text"])
        print(f"  {t['id']}  {len(a) / sr:5.1f} s  {len(t['text'].split())} words", flush=True)


# ---------------------------------------------------------------- worker 2: hear, cut, lay and write (run with ASR_PY)
def load16(path):
    import numpy as np
    return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"],
                                        capture_output=True, check=True).stdout, np.float32)


def hear(model, path):
    """The words that the speech-to-text model hears in a file: [(token, start, end)] with the time of each word, and
    the tokens of the full text. The listener can write one number as two words ("400" and ",000"), so the comparison
    with the script uses the full text, and the times use the words."""
    res, _ = model.transcribe(load16(path), beam_size=5, word_timestamps=True, language="en", condition_on_previous_text=False)
    got, text = [], []
    for r in res:
        text.append(r.text)
        for w in r.words:
            for t in tokens(w.word):
                got.append((t, w.start, w.end))
    return got, tokens(" ".join(text))


def compare(want, got):
    """(ratio, the list of the differences) between the script tokens and the heard tokens."""
    sm = difflib.SequenceMatcher(None, want, got, autojunk=False)
    diffs = [f"script '{' '.join(want[i1:i2]) or '-'}' / heard '{' '.join(got[j1:j2]) or '-'}'"
             for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    return sm, diffs


def quiet_cut(db, lo, hi):
    """The middle of the longest quiet stretch between the frames lo and hi; the quietest frame if there is none."""
    import numpy as np
    lo, hi = max(0, lo), min(len(db), max(hi, lo + 1))
    q = np.where(db[lo:hi] < QUIET_DB)[0]
    if len(q):
        r = max(np.split(q, np.where(np.diff(q) > 1)[0] + 1), key=len)
        return lo + int(r.mean()), len(r) * 10
    return lo + int(np.argmin(db[lo:hi])), 0


def clip(a):
    """One sentence with the silence cut at its two ends. It keeps 30 ms of air before the first sound and 120 ms after
    the last one, with soft edges over that air, so no word ends on a hard cut."""
    import numpy as np
    env = np.convolve(np.abs(a), np.ones(240) / 240, mode="same")
    on = np.where(env > 10 ** (-50 / 20))[0]
    if len(on): a = a[max(0, on[0] - 720): min(len(a), on[-1] + int(.12 * SR))].copy()
    fi, fo = min(len(a) // 4, int(.015 * SR)), min(len(a) // 4, int(.06 * SR))
    if fi: a[:fi] *= np.linspace(0, 1, fi, dtype=np.float32)
    if fo: a[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32) ** 2
    return a


def write_mp3(a, path):
    """Two-pass loudnorm to -16 LUFS, then MP3: one channel, 24 kHz, 48 kbit/s."""
    import soundfile as sf
    with tempfile.TemporaryDirectory() as td:
        w = os.path.join(td, "a.wav"); sf.write(w, a, SR)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", w, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        m = json.loads(r[r.rindex("{"): r.rindex("}") + 1])
        f = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}"
             f":measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", w, "-af", f, "-ar", str(SR), "-ac", "1", "-c:a", "libmp3lame", "-b:a", "48k",
                        "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", str(path)], check=True)


def build(work, out):
    import numpy as np, soundfile as sf
    from faster_whisper import WhisperModel
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    work, out = pathlib.Path(work), pathlib.Path(out)
    takes = json.loads((work / "takes.json").read_text()); model = WhisperModel(ASR_MODEL, device="cpu", compute_type="int8")
    old = json.loads((out / "voice.json").read_text()) if (out / "voice.json").exists() else {"steps": []}
    steps, bad = [], []
    for n, t in enumerate(takes):
        wav = work / "takes" / (t["id"] + ".wav")
        prev = old["steps"][n] if n < len(old["steps"]) else None
        st = os.stat(wav); key = f"{st.st_size}:{int(st.st_mtime)}"
        if prev and prev.get("text") == t["beats"] and prev.get("take") == key and (out / t["file"]).exists():
            steps.append(prev); print(f"  step {n + 1}: up to date, {prev['dur']:.1f} s", flush=True); continue
        a, sr = sf.read(wav, dtype="float32")
        if a.ndim > 1: a = a.mean(axis=1)
        assert sr == SR, sr
        sents = [s for b in t["beats"] for s in b]
        want, owner = [], []
        for i, s in enumerate(sents):
            tk = tokens(s); want += tk; owner += [i] * len(tk)
        got, heard = hear(model, wav); sm, diffs = compare(want, heard)
        first, last, hit = {}, {}, [0] * len(sents)
        for i0, j0, k in difflib.SequenceMatcher(None, want, [g[0] for g in got], autojunk=False).get_matching_blocks():
            for d in range(k):
                si, g = owner[i0 + d], got[j0 + d]
                hit[si] += 1; first.setdefault(si, g[1]); last[si] = max(last.get(si, 0), g[2])
        why = []
        if sm.ratio() < .85: why.append(f"match {sm.ratio():.2f}")
        if len(heard) > 1.2 * len(want): why.append("more words than the script (a repeat?)")
        for i, s in enumerate(sents):
            if hit[i] / max(1, owner.count(i)) < .5: why.append(f"sentence {i + 1} is not heard: {s[:50]}")
        e = np.sqrt(np.convolve(a ** 2, np.ones(2 * HOP) / (2 * HOP), mode="same"))[::HOP]
        db = 20 * np.log10(e + 1e-9); cuts = []
        for i in range(len(sents) - 1):
            share = sum(owner.count(k) for k in range(i + 1)) / max(1, len(want)); dur = len(a) / SR
            e_t, s_t = last.get(i, share * dur - .2), first.get(i + 1, share * dur + .2)
            if s_t < e_t: e_t, s_t = s_t, e_t
            lo, hi = int((e_t - .08) * 100), int((s_t + .08) * 100)
            if hi - lo < 30: lo, hi = int((e_t + s_t) / 2 * 100) - 25, int((e_t + s_t) / 2 * 100) + 25
            f, quiet = quiet_cut(db, lo, hi)
            if quiet == 0 and db[f] > -35: why.append(f"no pause after sentence {i + 1} (quietest {db[f]:.0f} dB)")
            elif quiet < 120: print(f"  CHECK step {n + 1}: only {quiet} ms of quiet after \"{sents[i][-28:]}\"; listen to the join", flush=True)
            cuts.append(f * HOP)
        if any(y <= x for x, y in zip([0] + cuts, cuts)): why.append("cuts out of order")
        if why:
            bad.append((n + 1, why)); os.remove(wav); (work / "takes" / (t["id"] + ".txt")).unlink(missing_ok=True); steps.append(None); continue
        b = [0] + cuts + [len(a)]
        clips = [clip(a[b[i]:b[i + 1]].copy()) for i in range(len(sents))]
        # the timeline of the step
        tt, k, plan, beats = LEAD, 0, [], []
        for bi, bs in enumerate(t["beats"]):
            b0, ss = tt, []
            for j, s in enumerate(bs):
                d = len(clips[k]) / SR + SLACK
                plan.append((tt, clips[k])); ss.append([round(tt, 2), round(d, 2)]); tt += d; k += 1
                if j < len(bs) - 1: tt += gap_after_sentence(s, bs[j + 1])
            beats.append({"t": round(b0, 2), "d": round(tt - b0, 2), "s": ss})
            if bi < len(t["beats"]) - 1: tt += BEAT_GAP
        tt += TAIL
        buf = np.zeros(int((tt + 0.5) * SR), np.float32)
        for start, c in plan:
            i0 = int(start * SR); buf[i0:i0 + len(c)] += c[: len(buf) - i0]
        write_mp3(buf[: int(tt * SR)], out / t["file"])
        sha = hashlib.sha1((out / t["file"]).read_bytes()).hexdigest()[:10]
        steps.append({"file": t["file"], "dur": round(tt, 2), "sha": sha, "take": key, "match": round(sm.ratio(), 3), "beats": beats, "text": t["beats"]})
        print(f"  step {n + 1}: {tt:.1f} s, {len(want)} words, match {sm.ratio():.2f}" + ("".join("\n      differs: " + x for x in diffs)), flush=True)
    for n, why in bad:
        print(f"  BAD step {n}: {'; '.join(why)}", flush=True)
    if bad:
        sys.exit(3)
    for f in out.glob("*.mp3"):
        if f.name not in {s["file"] for s in steps}: f.unlink()   # a step that is no longer there
    v = {"voice": VOICE, "model": TTS_MODEL, "format": "MP3, one channel, 24 kHz, 48 kbit/s, -16 LUFS", "steps": steps}
    (out / "voice.json").write_text(json.dumps(v, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(steps)} steps, {sum(s['dur'] for s in steps):.0f} s in all", flush=True)


def hear_files(work, out):
    """The listen check with no ears: two speech-to-text models hear each MP3. A listener makes errors of its own
    ("lock" as "lot"), and they change from model to model. So each difference of each listener is in the list, and a
    difference counts when the two listeners both do not hear the word of the script at that place."""
    from faster_whisper import WhisperModel
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    work, out = pathlib.Path(work), pathlib.Path(out)
    takes = json.loads((work / "takes.json").read_text())
    names = os.environ.get("ASR_MODELS", ASR_MODEL + ",medium.en").split(",")
    models = [(n, WhisperModel(n, device="cpu", compute_type="int8")) for n in names]
    total = 0
    for n, t in enumerate(takes):
        f = out / t["file"]
        if not f.exists():
            print(f"step {n + 1}: no audio"); total += 1; continue
        want = joined_letters([x for b in t["beats"] for s in b for x in tokens(s)])
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)], capture_output=True, text=True).stdout)
        miss, lines = None, []
        for name, model in models:
            _, got = hear(model, f); got = joined_letters(got); sm, _ = compare(want, got); mine = set()
            lines.append(f"    {name}: {len(got)} words heard, match {sm.ratio():.3f}")
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "equal" or noise(want[i1:i2], got[j1:j2], i1 == len(want)): continue
                mine |= {("ins", i1)} if op == "insert" else set(range(i1, i2))
                lines.append(f"    {name} differs: script '{' '.join(want[i1:i2]) or '-'}' / heard '{' '.join(got[j1:j2]) or '-'}'")
            miss = mine if miss is None else miss & mine
        both = sorted(str(want[i]) if isinstance(i, int) else "an added word" for i in miss)
        total += len(both)
        print(f"step {n + 1}: {t['file']} {dur:.1f} s, {len(want)} script words; the listeners agree on {len(both)} differences" + (f": {', '.join(both)}" if both else ""), flush=True)
        print("\n".join(lines), flush=True)
    print(f"{total} differences")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    if "--tts" in sys.argv: tts(sys.argv[sys.argv.index("--tts") + 1])
    elif "--build" in sys.argv: i = sys.argv.index("--build"); build(sys.argv[i + 1], sys.argv[i + 2])
    elif "--hear" in sys.argv: i = sys.argv.index("--hear"); hear_files(sys.argv[i + 1], sys.argv[i + 2])
    else: main()
