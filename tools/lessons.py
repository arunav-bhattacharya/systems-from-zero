#!/usr/bin/env python3
"""lessons.py: the ids of the lessons and what comes from an id. The list and its order are content/course.json, never a pattern alone. The other tools import this file.
  lessons.py list            all ids in the order of the course
  lessons.py check ID ...    code 1 and a line for each id that is not in the list
  lessons.py key ID          the id in the names of the generators: txn-07 -> txn07 (brief/gen/txn07*.py)
  lessons.py port ID         the first port of its labs: 30000 + 10 x its place in the course (the first lesson has place 1)"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[1]; COURSE = json.loads((ROOT / "content/course.json").read_text())
IDS = [l["id"] for t in COURSE["tracks"] for l in t["lessons"]]; TITLE = {l["id"]: l["title"] for t in COURSE["tracks"] for l in t["lessons"]}
NAME = r"(?:" + "|".join(sorted({i.rsplit("-", 1)[0] for i in IDS}, key=len, reverse=True)) + r")-\d\d"      # finds an id in a text; ask IDS too
key = lambda i: i.replace("-", "")
OF_KEY = {key(i): i for i in IDS}


def port(i): return 30000 + 10 * (IDS.index(i) + 1)


def need(ids):
    """Stops the tool when a word is no lesson."""
    wrong = [i for i in ids if i not in TITLE]
    if wrong: sys.exit(f"not in content/course.json: {' '.join(wrong)} (a lesson is for example {IDS[0]} or {IDS[-1]})")
    return list(ids)


def diagram_voice(i):
    """The voice of the lesson diagram: "none", "old" (the audio says other words than the lesson has now, or a file is missing) or "fits"."""
    f = ROOT / "content/stage" / i / "voice.json"
    if not f.exists(): return "none"
    sys.path.insert(0, str(ROOT / "site")); from stagevoice import script
    s = json.loads((ROOT / "content/lessons" / f"{i}.json").read_text()).get("stage"); v = json.loads(f.read_text())["steps"]
    return "fits" if s and [x["text"] for x in v] == script(s) and all((f.parent / x["file"]).exists() for x in v) else "old"


def private():
    """A pattern for the private words of this computer: the home folder and the name in the mail of git. They come from the settings, so they do not stand in a tool. A public name such as NAME-something (the address of the repository) passes."""
    import subprocess
    mail = subprocess.run(["git", "config", "user.email"], cwd=ROOT, capture_output=True, text=True).stdout.strip(); me = re.sub(r"^\d+\+", "", mail.split("@")[0]); words = {*({pathlib.Path.home().name} - {"root"}), *([me] if len(me) > 3 else [])}
    return re.compile(r"/Users/[a-z]\w*|\b(?:" + "|".join(sorted(map(re.escape, words))) + r")\b(?!-)" + (f"|{re.escape(mail)}" if mail else "") + r"|[\w.+-]+@(?:gmail|icloud|outlook|yahoo|hotmail)\.com", re.I)


if __name__ == "__main__":
    k, a = (sys.argv[1:] or [""])[0], sys.argv[2:]
    if k == "list": print("\n".join(IDS))
    elif k == "check" and a: need(a)
    elif k == "key" and a: print(key(need(a)[0]))
    elif k == "port" and a: print(port(need(a)[0]))
    else: sys.exit(__doc__)
