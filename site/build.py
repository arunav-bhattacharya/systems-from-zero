#!/usr/bin/env python3
"""Compile content/ into the site (the engine of JVM Workbench, adapted to Systems from Zero).

  python3 site/build.py            -> web/index.html, web/lessons/<id>.json, web/search.json, web/fonts/, web/stage/
                                      for Cloudflare, and build/preview.html (one self-contained file)
  python3 site/build.py --look     -> only the look: the style, script and fonts in web/ are rebuilt, and the lessons
                                      already published there stay as they are

It reads both shapes of a lesson record:
  format 1 (the first course): opening, closing, sections with h/body/figure{svg,caption}/sim/stepper/try/refs,
           compare (java/kotlin or a/b), worked, lab, drill, recap, quiz, terms, explain_back, deeper, sources
  format 2 (brief/LESSON2.md): before, analogy, in_your_world, mistake, figures with title/lead/svg/phone/legend,
           no_figure, compare as a table, and the lesson diagram "stage"
Flashcards in a record are ignored: the site has no review cards.

Needs: pip install markdown pygments. When this python3 has no markdown module, the script runs itself again with
a Python that has it (SITE_PY, or one of the usual places on the Mac of the owner).

The code of a page (terminals, the code editor) comes from site/codeblock.py, and its look is site/code.css.

Overrides (each one is optional; tools/cleanbuild.sh and the tests use them): SFZ_WEB (the output folder; with it,
build/preview.html is not written), SFZ_CONTENT (another folder for content/, for example with a changed lesson), SFZ_FILMS
(the stories of the films, default videos/films), SFZ_VIDEO (the posters and captions of the lesson videos, default web/video), SFZ_STORY (the story files, default
story/ in the content folder), SFZ_STORY_MEDIA (the finished story videos, default web/video/story).
"""
import base64, html, json, os, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _python_with_markdown():
    """mistakes.md: after a restart, python3 was another version with no markdown module. Find one that has it."""
    try:
        import markdown, pygments  # noqa: F401
        return
    except ImportError:
        pass
    import shutil, subprocess
    cands = [os.environ.get("SITE_PY"), "/usr/local/bin/python3", "/Library/Frameworks/Python.framework/Versions/3.14/bin/python3",
             "/usr/local/bin/python3.14", "/opt/homebrew/bin/python3", shutil.which("python3"), "/usr/bin/python3"]
    for p in cands:
        if not p or not os.path.exists(p) or os.path.realpath(p) == os.path.realpath(sys.executable):
            continue
        if subprocess.run([p, "-c", "import markdown, pygments"], capture_output=True).returncode == 0:
            os.execv(p, [p, *sys.argv])
    sys.exit("site/build.py needs the modules markdown and pygments: pip install markdown pygments (or set SITE_PY)")


_python_with_markdown()

import markdown  # noqa: E402

sys.path.insert(0, str(ROOT / "site"))
import validate  # noqa: E402  (only lessons that pass the brief are published)
from codeblock import box, place_of, prompt  # noqa: E402  (the terminals and the code editor)
SITE = ROOT / "site"
CONTENT = validate.CONTENT
WEB = pathlib.Path(os.environ.get("SFZ_WEB") or ROOT / "web").resolve()
STORY = pathlib.Path(os.environ.get("SFZ_STORY") or CONTENT / "story")
STORY_MEDIA = pathlib.Path(os.environ.get("SFZ_STORY_MEDIA") or ROOT / "web/video/story")
VIDEO = pathlib.Path(os.environ.get("SFZ_VIDEO") or ROOT / "web/video")   # posters and captions of the lesson videos; their MP4s are on the GitHub release "videos"
REPO = "https://github.com/arunav-bhattacharya/systems-from-zero"
KEY = "sfz-v1"                      # the saved progress of a reader. Never change it
CHECKED = "December 2026"           # "Facts checked: <Month> <Year>", the only date on the site (course.json "checked" wins)


LANG_NAME = {"java": "Java", "kotlin": "Kotlin"}
# ```sql transfer.sql:3 names the file of the tab and the line of the caret. "solo" marks a Java or Kotlin sample with no twin
FILE = r"[ \t]+(?!solo\b)[\w./:,-]+"
FENCE = r"```([\w+-]*)([ \t]+[\w./:,-]+)?[ \t]*\n(.*?)```"
INSIDE = r"((?:(?!```).)*)"   # the code of one fence, never over its end
TWINS = rf"```(java|kotlin)({FILE})?[ \t]*\n{INSIDE}```\s*```(?!\1)(java|kotlin)({FILE})?[ \t]*\n{INSIDE}```"


def pair_item(lang, sample):
    return f'<div class="pi" data-lang="{lang}">{sample}</div>'


def pair(items, side=False):
    """Java and Kotlin versions of one sample; the reader's Java/Kotlin/Both switch picks what shows."""
    tabs = "".join(f'<button data-act="lang" data-lang="{k}">{v}</button>' for k, v in (("java", "Java"), ("kotlin", "Kotlin"), ("both", "Both")))
    return f'<div class="pair{" cols2" if side else ""}"><div class="pairbar" role="group" aria-label="Code language">{tabs}</div>{"".join(items)}</div>'


def table_cell(m):
    """The code of a cell: whole_words. A name such as amount_minor that is no code can break after its "_"."""
    cell = re.sub(r"<code>([^<]*)</code>", whole_words, m[0])
    parts = re.split(r"(<code>.*?</code>|<[^>]+>)", cell, flags=re.S)
    return "".join(x if x.startswith("<") else re.sub(r"(?<=\w)_(?=\w)", "_<wbr>", x) for x in parts)


def whole_words(m):
    words = (f'<span class="whole">{w}</span>' if len(html.unescape(w)) <= 16 else w for w in m[1].split(" "))
    return "<code>" + " ".join(words) + "</code>"


def md(text):
    """Block Markdown with highlighted fenced code. A ```java fence directly followed by a
    ```kotlin fence (either order) becomes one Java/Kotlin pair."""
    if not text:
        return ""
    blocks = []

    def one(lang, code, info):
        info = (info or "").strip()
        return box(lang, code, info="" if info == "solo" else info)

    def stash_pair(m):
        items = sorted([m.group(1, 3, 2), m.group(4, 6, 5)], key=lambda x: x[0] != "java")  # Java first
        blocks.append(pair([pair_item(lang, one(lang, code, info)) for lang, code, info in items]))
        return f"\n\nCODEBLOCK{len(blocks) - 1}X\n\n"

    def stash(m):
        blocks.append(one(m.group(1), m.group(3), m.group(2)))
        return f"\n\nCODEBLOCK{len(blocks) - 1}X\n\n"

    text = re.sub(TWINS, stash_pair, text, flags=re.S)
    text = re.sub(FENCE, stash, text, flags=re.S)
    out = markdown.markdown(text, extensions=["tables", "sane_lists"], output_format="html")
    out = re.sub(r"<p>CODEBLOCK(\d+)X</p>", lambda m: blocks[int(m.group(1))], out)
    # external links open in a new tab
    out = re.sub(r'<a href="(https?://[^"]+)"', r'<a href="\1" target="_blank" rel="noopener"', out)
    # in a table, a short word of code stays whole: a line breaks only between the words (app.js, fitTables, has the next steps)
    out = re.sub(r"<t[dh][^>]*>.*?</t[dh]>", table_cell, out, flags=re.S)
    out = out.replace("<table>", '<div class="tablewrap"><table>').replace("</table>", "</table></div>")
    # format 2 lessons end each part with one next action; the page sets it apart
    out = re.sub(r"<p>Next action: (.)", lambda m: f'<p class="nextact"><span class="label">Next action</span>{m.group(1).upper()}', out)
    return out


def inline(text):
    h = md(text or "").strip()
    m = re.fullmatch(r"<p>(.*)</p>", h, flags=re.S)
    return m.group(1) if m and "<p>" not in m.group(1) else h


def sheet_ids(html_):
    """Each topic (h2) of a cheat sheet gets an id, so the sheet page has contents and a search result lands on it."""
    seen = set()

    def one(m):
        base = "cs-" + (re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", m.group(1)).lower()).strip("-")[:48] or "topic")
        k, n = base, 2
        while k in seen:
            k, n = f"{base}-{n}", n + 1
        seen.add(k)
        return f'<h2 id="{k}">{m.group(1)}</h2>'
    return re.sub(r"<h2>(.*?)</h2>", one, html_)


def mcq(q):
    return {"q": inline(q["q"]), "options": [inline(o) for o in q["options"]], "answer": q["answer"],
            "why": inline(q.get("why", "")), "from": q.get("from")}


def code(c, title=""):
    """A sample of a try box, of the drill or of a comparison: {"box": its HTML, and what the page needs beside it}."""
    if not c or not c.get("src"):
        return None
    lang = c.get("lang", "text")
    if lang == "md":   # an answer in words is normal text
        return {"lang": "md", "box": f'<div class="prose">{md(c["src"])}</div>'}
    f, at = c.get("file", ""), c.get("caret")   # "caret": 6 or "5,9-11" marks lines, as the number in a fence does
    info = f.split("/")[-1] + (f":{at}" if at else "")
    title = c.get("title") or title
    with prompt(place_of(title), c.get("terminal")):
        out = {"lang": lang, "file": f, "box": box(lang, c["src"], title, info, c.get("run", ""), c.get("on", ""), c.get("in", ""))}
    if c.get("alt"):
        out["alt"] = code(c["alt"])
    return out


def compare(c):
    """Three shapes: Java and Kotlin, two samples a and b, or a table (format 2: head and rows)."""
    out = {"title": inline(c.get("title", "")), "note": md(c.get("note", ""))}
    if c.get("java") and c.get("kotlin"):
        return {**out, **{k: code({**c[k], "lang": k}) for k in ("java", "kotlin")}}
    if c.get("rows"):
        return {**out, "head": [inline(x) for x in c.get("head", [])], "rows": [[inline(x) for x in row] for row in c["rows"]]}
    return {**out, **{k: {**(code(c[k], c[k].get("label", "")) or {}), "label": c[k].get("label", "")} for k in ("a", "b")}}


def worked_step(s):
    """A step of the worked example: the text, and a sample (with its twin in the other language)."""
    def sample(src, lang):
        return code({"src": src, "lang": lang or "text", "terminal": s.get("terminal"), "file": s.get("file", ""), "caret": s.get("caret")})
    out = {"say": md(s.get("say", "")), "code": sample(s.get("code"), s.get("lang"))}
    if out["code"] and s.get("alt_code"):
        out["code"]["alt"] = sample(s["alt_code"], s.get("alt_lang"))
    return out


def zoom(z):
    """A picture that the reader goes into. {title, lead, caption, wide and phone: {svg, views: {stop: [x, y, w, h]}}, stops: [...]}.
    A stop: {id, name, sign (a small svg), text, cmd (optional), near (optional)}. The first stop is the full picture. In the svg,
    a thing of a stop has data-act="zoom" data-z="<id>": a press on it goes there. near is a CSS selector for the parts that
    stay strong at this stop, for example [data-in~=node-1]; without it, only the thing itself stays strong."""
    return {**z, **{k: inline(z[k]) for k in ("title", "lead", "caption")},
            "stops": [{**q, "text": inline(q["text"]), "cmd": box("text" if q["cmd"].startswith("$ ") else "bash", q["cmd"]) if q.get("cmd") else ""} for q in z["stops"]]}


def stepper(st):
    return {"title": st.get("title", ""), "intro": inline(st.get("intro", "")),
            "frames": [{"svg": f["svg"], "say": md(f.get("say", ""))} for f in st.get("frames", [])]}


def figure(f):
    out = {"svg": f["svg"], "caption": inline(f.get("caption", ""))}
    if f.get("title"):   # a format 2 figure: title, lead, a wide and a phone drawing, and a legend for the phone
        out.update({"title": inline(f["title"]), "lead": inline(f.get("lead", "")), "phone": f.get("phone", "")})
        if f.get("legend"):
            out["legend"] = [{**x, "text": inline(x["text"])} for x in f["legend"]]
    return out


SHORT_HEADS = {}
for _p in sorted((CONTENT / "short-heads").glob("*.json")):
    SHORT_HEADS.update(json.loads(_p.read_text()))


def short_heads(L):
    """Short part headings, figure titles, try titles and stage step titles (content/short-heads/*.json, keyed by
    lesson id, then h / fig / try / step, then the position). The lesson file keeps the long text; the page shows the
    short one. Anchors are numbered (#s0, #s1), so no link changes. Each entry is [long, short]: it applies only
    while the lesson still has that long title there, so a rewritten lesson never gets an old short title."""
    S = SHORT_HEADS.get(L.get("id"))
    if not S:
        return L
    L = json.loads(json.dumps(L))

    def pick(kind, i, cur):
        e = S.get(kind, {}).get(str(i))
        return e[1] if isinstance(e, list) and e[0] == cur else cur

    for i, s in enumerate(L.get("sections", [])):
        s["h"] = pick("h", i, s["h"])
        if isinstance(s.get("figure"), dict) and s["figure"].get("title"):
            s["figure"]["title"] = pick("fig", i, s["figure"]["title"])
        if isinstance(s.get("try"), dict) and s["try"].get("title"):
            s["try"]["title"] = pick("try", i, s["try"]["title"])
    for i, st in enumerate((L.get("stage") or {}).get("steps", []) if isinstance(L.get("stage"), dict) else []):
        st["title"] = pick("step", i, st.get("title", ""))
    return L


def section(L, s):
    """One part of a lesson."""
    t = s.get("try")
    with prompt(s.get("terminal")):   # a part can work in its own folder
        return {
            "h": inline(s["h"]), "html": md(s.get("body", "")),
            "figure": figure(s["figure"]) if s.get("figure") else None,
            "uml": {"title": inline(s["uml"]["title"]), "lead": inline(s["uml"].get("lead", "")), "svg": s["uml"]["svg"],
                    "phone": s["uml"].get("phone", ""), "caption": inline(s["uml"].get("caption", ""))} if s.get("uml") else None,
            "sim": s.get("sim"),
            **({"zoom": zoom(s["zoom"])} if s.get("zoom") else {}),
            "stepper": stepper(s["stepper"]) if s.get("stepper") else None,
            "try": {"title": inline(t.get("title", "")), "minutes": t.get("minutes", 3),
                    "steps": [inline(x) for x in t.get("steps", [])], "code": code(t.get("code")),
                    "expect": md(t.get("expect", ""))} if t else None,
            "refs": [{"title": inline(r["title"]), "url": r["url"], "kind": r.get("kind", "read")} for r in s.get("refs", [])],
            "aside": {"title": inline(s["aside"].get("title", "")), "html": md(s["aside"].get("body", ""))} if s.get("aside") else None,
            **({"q": inline(s.get("q", "")), "next": inline(s.get("next", "")), "box": s.get("box", "")} if L.get("film") else {}),
        }


COURSE_PLACE = json.loads((CONTENT / "course.json").read_text()).get("terminal")   # the folder, branch and shell of each terminal


def lesson(L, n, track):
    with prompt(COURSE_PLACE, L.get("terminal")):
        return lesson_record(L, n, track)


def lesson_record(L, n, track):
    secs = [section(L, s) for s in L.get("sections", [])]
    lab = L.get("lab") or {}
    return {
        "id": L["id"], "track": track["id"], "n": n, "title": L["title"], "ready": True,
        **({"format": 2, "before": [{"id": b["id"], "title": validate.TITLES.get(b["id"], ""), "idea": inline(b["idea"])}
                                    for b in L.get("before", [])]} if L.get("format") == 2 else {}),
        "minutes": L.get("minutes", 35), "goal": inline(L.get("goal", "")),
        "warmup": mcq(L["warmup"]) if L.get("warmup") else None,
        "opening": md(L.get("opening", "")), "closing": md(L.get("closing", "")),
        "sections": secs,
        "analogy": md(L.get("analogy", "")), "world": md(L.get("in_your_world", "")), "mistake": md(L.get("mistake", "")),
        "compare": compare(L["compare"]) if L.get("compare") else None,
        "worked": {"title": inline(L["worked"].get("title", "")),
                   "steps": [worked_step(s) for s in L["worked"].get("steps", [])]} if L.get("worked") else None,
        "lab": {"title": inline(lab.get("title", "")), "minutes": lab.get("minutes", 12), "files": lab.get("files", []),
                "module": validate.lab_module(L, track), "needs": lab.get("needs", []),
                "run": (code({"lang": "bash", "src": lab.get("run", ""), "terminal": {"dir": "labs"}}, "Run the tests") or {}).get("box", ""), "steps": [inline(x) for x in lab.get("steps", [])],
                "hints": [inline(x) for x in lab.get("hints", [])], "done": inline(lab.get("done_when", ""))} if lab else None,
        "drill": {"title": inline(L["drill"].get("title", "")), "minutes": L["drill"].get("minutes", 5),
                  "prompt": md(L["drill"].get("prompt", "")),
                  "answer": code(L["drill"].get("answer"), "Answer")} if L.get("drill") else None,
        "recap": [inline(x) for x in L.get("recap", [])],
        "quiz": [mcq(q) for q in L.get("quiz", [])],
        "terms": [{"term": inline(t["term"]), "plain": inline(t["plain"])} for t in L.get("terms", [])],
        "explain": {"prompt": inline(L["explain_back"]["prompt"]), "answer": md(L["explain_back"]["answer"])} if L.get("explain_back") else None,
        "deeper": {"minutes": L["deeper"].get("minutes", 10), "html": md(L["deeper"].get("body", ""))} if L.get("deeper") else None,
        "sources": [{"title": inline(s["title"]), "url": s["url"]} for s in L.get("sources", [])],
        **stage_of(L), **film_of(L),
    }


FILMS, FILM_MEDIA = pathlib.Path(os.environ.get("SFZ_FILMS") or ROOT / "videos/films"), ROOT / "web/video/film"


def film_of(L):
    """A lesson with a film (the key "film": its folder in videos/films): the lead, and the film with one chapter for each part.
    A part names its steps of the film in "steps": [from, to] and the moment of its picture in "still": "9.6" (step 9, at 60 %).
    The first picture is the opening, just before its title comes. The four files of `cv.py publish` are in web/video/film/."""
    slug = L.get("film")
    if not slug:
        return {}
    out = {"lead": inline(L.get("lead", ""))}
    S = json.loads((FILMS / slug / "story.json").read_text())
    f = {x: FILM_MEDIA / f"{slug}.{x}" for x in ("mp4", "jpg", "vtt", "json")}
    if not all(p.exists() for p in f.values()):
        print(f"film {slug} is not made yet: the page of {L['id']} shows no film", file=sys.stderr)
        return dict(out, film={"slug": slug, "claim": inline(S["claim"]), "chapters": []})
    import hashlib, subprocess
    J, vtt = json.loads(f["json"].read_text()), f["vtt"].read_text()
    sec = lambda x: sum(float(a) * 60 ** i for i, a in enumerate(reversed(x.split(":"))))
    cues = [sec(a) for a in re.findall(r"(\S+) --> \S+", vtt)]
    if len(cues) != sum(len(s["lines"]) for s in S["steps"]):
        # the story is newer than the film. One film must not stop the pages of the other lessons
        print(f"film {slug}: {len(cues)} captions, but the story has {sum(len(s['lines']) for s in S['steps'])} lines, so the page of {L['id']} shows no film until it is made again", file=sys.stderr)
        return dict(out, film={"slug": slug, "claim": inline(S["claim"]), "chapters": []})
    at, q = [], 0
    for s in S["steps"]:
        at.append(max(0, cues[q] - .6)); q += len(s["lines"])
    end = at + [J["secs"]]
    ch, last = [], 0
    for i, s in enumerate(L["sections"]):
        if not s.get("steps"):
            continue
        a, b = s["steps"]
        if a != last + 1 or b < a or b > len(at):
            sys.exit(f"{L['id']}: the steps {a} to {b} of part {i + 1} do not follow the part before (the film has {len(at)} steps)")
        last = b
        k, part = str(s.get("still") or f"{a}.8").split(".")
        t = end[int(k) - 1] + (end[int(k)] - end[int(k) - 1]) * float("0." + part)
        if i == 0:   # the sentence of the title is named in scenes0.js: off: [6, '@two']
            m = re.search(r"\boff:\s*\[(\d+)\s*,", (FILMS / slug / "scenes0.js").read_text())
            t = cues[int(m[1]) - 1] - .15 if m else t
        pic = WEB / "video/film" / slug / f"part-{i + 1}.jpg"   # a picture is made here, so it goes to the output folder
        pic.parent.mkdir(parents=True, exist_ok=True)
        if not pic.exists() or pic.stat().st_mtime < max(f["mp4"].stat().st_mtime, (CONTENT / f"lessons/{L['id']}.json").stat().st_mtime):
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", f["mp4"], "-frames:v", "1", "-vf", "scale=1280:-2", "-q:v", "4", pic], check=True)
        ch.append({"title": inline(s["h"]), "part": i, "from": 0 if i == 0 else round(at[a - 1], 2), "to": J["secs"] if b == len(at) else round(at[b] - .15, 2),
                   "still": f"video/film/{slug}/part-{i + 1}.jpg?v={hashlib.sha1(pic.read_bytes()).hexdigest()[:8]}"})
    v = hashlib.sha1(f["json"].read_bytes() + str(f["mp4"].stat().st_size).encode()).hexdigest()[:8]   # a new film has a new address
    u = lambda x: f"video/film/{slug}.{x}?v={v}"
    film = {"slug": slug, "claim": inline(S["claim"]), "secs": J["secs"], "src": u("mp4"), "poster": u("jpg"), "vtt": u("vtt"), "mix": J.get("score") or "film", "chapters": ch}
    if J.get("voice"):
        film.update(voice=u("voice.mp4"), scores="scores/scores.json")
    if (FILM_MEDIA / f"{slug}.m4a").exists():
        film["audio"] = u("m4a")
    return dict(out, film=film)


def film_assets():
    """The code that only a lesson with a film loads: the player, the page of the film, and the lesson diagram with the new soft 3D objects
    (site/film/stage/, from the store iso-objects). The names of the diagram engine get the ending Film, so the old engine stays as it is."""
    F = SITE / "film"
    js = "\n;".join(p.read_text() for p in [F / "stage/bundle.js", F / "stage/library.js", *sorted((F / "stage").glob("things-*.js")), SITE / "stage/player.js"])
    for a in ("IsoDiagram", "JWStage", "PRO"):
        js = re.sub(rf"\bwindow\.{a}\b", f"window.{a}Film", js)
    js += "\n;" + (F / "player.js").read_text() + "\n;" + (F / "film.js").read_text()
    css = (F / "stage/iso.css").read_text() + (F / "player.css").read_text() + (F / "film.css").read_text()
    d = WEB / "film"
    d.mkdir(parents=True, exist_ok=True)
    (d / "film.js").write_text(js)
    (d / "film.css").write_text(css)
    import hashlib
    return hashlib.sha1((js + css).encode()).hexdigest()[:8]


def stage_of(L):
    """The stage of a lesson, as the player reads it. A stage with audio (content/stage/<id>/voice.json and one MP3 for
    each step, made by site/stagevoice.py) gets stage.voice. main() copies the MP3 files to web/stage/<id>/."""
    S = L.get("stage")
    if not S or not isinstance(S, dict) or not S.get("steps"):
        return {}
    vf = CONTENT / "stage" / L["id"] / "voice.json"
    if vf.exists():
        import hashlib
        A = json.loads(vf.read_text())["steps"]
        fits = len(A) == len(S["steps"]) and all((vf.parent / a["file"]).exists() and len(a["beats"]) == len(st["beats"]) for a, st in zip(A, S["steps"]))
        if fits:
            S = dict(S, voice={"v": hashlib.sha1("".join(a["sha"] for a in A).encode()).hexdigest()[:8],
                               "steps": [{"src": f"stage/{L['id']}/{a['file']}", "dur": a["dur"],
                                          "beats": [{"t": b["t"], "d": b["d"], "s": b["s"]} for b in a["beats"]]} for a in A]})
        else:
            print(f"stage of {L['id']}: the audio does not fit the steps, so the page gets no voice (run site/stagevoice.py)", file=sys.stderr)
    S = dict(S, steps=[dict(st, beats=[{k: v for k, v in b.items() if k != "voice"} for b in st.get("beats", [])]) for st in S["steps"]])
    return {"stage": S}


def copy_stage_audio():
    """The voice of each stage: content/stage/<id>/<step>.mp3 -> web/stage/<id>/<step>.mp3."""
    import shutil
    shutil.rmtree(WEB / "stage", ignore_errors=True)
    for vf in sorted((CONTENT / "stage").glob("*/voice.json")):
        d = WEB / "stage" / vf.parent.name
        d.mkdir(parents=True, exist_ok=True)
        for a in json.loads(vf.read_text())["steps"]:
            if (vf.parent / a["file"]).exists():
                shutil.copyfile(vf.parent / a["file"], d / a["file"])


def vtt_seconds(p):
    """Length of a video from its captions: the end of the last cue, plus the closing pause."""
    if not p.exists():
        return 0
    ends = re.findall(r"--> (\d+):(\d+):(\d+\.\d+)", p.read_text())
    if not ends:
        return 0
    h, m, s = ends[-1]
    return round(int(h) * 3600 + int(m) * 60 + float(s) + 1)


def lesson_videos():
    """The narrated Manim videos of content/videos.json: {lesson: {section: video}}. A video shows when its poster and its
    captions are in web/video/ (the MP4 itself is on the GitHub release "videos", served by site/worker.js)."""
    vp = CONTENT / "videos.json"
    out = {}
    for v in (json.loads(vp.read_text()).get("videos", []) if vp.exists() else []):
        s = v["slug"]
        if not ((VIDEO / f"{s}.jpg").exists() and (VIDEO / f"{s}.vtt").exists()):
            print(f"video {s} is listed but has no poster or captions yet", file=sys.stderr)
            continue
        meta = VIDEO / f"{s}.json"
        secs = json.loads(meta.read_text())["secs"] if meta.exists() else vtt_seconds(VIDEO / f"{s}.vtt")
        sec = v.get("section") if isinstance(v.get("section"), int) else -1
        out.setdefault(v["lesson"], {})[sec] = {"slug": s, "src": f"video/{s}.mp4", "poster": f"video/{s}.jpg", "vtt": f"video/{s}.vtt",
                                                "secs": secs, "title": inline(v["title"]), "voices": {}}
    return out


def story_done(slug):
    """mistakes.md: a story video counts only when its .mp4, .jpg, .vtt and .json all exist."""
    return all((STORY_MEDIA / f"{slug}.{x}").exists() for x in ("mp4", "jpg", "vtt", "json"))


def concept_videos():
    """The concept videos (brief/STORY.md): one story video for each lesson of content/concept.json "concept" that has
    content/story/<id>.json and finished files web/video/story/<id>.{mp4,jpg,vtt,json}. {lesson: video}."""
    cp = CONTENT / "concept.json"
    ids = set(json.loads(cp.read_text()).get("concept", [])) if cp.exists() else set()
    out = {}
    for sp in sorted(STORY.glob("*.json")) if STORY.exists() else []:
        try:
            v = json.loads(sp.read_text())
        except Exception as e:
            print(f"story {sp.name} does not parse: {e}", file=sys.stderr)
            continue
        lid, slug = v.get("lesson", sp.stem), v.get("slug", sp.stem)
        if lid not in ids:
            continue
        if not story_done(slug):
            print(f"concept video {slug} is written but not rendered yet", file=sys.stderr)
            continue
        out[lid] = {"src": f"video/story/{slug}.mp4", "poster": f"video/story/{slug}.jpg", "vtt": f"video/story/{slug}.vtt",
                    "slug": "concept-" + slug, "secs": json.loads((STORY_MEDIA / f"{slug}.json").read_text())["secs"],
                    "title": inline(v.get("title", "")), "voices": {}, "only": "story", "concept": True}
        if (STORY_MEDIA / f"{slug}.score.mp3").exists():   # its background score (site/storyscore.py), played beside the video
            out[lid]["score"] = f"video/story/{slug}.score.mp3"
    return out


def setup_boxes(C):
    """The terminals of the page "Set up the labs" (app.js, setupPage, has the text around them)."""
    first = C["tracks"][0]
    tests = f"'sfz.{first['id']}.l03.*'"
    boxes = {
        "jdk": ("Terminal", 'curl -s "https://get.sdkman.io" | bash\nsdk install java 25-tem\nsdk install java 21-tem   # the big data labs run Spark on 21\njava -version'),
        "docker": ("Terminal", "docker run --rm hello-world\ndocker compose version"),
        "repo": ("Terminal", f"git clone {REPO}.git\ncd systems-from-zero/labs\n./gradlew :os:solutionTest"),
        "labbox": ("From the labs folder", "docker compose -f env/labbox.yml run --rm box"),
        "down": ("Stop a service and delete its data", "docker compose -f env/postgres.yml down -v"),
        "test": ("Run one lesson's lab tests", f"./gradlew :{first.get('lab')}:test --tests {tests}"),
        "demo": ("Run a demo from a Try it step", "./gradlew :net:demo -Pmain=sfz.net.l06.demo.Boundaries"),
        "solution": ("Check the reference answers (should always pass)", f"./gradlew :{first.get('lab')}:solutionTest --tests {tests}")}
    home = {"jdk", "docker", "repo"}   # these run before the reader has the repository
    out = {}
    for k, (title, src) in boxes.items():
        with prompt(COURSE_PLACE, {"dir": "~", "branch": ""} if k in home else {"dir": "labs"}):
            out[k] = box("bash", src, title)
    return out


def compile_course():
    C = json.loads((CONTENT / "course.json").read_text())
    out = {"title": C["title"], "tagline": C["tagline"], "repo": REPO, "checked": C.get("checked", CHECKED),
           "setup": setup_boxes(C), "tracks": [], "lessons": {}, "order": [], "redirects": C.get("redirects", {}),
           "envs": [{"file": e["file"], "start": e.get("start") or f"docker compose -f env/{e['file']} up -d", "what": inline(e["what"]),
                     "tracks": e["tracks"]} for e in C.get("envs", [])]}
    vids, concepts = lesson_videos(), concept_videos()
    for t in C["tracks"]:
        tp = CONTENT / "tracks" / f"{t['id']}.json"
        T = json.loads(tp.read_text()) if tp.exists() and not validate.check_track(t["id"]).errors else {}
        ids, mods = [], []
        for i, ref in enumerate(t["lessons"], 1):
            ids.append(ref["id"])
            out["order"].append(ref["id"])
            lp = CONTENT / "lessons" / f"{ref['id']}.json"
            if lp.exists() and validate.check_lesson(lp).errors:
                print(f"skipping {ref['id']}: it does not pass site/validate.py yet", file=sys.stderr)
            elif lp.exists():
                try:
                    data = short_heads(json.loads(lp.read_text()))
                    l = out["lessons"][ref["id"]] = lesson(data, i, t)
                    m = validate.lab_module(data, t)
                    if m and m not in mods:
                        mods.append(m)
                    for si, v in vids.get(ref["id"], {}).items():
                        if 0 <= si < len(l["sections"]):
                            l["sections"][si]["video"] = v
                        else:
                            l.setdefault("videos", []).append(v)
                    if ref["id"] in concepts:
                        l["concept"] = concepts[ref["id"]]
                    l["vid"] = sum(1 for sec in l["sections"] if sec.get("video")) + len(l.get("videos", []))
                    continue
                except Exception as e:
                    print(f"warning: {ref['id']} failed to compile: {e}", file=sys.stderr)
            out["lessons"][ref["id"]] = {"id": ref["id"], "track": t["id"], "n": i, "title": ref["title"], "ready": False}
        with prompt(COURSE_PLACE):
            intro, sheet = md(T.get("intro", "")), sheet_ids(md(T.get("cheatsheet", "")))
        out["tracks"].append({
            "id": t["id"], "lab": t.get("lab") or (mods[0] if mods else ""), "labs": mods or [t.get("lab", "")],
            "part": t.get("part", ""), "title": t["title"], "short": t["short"], "lessons": ids,
            "intro": intro, "cheatsheet": sheet,
            "recap": [inline(x) for x in T.get("recap", [])], "quiz": [mcq(q) for q in T.get("quiz", [])],
        })
    # the Video playlists page: the concept videos and every lesson video, each in course order. They are in the page,
    # because a lesson body loads later
    out["concepts"] = [dict(concepts[lid], lid=lid) for lid in out["order"] if lid in concepts and "concept" in out["lessons"][lid]]
    out["videos"] = [dict(v, lid=lid) for lid in out["order"]
                     for v in [*out["lessons"][lid].get("videos", []), *[s["video"] for s in out["lessons"][lid].get("sections", []) if s.get("video")]]]
    # the parts of course.json are the sections of the engine: each part groups its tracks
    out["sections"] = [{"id": p["id"], "title": p["title"], "short": inline(p.get("short", "")),
                        "tracks": [t["id"] for t in C["tracks"] if t.get("part") == p["id"]]} for p in C.get("parts", [])]
    flat = [tid for s in out["sections"] for tid in s["tracks"]]
    if out["sections"] and flat != [t["id"] for t in C["tracks"]]:
        sys.exit("course.json: every track needs a part, and the parts must keep the order of the tracks")
    # short page titles (content/short-titles.json): the full title stays for search and the browser tab
    short = json.loads((CONTENT / "short-titles.json").read_text()) if (CONTENT / "short-titles.json").exists() else {}
    for lid, l in out["lessons"].items():
        l["full"] = l["title"]
        l["title"] = short.get(lid, l["title"])
    return out


# The faces served with the site, all under the SIL Open Font License: Inter for text, titles and every label in a
# figure (the Origin design system), Maple Mono Normal for code (the default) and JetBrains Mono. Literata and IBM Plex Sans were the faces of the first
# look of this site, and CMU Serif was the face of its figures: the reader can pick each one in the Style menu.
# A browser loads a face only when a text uses it. Each other face of the menu comes from Google Fonts.
FONTS = [
    ("Inter", "normal", 400, "inter-400.woff2"), ("Inter", "italic", 400, "inter-400i.woff2"),
    ("Inter", "normal", 500, "inter-500.woff2"), ("Inter", "normal", 600, "inter-600.woff2"), ("Inter", "normal", 700, "inter-700.woff2"),
    ("JetBrains Mono", "normal", 400, "jetbrains-mono-400.woff2"), ("JetBrains Mono", "normal", 600, "jetbrains-mono-600.woff2"),
    # the code font (the owner, 2026-12-27: "Use Maple Mono Normal, signs joined"). No font service has the Normal form, so the files are ours, with the licence beside them
    *(("Maple Mono Normal", "normal", w, f"maple-mono-normal-{w}.woff2") for w in (400, 500, 600, 700)),
    ("Literata", "normal", 400, "literata-400.woff2"), ("Literata", "italic", 400, "literata-400i.woff2"),
    ("Literata", "normal", 600, "literata-600.woff2"), ("Literata", "italic", 600, "literata-600i.woff2"),
    ("IBM Plex Sans", "normal", 400, "ibm-plex-sans-400.woff2"), ("IBM Plex Sans", "normal", 500, "ibm-plex-sans-500.woff2"),
    ("IBM Plex Sans", "normal", 600, "ibm-plex-sans-600.woff2"),
    ("CMU Serif", "normal", 400, "cmu-serif-400.woff2"), ("CMU Serif", "italic", 400, "cmu-serif-400i.woff2"),
]
LOCAL_FONTS = sorted({f[0] for f in FONTS})


def font_css(inline_):
    out = []
    for fam, style, weight, f in FONTS:
        src = ("data:font/woff2;base64," + base64.b64encode((SITE / "fonts" / f).read_bytes()).decode()) if inline_ else f"/fonts/{f}"
        out.append(f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};font-display:swap;src:url({src}) format('woff2')}}")
    return "".join(out)


# the tab icon is the brand mark: four layers, the stack under a service
ICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 16 16"><rect width="16" height="16" rx="3" fill="#ffffff"/>'
        + "".join(f'<rect x="{x}" y="{y}" width="{w}" height="2" rx="1" fill="#17233f" fill-opacity="{o}"/>'
                  for x, y, w, o in [(6, 2.2, 4, 1), (4.5, 5.6, 7, .78), (3, 9, 10, .56), (1.5, 12.4, 13, .36)]) + "</svg>")


STAGE_JS = ["bundle.js", "library.js", *sorted(f.name for f in (SITE / "stage").glob("things-*.js")), "player.js"]   # site/stage/, in load order


def page(course, mode, data=None):
    """data: the course JSON already serialised for the page (the --look build reuses the published one)."""
    css = (SITE / "style.css").read_text() + (SITE / "stage/stage.css").read_text() + (SITE / "code.css").read_text()
    stage_js = "\n".join((SITE / "stage" / f).read_text() for f in STAGE_JS).replace("</script", "<\\/script")
    style_js = (SITE / "origin-style.js").read_text().replace("</", "<\\/")   # the Style menu; it puts the saved choices on <html> before the first paint
    js = (SITE / "kit/characters.js").read_text() + (SITE / "kit/origin.js").read_text() + (SITE / "figtint.js").read_text() + (SITE / "app.js").read_text()   # the Origin kit draws the key diagram of the home page
    data = data or json.dumps(course, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    fonts = f"<style>{font_css(mode == 'preview')}</style>"
    if mode != "preview":
        fonts += '\n<link rel="preload" href="/fonts/maple-mono-normal-400.woff2" as="font" type="font/woff2" crossorigin>'
    body = (f'<title>{html.escape(course["title"])}</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n'
            f'<meta name="description" content="{html.escape(course["tagline"])}">\n{fonts}\n<style>{css}</style>\n'
            # the defaults of this course for the Style menu: Playpen Sans at 350, Maple Mono Normal for code, the colours "Fast" for a command, and the light theme (a theme saved by the first look still counts)
            f'<script>(function(){{var t;try{{t=JSON.parse(localStorage.getItem("{KEY}")||"{{}}").theme}}catch(e){{}}'
            f'window.OriginLocalFonts={json.dumps(LOCAL_FONTS)};'
            f'window.OriginDefaults={{text:"Playpen Sans",title:"Playpen Sans",diagram:"Playpen Sans",code:"Maple Mono Normal",weight:350,dweight:350,cmdtheme:"fast",theme:t==="dark"?"dark":"light"}}}})();</script>\n'
            f'<script>{style_js}</script>\n'
            f'<div id="app"></div>\n'
            f'<script type="application/json" id="course">{data}</script>\n'
            f'<script>{stage_js}</script>\n'
            f'<script>{js}</script>\n')
    if mode == "preview":
        return body
    return ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
            f'<link rel="icon" href="data:image/svg+xml,{urllib.parse.quote(ICON)}">\n'
            + body.split("\n<div id=\"app\">")[0]
            + '\n</head>\n<body>\n<div id="app"></div>\n'
            + body.split('<div id="app"></div>\n', 1)[1]
            + "</body>\n</html>\n")


CORE = {"id", "track", "n", "title", "ready", "minutes", "goal", "quiz", "terms", "vid"}
SKIP_KEYS = {"concept", "svg", "phone", "spot", "story", "src", "url", "poster", "vtt", "voices", "sim", "secs", "lang", "answer",
             "from", "id", "track", "n", "ready", "minutes", "frames", "stage", "module", "slug"}


def plain(x):
    """Every bit of readable text inside a compiled lesson part, without tags, for the search index."""
    out = []

    def walk(v):
        if isinstance(v, str):
            out.append(v)
        elif isinstance(v, dict):
            for k, w in v.items():
                if k not in SKIP_KEYS:
                    walk(w)
        elif isinstance(v, list):
            for w in v:
                walk(w)
    walk(x)
    t = " ".join(out)
    t = re.sub(r"<svg.*?</svg>", " ", t, flags=re.S)
    t = re.sub(r"<button.*?</button>", " ", t, flags=re.S)     # the Java / Kotlin / Both switch, the copy button
    t = re.sub(r'<span class="ln".*?</span>', " ", t, flags=re.S)     # the numbers of the lines
    t = t.replace('<span class="tl', ' <span class="tl')     # each line of a terminal
    t = re.sub(r"</?(span|b|i|em|strong|code|a|mark|sub|sup)\b[^>]*>", "", t)   # inline tags: no space, so code reads as written
    t = re.sub(r"<[^>]+>", " ", t)
    return " ".join(html.unescape(t).split())


def search_index(course):
    """One entry per place a reader can land: a lesson section, a lesson block, a track page part, a sheet topic.
    r = route, a = anchor id on that page, k = kind, h = heading, x = text."""
    idx = []

    def add(r, a, k, h, x, v=0):
        x = plain(x)
        if x or h:
            idx.append({"r": r, "a": a, "k": k, "h": plain(h), "x": x, **({"v": 1} if v else {})})
    for t in course["tracks"]:
        tr = f"track-{t['id']}"
        add(tr, "", "Track", t["title"], [t["short"], t["intro"], t["recap"]])
        if t["cheatsheet"]:
            parts = re.split(r'(?=<h2 id=")', t["cheatsheet"])
            add(f"cheatsheets/{t['id']}", "", "Cheat sheet", t["title"] + ": cheat sheet", parts[0])
            for part in parts[1:]:
                m = re.match(r'<h2 id="([^"]+)">(.*?)</h2>', part)
                if m:
                    add(f"cheatsheets/{t['id']}", m.group(1), "Cheat sheet", f"{t['title']} · {m.group(2)}", part[m.end():])
        if t["quiz"]:
            add(tr, "", "Track quiz", t["title"] + ": track quiz", t["quiz"])
        for lid in t["lessons"]:
            L = course["lessons"][lid]
            if not L["ready"]:
                continue
            secs = L["sections"]
            for i, sec in enumerate(secs):
                extra = []
                if i == 0:
                    extra.append(L["analogy"])
                if i == min(1, len(secs) - 1):
                    extra.append(L["world"])
                if i == len(secs) - 1:
                    extra.append(L["mistake"])
                vid = sec.get("video")
                st = sec.get("stepper") or {}
                add(lid, f"s{i}", "Lesson", f"{L['title']} · {sec['h']}",
                    [L.get("full", "") if i == 0 else "", vid["title"] if vid else "", sec["html"], sec.get("try"), sec.get("figure"), sec.get("refs"),
                     st.get("title", ""), [f.get("say", "") for f in st.get("frames", [])], extra], v=bool(vid))
            cmp_label = "Java and Kotlin" if (L.get("compare") or {}).get("java") else "Side by side"
            for key, a, k, label in [("compare", "compare", cmp_label, cmp_label), ("worked", "worked", "Worked example", "Worked example"),
                                     ("lab", "lab", "Lab", "Lab"), ("drill", "drill", "Drill", "From memory"), ("quiz", "quiz", "Quiz", "Quiz"),
                                     ("explain", "explain", "Explain it back", "Explain it back"), ("terms", "terms", "Key terms", "Key terms"),
                                     ("deeper", "deeper", "Go deeper", "Go deeper")]:
                part = L.get(key)
                if part:
                    add(lid, a, k, f"{L['title']} · {label}", [part, L.get("goal") if key == "lab" else ""])
    return idx


def split(course):
    """Web build: keep what the course map and the glossary need in the page, and move each lesson's body to
    web/lessons/<id>.json, fetched when the lesson opens."""
    out = dict(course, lessons={})
    bodies = {}
    for lid, l in course["lessons"].items():
        out["lessons"][lid] = {k: v for k, v in l.items() if k in CORE}
        if l["ready"]:
            bodies[lid] = {k: v for k, v in l.items() if k not in CORE}
            out["lessons"][lid]["remote"] = True
    return out, bodies


def copy_fonts():
    (WEB / "fonts").mkdir(parents=True, exist_ok=True)
    for old in (WEB / "fonts").glob("*.woff2"):  # drop faces the site no longer uses
        if old.name not in {f for *_, f in FONTS}:
            old.unlink()
    for _, _, _, f in FONTS:
        (WEB / "fonts" / f).write_bytes((SITE / "fonts" / f).read_bytes())
    for licence in (SITE / "fonts").glob("*-OFL.txt"):   # the licence goes with the font files
        (WEB / "fonts" / licence.name).write_bytes(licence.read_bytes())


def look_only():
    """Rebuild the style, script and fonts of the published site and leave its lessons alone."""
    old = (WEB / "index.html").read_text()
    m = re.search(r'<script type="application/json" id="course">(.*?)</script>', old, flags=re.S)
    if not m:
        sys.exit("web/index.html has no course data; run a full build first")
    copy_fonts()
    (WEB / "index.html").write_text(page(json.loads(m.group(1)), "web", data=m.group(1)))
    print(f"look only: web/index.html {round((WEB / 'index.html').stat().st_size / 1024)} KB, published lessons unchanged")


def main():
    if "--look" in sys.argv[1:]:
        return look_only()
    course = compile_course()
    ready = sum(1 for l in course["lessons"].values() if l["ready"])
    WEB.mkdir(parents=True, exist_ok=True)
    copy_fonts()
    copy_stage_audio()
    course["filmv"] = film_assets()
    core, bodies = split(course)
    les = WEB / "lessons"
    les.mkdir(exist_ok=True)
    for old in les.glob("*.json"):
        if old.stem not in bodies:
            old.unlink()
    for lid, b in bodies.items():
        (les / f"{lid}.json").write_text(json.dumps(b, ensure_ascii=False, separators=(",", ":")))
    (WEB / "index.html").write_text(page(core, "web"))
    (WEB / "search.json").write_text(json.dumps(search_index(course), ensure_ascii=False, separators=(",", ":")))
    if WEB == (ROOT / "web").resolve():
        (ROOT / "build").mkdir(exist_ok=True)
        (ROOT / "build/preview.html").write_text(page(course, "preview"))
    print(f"{len(course['videos'])} lesson videos, {len(course['concepts'])} concept videos")
    print(f"{ready}/{len(course['lessons'])} lessons ready; web/index.html {round((WEB / 'index.html').stat().st_size / 1024)} KB")


if __name__ == "__main__":
    main()
