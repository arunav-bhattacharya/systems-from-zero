#!/usr/bin/env python3
"""Check lesson and track files against the brief.

Usage:
  python3 site/validate.py content/lessons/txn-07.json [more files...]
  python3 site/validate.py --track txn           # every lesson in a track, plus its track file
  python3 site/validate.py --all                 # everything that exists so far

SFZ_CONTENT names another folder for content/ (for a test).
"""
import json, os, pathlib, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
CONTENT = pathlib.Path(os.environ.get("SFZ_CONTENT") or ROOT / "content").resolve()
COURSE = json.loads((CONTENT / "course.json").read_text())
ORDER = [l["id"] for t in COURSE["tracks"] for l in t["lessons"]]
TITLES = {l["id"]: l["title"] for t in COURSE["tracks"] for l in t["lessons"]}
TRACK_OF = {l["id"]: t for t in COURSE["tracks"] for l in t["lessons"]}

DASHES = re.compile("[—–]| -- ")
BANNED = ["delve", "crucial", "pivotal", "leverage", "seamless", "tapestry", "landscape", "game-changer", "game changer",
          "unlock potential", "empower", "elevate", "vibrant", "meticulous", "testament", "foster", "showcase", "underscore",
          "let's dive", "dive in", "here's the thing", "in conclusion", "in today's", "it's worth noting", "embark",
          "additionally", "moreover", "furthermore", "enhance", "valuable", "transformative", "intricate", "interplay"]
SVG_CLASSES = {"box", "box-a", "box-b", "box-ok", "box-bad", "box-dim", "t", "t-s", "t-m", "t-a", "t-b", "t-ok", "t-bad", "t-code",
               "ln", "ln-d", "ln-a", "ln-bad"}
# Format 2 (lessons redone with the lesson-writer method, see brief/LESSON2.md): figures are flat, follow the
# page theme, and use one accent. Hue roles: sky = your code, mint = a worker or the good path, peach = input,
# lilac = stored data, butter = cache and memory, stone = ground. "acc" marks the one thing the text talks about.
SVG2_CLASSES = {"card", "sky", "mint", "peach", "lilac", "butter", "stone", "acc", "bad", "ghost",
                "lbl", "cap", "num", "code", "sm", "mute", "on-acc", "ln", "ln-r", "ln-b", "axis", "bar", "ah",
                "known", "fld", "f1", "f2", "f3", "nd", "bay", "lamp", "go"}   # a map of a system: fields, nodes with a light, tiles of known things, one good way
ZOOM_CLASSES = SVG2_CLASSES | {"zt", "zb", "cl", "cpl", "pd"}                  # a picture that the reader goes into
OPS = {"read", "add", "write", "set", "lock", "unlock", "check", "note"}
CODE_KEYS = {"src", "code", "svg", "phone", "run", "file", "files", "url", "lang", "id", "op", "alt_code", "alt_lang", "needs", "label"}
# Java and Kotlin side by side: every lesson of a track marked "pairs", or a single lesson marked "pairs"
PAIR_LESSONS = {l["id"] for t in COURSE["tracks"] for l in t["lessons"] if t.get("pairs") or l.get("pairs")}
FIRSTS = {t["lessons"][0]["id"] for t in COURSE["tracks"] if t["lessons"]}
# Lab modules are toolchains (labs/<module>/build.gradle.kts); a lesson's code lives in package sfz.<track>.l<NN>
# inside whichever module has the libraries it needs.
MODULES = {p.parent.name for p in (ROOT / "labs").glob("*/build.gradle.kts")}


def lab_module(L, track):
    for f in (L.get("lab") or {}).get("files", []):
        parts = f.split("/")
        if len(parts) > 2 and parts[0] == "labs":
            return parts[1]
    return track.get("lab")
KEYWORDS = {"synchronized", "volatile", "wait", "final", "out", "in", "suspend", "reified", "where", "flatMap", "map",
            "fsync", "fork", "exec", "mmap", "epoll", "io_uring", "malloc", "strace", "tcpdump", "dig", "curl", "ss",
            "cgroups", "nice", "acks", "linger.ms", "explain", "explain()", "collect()", "iptables", "nodetool", "psql",
            "redis-cli", "kcat", "netcat", "nc", "select", "poll", "kqueue", "sendfile", "unshare", "chroot", "proc",
            "pageinspect", "pg_stat_statements", "kafka-clients", "max.poll.interval.ms", "min.insync.replicas"}
PRODUCT = re.compile(r"(Java|Kotlin|Linux|Kafka|Redis|Spark|Postgres|PostgreSQL|MongoDB|Cassandra|DynamoDB|Neo4j|Iceberg|Delta|Hive|Hadoop|"
                     r"Trino|DuckDB|Flink|TCP|UDP|HTTP|QUIC|TLS|DNS|IP|ARP|NAT|SQL|ACID|CAP|MVCC|WAL|LSM|Raft|Streams|Connect|"
                     r"Registry|Lua|Sentinel|Cluster|Bloom|Merkle|Parquet|ORC|Avro|AWS|JDBC|OS|CPU|RAM|SSD|B-tree|B\+tree|Kubernetes|Docker)")


class Report:
    def __init__(self, name):
        self.name, self.errors, self.warnings = name, [], []

    def err(self, msg): self.errors.append(msg)
    def warn(self, msg): self.warnings.append(msg)


def strip_code(md):
    """Prose only: drop fenced blocks and inline code so dashes inside code don't count."""
    md = re.sub(r"```.*?```", " ", md, flags=re.S)
    return re.sub(r"`[^`]*`", " ", md)


def walk_prose(obj, path, out):
    if isinstance(obj, str):
        out.append((path, obj))
    elif isinstance(obj, list):
        for i, x in enumerate(obj):
            walk_prose(x, f"{path}[{i}]", out)
    elif isinstance(obj, dict):
        for k, v in obj.items():
            if k in CODE_KEYS:
                continue
            walk_prose(v, f"{path}.{k}" if path else k, out)


def check_prose(data, r):
    items = []
    walk_prose(data, "", items)
    for path, s in items:
        p = strip_code(s)
        if DASHES.search(p):
            r.err(f"{path}: em/en dash or ' -- ' in prose: ...{DASHES.search(p).group(0)!r} near {p[max(0, DASHES.search(p).start() - 40):DASHES.search(p).start() + 20]!r}")
        low = p.lower()
        for w in BANNED:
            if re.search(r"\b" + re.escape(w) + r"\b", low):
                r.warn(f"{path}: avoid '{w}'")
        if s.count("```") % 2:
            r.err(f"{path}: unbalanced ``` fence")


def shown(path):
    """The path of a file in a message: from the folder of the repository, if it is in it."""
    return str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else str(path)


CHECKING_PAIRS = [True]
FILE = r"(?:[ \t]+(?!solo\b)[\w./:,-]+)?"   # the file name and the line of a fence: ```sql transfer.sql:3
PAIR = re.compile(rf"```(java|kotlin){FILE}[ \t]*\n(?:(?!```).)*```\s*```(?!\1)(java|kotlin){FILE}[ \t]*\n(?:(?!```).)*```", re.S)
FENCE = re.compile(r"```([\w+-]*)([ \t]+[\w./:,-]+)?[ \t]*\n.*?```", re.S)


def check_pairs(text, where, r, solos):
    if not CHECKING_PAIRS[0]:
        return
    """Every java or kotlin fence must sit right next to its twin in the other language,
    unless it is marked `solo` (```kotlin solo) because the other language has no equivalent."""
    rest = PAIR.sub(" ", text or "")
    for m in FENCE.finditer(rest):
        lang, solo = m.group(1), m.group(2)
        if lang in ("java", "kotlin"):
            if solo and solo.strip() == "solo":
                solos.append(where)
            else:
                r.err(f"{where}: a ```{lang} block needs its {'Kotlin' if lang == 'java' else 'Java'} twin right after it (or mark it ```{lang} solo)")


def check_alt(c, where, r, solos):
    if not CHECKING_PAIRS[0]:
        return
    """Try-it code and drill answers in Java or Kotlin carry `alt`, the same sample in the other language."""
    if not isinstance(c, dict) or c.get("lang") not in ("java", "kotlin"):
        return
    if c.get("solo"):
        solos.append(where)
        return
    other = "kotlin" if c["lang"] == "java" else "java"
    a = c.get("alt")
    if not a or a.get("lang") != other or not a.get("src"):
        r.err(f"{where}: add alt {{lang: {other}, src: ...}} with the same sample in {other.title()} (or set solo: true)")
        return
    f = a.get("file")
    if f and not (ROOT / f).exists():
        r.err(f"{where}.alt.file does not exist: {f}")
    if c.get("file") and not f:
        r.warn(f"{where}: the {c['lang']} version is a runnable demo; make the {other} alt runnable too (alt.file, alt.run)")


def check_mcq(q, where, r, n_opts=(3, 4)):
    if not isinstance(q, dict):
        return r.err(f"{where}: must be an object")
    for k in ("q", "options", "answer", "why"):
        if k not in q:
            r.err(f"{where}: missing '{k}'")
    opts = q.get("options", [])
    if not (n_opts[0] <= len(opts) <= n_opts[1]):
        r.err(f"{where}: needs {n_opts[0]}-{n_opts[1]} options, has {len(opts)}")
    if not isinstance(q.get("answer"), int) or not (0 <= q.get("answer", -1) < len(opts)):
        r.err(f"{where}: answer index out of range")
    if len(set(opts)) != len(opts):
        r.err(f"{where}: duplicate options")


def check_svg(svg, where, r, classes=SVG_CLASSES):
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        return r.err(f"{where}: SVG does not parse: {e}")
    if not root.tag.endswith("svg"):
        r.err(f"{where}: root element must be <svg>")
    if "viewBox" not in root.attrib:
        r.err(f"{where}: <svg> needs a viewBox")
    if "width" in root.attrib or "height" in root.attrib:
        r.warn(f"{where}: drop width/height on <svg>, the viewBox sizes it")
    if "aria-label" not in root.attrib:
        r.warn(f"{where}: add aria-label to <svg>")
    if "o-svg" in root.attrib.get("class", "").split():
        return check_kit_svg(root, where, r)
    # class "known": the tile of a known thing (a logo) has its own colours in each theme, so only its safety is checked
    tiles = {id(x) for k in root.iter() if "known" in k.attrib.get("class", "").split() for x in k.iter()}
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if id(el) in tiles:
            if tag not in ("g", "path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "use", "defs", "linearGradient", "stop"):
                r.err(f"{where}: <{tag}> is not allowed in a tile")
            if any(k.lower().startswith("on") or k.endswith("href") and not v.startswith("#") for k, v in el.attrib.items()):
                r.err(f"{where}: a tile has a script or a link")
            continue
        if tag in ("script", "foreignObject", "filter", "linearGradient", "radialGradient", "image", "style"):
            r.err(f"{where}: <{tag}> is not allowed in diagrams")
        for attr in ("fill", "stroke", "style", "color"):
            v = el.attrib.get(attr)
            if v and v not in ("none", "currentColor") and attr != "style":
                r.err(f"{where}: <{tag} {attr}=\"{v}\"> sets a color inline; use a class")
            if attr == "style" and v:
                r.err(f"{where}: <{tag} style=...> is not allowed; use a class")
        for c in el.attrib.get("class", "").split():
            if c not in classes:
                r.err(f"{where}: unknown SVG class '{c}'")


def check_zoom(z, where, r):
    """A picture that the reader goes into (site/build.py, zoom, has the form)."""
    need(z, ["title", "lead", "caption", "wide", "phone", "stops"], where, r)
    ids = [q.get("id") for q in z.get("stops", [])]
    for i, q in enumerate(z.get("stops", [])):
        need(q, ["id", "name", "sign", "text"], f"{where}.stops[{i}]", r)
    for k in ("wide", "phone"):
        pic = z.get(k, {})
        check_svg(pic.get("svg", "<x/>"), f"{where}.{k}", r, ZOOM_CLASSES)
        if sorted(pic.get("views", {})) != sorted(ids):
            r.err(f"{where}.{k}: each stop needs a view")
        if set(re.findall(r'data-z="([\w-]+)"', pic.get("svg", ""))) != set(ids):
            r.err(f"{where}.{k}: each stop needs its thing in the picture (data-z)")


def check_kit_svg(root, where, r):
    """A drawing from the diagram kit of Origin (site/isofig.cjs): an isometric scene. The kit writes each colour as
    a token, and it needs a gradient and a mask for the floor. Each id must have the name of its scene."""
    for el in root.iter():
        tag = el.tag.split("}")[-1]
        if tag in ("script", "foreignObject", "filter", "image", "style", "title"):
            r.err(f"{where}: <{tag}> is not allowed in a kit drawing")
        for attr in ("fill", "stroke", "stop-color", "color"):
            v = el.attrib.get(attr)
            if v and v not in ("none", "currentColor", "#fff", "#000", "white", "black") and not re.fullmatch(r"var\(--[a-z0-9-]+\)|url\(#[A-Za-z0-9_-]+\)", v):
                r.err(f"{where}: <{tag} {attr}=\"{v}\"> is not a token")
        if el.attrib.get("style"):
            r.err(f"{where}: <{tag} style=...> is not allowed; use a class")
        for c in el.attrib.get("class", "").split():
            if not c.startswith("o-"):
                r.err(f"{where}: unknown class '{c}' in a kit drawing")
        i = el.attrib.get("id")
        if i and not re.match(r"(o-head(-q)?|og)-[a-z0-9]+-\d+", i):
            r.err(f"{where}: id '{i}' does not have the name of its scene; draw it with site/isofig.cjs")


def check_sim(sim, where, r):
    for k in ("title", "vars", "threads", "intro"):
        if k not in sim:
            r.err(f"{where}: missing '{k}'")
    locks = set(sim.get("locks", []))
    vars_ = set(sim.get("vars", {}))
    for ti, t in enumerate(sim.get("threads", [])):
        if not t.get("name") or not t.get("steps"):
            r.err(f"{where}.threads[{ti}]: needs name and steps")
        for si, s in enumerate(t.get("steps", [])):
            w = f"{where}.threads[{ti}].steps[{si}]"
            op = s.get("op")
            if op not in OPS:
                r.err(f"{w}: unknown op '{op}'")
            if not s.get("code"):
                r.err(f"{w}: every step needs 'code'")
            if op in ("read", "write", "set", "check") and s.get("var") not in vars_:
                r.err(f"{w}: var '{s.get('var')}' not declared in vars")
            if op in ("lock", "unlock") and s.get("lock") not in locks:
                r.err(f"{w}: lock '{s.get('lock')}' not declared in locks")
            if op in ("read", "write", "add") and not s.get("reg"):
                r.err(f"{w}: '{op}' needs 'reg'")
            if op in ("add", "set") and not isinstance(s.get("n"), (int, float)):
                r.err(f"{w}: '{op}' needs a number 'n'")
            if op == "check" and "eq" not in s:
                r.err(f"{w}: 'check' needs 'eq'")
    g = sim.get("goal")
    if g and (g.get("var") not in vars_ or "eq" not in g or not g.get("say")):
        r.err(f"{where}.goal: needs var (declared), eq and say")


def check_stepper(st, where, r):
    need(st, ["title", "frames"], where, r)
    frames = st.get("frames", [])
    if not (3 <= len(frames) <= 10):
        r.err(f"{where}: needs 3-10 frames, has {len(frames)}")
    for i, f in enumerate(frames):
        need(f, ["svg", "say"], f"{where}.frames[{i}]", r)
        check_svg(f.get("svg", "<x/>"), f"{where}.frames[{i}].svg", r)


def check_compare(c, where, r, pairs):
    if c.get("rows") is not None:   # format 2: a table
        need(c, ["title", "head", "rows"], where, r)
        n = len(c.get("head", []))
        for i, row in enumerate(c.get("rows", [])):
            if not isinstance(row, list) or len(row) != n:
                r.err(f"{where}.rows[{i}]: needs {n} cells, one for each head")
        return
    if c.get("java") or c.get("kotlin"):
        need(c, ["title", "java", "kotlin", "note"], where, r)
        for side in ("java", "kotlin"):
            if isinstance(c.get(side), dict):
                need(c[side], ["src"], f"{where}.{side}", r)
    else:
        if pairs:
            r.err(f"{where}: this track compares Java and Kotlin; use the java/kotlin shape")
        need(c, ["title", "a", "b", "note"], where, r)
        for side in ("a", "b"):
            if isinstance(c.get(side), dict):
                need(c[side], ["label", "lang", "src"], f"{where}.{side}", r)


def need(d, keys, where, r):
    for k in keys:
        if k not in d or d[k] in ("", None, [], {}):
            r.err(f"{where}: missing '{k}'")


def to_record(L):
    """The lesson as a lesson-writer record (assets/lesson-record.json), so site/lessoncheck.py can read it:
    warmup -> guess, quiz -> check, lab -> task, figure -> fig. Drawings and code are left out."""
    secs = []
    for s in L.get("sections", []):
        f = s.get("figure") or ({"title": s["sim"].get("title", ""), "caption": s["sim"].get("intro", "")} if s.get("sim") else None)
        t = s.get("try") or {}
        secs.append({"h": s.get("h", ""), "body": s.get("body", ""),
                     "fig": {k: f.get(k, "") for k in ("title", "lead", "caption")} if f else None,
                     "try": {"title": t.get("title", ""), "steps": t.get("steps", []), "expect": t.get("expect", "")} if t else None})
    lab = L.get("lab") or {}
    rec = {"goal": L.get("goal", ""), "before": [b.get("idea", "") for b in L.get("before", [])], "guess": L.get("warmup"),
           "terms": L.get("terms", []), "sections": secs, "analogy": L.get("analogy", ""),
           "worked": {"title": (L.get("worked") or {}).get("title", ""), "steps": [{"say": w.get("say", "")} for w in (L.get("worked") or {}).get("steps", [])]},
           "mistake": L.get("mistake", ""), "tie_in": L.get("in_your_world", ""),
           "compare_note": (L.get("compare") or {}).get("note", ""),
           "task": {"title": lab.get("title", ""), "steps": lab.get("steps", []), "hints": lab.get("hints", []), "done_when": lab.get("done_when", "")},
           "drill": {"title": (L.get("drill") or {}).get("title", ""), "prompt": (L.get("drill") or {}).get("prompt", "")},
           "explain_back": L.get("explain_back", {}), "recap": L.get("recap", []), "check": L.get("quiz", []),
           "deeper": {"body": (L.get("deeper") or {}).get("body", "")}}
    if isinstance(L.get("stage"), dict):   # the words of the stage follow the same text rules
        rec["stage"] = stage_words(L["stage"])
    return rec


def lessoncheck(L):
    """Run the lesson-writer word and structure check. Returns its problem lines and its info line."""
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(to_record(L), f, ensure_ascii=False)
    out = subprocess.run([sys.executable, str(ROOT / "site/lessoncheck.py"), f.name], capture_output=True, text=True).stdout.splitlines()
    pathlib.Path(f.name).unlink()
    info = next((x for x in out if x.startswith("info ")), "")
    return [x for x in out if x and not x.startswith("info ") and not re.fullmatch(r"\d+ problems?", x)], info


def check_lesson(path):
    r = Report(shown(path))
    try:
        L = json.loads(path.read_text())
    except Exception as e:
        r.err(f"JSON does not parse: {e}")
        return r
    lid = path.stem
    if L.get("id") != lid:
        r.err(f"id '{L.get('id')}' must match file name '{lid}'")
    if lid not in TITLES:
        r.err(f"'{lid}' is not in content/course.json")
        return r
    if L.get("title") != TITLES[lid]:
        r.err(f"title must equal course.json: {TITLES[lid]!r}")
    track = TRACK_OF[lid]
    lab = lab_module(L, track)
    if lab not in MODULES:
        r.err(f"lab module '{lab}' is not one of labs/{{{','.join(sorted(MODULES))}}}")
    num = lid.split("-")[1]
    tid = track["id"]
    # Book-voice lessons (with an `opening`, see brief/VOICE.md) weave the analogy, the link to the
    # reader's world and the common mistake into the prose, so those three callouts become optional.
    # Format 2 (brief/LESSON2.md) has no opening and no closing: it has "before" and the three callouts.
    F2 = L.get("format") == 2
    callouts = [] if L.get("opening") else ["analogy", "in_your_world", "mistake"]
    if F2:
        if ORDER.index(lid) > 0:              # the first lesson of the course has nothing before it
            callouts.append("before")
        for k in ("opening", "closing"):
            if L.get(k):
                r.err(f"a format 2 lesson has no '{k}': the first part starts with the action or the answer")
        if not (1 <= len(L.get("before", [])) <= 3) and ORDER.index(lid) > 0:
            r.err("before needs 1-3 ideas from earlier lessons")
        for i, b in enumerate(L.get("before", [])):
            if b.get("id") not in ORDER or ORDER.index(b["id"]) >= ORDER.index(lid) or not b.get("idea"):
                r.err(f"before[{i}]: needs the id of an earlier lesson and its idea in one sentence")
    # no review cards on the site (the owner's choice): a lesson needs no flashcards, and the build ignores them
    need(L, ["minutes", "goal", "warmup", "sections", *callouts, "worked", "lab", "drill",
             "recap", "quiz", "terms", "explain_back", "sources"], "lesson", r)
    if L.get("opening"):
        n_open = len(strip_code(L["opening"]).split())
        if not (80 <= n_open <= 200):
            r.warn(f"opening is {n_open} words; aim for 90-180")
        if not L.get("closing"):
            r.err("a lesson with an opening also needs a closing (the bridge to the next lesson)")
        elif not (50 <= len(strip_code(L["closing"]).split()) <= 140):
            r.warn(f"closing is {len(strip_code(L['closing']).split())} words; aim for 60-120")
    for i, s in enumerate(L.get("sections", [])):
        if s.get("aside"):
            need(s["aside"], ["title", "body"], f"sections[{i}].aside", r)
    if sum(1 for s in L.get("sections", []) if s.get("aside")) > 1:
        r.warn("more than one aside; keep at most one per lesson")
    if F2:   # the minutes are an estimate: read time at 130 words a minute + try boxes + task + questions + videos
        if not (25 <= L.get("minutes", 0) <= 90):
            r.warn("minutes should be 25-90")
    elif not (25 <= L.get("minutes", 0) <= 45):
        r.warn("minutes should be 30-40")
    check_mcq(L.get("warmup", {}), "warmup", r)

    secs = L.get("sections", [])
    lo, hi = (4, 8) if F2 else (3, 5)
    if not (lo <= len(secs) <= hi):
        r.err(f"needs {lo}-{hi} sections, has {len(secs)}")
    no_try = 0
    visuals = 0
    words = 0
    for i, s in enumerate(secs):
        w = f"sections[{i}]"
        need(s, ["h", "body"], w, r)
        words += len(strip_code(s.get("body", "")).split())
        if F2:
            n = len(strip_code(s.get("body", "")).split())
            if not (150 <= n <= 420):
                r.warn(f"{w}: {n} words of prose; a part has 250-400 (one concept)")
            why = s.get("no_figure")   # the reason that the text of this part needs no figure (brief/LESSON2.md, "Choose the figure")
            if not any(k in s for k in ("figure", "sim", "stepper")) and not why:
                r.err(f"{w}: a part needs one figure (or a sim or a stepper), or the key no_figure with the reason that its text needs none")
            if "figure" in s and why:
                r.err(f"{w}: it has a figure and no_figure")
        first = (s.get("h") or " ").split()[0]
        if first[0].islower() and first.isalpha() and first not in KEYWORDS:
            r.warn(f"{w}.h: headings start with a capital (unless it is a keyword)")
        if s.get("h") and re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b", s["h"]) and not PRODUCT.search(s["h"]):
            r.warn(f"{w}.h: looks like Title Case; use sentence case")
        if "figure" in s:
            visuals += 1
            if s["figure"].get("title") or F2:   # a format 2 figure: title, lead, a wide and a phone drawing
                need(s["figure"], ["title", "lead", "svg", "phone", "caption"], f"{w}.figure", r)
                for li, item in enumerate(s["figure"].get("legend") or []):   # the words of the numbered links, under the phone drawing
                    if not (isinstance(item, dict) and item.get("n") == li + 1 and isinstance(item.get("text"), str) and item["text"]):
                        r.err(f"{w}.figure.legend[{li}]: needs n = {li + 1} and a text")
                for kind, width in (("svg", 700), ("phone", 340)):
                    v = s["figure"].get(kind, "<x/>")
                    check_svg(v, f"{w}.figure.{kind}", r, SVG2_CLASSES)
                    if not re.search(rf'viewBox="0 0 {width} \d+"', v):
                        r.err(f"{w}.figure.{kind}: viewBox must be 0 0 {width} <height>")
                    n_acc = len(re.findall(r'class="(?:[^"]* )?acc(?: [^"]*)?"', v))
                    if 'class="o-svg"' in v:   # a kit drawing: the accent is the one step mark that is not quiet, or one accent tag
                        n_acc = len(re.findall(r'class="o-step"', v)) + len(re.findall(r'class="o-tag o-tag--accent"', v))
                    if n_acc != 1:
                        r.err(f"{w}.figure.{kind}: the accent appears {n_acc} times; it marks one thing")
            else:
                need(s["figure"], ["svg", "caption"], f"{w}.figure", r)
                check_svg(s["figure"].get("svg", "<x/>"), f"{w}.figure.svg", r)
        if s.get("zoom"):
            visuals += 1
            check_zoom(s["zoom"], f"{w}.zoom", r)
        if "sim" in s:
            visuals += 1
            check_sim(s["sim"], f"{w}.sim", r)
        if "stepper" in s:
            visuals += 1
            check_stepper(s["stepper"], f"{w}.stepper", r)
        t = s.get("try")
        if not t:
            no_try += 1
        else:
            need(t, ["title", "minutes", "steps", "expect"], f"{w}.try", r)
            c = t.get("code")
            if c:
                need(c, ["lang", "src"], f"{w}.try.code", r)
                f = c.get("file")
                if f:
                    if not (ROOT / f).exists():
                        r.err(f"{w}.try.code.file does not exist: {f}")
                    if not f.startswith("labs/"):
                        r.err(f"{w}.try.code.file must be under labs/")
        for j, ref in enumerate(s.get("refs", [])):
            if not str(ref.get("url", "")).startswith("https://"):
                r.err(f"{w}.refs[{j}]: url must start with https://")
            if ref.get("kind") not in ("docs", "read", "watch", "listen"):
                r.err(f"{w}.refs[{j}]: kind must be docs, read, watch or listen")
    if no_try > (2 if L.get("film") else 1):
        r.err(f"{no_try} sections have no 'try'; at most {2 if L.get('film') else 1} may skip it")
    if visuals == 0:
        r.err("add at least one figure or sim")
    if F2:
        pass
    elif words < 1000:
        r.warn(f"section prose is short ({words} words); aim for 1,200-2,200 and build the idea up from first principles")
    if not F2 and words > 2800:
        r.warn(f"section prose is long ({words} words); trim breadth to fit a 40-minute session")

    pairs = lid in PAIR_LESSONS
    if pairs and not L.get("compare"):
        r.err("this lesson shows Java and Kotlin side by side, so it needs a 'compare' block")
    solos = []
    CHECKING_PAIRS[0] = pairs
    for i, s in enumerate(secs):
        check_pairs(s.get("body", ""), f"sections[{i}].body", r, solos)
        if s.get("try"):
            check_alt(s["try"].get("code"), f"sections[{i}].try.code", r, solos)
            for j, st in enumerate(s["try"].get("steps", [])):
                check_pairs(st, f"sections[{i}].try.steps[{j}]", r, solos)
    for k in ("mistake", "analogy", "in_your_world", "opening", "closing"):
        check_pairs(L.get(k, ""), k, r, solos)
    for i, s in enumerate(secs):
        if s.get("aside"):
            check_pairs(s["aside"].get("body", ""), f"sections[{i}].aside.body", r, solos)
    check_pairs((L.get("deeper") or {}).get("body", ""), "deeper.body", r, solos)
    for j, st in enumerate((L.get("worked") or {}).get("steps", [])):
        check_pairs(st.get("say", ""), f"worked.steps[{j}].say", r, solos)
        if pairs and st.get("code") and st.get("lang") in ("java", "kotlin"):
            if st.get("solo"):
                solos.append(f"worked.steps[{j}]")
            elif not st.get("alt_code") or st.get("alt_lang") != ("kotlin" if st["lang"] == "java" else "java"):
                r.err(f"worked.steps[{j}]: add alt_code and alt_lang with the same step in the other language (or set solo: true)")
    check_alt((L.get("drill") or {}).get("answer"), "drill.answer", r, solos)
    if len(solos) > 3:
        r.warn(f"{len(solos)} single-language samples ({', '.join(solos[:4])}...): the learner asked for both languages; keep solos for code that truly has no twin")
    if L.get("compare"):
        check_compare(L["compare"], "compare", r, pairs)

    wk = L.get("worked", {})
    need(wk, ["title", "steps"], "worked", r)
    if not (2 <= len(wk.get("steps", [])) <= 6):
        r.err("worked needs 2-6 steps")

    lb = L.get("lab", {})
    need(lb, ["title", "minutes", "files", "run", "steps", "done_when"], "lab", r)
    for f in lb.get("files", []):
        if not (ROOT / f).exists():
            r.err(f"lab.files: {f} does not exist")
        if not f.startswith("labs/"):
            r.err(f"lab.files: {f} must be under labs/")
        elif not f.startswith(f"labs/{lab}/"):
            r.err(f"lab.files: keep one lesson's files in one module ({f} is not under labs/{lab}/)")
    pkg = f"sfz.{tid}.l{num}"
    if lb.get("run") and (f":{lab}:test" not in lb["run"] or pkg not in lb["run"]):
        r.err(f"lab.run should be ./gradlew :{lab}:test --tests '{pkg}.*'")
    for kind in ("main", "solution", "test"):
        d = ROOT / "labs" / lab / "src" / kind
        if not any((d / lang / "sfz" / tid / f"l{num}").exists() for lang in ("java", "kotlin", "resources")):
            r.err(f"labs/{lab}/src/{kind}/(java|kotlin|resources)/sfz/{tid}/l{num}/ is missing")
    if not isinstance(lb.get("needs", []), list) or any(x not in ("Docker", "the lab box", "JDK 21") for x in lb.get("needs", [])):
        r.err("lab.needs is a list drawn from: Docker, the lab box, JDK 21")

    dr = L.get("drill", {})
    need(dr, ["title", "minutes", "prompt", "answer"], "drill", r)

    if not (4 <= len(L.get("recap", [])) <= 6):
        r.err("recap needs 4-6 bullets")
    quiz = L.get("quiz", [])
    if len(quiz) != 5:
        r.err(f"quiz needs exactly 5 questions, has {len(quiz)}")
    for i, q in enumerate(quiz):
        check_mcq(q, f"quiz[{i}]", r)
    answers = [q.get("answer") for q in quiz]
    if len(quiz) == 5 and len(set(answers)) < 2:
        r.warn("vary the correct answer index across quiz questions")
    froms = [q.get("from") for q in quiz if q.get("from")]
    idx = ORDER.index(lid)
    for f in froms:
        if f not in ORDER or ORDER.index(f) >= idx:
            r.err(f"quiz 'from': {f} must be an earlier lesson id")
    if not froms and lid not in FIRSTS:
        r.err("one quiz question must revisit an earlier lesson of this track (set 'from')")
    if not (4 <= len(L.get("terms", [])) <= 8):
        r.err("terms needs 4-8 entries")
    need(L.get("explain_back", {}), ["prompt", "answer"], "explain_back", r)
    src = L.get("sources", [])
    if not (2 <= len(src) <= 5):
        r.err("sources needs 2-5 entries")
    for i, s in enumerate(src):
        if not str(s.get("url", "")).startswith("https://"):
            r.err(f"sources[{i}]: url must start with https://")
    check_prose(L, r)
    if F2:
        if len(lb.get("steps", [])) > 5:
            r.err(f"lab has {len(lb['steps'])} steps; a task has 5 or fewer")
        problems, info = lessoncheck(L)
        for p in problems:
            r.err("lessoncheck: " + p)
        if info:
            r.warn(info)
    if L.get("stage") is not None:
        check_stage(L, r)
    return r


# ---------------------------------------------------------------- the stage (brief/LESSON2.md, "The stage")
STAGE_LINKS = {"solid", "dashed", "off", "beat", "cut", "hide"}
STAGE_PACKETS = {"req", "back", "heavy", "slow", "mine", "msg", "poison", "write", "ping", "kill", "empty"}
STAGE_TONES = {"plain", "violet", "danger", "sand", "mint"}
STAGE_CALLOUTS = {"next", "insight", "tip", "warn"}
NUMBER = re.compile(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?!\w)")


def stage_kinds():
    """The things that a stage can show: the catalog of site/stage/library.js and of each things-*.js (an entry with an outline)."""
    kinds = {"Block"}
    for f in ("library.js", *sorted(p.name for p in (ROOT / "site/stage").glob("things-*.js"))):
        src = (ROOT / "site/stage" / f).read_text()
        for m in re.finditer(r"\{ name: '(\w+)', geo: '\w+'(, kind: '(\w+)')?", src):
            if m.group(3) != "flat":
                kinds.add(m.group(1))
    return kinds


def stage_words(S):
    """Each string of a stage that the learner reads."""
    out = [x for x in S.get("labels", []) if isinstance(x, str)] + [S.get("alt", "")]
    out += [g[0] for g in S.get("legend", []) if isinstance(g, list) and g]
    out += [t.get("name", "") for t in (S.get("things") or {}).values() if isinstance(t, dict)]
    for st in S.get("steps", []):
        if not isinstance(st, dict):
            continue
        out.append(st.get("title", ""))
        out += [c[0] if isinstance(c, list) else c for c in st.get("chips", [])]
        if isinstance(st.get("callout"), list) and len(st["callout"]) == 3:
            out += st["callout"][1:]
        for b in st.get("beats", []):
            out.append(b.get("say", ""))
            out.append(b.get("voice", ""))   # the same text as the voice says it
            out += [n[1] for n in b.get("notes", []) if isinstance(n, list) and len(n) > 1]
    return [x for x in out if isinstance(x, str) and x]


STAGE_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'`])")   # the same rule as site/stagevoice.py and site/stage/player.js


def stage_sentences(text):
    return [x.strip() for x in STAGE_SENT.split(re.sub(r"\s+", " ", str(text).strip())) if x.strip()]


def check_stage_voice(L, r):
    """The narration of a stage: the text for the voice, and the audio in content/stage/<id>/ (site/stagevoice.py)."""
    S = L["stage"]
    steps = [st for st in S.get("steps") or [] if isinstance(st, dict)]
    beats = [(i, k, b) for i, st in enumerate(steps) for k, b in enumerate(st.get("beats") or []) if isinstance(b, dict) and b.get("say")]
    vdir = CONTENT / "stage" / str(L.get("id"))
    vfile = vdir / "voice.json"
    if not vfile.exists() and not any("voice" in b for _, _, b in beats):
        return   # a stage with no narration
    script = []
    for i, k, b in beats:
        w = f"stage.steps[{i}].beats[{k}]"
        say, voice = stage_sentences(b["say"]), stage_sentences(b.get("voice") or b["say"])
        if len(say) != len(voice):
            r.err(f"{w}.voice: {len(voice)} sentences for {len(say)} sentences of 'say' (the voice says the caption, sentence for sentence)")
        for x in voice:
            # the rules of text for a voice, as lessoncheck.py --spoken
            if re.search(r"\d", x):
                r.err(f"{w}: a digit in text for the voice (write the number in words in 'voice'): {x[:60]!r}")
            if re.search(r"[`$%#*+=<>(){}\[\]_/\\]|https?:", x):
                r.err(f"{w}: a symbol or code in text for the voice (write it as it is said in 'voice'): {x[:60]!r}")
            if re.search(r"\b(Here|There) (is|are)\b", x):
                r.err(f"{w}: 'Here is' or 'There is' in text for the voice (start with the subject): {x[:60]!r}")
        while len(script) <= i:
            script.append([])
        script[i].append(voice)
    if not vfile.exists():
        return r.warn("stage: the narration has no audio yet (python3 site/stagevoice.py " + str(L.get("id")) + ")")
    try:
        V = json.loads(vfile.read_text())
    except ValueError:
        return r.err(f"stage: {shown(vfile)} is not JSON")
    vs = V.get("steps") or []
    if len(vs) != len(steps):
        return r.err(f"stage: audio for {len(vs)} steps, and the stage has {len(steps)} steps (run site/stagevoice.py again)")
    for i, a in enumerate(vs):
        w = f"stage voice step {i + 1}"
        if not isinstance(a, dict) or not (vdir / str(a.get("file"))).exists():
            r.err(f"{w}: the audio file is not in {shown(vdir)}")
            continue
        if a.get("text") != (script[i] if i < len(script) else None):
            r.err(f"{w}: the audio does not say the script of the record (run site/stagevoice.py again)")
            continue
        bt = a.get("beats") or []
        if [len(x.get("s") or []) for x in bt] != [len(x) for x in script[i]]:
            r.err(f"{w}: the times do not fit the beats and the sentences of the step")
            continue
        times = [t for x in bt for t in [x["t"]] + [y[0] for y in x["s"]]]
        if any(q < p for p, q in zip(times, times[1:])) or not (0 < a.get("dur", 0) <= 45) or times[-1] > a["dur"]:
            r.err(f"{w}: the times are out of order, or the step is longer than 45 seconds ({a.get('dur')} s)")
        elif not (12 <= a["dur"] <= 42):
            r.warn(f"{w}: {a['dur']} s (a step is about 15 to 30 seconds)")


def check_stage(L, r):
    S, w = L["stage"], "stage"
    if not isinstance(S, dict):
        return r.err("stage: must be an object")
    need(S, ["labels", "alt", "view", "things", "steps"], w, r)
    if len(S.get("labels", [])) != 3:
        r.err("stage.labels: needs the 3 questions of the fact chips")
    for k, width in (("wide", 700), ("phone", 340)):
        v = (S.get("view") or {}).get(k)
        if not (isinstance(v, list) and len(v) == 4 and v[2] == width):
            r.err(f"stage.view.{k}: needs [x, y, {width}, height] (the {k} drawing is {width} units)")
    kinds, things = stage_kinds(), S.get("things") or {}
    cell = lambda c: isinstance(c, list) and len(c) == 2 and all(isinstance(x, int) for x in c)
    for tid, t in things.items():
        if not isinstance(t, dict) or t.get("kind") not in kinds:
            r.err(f"stage.things.{tid}: kind must be a thing of site/stage/library.js or of a site/stage/things-*.js")
            continue
        if not cell(t.get("at")):
            r.err(f"stage.things.{tid}.at: needs [u, v], cells along the two axes (whole numbers)")
        if "phone" in t and t["phone"] is not None and not cell(t["phone"]):
            r.err(f"stage.things.{tid}.phone: needs [u, v], or null to leave the thing out of the phone drawing")
    links, slots = S.get("links") or {}, S.get("slots") or {}
    for lid, l in links.items():
        if not (isinstance(l, list) and len(l) >= 2 and l[0] in things and l[1] in things):
            r.err(f"stage.links.{lid}: needs [from, to] with two things of the stage")
    for sid, sl in slots.items():
        if not (isinstance(sl, dict) and all(isinstance(sl.get(k), list) and len(sl[k]) == 2 for k in ("wide", "phone"))):
            r.err(f"stage.slots.{sid}: needs wide [x, y] and phone [x, y]")
    for g in S.get("legend", []):
        if not (isinstance(g, list) and len(g) == 2 and g[1] in STAGE_PACKETS):
            r.err(f"stage.legend: each entry is [words, packet kind]; {g!r}")
    secs, steps = L.get("sections", []), S.get("steps") or []
    if len(steps) != len(secs):
        r.err(f"stage: {len(steps)} steps for {len(secs)} parts (one step for each part, in the order of the parts)")
    calls = 0
    for i, st in enumerate(steps):
        w = f"stage.steps[{i}]"
        if not isinstance(st, dict):
            r.err(f"{w}: must be an object")
            continue
        film = bool(L.get("film"))   # a lesson with a film: the stage is the map of the page, with the names of the parts and no chips (brief/FILM.md)
        need(st, ["title", "show", "beats"] if film else ["title", "chips", "show", "beats"], w, r)
        if st.get("part") != i:
            r.err(f"{w}.part: must be {i} (step {i + 1} is the summary of part {i + 1})")
        title = st.get("title", "")
        if len(title.replace("`", "")) > 64:
            r.err(f"{w}.title: {len(title)} characters (64 or fewer, so it takes two lines)")
        if film and i < len(secs) and title != secs[i].get("h"):
            r.err(f"{w}.title: must be the name of the part, {secs[i].get('h')!r}")
        if not film and i < len(secs) and " ".join(title.lower().split()) == " ".join(secs[i].get("h", "").lower().split()):
            r.err(f"{w}.title: only repeats the title of the part (write the claim of the picture)")
        if not film and len(st.get("chips", [])) != 3:
            r.err(f"{w}.chips: needs 3 values, one for each question of stage.labels")
        if st.get("callout") is not None:
            calls += 1
            c = st["callout"]
            if not (isinstance(c, list) and len(c) == 3 and c[0] in STAGE_CALLOUTS and c[1] and c[2]):
                r.err(f"{w}.callout: needs [kind, label, text] with kind one of {sorted(STAGE_CALLOUTS)}")
        ids = lambda key, src: [x for x in (src.get(key) or []) if x not in things]
        for key in ("show",):
            if ids(key, st):
                r.err(f"{w}.{key}: unknown thing {ids(key, st)}")
        beats = st.get("beats") or []
        if not (1 <= len(beats) <= 5):
            r.err(f"{w}.beats: {len(beats)} beats (1 to 5; a beat is one or two sentences and the picture for them)")
        for src, ww in [(st, w)] + [(b, f"{w}.beats[{k}]") for k, b in enumerate(beats) if isinstance(b, dict)]:
            for tid, o in (src.get("set") or {}).items():
                if tid not in things:
                    r.err(f"{ww}.set: unknown thing '{tid}'")
                elif things[tid].get("kind") == "Tally" and len(str((o or {}).get("total", ""))) > 5:
                    r.err(f"{ww}.set.{tid}.total: {o['total']!r} is too long for the tally (5 characters or fewer; put a long number in a note)")
            for lid, v in (src.get("links") or {}).items():
                if lid not in links or v not in STAGE_LINKS:
                    r.err(f"{ww}.links.{lid}: needs a link of the stage and one of {sorted(STAGE_LINKS)}")
        for k, b in enumerate(beats):
            ww = f"{w}.beats[{k}]"
            if not isinstance(b, dict) or not str(b.get("say", "")).strip():
                r.err(f"{ww}: needs 'say', the sentence of this beat")
                continue
            sents = stage_sentences(b["say"])
            if not (1 <= len(sents) <= 2) or not re.search(r"[.!?]$", b["say"].strip()):
                r.err(f"{ww}.say: must be one or two sentences")
            for x in sents + (stage_sentences(b["voice"]) if isinstance(b.get("voice"), str) else []):
                if len(x.replace("`", "").split()) > 20:
                    r.err(f"{ww}: a sentence of {len(x.split())} words (20 or fewer): {x[:60]!r}")
            if "voice" in b and not (isinstance(b["voice"], str) and b["voice"].strip()):
                r.err(f"{ww}.voice: must be text (the caption as the voice says it), or leave it out")
            for key in ("add", "remove", "mark", "dim"):
                if ids(key, b):
                    r.err(f"{ww}.{key}: unknown thing {ids(key, b)}")
            if b.get("uml") is not None:   # an "In the code" beat that shows the UML picture of its step (brief/gen/flat.py)
                if not (st.get("uml") or {}).get("svg"):
                    r.err(f"{ww}.uml: the step has no key uml with the picture")
                for k in b["uml"]:
                    for kind in ("svg", "phone"):
                        if f'data-hi="{k}"' not in (st.get("uml") or {}).get(kind, ""):
                            r.err(f"{ww}.uml: '{k}' is not a part of the {kind} picture")
            if len(b.get("mark") or []) > 2:
                r.err(f"{ww}.mark: {len(b['mark'])} things (mark at most two; the mark is the accent)")
            for m in b.get("move") or []:
                if not (isinstance(m, list) and len(m) >= 2 and m[0] in links and m[1] in STAGE_PACKETS
                        and (len(m) < 3 or isinstance(m[2], (int, float))) and (len(m) < 4 or m[3] == "back")):
                    r.err(f"{ww}.move: each entry is [link, packet kind, delay in ms, \"back\"]; {m!r}")
            per = {}
            for n in b.get("notes") or []:
                if not (isinstance(n, list) and len(n) == 3 and n[0] in slots and n[2] in STAGE_TONES and isinstance(n[1], str)):
                    r.err(f"{ww}.notes: each entry is [slot, text, tone] with a slot of stage.slots and a tone of {sorted(STAGE_TONES)}; {n!r}")
                    continue
                per[n[0]] = per.get(n[0], 0) + 1
                if len(n[1]) > 44:
                    r.err(f"{ww}.notes: {len(n[1])} characters in {n[1]!r} (44 or fewer, so the note fits the phone drawing)")
            for sid, c in per.items():
                if c > 2:
                    r.err(f"{ww}.notes: {c} notes in the slot '{sid}' (two or fewer)")
    if steps and not (1 <= calls <= 2):
        r.err(f"stage: {calls} steps have a callout (one or two steps give the rule)")
    check_stage_voice(L, r)
    # each number of the stage is a number of the lesson text
    rest = {k: v for k, v in L.items() if k != "stage"}
    known = {m.group(0).rstrip(",") for m in NUMBER.finditer(json.dumps(rest, ensure_ascii=False))}
    for s in stage_words(S) + [str(o.get("total", "")) for st in steps if isinstance(st, dict)
                               for src in [st] + [b for b in st.get("beats", []) if isinstance(b, dict)]
                               for o in (src.get("set") or {}).values() if isinstance(o, dict)]:
        for m in NUMBER.finditer(s):
            n = m.group(0).rstrip(",")
            if n not in known:
                r.err(f"stage: the number {n} in {s[:60]!r} is not in the lesson text (a stage adds no new fact)")


def check_track(tid):
    p = CONTENT / "tracks" / f"{tid}.json"
    r = Report(shown(p))
    if not p.exists():
        r.err("track file missing")
        return r
    try:
        T = json.loads(p.read_text())
    except Exception as e:
        r.err(f"JSON does not parse: {e}")
        return r
    if T.get("id") != tid:
        r.err("id must match file name")
    need(T, ["intro", "cheatsheet", "recap", "quiz"], "track", r)
    if not (6 <= len(T.get("recap", [])) <= 10):
        r.err("recap needs 6-10 bullets")
    if len(T.get("quiz", [])) != 10:
        r.err(f"quiz needs 10 questions, has {len(T.get('quiz', []))}")
    for i, q in enumerate(T.get("quiz", [])):
        check_mcq(q, f"quiz[{i}]", r)
    check_prose(T, r)
    return r


def check_videos():
    p = CONTENT / "videos.json"
    r = Report("content/videos.json")
    if not p.exists():
        return r
    try:
        V = json.loads(p.read_text()).get("videos", [])
    except Exception as e:
        r.err(f"JSON does not parse: {e}")
        return r
    seen = set()
    for i, v in enumerate(V):
        w = f"videos[{i}]"
        need(v, ["slug", "scene", "lesson", "title"], w, r)
        slug = v.get("slug", "")
        if slug in seen:
            r.err(f"{w}: duplicate slug {slug}")
        seen.add(slug)
        if v.get("lesson") not in TITLES:
            r.err(f"{w}: lesson {v.get('lesson')} is not in course.json")
        for ext in ("mp4", "jpg", "vtt"):
            if not (ROOT / "web/video" / f"{slug}.{ext}").exists():
                r.warn(f"{w}: web/video/{slug}.{ext} is missing (render it with videos/render.sh)")
        lp = CONTENT / "lessons" / f"{v.get('lesson')}.json"
        if lp.exists() and isinstance(v.get("section"), int):
            n = len(json.loads(lp.read_text()).get("sections", []))
            if not (0 <= v["section"] < n):
                r.err(f"{w}: section {v['section']} does not exist in {v['lesson']} ({n} sections)")
        check_prose({"title": v.get("title", "")}, r)
    return r


def main(argv):
    reports = []
    if not argv:
        print(__doc__)
        return 2
    if argv[0] == "--track":
        tid = argv[1]
        t = next((t for t in COURSE["tracks"] if t["id"] == tid), None)
        if not t:
            print("unknown track", tid)
            return 2
        for l in t["lessons"]:
            p = CONTENT / "lessons" / f"{l['id']}.json"
            if p.exists():
                reports.append(check_lesson(p))
            else:
                rr = Report(f"content/lessons/{l['id']}.json")
                rr.err("missing")
                reports.append(rr)
        reports.append(check_track(tid))
    elif argv[0] == "--all":
        for p in sorted((CONTENT / "lessons").glob("*.json")):
            reports.append(check_lesson(p))
        for t in COURSE["tracks"]:
            if (CONTENT / "tracks" / f"{t['id']}.json").exists():
                reports.append(check_track(t["id"]))
        reports.append(check_videos())
    else:
        for a in argv:
            reports.append(check_lesson(pathlib.Path(a).resolve()))
    bad = 0
    for r in reports:
        status = "OK " if not r.errors else "ERR"
        print(f"{status} {r.name}  ({len(r.errors)} errors, {len(r.warnings)} warnings)")
        for e in r.errors:
            print("   error:", e)
        for w in r.warnings:
            print("   warn: ", w)
        bad += bool(r.errors)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

