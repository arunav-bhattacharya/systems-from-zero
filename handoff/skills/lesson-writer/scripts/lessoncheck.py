#!/usr/bin/env python3
"""lessoncheck.py: check the words and the structure of one lesson. Standard library only.

usage: python3 lessoncheck.py LESSON.md | LESSON.json [--notes] [--spoken]

Prints one line for each problem:  <place> CODE message
Then one "info" line (words, read time), and the last line:  N problems   ("0 problems" when the lesson is clean).
The exit status is 1 when there is a problem.

--notes   also print the notes. A note is for a person to read; it is not a problem (an -ing word can be a noun,
          a passive sentence can be correct in a description, a date can be a fact of the subject).
--spoken  the file is text for a voice (a video script, a narration): digits, symbols and "Here is" are problems too.

A Markdown lesson follows assets/lesson-template.md: "# Title", then "## Problem" and "## Goal", the parts as "## ..." sections, and the
fixed sections (Before you start, Guess, Terms, Task, Recap, Check, ...). A JSON lesson follows assets/lesson-record.json.
Code blocks, code spans and link addresses are not checked for style. All text is checked for a secret key.

Codes:
  LONG         a sentence with more than 25 words (20 in a step)
  PARA         a paragraph with more than 6 sentences
  LIST         a list with more than 5 items
  STEP         a step with three or more actions (a try or task step: more than 3 sentences)
  TASK         a task with more than 5 steps, or no task
  NEXT         a part with no "Next action:" line, or with two
  OPENER       a part that starts with a sentence about the lesson, not with the action or the answer
  DASH         an en dash or an em dash
  CONTRACTION  "don't", "it's"
  MODAL        would, could, might, should (use "can" or "must", or say what occurs)
  PERFECT      "has been", "have changed" (use the simple past or the present)
  CONTINUOUS   "is running" (use "runs")
  WORD         a long or worn word that has a short one ("utilize", "in order to", "leverage", "etc.")
  FILLER       a word or phrase that says nothing ("basically", "note that", "in this section")
  STYLE        the text names its own style ("in plain words", "simple English")
  WHEN         a word for the schedule ("next week", "the previous lesson")
  WEEKDAY      "Week 8", "Day 5": name the lesson by its title
  VAGUE        a time with no number ("a few minutes"): give minutes
  LEAD         a problem at the head ("lead", "## Problem") with more than 40 words, or with a question at its end (a riddle)
  GOAL         no goal, or a lesson id in the goal
  QUIZ         a question without four different choices, one right answer and a reason; or "option B"
  FIG          a figure with no caption, or with a title that only repeats the title of its part
  BOLD         more than 2 bold spans in the lesson
  KEY          text that looks like a secret key
  DIGIT, SYMBOL, HERE   (--spoken) a digit, a symbol, or "Here is" / "There is" in text for a voice
Notes: ING, PASSIVE, DATE, NOTBUT, KEYLONG (the right choice is the longest one), NOFIG (a part with no figure), NOLEAD (no problem at the head).
"""
import json
import pathlib
import re
import sys

SKIP_KEYS = {"code", "src", "diagram", "url", "run", "lang", "id", "slug", "kind", "minutes", "answer", "sec", "after", "note",
             "sources", "refs"}
META = {"problem", "goal", "before you start", "guess", "terms", "task", "hints", "explain it back", "recap", "check", "go deeper",
        "sources", "common mistake", "code", "worked example", "analogy", "facts", "figures", "videos", "done when"}
ING_OK = set("""thing things nothing something anything everything string strings during bring king ring spring morning
evening ceiling ping meaning training warning warnings setting settings timing building pricing routing chaining
sectioning voting parallelization logging thinking spelling heading headings calling meeting planning billing coding
engineering embedding embeddings chunking tuning sampling decoding reasoning batching caching streaming testing
learning reading writing rounding formatting missing interesting surprising""".split())
VERBS = set("""add answer ask build call change check choose click close commit compare copy count create delete do
download draw edit enter explain export fill find fix give go import install keep list look make mark measure move name
note open paste pick press print pull push put read remove repeat replace restart run save say select send set show
start stop tell test try turn type update use wait watch write""".split())
WORDS = [r"utili[sz]e[sd]?", r"commence[sd]?", r"prior to", r"in order to", r"subsequently", r"additionally", r"furthermore",
         r"moreover", r"leverag(?:e|es|ed)", r"delve[sd]?", r"robust", r"seamless(?:ly)?", r"deep dive", r"dive into",
         r"game[- ]changer", r"cutting[- ]edge", r"unlock(?:s|ed)? the", r"empower(?:s|ed)?", r"tapestry", r"testament",
         r"pivotal", r"crucial", r"etc\.?", r"and so on", r"in today's", r"at the end of the day", r"needless to say",
         r"it is worth noting", r"worth noting", r"a myriad of", r"plethora"]
FILLERS = [r"basically", r"obviously", r"of course", r"as you know", r"as mentioned", r"note that", r"keep in mind",
           r"it is important to", r"in this (?:section|part|lesson),? (?:we|you) will", r"let us", r"first of all",
           r"in conclusion", r"to sum up", r"in summary", r"really", r"actually", r"simply put", r"without further ado"]
STYLES = [r"in plain words", r"plain english", r"simple english", r"in simple (?:terms|words)", r"easy words", r"put simply",
          r"in layman'?s? terms", r"eli5"]
WHENS = [r"next week", r"last week", r"this week", r"the (?:last|previous|next) lesson", r"(?:earlier|later) this week",
         r"(?:tomorrow|yesterday)'s lesson"]
VAGUES = [r"a few (?:minutes|seconds|hours)", r"a couple of (?:minutes|seconds|hours)", r"a short time", r"a long time",
          r"a little while", r"a while", r"a moment", r"some time"]
OPENERS = re.compile(r"^(in this (section|part|lesson)|this (section|part|lesson) (covers|explains|introduces|will|is about)|"
                     r"let us|now that|before we|welcome|as we saw|so far|in the (last|previous) (section|part|lesson))\b", re.I)
MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATES = re.compile(rf"\b{MONTH}\.? \d{{1,2}}(?:st|nd|rd|th)?\b|\b\d{{1,2}} {MONTH}\b|\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{1,2}}/\d{{1,2}}/\d{{2,4}}\b")
LID = re.compile(r"\b(?:w\d\d(?:d\d+|s)?|pyd\d+)\b")
KEYS = re.compile(r"\bsk-(?:ant-)?[A-Za-z0-9_-]{20,}|\bAIza[0-9A-Za-z_-]{30,}|\bgh[pousr]_[A-Za-z0-9]{30,}|\bAKIA[0-9A-Z]{16}\b|"
                  r"(?i:\b\w*(?:api_key|token|secret)\w*\s*[:=]\s*[\"'][A-Za-z0-9_\-]{24,}[\"'])")
POSITIONAL = re.compile(r"\b(?:option|choice)\s+(?:[A-D]|[1-4])\b|\bthe\s+(?:first|second|third|fourth|last)\s+(?:option|choice)\b", re.I)
PARTICIPLE = (r"(?:\w+ed|built|made|sent|written|given|taken|shown|known|run|set|kept|held|found|done|seen|put|cut|told|paid|"
              r"lost|chosen|drawn|stored|read)")

problems, notes = [], []


def bad(where, code, msg):
    problems.append(f"{where} {code} {msg}")


def note(where, code, msg):
    notes.append(f"{where} {code} {msg}")


def clean(t):
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    t = re.sub(r"```.*?```", " ", t, flags=re.S)
    t = re.sub(r"`[^`]*`", "CODE", t)
    t = re.sub(r"\]\([^)]*\)", "]", t)
    return re.sub(r"<[^>]+>", "", t)


def sentences(t):
    for para in re.split(r"\n+", t):
        para = re.sub(r"^\s*(?:[-*]|\d+\.)\s+(?:\[[ xX]\]\s+)?", "", para)
        for s in re.split(r"(?:(?<=[.?!])|(?<=[.?!][\"”)]))\s+(?=[A-Z\"(\[]|[a-z]+\d)", para):
            if s.strip():
                yield s.strip()


def words(s):
    return [w for w in s.split() if re.search(r"\w", w)]


def first_word(s):
    w = re.findall(r"[A-Za-z']+", s)
    if w and w[0].lower() in ("then", "next", "now", "first", "finally", "also", "second", "third") and len(w) > 1:
        return w[1].lower()
    return w[0].lower() if w else ""


def is_order(s):
    return first_word(s) in VERBS


def actions(step):
    n = 0
    for s in sentences(step):
        if is_order(s):
            n += 1 + len(re.findall(r"(?:,\s+(?:and then\s+|and\s+|then\s+)?|;\s*|\band then\s+)(?:%s)\b" % "|".join(sorted(VERBS)), s, re.I))
    return n


def check_words(where, raw, spoken=False):
    """The rules for each string: characters, verb forms and words."""
    t = clean(raw)
    if re.search("[–—]", t):
        bad(where, "DASH", "en or em dash (use a comma, a colon or a new sentence)")
    for m in re.finditer(r"\b\w+(n't|'re|'ve|'ll|'d|'m)\b|\b(it|that|let|there|here|what|who)'s\b", t, re.I):
        bad(where, "CONTRACTION", f"'{m.group(0)}'")
    for m in re.finditer(r"(?<![\w-])(would|could|might|should)(?![\w-])", t, re.I):
        bad(where, "MODAL", f"'{m.group(0)}' (use can or must, or say what occurs)")
    for m in re.finditer(r"\b(has|have|had) (been|\w+ed)\b", t, re.I):
        bad(where, "PERFECT", f"'{m.group(0)}'")
    for m in re.finditer(r"\b(is|are|was|were|be|am) (\w+ing)\b", t, re.I):
        if m.group(2).lower() not in ING_OK:
            bad(where, "CONTINUOUS", f"'{m.group(0)}'")
    for code, pats in (("WORD", WORDS), ("FILLER", FILLERS), ("STYLE", STYLES), ("WHEN", WHENS), ("VAGUE", VAGUES)):
        for p in pats:
            for m in re.finditer(rf"(?<![\w-]){p}(?![\w-])", t, re.I):
                bad(where, code, f"'{m.group(0)}'")
    for m in re.finditer(r"\b(?:Week|Day) \d+\b", t):
        bad(where, "WEEKDAY", f"'{m.group(0)}' (name the lesson by its title)")
    for m in re.finditer(r"\b(?:tomorrow|yesterday)\b", t, re.I):
        note(where, "DATE", f"'{m.group(0)}' (good in a story; not for the schedule of the course)")
    for m in DATES.finditer(t):
        note(where, "DATE", f"'{m.group(0)}' (keep it only if the date is a fact of the subject)")
    for m in re.finditer(r"\bnot\b[^.;:]{0,40}\bbut\b", t, re.I):
        note(where, "NOTBUT", f"check 'not X, but Y': '{m.group(0)}'")
    for m in re.finditer(r"\b[a-z]{3,}ing\b", t):
        if m.group(0) not in ING_OK:
            note(where, "ING", f"'{m.group(0)}'")
    for m in re.finditer(rf"\b(?:is|are|was|were|be|been) (?:\w+ly )?{PARTICIPLE} by\b", t, re.I):
        note(where, "PASSIVE", f"'{m.group(0)}' (name the actor first)")
    if spoken:
        if re.search(r"\d", t):
            bad(where, "DIGIT", "a digit in text for a voice (write the number in words)")
        if re.search(r"[$%`#*]|https?:|CODE", t):
            bad(where, "SYMBOL", "a symbol, code or an address in text for a voice")
        for m in re.finditer(r"\b(Here|There) (is|are)\b", t):
            bad(where, "HERE", f"'{m.group(0)}' (the voice says it badly; start with the subject)")
    return t


def check_step(where, step, box):
    """One step. box: a step of a try box or of the task (one goal, up to 3 sentences)."""
    t = clean(step)
    sents = list(sentences(t))
    for s in sents:
        n = len(words(s))
        if n > (20 if is_order(s) else 25):
            bad(where, "LONG", f"{n} words: {s[:80]}")
    a = actions(t)
    if box and len(sents) > 3:
        bad(where, "STEP", f"{len(sents)} sentences in one step (at most 3; make a second step)")
    elif not box and a >= 3:
        bad(where, "STEP", f"{a} actions in one step (one action; a second one only if it finishes the first)")


def check_body(where, raw, spoken=False, lists=True):
    """Running text with paragraphs and lists (Markdown): words, sentence length, paragraphs, lists and steps."""
    t = check_words(where, raw, spoken)
    run, kind = 0, None

    def close():
        nonlocal run, kind
        if lists and run > 5:
            bad(where, "LIST", f"a list with {run} items (at most 5; make two lists or cut)")
        run, kind = 0, None

    para = []

    def close_para():
        if para:
            sents = [s for line in para for s in sentences(line)]
            if len(sents) > 6:
                bad(where, "PARA", f"a paragraph with {len(sents)} sentences (at most 6): {sents[0][:60]}")
            for s in sents:
                if len(words(s)) > 25:
                    bad(where, "LONG", f"{len(words(s))} words: {s[:80]}")
            para.clear()

    for line in t.split("\n"):
        m = re.match(r"^\s*(\d+\.|[-*])\s+(.*)", line)
        if m:
            close_para()
            k = "n" if m.group(1)[0].isdigit() else "b"
            if kind and kind != k:
                close()
            kind, run = k, run + 1
            if k == "n":
                check_step(where, m.group(2), box=False)
            else:
                for s in sentences(m.group(2)):
                    if len(words(s)) > 25:
                        bad(where, "LONG", f"{len(words(s))} words: {s[:80]}")
        elif not line.strip() or line.lstrip().startswith("|"):   # a blank line, or a row of a table
            close_para()
        else:
            if not re.match(r"^\s{2,}\S", line):
                close()
            para.append(line)
    close_para()
    close()
    return t


def check_part(where, title, body, md=False):
    t = clean(body)
    if md:   # a figure of a Markdown lesson: "> Figure (kind): title", "> Question: ...", "> Caption: ..."
        figs = re.findall(r"^>\s*Figure[^:\n]*:\s*(.*)$", t, re.M)
        if not figs:
            note(where, "NOFIG", f"the part '{title}' has no figure (a part with a new concept needs one with a reason)")
        for ft in figs:
            if " ".join(ft.lower().split()).rstrip(".") == " ".join(title.lower().split()).rstrip("."):
                bad(where, "FIG", "the title of the figure only repeats the title of the part (write the claim)")
        if len(re.findall(r"^>\s*Caption:\s*\S", t, re.M)) < len(figs):
            bad(where, "FIG", "a figure with no 'Caption:' line (the caption says the answer, or where the numbers come from)")
        if len(re.findall(r"^>\s*Question:\s*\S", t, re.M)) < len(figs):
            bad(where, "FIG", "a figure with no 'Question:' line (a figure answers one question that the text asks)")
        t = re.sub(r"^>.*$", "", t, flags=re.M)
    n = len(re.findall(r"^\s*Next action:", t, re.M))
    if n == 0:
        bad(where, "NEXT", f"the part '{title}' has no line that starts with 'Next action:'")
    elif n > 1:
        bad(where, "NEXT", f"the part '{title}' has {n} 'Next action:' lines (one)")
    first = next(iter(sentences(t)), "")
    if OPENERS.match(first):
        bad(where, "OPENER", f"the part starts with '{first[:50]}' (start with the action or the answer)")


def check_lead(where, t):
    n = count_words(t)
    if not n:
        note(where, "NOLEAD", "no problem at the head (what goes wrong, who has it, why it hurts; 40 words or fewer)")
    elif n > 40:
        bad(where, "LEAD", f"the problem has {n} words (at most 40)")
    if t.strip().endswith("?"):
        bad(where, "LEAD", "the problem ends with a question (state it; no riddle)")


def check_quiz(where, q, options, answer, why):
    if not q.strip():
        bad(where, "QUIZ", "no question")
    if len(options) != 4 or len({" ".join(o.lower().split()) for o in options}) != 4:
        bad(where, "QUIZ", f"{len(options)} choices, or two that are the same (four different choices)")
        return
    if not isinstance(answer, int) or isinstance(answer, bool) or not 0 <= answer < 4:
        bad(where, "QUIZ", "no right answer, or more than one")
        return
    if not (why or "").strip():
        bad(where, "QUIZ", "no reason for the answer")
    for t in [q, why or "", *options]:
        for m in POSITIONAL.findall(t):
            bad(where, "QUIZ", f"'{m}' (the choices can move; name the content)")
    other = [len(o) for i, o in enumerate(options) if i != answer]
    if len(options[answer]) > max(other):
        note(where, "KEYLONG", "the right choice is the longest one (a learner can guess by length)")


def count_words(t):
    return len(words(clean(t)))


# ---------------------------------------------------------------- a JSON record
def strings(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in SKIP_KEYS:
                yield from strings(v, f"{path}.{k}")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from strings(v, f"{path}[{i}]")
    elif isinstance(o, str):
        yield path, o


def check_json(d, spoken):
    total, bold = 0, 0
    for path, raw in strings(d):
        where = path.lstrip(".")
        bold += len(re.findall(r"\*\*[^*]+\*\*", raw))
        total += count_words(raw)
        if re.search(r"\.steps\[\d+\]$", path) and (".try." in path or path.startswith(".task.")):
            check_words(where, raw, spoken)
            check_step(where, raw, box=True)
        else:
            check_body(where, raw, spoken)
    check_lead("lead", d["lead"] if isinstance(d.get("lead"), str) else "")
    goal = d.get("goal")
    if not isinstance(goal, str) or not goal.strip():
        bad("goal", "GOAL", "no goal (one or two sentences: what the learner can do at the end)")
    elif LID.search(goal):
        bad("goal", "GOAL", f"the lesson id '{LID.search(goal).group(0)}' in the goal (name the lesson in words)")
    for i, s in enumerate(d.get("sections") or []):
        where = f"sections[{i}]"
        check_part(where, s.get("h", ""), s.get("body", ""))
        f = s.get("fig")
        if not f:
            note(where, "NOFIG", f"the part '{s.get('h', '')}' has no figure (a part with a new concept needs one with a reason)")
        else:
            if not (f.get("caption") or "").strip():
                bad(where + ".fig", "FIG", "no caption (the caption says the answer, or where the numbers come from)")
            if " ".join((f.get("title") or "").lower().split()) == " ".join((s.get("h") or "").lower().split()):
                bad(where + ".fig", "FIG", "the title of the figure only repeats the title of the part (write the claim)")
    task = d.get("task")
    if not isinstance(task, dict) or not task.get("steps"):
        bad("task", "TASK", "no task")
    elif len(task["steps"]) > 5:
        bad("task", "TASK", f"{len(task['steps'])} steps (at most 5)")
    quiz = ([("guess", d["guess"])] if isinstance(d.get("guess"), dict) else []) + [(f"check[{i}]", q) for i, q in enumerate(d.get("check") or [])]
    for where, q in quiz:
        check_quiz(where, q.get("q", ""), q.get("options") or [], q.get("answer"), q.get("why"))
    if bold > 2:
        bad("record", "BOLD", f"{bold} bold spans (at most 2)")
    return total


# ---------------------------------------------------------------- a Markdown lesson
def check_md(src, spoken):
    src = re.sub(r"\A---\n.*?\n---\n", "", src, flags=re.S)
    bold = len(re.findall(r"\*\*[^*\n]+\*\*", re.sub(r"```.*?```", "", src, flags=re.S)))
    blocks, cur, fence = [], None, False
    for i, line in enumerate(src.split("\n"), 1):
        if line.lstrip().startswith("```"):
            fence = not fence
        h = None if fence else re.match(r"^(#{1,3})\s+(.*?)\s*#*$", line)
        if h:
            cur = {"lvl": len(h.group(1)), "h": h.group(2), "line": i, "body": []}
            blocks.append(cur)
        elif cur:
            cur["body"].append(line)
        elif line.strip():
            cur = {"lvl": 0, "h": "", "line": i, "body": [line]}
            blocks.append(cur)
    total, goal, task, parent, part_text, lead = 0, False, False, "", {}, ""
    for b in blocks:
        body = "\n".join(b["body"])
        name = re.sub(r"[:.]$", "", b["h"]).strip().lower()
        where = f"line {b['line']}"
        if b["h"]:
            check_words(where, b["h"], spoken)
        total += count_words(b["h"] + "\n" + body)
        if b["lvl"] <= 2:
            parent = name
        is_meta = parent in META or any(parent.startswith(m + " ") or parent.startswith(m + ":") for m in META)
        if b["lvl"] == 2 and not is_meta:
            part_text[b["line"]] = [b["h"], body]
        elif b["lvl"] == 3 and not is_meta and part_text:
            part_text[max(part_text)][1] += "\n" + body
        if name == "problem":
            lead = body
        if name == "goal" or name.startswith("goal"):
            goal = True
            if not body.strip():
                bad(where, "GOAL", "no goal (one or two sentences: what the learner can do at the end)")
            if LID.search(clean(body)):
                bad(where, "GOAL", f"the lesson id '{LID.search(clean(body)).group(0)}' in the goal (name the lesson in words)")
        box = name.startswith("try") or parent.startswith("task")
        if parent in ("guess", "check") or parent.startswith("check"):
            check_words(where, body, spoken)
            md_quiz(b["line"], body)
        elif box:
            check_words(where, body, spoken)
            steps = re.findall(r"^\s*\d+\.\s+(.*)", clean(body), re.M)
            for s in sentences(re.sub(r"^\s*\d+\.\s+.*$", "", clean(body), flags=re.M)):
                if len(words(s)) > 25:
                    bad(where, "LONG", f"{len(words(s))} words: {s[:80]}")
            for k, s in enumerate(steps, 1):
                check_step(f"{where} step {k}", s, box=True)
            if parent.startswith("task") and b["lvl"] == 2:
                task = True
                if len(steps) > 5:
                    bad(where, "TASK", f"{len(steps)} steps (at most 5)")
                if not steps:
                    bad(where, "TASK", "the task has no numbered steps")
        else:
            check_body(where, body, spoken, lists=parent not in ("terms", "recap", "sources", "before you start", "figures", "videos"))
    for line, (h, body) in part_text.items():
        check_part(f"line {line}", h, body, md=True)
    if not spoken:
        check_lead("Problem", lead)
        if not goal:
            bad("file", "GOAL", "no '## Goal' section")
        if not task:
            bad("file", "TASK", "no '## Task' section with numbered steps")
        if bold > 2:
            bad("file", "BOLD", f"{bold} bold spans (at most 2)")
    return total


def md_quiz(line0, body):
    """Questions as:  a question line, four '- [ ]' / '- [x]' choices, then a line 'Why: ...'."""
    q, opts, ans, why, at = "", [], [], "", line0

    def close():
        nonlocal q, opts, ans, why
        if opts:
            check_quiz(f"line {at}", q, opts, ans[0] if len(ans) == 1 else None, why)
        q, opts, ans, why = "", [], [], ""

    for i, line in enumerate(body.split("\n"), line0 + 1):
        m = re.match(r"^\s*[-*]\s+\[([ xX])\]\s+(.*)", line)
        if m:
            if m.group(1).strip():
                ans.append(len(opts))
            opts.append(m.group(2))
        elif re.match(r"^\s*Why:", line):
            why = line.split(":", 1)[1]
            close()
        elif line.strip():
            if opts:
                close()
            q, at = (q + " " + line.strip()).strip(), i
    close()


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__.split("\n\n")[1])
        return 2
    spoken, show_notes = "--spoken" in argv, "--notes" in argv
    f = pathlib.Path(args[0])
    src = f.read_text(encoding="utf-8")
    for m in KEYS.finditer(src):
        bad("file", "KEY", f"text that looks like a secret key: '{m.group(0)[:10]}...' (never put a key in a lesson)")
    if f.suffix == ".json":
        d = json.loads(src)
        total = check_json(d, spoken) if isinstance(d, dict) else sum(count_words(check_body(p.lstrip("."), s, spoken)) for p, s in strings(d))
    else:
        total = check_md(src, spoken)
    seen = set()
    for p in problems:
        if p not in seen:
            seen.add(p)
            print(p)
    uniq = sorted(set(notes))
    if show_notes:
        for n in uniq:
            print("note", n)
    print(f"info {total:,} words, about {max(2, round(total / 130))} minutes to read at 130 words a minute; "
          f"{len(uniq)} notes{'' if show_notes or not uniq else ' (--notes shows them)'}")
    print(f"{len(seen)} problem{'' if len(seen) == 1 else 's'}")
    return 1 if seen else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
