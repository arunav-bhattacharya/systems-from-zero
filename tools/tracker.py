#!/usr/bin/env python3
"""tracker.py [--log "one sentence"]: writes brief/stories/status/index.html, the tracker page of the owner. Run board.py first: the state of each lesson comes from brief/stories/status/BOARD.md, which it makes from the files in git; the voices and films come from tools/films.py.
Live is asked from the live site (each lesson whose film is rendered); with no network, the last answer in now.json counts.
brief/stories/status/now.json has the rest: "tasks" ([title, "done" | "now" | "next"]), "order" (the next films, in the order of the work), "waits" (what only the owner can decide: [title, reason]), "facts" (good to know) and "log" ([time, sentence], the newest one first; --log adds one with the time of now).
Two sides share the page (since 1 January 2027): the Mac writes now.json, Claude Duet writes duet.json (SFZ_SIDE=duet, with "work", "tasks" and "log" of its own), and each side makes the full page from both files. So nobody writes over the news of the other. index.html, BOARD.md and now.json are committed only by the Mac.
Voice and film come from git too (handoff/times, and "films" in now.json), so the page is right on a computer without the sound and the films.
The page has no name, no address and no path of a person. Look: Origin (ink on warm paper, one accent)."""
import datetime, html, json, os, pathlib, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from films import T, ok, closed, at; from lessons import private
N = T / "brief/stories/status/now.json"
if not N.exists() or not N.with_name("BOARD.md").exists(): sys.exit("run tools/board.py first")
J = json.loads(N.read_text()); now = datetime.datetime.now(); e = html.escape
DUET = os.environ.get("SFZ_SIDE") == "duet"; M = N.with_name("duet.json"); D = json.loads(M.read_text()) if M.exists() else {"work": {}, "tasks": [], "log": []}
save = lambda f, x: f.write_text(json.dumps(x, indent=1, ensure_ascii=False) + "\n")
if sys.argv[1:2] == ["--log"]:
    X = D if DUET else J; X["log"] = [[now.strftime("%d %B, Duet" if DUET else "%d %B, %H:%M").lstrip("0"), sys.argv[2]], *X["log"]][:40]; save(M if DUET else N, X)      # the clock of the cloud is not the clock of the owner: no hour
sys.argv = sys.argv[:1]
LIVE = "https://systems-from-zero.ai-arunav.workers.dev"
def made(i): return bool(ok(i, "render") or (T / "build/filmstore" / i / "SHA256SUMS").exists() and closed(i))
def live(i):
    try: return bool((json.load(urllib.request.urlopen(urllib.request.Request(f"{LIVE}/lessons/{i}.json", headers={"User-Agent": "tracker"}), timeout=15)).get("film") or {}).get("src"))
    except Exception: return i in J.get("live", [])
R = [l["id"] for t in json.loads((T / "content/course.json").read_text())["tracks"] for l in t["lessons"] if (T / "web/video/film" / (l["id"] + ".mp4")).exists() or l["id"] in J.get("live", [])]
with ThreadPoolExecutor(6) as ex: ON = {i for i, x in zip(R, ex.map(live, R)) if x}
J["live"] = sorted(ON); FILMS = set(J.get("films", [])) | ON | {i for i in (x.parent.name for x in (T / "videos/films").glob("*/story.json")) if made(i)}
if not DUET: J["films"] = sorted(FILMS); save(N, J)
WORK = {**J.get("work", {}), **D.get("work", {})}
DRAWN = {m[1] for m in re.finditer(r"^\| ([a-z]+-\d\d) \|.*READY scenes", (T / "handoff/QUEUE.md").read_text(), re.M)}      # drawn and checked with estimated times, by Claude Duet
def state(i, w, c): return [w, "ready" if closed(i) or i in FILMS or i in DRAWN else "in work" if c else "", "ready" if ok(i, "voice") or i in FILMS or (T / "handoff/times" / i / "timeline.json").exists() else "in work" if i in at("voice") else "", "ready" if i in FILMS else "in work" if i in at("render") else "", "ready" if i in ON else ""]
G, KIND, run, ALL = [], ("words", "pictures", "voice", "film"), [], {}; cnt = [0] * 5
for l in (T / "brief/stories/status/BOARD.md").read_text().split("\n"):
    c = [x.strip() for x in l.strip("|").split("|")]
    if not l.startswith("| ") or len(c) < 4 or c[0] in ("Lesson", "---"): continue
    if c[0].startswith("**"): G.append((c[0].strip("* "), [])); continue
    i, title = c[0].split(" ", 1); st = state(i, c[1], c[2]); ALL[i] = (title, st); G[-1][1].append((title, st)); cnt = [n + (x == "ready") for n, x in zip(cnt, st)]; run += [(title, k) for k, x in zip(KIND, st) if x == "in work"]
n = sum(len(L) for _, L in G); C = cnt[4]
MARK = {"ready": '<svg viewBox="0 0 20 20" width="20" height="20" role="img" aria-label="ready"><circle cx="10" cy="10" r="9" fill="var(--good)"/><path d="M5.600 10.300l3 3 5.800-6.200" fill="none" stroke="var(--paper)" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"/></svg>',
        "in work": '<svg viewBox="0 0 20 20" width="20" height="20" role="img" aria-label="in work"><circle cx="10" cy="10" r="8" fill="none" stroke="var(--work)" stroke-width="2"/><path d="M10 2a8 8 0 0 1 0 16z" fill="var(--work)"/></svg>',
        "": '<svg viewBox="0 0 20 20" width="20" height="20" role="img" aria-label="not started"><circle cx="10" cy="10" r="2.500" fill="var(--hair2)"/></svg>'}
bar = lambda v, name, words: f'<div class="bar"><b>{v}</b><div><p><strong>{name}</strong> {words}</p><i><u style="width:{v / n * 100:.1f}%"></u></i></div></div>'
STEPS = ("Words", "Pictures", "Voice", "Film", "Live")
def table(t, L): return f'<table><thead><tr><th scope="col">{e(t)}</th>' + "".join(f'<th scope="col">{k}</th>' for k in STEPS) + "</tr></thead><tbody>" + "".join(f'<tr><th scope="row">{e(a)}</th>' + "".join(f"<td>{MARK.get(s, MARK[''])}</td>" for s in st) + "</tr>" for a, st in L) + "</tbody></table>"
num = lambda L: f"{sum(x[4] == 'ready' for _, x in L)} of {len(L)} live"
tracks = "".join(f"<details><summary><b>{e(t)}</b><span>{num(L)}</span></summary>{table('Lesson', L)}</details>" for t, L in G); order = [ALL[i] for i in J.get("order", []) if ALL[i][1][4] != "ready"]; onair = "".join(f'<li><a href="{LIVE}/#{i}">{e(ALL[i][0])}</a></li>' for i in ALL if i in ON)
TS = {"done": "Done", "now": "Now", "next": "Next"}; tasks = "".join(f'<li class="{k}"><b>{TS[k]}</b><span>{e(a)}</span></li>' for a, k in sorted([*J.get("tasks", []), *D.get("tasks", [])], key=lambda t: ("now", "next", "done").index(t[1])))
day = lambda x: datetime.datetime.strptime(" ".join(x[0].split(",")[0].split()[:2]) + f" {now.year}", "%d %B %Y"); LOG = sorted([*D.get("log", []), *J["log"]], key=day, reverse=True)      # the newest day first; on one day first Duet, then the Mac
waits = "".join(f"<li><strong>{e(a)}</strong> {e(b)}</li>" for a, b in J["waits"]); by = {}
for t, k in run: by.setdefault(k, []).append(t)
work = "".join(f"<p><strong>{e(k.capitalize())}:</strong> {e(', '.join(v))}.</p>" for k, v in by.items()) or "<p>Nothing at this moment.</p>"
page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Systems from Zero: tracker</title>
<meta name="claude:search" content="A progress tracker for the rework of a course about data systems. It shows how many of {n} lessons have their words, pictures, voice and film and are live, the next films and tasks, what is in work, what waits for a decision, and a diary. A status board with ticks for each lesson, dark ink on warm paper.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible+Next:wght@400;600;700&family=Mali:wght@700&display=swap">
<style>
:root{{color-scheme:light dark;--paper:light-dark(#FDFCF9,#0F1420);--ink:light-dark(#17233F,#EFEBE2);--ink2:light-dark(#2B3654,#D5D3CE);--muted:light-dark(#5B6478,#9AA3B6);--sheet:light-dark(#F6F3EE,#182033);--hair2:light-dark(#A9AFBB,#5A6478);--good:light-dark(#187045,#5CC98B);--work:light-dark(#2F6FD8,#78A8FF);--track:light-dark(#E6E3DB,#2A344A);--accent:light-dark(#FFE08A,#4A3A0C)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--paper);color:var(--ink2);font:17px/1.55 "Atkinson Hyperlegible Next",system-ui,sans-serif;overflow-x:clip}}
main{{max-width:1160px;margin:0 auto;padding:40px 20px 72px}}
h1,h2{{font-family:Mali,"Atkinson Hyperlegible Next",sans-serif;color:var(--ink);line-height:1.18;margin:0}}
h1{{font-size:clamp(30px,5.200vw,46px);max-width:19ch}}h2{{font-size:24px;margin:0 0 12px}}
header p{{margin:12px 0 0;max-width:62ch}}.when{{color:var(--muted);font-size:15px}}
.bars{{display:grid;gap:18px;margin:34px 0 0}}
.bar{{display:grid;grid-template-columns:104px minmax(0,1fr);gap:20px;align-items:center}}
.bar b{{font:700 60px/1 Mali,sans-serif;color:var(--ink);text-align:right;font-variant-numeric:tabular-nums}}
.bar p{{margin:0 0 7px}}.bar strong{{color:var(--ink)}}
.bar i{{display:block;height:16px;border-radius:8px;background:var(--track);overflow:hidden}}.bar u{{display:block;height:100%;background:var(--ink);border-radius:8px}}
section{{margin-top:52px}}
.waits{{background:var(--accent);color:var(--ink);border-radius:14px;padding:24px 26px}}.waits ul{{margin:0;padding-left:20px}}.waits li{{margin:8px 0}}
.two{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:44px}}.two p{{margin:0 0 10px}}
dl{{margin:0;display:grid;grid-template-columns:max-content minmax(0,1fr);gap:8px 16px}}dt{{color:var(--muted);white-space:nowrap}}dd{{margin:0}}
.tasks{{list-style:none;margin:0;padding:0;max-width:760px}}.tasks li{{display:grid;grid-template-columns:58px minmax(0,1fr);gap:12px;padding:9px 10px}}.tasks li:nth-child(odd){{background:var(--sheet)}}.tasks b{{color:var(--muted);font-weight:600}}.tasks .done b{{color:var(--good)}}.tasks .now b{{color:var(--work)}}.tasks .now span{{color:var(--ink);font-weight:600}}.one table{{max-width:760px}}
.live{{margin:0;padding-left:20px;columns:2;column-gap:44px}}.live li{{margin:0 0 8px;break-inside:avoid}}a{{color:var(--ink);text-underline-offset:3px}}
.fold details{{background:var(--sheet);border-radius:12px;margin:0 0 10px;padding:0 16px}}.fold summary{{display:flex;justify-content:space-between;gap:16px;padding:13px 0;cursor:pointer;min-height:44px}}.fold summary b{{color:var(--ink);font-weight:600}}.fold summary span{{color:var(--muted);white-space:nowrap}}.fold tbody tr:nth-child(odd){{background:var(--paper)}}
table{{width:100%;border-collapse:collapse;break-inside:avoid;margin:0 0 26px;font-size:16px}}
thead th{{font-weight:400;color:var(--muted);font-size:14px;padding:0 0 6px;vertical-align:bottom}}thead th:first-child{{font:700 17px/1.3 Mali,sans-serif;color:var(--ink);text-align:left}}
tbody th{{font-weight:400;text-align:left;padding:7px 12px 7px 10px}}td{{width:50px;text-align:center;padding:7px 0;line-height:0}}thead th:not(:first-child){{width:50px;text-align:center}}
tbody tr:nth-child(odd){{background:var(--sheet)}}
.key{{display:flex;flex-wrap:wrap;gap:8px 22px;margin:0 0 20px;color:var(--muted);font-size:15px}}.key span{{display:inline-flex;gap:7px;align-items:center}}
@media(max-width:820px){{.two{{grid-template-columns:minmax(0,1fr);gap:40px}}.live{{columns:1}}}}
@media(max-width:560px){{main{{padding-top:26px}}.bar{{grid-template-columns:62px minmax(0,1fr);gap:14px}}.bar b{{font-size:38px}}td,thead th:not(:first-child){{width:40px;font-size:12px}}dl{{grid-template-columns:minmax(0,1fr);gap:2px}}dd{{margin-bottom:10px}}}}
</style>
</head>
<body><main>
<header>
<h1>{C} of {n} films are live</h1>
<p>Each lesson gets five things, in this order: words, pictures, a voice, the finished film, and its place on the live site.</p>
<p class="when">Updated {now.day} {now.strftime('%B %Y, %H:%M')}.</p>
<div class="bars">
{bar(cnt[0], "Words", "are written: script, page and diagram")}
{bar(cnt[1], "Pictures", "are drawn, and somebody checked each one")}
{bar(cnt[2], "Voices", "are recorded")}
{bar(cnt[3], "Films", "are finished")}
{bar(C, "Live", "on the site")}
</div>
</header>
{f'<section class="waits"><h2>This waits for you</h2><ul>{waits}</ul></section>' if waits else ""}
{f'<section><h2>Tasks</h2><ul class="tasks">{tasks}</ul></section>' if tasks else ""}
<section><h2>Live now</h2><ul class="live">{onair}</ul></section>
<section class="two"><div><h2>In work now: {len(run)}</h2>{work}</div>
<div><h2>Diary</h2><dl>{"".join(f"<dt>{e(a)}</dt><dd>{e(b)}</dd>" for a, b in LOG[:12])}</dl></div></section>
{f'<section class="one"><h2>Next films, in this order</h2>{table("Lesson", order)}</section>' if order else ""}
<section><h2>All lessons</h2>
<div class="key"><span>{MARK['ready'].replace('aria-label="ready"', 'aria-hidden="true"')} ready</span><span>{MARK['in work'].replace('aria-label="in work"', 'aria-hidden="true"')} in work</span><span>{MARK[''].replace('aria-label="not started"', 'aria-hidden="true"')} not started</span></div>
<div class="fold">{tracks}</div></section>
{"<section><h2>Good to know</h2><ul>" + "".join(f"<li>{e(x)}</li>" for x in J["facts"]) + "</ul></section>" if J["facts"] else ""}
</main></body></html>
"""
Q = page.replace(LIVE, "")      # the address of the site itself is public
if private().search(Q) or re.search(r"/Users/|@\w+\.\w", Q): sys.exit("STOP: private text on the page")
(T / "brief/stories/status/index.html").write_text(page); print(f"brief/stories/status/index.html: " + ", ".join(f"{k} {v}" for k, v in zip(("words", "pictures", "voice", "film", "live"), cnt)) + f", in work {len(run)}, of {n}")
