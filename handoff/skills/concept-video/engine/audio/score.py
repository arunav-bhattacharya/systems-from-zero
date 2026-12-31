"""Quiet background scores in five styles that follow a lesson video's teaching beats.
usage: python score.py TIMELINE.json OUT.wav STYLE [SEED]   (music.py runs it for each lesson video)
STYLE: cinema (the one music.py uses), marimba, piano, ambient, lofi, strings.
Every style uses the same harmony per beat (open for a question, minor for pain, warm for an analogy,
bright when the idea gets its name, home at the moral), a low chime at each new scene, and a small
rising answer in each "make a guess" pause. cinema adds a slow cello-like bass line and a soft flute-like melody
over the string pad; its bass carries its 2nd and 3rd harmonics, so a laptop or phone speaker still gives it. Everything is synthesized here, so there is no licence to track.
cinema, since 26 December 2026 (owner: "The background score sounds weird"): the chord changes each 6 to 8 seconds, also in a step of 45 seconds; a step
without a beat gets its music from its place in the film, so a film never stays on two chords; the cello plays only the root and the fifth; and the
melody is a short phrase that comes back a little different and then rests, with notes that fit the chord."""
import json, sys, numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
T = json.load(open(sys.argv[1])); OUT = sys.argv[2]; STYLE = sys.argv[3]
rng = np.random.default_rng(int(sys.argv[4]) if len(sys.argv) > 4 else 7)
DUR = T["duration"] + 0.5
N = int(DUR * SR)
L = np.zeros(N); R = np.zeros(N)
hz = lambda m: 440.0 * 2 ** ((m - 69) / 12)

CH = {
    "Dsus2": (38, [57, 62, 64], [76, 81, 74]),
    "Gadd9": (43, [59, 62, 69], [74, 79, 81]),
    "Bm9":   (35, [59, 62, 66, 73], [73, 74, 78]),
    "Em9":   (40, [59, 62, 66, 67], [71, 74, 78]),
    "Gmaj7": (43, [59, 62, 66], [74, 78, 79]),
    "A7sus": (45, [62, 64, 67], [76, 74, 79]),
    "F#m7":  (42, [57, 61, 64], [73, 76, 69]),
    "Dmaj9": (38, [54, 57, 61, 64], [76, 78, 81]),
    "G6/D":  (38, [59, 62, 64, 67], [74, 79, 76]),
    "D":     (38, [54, 57, 62], [78, 81, 86]),
    "Asus2": (45, [57, 59, 64], [76, 71, 81]),
    # cinema: the same chords with no two notes a half tone apart, so nothing rubs under a quiet voice
    "Dadd9": (38, [57, 62, 64, 66], [76, 78, 81]), "Bm7": (35, [59, 62, 66, 69], [73, 74, 78]), "Em7": (40, [59, 62, 64, 67], [71, 74, 78]),
}
MOOD = {
    "QUESTION":  (["Dsus2", "Gadd9"], 0.8, 0.30, False),
    "FAMILIAR":  (["Gmaj7", "Dmaj9"], 0.8, 0.30, False),
    "PAIN":      (["Bm9", "Em9"], 0.9, 0.22, False),
    "OBVIOUS FIX": (["Gmaj7", "Asus2"], 0.8, 0.30, False),
    "BREAK":     (["F#m7", "A7sus"], 0.9, 0.18, False),
    "ANALOGY":   (["Dmaj9", "G6/D"], 0.9, 0.40, False),
    "MAP":       (["Gmaj7", "Dmaj9"], 0.9, 0.40, False),
    "SHRINK":    (["Em9", "Asus2"], 0.8, 0.30, False),
    "PREDICT":   (["Em9", "A7sus"], 0.8, 0.20, True),
    "SHOW":      (["Asus2", "D"], 0.9, 0.35, True),
    "NAME":      (["D", "Gadd9"], 1.0, 0.45, False),
    "GUARDRAIL": (["Em9", "Gmaj7"], 0.7, 0.22, False),
    "MORAL":     (["Gmaj7", "Dmaj9"], 1.0, 0.35, False),
    "RECAP":     (["G6/D", "D"], 1.0, 0.30, False),
}
# cinema: the chords of each mood, one after the other. The steps without a beat take one of WAYS, never the same two times in a row
CHAIN = {
    "QUESTION": ["Dsus2", "Gadd9", "Bm7", "A7sus"], "FAMILIAR": ["Dadd9", "Gadd9", "Bm7", "Asus2"], "PAIN": ["Bm7", "Gadd9", "Em7", "F#m7"], "OBVIOUS FIX": ["Gadd9", "Asus2", "Bm7", "D"],
    "BREAK": ["Bm7", "F#m7", "Gadd9", "Em7"], "ANALOGY": ["Dadd9", "G6/D", "Bm7", "Gadd9"], "MAP": ["Gadd9", "Dadd9", "Em7", "A7sus"], "SHRINK": ["Em7", "Asus2", "Dadd9", "Gadd9"],
    "PREDICT": ["Em7", "Gadd9", "Bm7", "A7sus"], "NAME": ["D", "Gadd9", "Dadd9", "Asus2"], "GUARDRAIL": ["Em7", "Gadd9", "Bm7", "F#m7"], "MORAL": ["Gadd9", "A7sus", "Bm7", "Dadd9"], "RECAP": ["G6/D", "Asus2", "Gadd9", "D"]}
WAYS = [["Dadd9", "Bm7", "Gadd9", "A7sus"], ["Gadd9", "Dadd9", "Em7", "Asus2"], ["Bm7", "Gadd9", "D", "Asus2"], ["Dadd9", "F#m7", "Gadd9", "A7sus"], ["Em7", "Gadd9", "Dadd9", "Bm7"]]
CALM = {"PAIN", "BREAK", "GUARDRAIL"}        # beats where the lo-fi drums rest

def env(n, a, r):
    e = np.ones(n); a = min(int(a * SR), n // 2); r = min(int(r * SR), n // 2)
    if a: e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if r: e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
    return e

def add(sig, t0, pan=0.0):
    i = int(t0 * SR)
    if i < 0: sig = sig[-i:]; i = 0
    j = min(N, i + len(sig)); sig = sig[: j - i]
    L[i:j] += sig * np.sqrt(0.5 * (1 - pan)); R[i:j] += sig * np.sqrt(0.5 * (1 + pan))

# ---- instruments -------------------------------------------------------------------------------
def pad(notes, t0, t1, lvl):
    n = int((t1 - t0 + 2.5) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for m in notes:
        for c in (-5, 0, 5):
            f = hz(m) * 2 ** (c / 1200); ph = rng.uniform(0, 6.28)
            s += np.sin(2 * np.pi * f * t + ph) + 0.25 * np.sin(4 * np.pi * f * t + ph) + 0.08 * np.sin(6 * np.pi * f * t + ph)
    s *= (1 + 0.15 * np.sin(2 * np.pi * 0.11 * t + rng.uniform(0, 6.28)))
    s *= env(n, 2.2, 2.5) * lvl * 0.05 / len(notes)
    add(s, t0 - 0.6, rng.uniform(-0.3, 0.3))

def strings(notes, t0, t1, lvl):
    """Bowed section: detuned saw voices with a late, slow vibrato, a long swell in and out."""
    n = int((t1 - t0 + 3.0) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    vib = np.clip((t - 0.8) / 1.5, 0, 1) * 0.0035
    for m in notes:
        for c in (-7, 0, 6):
            f = hz(m) * 2 ** (c / 1200)
            fi = f * (1 + vib * np.sin(2 * np.pi * rng.uniform(4.6, 5.4) * t + rng.uniform(0, 6.28)))
            ph = 2 * np.pi * np.cumsum(fi) / SR + rng.uniform(0, 6.28)
            for k in range(1, 11):
                if k * f > 6000: break
                s += np.sin(k * ph) / k
    s = sosfilt(butter(2, 2200, fs=SR, output="sos"), s)
    s *= env(n, 1.8, 2.6) * lvl * 0.028 / len(notes) if STYLE != "cinema" else env(n, 1.5, 3.4) * lvl * 0.028 / len(notes)
    add(s, t0 - 0.8, rng.uniform(-0.35, 0.35))

def bass(m, t0, t1, lvl):
    n = int((t1 - t0 + 2.0) * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * hz(m) * t) * env(n, 1.5, 2.0) * lvl * 0.045, t0 - 0.5)

def piano(m, t0, vel, pan=None, decay=1.0):
    n = int(4.0 * SR); t = np.arange(n) / SR; f = hz(m); s = np.zeros(n)
    for k, a in enumerate((1, .45, .2, .08, .03), 1):
        s += a * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (0.9 + 0.9 * k) * decay)
    s *= env(n, 0.006, 0.3) * vel * 0.07
    add(s, t0, rng.uniform(-0.5, 0.5) if pan is None else pan)

def marimba(m, t0, vel, pan=0.0):
    n = int(2.0 * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 3.2) + 0.3 * np.sin(2 * np.pi * 3.93 * f * t) * np.exp(-t * 14) \
        + 0.08 * np.sin(2 * np.pi * 9.2 * f * t) * np.exp(-t * 32)
    add(s * env(n, 0.003, 0.2) * vel * 0.075, t0, pan)

def rhodes(m, t0, dur, vel, pan=0.0):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t + 0.6 * np.sin(2 * np.pi * f * t) * np.exp(-t * 3)) * np.exp(-t * 0.8)
    s += 0.18 * np.sin(2 * np.pi * 7.0 * f * t) * np.exp(-t * 9)            # the tine's bell
    s *= 1 + 0.12 * np.sin(2 * np.pi * 4.2 * t)                               # a gentle tremolo
    add(s * env(n, 0.004, 0.6) * vel * 0.05, t0, pan)

def kick(t0, vel):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 44 + 50 * np.exp(-t * 28); ph = 2 * np.pi * np.cumsum(f) / SR
    add(np.sin(ph) * np.exp(-t * 9) * env(n, 0.002, 0.05) * vel * 0.16, t0)

HP = butter(2, [4200, 6800], btype="band", fs=SR, output="sos")
def hat(t0, vel, pan):
    n = int(0.09 * SR); t = np.arange(n) / SR
    add(sosfilt(HP, rng.standard_normal(n)) * np.exp(-t * 45) * vel * 0.05, t0, pan)

def bell(m, t0, vel):
    piano(m, t0, vel, decay=0.45)

# ---- cinema: a string pad, a slow cello-like bass line and a singable flute-like melody ----------
def richbass(m, t0, dur, vel):
    """A round bass with its 2nd and 3rd harmonics, so a laptop or phone speaker still gives the low note."""
    n = int((dur + 0.6) * SR); t = np.arange(n) / SR; f = hz(m)
    s = np.sin(2 * np.pi * f * t) + 0.55 * np.sin(4 * np.pi * f * t) + 0.22 * np.sin(6 * np.pi * f * t)
    add(s * env(n, 0.09, 0.35) * vel * 0.06, t0)

def lead(m, t0, dur, vel, pan=0.0):
    """A soft flute-like line: breathy attack, late vibrato, legato release."""
    n = int((dur + 0.5) * SR); t = np.arange(n) / SR; f = hz(m)
    vib = np.clip((t - 0.35) / 0.6, 0, 1) * 0.004 * np.sin(2 * np.pi * 5.1 * t)
    ph = 2 * np.pi * np.cumsum(f * (1 + vib)) / SR
    s = np.sin(ph) + 0.2 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    s += 0.02 * sosfilt(butter(2, [f * 0.8, f * 3], btype="band", fs=SR, output="sos"), rng.standard_normal(n))
    add(s * env(n, 0.09, 0.4) * vel * 0.045, t0, pan)

DEG = [62, 64, 66, 67, 69, 71, 73, 74, 76, 78, 79]          # D major; the melody stays inside these notes
# (first beat, length) in a chord of 8 beats: a phrase that opens, and one that closes on a long note
OPEN = [((0, 3), (3, 1), (4, 3)), ((0, 2), (2, 2), (4, 3)), ((1, 1), (2, 2), (4, 4)), ((0, 3), (3, 1), (4, 2), (6, 1.5))]
CLOSE = [((0, 2), (2, 1), (3, 1), (4, 3.5)), ((0, 1), (1, 1), (2, 2), (4, 3.5)), ((0, 4), (4, 3.5))]
CUR = [69]
def good(notes, long):
    """The notes that sound well over a chord. A long note is a note of the chord with no other note of it a half tone away."""
    pc = {m % 12 for m in notes}; ok = [m for m in DEG if m % 12 in pc]
    return [m for m in ok if not any((m % 12 - q) % 12 in (1, 11) for q in pc)] or ok if long else ok
def phrase(notes, c0, q, shape, vel):
    """One phrase over a chord: the notes on beat 0 and 4 belong to the chord, the short ones between them go by step."""
    aim = {b: min(good(notes, d >= 2), key=lambda m: (abs(m - CUR[0]) + 0.4 * abs(m - 70), rng.random())) for b, d in shape if b in (0, 1)}; cur = CUR[0]
    for k, (b, d) in enumerate(shape):
        if b in aim: cur = aim[b]
        elif d >= 2 or b == 4: cur = min((m for m in good(notes, True) if m != cur), key=lambda m: abs(m - cur) + 0.25 * abs(m - 70), default=cur)
        else: i = DEG.index(cur); cur = DEG[max(0, min(len(DEG) - 1, i + (1 if cur < 70 else -1)))]      # a step, back to the middle
        if not in_gap(c0 + b * q): lead(cur, c0 + b * q, d * q * 0.96, vel * (1.0 if b in (0, 4) else 0.82))
    CUR[0] = cur

# ---- the score ---------------------------------------------------------------------------------
def segments():
    for sc in T["scenes"]:
        parts = [p.strip() for p in sc["beat"].split("+")]
        parts = [p for p in parts if p in MOOD] or ["FAMILIAR"]
        step = (sc["end"] - sc["start"]) / len(parts)
        for k, p in enumerate(parts):
            yield sc, p, sc["start"] + k * step, sc["start"] + (k + 1) * step

GAPS = []                                         # the "make a guess" silences
for sc in T["scenes"]:
    for i, ln in enumerate(sc["lines"]):
        if "make a guess" in ln["text"].lower():
            GAPS.append((ln["end"], sc["lines"][i + 1]["start"] if i + 1 < len(sc["lines"]) else sc["end"]))
in_gap = lambda t: any(a - 0.1 <= t <= b + 0.2 for a, b in GAPS)

def cinema():
    n = len(T["scenes"]); w = -1
    for k, sc in enumerate(T["scenes"]):
        a, b = sc["start"], sc["end"]; m = max(2, round((b - a) / 7.3)); q = (b - a) / m / 8; parts = [p.strip() for p in sc["beat"].split("+")]; parts = [p for p in parts if p in CHAIN]
        # a story without beats: the opening asks and gets its name at the end, the last step comes home, the others take turns
        if parts: chords = [CHAIN[parts[i * len(parts) // m]][i % 4] for i in range(m)]
        elif k == 0: chords = (["Dsus2", "Gadd9", "Bm7", "Em7"] * m)[:m - 2] + ["A7sus", "D"]
        elif k == n - 1: chords = (["Gadd9", "Bm7", "Em7", "A7sus"] * m)[:m - 2] + ["Asus2", "D"]
        else: w = (w + 1 + int(rng.integers(0, 2))) % len(WAYS); chords = [WAYS[w][i % 4] for i in range(m)]
        calm = 0.8 if any(p in CALM for p in parts) else 0.92; tune = (OPEN[int(rng.integers(len(OPEN)))], CLOSE[int(rng.integers(len(CLOSE)))])
        for i, name in enumerate(chords):
            bn, notes, _ = CH[name]; c0 = a + i * 8 * q; strings(notes, c0, c0 + 8 * q, calm * 1.05)
            richbass(bn, c0, 4 * q, 0.62); richbass(bn, c0 + 4 * q, 2 * q, 0.52); richbass(bn + 7, c0 + 6 * q, 2 * q, 0.48)
            if i % 4 in (0, 1): phrase(notes, c0, q, tune[i % 4], 0.56)      # two chords with a phrase and its answer, then two chords of rest
            elif i % 4 == 3 and i < m - 1: phrase(notes, c0, q, ((4, 3.5),), 0.42)      # one quiet note leads back


BEAT = 60 / 76                                    # lo-fi tempo
if STYLE == "cinema": cinema()
for sc, beat, a, b in segments() if STYLE != "cinema" else ():
    prog, lvl, rate, pulse = MOOD[beat]
    cut = np.linspace(a, b, len(prog) + 1)
    for name, c0, c1 in zip(prog, cut[:-1], cut[1:]):
        bn, notes, pool = CH[name]
        if STYLE == "strings": strings(notes, c0, c1, lvl)
        elif STYLE == "ambient": pad(notes, c0, c1, lvl * 1.25)
        else: pad(notes, c0, c1, lvl * (0.55 if STYLE in ("marimba", "lofi") else 1.0))
        bass(bn, c0, c1, lvl)
        if STYLE == "piano":
            t = c0 + rng.uniform(0.4, 1.2)
            while t < c1 - 0.8:
                piano(int(rng.choice(pool)), t, rng.uniform(0.5, 0.9)); t += rng.uniform(0.8, 1.6) / rate
            if pulse:
                p = pool[0] - 12; t = c0 + 0.5
                while t < c1 - 0.3: piano(p, t, 0.22, 0.0); t += 0.75
        elif STYLE == "ambient":
            bell(int(pool[0]), c0 + rng.uniform(0.8, 1.6), 0.55)          # one soft bell per chord
        elif STYLE == "strings":
            t = c0 + rng.uniform(1.0, 2.0)
            while t < c1 - 1.5:
                piano(int(rng.choice(pool)), t, rng.uniform(0.35, 0.6)); t += rng.uniform(1.6, 3.0) / rate
        elif STYLE == "marimba":
            arp = sorted(notes) + [notes[0] + 12, notes[1] + 12]
            step = 0.5 if not pulse else 0.75
            if beat in CALM: step = 0.75
            t = c0 + 0.2; k = 0
            while t < c1 - 0.3:
                if not in_gap(t):
                    marimba(arp[k % len(arp)] + 12, t, (0.55 if k % 4 == 0 else 0.38) * rng.uniform(0.9, 1.1), (-0.4, 0.4)[k % 2])
                t += step; k += 1
        elif STYLE == "lofi":
            t = c0; bar = 0
            while t < c1 - 0.5:
                for j, m in enumerate(sorted(notes)):                      # a lazy strum on each bar
                    rhodes(m, t + 0.025 * j, 4 * BEAT, 0.5, -0.2 + 0.1 * j)
                rhodes(bn + 12, t, 2 * BEAT, 0.4)
                for q in range(8):                                         # eighth notes in the bar
                    tq = t + q * BEAT / 2
                    if tq >= c1 or in_gap(tq) or beat in CALM: continue
                    if q in (0, 5): kick(tq, 0.9 if q == 0 else 0.6)
                    if q % 2 == 1: hat(tq + rng.uniform(0, 0.015), rng.uniform(0.5, 0.8), 0.3)
                t += 4 * BEAT; bar += 1

answer = {"marimba": lambda m, t, v: marimba(m, t, v), "lofi": lambda m, t, v: rhodes(m, t, 1.5, v), "cinema": lambda m, t, v: lead(m, t, 0.9, v)}.get(STYLE, piano)
for k, sc in enumerate(T["scenes"]):
    if k: piano(50, sc["start"] + 0.05, 0.6, 0.0)                         # the scene chime
for g0, g1 in GAPS:                                                        # the small rising answer
    for j, m in enumerate((69, 74, 76, 81)):
        answer(m, g0 + 0.25 + j * (g1 - g0 - 0.6) / 4, 0.75 + 0.08 * j)

wet = 0.6 if STYLE in ("ambient", "strings", "cinema") else 0.45
tl = np.arange(int(2.8 * SR)) / SR; lp = butter(2, 3500, fs=SR, output="sos")
irL = sosfilt(lp, rng.standard_normal(len(tl))) * np.exp(-tl / 0.9); irR = sosfilt(lp, rng.standard_normal(len(tl))) * np.exp(-tl / 0.95)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wl = fftconvolve(L, irL)[:N]; wr = fftconvolve(R, irR)[:N]
out = np.stack([0.72 * L + wet * wl, 0.72 * R + wet * wr], 1)
out = sosfilt(butter(2, [38 if STYLE == "cinema" else 55, 7000], btype="band", fs=SR, output="sos"), out, axis=0)
fade = int(3.0 * SR); out[-fade:] *= np.linspace(1, 0, fade)[:, None]
if STYLE == "cinema":      # an even loudness: the level over 3 s stays near its middle value, so no note jumps out under the voice
    p = np.sqrt(fftconvolve((out ** 2).mean(1), np.hanning(3 * SR) / np.hanning(3 * SR).sum(), "same").clip(1e-12)); mid = np.median(p); out *= ((mid / np.maximum(p, mid * 0.35)) ** 0.6)[:, None]
out /= np.abs(out).max() * 1.12
wavfile.write(OUT, SR, out.astype(np.float32))
print(OUT, STYLE, round(DUR, 1), "s")
