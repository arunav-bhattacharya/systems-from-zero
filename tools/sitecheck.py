#!/usr/bin/env python3
"""sitecheck.py URL [lesson ...] [--old]: asks the address (live, or a local server) for each lesson of the course and compares the answer with the files here (web/). Without a lesson: all of content/course.json, and the files of the whole site.
For each lesson: the page (web/lessons/<id>.json, byte by byte), the voice of its diagram (each mp3: a part of the file, as Safari asks for it, and its size), and if it has a film: the first bytes, bytes over a cut of two pieces, the last bytes,
the film with the voice alone, the audio file, the captions, the poster and the pictures of the chapters. For the site: index.html, the search (all lessons are in it), fonts, the code of the player, the scores.
--old: also the first bytes of the older videos (they come from the GitHub release, about 300 requests).
It prints one line for each fault; the last line is the sum. Code 1: something is wrong."""
import json, pathlib, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, IDS, need
WEB = ROOT / "web"; PIECE = 8 * 2 ** 20; A = [a for a in sys.argv[1:] if a[:2] != "--"]
if not A or not A[0].startswith("http"): sys.exit(__doc__)
URL = A[0].rstrip("/"); ONLY = need(A[1:]); L = ONLY or IDS; seen = [0]


def ask(path, rng=None):
    seen[0] += 1; h = {"User-Agent": "site-check", "Cache-Control": "no-cache", **({"Range": f"bytes={rng}"} if rng else {})}
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{URL}/{path}", headers=h), timeout=60) as r: return r.status, r.headers, r.read()
        except urllib.error.HTTPError as e:
            if e.code < 500 and e.code != 429 or n == 3: return e.code, e.headers, b""
        except OSError as e:
            if n == 3: return str(e)[:60], {}, b""
        time.sleep(1 + 2 * n)


def whole(p):
    """A file that must be the same, byte by byte."""
    r = p.relative_to(WEB).as_posix(); s, _, b = ask("" if r == "index.html" else r); w = p.read_bytes() if p.exists() else b""; return [] if s == 200 and b == w else [f"{r}: {s}, {len(b)} bytes, here {len(w)}"]


def part(r, a, b, p, size=None):
    """The bytes a to b of a file: the answer must be 206, with the same bytes as here and the right full size."""
    n = size or p.stat().st_size; s, h, x = ask(r, f"{a}-{b}")
    if p:
        with p.open("rb") as f: f.seek(a); w = f.read(b - a + 1)
    if s != 206 or len(x) != b - a + 1 or p and x != w or f"/{n}" not in (h.get("Content-Range") or ""): return [f"{r} bytes {a}-{b}: {s} {h.get('Content-Range') or ''}{', other bytes than here' if s == 206 and p and x != w else ''}"]
    return []


def film(i, F):
    if not F.get("src"): return [f"{i}: the page has no film (it is not made yet)"]
    u = lambda k: F[k].split("?")[0]; p = WEB / u("src"); out = []
    if not p.exists(): return [f"{i}: {u('src')} is not on this Mac"]
    n = p.stat().st_size
    for a, b in ((0, 1), (n - 16, n - 1), *(((PIECE - 8, PIECE + 7),) if n > PIECE + 8 else ())): out += part(F["src"], a, b, p)
    if F.get("voice"):
        v = json.loads((WEB / u("voice").replace(".mp4", ".json")).read_text()); out += part(F["voice"], 0, 1, None, v["size"]) + part(F["voice"], v["size"] - 16, v["size"] - 1, None, v["size"])
    if F.get("audio"): z = (WEB / u("audio")).stat().st_size; out += part(F["audio"], 0, 1, WEB / u("audio")) + part(F["audio"], z - 16, z - 1, WEB / u("audio"))
    for x in [u("vtt"), u("poster"), *[c["still"].split("?")[0] for c in F.get("chapters", [])]]: out += whole(WEB / x)
    if len(F.get("chapters", [])) < 2: out.append(f"{i}: the film has no chapters")
    return out


def lesson(i):
    p = WEB / f"lessons/{i}.json"
    if not p.exists(): return [f"{i}: no page here"]
    s, _, b = ask(f"lessons/{i}.json")
    if s != 200 or b != p.read_bytes(): return [f"{i}: the page is {s}, {len(b)} bytes, here {p.stat().st_size}" + (" (another build)" if s == 200 else "")]
    J = json.loads(b); out = film(i, J["film"]) if J.get("film") else []; S = J.get("stage") or {}
    if S and not S.get("voice"): out.append(f"{i}: the diagram has no voice")
    M = sorted((WEB / "stage" / i).glob("*.mp3"))
    if S.get("voice") and len(M) < len(S.get("steps", [])): out.append(f"{i}: {len(M)} audio files for {len(S['steps'])} steps of the diagram")
    for m in M: z = m.stat().st_size; out += part(m.relative_to(WEB).as_posix(), z - 64, z - 1, m)
    return [x if x.startswith(i) else f"{i}: {x}" for x in out]


def search():
    s, _, b = ask("search.json"); w = (WEB / "search.json").read_bytes()
    if s != 200 or b != w: return [f"search.json: {s}, {len(b)} bytes, here {len(w)}"]
    t = b.decode(); miss = [i for i in IDS if f'"{i}"' not in t]; return [f"the search does not know {len(miss)} lessons: {' '.join(miss[:8])}"] if miss else []


def old(p): return part(p.relative_to(WEB).as_posix(), 0, 1, p)


t0 = time.time(); s = ask("")[0]
if s != 200: sys.exit(f"{URL} does not answer: {s}")
J = [(lesson, i) for i in L]
if not ONLY:
    J += [(lambda _: search(), 0)] + [(whole, p) for p in [WEB / "index.html", *(WEB / "film").glob("*"), *(WEB / "fonts").glob("*"), *(WEB / "scores").glob("*.json"), *WEB.glob("film-pieces.json")] if p.name[0] != "."]
    J += [((lambda p: part(p.relative_to(WEB).as_posix(), 0, 1, p)), p) for p in (WEB / "scores").glob("*.mp3")]
if "--old" in sys.argv: J += [(old, p) for p in sorted([*(WEB / "video").glob("*.mp4"), *(WEB / "video/story").glob("*.mp4")])]
def safe(j):
    """A file here that is missing or broken is a line of the report, not the end of it."""
    try: return j[0](j[1])
    except Exception as e: return [f"{getattr(j[1], 'name', j[1]) or 'search'}: could not be compared, {type(e).__name__}: {str(e)[:120]}"]


with ThreadPoolExecutor(12) as ex: R = [x for r in ex.map(safe, J) for x in r]
films = sum((WEB / f"lessons/{i}.json").exists() and '"film":{' in (WEB / f"lessons/{i}.json").read_text() for i in L)
print("\n".join(R[:80]) + (f"\n... and {len(R) - 80} more" if len(R) > 80 else "")); print(f"{URL}: {len(L)} lessons, {films} with a film, {seen[0]} requests in {time.time() - t0:.0f} s: {len(R)} wrong"); sys.exit(bool(R))
