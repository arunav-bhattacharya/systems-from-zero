"""Shared helpers of the story generators msg05_story.py to msg08_story.py (rules: brief/STORY.md).

src(lesson_id, files)  the sources of the code panels: the lab files, the try boxes, the lesson text, the measured runs
cut(SRC, where, *lines) a panel: each line is cut from one source, never typed again
checks(STORY)          the rules of brief/STORY.md that site/storydeck.py does not check
write(STORY)           writes content/story/<slug>.json and prints the count of steps and spoken words
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "labs/kafka/src"


def src(lid, files):
    L = json.loads((ROOT / f"content/lessons/{lid}.json").read_text())
    S = {}
    for i, s in enumerate(L["sections"]):
        t = s.get("try") or {}
        c = t.get("code") or {}
        S[f"box{i + 1}"] = (c.get("src") or "") + "\n" + ((c.get("alt") or {}).get("src") or "") + "\n" + \
            (c.get("run") or "") + "\n" + ("\n".join(t.get("steps", [])) + "\n" + t.get("expect", "")).replace("`", "")
    S["text"] = ("\n".join(s["body"] for s in L["sections"]) + "\n" +
                 "\n".join(L[k] for k in ("in_your_world", "mistake", "analogy"))).replace("`", "") + \
        "\n" + json.dumps(L["lab"], ensure_ascii=False).replace("`", "")
    S["lab"] = L["lab"]["run"] + "\n" + "\n".join(L["lab"]["files"])
    for k, f in files.items():
        S[k] = (LAB / f).read_text()
    run = ROOT / "brief/gen/runs" / lid
    if run.exists():
        for f in run.iterdir():
            S["run_" + f.stem] = f.read_text(errors="replace")
    return L, S


def _has(SRC, keys, core):
    pieces = [p.strip() for p in core.split(" ... ")]
    for k in keys:
        for line in SRC.get(k, "").splitlines() + [SRC.get(k, "")]:
            pos, ok = 0, True
            for p in pieces:
                j = line.find(p, pos)
                if j < 0:
                    ok = False
                    break
                pos = j + len(p)
            if ok:
                return True
    return False


def cut(SRC, where, *lines):
    """Each line, without its indent and a "..." at either end, is in one of the sources `where`. A " ... " inside a
    line leaves out a middle part: the pieces are on one line of the source, in this order."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not _has(SRC, keys, core):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "bring", "ring", "during",
          "something", "anything", "warning", "everything", "evening"}


def checks(STORY):
    bad, words = [], 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: an accented letter")
            if re.search(r"\boh\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: oh")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


def plan(doc):
    return [l.strip()[2:] for l in doc.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")]


def write(STORY):
    bad, words = checks(STORY)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{STORY['slug']}.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flat = sum(1 for st in STORY["steps"] if st.get("flat"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min, "
          f"{code} with code, {flat} flat")
