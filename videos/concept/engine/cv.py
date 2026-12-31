#!/usr/bin/env python3
"""Concept video, one command for all steps.   python3 cv.py FOLDER STAGE [STAGE ...]

FOLDER holds the source of one video: story.json (the storyboard and the words), scenes*.js (the pictures), and maybe
parts*.js (drawings and layouts that only this video uses).

  new        make FOLDER with a story.json and a scenes.js to fill in
  text       check the words and write STORYBOARD.md (length, long sentences, words that the voice reads badly)
  voice      record the voice, one take for each step, and cut it into sentences
  time       set the pace, find the time of each word, build the deck, add a pause where a picture needs it
  build      build the deck again after a change in the pictures
  look A,B   stills of "step.sentence", for example  look 2.1,2.4  or  look 3  or  look all   -> look.png
  check      errors, objects that come late, overlaps, small text, the frame edge
  render [N,N]   the clean video (captions stay in the .vtt file); with step numbers, only those steps again
  review [N,N]   the same, with the captions in the picture, to send to a person
  frames     a sheet of frames of the finished video, one for each 4 seconds
  listen     the finished sound against the words: missing words, pauses, levels
  publish    MP4 under the size limit, .vtt, poster and .json into the folder "publish" of cv.json
  objects    a sheet of all 3D objects with their names -> objects.png
  doctor     what this computer has, and what is missing;   setup   install what is missing (it downloads: ask first)

Settings: cv.json in FOLDER or in a folder above it, then ~/.config/concept-video/cv.json. See references/setup.md."""
import fcntl, glob, hashlib, html, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

E = pathlib.Path(__file__).resolve().parent
LEAD, GAP, TAIL = .8, .7, 1.4      # seconds: before the first sentence of a step, between sentences, after the last one. The same as in video/render.mjs
HOME = pathlib.Path.home(); CACHE = HOME / ".cache/concept-video"
BASE = {"pace": 212, "slowest": .84, "fastest": 1.12, "voice": "algieba", "work": "", "publish": "", "limit_mb": 24, "jobs": 6, "fps": 30, "locks": str(CACHE),
        "python": {"voice": str(CACHE / "venv/bin/python"), "hear": str(CACHE / "venv/bin/python"), "score": str(CACHE / "venv/bin/python")},
        "node_modules": str(CACHE / "node_modules"), "refs": "", "shared": [], "avoid": "", "say": {}}
SAY = {"AI": "A I", "API": "A P I", "APIs": "A P I s", "LLM": "L L M", "LLMs": "L L Ms", "HTTP": "H T T P", "JSON-RPC": "JSON R P C", "GPU": "G P U", "CPU": "C P U", "URL": "U R L", "SDK": "S D K", "RAG": "rag", "KV": "K V"}
NM = os.environ.get("CV_WORK")     # another work folder, to try something beside the real one


def config(folder):
    c = json.loads(json.dumps(BASE)); found = None
    for d in [folder, *folder.parents]:
        if (d / "cv.json").exists(): found = d / "cv.json"; break
    if not found and (HOME / ".config/concept-video/cv.json").exists(): found = HOME / ".config/concept-video/cv.json"
    if found:
        for k, v in json.loads(found.read_text()).items(): c[k] = {**c[k], **v} if isinstance(v, dict) else v
    c["_at"] = found.parent if found else folder
    c["python"] = {k: os.path.expanduser(v) for k, v in c["python"].items()}
    for k in ("node_modules", "locks", "refs"): c[k] = os.path.expanduser(c[k])
    return c


def sh(*a, **k): return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k).stdout
def say(t, words): t = re.sub("[“”]", "", t); return re.sub(r"(?<![A-Za-z0-9-])(" + "|".join(sorted(map(re.escape, words), key=len, reverse=True)) + r")(?![A-Za-z0-9-])", lambda m: words[m.group(1)], t)
def lid(t): return hashlib.sha256(t.encode()).hexdigest()[:12]      # the name of a sentence clip (video/media.mjs)
def seconds(p, s=None): return float(sh("ffprobe", "-v", "error", *(["-select_streams", s, "-show_entries", "stream=duration"] if s else ["-show_entries", "format=duration"]), "-of", "csv=p=0", p))
def clock(t): return f"{int(t // 60)}:{int(t % 60):02d}"


def lock(name, n=1):
    """One of n places. The heavy steps of all sessions on this computer share them, so they never run on top of each other."""
    d = pathlib.Path(C["locks"]); d.mkdir(parents=True, exist_ok=True); told = False
    while True:
        for i in range(n):
            f = open(d / (f"{name}.lock" if n == 1 else f"{name}-{i + 1}.lock"), "a")
            try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB); return f
            except BlockingIOError: f.close()
        if not told: print(f"  waiting for {name}", flush=True); told = True
        time.sleep(3)


def node(*a):
    r = subprocess.run(["node", *map(str, a)], capture_output=True, text=True, env={**os.environ, "NODE_PATH": C["node_modules"]})
    out = (r.stdout + ("" if r.returncode == 0 else r.stderr)).strip()
    return r.returncode, out


# ---------------------------------------------------------------- the words
def text():
    """The rules of the narration that a program can check. It prints CHECK lines; STORYBOARD.md is for the person."""
    bad = re.compile(r"\b(here is|there is|here's|there's|week \d+|day \d+|lesson \d+|let us|would|could|might|should|has been|have been|etc)\b|n't\b|\b\w+ing\b" + (f"|{C['avoid']}" if C["avoid"] else ""), re.I)
    fine = {"nothing", "missing", "something", "anything", "everything", "during", "building", "billing", "string", "thing", "king", "ring", "morning", "evening", "meaning", "spring", "bring", "setting", "warning", "ceiling"} | {w.lower() for w in S.get("fine", [])}
    n = 0; T = []
    for i, s in enumerate(STEPS):
        for q, t in enumerate(s["lines"]):
            m = [x.group(0) for x in bad.finditer(t) if x.group(0).lower() not in fine]; why = []
            if len(t.split()) > 20: why.append(f"{len(t.split())} words")
            if len(t) > 98: why.append(f"{len(t)} characters: the caption needs two lines")
            if m: why.append("not in simple English, or bad for the voice: " + ", ".join(m))
            if re.search(r"\d", say(t, WORDS)): why.append("a digit: write the number in words")
            if re.search(r"\b[A-Z] [A-Z][.?]?$", say(t, WORDS)): why.append("spelled letters at the end: the voice swallows them")
            if re.search(r"[—–;]", t): why.append("a dash or a semicolon")
            if why: n += 1; print(f"CHECK {i + 1}.{q + 1} {'; '.join(why)} | {t}")
        T.append(LEAD + TAIL + sum(len(t.split()) for t in s["lines"]) / PACE * 60 + (GAP + .1) * (len(s["lines"]) - 1))
    words = sum(len(t.split()) for s in STEPS for t in s["lines"])
    print(f"{len(STEPS)} steps, {sum(len(s['lines']) for s in STEPS)} sentences, {words} words, about {clock(sum(T))}, {n} to check")
    o = [f"# {S['title']}: storyboard\n", f"**Claim:** {S['claim']}\n", f"**The idea:** {S.get('idea', '')}\n"]
    if S.get("map"): o += ["| Real thing | In the story |", "|---|---|"] + [f"| {a} | {b} |" for a, b in S["map"]] + [""]
    if S.get("limits"): o += ["## Where the comparison stops\n"] + [f"{i + 1}. {t}" for i, t in enumerate(S["limits"])] + [""]
    o += ["## Steps\n", "| Step | Title | View | About |", "|---|---|---|---|"] + [f"| {i + 1} | {s['title']} | {s.get('shows', '')} | {T[i]:.0f} s |" for i, s in enumerate(STEPS)] + [f"\nTotal: about {clock(sum(T))}.\n"]
    for i, s in enumerate(STEPS): o += [f"### {i + 1}. {s['title']}\n", f"**Picture:** {s.get('picture', '')}\n"] + [f"{q + 1}. {t}" for q, t in enumerate(s["lines"])] + [""]
    (F / "STORYBOARD.md").write_text("\n".join(o))
    return n


# ---------------------------------------------------------------- the voice and the time
def jobs():
    J = []
    for i, s in enumerate(STEPS):
        L = [say(t, WORDS) for t in s["lines"]]; J.append({"id": f"s{i + 1:02d}", "text": " ".join(L), "segs": [{"id": f"s{i + 1:02d}_{k:02d}", "text": t} for k, t in enumerate(L)]})
    (W / "voice").mkdir(parents=True, exist_ok=True); (W / "voice/jobs.json").write_text(json.dumps(J, indent=1)); return J


def refs():
    """The reference clips of the voice: the my-clone-voices skill (a skill folder, or a plugin of the claude.ai account)."""
    tries = [C["refs"], HOME / ".claude/skills/my-clone-voices/refs"] + glob.glob(str(HOME / ".claude/plugins/**/my-clone-voices/refs"), recursive=True) + glob.glob(str(HOME / "Library/Application Support/Claude/local-agent-mode-sessions/*/*/rpm/*/skills/my-clone-voices/refs"))
    return next((pathlib.Path(p) for p in tries if p and (pathlib.Path(p) / f"{C['voice']}.wav").exists()), None)


def voice():
    J = jobs(); r = refs(); T = W / "voice/takes"
    old = lambda: all((T / f"{j['id']}.wav").exists() and (T / f"{j['id']}.txt").exists() and (T / f"{j['id']}.txt").read_text() == j["text"] for j in J)      # all takes are there: do not wait for the voice of another video
    if not r: sys.exit(f"no reference clip for the voice {C['voice']}: install the my-clone-voices skill, or set refs in cv.json")
    for k in range(4):
        if not old():
          with lock("machine"): subprocess.run([C["python"]["voice"], E / "audio/speak.py", "tts", W / "voice", r, C["voice"]], check=True)
        with lock("asr", C.get("asr", 2)): code = subprocess.run([C["python"]["hear"], E / "audio/align.py", W / "voice/jobs.json", W / "voice/takes", W / "voice/segs"]).returncode
        if code == 0: return
        print(f"  a take was bad, so the voice says it again ({k + 1})", flush=True)
    sys.exit("a take is bad four times: write that sentence in other words")


def clips():
    (W / "clip").mkdir(parents=True, exist_ok=True); pads = json.loads((W / "pads.json").read_text()) if (W / "pads.json").exists() else {}
    more = {f"{i + 1}.{k}": v for i, s in enumerate(STEPS) for k, v in s.get("more", {}).items()}
    for k, v in pads.items(): more[k] = max(more.get(k, 0), v)
    lift = {f"{i + 1}.{k}": v for i, s in enumerate(STEPS) for k, v in s.get("lift", {}).items()}
    (W / "clips.json").write_text(json.dumps({"steps": [s["lines"] for s in STEPS], "beats": [s.get("beat", "SHOW") for s in STEPS], "more": more, "lift": lift, "pace": PACE, "slowest": C["slowest"], "fastest": C["fastest"], "lead": LEAD, "gap": GAP, "tail": TAIL, "slug": SLUG, "title": S["title"]}))
    print(sh(C["python"]["voice"], E / "audio/speak.py", "clips", W).strip(), flush=True)


def times():
    """The time of each word, from the voice. Before the voice is there: an estimate from the pace, so that `look` can show the drawings."""
    if (W / "words.json").exists(): return (W / "words.json").read_text()
    print("  no voice yet: the word times are an estimate, for `look` only"); q = 60000 / PACE
    (W / "draft.json").write_text(json.dumps({"scenes": [{"lines": s["lines"]} for s in STEPS]}))
    return json.dumps([[[[re.sub(r"[^a-z0-9]", "", w.lower()), round(i * q)] for i, w in enumerate(re.findall(r"[A-Za-z0-9$.,'’]+", t))] for t in s["lines"]] for s in STEPS])


def build():
    W.mkdir(parents=True, exist_ok=True); js = lambda p: "<script>" + p.read_text().replace("</script", "<\\/script") + "</script>"
    sec = "\n".join(f'<section data-say="{"".join(html.escape(t) + "&#10;" for t in s["lines"])}"></section>' for s in STEPS)      # a line break after each line: a line can have two sentences
    cv = json.dumps({"titles": [s["title"] for s in STEPS], "pace": PACE}, ensure_ascii=False)
    objs = sorted((E / "js").glob("objects-*.js")); own = [C["_at"] / p for p in C["shared"]] + sorted(F.glob("parts*.js")) + sorted(F.glob("scenes*.js"))      # shared: files of the site, for example the cast
    (W / "deck.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(S['title'])}</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@400..900&family=JetBrains+Mono:wght@500;700&display=swap">
<style>{(E / 'js/deck.css').read_text()}</style></head><body><div id="stage"></div>{sec}
<script>window.CV={cv};window.TIMES={times()}</script>{js(E / 'js/pro.js')}{''.join(map(js, objs))}{js(E / 'js/kit.js')}{js(E / 'js/ui.js')}{''.join(map(js, own))}<script>START()</script></body></html>""")


def timing():
    (W / "pads.json").unlink(missing_ok=True); clips()
    with lock("asr", C.get("asr", 2)): print(sh(C["python"]["hear"], E / "audio/hear.py", "words", W).strip(), flush=True)
    build(); code, out = node(E / "tools.cjs", "fit", W); print(out, flush=True)
    if code: sys.exit(1)
    if json.loads((W / "pads.json").read_text()): clips()


# ---------------------------------------------------------------- the picture
def look(which="all"):
    build(); n = [len(s["lines"]) for s in STEPS]; L = []
    for x in which.split(","):
        if x == "all": L += [(i + 1, k + 1) for i in range(len(n)) for k in range(n[i])]
        elif "." in x: L.append(tuple(map(int, x.split("."))))
        else: L += [(int(x), k + 1) for k in range(n[int(x) - 1])]
    code, out = node(E / "tools.cjs", "stills", W, ",".join(f"{a}.{b}" for a, b in L)); print(out)
    f = [W / f"stills/{a:02d}-{b:02d}.png" for a, b in L]; per = 12
    for q in range(0, len(f), per):
        name = W / ("look.png" if len(f) <= per else f"look-{q // per + 1}.png"); g = [str(x) for x in f[q:q + per] if x.exists()]
        if g: sheet(g, name); print(name)


def sheet(files, out, cols=3, w=853):
    """Pictures side by side, with ffmpeg, so that no other program is necessary."""
    n = len(files); cols = min(cols, n); rows = -(-n // cols); h = round(w * 9 / 16)
    inp = [x for f in files for x in ("-i", f)]; f = "".join(f"[{i}:v]scale={w}:{h},pad={w + 12}:{h + 12}:6:6:gray[t{i}];" for i in range(n))
    lay = "|".join(f"{(i % cols) * (w + 12)}_{(i // cols) * (h + 12)}" for i in range(n))
    sh("ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", f + ("".join(f"[t{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=gray[o]" if n > 1 else "[t0]copy[o]"), "-map", "[o]", "-frames:v", "1", "-update", "1", out)


def objects():
    own = [str(p) for p in F.glob("parts*.js") if "PRO.K." in p.read_text() or "P.K" in p.read_text()]; code, out = node(E / "tools.cjs", "objects", W, *([",".join(own)] if own else [])); print(out); return code


def check():
    build(); names = ["err", "fade", "check"]
    with ThreadPoolExecutor(3) as ex: R = list(ex.map(lambda t: node(E / "tools.cjs", t, W), names))
    for t, (c, o) in zip(names, R): print(f"[{t}] {o}")
    return sum(c != 0 for c, _ in R)


def render(only=None, captions=False):
    """Each step is a part of its own, some at the same time. Then the parts, the voice and the score become one file."""
    T = json.loads((W / "clip/timeline.json").read_text()); X = W / ("part-review" if captions else "part"); X.mkdir(exist_ok=True); N = len(STEPS)
    todo = [int(x) - 1 for x in only.split(",")] if only else range(N); out = W / f"{SLUG}{'-review' if captions else ''}.mp4"
    build(); page = (W / "deck.html").read_text()
    for a in ("set(e.detail.scene, e.detail.beat, true)", "set(0, 0, false); window.READY"): assert page.count(a) == 1, a
    def part(i):
        k = iter(range(N)); s = page.replace("set(e.detail.scene, e.detail.beat, true)", f"set({i}, e.detail.beat, true)").replace("set(0, 0, false); window.READY", f"set({i}, 0, false); window.READY")
        s = re.sub(r"<section data-say=.*?</section>\n?", lambda m: m.group(0) if next(k) == i else "", s); (X / f"p{i}.html").write_text(s); t = time.time()
        code, log = node(E / "video/render.mjs", X / f"p{i}.html", X / f"p{i}.mp4", "--voice", W / "clip/lines", "--fps", C["fps"], *(["--captions"] if captions else []))
        if code: raise SystemExit(f"step {i + 1}: {log}")
        v = seconds(X / f"p{i}.mp4", "v")      # picture and voice get one length, so the joins do not move the sound
        sh("ffmpeg", "-v", "error", "-y", "-i", X / f"p{i}.mp4", "-vn", "-af", f"apad,atrim=0:{v:.4f}", "-ar", "48000", "-ac", "1", X / f"a{i}.wav"); sh("ffmpeg", "-v", "error", "-y", "-i", X / f"p{i}.mp4", "-an", "-c", "copy", X / f"v{i}.mp4")
        print(f"  step {i + 1}: {v:.1f} s in {time.time() - t:.0f} s", flush=True)
    with lock("render"):
        t0 = time.time(); score = subprocess.Popen([C["python"]["score"], str(E / "audio/score.py"), str(W / "clip/timeline.json"), str(X / "score.wav"), "cinema", "7"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        with ThreadPoolExecutor(C["jobs"]) as ex: list(ex.map(part, sorted(todo, key=lambda i: T["scenes"][i]["start"] - T["scenes"][i]["end"])))
        log = score.communicate()[0]
        if score.returncode: raise SystemExit("score: " + log[-800:])
    for x in "va": (X / f"{x}.txt").write_text("".join(f"file '{x}{i}.{'mp4' if x == 'v' else 'wav'}'\n" for i in range(N)))
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", X / "v.txt", "-c", "copy", X / "v.mp4"); sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", X / "a.txt", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", X / "voice.wav")
    def lufs(p, af=""): return float(re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", af + "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr, re.M)[-1])
    D = seconds(X / "v.mp4"); eq = "equalizer=f=2500:t=q:w=1.2:g=-5"; vl = lufs(X / "voice.wav"); g = vl - 19 - lufs(X / "score.wav", eq + ",")      # the score is 19 dB under the voice
    sh("ffmpeg", "-v", "error", "-y", "-i", X / "v.mp4", "-i", X / "voice.wav", "-i", X / "score.wav", "-filter_complex",
       f"[1:a]aformat=channel_layouts=stereo[v];[2:a]{eq},volume={g:.2f}dB,aresample=48000,apad,atrim=0:{D:.3f},afade=t=in:d=1.2,afade=t=out:st={D - 2.5:.3f}:d=2.5,aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out)
    ts = lambda x: f"{int(x // 3600):02d}:{int(x // 60) % 60:02d}:{x % 60:06.3f}"
    (W / f"{SLUG}.vtt").write_text("WEBVTT\n\n" + "\n\n".join(f"{ts(l['start'])} --> {ts(l['end'])}\n{l['text']}" for s in T["scenes"] for l in s["lines"]) + "\n")
    print(f"{out}: {clock(D)} (timeline {clock(T['duration'])}), {out.stat().st_size / 2 ** 20:.1f} MiB, voice {vl:.1f} LUFS, score {vl - 19:.1f} LUFS, in {time.time() - t0:.0f} s")
    if abs(D - T["duration"]) > 1: sys.exit("the video and the timeline have different lengths: render all steps again")


def film(): return next((p for p in (W / f"{SLUG}.mp4", W / f"{SLUG}-review.mp4") if p.exists()), None) or sys.exit("no video yet: render first")


def frames():
    f = film()
    for p in W.glob("frames-*.png"): p.unlink()
    sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "fps=1/4,scale=640:-1,tile=4x6:padding=6:color=gray", W / "frames-%02d.png"); print("\n".join(str(p) for p in sorted(W.glob("frames-*.png"))))


def listen():
    with lock("asr", C.get("asr", 2)): print(sh(C["python"]["hear"], E / "audio/hear.py", "listen", W, film()).strip())


def publish():
    dst = pathlib.Path(os.path.normpath(C["_at"] / C["publish"].format(**S))) if C["publish"] else W / "out"; dst.mkdir(parents=True, exist_ok=True); src = W / f"{SLUG}.mp4"; big = C["limit_mb"] * 2 ** 20
    if not src.exists(): sys.exit("no clean video: run render first (review has the captions in the picture)")
    tmp = W / "publish.mp4"
    if src.stat().st_size < big: shutil.copy(src, tmp); how = "as rendered"
    else:
        for crf in (23, 25, 27, 29, 31):       # the picture is made smaller only as far as the size limit needs
            sh("ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-crf", crf, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", tmp); how = f"crf {crf}"
            if tmp.stat().st_size < big: break
        else: sys.exit("still over the size limit at crf 31")
    shutil.move(tmp, dst / f"{SLUG}.mp4"); shutil.copy(W / f"{SLUG}.vtt", dst / f"{SLUG}.vtt")
    a, b = map(int, str(S.get("poster", f"1.{len(STEPS[0]['lines'])}")).split(".")); node(E / "tools.cjs", "stills", W, f"{a}.{b}"); sh("ffmpeg", "-v", "error", "-y", "-i", W / f"stills/{a:02d}-{b:02d}.png", "-q:v", "3", "-update", "1", dst / f"{SLUG}.jpg")
    secs = round(seconds(dst / f"{SLUG}.mp4")); (dst / f"{SLUG}.json").write_text(json.dumps({"slug": SLUG, "lesson": S.get("lesson", ""), "title": S["title"], "claim": S["claim"], "secs": secs, "res": "1920,1080", "pace": PACE}, indent=1, ensure_ascii=False))
    print(f"{dst / SLUG}.mp4: {clock(secs)}, {(dst / f'{SLUG}.mp4').stat().st_size / 2 ** 20:.1f} MiB ({how}), with .vtt, .jpg and .json")


# ---------------------------------------------------------------- a new video, a new computer
def new():
    F.mkdir(parents=True, exist_ok=True)
    if (F / "story.json").exists(): sys.exit(f"{F} has a story.json already")
    for n in ("story.json", "scenes.js"): shutil.copy(E / "template" / n, F / n)
    s = json.loads((F / "story.json").read_text()); s["slug"] = F.name + "-concept"; s["lesson"] = F.name; (F / "story.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n"); print(f"{F}: fill in story.json first, and let the person agree on it before any picture")


def doctor():
    ok = True
    def row(name, good, fix): nonlocal ok; ok = ok and good; print(f"{'ok     ' if good else 'MISSING'} {name}" + ("" if good else f": {fix}"))
    for p in ("ffmpeg", "ffprobe", "node"): row(p, bool(shutil.which(p)), "install it (macOS: brew install ffmpeg node)")
    chrome = any(os.path.exists(p) for p in ("/Applications/Google Chrome.app", "/usr/bin/google-chrome", "/opt/google/chrome/chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe")); row("Google Chrome", chrome, "install it")
    row("playwright-core", (pathlib.Path(C["node_modules"]) / "playwright-core").exists(), f"cv.py . setup (looked in {C['node_modules']})")
    def has(py, mod): return os.path.exists(py) and subprocess.run([py, "-c", f"import {mod}"], capture_output=True).returncode == 0
    row("score (numpy, scipy)", has(C["python"]["score"], "numpy, scipy"), "cv.py . setup"); row("speech check (faster_whisper, soundfile)", has(C["python"]["hear"], "faster_whisper, soundfile"), "cv.py . setup")
    row("voice model (mlx_audio, soundfile)", has(C["python"]["voice"], "mlx_audio, soundfile"), "cv.py . setup (an Apple Silicon Mac only; on another computer record the voice on such a Mac and copy the folder voice/)")
    row(f"reference clip of the voice {C['voice']}", bool(refs()), "install the my-clone-voices skill, or set refs in cv.json"); print("ready" if ok else "not ready"); return 0 if ok else 1


def setup():
    """A Python environment and playwright-core in ~/.cache/concept-video. The models come at the first use (about 4 GB)."""
    CACHE.mkdir(parents=True, exist_ok=True); uv = shutil.which("uv"); v = CACHE / "venv"; mac = sys.platform == "darwin" and os.uname().machine == "arm64"; pk = ["numpy", "scipy", "soundfile", "faster-whisper==1.2.1"] + (["mlx-audio"] if mac else [])
    if not v.exists(): subprocess.run([uv, "venv", "--python", "3.13", v] if uv else [sys.executable, "-m", "venv", v], check=True)
    subprocess.run([uv, "pip", "install", "--python", v / "bin/python", *pk] if uv else [v / "bin/python", "-m", "pip", "install", *pk], check=True)
    subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--prefix", CACHE, "playwright-core@^1.66.0"], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
    F = pathlib.Path(sys.argv[1]).expanduser().resolve(); A = sys.argv[2:]; C = config(F)
    if A[0] in ("new", "doctor", "setup"): sys.exit({"new": new, "doctor": doctor, "setup": setup}[A[0]]())
    S = json.loads((F / "story.json").read_text()); STEPS = S["steps"]; SLUG = S["slug"]; PACE = float(os.environ.get("CV_PACE") or S.get("pace") or C["pace"]); WORDS = {**SAY, **C["say"], **S.get("say", {})}
    W = pathlib.Path(NM).resolve() if NM else pathlib.Path(os.path.normpath(C["_at"] / C["work"].format(**S))) if C["work"] else F / ".work"; W.mkdir(parents=True, exist_ok=True)
    ALL = {"text": text, "voice": voice, "time": timing, "build": build, "look": look, "check": check, "render": render, "review": lambda o=None: render(o, True), "frames": frames, "listen": listen, "publish": publish, "objects": objects}; fail = 0
    while A:
        st = A.pop(0); arg = [A.pop(0)] if st in ("look", "render", "review") and A and re.match(r"^(all|[\d.,]+)$", A[0]) else []
        if st not in ALL: sys.exit(f"no stage {st}\n{__doc__}")
        print(f"[{SLUG}] {st}", flush=True); fail += ALL[st](*arg) or 0
    sys.exit(1 if fail else 0)
