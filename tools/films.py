#!/usr/bin/env python3
"""films.py: the state of each film. filmq.py, filmwatch.py, filmready.py, stageq.py and tracker.py import it; it does nothing by itself.
A step (voice, time, render) is done when build/films/<id>/q/<step> has the fingerprint of the words (voice, time) or of the film (render). So a change of a sentence starts it again, and old takes with the same words are used again."""
import hashlib, json, os, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, IDS, need
Q = T / "build/filmq"; CV = T / "build/engine/engine/cv.py"; S = T / "videos/films"; B = T / "build/films"; WEB = T / "web/video/film"; STEPS = ("voice", "time", "render")
ENV = {**os.environ, "NODE_PATH": os.path.expanduser("~/.cache/explainer-video/node_modules")}; Q.mkdir(parents=True, exist_ok=True)
h = lambda *b: hashlib.sha256(b"".join(b)).hexdigest()[:16]
def there(i): return (S / i / "story.json").exists()


def opened(i):
    """The lanes take a film by themselves when its words and its pictures are finished: story.json, scenes, and the part "## Check" in brief/stories/notes/<id>.md (the fresh checker writes it). A film named on the command line needs only its story.json."""
    n = T / f"brief/stories/notes/{i}.md"; return there(i) and any((S / i).glob("scenes*.js")) and n.exists() and "\n## Check" in n.read_text()


def words(i):
    """The fingerprint of what the voice says. Of the shared words in cv.json ("say") only the ones that this film uses count, so a new word for one lesson does not start all others again."""
    if not there(i): return "-"
    s = json.loads((S / i / "story.json").read_text()); L = [x["lines"] for x in s["steps"]]; t = " ".join(l for x in L for l in x); say = {k: v for k, v in (json.loads((S / "cv.json").read_text()).get("say") or {}).items() if k in t}
    return h(json.dumps([L, s.get("say"), s.get("pace"), say], sort_keys=True).encode())


def film(i):
    """The fingerprint of the film, exactly as `cv.py ... record` writes it (source() in build/engine/engine/check/stages.py, 3.9.0): story, scenes, parts, commands.txt, and the mark of the zsh terminal."""
    F = S / i
    if not there(i): return "-"
    look = json.loads((F / "story.json").read_text()).get("terminal") or json.loads((S / "cv.json").read_text()).get("terminal") or "homebrew"; look = os.environ.get("CV_TERMINAL") or look
    return h(*[p.name.encode() + p.read_bytes() for p in [F / "story.json", *sorted(F.glob("scenes*.js")), *sorted(F.glob("parts*.js")), *F.glob("commands.txt")]], b"zsh" if look == "zsh" else b"")


def closed(i): p = S / "checks" / f"{i}.txt"; m = re.search(r"^film: (\w+)", p.read_text(), re.M) if p.exists() else None; return bool(m) and m[1] == film(i)
def mark(i, k): p = B / i / "q" / k; return p.read_text() if p.exists() else ""
def ok(i, k): return there(i) and mark(i, k) == (film(i) if k == "render" else words(i))
def failed(i, k): return there(i) and mark(i, k + ".bad") == film(i) + words(i)


def alive(p):
    try: os.kill(int(p.read_text()), 0); return True
    except PermissionError: return True
    except (OSError, ValueError): return False
def at(k):
    """The film that a lane of this kind has in work now."""
    return [q.read_text() for q in sorted(Q.glob(f"{k}*.now")) if alive(q.with_suffix(".pid"))]
