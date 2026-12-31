"""speak.py tts VOICE_DIR REFS VOICE   one WAV for each take of jobs.json, in the cloned voice (Qwen3-TTS 1.7B on MLX)
speak.py clips WORK                 the sentences at one pace -> clip/lines/*.wav and clip/timeline.json
A finished take stays while its text is the same, so a run can stop and go on."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, time
import numpy as np, soundfile as sf
SR = 24000


def end_db(a, sr):
    """How loud the last 60 ms of voice are, in dB against the loud parts of the take. The voice sometimes stops before its last sound
    ("hours" ends as "our"); then this value is near 0. A natural end is under -14."""
    n = int(.02 * sr); e = np.array([20 * np.log10(np.sqrt((a[i:i + n] ** 2).mean()) + 1e-7) for i in range(0, len(a) - n + 1, n)]); k = np.where(e > -70)[0]
    return float(e[max(0, k[-1] - 2):k[-1] + 1].max() - np.percentile(e[e > -60], 80)) if len(k) and (e > -60).any() else 0.0


def tts(d, refs, voice):
    d = pathlib.Path(d); out = d / "takes"; out.mkdir(exist_ok=True); J = json.load(open(d / "jobs.json"))
    todo = [j for j in J if not (out / f"{j['id']}.wav").exists() or not (out / f"{j['id']}.txt").exists() or (out / f"{j['id']}.txt").read_text() != j["text"]]
    print(f"  {voice}: {len(todo)} of {len(J)} takes to make", flush=True)
    if not todo: return
    from mlx_audio.tts.utils import load_model
    m = load_model("mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16"); ref = os.path.join(refs, voice + ".wav"); t0 = time.time()
    txt = next(p for p in (pathlib.Path(refs) / f"{voice}.txt", pathlib.Path(refs) / "ref_text.txt") if p.exists()).read_text().strip()
    for n, j in enumerate(todo, 1):
        best = None
        for k in range(4):      # a take whose last sound is cut is made again, and the one with the softest end stays
            parts, sr = [], SR
            for r in m.generate(text=j["text"], ref_audio=ref, ref_text=txt): parts.append(np.array(r.audio, dtype=np.float32).squeeze()); sr = getattr(r, "sample_rate", SR)
            a = np.concatenate(parts); e = end_db(a, sr); best = min(best or (e, a), (e, a), key=lambda x: x[0])
            if e <= -12: break
        a = best[1]; p = out / f"{j['id']}.wav"; sf.write(str(p) + ".part.wav", a, sr); os.replace(str(p) + ".part.wav", p); p.with_suffix(".txt").write_text(j["text"])
        print(f"  {j['id']}: {len(a) / sr:.0f} s ({n} of {len(todo)}, {time.time() - t0:.0f} s)", flush=True)


def clip(p):
    """One sentence, silence cut at both ends: 30 ms of air before the first sound, 120 ms after the last one, soft edges."""
    a, sr = sf.read(p, dtype="float32"); assert sr == SR, sr
    if a.ndim > 1: a = a.mean(axis=1)
    on = np.where(np.convolve(np.abs(a), np.ones(240) / 240, mode="same") > 10 ** (-50 / 20))[0]
    if len(on): a = a[max(0, on[0] - 720): min(len(a), on[-1] + int(.12 * SR))].copy()
    fi, fo = min(len(a) // 4, int(.015 * SR)), min(len(a) // 4, int(.06 * SR)); a[:fi] *= np.linspace(0, 1, fi, dtype=np.float32); a[-fo:] *= np.linspace(1, 0, fo, dtype=np.float32) ** 2
    return a


def clips(w):
    w = pathlib.Path(w); c = json.load(open(w / "clips.json")); C = w / "clip"; L = C / "lines"; shutil.rmtree(L, ignore_errors=True); L.mkdir(parents=True); t = 0.0; SC = []; pace = []; words = nat = 0
    for i, lines in enumerate(c["steps"]):
        s0, at, row = t, t + c["lead"], []; raw = [clip(w / f"voice/segs/s{i + 1:02d}_{k:02d}.wav") for k in range(len(lines))]; n = sum(len(x.split()) for x in lines); d0 = sum(map(len, raw)) / SR; words += n; nat += d0
        f = round(min(c["fastest"], max(c["slowest"], c["pace"] / (60 * n / d0))), 3); pace.append(f"{i + 1}:{60 * n / d0 * f:.0f}")      # the takes differ (170 to 250 words a minute), so each step gets its own speed
        for q, x in enumerate(lines):
            key = f"{i + 1}.{q + 1}"; m = c["more"].get(key, 0); g = c["lift"].get(key); wav = L / (hashlib.sha256(x.encode()).hexdigest()[:12] + ".wav"); sf.write(C / "x.wav", raw[q], SR)
            af = f"atempo={f}" + (f",asetnsamples=240,volume='1+{g[1] - 1}*clip((t-{g[0] / f:.3f})/0.05,0,1)':eval=frame" if g else "") + (f",apad=pad_dur={m}" if m else "")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(C / "x.wav"), "-af", af, str(wav)], check=True); d = sf.info(wav).duration
            row.append({"start": round(at, 3), "end": round(at + d - m, 3), "clip": round(at + d, 3), "text": x, "wav": wav.name}); at += d + c["gap"]
        t = at - c["gap"] + c["tail"]; SC.append({"id": f"s{i + 1}", "beat": c["beats"][i], "start": round(s0, 3), "end": round(t, 3), "lines": row})
    json.dump({"slug": c["slug"], "title": c["title"], "duration": round(t, 3), "scenes": SC}, open(C / "timeline.json", "w"), indent=1)
    now = sum(l["end"] - l["start"] for s in SC for l in s["lines"]); print(f"length {int(t // 60)}:{int(t % 60):02d}, voice at {nat / now:.2f}x of its own speed, {60 * words / now:.0f} words a minute (steps {' '.join(pace)})")


if __name__ == "__main__": {"tts": tts, "clips": clips}[sys.argv[1]](*sys.argv[2:])
