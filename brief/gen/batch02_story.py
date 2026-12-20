#!/usr/bin/env python3
"""The story video of batch-02, "Batch on one machine: pipes, sorting and hashing": writes content/story/batch-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch02_stage.py): the same desk, the same
shoebox of receipts, the same two people and the same trays, and it plays alone.

The plan:
- The place: your desk, the morning after a busy day of the payments API. The log has 2,000,000 lines, one paper receipt for each line in a shoebox, and each receipt names a path. You want the five busiest paths.
- The people: Ivy picks the path off each receipt (awk, the map). Leo brings equal paths together and counts them on the label of a tray (sort and uniq -c, the shuffle and the reduce).
- The stake: the first count shows /v1/authorizations on 95,760 separate lines, each count 4 or less, and no program reports an error.
- Steps 1 to 3 (part 1): the desk, the log and the first line; the count with no sort (95,760 lines, a largest count of 4); the sort first, the five busiest paths, the key, and a batch job (the input does not change, so you run it again).
- Steps 4 to 6 (part 2): one program for one job (McIlroy, 1978; $7 to $9 counts status codes, 60,268 declined cards); a sequence diagram of a pipe (65,536 bytes, the writer waits, SIGPIPE, head -3 in 0.008 s); awk is the map, sort the shuffle, uniq -c the reduce.
- Steps 7 to 10 (part 3): one tray for each path, the hash map in awk (same five lines, 41 MB); distinct keys and not lines (351,305 paths; HashMemoryDemo: 111 bytes for each entry); a 64 MB heap dies after 616,799 to 616,920 paths with no warning; HashCounter.add of the lab with its budget.
- Steps 11 to 14 (part 4): armfuls into sorted stacks (runs, writeRuns, 73 runs with a buffer of 4 MB); the merge of the top receipts with a priority queue (mergeGroup); fan-in and passes (100 runs, fan-in 16: 100, 7, 1; GNU sort 74, 77 and 144 files); the cost (6.8 MB and 0.43 to 0.44 s against 300 MB and 0.17 to 0.19 s).
- Steps 15 to 18 (part 5): the stopwatch on each stage (the UTF-8 sort 5.38 to 5.63 s, LC_ALL=C 0.96 to 1.03 s); Adam Drake against seven Hadoop machines, and when one machine stops being enough; how to do it on your computer; the return.
- The first fix that fails: skip the sort and keep one tray for each path (a hash map). The tray costs 111 bytes on the JVM, and a 64 MB heap dies after about 617,000 paths.
- The turn: sort armfuls that fit into stacks, then merge the tops of the stacks. The sort used 6.8 MB and did not fail.
- The real thing: the lab box commands and their output, HashMemoryDemo, Pipeline.kt, HashCounter.kt and ExternalSort.kt of the lab, the strace counts of GNU sort, the stage times and the Gradle output, in code panels and one sequence diagram.
- The cost or the limit: a sort writes and reads the data again on each pass, so it gets slower as the input grows; a UTF-8 sort is about 5 times as slow as a byte sort; one machine stops when the input is larger than its disks, misses a deadline, or must survive a lost machine.
- The return: the next morning Ivy has the five paths in about a second. In your code, look for the next HashMap: how many distinct keys go into it, times about 100 bytes, against the heap? And set LC_ALL=C on each sort of a script.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch02_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = Path(__file__).parent / "runs" / "batch-02"   # the measured output: demo, lab box, lab tests on the test Mac
LESSON = json.loads((ROOT / "content/lessons/batch-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "pipe": (LAB / "solution/kotlin/sfz/batch/l02/Pipeline.kt").read_text(),
    "hc": (LAB / "solution/kotlin/sfz/batch/l02/HashCounter.kt").read_text(),
    "ext": (LAB / "solution/kotlin/sfz/batch/l02/ExternalSort.kt").read_text(),
    "hash": (LAB / "demo/kotlin/sfz/batch/l02/demo/HashMemoryDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": "\n".join(s.get("code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A, B, C, T = "a", "b", "c", "t"     # box to Ivy, Ivy to Leo, Leo to the pile, Leo to the tray (the links of the stage)
IP, PL = "ip", "pl"                 # Ivy to the pipe, the pipe to Leo (the steps of the pipe)
BASE = ["box", "ivy", "leo", "tray", "pile", "watch"]
START = {"tray": {"total": "", "bad": False}, "pile": {"receipts": 0}, "watch": {"value": .3}}
NO_PIPE = {IP: "hide", PL: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the pipe between Ivy and Leo, a small belt that holds a few receipts; the laptop and the rack of Drake
things["pipe"] = {"kind": "Conveyor", "at": [-3, -3], "phone": None, "name": "Pipe: 65,536 bytes",
                  "opts": {"cells": 3, "axis": "U", "items": ["orange", "orange", "orange"]}}
things["laptop"] = {"kind": "Device", "at": [-9, 3], "phone": None, "name": "One laptop", "tag": "over"}
things["rack"] = {"kind": "Server", "at": [-3, 9], "phone": None, "name": "7 Hadoop machines", "tag": "over"}
links = json.loads(json.dumps(STAGE["links"]))
links[IP] = ["ivy", "pipe", {"heads": "end"}]
links[PL] = ["pipe", "leo", {"heads": "end"}]

SEQ_PIPE = seq(["awk", "pipe", "head -3"], [
    {"from": "awk", "to": "pipe", "label": "write lines"},
    {"from": "pipe", "to": "head -3", "label": "read", "kind": "reply"},
    {"from": "awk", "to": "pipe", "label": "write: pipe full"},
    {"from": "awk", "to": "awk", "label": "wait"},
    {"from": "head -3", "to": "head -3", "label": "exit"},
    {"from": "awk", "to": "pipe", "label": "next write"},
    {"from": "pipe", "to": "awk", "label": "SIGPIPE", "kind": "async"},
], label="A pipe: the writer waits when the pipe is full, and stops on SIGPIPE when the reader exits")

STORY = {
    "slug": "batch-02", "lesson": "batch-02", "section": 0,
    "title": "Count two million receipts: hash them, or sort them",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: five programs count the busiest paths
        {"part": 0, "title": "Ivy wants the five busiest paths of a day",
         "chips": ["One day of a payments API", "2,000,000 lines, 231 MB", "Which path is the busiest?"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "access.log, the first line", "lines": cut("text run_demo",
             "10.0.23.180 - - [07/Nov/2026:00:00:00",
             "  +0000] \"POST /v1/payments/pay_0556303",
             "  HTTP/1.1\" 201 1652 \"-\" \"curl/8.11.1\"")},
         "beats": [
             {"say": "It is the morning after a busy day of your payments API. The API wrote 2,000,000 log lines.",
              "voice": "It is the morning after a busy day of your payments A P I. The A P I wrote two million log lines.",
              "mark": ["box"], "notes": [["top", "one day: 2,000,000 lines", "plain"]]},
             {"say": "Picture each line as one paper receipt in a shoebox. Each receipt names a path, such as `/v1/payments`.",
              "voice": "Picture each line as one paper receipt in a shoebox. Each receipt names a path, such as the payments path.",
              "mark": ["box"], "line": [1], "notes": [["top", "a receipt: one log line", "sand"]]},
             {"say": "Ivy wants the five busiest paths. She picks the path off each receipt, and Leo counts equal paths on the label of a tray.",
              "mark": ["ivy"], "move": [[A, "req", 0], [B, "req", 600], [T, "req", 1200]]},
             {"say": "In the code, the path is field seven of the line. The log is 231 MB, and a demo of the lab writes it.",
              "voice": "In the code, the path is field seven of the line. The log is two hundred thirty-one megabytes, and a demo of the lab writes it.",
              "mark": ["box"], "line": [1]},
         ]},
        {"part": 0, "title": "Without a sort, one path counts 95,760 times",
         "chips": ["`awk '{print $7}' | uniq -c`", "95,760 lines for one path", "Largest count 4, no error"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "in the lab box", "lines": cut("box1",
             "awk '{print $7}' access.log | uniq -c",
             "  | grep -c ' /v1/authorizations$'",
             "95760",
             "awk '{print $7}' access.log | uniq -c",
             "  | sort -rn | head -3",
             "      4 /v1/captures",
             "      4 /v1/captures")},
         "beats": [
             {"say": "Leo takes the receipts in the order that they come. When the next path is the same, he adds one to the label.",
              "mark": ["leo"], "move": [[B, "req", 0], [T, "req", 600]], "set": {"tray": {"total": "1"}}},
             {"say": "When the path changes, he starts a new tray. Make a guess: on how many lines does the authorizations path appear?",
              "mark": ["tray"], "set": {"tray": {"total": "1"}}},
             {"say": "It appears on 95,760 separate lines. The largest count of any line is 4.",
              "voice": "It appears on ninety-five thousand seven hundred sixty separate lines. The largest count of any line is four.",
              "mark": ["tray"], "line": [0, 1, 2, 5, 6], "set": {"tray": {"total": "4", "bad": True}},
              "notes": [["top", "95,760 lines for one path", "danger"]]},
             {"say": "No program reports an error. In the code, `uniq -c` compares each line only with the line before it.",
              "voice": "No program reports an error. In the code, unique dash C compares each line only with the line before it.",
              "mark": ["leo"], "line": [0, 3], "set": {"tray": {"total": "4", "bad": True}},
              "notes": [["right", "uniq -c: the line before", "plain"]]},
         ]},
        {"part": 0, "title": "A sort first brings equal paths together",
         "chips": ["`awk | sort | uniq -c | sort -rn | head -5`", "Top: `/v1/authorizations`, 100,759", "The sort is the expensive step"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "in the lab box", "lines": cut("box1",
             "awk '{print $7}' access.log | sort",
             "  | uniq -c | sort -rn | head -5",
             " 100759 /v1/authorizations",
             "  59071 /v1/captures",
             "  41915 /healthz",
             "  32574 /v1/refunds",
             "  26302 /v1/tokens")},
         "beats": [
             {"say": "So Leo sorts the receipts first. Now all the receipts of one path lie together, and one tray gets them all.",
              "mark": ["leo"], "line": [0], "move": [[B, "req", 0], [T, "req", 500], [T, "req", 900]],
              "set": {"tray": {"total": "100759"}}},
             {"say": "The pipeline gives the five busiest paths. The authorizations path is first, with 100,759 requests.",
              "voice": "The pipeline gives the five busiest paths. The authorizations path is first, with one hundred thousand seven hundred fifty-nine requests.",
              "mark": ["tray"], "line": [1, 2], "set": {"tray": {"total": "100759"}},
              "notes": [["top", "sorted: 100,759 for one path", "mint"]]},
             {"say": "The value that you group by is the key, here the path. Each job that groups puts equal keys next to each other.",
              "mark": ["tray"], "set": {"tray": {"total": "100759"}}, "notes": [["top", "the key: the path", "sand"]]},
             {"say": "This is a batch job: its input exists before it starts, and it does not change. If a stage is wrong, fix it and run it again.",
              "mark": ["box"], "set": {"tray": {"total": "100759"}}, "notes": [["top", "the log stays untouched", "mint"]]},
         ]},
        # ================= part 2: small programs, pipes and the shuffle
        {"part": 1, "title": "Each small program does one job well",
         "chips": ["Change `$7` to `$9`", "201: 1,444,861; 402: 60,268", "Each stage reads and writes lines"],
         "show": BASE, "set": dict(START, tray={"total": "100759"}), "links": NO_PIPE,
         "code": {"title": "in the lab box", "lines": cut("box2",
             "awk '{print $9}' access.log | sort",
             "  | uniq -c | sort -rn",
             "1444861 201",
             " 454728 200",
             "  60268 402",
             "  20076 500",
             "  20067 404")},
         "beats": [
             {"say": "Ivy and Leo each do one job. In 1978, Doug McIlroy, the inventor of the Unix pipe, wrote that down as a rule.",
              "voice": "Ivy and Leo each do one job. In nineteen seventy-eight, Doug McIlroy, the inventor of the Unix pipe, wrote that down as a rule.",
              "mark": ["ivy", "leo"], "notes": [["top", "do one thing well", "sand"]]},
             {"say": "His first rule: make each program do one thing well. His second rule: the output of each program can become the input of another.",
              "mark": ["leo"], "move": [[A, "req", 0], [B, "req", 500], [T, "req", 1000]]},
             {"say": "Leo knows nothing about logs. Ivy picks field nine in place of field seven, and the same pipeline counts status codes.",
              "mark": ["ivy"], "line": [0, 1], "set": {"tray": {"total": "201"}}},
             {"say": "1,444,861 lines have 201. 60,268 lines have 402, the code for a declined card.",
              "voice": "One million four hundred forty-four thousand eight hundred sixty-one lines have two zero one. Sixty thousand two hundred sixty-eight lines have four zero two, the code for a declined card.",
              "mark": ["tray"], "line": [2, 4], "set": {"tray": {"total": "60268"}},
              "notes": [["right", "402: a declined card", "plain"]]},
         ]},
        {"part": 1, "title": "A full pipe makes Ivy wait",
         "chips": ["One process for each stage, joined by `|`", "A pipe holds 65,536 bytes", "A slow stage slows each stage before it"],
         "show": BASE + ["pipe"], "set": dict(START, tray={"total": "100759"}), "links": {B: "hide"},
         "code": {"title": "in the lab box", "lines": cut("box2",
             "TIMEFORMAT='%R s'",
             "time (awk '{print $7}' access.log",
             "  | head -3)",
             "time (awk '{print $7}' access.log",
             "  > /dev/null)",
             "0.008 s",
             "0.468 s")},
         "beats": [
             {"say": "In the code, the bar between two programs is a pipe. The kernel runs each program as its own process.",
              "mark": ["pipe"], "move": [[IP, "req", 0], [PL, "req", 700]], "notes": [["top", "a pipe joins two processes", "sand"]]},
             {"say": "The kernel connects the output of one process to the input of the next. On Linux, a pipe holds 65,536 bytes.",
              "voice": "The kernel connects the output of one process to the input of the next. On Linux, a pipe holds sixty-five thousand five hundred thirty-six bytes.",
              "mark": ["pipe"], "notes": [["left", "a pipe holds 65,536 bytes", "plain"]]},
             {"say": "When the pipe is full, Ivy waits until Leo takes a receipt. So memory does not fill: this wait is backpressure.",
              "mark": ["ivy"], "move": [[IP, "req", 0], [IP, "req", 300], [IP, "req", 600]],
              "notes": [["top", "backpressure: the writer waits", "mint"]]},
             {"say": "Now the reader takes three lines and leaves. Ivy stops at once: 0.008 seconds, against 0.47 seconds for the full file.",
              "voice": "Now the reader takes three lines and leaves. Ivy stops at once: zero point zero zero eight seconds, against zero point four seven seconds for the full file.",
              "mark": ["ivy"], "line": [1, 2, 5, 6], "notes": [["left", "head -3: 0.008 s", "mint"]]},
         ]},
        {"part": 1, "title": "The pipe stops the writer when the reader leaves",
         "chips": ["`write`, `read`, `SIGPIPE`", "A full pipe blocks the writer", "A slow reader stalls the writer"],
         "flat": {"svg": SEQ_PIPE},
         "beats": [
             {"say": "Here is the order. `awk` writes lines into the pipe, and `head` reads them.",
              "voice": "Here is the order. Awk writes lines into the pipe, and head reads them.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "When the pipe is full, the next write waits. A slow reader slows each writer before it.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then `head` has its three lines, and it exits.",
              "voice": "Then head has its three lines, and it exits.",
              "n": 5, "hi": ["m4"]},
             {"say": "At its next write, `awk` gets the signal SIGPIPE, and it stops. So `head` makes a long pipeline cheap.",
              "voice": "At its next write, awk gets the signal sig pipe, and it stops. So head makes a long pipeline cheap.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 1, "title": "Map, shuffle, reduce: the same three stages",
         "chips": ["`awk` map, `sort` shuffle, `uniq -c` reduce", "MapReduce keeps the stages", "Files and machines in place of pipes"],
         "show": BASE, "set": dict(START, tray={"total": "100759"}), "links": NO_PIPE,
         "code": {"title": "Pipeline.kt", "lines": cut("pipe",
             "fun countAdjacent(keys: Sequence<String>)",
             "  for (key in keys) {",
             "    if (key == current) {",
             "      count++",
             "    } else {",
             "      if (current != null) out +=",
             "        KeyCount(current, count)")},
         "beats": [
             {"say": "Ivy turns each receipt into a key. In the code, that is the map.",
              "mark": ["ivy"], "move": [[A, "req", 0], [B, "req", 600]], "notes": [["left", "Ivy: the map", "sand"]]},
             {"say": "Leo's sort brings equal keys together: the shuffle. His count writes one result for each group: the reduce.",
              "mark": ["leo"], "move": [[T, "req", 0]], "notes": [["right", "sort: the shuffle", "sand"]]},
             {"say": "In the lab, `countAdjacent` is the `uniq -c`. It remembers only the current key and its count.",
              "voice": "In the lab, count adjacent is the unique dash C. It remembers only the current key and its count.",
              "mark": ["tray"], "line": [0, 1, 2, 3], "notes": [["top", "uniq -c: one key held", "plain"]]},
             {"say": "MapReduce keeps these small steps and an input that does not change. It replaces the pipe with files on many machines.",
              "mark": ["pile"], "line": [4, 5, 6]},
             {"say": "But the sort is the slow part. Can Leo skip it?",
              "mark": ["leo"]},
         ]},
        # ================= part 3: a hash map counts in one pass (the first fix that fails)
        {"part": 2, "title": "One tray for each path counts in one pass",
         "chips": ["`awk '{n[$7]++}'`", "Same five lines, 41 MB", "The trays stay to the end"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "in the lab box", "lines": cut("text run_box_a",
             "awk '{n[$7]++} END {for (p in n)",
             "  print n[p], p}' access.log",
             "  | sort -rn | head -5",
             "100759 /v1/authorizations",
             "59071 /v1/captures",
             "41915 /healthz")},
         "beats": [
             {"say": "Leo tries a first fix with no sort. He keeps one tray for each path, and he adds one to its label.",
              "mark": ["tray"], "line": [0, 1], "move": [[B, "req", 0], [T, "req", 500], [T, "req", 900]],
              "set": {"tray": {"total": "+1"}}, "notes": [["top", "one tray for each key", "sand"]]},
             {"say": "In the code, the trays are a hash map, with one lookup for each line. This one pass is hash aggregation.",
              "mark": ["tray"], "line": [0, 1], "set": {"tray": {"total": "+1"}}},
             {"say": "It printed the same five lines. The last sort orders only the distinct paths, not the two million lines.",
              "mark": ["tray"], "line": [2, 3, 4, 5], "set": {"tray": {"total": "100759"}}},
             {"say": "The map in `awk` used 41 MB of memory. So what must fit on the desk?",
              "voice": "The map in awk used forty-one megabytes of memory. So what must fit on the desk?",
              "mark": ["tray"], "set": {"tray": {"total": "100759"}}, "notes": [["right", "awk map: 41 MB", "mint"]]},
         ]},
        {"part": 2, "title": "The distinct keys must fit, not the lines",
         "chips": ["`HashMap<String, Long>`", "111 bytes for each entry", "50 million keys: over 5 GB"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "HashMemoryDemo.kt", "lines": cut("hash run_demo",
             "val keys = 1_000_000",
             "val counts = HashMap<String, Long>()",
             "for (i in 0 until keys) counts.merge(",
             "  \"/v1/payments/pay_%07d\".format(i),",
             "  1L, Long::plus)",
             "1,000,000 distinct 24-byte paths:",
             "  about 111 MB of heap,",
             "  111 bytes per entry")},
         "beats": [
             {"say": "Only the distinct keys must fit in memory. A count by status code needs five trays.",
              "mark": ["tray"], "notes": [["top", "status codes: 5 trays", "plain"]]},
             {"say": "A count by raw path needs one tray for each payment page. This log has 351,305 distinct paths.",
              "voice": "A count by raw path needs one tray for each payment page. This log has three hundred fifty-one thousand three hundred five distinct paths.",
              "mark": ["box"], "notes": [["top", "351,305 distinct paths", "plain"]]},
             {"say": "On the JVM, an entry costs more than its key. The demo counts one million paths of 24 bytes in a `HashMap`.",
              "voice": "On the J V M, an entry costs more than its key. The demo counts one million paths of twenty-four bytes in a hash map.",
              "mark": ["tray"], "line": [0, 1, 2, 3, 4]},
             {"say": "The map took 111 MB of heap: 111 bytes for each entry. At that rate, 50 million idempotency keys need more than 5 GB.",
              "voice": "The map took one hundred eleven megabytes of heap: one hundred eleven bytes for each entry. At that rate, fifty million idempotency keys need more than five gigabytes.",
              "mark": ["tray"], "line": [5, 6, 7], "notes": [["right", "111 bytes for each entry", "danger"]]},
         ]},
        {"part": 2, "title": "A 64 MB heap dies with no warning",
         "chips": ["`-Xmx64m`", "`OutOfMemoryError` after 616,799 to 616,920", "No slowdown first"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "HashMemoryDemo.kt and its output", "lines": cut("hash run_demo",
             "while (true) {",
             "  counts.merge(\"/v1/payments/pay_%07d\"",
             "    .format(i), 1L, Long::plus)",
             "  i++",
             "}",
             "-Xmx64m: OutOfMemoryError after",
             "  616,920 distinct paths",
             "  (Java heap space)")},
         "beats": [
             {"say": "Now the demo starts a second JVM with a heap of 64 MB. It adds new paths until the heap is full.",
              "voice": "Now the demo starts a second J V M with a heap of sixty-four megabytes. It adds new paths until the heap is full.",
              "mark": ["leo"], "line": [0, 1, 2, 3]},
             {"say": "Make a guess: how many paths fit? It failed with `OutOfMemoryError` after 616,799 to 616,920 paths.",
              "voice": "Make a guess: how many paths fit? It failed with an out of memory error after about six hundred seventeen thousand paths.",
              "mark": ["tray"], "line": [5, 6, 7], "set": {"tray": {"total": "OOM", "bad": True}},
              "notes": [["top", "OutOfMemoryError at about 617,000", "danger"]]},
             {"say": "It did not slow down first. The map must hold each distinct key until the last line.",
              "mark": ["tray"], "set": {"tray": {"total": "OOM", "bad": True}}},
             {"say": "The usual mistake: a test on one day has a few hundred thousand keys. A year has tens of millions.",
              "mark": ["box"], "set": {"tray": {"total": "OOM", "bad": True}}, "notes": [["top", "tested on one day", "danger"]]},
             {"say": "The job dies near the end, after most of the work.",
              "mark": ["tray"], "set": {"tray": {"total": "OOM", "bad": True}}},
         ]},
        {"part": 2, "title": "The lab counter stops before it overflows",
         "chips": ["`HashCounter.add`", "A new key costs `entryBytes`", "Over budget: throw, change nothing"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "HashCounter.kt", "lines": cut("hc",
             "val seen = counts[key]",
             "if (seen != null) {",
             "  counts[key] = seen + 1",
             "  return",
             "val cost = entryBytes(key)",
             "if (bytesUsed + cost > budgetBytes) throw",
             "bytesUsed += cost",
             "counts[key] = 1")},
         "beats": [
             {"say": "In the lab, you write a hash counter with a memory budget. First, it looks the key up.",
              "mark": ["tray"], "line": [0]},
             {"say": "A key that it saw before costs nothing. Only its count goes up.",
              "mark": ["tray"], "line": [1, 2, 3], "set": {"tray": {"total": "+1"}}},
             {"say": "A new key costs a round one hundred bytes plus the bytes of the key. The check comes before each change.",
              "mark": ["tray"], "line": [4, 5]},
             {"say": "Over the budget, it throws and changes nothing. If the distinct keys do not fit, what then?",
              "mark": ["leo"], "line": [5, 6, 7], "notes": [["top", "over budget: throw", "danger"]]},
         ]},
        # ================= part 4: external merge sort (the turn)
        {"part": 3, "title": "Leo sorts armfuls into stacks: the runs",
         "chips": ["Phase 1: `writeRuns`", "4 MB buffer: 73 runs", "Each run goes to disk"],
         "show": BASE, "set": START, "links": NO_PIPE,
         "code": {"title": "ExternalSort.kt", "lines": cut("ext",
             "fun writeRuns(keys: Sequence<String>)",
             "  : List<Path> =",
             "  keys.chunked(runSize)",
             "    .map { batch -> store.write(",
             "      batch.sorted().asSequence()) }",
             "    .toList()")},
         "beats": [
             {"say": "So Leo changes the plan. He takes an armful of receipts that fits his desk, and he sorts it.",
              "mark": ["leo"], "line": [2], "move": [[B, "req", 0]]},
             {"say": "He puts the sorted stack aside on the pile. In the code, that sorted file is a run.",
              "mark": ["pile"], "line": [3, 4], "set": {"pile": {"receipts": 2}},
              "move": [[C, "write", 0], [C, "write", 600]], "notes": [["top", "a run: one sorted stack", "sand"]]},
             {"say": "The sort keeps only one buffer of lines in memory, and it writes each run to a temporary file.",
              "mark": ["pile"], "line": [2, 3, 4, 5], "set": {"pile": {"receipts": 3}}},
             {"say": "With a buffer of 4 MB, the 46 MB of paths made 73 runs.",
              "voice": "With a buffer of four megabytes, the forty-six megabytes of paths made seventy-three runs.",
              "mark": ["pile"], "set": {"pile": {"receipts": 5}}, "move": [[C, "write", 0], [C, "write", 300], [C, "write", 600]],
              "notes": [["right", "73 runs on the disk", "plain"]]},
         ]},
        {"part": 3, "title": "The merge always takes the smallest top receipt",
         "chips": ["Phase 2: `mergeGroup`", "A priority queue of top lines", "One line in memory for each run"],
         "show": BASE, "set": dict(START, pile={"receipts": 5}), "links": NO_PIPE,
         "code": {"title": "ExternalSort.kt", "lines": cut("ext",
             "val readers = runs.map { store.open(it) }",
             "val heads = PriorityQueue<Pair<String, Int>>",
             "readers.forEachIndexed { i, r ->",
             "  r.next()?.let { heads += it to i } }",
             "val (line, i) = heads.poll()",
             "yield(line)",
             "readers[i].next()?.let { heads += it to i }")},
         "beats": [
             {"say": "Now Leo merges. He looks at the top receipt of each stack, and he takes the smallest.",
              "mark": ["leo"], "line": [0, 1], "move": [[C, "write", 0, "back"], [C, "write", 400, "back"]]},
             {"say": "Equal paths now come one after another, so he counts them as they pass.",
              "mark": ["tray"], "move": [[T, "req", 0]], "set": {"tray": {"total": "100759"}}},
             {"say": "A priority queue always gives back its smallest item. It holds the first line of each open run.",
              "mark": ["pile"], "line": [1, 2, 3], "notes": [["top", "a queue of top lines", "plain"]]},
             {"say": "Take the smallest line, write it, and refill from its run. In the code, this is an external merge sort.",
              "mark": ["pile"], "line": [4, 5, 6], "notes": [["top", "external merge sort", "sand"]]},
             {"say": "Here the picture breaks. Leo sees all the stacks at once, but a program holds only one line from each open run.",
              "mark": ["leo"], "notes": [["right", "one line for each run", "plain"]]},
         ]},
        {"part": 3, "title": "The fan-in decides how many passes",
         "chips": ["`mergePasses`, `--batch-size`", "Fan-in 64: 74 files; 2: 144", "A small fan-in writes more"],
         "show": BASE, "set": dict(START, pile={"receipts": 5}), "links": NO_PIPE,
         "code": {"title": "ExternalSort.kt and GNU sort", "lines": cut("ext box4",
             "while (left > 1) {",
             "  left = (left + fanIn - 1) / fanIn",
             "  passes++",
             "}",
             "batch-size 16: 77 temporary files",
             "batch-size 64: 74 temporary files",
             "batch-size 2: 144 temporary files")},
         "beats": [
             {"say": "The number of runs that one merge reads at once is the fan-in. Each round over all the data is a pass.",
              "mark": ["pile"], "line": [0, 1, 2], "notes": [["top", "fan-in: runs in one merge", "sand"]]},
             {"say": "A pass turns r runs into r divided by the fan-in, rounded up. 100 GB with a buffer of 1 GB gives 100 runs.",
              "voice": "A pass turns R runs into R divided by the fan-in, rounded up. One hundred gigabytes with a buffer of one gigabyte gives one hundred runs.",
              "mark": ["pile"], "line": [1]},
             {"say": "A fan-in of 16 needs two merge passes: 100 runs, then 7, then 1.",
              "voice": "A fan-in of sixteen needs two merge passes: one hundred runs, then seven, then one.",
              "mark": ["pile"], "line": [1, 2], "notes": [["right", "100, then 7, then 1", "plain"]]},
             {"say": "GNU sort does this alone. Make a guess: which fan-in writes the most temporary files?",
              "mark": ["leo"]},
             {"say": "With 73 runs, a fan-in of 64 wrote 74 files, and 16 wrote 77. A fan-in of 2 wrote 144.",
              "voice": "With seventy-three runs, a fan-in of sixty-four wrote seventy-four files, and sixteen wrote seventy-seven. A fan-in of two wrote one hundred forty-four.",
              "mark": ["pile"], "line": [4, 5, 6], "notes": [["right", "fan-in 2: 144 files", "danger"]]},
         ]},
        {"part": 3, "title": "A sort trades disk passes for memory",
         "chips": ["`sort -S 4M`", "6.8 MB against 300 MB", "Slower as the input grows"],
         "callout": ["insight", "Rule", "Count the distinct keys first. If they do not fit, sort."],
         "show": BASE, "set": dict(START, pile={"receipts": 5}), "links": NO_PIPE,
         "code": {"title": "in the lab box", "lines": cut("box4",
             "/usr/bin/time -f '%M KB max memory, %e s'",
             "  sort -S 4M -T /tmp/runs paths.txt",
             "6836 KB max memory, 0.44 s",
             "/usr/bin/time -f '%M KB max memory, %e s'",
             "  sort -T /tmp/runs paths.txt",
             "299604 KB max memory, 0.18 s")},
         "beats": [
             {"say": "With the buffer of 4 MB, the sort used 6.8 MB of memory. It took 0.43 to 0.44 seconds.",
              "voice": "With the buffer of four megabytes, the sort used six point eight megabytes of memory. It took zero point four three to zero point four four seconds.",
              "mark": ["pile"], "line": [0, 1, 2], "notes": [["top", "6.8 MB, and no failure", "mint"]]},
             {"say": "With its own buffer, it used 300 MB and wrote no temporary file. It took 0.17 to 0.19 seconds.",
              "voice": "With its own buffer, it used three hundred megabytes and wrote no temporary file. It took zero point one seven to zero point one nine seconds.",
              "mark": ["leo"], "line": [3, 4, 5], "set": {"pile": {"receipts": 0}}},
             {"say": "So the sort trades disk passes for memory. It gets slower as the input grows, but it does not fail.",
              "mark": ["pile"], "set": {"pile": {"receipts": 5}, "tray": {"total": "100759"}},
              "notes": [["top", "slower, never out of memory", "mint"]]},
             {"say": "Also set `LC_ALL=C`. The help of `sort` says that it gives the traditional order of byte values.",
              "voice": "Also set L C all to C. The help of sort says that it gives the traditional order of byte values.",
              "mark": ["leo"]},
             {"say": "But where does the time of the whole pipeline go?",
              "mark": ["watch"]},
         ]},
        # ================= part 5: find the slow stage
        {"part": 4, "title": "The UTF-8 sort is the slow stage",
         "chips": ["Time one stage more each run", "UTF-8 5.38 to 5.63 s; C 0.96 to 1.03 s", "About 5 times as slow"],
         "show": BASE, "set": dict(START, tray={"total": "100759"}, watch={"value": .1}), "links": NO_PIPE,
         "code": {"title": "in the lab box, the first run", "lines": cut("box5",
             "time (cat access.log > /dev/null)",
             "0.079 s",
             "0.515 s",
             "5.424 s",
             "0.960 s",
             "1.156 s")},
         "beats": [
             {"say": "Ivy times the pipeline one stage longer at a time. Make a guess: which stage is the slowest?",
              "mark": ["watch"], "set": {"watch": {"value": .1}}},
             {"say": "The read takes a tenth of a second, because the file is in the page cache. The field takes about half a second.",
              "mark": ["watch"], "line": [0, 1, 2], "move": [[A, "req", 0]], "set": {"watch": {"value": .15}},
              "notes": [["left", "cat: 0.08 to 0.10 s", "plain"]]},
             {"say": "In a UTF-8 locale, the sort takes 5.38 to 5.63 seconds.",
              "voice": "In a U T F eight locale, the sort takes five point three eight to five point six three seconds.",
              "mark": ["leo"], "line": [3], "set": {"watch": {"value": .9}}, "notes": [["top", "UTF-8 sort: 5.38–5.63 s", "danger"]]},
             {"say": "With `LC_ALL=C`, the sort takes 0.96 to 1.03 seconds, about five times faster. The full pipeline takes about 1.15 seconds.",
              "voice": "With L C all set to C, the sort takes about one second, about five times faster. The full pipeline takes about one point one five seconds.",
              "mark": ["watch"], "line": [4, 5], "set": {"watch": {"value": .2}}, "notes": [["top", "LC_ALL=C: 0.96 to 1.03 s", "mint"]]},
         ]},
        {"part": 4, "title": "A laptop beat seven Hadoop machines",
         "chips": ["`find | xargs -P4 | mawk`", "12 seconds against 26 minutes", "One machine has limits"],
         "show": ["laptop", "rack", "watch"], "set": {"watch": {"value": .2}}, "links": NO_PIPE,
         "code": {"title": "Drake and Hayden, 2014", "lines": cut("text",
             "7 c1.medium",
             "1.75 GB in 26 minutes",
             "3.46 GB in about 12 seconds",
             "about 270 MB per second",
             "235 times faster",
             "26 minutes against 12 seconds",
             "about 130 times")},
         "beats": [
             {"say": "In 2014, Tom Hayden counted chess results with Hadoop on 7 machines. He counted about 1.75 GB in 26 minutes.",
              "voice": "In twenty fourteen, Tom Hayden counted chess results with Hadoop on seven machines. He counted about one point seven five gigabytes in twenty-six minutes.",
              "mark": ["rack"], "line": [0, 1], "notes": [["right", "Hadoop: 26 minutes", "plain"]]},
             {"say": "Adam Drake used `find`, `xargs` and `mawk` on his laptop. He counted 3.46 GB in about 12 seconds.",
              "voice": "Adam Drake used find, X args and M awk on his laptop. He counted three point four six gigabytes in about twelve seconds.",
              "mark": ["laptop"], "line": [2, 3], "notes": [["left", "laptop: about 12 s", "mint"]]},
             {"say": "His pipeline ran at the speed of his disk. It kept three counters in a hash map, and it never sorted.",
              "mark": ["laptop"], "line": [3]},
             {"say": "His headline says 235 times faster, with an assumption of linear scale. The raw times give about 130 times, on twice the data.",
              "voice": "His headline says two hundred thirty-five times faster, with an assumption of linear scale. The raw times give about one hundred thirty times, on twice the data.",
              "mark": ["watch"], "line": [4, 5, 6]},
             {"say": "One machine stops when the input is larger than its disks, or the job misses its deadline. A job of hours must also survive a lost machine.",
              "mark": ["rack"], "notes": [["right", "then: many machines", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and the lab box", "14 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("text box1 task run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.batch.l02.demo.WriteLogDemoKt",
             "docker compose -f env/labbox.yml run --rm box",
             "./gradlew :sim:test --tests 'sfz.batch.l02.*'",
             "14 tests completed, 14 failed",
             "labs/sim/src/main/kotlin/sfz/batch/l02/Pipeline.kt",
             "labs/sim/src/main/kotlin/sfz/batch/l02/HashCounter.kt",
             "labs/sim/src/main/kotlin/sfz/batch/l02/ExternalSort.kt",
             "./gradlew :sim:test --tests 'sfz.batch.l02.*'",
             "...sorting and hashing give the same counts,",
             "BUILD SUCCESSFUL in 9s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, write the log with the demo, and start the lab box.",
              "voice": "Now do it on your own computer. From the labs folder, write the log with the demo, and start the lab box.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `field` and `countAdjacent`, then `add` of the hash counter. Then write `mergePasses`, `writeRuns` and `mergeGroup`.",
              "voice": "Write field and count adjacent, then add of the hash counter. Then write merge passes, write runs and merge group.",
              "line": [5, 6, 7]},
             {"say": "Run the tests again. With the reference answer, all 14 passed in 9 seconds.",
              "voice": "Run the tests again. With the reference answer, all fourteen passed in nine seconds.",
              "line": [8, 9, 10]},
             {"say": "The last test runs both counters on 200,000 lines. Only the sort fits in the small memory.",
              "voice": "The last test runs both counters on two hundred thousand lines. Only the sort fits in the small memory.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Back at the desk, the count takes a second",
         "chips": ["Hash a few keys, sort many", "Distinct keys times 100 bytes", "A sample of one day"],
         "show": BASE, "set": dict(START, tray={"total": "100759"}, pile={"receipts": 2}, watch={"value": .2}), "links": NO_PIPE,
         "code": {"title": "the worked example", "lines": cut("worked",
             "val distinct = 80_000_000L",
             "val perEntry = 111 - 24 + 36",
             "val heap = distinct * perEntry",
             "// 9,840,000,000 bytes: about 10 GB",
             "cut -d, -f4 bank_file.csv",
             "  | LC_ALL=C sort -S 256M -T /big/disk",
             "  | uniq -d > twice.txt")},
         "beats": [
             {"say": "The next morning, Leo sorts in byte order, and Ivy has the five busiest paths in about a second.",
              "mark": ["tray"], "move": [[A, "req", 0], [B, "req", 400], [T, "req", 800]], "notes": [["top", "five paths in 1 s", "mint"]]},
             {"say": "Now a bank sends a file of 80 million payments, each with an idempotency key of 36 characters. Which payments came twice?",
              "voice": "Now a bank sends a file of eighty million payments, each with an idempotency key of thirty-six characters. Which payments came twice?",
              "mark": ["box"], "line": [0]},
             {"say": "A hash map needs about 10 GB, and the heap is 4 GB. So sort the keys, and `uniq -d` prints each key that comes twice.",
              "voice": "A hash map needs about ten gigabytes, and the heap is four gigabytes. So sort the keys, and unique dash D prints each key that comes twice.",
              "mark": ["pile"], "line": [1, 2, 3, 4, 5, 6], "notes": [["right", "10 GB of map: sort", "plain"]]},
             {"say": "In your code, look for the next `HashMap`. Multiply its distinct keys by about 100 bytes, and compare that with the heap.",
              "voice": "In your code, look for the next hash map. Multiply its distinct keys by about one hundred bytes, and compare that with the heap.",
              "mark": ["tray"], "line": [2], "notes": [["top", "distinct keys times bytes", "sand"]]},
             {"say": "And set `LC_ALL=C` on each sort of a script.",
              "voice": "And set L C all to C on each sort of a script.",
              "mark": ["leo"], "line": [5]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "during"}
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
            if re.search(r"\boh\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: say zero, not oh")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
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


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
