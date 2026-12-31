#!/usr/bin/env python3
"""site.py STORIES : what a program can measure of the owner's wishes in all films of a site. STORIES = the folder with cv.json and one folder for each film. One line for each point; the films that miss it are named.
The rest needs eyes: references/check.md."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); import cv

if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
D = pathlib.Path(sys.argv[1]).expanduser().resolve(); C = cv.config(D); films = sorted(p.parent for p in D.glob("*/story.json")); bad = 0
if not films: sys.exit(f"no film in {D}")
S = {f: json.loads((f / "story.json").read_text()) for f in films}; J = {f: "\n".join(p.read_text() for p in sorted(f.glob("*.js"))) for f in films}; name = lambda f: S[f].get("lesson") or f.name; text = lambda x: x["text"] if isinstance(x, dict) else x


def point(what, miss):
    global bad; miss = list(miss); bad += bool(miss); print(("OK    " if not miss else "OPEN  ") + what + ("" if not miss else ": " + ", ".join(miss[:14]) + (f" and {len(miss) - 14} more" if len(miss) > 14 else "")))


def without(test): return [name(f) for f in films if not test(f)]
def lines(test): return [f"{name(f)} {i + 1}.{j + 1}" for f in films for i, s in enumerate(S[f]["steps"]) for j, x in enumerate(s["lines"]) if test(text(x))]
def pace(f): return float(S[f].get("pace") or C["pace"])
def record(f):
    if not C["records"]: return False
    p = pathlib.Path(C["_at"]) / C["records"] / f"{name(f)}.txt"; return p.exists() and re.search(r"^film: ", p.read_text(), re.M)


print(f"{len(films)} films in {D}")
point("style 2", without(lambda f: int(S[f].get("style") or C["style"]) > 1)); point("speed 199.2 words a minute, plus or minus 2%", without(lambda f: 195.2 <= pace(f) <= 203.2))
point("fonts: Google Sans Flex, Hanken Grotesk, Maple Mono Normal", [f"{k} is {C[k]}" for k, v in (("font", "Google Sans Flex"), ("hand", "Hanken Grotesk"), ("mono", "Maple Mono Normal")) if C[k] != v]); point("no other font in a scene", without(lambda f: not re.search(r"Kanchenjunga|Google Sans Code|font-family:\s*(monospace|Menlo|Courier|SF Mono)", J[f])))
point("the opening shows Expected and Wrong", without(lambda f: re.search(r"cue: ?\{ ?want", J[f]))); point("the panel has its own shape (open: 1)", without(lambda f: "panel:" not in J[f] or re.search(r"open: ?1", J[f])))
pairs = {}; [pairs.setdefault(m[1], []).append(name(f)) for f in films if (m := re.search(r"pair: '([\w-]+)'", J[f]))]; point("a person in a place for not more than three films", [f"{k} in {len(v)}" for k, v in pairs.items() if len(v) > 3])
point("signs on problems and explanations (parts-cues.js)", without(lambda f: (f / "parts-cues.js").exists())); point("sentences of 98 characters at most", lines(lambda t: len(t) > 98))
point("no week, day, lesson or module number is spoken", lines(lambda t: re.search(r"\b(week|lesson|module|chapter) (\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)\b", t, re.I)))
point("ends with dos and don'ts", without(lambda f: re.search(r"\bdos\b|do not|don.t", " ".join(s["title"] for s in S[f]["steps"][-4:]), re.I) or S[f].get("why_no_dos") or (S[f].get("view") or {}).get("why_no_dos"))); point("the check is closed (record)", without(record))
sys.exit(1 if bad else 0)
