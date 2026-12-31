#!/usr/bin/env python3
"""livefilms.py URL [--no-restore] | --built WEBFOLDER: stops a release that would take a film away. Each deploy replaces all files of the site, so each film that is live must be on this Mac.
It asks the live site for each lesson (URL/lessons/<id>.json: the key film with its address) and looks for the film here: web/video/film/<slug>.mp4 with .jpg, .vtt and .json, or the store build/filmstore/<slug>/.
A film that is only in the store goes back into web/video/film (--no-restore: it is only named). Code 0: nothing gets lost. Code 1: a live film is missing here, or the live site did not answer for each lesson (then nobody knows, so it stops too).
--built: after the build. It takes the list of the last question (build/livefilms.json) and stops if a page that has a film live has none in WEBFOLDER, for example because the story is newer than the film."""
import json, pathlib, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import IDS
from filmstore import MUST, WEB, ST, restore, sums
SAVED = pathlib.Path(__file__).resolve().parents[1] / "build/livefilms.json"


def ask(url):
    """(state, the JSON or None). 404 is an answer: this lesson is not live."""
    why = ""
    for n in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{url}?x={time.time_ns()}", headers={"User-Agent": "site-check", "Cache-Control": "no-cache"}), timeout=40) as r: return 200, json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404: return 404, None
            why = e.code
        except (OSError, ValueError) as e: why = str(e)[:80]
        time.sleep(1 + 2 * n)
    return why, None


def built(web):
    F = json.loads(SAVED.read_text()); bad = [i for i in F if not (json.loads((web / f"lessons/{i}.json").read_text()) if (web / f"lessons/{i}.json").exists() else {}).get("film", {}).get("src")]
    for i in bad: print(f"STOP: {i} has a film on the live site, but the new page has none. Look at the lines of site/build.py (python3 tools/minisite.py <folder> {i})")
    if not bad: print(f"each of the {len(F)} pages with a live film still has a film")
    return int(bool(bad))


def main():
    if sys.argv[1:2] == ["--built"] and len(sys.argv) == 3: return built(pathlib.Path(sys.argv[2]))
    if len(sys.argv) < 2 or not sys.argv[1].startswith("http"): sys.exit(__doc__)
    U = sys.argv[1].rstrip("/")
    if (c := ask(f"{U}/lessons/{IDS[0]}.json")[0]) not in (200, 404): print(f"STOP: {U} does not answer ({c}), so nobody knows which films are live"); return 1
    with ThreadPoolExecutor(12) as ex: A = dict(zip(IDS, ex.map(lambda i: ask(f"{U}/lessons/{i}.json"), IDS)))
    bad = [i for i, (c, _) in A.items() if c not in (200, 404)]; new = [i for i, (c, _) in A.items() if c == 404]
    if bad: print(f"STOP: {U} gave no answer for {len(bad)} lessons ({', '.join(bad[:5])}: {A[bad[0]][0]}), so nobody knows which films are live"); return 1
    if len(new) > len(IDS) // 2: print(f"STOP: {U} does not know {len(new)} of {len(IDS)} lessons. Is this the address of the site?"); return 1
    F = {}
    for i, (_, L) in A.items():
        f = (L or {}).get("film") or {}
        if isinstance(f, dict) and f.get("src"): F[i] = f["src"].split("?")[0].rsplit("/", 1)[-1].removesuffix(".mp4")
    SAVED.parent.mkdir(exist_ok=True); SAVED.write_text(json.dumps(F)); lost, back = [], []
    for i, s in F.items():
        if all((WEB / f"{s}.{x}").exists() for x in MUST): continue
        S = sums(ST / s); (back if S and all((ST / s / n).exists() for n in S) and all(f"{s}.{x}" in S for x in MUST) else lost).append((i, s))
    print(f"live: {len(F)} of {len(IDS)} lessons have a film" + (f", {len(new)} lessons are not live yet" if new else ""))
    if back and "--no-restore" in sys.argv: print("only in the store (filmstore.py restore): " + " ".join(s for _, s in back)); return 1
    if back and restore([s for _, s in back]): return 1
    for i, s in lost: print(f"STOP: the film of {i} is live, but it is not on this Mac: web/video/film/{s}.* and build/filmstore/{s}/ do not have it. A deploy would delete it. The second Mac may have it: ~/sfz-mirror/systems-from-zero/build/filmstore/{s}/")
    if not lost: print("each live film is on this Mac")
    return int(bool(lost))


if __name__ == "__main__": sys.exit(main())
