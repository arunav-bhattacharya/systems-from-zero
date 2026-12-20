"""Shared parts of the story generators net05_story.py ... net08_story.py (brief/STORY.md): the sources of the code
panels, the cut check (each line of a panel is in a source, never typed again), and the checks of STORY.md that
storydeck.py does not make."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-05")   # the raw measured output of the lessons


def sources(lid, files):
    """lid: "net-05". files: {key: path under labs/net/src}. Returns the dict of sources."""
    L = json.loads((ROOT / f"content/lessons/{lid}.json").read_text())

    def box(i):
        t = L["sections"][i].get("try", {}) or {}
        return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")

    src = {f"box{i + 1}": box(i) for i in range(len(L["sections"]))}
    src["text"] = ("\n".join(s["body"] + "\n" + "\n".join((s.get("try") or {}).get("steps", [])) for s in L["sections"])
                   + "\n" + "\n".join(L[k] for k in ("in_your_world", "mistake"))
                   + "\n" + "\n".join(L["lab"]["steps"] + L["lab"]["files"] + [L["lab"]["done_when"]])).replace("`", "")
    src["task"] = "cd labs && " + L["lab"]["run"]

    def strings(o):
        if isinstance(o, str):
            yield o
        elif isinstance(o, dict):
            for v in o.values():
                yield from strings(v)
        elif isinstance(o, list):
            for v in o:
                yield from strings(v)
    src["all"] = "\n".join(strings(L)).replace("`", "")   # each string of the record, as one source
    for k, p in files.items():
        src[k] = (LAB / p).read_text()
    if RUN.exists():
        for f in list(RUN.glob("*.txt")) + list(RUN.glob("*.log")):
            src["run_" + f.stem] = f.read_text()
    return L, src


def cutter(src):
    def cut(where, *lines):
        keys = where.split()
        for l in lines:
            core = l.strip()
            core = core[3:].strip() if core.startswith("...") else core
            core = core[:-3].strip() if core.endswith("...") else core
            if core and not any(core in src.get(k, "") for k in keys):
                raise SystemExit(f"not in {where}: {l!r}")
        return list(lines)
    return cut


OK_ING = {"morning", "nothing", "thing", "things", "string", "pending", "setting", "evening", "ring", "king", "something",
          "anything", "during", "building", "warning", "spring", "bring", "sing", "ceiling", "ping", "everything"}


def checks(story, ok=()):
    bad, words = [], 0
    okset = OK_ING | set(ok)
    for s, st in enumerate(story["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"\boh\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: 'oh' for zero")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in okset:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                # a name said letter by letter ("I P v six", "J V M") counts as one word, as STE100 counts "IPv6"
                ste = re.sub(r"\b(?:[A-Z] )+(?:v (?:four|six)|[A-Z])\b", "X", sent)
                if len(ste.split()) > 20 or len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            if len([x for x in re.split(r"(?<=[.!?])\s+", t.strip()) if x]) > 2:
                bad.append(f"step {s + 1} beat {b + 1}: more than two sentences")
            if bt.get("voice"):
                ns = len(re.split(r"(?<=[.!?])\s+", bt["voice"].strip()))
                nc = len(re.split(r"(?<=[.!?])\s+", bt["say"].strip()))
                if ns != nc:
                    bad.append(f"step {s + 1} beat {b + 1}: say has {nc} sentences, voice has {ns}")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in story["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


def write(story, doc, ok=()):
    story["plan"] = [l.strip()[2:] for l in doc.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")]
    bad, words = checks(story, ok)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{story['slug']}.json"
    out.write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(story['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
