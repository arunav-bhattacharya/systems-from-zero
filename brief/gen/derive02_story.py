#!/usr/bin/env python3
"""The story video of derive-02, "Unbundling the database: dataflow apps and streaming databases": writes
content/story/derive-02.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/derive02_stage.py):
the same back office, the same people and the same objects, and it plays alone.

The plan:
- The place: the back office of Omar's coffee shops. Each sale and each transfer goes on the next line of one notebook, and clerks keep copies of it, each with a bookmark. Omar watches his balance on his phone.
- The people: Nina keeps the balances sheet (a view), Ben keeps his cards (an index, later a local table of risk), and Omar, the owner, reads and refunds.
- The stake: Omar refunds 30.00, and his phone shows the old total, so the save looks as if it "did not work". With a view that polls every 50 ms, 331 of 1,000 reads right after the own write were stale.
- Steps 1 to 3 (part 1): an index is a copy that the database keeps; CREATE INDEX CONCURRENTLY on 3 million rows shows copy a snapshot, catch up (131 to 136 rows), keep up (2,350 by index and by table scan).
- Steps 4 and 5 (part 2): unbundling (Kleppmann, Strange Loop 2014): the log first, a consumer for each copy; federation (Trino, postgres_fdw) joins reads and keeps nothing in agreement; no transaction spans products; five systems to run.
- Steps 6 and 7 (part 3): the derivation function Balances.apply: one transfer of 45.00 gives two diffs with the offset; a call to the risk desk for each payment fails when the desk is down, so Ben keeps a local table of risk (a stream-table join), as old as his lag.
- Steps 8 to 10 (part 4): the write path and the read path; poll every 5 s: 400 requests a second, 88.2% unchanged, 2.67 s behind; push: 50 a second, 0.15 s; each diff carries its offset, a phone catches up after a gap and ignores a repeat (ClientCopy.receive).
- Steps 11 to 15 (part 5): a streaming database (Materialize, RisingWave, DBSP, from the docs) is still a copy; Omar's refund and 331 stale reads of 1,000 (StaleReadDemo); the read waits for its own offset (readAfter, releaseParked), 0 stale, a median wait of 0 ms; how to do it; the return.
- The first fix that fails: federation, one look across two copies, which shows two versions; and a poll every 5 seconds: 400 requests a second, 88.2% with no change, and still 2.67 seconds behind.
- The turn: push each change with its line number, and let a read after a write wait until Nina's bookmark passes the line of that write.
- The real thing: the phases of pg_stat_progress_create_index, Balances.kt, Dataflow.kt, Client.kt, the output of PushVsPollDemo and StaleReadDemo, and the tests of ReadYourWritesTest, in code panels.
- The cost or the limit: five systems to learn and watch; a local table is as old as the lag; a diff applied two times is wrong; the wait removes stale reads, and a slow view stays slow (99th percentile 183 ms at a poll of 200 ms).
- The return: next morning Omar refunds and sees the new total at once. In your code, look for a write that returns its offset, a read that waits for it, and the lag of each consumer on a dashboard.
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from derive02_stage import STAGE, book  # noqa: E402
from derive01_story import checks       # noqa: E402

ID = "derive-02"
LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / f"content/lessons/{ID}.json").read_text())


def _try(i, part):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") if part == "src" else t.get("expect", "")).replace("`", "")


SRC = {
    "bal": (LAB / "solution/kotlin/sfz/derive/l02/Balances.kt").read_text(),
    "flow": (LAB / "solution/kotlin/sfz/derive/l02/Dataflow.kt").read_text(),
    "client": (LAB / "solution/kotlin/sfz/derive/l02/Client.kt").read_text(),
    "ryw": (LAB / "test/kotlin/sfz/derive/l02/ReadYourWritesTest.kt").read_text(),
    "box1": _try(0, "expect"), "box4": _try(3, "src") + "\n" + _try(3, "expect"), "box5": _try(4, "expect"),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "note": (ROOT / f"brief/retrofit/{ID}.md").read_text().replace("`", ""),
    "task": "cd labs\n" + "\n".join((s.get("try", {}).get("code") or {}).get("run", "") or "" for s in LESSON["sections"]),
}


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


B_N, B_B, N_V, B_C, R_B, V_D = "bn", "bb", "nv", "bc", "rb", "vo"
ALL = ["book", "nina", "ben", "view", "cards", "omar"]
HIDE_R = {R_B: "hide"}

STORY = {
    "slug": ID, "lesson": ID, "section": 0,
    "title": "Each copy follows the notebook, and Omar reads his own refund",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"], "alt": STAGE["alt"], "legend": STAGE["legend"], "view": STAGE["view"],
    "slots": STAGE["slots"], "things": STAGE["things"], "links": STAGE["links"],
    "steps": [
        # ================= part 1: inside one database, an index is a copy
        {"part": 0, "title": "Omar refunds, and his phone shows the old total",
         "chips": ["One notebook, many copies", "Each clerk keeps a bookmark", "The save looks lost"],
         "show": ALL, "set": {"book": book(new=5, mark=6)}, "links": HIDE_R,
         "beats": [
             {"say": "It is a busy day at Omar's coffee shops. Each sale and each transfer goes on the next line of one notebook.",
              "mark": ["book"], "notes": [["top", "each change: the next line", "sand"]]},
             {"say": "Nina keeps the balances sheet from it, and Ben keeps his cards. The red bookmark shows the next line that Nina copies.",
              "mark": ["nina", "ben"], "move": [[B_N, "msg", 0], [B_B, "msg", 300], [N_V, "write", 1000], [B_C, "write", 1300]],
              "notes": [["left", "the sheet: a view", "sand"], ["right", "the cards: an index", "sand"]]},
             {"say": "Omar watches his balance on his phone. He refunds 30.00, and the phone still shows the old total.",
              "voice": "Omar watches his balance on his phone. He refunds thirty, and the phone still shows the old total.",
              "mark": ["omar"], "move": [[V_D, "back", 0]], "notes": [["top", "the old total", "danger"]]},
             {"say": "To Omar, the save did not work. Each copy must stay in step with the notebook while new sales arrive.",
              "mark": ["view"], "notes": [["top", "copies must keep step", "plain"]]},
             {"say": "One database does this inside itself all day. How?",
              "mark": ["cards"]},
         ]},
        {"part": 0, "title": "An index build copies, then catches up",
         "chips": ["`CREATE INDEX CONCURRENTLY`", "3 million rows, writes go on", "131 to 136 rows came in"],
         "show": ALL, "set": {"book": book(new=5, mark=6)}, "links": HIDE_R,
         "code": {"title": "pg_stat_progress_create_index", "lines": cut("box1",
             "building index: scanning table",
             "building index: sorting live tuples",
             "building index: loading tuples in tree",
             "index validation: scanning index",
             "index validation: scanning table")},
         "beats": [
             {"say": "Inside one database, an index is a copy: a sorted copy of one column, with a pointer to each row.",
              "mark": ["cards"], "notes": [["right", "an index is a copy", "sand"]]},
             {"say": "One commit makes a row and its index entry visible together. So nobody calls an index stale.",
              "mark": ["cards"]},
             {"say": "Now Ben builds a new card index while sales go on. In PostgreSQL, that is `CREATE INDEX CONCURRENTLY`.",
              "voice": "Now Ben builds a new card index while sales go on. In Postgres, that is create index concurrently.",
              "mark": ["ben"], "notes": [["top", "no lock that stops writes", "plain"]]},
             {"say": "First, Ben copies the notebook as one snapshot: 3,000,021 rows. Then he sorts the copy and loads it.",
              "voice": "First, Ben copies the notebook as one snapshot: about three million rows. Then he sorts the copy and loads it.",
              "mark": ["ben"], "line": [0, 1, 2],
              "move": [[B_B, "msg", 0], [B_C, "write", 600], [B_B, "msg", 900], [B_C, "write", 1500]],
              "notes": [["right", "1: copy a snapshot", "plain"]]},
             {"say": "Meanwhile, 131 to 136 rows come in. So he reads again, and adds each row that his snapshot missed.",
              "voice": "Meanwhile, one hundred thirty-one to one hundred thirty-six rows come in. So he reads again, and adds each row that his snapshot missed.",
              "mark": ["cards"], "line": [3, 4], "move": [[B_B, "msg", 0], [B_C, "write", 700]],
              "notes": [["right", "2: catch up", "plain"]]},
         ]},
        {"part": 0, "title": "Copy, catch up, keep up: each copy",
         "chips": ["2.7 to 3.5 seconds", "2,350 by index and by scan", "The time depends on the load"],
         "show": ALL, "set": {"book": book(new=5, mark=6)}, "links": HIDE_R,
         "code": {"title": "psql, terminal 1", "lines": cut("box1",
             " before_build",
             "      3000653",
             "CREATE INDEX",
             "Time: 2722.011 ms (00:02.722)",
             " after_build",
             "     3000788",
             "by_index and by_table_scan are the same",
             "2,350 in this run.")},
         "beats": [
             {"say": "Three builds took 2.7, 2.9 and 3.5 seconds. The times change with the load of the computer.",
              "voice": "Three builds took two point seven, two point nine and three point five seconds. The times change with the load of the computer.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "The largest id was 3,000,653 before the build and 3,000,788 after it. The build caught those new rows too.",
              "voice": "The largest id was three million six hundred fifty-three before the build, and three million seven hundred eighty-eight after it. The build caught those new rows too.",
              "mark": ["cards"], "line": [0, 1, 4, 5]},
             {"say": "Then Ben keeps up with each new line. The index and a table scan count the same: 2,350 rows for one shop.",
              "voice": "Then Ben keeps up with each new line. The index and a table scan count the same: two thousand three hundred fifty rows for one shop.",
              "mark": ["cards"], "line": [6, 7], "notes": [["right", "3: keep up", "mint"]]},
             {"say": "Copy a snapshot, catch up, keep up: each derived copy takes these three steps. A new replica does the same with `pg_basebackup`.",
              "voice": "Copy a snapshot, catch up, keep up: each derived copy takes these three steps. A new replica does the same with P G base backup.",
              "mark": ["book"], "notes": [["top", "copy, catch up, keep up", "mint"]]},
             {"say": "A CDC tool such as Debezium copies each table one time, then sends each change. Can clerks outside the database work like this?",
              "voice": "A C D C tool such as Debezium copies each table one time, then sends each change. Can clerks outside the database work like this?",
              "mark": ["nina", "ben"]},
         ]},
        # ================= part 2: unbundling and federation
        {"part": 1, "title": "The notebook first, and a clerk for each copy",
         "chips": ["A log, CDC, a consumer per store", "Kleppmann, Strange Loop 2014", "No transaction spans products"],
         "show": ALL, "links": HIDE_R,
         "beats": [
             {"say": "Martin Kleppmann proposed it at Strange Loop in 2014: turn the database inside out.",
              "voice": "Martin Kleppmann proposed it at Strange Loop in twenty fourteen: turn the database inside out.",
              "mark": ["book"], "notes": [["top", "the database inside out", "sand"]]},
             {"say": "Each write goes to the log first. Separate programs keep the index, the cache and the views from it.",
              "mark": ["book"], "move": [[B_N, "msg", 0], [B_B, "msg", 300], [N_V, "write", 1000], [B_C, "write", 1300]],
              "notes": [["top", "unbundling: one log, many copies", "plain"]]},
             {"say": "In the code, the notebook is a Kafka topic, fed by CDC. Each clerk is a consumer that applies the changes in log order.",
              "voice": "In the code, the notebook is a Kafka topic, fed by C D C. Each clerk is a consumer that applies the changes in log order.",
              "mark": ["nina", "ben"], "notes": [["left", "Nina: a consumer", "sand"], ["right", "Ben: a consumer", "sand"]]},
             {"say": "Reads go to the views, so the application code has no cache invalidation. A separate job does that work, and you can watch it.",
              "mark": ["view"]},
             {"say": "Why a log, and not one transaction across the stores? No transaction spans products of different teams.",
              "mark": ["book"], "notes": [["top", "no transaction across products", "danger"]]},
         ]},
        {"part": 1, "title": "Federation joins reads, and keeps nothing in step",
         "chips": ["Trino, `postgres_fdw`", "40 payments missing in search", "Five systems to run"],
         "show": ALL, "links": HIDE_R,
         "beats": [
             {"say": "Omar tries a second way: one look across Nina's sheet and Ben's cards. That is federation.",
              "mark": ["omar"], "notes": [["top", "federation: one read", "plain"]]},
             {"say": "In the code, Trino runs one SQL query across PostgreSQL and Iceberg. And `postgres_fdw` makes a table on another server look local.",
              "voice": "In the code, Trino runs one S Q L query across Postgres and Iceberg. And postgres F D W makes a table on another server look local.",
              "mark": ["omar"]},
             {"say": "If Ben's cards miss 40 payments, Omar sees two versions. Federation joins reads, and it keeps nothing in agreement.",
              "voice": "If Ben's cards miss forty payments, Omar sees two versions. Federation joins reads, and it keeps nothing in agreement.",
              "mark": ["view", "cards"], "notes": [["left", "Nina: each payment", "plain"], ["right", "Ben: 40 missing", "danger"]]},
             {"say": "Kafka transactions stay inside Kafka. XA across products is two-phase commit, with its locks.",
              "voice": "Kafka transactions stay inside Kafka. X A across products is two-phase commit, with its locks.",
              "mark": ["book"]},
             {"say": "So a log, and consumers that can see a change two times, is the tool that works. The price is five systems to learn, upgrade and watch.",
              "mark": ["nina", "ben"], "notes": [["top", "five systems to run", "danger"]]},
         ]},
        # ================= part 3: derivation code and stream-table joins
        {"part": 2, "title": "One transfer turns into two diffs",
         "chips": ["`Balances.apply`", "-4,500 and +4,500, with the offset", "Triggers live outside your build"],
         "show": ALL, "set": {"book": book(new=1, mark=1)}, "links": HIDE_R,
         "code": {"title": "Balances.kt", "lines": cut("bal",
             "fun apply(e: Entry): List<Diff> {",
             "  val t = e.transfer",
             "  balances.merge(t.from, -t.cents, ...",
             "  balances.merge(t.to, t.cents, Long::plus)",
             "  return listOf(",
             "    Diff(e.offset, t.from, -t.cents),",
             "    Diff(e.offset, t.to, t.cents))")},
         "beats": [
             {"say": "Each clerk runs a rule that turns one line into changes of a copy. That rule is a derivation function.",
              "mark": ["nina"], "notes": [["left", "a derivation function", "sand"]]},
             {"say": "A database offers triggers for this work. But that code lives outside your build, your tests and your releases.",
              "mark": ["book"]},
             {"say": "In a dataflow app, the rule is a Kotlin function. Here, a transfer of 45.00 goes on line seven.",
              "voice": "In a dataflow app, the rule is a Kotlin function. Here, a transfer of forty-five goes on line seven.",
              "mark": ["book"], "line": [0, 1], "move": [[B_N, "msg", 0]]},
             {"say": "Nina takes 4,500 cents off the payer and adds 4,500 to the payee.",
              "voice": "Nina takes four thousand five hundred cents off the payer, and adds the same to the payee.",
              "mark": ["view"], "line": [2, 3], "set": {"view": {"total": "45.00"}},
              "move": [[N_V, "write", 0], [N_V, "write", 500]]},
             {"say": "She returns two diffs, payer first, each with the offset of its line. In the code, that function is `Balances.apply`.",
              "voice": "She returns two diffs, payer first, each with the offset of its line. In the code, that function is balances dot apply.",
              "mark": ["nina"], "line": [4, 5, 6], "notes": [["left", "two diffs, with the offset", "mint"]]},
         ]},
        {"part": 2, "title": "Ben keeps a local table, not a call",
         "chips": ["A stream-table join", "No call for each payment", "As old as the lag"],
         "show": ALL, "set": {"view": {"total": "45.00"}}, "links": HIDE_R,
         "beats": [
             {"say": "Ben scores each payment for fraud. He calls the risk desk for each payment.",
              "mark": ["risk"], "add": ["risk"], "links": {R_B: "solid"}, "move": [[R_B, "req", 0, "back"]],
              "notes": [["right", "a call for each payment", "plain"]]},
             {"say": "When the risk desk is down, each score fails.",
              "mark": ["risk"], "links": {R_B: "dashed"}, "notes": [["right", "the desk is down", "danger"]]},
             {"say": "So Ben reads the log of risk changes, and he keeps the risk of each shop on his cards.",
              "mark": ["cards"], "remove": ["risk"], "links": {R_B: "hide"}, "move": [[B_B, "msg", 0], [B_C, "write", 700]],
              "notes": [["right", "risk on the cards", "mint"]]},
             {"say": "Each payment then joins with the row of its shop on the cards. That is a stream-table join.",
              "mark": ["cards"], "notes": [["top", "a stream-table join", "sand"]]},
             {"say": "The join has a limit: the risk on the cards is as old as Ben's lag. Write that lag down as a number that you watch.",
              "mark": ["ben"], "notes": [["top", "as old as the lag", "danger"]]},
         ]},
        # ================= part 4: push diffs to the screen
        {"part": 3, "title": "The phone is one more copy of the view",
         "chips": ["Write path, read path", "A view is where they meet", "A copy nobody updates goes stale"],
         "show": ALL, "set": {"view": {"total": "45.00"}}, "links": HIDE_R,
         "code": {"title": "Dataflow.kt", "lines": cut("flow",
             "write path:  transfer -> Log",
             "derivation:  Processor polls the log",
             "read path:   readNow / readAfter",
             "push:        Feed sends each Diff",
             "fun append(t: Transfer): Long {")},
         "beats": [
             {"say": "Two names help here. The write path is the work when data arrives, and the read path is the work when somebody asks.",
              "mark": ["book"], "line": [0, 2], "move": [[B_N, "msg", 0], [N_V, "write", 700]]},
             {"say": "A derived view is where the two meet. An index or a stored total moves work from the read path to the write path.",
              "mark": ["view"], "line": [1]},
             {"say": "Omar's phone is one more copy of the view. A copy that nobody updates goes stale.",
              "mark": ["omar"], "line": [3], "notes": [["left", "the phone: a copy", "sand"]]},
             {"say": "First, the phone asks every 5 seconds. Make a guess: how many requests a second does that make for 2,000 shops?",
              "voice": "First, the phone asks every five seconds. Make a guess: how many requests a second does that make for two thousand shops?",
              "mark": ["omar"], "move": [[V_D, "req", 0, "back"], [V_D, "back", 900]],
              "notes": [["left", "a poll every 5 seconds", "plain"]]},
         ]},
        {"part": 3, "title": "Push sends one message for each change",
         "chips": ["2,000 shops, 50 payments a second", "Push: 50 a second, 0.15 s behind", "Poll: 400 a second, 2.67 s behind"],
         "show": ALL, "set": {"view": {"total": "45.00"}}, "links": HIDE_R,
         "code": {"title": "PushVsPollDemo.kt and its output", "lines": cut("box4",
             "val merchants = 2_000",
             "val seconds = 600",
             "poll every 5 s              400",
             "  ...88.2%      2.67 s      5.09 s",
             "push diffs                   50",
             "  ...0.0%      0.15 s      0.22 s",
             "poll every 1 s            2,000",
             "  ...97.5%      0.64 s      1.15 s")},
         "beats": [
             {"say": "The demo has 2,000 shops and 50 payments a second, for ten minutes. A poll every 5 seconds makes 400 requests a second.",
              "voice": "The demo has two thousand shops and fifty payments a second, for ten minutes. A poll every five seconds makes four hundred requests a second.",
              "mark": ["omar"], "line": [0, 1, 2], "move": [[V_D, "req", 0, "back"], [V_D, "back", 600], [V_D, "req", 1200, "back"]]},
             {"say": "88.2% of those answers did not change. And the median screen was 2.67 seconds behind.",
              "voice": "Eighty-eight point two percent of those answers did not change. And the median screen was two point six seven seconds behind.",
              "mark": ["omar"], "line": [3], "notes": [["left", "400 a second, mostly unchanged", "danger"]]},
             {"say": "So Nina pushes each change to the phone when the view changes. Push sent 50 messages a second, one for each change.",
              "voice": "So Nina pushes each change to the phone when the view changes. Push sent fifty messages a second, one for each change.",
              "mark": ["view"], "line": [4], "move": [[V_D, "ping", 0], [V_D, "ping", 700]]},
             {"say": "The median screen was 0.15 seconds behind.",
              "voice": "The median screen was zero point one five seconds behind.",
              "mark": ["omar"], "line": [5], "notes": [["left", "push: 0.15 s behind", "mint"]]},
             {"say": "A poll every second comes nearest, at 0.64 seconds. It costs 2,000 requests a second, 40 times the messages of push.",
              "voice": "A poll every second comes nearest, at zero point six four seconds. It costs two thousand requests a second, forty times the messages of push.",
              "mark": ["omar"], "line": [6, 7]},
         ]},
        {"part": 3, "title": "Each diff carries the offset of its cause",
         "chips": ["`ClientCopy.receive`", "Catch up after a gap", "A diff applied two times"],
         "callout": ["insight", "Rule", "Send each change with its offset, and apply each offset one time."],
         "show": ALL, "set": {"view": {"total": "45.00"}}, "links": HIDE_R,
         "code": {"title": "Client.kt", "lines": cut("client",
             "fun receive(d: Diff) {",
             "  if (d.offset <= lastOffset) {",
             "    ignored++",
             "    return",
             "  balance += d.delta",
             "  lastOffset = d.offset",
             "fun reconnect() {",
             "  for (d in feed.since(client.account,...")},
         "beats": [
             {"say": "A pushed diff has the problems of a log consumer. A phone that is offline misses diffs.",
              "mark": ["omar"], "links": {V_D: "dashed"}, "notes": [["left", "offline: diffs missed", "danger"]]},
             {"say": "So each diff carries the offset of its line. The phone keeps the last offset that it applied.",
              "mark": ["omar"], "line": [5], "links": {V_D: "dashed"}},
             {"say": "When it reconnects, it asks for each diff after that offset, as a consumer starts again from its bookmark.",
              "mark": ["omar"], "line": [6, 7], "links": {V_D: "solid"}, "move": [[V_D, "req", 0, "back"], [V_D, "ping", 700]],
              "notes": [["left", "catch up from the offset", "mint"]]},
             {"say": "A diff says \"move by -45.00\". So a diff applied two times gives a wrong balance.",
              "voice": "A diff says, move by minus forty-five. So a diff applied two times gives a wrong balance.",
              "mark": ["omar"], "line": [4]},
             {"say": "The phone ignores each diff with an offset that is not above its last offset. In the lab test, it applied a diff one time and ignored it one time.",
              "mark": ["omar"], "line": [1, 2, 3], "move": [[V_D, "ping", 0]],
              "notes": [["left", "an old offset: ignored", "mint"]]},
         ]},
        # ================= part 5: streaming databases and your own write
        {"part": 4, "title": "A streaming database is still a copy",
         "chips": ["Materialize, RisingWave, DBSP", "Only the change of the result", "From the docs, not measured"],
         "show": ALL, "set": {"view": {"total": "45.00"}}, "links": HIDE_R,
         "beats": [
             {"say": "Nina's sheet can also be a streaming database. You write the view one time as a query, and the engine keeps it up to date.",
              "mark": ["view"], "notes": [["left", "a streaming view", "sand"]]},
             {"say": "For each change that comes in, the engine computes only the change of the result.",
              "mark": ["view"], "move": [[B_N, "msg", 0], [N_V, "write", 700]]},
             {"say": "In Materialize, `SUBSCRIBE` gives the rows, then each change, with a diff of plus one or minus one. RisingWave marks each row as an insert, a delete or half of an update.",
              "voice": "In Materialize, subscribe gives the rows, then each change, with a diff of plus one or minus one. RisingWave marks each row as an insert, a delete or half of an update.",
              "mark": ["view"]},
             {"say": "These facts come from the docs and the DBSP paper, not from a run. None of them removes the delay.",
              "voice": "These facts come from the docs and the D B S P paper, not from a run. None of them removes the delay.",
              "mark": ["book"], "notes": [["top", "from the docs, not measured", "plain"]]},
             {"say": "The engine reads each change some milliseconds after it happens. So what does Omar see right after his own refund?",
              "mark": ["omar"]},
         ]},
        {"part": 4, "title": "A third of the reads miss Omar's refund",
         "chips": ["Append, answer done, read the view", "331 of 1,000 reads were stale", "Done is not visible"],
         "show": ALL, "set": {"view": {"total": "45.00"}, "book": book(new=3, mark=3)}, "links": HIDE_R,
         "code": {"title": "Output of StaleReadDemo", "lines": cut("box5",
             "poll     read now",
             "10 ms    45 of 1,000 stale",
             "50 ms    331 of 1,000 stale",
             "200 ms   781 of 1,000 stale")},
         "beats": [
             {"say": "Omar refunds 30.00. The app appends the refund to the notebook and answers done.",
              "voice": "Omar refunds thirty. The app appends the refund to the notebook and answers done.",
              "mark": ["book"], "move": [[V_D, "req", 0, "back"]], "notes": [["top", "the refund: line 3", "plain"]]},
             {"say": "Then the phone reads the balance from Nina's sheet. Nina polls the notebook every 50 ms.",
              "voice": "Then the phone reads the balance from Nina's sheet. Nina polls the notebook every fifty milliseconds.",
              "mark": ["view"], "move": [[V_D, "back", 0]]},
             {"say": "Make a guess: in 1,000 such reads, how many show the old balance?",
              "voice": "Make a guess: in one thousand such reads, how many show the old balance?",
              "mark": ["omar"]},
             {"say": "331 of 1,000 were stale. Done means that the notebook has the refund, and Nina applies it at her next poll.",
              "voice": "Three hundred thirty-one of one thousand were stale. Done means that the notebook has the refund, and Nina applies it at her next poll.",
              "mark": ["book"], "line": [0, 2], "notes": [["left", "331 of 1,000 stale", "danger"]]},
             {"say": "With a poll every 10 ms, 45 reads were stale. With a poll every 200 ms, 781 were stale.",
              "voice": "With a poll every ten milliseconds, forty-five reads were stale. With a poll every two hundred milliseconds, seven hundred eighty-one were stale.",
              "mark": ["view"], "line": [1, 3]},
         ]},
        {"part": 4, "title": "Wait for your own line, then read",
         "chips": ["`readAfter` and `releaseParked`", "0 stale, median wait 0 ms", "A slow view stays slow"],
         "callout": ["next", "Rule", "Return the offset of each write, and read after it."],
         "show": ALL, "set": {"view": {"total": "45.00"}, "book": book(new=3, mark=3)}, "links": HIDE_R,
         "code": {"title": "Dataflow.kt", "lines": cut("flow",
             "fun readAfter(account: String, offset: Long,",
             "  if (applied >= offset)...",
             "    reply(readNow(account))",
             "  else parked += Parked(...",
             "fun releaseParked() {",
             "  val ready = parked.filter {...",
             "  parked.removeAll(ready)",
             "  for (p in ready) p.reply(...")},
         "beats": [
             {"say": "The fix: the write returns its offset. The read gives that offset back, and it waits until the view applies it.",
              "mark": ["book"], "line": [0]},
             {"say": "Nina answers when her bookmark passes the line of Omar's refund. Then 0 reads were stale.",
              "voice": "Nina answers when her bookmark passes the line of Omar's refund. Then zero reads were stale.",
              "mark": ["book"], "line": [1, 2, 3], "set": {"book": book(new=3, mark=4)},
              "move": [[B_N, "msg", 0], [N_V, "write", 600], [V_D, "back", 1200]],
              "notes": [["left", "after my offset: 0 stale", "mint"]]},
             {"say": "In the code, a read that is ahead of the view waits in a list. Each poll answers the ready reads, one time each.",
              "mark": ["nina"], "line": [4, 5, 6, 7]},
             {"say": "Only the reads that were behind waited. The median wait was 0 ms, and 99 of 100 reads waited 37 ms or less.",
              "voice": "Only the reads that were behind waited. The median wait was zero milliseconds, and ninety-nine of one hundred reads waited thirty-seven milliseconds or less.",
              "mark": ["view"], "notes": [["top", "99 of 100: 37 ms", "plain"]]},
             {"say": "At a poll of 200 ms, the 99th percentile wait grew to 183 ms. The wait removes stale reads, and a slow view stays slow.",
              "voice": "At a poll of two hundred milliseconds, the ninety-ninth percentile wait grew to one hundred eighty-three milliseconds. The wait removes stale reads, and a slow view stays slow.",
              "mark": ["view"], "notes": [["top", "a slow view stays slow", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "13 tests fail, then pass", "One answer for each parked read"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box5",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.derive.l02.*'",
             "On the test Mac, all 13 tests failed.",
             "sim/src/main/kotlin/sfz/derive/l02/Balances.kt",
             "sim/src/main/kotlin/sfz/derive/l02/Client.kt",
             "sim/src/main/kotlin/sfz/derive/l02/Dataflow.kt",
             "./gradlew :sim:test --tests 'sfz.derive.l02.*'",
             "Lab stubs: 13 of 13 fail; solutions: 13 pass",
             "./gradlew :sim:demo ...",
             "  ...-Pmain=sfz.derive.l02.demo.StaleReadDemoKt",
             "poll     read now",
             "50 ms    331 of 1,000 stale",
             "  ...0 stale, p50 0 ms, p99 37 ms")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 13 tests failed at first. Write `Balances.apply`, then `ClientCopy.receive` and `Feed.since`.",
              "voice": "On the test Mac, all thirteen tests failed at first. Write balances apply, then client copy receive and feed since.",
              "line": [2, 3, 4]},
             {"say": "Then write `readAfter` and `releaseParked` in `Dataflow.kt`. Each parked read gets one answer.",
              "voice": "Then write read after and release parked in dataflow dot K T. Each parked read gets one answer.",
              "line": [5]},
             {"say": "Run the tests again: with the reference answer, all 13 passed.",
              "voice": "Run the tests again: with the reference answer, all thirteen passed.",
              "line": [6, 7]},
             {"say": "Last, run the stale read demo, and compare the two columns at 50 ms.",
              "voice": "Last, run the stale read demo, and compare the two columns at fifty milliseconds.",
              "line": [8, 9, 10, 11, 12]},
         ]},
        {"part": 4, "title": "Next morning, Omar sees his own refund",
         "chips": ["A write returns its offset", "A read waits for it", "A fixed sleep still misses"],
         "show": ALL, "set": {"view": {"total": "45.00"}, "book": book(new=3, mark=4)}, "links": HIDE_R,
         "code": {"title": "ReadYourWritesTest.kt", "lines": cut("ryw",
             "fun `reading the view right after your own",
             "  write misses it 331 times in 1,000`()",
             "fun `waiting for your own offset removes",
             "  every stale read`()")},
         "beats": [
             {"say": "The next morning, Omar refunds and looks at once. The phone shows the new total.",
              "mark": ["omar"], "move": [[V_D, "req", 0], [B_N, "msg", 500], [N_V, "write", 1000], [V_D, "back", 1500]],
              "notes": [["top", "the new total, at once", "mint"]]},
             {"say": "In your code, does each write return its offset, or its log position, to the client? Let the read that follows it wait for it.",
              "mark": ["book"], "line": [2, 3], "notes": [["top", "does your write return it?", "sand"]]},
             {"say": "Do not add a fixed sleep. It slows each read, and it still misses when the consumer falls behind.",
              "mark": ["view"], "line": [0, 1], "notes": [["top", "no fixed sleep", "danger"]]},
             {"say": "Watch the lag of each consumer as a number on a dashboard.",
              "mark": ["nina", "ben"]},
             {"say": "Before you add Kafka, CDC and a stream processor, check if one product does the job.",
              "voice": "Before you add Kafka, C D C and a stream processor, check if one product does the job.",
              "mark": ["book"]},
         ]},
    ],
}


if __name__ == "__main__":
    bad, words, code = checks(STORY)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{ID}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {code} with code, {words} spoken words, "
          f"about {words / 150:.1f} min")
