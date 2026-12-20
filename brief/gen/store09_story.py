#!/usr/bin/env python3
"""The story video of store-09, "Query execution: iterators, joins and vectors": writes content/story/store-09.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store09_stage.py): the same office, Mia's
report job, the partner API, the merchant list, Ben's coat rail and the stopwatch, and it plays alone.

The plan:
- The place: your payments service at night. Mia's report job reads payments from a partner API, page by page, with a next cursor; the merchant list holds 1,000 shops.
- The people: Mia runs the report job (the executor). Ben is the cloakroom clerk with the coat rails (the hash table).
- The stake: the report must name the shop of each payment, and the plain join takes 2.2 to 2.8 seconds for one query.
- Steps 1 to 4 (part 1): a plan is a tree of operators with open, next and close; a sequence diagram of LIMIT 5 that pulls rows 1 to 62 and stops; the output (57 removed, 62 read, 100,000 without the limit); a sort is a pipeline breaker.
- Steps 5 to 7 (part 2): the plain nested loop (NestedLoopJoin of the lab), loops=1000, 99,900,000 rows removed, 2.2 to 2.8 s; multiply rows by loops; the index nested loop with 10 lookups.
- Steps 8 to 11 (part 3): Ben hangs the 1,000 merchants on his rails (HashJoin.open, 48 kB), each payment sends him to one rail (HashJoin.next, 14 to 18 ms); a sequence diagram of build before probe; the limits: an equal sign only, work_mem times hash_mem_multiplier, 4 batches with 256 kB; the merge join with its sort on disk.
- Steps 12 to 14 (part 4): a page size of 1 pays a call for each payment (Filter.next and the expression tree of VectorDemo); pages of 1,024 values (BatchFilter); the output of VectorDemo: 6.16, 0.80 and 0.25 ns a row; MonetDB/X100 and DuckDB.
- Steps 15 and 16 (part 5): a compiled query writes the plain loop; HyPer; the JIT of PostgreSQL 18 with LLVM: off 7.2 to 8.0 ms, on 17.3 to 20.4 ms, with optimization 55 to 73 ms of which 48 to 66 ms compile; PostgreSQL 19 has jit off by default; batches against compiled code.
- Step 17: how to do it: Docker and psql for the boxes, the lab tests (11 fail, then 11 pass), VectorDemo.
- The first fix that fails: one index lookup for each payment. It fits 10 payments, not a report of 100,000.
- The turn: Ben hangs the shops one time, and each payment goes to one rail: each side is read one time. Then a page of 1,024 values cuts the cost of each call.
- The real thing: Operators.kt and Vectors.kt of the lab, VectorDemo.kt, and the EXPLAIN ANALYZE output of the psql boxes, in code panels.
- The cost or the limit: the hash table needs memory and an equal sign, and it spills to files; a batch helps only over millions of rows; a compile costs 48 to 66 ms; no executor fixes a bad plan.
- The return: the next night, the report names each shop in 14 to 18 ms. In your code, look for a large loops on the inner node of EXPLAIN ANALYZE, and for Batches above 1 on a Hash node.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store09_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "store-09"         # the measured runs of the lesson
OWN = Path(__file__).parent / "runs" / "store-09-own"  # the lab tests, run for this video
LESSON = json.loads((ROOT / "content/lessons/store-09.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "ops": (LAB / "solution/kotlin/sfz/store/l09/Operators.kt").read_text(),
    "vec": (LAB / "solution/kotlin/sfz/store/l09/Vectors.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/store/l09/demo/VectorDemo.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the lab gives it, from the labs folder
    "task": "cd labs && ./gradlew :internals:test --tests 'sfz.store.l09.*'",
}
for d in (RUN, OWN):
    if d.exists():
        for f in d.glob("*.txt"):
            SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


MA, MM, RA, RM = "ma", "mm", "ra", "rm"
BASE = ["mia", "api", "shops", "rail", "watch"]
WITH_BEN = BASE + ["ben"]
QUIET = {MM: "hide", RA: "hide", RM: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Ben himself, next to his coat rail (the clerk who builds the hash table)
things["ben"] = {"kind": "Person", "at": [-16, 9], "phone": None, "name": "Ben",
                 "opts": {"face": "right", "shirt": "green", "skin": "deep"}}

SEQ_PULL = seq(["Limit", "Filter", "Scan"], [
    {"from": "Limit", "to": "Filter", "label": "next()"},
    {"from": "Filter", "to": "Scan", "label": "next(): rows 1 to 19 fail"},
    {"from": "Scan", "to": "Filter", "label": "row 20", "kind": "reply"},
    {"from": "Filter", "to": "Limit", "label": "row 20", "kind": "reply"},
    {"from": "Limit", "to": "Filter", "label": "next(), four more times"},
    {"from": "Filter", "to": "Scan", "label": "next(): rows 21 to 62"},
    {"from": "Filter", "to": "Limit", "label": "row 62, the fifth", "kind": "reply"},
    {"from": "Limit", "to": "Limit", "label": "5 rows: stop"},
], label="LIMIT 5 pulls rows from the filter, the filter pulls from the scan, and the pull stops after row 62")

SEQ_HASH = seq(["Aggregate", "Hash Join", "Merchants", "Payments"], [
    {"from": "Aggregate", "to": "Hash Join", "label": "next()"},
    {"from": "Hash Join", "to": "Merchants", "label": "next(), 1,000 times"},
    {"from": "Merchants", "to": "Hash Join", "label": "1,000 rows: the table", "kind": "reply"},
    {"from": "Hash Join", "to": "Payments", "label": "next()"},
    {"from": "Payments", "to": "Hash Join", "label": "one payment", "kind": "reply"},
    {"from": "Hash Join", "to": "Hash Join", "label": "look up merchant_id"},
    {"from": "Hash Join", "to": "Aggregate", "label": "payment + shop", "kind": "reply"},
    {"from": "Aggregate", "to": "Hash Join", "label": "next(), again"},
], label="A hash join reads all merchants into its table before it pulls the first payment")

STORY = {
    "slug": "store-09", "lesson": "store-09", "section": 0,
    "title": "One report, two lists, one coat rail: how a database runs a plan",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a plan pulls one row at a time
        {"part": 0, "title": "Mia's report job pulls payments page by page",
         "chips": ["A partner API with a `next` cursor", "A page only when the job needs it", "The report must name each shop"],
         "show": BASE, "links": dict(QUIET), "set": {"watch": {"value": .1}},
         "code": {"title": "psql", "lines": cut("box0",
             "SELECT id, amount_cents FROM payments",
             "  WHERE amount_cents > 90000 LIMIT 5;")},
         "beats": [
             {"say": "It is night at your payments service. Mia runs the report job, and it reads payments from a partner API.",
              "voice": "It is night at your payments service. Mia runs the report job, and it reads payments from a partner A P I.",
              "mark": ["mia"], "notes": [["top", "Mia: the report job", "sand"]]},
             {"say": "The API gives the payments page by page, with a `next` cursor. Mia asks for a page only when the job needs more.",
              "voice": "The A P I gives the payments page by page, with a next cursor. Mia asks for a page only when the job needs more.",
              "mark": ["api"], "move": [[MA, "req", 0], [MA, "back", 900, "back"]]},
             {"say": "Tonight the report must also name the shop of each payment. The merchant list holds 1,000 shops.",
              "voice": "Tonight the report must also name the shop of each payment. The merchant list holds one thousand shops.",
              "mark": ["shops"], "links": {MM: "solid"}, "notes": [["right", "1,000 merchants", "sand"]]},
             {"say": "Before the shops, take one small job: the first 5 payments over 90000 cents.",
              "voice": "Before the shops, take one small job: the first five payments over ninety thousand cents.",
              "mark": ["api"], "line": [0, 1]},
             {"say": "In the code, the partner API is the table `payments`. Mia is the executor, the part of PostgreSQL that runs a plan.",
              "voice": "In the code, the partner A P I is the table of payments. Mia is the executor, the part of Postgres that runs a plan.",
              "mark": ["mia"], "notes": [["top", "Mia: the executor", "sand"]]},
         ]},
        {"part": 0, "title": "Each operator pulls one row with next()",
         "chips": ["`open()`, `next()`, `close()`", "Scan, filter and limit: a tree", "No operator keeps a list"],
         "show": BASE, "links": dict(QUIET), "set": {"watch": {"value": .1}},
         "code": {"title": "Operators.kt", "lines": cut("ops",
             "interface Operator {",
             "    fun open()",
             "    fun next(): Row?",
             "    fun close()",
             "}",
             "val row = child.next() ?: return null",
             "if (predicate(row)) return row")},
         "beats": [
             {"say": "A plan is a tree of operators, and each operator does one job.",
              "mark": ["mia"], "notes": [["left", "a plan: a tree", "plain"]]},
             {"say": "Here, a scan reads payments, a filter keeps the rows over 90000, and a limit stops after 5.",
              "voice": "Here, a scan reads payments, a filter keeps the rows over ninety thousand, and a limit stops after five.",
              "mark": ["api"]},
             {"say": "Each operator has three calls. `open` gets it ready, `next` returns one row or null, and `close` frees what it holds.",
              "voice": "Each operator has three calls. Open gets it ready, next returns one row or null, and close frees what it holds.",
              "mark": ["mia"], "line": [0, 1, 2, 3, 4]},
             {"say": "An operator gets its input with `next` on its child. The filter calls the scan until a row passes.",
              "voice": "An operator gets its input with next on its child. The filter calls the scan until a row passes.",
              "mark": ["api"], "line": [5, 6], "move": [[MA, "req", 0], [MA, "back", 800, "back"]]},
             {"say": "No operator keeps a list of rows. This design is the iterator model, also called the Volcano model.",
              "mark": ["mia"], "notes": [["top", "the Volcano model", "sand"]]},
         ]},
        {"part": 0, "title": "LIMIT 5 stops the pull after row 62",
         "chips": ["The limit calls the filter", "Row 62 is the fifth match", "A sort reads to the end"],
         "flat": {"svg": SEQ_PULL},
         "beats": [
             {"say": "Here is the order, from top to bottom. The limit asks the filter for one row.",
              "n": 1, "hi": ["m0"]},
             {"say": "The filter asks the scan, again and again. Row 20 is the first payment over 90000.",
              "voice": "The filter asks the scan, again and again. Row twenty is the first payment over ninety thousand.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Row 20 goes up to the limit, and the next call starts the chain again.",
              "voice": "Row twenty goes up to the limit, and the next call starts the chain again.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Row 62 is the fifth match. The limit has its 5 rows, so it asks for nothing more.",
              "voice": "Row sixty-two is the fifth match. The limit has its five rows, so it asks for nothing more.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "The PostgreSQL docs call this a demand-pull pipeline. A row moves up only when the step above asks for it.",
              "voice": "The Postgres docs call this a demand-pull pipeline. A row moves up only when the step above asks for it.",
              "n": 8, "hi": ["m0", "m4"]},
         ]},
        {"part": 0, "title": "The scan read 62 rows, not 100,000",
         "chips": ["`EXPLAIN ANALYZE` on PostgreSQL 18.7", "62 rows read for `LIMIT 5`", "A sort reads all rows first"],
         "show": BASE, "links": dict(QUIET), "set": {"watch": {"value": .1}},
         "code": {"title": "Output on the test Mac", "lines": cut("box0 run_final_run0",
             " Limit (actual rows=5.00 loops=1)",
             "   ->  Seq Scan on payments",
             "     Filter: (amount_cents > 90000)",
             "     Rows Removed by Filter: 57",
             "",
             " Seq Scan on payments (actual rows=9999.00",
             "   Rows Removed by Filter: 90001")},
         "beats": [
             {"say": "Make a guess: how many rows does the scan read for these 5 payments?",
              "voice": "Make a guess: how many rows does the scan read for these five payments?",
              "mark": ["api"]},
             {"say": "On the test Mac, the scan returned 5 rows and removed 57. So it read 62 rows, and then it stopped.",
              "voice": "On the test Mac, the scan returned five rows and removed fifty-seven. So it read sixty-two rows, and then it stopped.",
              "mark": ["api"], "line": [0, 1, 2, 3], "move": [[MA, "back", 0, "back"]],
              "notes": [["left", "LIMIT 5: 62 rows read", "mint"]]},
             {"say": "Without the limit, the same scan read all 100,000 rows.",
              "voice": "Without the limit, the same scan read all one hundred thousand rows.",
              "mark": ["api"], "line": [5, 6], "move": [[MA, "heavy", 0, "back"]],
              "notes": [["left", "no limit: 100,000 rows", "danger"]]},
             {"say": "Kotlin gives the same difference. A sequence with `take(5)` stops after five matches, and a list builds each full list first.",
              "voice": "Kotlin gives the same difference. A sequence with take five stops after five matches, and a list builds each full list first.",
              "mark": ["mia"]},
             {"say": "But a sort must read all of its input before its first row. Such an operator is a pipeline breaker.",
              "mark": ["mia"], "notes": [["left", "a sort: a pipeline breaker", "danger"]]},
         ]},
        # ================= part 2: nested loop, each pair or one lookup
        {"part": 1, "title": "The plain join reads all payments 1,000 times",
         "chips": ["A nested loop join", "Outer side: 1,000 merchants", "Outer rows times inner rows"],
         "show": BASE, "links": {RA: "hide", RM: "hide"}, "set": {"watch": {"value": .1}},
         "code": {"title": "Operators.kt, NestedLoopJoin", "lines": cut("ops",
             "val r = right.next()",
             "if (r == null) {",
             "  outer = left.next() ?: return null",
             "  right.close()",
             "  right.open()",
             "  continue",
             "}",
             "comparisons++")},
         "beats": [
             {"say": "Now the real report. Each payment needs the name of its shop, so Mia must pair two lists.",
              "mark": ["shops"], "notes": [["right", "1,000 merchants", "sand"]]},
             {"say": "A join is an operator with two children, the outer side and the inner side.",
              "mark": ["mia"]},
             {"say": "The plain join is two loops. For each of the 1,000 merchants, the job reads all payments again.",
              "voice": "The plain join is two loops. For each of the one thousand merchants, the job reads all payments again.",
              "mark": ["shops"], "move": [[MM, "back", 0, "back"], [MA, "heavy", 700, "back"]],
              "notes": [["left", "inner side: all payments", "danger"]]},
             {"say": "In the code, this is a nested loop join. When the inner side runs out, it takes the next outer row and opens the inner side again.",
              "mark": ["mia"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Each comparison adds one to a count. Make a guess: how many pairs does this join compare?",
              "mark": ["api"], "line": [7]},
         ]},
        {"part": 1, "title": "100 million pairs to keep 100,000 rows",
         "chips": ["`loops=1000` on the inner scan", "99,900,000 rows removed", "2.2 to 2.8 seconds"],
         "show": BASE, "links": {RA: "hide", RM: "hide"}, "set": {"watch": {"value": .1}},
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_final_run1",
             "Nested Loop (actual rows=100000.00 loops=1)",
             "  Join Filter: (m.id = p.merchant_id)",
             "  Rows Removed by Join Filter: 99900000",
             "  ->  Seq Scan on merchants m",
             "  ->  Seq Scan on payments p",
             "      (actual rows=100000.00 loops=1000)",
             "Execution Time: 2405.268 ms")},
         "beats": [
             {"say": "PostgreSQL put the 1,000 merchants outside and scanned the payments 1,000 times. It printed `loops=1000`.",
              "voice": "Postgres put the one thousand merchants outside and scanned the payments one thousand times. It printed loops equals one thousand.",
              "mark": ["api"], "line": [3, 4, 5], "move": [[MA, "heavy", 0, "back"], [MA, "heavy", 900, "back"]]},
             {"say": "It compared 100 million pairs to keep 100,000. The filter removed 99,900,000 of them.",
              "voice": "It compared one hundred million pairs to keep one hundred thousand. The filter removed ninety-nine million nine hundred thousand of them.",
              "mark": ["api"], "line": [1, 2], "notes": [["left", "99,900,000 rows removed", "danger"]]},
             {"say": "Five runs on the test Mac took 2.2 to 2.8 seconds for this one join.",
              "voice": "Five runs on the test Mac took two point two to two point eight seconds for this one join.",
              "mark": ["watch"], "line": [6], "set": {"watch": {"value": .9}}, "notes": [["top", "2.2 to 2.8 s", "danger"]]},
             {"say": "Read the counts with one rule. EXPLAIN gives an average for each run, so multiply rows by loops.",
              "voice": "Read the counts with one rule. Explain gives an average for each run, so multiply rows by loops.",
              "mark": ["api"], "line": [5], "set": {"watch": {"value": .9}}},
             {"say": "So Mia tries a first fix: one quick lookup for each payment.",
              "mark": ["shops"], "set": {"watch": {"value": .9}}},
         ]},
        {"part": 1, "title": "An index lookup is fast for 10 payments",
         "chips": ["The index nested loop join", "`loops=10`, 10 index searches", "Good only for a small outer side"],
         "show": BASE, "links": {RA: "hide", RM: "hide"}, "set": {"watch": {"value": .1}},
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_final_run1",
             "Nested Loop (actual rows=10.00 loops=1)",
             "  ->  Index Scan using payments_pkey",
             "        Index Cond: (id <= 10)",
             "  ->  Index Scan using merchants_pkey",
             "        (actual rows=1.00 loops=10)",
             "        Index Cond: (id = p.merchant_id)",
             "        Index Searches: 10")},
         "beats": [
             {"say": "With a B+tree index on the merchant id, the inner side gets cheap. Each payment costs one index lookup of a few pages.",
              "voice": "With a B plus tree index on the merchant id, the inner side gets cheap. Each payment costs one index lookup of a few pages.",
              "mark": ["shops"], "move": [[MM, "req", 0], [MM, "back", 800, "back"]], "notes": [["right", "a B+tree index", "plain"]]},
             {"say": "That plan is the index nested loop join. For 10 payments, PostgreSQL made 10 lookups.",
              "voice": "That plan is the index nested loop join. For ten payments, Postgres made ten lookups.",
              "mark": ["shops"], "line": [3, 5, 6]},
             {"say": "The inner line says rows 1 and loops 10. Rows times loops gives 10 merchant rows in total.",
              "voice": "The inner line says rows one and loops ten. Rows times loops gives ten merchant rows in total.",
              "mark": ["shops"], "line": [4]},
             {"say": "For a small outer side, this is the best plan. A nested loop also works for any condition, also without an equal sign.",
              "mark": ["mia"], "notes": [["top", "best for few outer rows", "mint"]]},
             {"say": "But the report reads all 100,000 payments: one lookup for each of them. Mia needs a different idea.",
              "voice": "But the report reads all one hundred thousand payments: one lookup for each of them. Mia needs a different idea.",
              "mark": ["mia"], "notes": [["top", "first fix: too many lookups", "danger"]]},
         ]},
        # ================= part 3: hash join, build once, probe each row
        {"part": 2, "title": "Ben hangs each shop on a rail, once",
         "chips": ["A hash join: the build phase", "1,000 merchants in 48 kB", "The build side blocks"],
         "show": BASE, "links": {MM: "hide", RA: "hide"}, "set": {"watch": {"value": .1}},
         "code": {"title": "Operators.kt, HashJoin", "lines": cut("ops",
             "override fun open() {",
             "  build.open()",
             "  while (true) {",
             "    val row = build.next() ?: break",
             "    val k = row[buildKey] ?: continue",
             "    table.getOrPut(k) { mutableListOf() }...",
             "  }",
             "  probe.open()")},
         "beats": [
             {"say": "Mia calls Ben, the cloakroom clerk. Ben hangs coats on rails by the last digit of the ticket.",
              "mark": ["ben"], "add": ["ben"], "notes": [["right", "Ben: the cloakroom clerk", "sand"]]},
             {"say": "Ben takes the 1,000 merchants one time, and he hangs each one on the rail of its last digit.",
              "voice": "Ben takes the one thousand merchants one time, and he hangs each one on the rail of its last digit.",
              "mark": ["rail"], "move": [[RM, "write", 0], [RM, "write", 500], [RM, "write", 1000]],
              "notes": [["top", "the rails: a hash table", "sand"]]},
             {"say": "In the code, the rails are a hash table, and this phase is the build phase of a hash join.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "No payment comes out before the rails are full. So the build side is a pipeline breaker too.",
              "mark": ["shops"], "line": [7], "notes": [["right", "build: all merchants first", "plain"]]},
             {"say": "On the test Mac, the table of 1,000 merchants took 48 kB.",
              "voice": "On the test Mac, the table of one thousand merchants took forty-eight kilobytes.",
              "mark": ["rail"], "notes": [["top", "1,000 merchants: 48 kB", "mint"]]},
         ]},
        {"part": 2, "title": "Each payment sends Ben to one rail",
         "chips": ["The probe phase", "Each side is read one time", "The table must fit in memory"],
         "show": WITH_BEN, "links": {MM: "hide", RM: "hide"}, "set": {"watch": {"value": .1}},
         "code": {"title": "Operators.kt, HashJoin", "lines": cut("ops",
             "override fun next(): Row? {",
             "  while (true) {",
             "    if (matches.hasNext())",
             "      return matches.next() + probeRow!!",
             "    val p = probe.next() ?: return null",
             "    probeRow = p",
             "    matches = p[probeKey]?.let { table[it] }",
             "  }")},
         "beats": [
             {"say": "Now the payments come, one at a time. Each payment sends Ben to one rail, not along each coat.",
              "mark": ["rail"], "move": [[RA, "req", 0], [RA, "req", 500], [RA, "req", 1000]]},
             {"say": "That is a probe. The join pulls one payment, looks up its merchant id, and returns each match.",
              "mark": ["api"], "line": [4, 5, 6], "notes": [["left", "probe: each payment, one time", "plain"]]},
             {"say": "One payment can match many coats, so the join keeps an iterator of the matches.",
              "mark": ["rail"], "line": [2, 3]},
             {"say": "Make a guess: how long does this join take, against 2.2 seconds for the two loops?",
              "voice": "Make a guess: how long does this join take, against two point two seconds for the two loops?",
              "mark": ["watch"]},
             {"say": "Three runs took 14 to 18 ms. Each side was read one time.",
              "voice": "Three runs took fourteen to eighteen milliseconds. Each side was read one time.",
              "mark": ["watch"], "set": {"watch": {"value": .15}}, "notes": [["top", "14 to 18 ms", "mint"]]},
         ]},
        {"part": 2, "title": "The build ends before the first match",
         "chips": ["Build, then probe", "The probe side streams", "The build side is a pipeline breaker"],
         "flat": {"svg": SEQ_HASH},
         "beats": [
             {"say": "Here is the same order in the real plan. The aggregate, the sum, asks the hash join for its first row.",
              "n": 1, "hi": ["m0"]},
             {"say": "Before it answers, the hash join reads all 1,000 merchants into its table.",
              "voice": "Before it answers, the hash join reads all one thousand merchants into its table.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Then it pulls the first payment and looks up its key in the table.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "The match goes up, and the next call pulls the next payment. The probe side streams.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "So the merchants wait in memory, and the payments pass one by one.",
              "n": 8, "hi": ["p:Merchants", "p:Payments"]},
         ]},
        {"part": 2, "title": "The rails need memory and an equal sign",
         "chips": ["`work_mem` times `hash_mem_multiplier`", "`Batches: 4` with 256 kB", "An equal sign only"],
         "show": WITH_BEN, "links": {MM: "hide"}, "set": {"watch": {"value": .15}},
         "code": {"title": "Output on the test Mac", "lines": cut("box2 run_final_run2",
             "Hash Cond: (p.merchant_id = m.id)",
             "  Batches: 1  Memory Usage: 48kB",
             "Hash Cond: (p.id = r.payment_id)",
             "  Batches: 1  Memory Usage: 1663kB",
             "SET work_mem = '256kB';",
             "  Batches: 4  Memory Usage: 483kB",
             "Sort Method: external sort  Disk: 2552kB")},
         "beats": [
             {"say": "The rails have two limits. A hash table finds key 17, but it cannot find the keys below 17.",
              "voice": "The rails have two limits. A hash table finds key seventeen, but it cannot find the keys below seventeen.",
              "mark": ["rail"], "line": [0], "notes": [["top", "an equal sign only", "danger"]]},
             {"say": "The table also needs memory. PostgreSQL 18 gives it `work_mem` times `hash_mem_multiplier`: 4MB times 2 on the test server.",
              "voice": "The table also needs memory. Postgres eighteen gives it work mem times hash mem multiplier: four megabytes times two on the test server.",
              "mark": ["rail"], "line": [1], "notes": [["top", "memory: 4MB times 2", "plain"]]},
             {"say": "A join of 30,000 refunds used one batch and 1663 kB.",
              "voice": "A join of thirty thousand refunds used one batch and one thousand six hundred sixty-three kilobytes.",
              "mark": ["rail"], "line": [2, 3]},
             {"say": "Then `work_mem` went down to 256 kB. The join cut both sides into 4 batches and wrote them to temporary files.",
              "voice": "Then work mem went down to two hundred fifty-six kilobytes. The join cut both sides into four batches and wrote them to temporary files.",
              "mark": ["rail"], "line": [4, 5], "notes": [["right", "a spill: Batches 4", "danger"]]},
             {"say": "The third method, the merge join, walks two sorted inputs. Forced here, it sorted the payments on disk and took 29 to 34 ms.",
              "voice": "The third method, the merge join, walks two sorted inputs. Forced here, it sorted the payments on disk and took twenty-nine to thirty-four milliseconds.",
              "mark": ["api"], "line": [6]},
         ]},
        # ================= part 4: batches, one call for 1,024 rows
        {"part": 3, "title": "Each call costs more than the check inside",
         "chips": ["Volcano: one `next()` for each row", "`amount > 9000`: under 1 ns", "The call is the cost"],
         "show": WITH_BEN, "links": dict(QUIET), "set": {"watch": {"value": .15}},
         "code": {"title": "VectorDemo.kt, row at a time", "lines": cut("demo",
             "override fun next(): Row? {",
             "  while (true) {",
             "    val r = child.next() ?: return null",
             "    if (predicate.eval(r) != 0L) return r",
             "  }",
             "}",
             "if (a.eval(r) > b.eval(r)) 1L else 0L")},
         "beats": [
             {"say": "The report is fast now, so Mia looks closer at one call. With a page size of 1, each payment pays for a full call.",
              "voice": "The report is fast now, so Mia looks closer at one call. With a page size of one, each payment pays for a full call.",
              "mark": ["api"], "move": [[MA, "req", 0], [MA, "back", 500, "back"], [MA, "req", 1000], [MA, "back", 1500, "back"]],
              "notes": [["left", "page size 1: many calls", "danger"]]},
             {"say": "The check `amount > 9000` takes less than one nanosecond. The work around it takes more.",
              "voice": "The check amount greater than nine thousand takes less than one nanosecond. The work around it takes more.",
              "mark": ["mia"], "line": [3]},
             {"say": "Each operator calls `next` on a child that it does not know. So the CPU cannot predict where the call goes.",
              "voice": "Each operator calls next on a child that it does not know. So the C P U cannot predict where the call goes.",
              "mark": ["mia"], "line": [2]},
             {"say": "The filter also walks a small tree of expression nodes for each row.",
              "mark": ["mia"], "line": [6]},
             {"say": "The lab demo adds up the amounts over 9000 of 10 million payments in memory. It runs one row for each call.",
              "voice": "The lab demo adds up the amounts over nine thousand of ten million payments in memory. It runs one row for each call.",
              "mark": ["watch"], "notes": [["top", "10 million payments", "plain"]]},
         ]},
        {"part": 3, "title": "A page of 1,024 values needs one call",
         "chips": ["`nextBatch()` returns 1,024 values", "One loop, no calls inside", "Helps over millions of rows"],
         "show": WITH_BEN, "links": dict(QUIET), "set": {"watch": {"value": .15}},
         "code": {"title": "VectorDemo.kt, a batch at a time", "lines": cut("demo",
             "const val BATCH = 1024",
             "fun nextBatch(): Batch? {",
             "  val b = child.nextBatch() ?: return null",
             "  var k = 0",
             "  for (j in 0 until b.count) {",
             "    val i = b.selected[j]",
             "    if (b.values[i] > greaterThan)...",
             "  }")},
         "beats": [
             {"say": "Now Mia asks for pages of 1,024 payments. One call carries the whole page.",
              "voice": "Now Mia asks for pages of one thousand twenty-four payments. One call carries the whole page.",
              "mark": ["api"], "move": [[MA, "req", 0], [MA, "heavy", 600, "back"]],
              "notes": [["left", "one call: 1,024 values", "mint"]]},
             {"say": "In the code, `nextBatch` returns an array of 1,024 amounts. This is a batch, and the design is vectorized execution.",
              "voice": "In the code, next batch returns an array of one thousand twenty-four amounts. This is a batch, and the design is vectorized execution.",
              "mark": ["mia"], "line": [0, 1, 2], "notes": [["top", "a page: a batch", "sand"]]},
             {"say": "The filter is one loop over the array, with no calls inside.",
              "mark": ["mia"], "line": [4, 5, 6]},
             {"say": "So the CPU can work on many rows at the same time. The compiler can also use SIMD instructions, which compare several values in one step.",
              "voice": "So the C P U can work on many rows at the same time. The compiler can also use S I M D instructions, which compare several values in one step.",
              "mark": ["mia"], "line": [6]},
             {"say": "Make a guess: how much faster is a batch than one row for each call?",
              "mark": ["watch"]},
         ]},
        {"part": 3, "title": "Batches make a row about seven times cheaper",
         "chips": ["`VectorDemo`, best of 5 runs", "6.16 ns, then 0.80 ns a row", "Your CPU gives other numbers"],
         "show": WITH_BEN, "links": dict(QUIET), "set": {"watch": {"value": .7}},
         "code": {"title": "Output of VectorDemo", "lines": cut("box3 run_run_demo_1",
             "rows: 10,000,000",
             "plan             cpu ms     ns/row",
             "volcano            61.6       6.16",
             "vectorized          8.0       0.80",
             "plain loop          2.5       0.25")},
         "beats": [
             {"say": "The test Mac ran JDK 25. One row for each call cost 6.13 to 6.20 ns a row.",
              "voice": "The test Mac ran J D K twenty-five. One row for each call cost six point one three to six point two zero nanoseconds a row.",
              "mark": ["watch"], "line": [1, 2], "notes": [["top", "Volcano: 6.13 to 6.20 ns", "danger"]]},
             {"say": "Batches of 1,024 cost 0.80 to 0.82 ns a row. That is about 7 times faster.",
              "voice": "Batches of one thousand twenty-four cost zero point eight zero to zero point eight two nanoseconds a row. That is about seven times faster.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": .15}}, "notes": [["top", "about 7 times faster", "mint"]]},
             {"say": "A person writes a plain loop for this one query. It cost 0.25 ns a row.",
              "voice": "A person writes a plain loop for this one query. It cost zero point two five nanoseconds a row.",
              "mark": ["watch"], "line": [4], "set": {"watch": {"value": .1}}, "notes": [["top", "plain loop: 0.25 ns", "plain"]]},
             {"say": "A paper on MonetDB/X100, from 2005, found the same on a larger scale. Batches of about 1,000 values were the fastest.",
              "voice": "A paper on Monet D B X one hundred, from two thousand five, found the same on a larger scale. Batches of about one thousand values were the fastest.",
              "mark": ["mia"], "set": {"watch": {"value": .1}}},
             {"say": "DuckDB uses vectors of 2,048 values. PostgreSQL 18 keeps one row for each call, because most of its queries read a few rows.",
              "voice": "Duck D B uses vectors of two thousand forty-eight values. Postgres eighteen keeps one row for each call, because most of its queries read a few rows.",
              "mark": ["mia"], "set": {"watch": {"value": .1}}},
         ]},
        # ================= part 5: compiled queries pay to compile
        {"part": 4, "title": "A compiled query pays first, to compile",
         "chips": ["The JIT of PostgreSQL, with LLVM", "Off 7.2 to 8.0 ms, on 17.3 to 20.4", "A compile on a short query"],
         "show": WITH_BEN, "links": dict(QUIET), "set": {"watch": {"value": .1}},
         "code": {"title": "psql", "lines": cut("box4 run_final_run4",
             "SET jit = off;",
             "SET jit = on;",
             "SET jit_above_cost = 0;",
             " JIT:",
             "   Functions: 5",
             " Execution Time: 7.225 ms",
             " Execution Time: 17.315 ms")},
         "beats": [
             {"say": "The plain loop was the fastest of all. A compiled engine writes that loop for one query, in machine code.",
              "mark": ["mia"], "notes": [["left", "one loop of machine code", "plain"]]},
             {"say": "HyPer did this in 2011. Its loop keeps the current row in CPU registers.",
              "voice": "Hyper did this in two thousand eleven. Its loop keeps the current row in C P U registers.",
              "mark": ["mia"]},
             {"say": "PostgreSQL 18 compiles a query with LLVM, in its JIT, a just-in-time compiler. It starts above an estimated cost of 100000.",
              "voice": "Postgres eighteen compiles a query with L L V M, in its J I T, a just-in-time compiler. It starts above an estimated cost of one hundred thousand.",
              "mark": ["mia"], "line": [1, 2, 3, 4]},
             {"say": "Make a guess: which run of the same sum is faster, with the JIT off or on?",
              "voice": "Make a guess: which run of the same sum is faster, with the J I T off or on?",
              "mark": ["watch"], "line": [0, 1]},
             {"say": "JIT off took 7.2 to 8.0 ms. JIT on took 17.3 to 20.4 ms.",
              "voice": "J I T off took seven point two to eight point zero milliseconds. J I T on took seventeen point three to twenty point four milliseconds.",
              "mark": ["watch"], "line": [5, 6], "set": {"watch": {"value": .8}}, "notes": [["top", "JIT on: slower here", "danger"]]},
         ]},
        {"part": 4, "title": "The compile pays only on a long query",
         "chips": ["With optimization: 55 to 73 ms", "The compile: 48 to 66 ms", "PostgreSQL 19: JIT off by default"],
         "show": WITH_BEN, "links": dict(QUIET), "set": {"watch": {"value": .8}},
         "code": {"title": "psql, with optimization and inlining", "lines": cut("box4",
             "SET jit_optimize_above_cost = 0;",
             "SET jit_inline_above_cost = 0;",
             " JIT:",
             "   Options: Inlining true, Optimization true",
             "   Timing: Generation 0.142 ms",
             "   ... Total 57.270 ms",
             " Execution Time: 64.288 ms")},
         "beats": [
             {"say": "With optimization and inlining, the same sum took 55 to 73 ms. The compile alone took 48 to 66 ms of that.",
              "voice": "With optimization and inlining, the same sum took fifty-five to seventy-three milliseconds. The compile alone took forty-eight to sixty-six milliseconds of that.",
              "mark": ["watch"], "line": [0, 1, 3, 4, 5, 6], "set": {"watch": {"value": .95}},
              "notes": [["top", "compile: 48 to 66 ms", "danger"]]},
             {"say": "On a query of 10 seconds, that compile is small. On a lookup of 2 ms, it is most of the time.",
              "voice": "On a query of ten seconds, that compile is small. On a lookup of two milliseconds, it is most of the time.",
              "mark": ["watch"], "set": {"watch": {"value": .1}}},
             {"say": "PostgreSQL 19, released on 19 November 2026, has the JIT off by default.",
              "voice": "Postgres nineteen, released on the nineteenth of November, twenty twenty-six, has the J I T off by default.",
              "mark": ["mia"], "set": {"watch": {"value": .1}}, "notes": [["left", "PostgreSQL 19: JIT off", "plain"]]},
             {"say": "Which design wins, batches or compiled loops? A test from 2018 built both into one system, and the two were close on report queries.",
              "voice": "Which design wins, batches or compiled loops? A test from two thousand eighteen built both into one system, and the two were close on report queries.",
              "mark": ["mia"], "set": {"watch": {"value": .1}}},
             {"say": "Compiled code runs fewer instructions. Batches hide more of the wait for memory, so they win on joins with large hash tables.",
              "mark": ["rail"], "set": {"watch": {"value": .1}}},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "11 tests fail, then pass", "The psql boxes need Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubtest run_soltest box3",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.store.l09.*'",
             "11 tests completed, 11 failed",
             "internals/src/main/kotlin/sfz/store/l09/Operators.kt",
             "internals/src/main/kotlin/sfz/store/l09/Vectors.kt",
             "./gradlew :internals:test --tests 'sfz.store.l09.*'",
             "... a hash join reads each input once() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :internals:demo",
             "  -Pmain=sfz.store.l09.demo.VectorDemoKt",
             "vectorized          8.0       0.80")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `next` of the filter, the project and the limit, and the two joins, in `Operators.kt`. Then write the batch filter in `Vectors.kt`.",
              "voice": "Write next of the filter, the project and the limit, and the two joins, in operators dot K T. Then write the batch filter in vectors dot K T.",
              "line": [5, 6]},
             {"say": "Run the tests again. With the reference answer, all 11 tests passed in 2 seconds.",
              "voice": "Run the tests again. With the reference answer, all eleven tests passed in two seconds.",
              "line": [7, 8, 9]},
             {"say": "Last, run `VectorDemo` with the demo task of Gradle. It needs no Docker.",
              "voice": "Last, run vector demo with the demo task of Gradle. It needs no Docker.",
              "line": [10, 11, 12]},
         ]},
        {"part": 4, "title": "The next night, each shop comes in milliseconds",
         "chips": ["Read `loops` on the inner node", "`Batches` above 1: too little memory", "`enable_nestloop = off` for all"],
         "show": WITH_BEN, "links": {MM: "hide"}, "set": {"watch": {"value": .15}},
         "code": {"title": "Look for these in EXPLAIN", "lines": cut("box1 box2 text",
             "->  Seq Scan on payments p",
             "      (actual rows=100000.00 loops=1000)",
             "Buckets: 16384  Batches: 4",
             "enable_nestloop = off",
             "SET LOCAL")},
         "beats": [
             {"say": "The next night, Ben fills his rails once, and the report names each shop in 14 to 18 ms.",
              "voice": "The next night, Ben fills his rails once, and the report names each shop in fourteen to eighteen milliseconds.",
              "mark": ["rail"], "move": [[RM, "write", 0], [RA, "req", 900]], "notes": [["top", "report: 14 to 18 ms", "mint"]]},
             {"say": "A usual mistake: a slow nested loop, and then `enable_nestloop = off` for the full server.",
              "voice": "A usual mistake: a slow nested loop, and then enable nest loop equals off for the full server.",
              "mark": ["mia"], "line": [3], "notes": [["left", "off for the server: wrong", "danger"]]},
             {"say": "That query gets faster, and many other queries lose their index lookups. The real cause is frequently a bad row estimate.",
              "mark": ["shops"], "line": [3]},
             {"say": "Fix the estimate with `ANALYZE`, extended statistics or an index, or use `SET LOCAL` in one transaction. A fast executor with a bad plan is still slow.",
              "voice": "Fix the estimate with analyze, extended statistics or an index, or use set local in one transaction. A fast executor with a bad plan is still slow.",
              "mark": ["mia"], "line": [4], "notes": [["top", "fix the estimate first", "mint"]]},
             {"say": "In your code, look for a large `loops` value on the inner node. Also look for `Batches` above 1 on a Hash node.",
              "voice": "In your code, look for a large loops value on the inner node. Also look for batches above one on a hash node.",
              "mark": ["api"], "line": [0, 1, 2], "notes": [["top", "how large is your loops?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "inlining", "evening"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        panel = st.get("code") or (st.get("flat") or {}).get("code")
        if panel:
            lim = 60 if st.get("flat") else 44
            for l in panel["lines"]:
                if len(l) > lim:
                    bad.append(f"step {s + 1}: a panel line of {len(l)} characters: {l}")
            if len(panel["lines"]) > (14 if st.get("flat") else 8):
                bad.append(f"step {s + 1}: {len(panel['lines'])} panel lines")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            if "line" in bt and not panel:
                bad.append(f"step {s + 1} beat {b + 1}: a line mark with no panel")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
