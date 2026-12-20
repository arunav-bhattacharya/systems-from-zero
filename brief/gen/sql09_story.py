#!/usr/bin/env python3
"""The story video of sql-09, "JSONB, upserts and MERGE": writes content/story/sql-09.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/sql09_stage.py): the same coffee counter, the same people and the same
objects, and it plays alone.

The plan:
- The place: the coffee counter of your shop at the morning rush. Each order slip goes on the rail, and the fraud check writes a note on it.
- The people: Leo and Mia, two baristas (two workers, sessions A and B), and Ivy, a customer who orders again when she hears nothing (the retry).
- The stake: Ivy pays two times for one latte, and nobody sees an error.
- Steps 1 to 4 (part 1): the note is a jsonb document; json keeps the text, jsonb keeps a tree; the arrow and the double arrow; a text compare counts 14 risky slips, not 8; containment finds 3, 15 and 18, and LIKE also matches velocity_hourly.
- Steps 5 to 7 (part 2): the archive of 1,000,000 slips with 478 copies; every page (23,818) with no index; the card index (a GIN index) reads 17 pages; the double arrow skips it, and a common rule gains little.
- Steps 8 to 10 (part 3): both baristas look for slip 17 and find none (check, then insert); a sequence diagram of the race and the hook that stops the copy with 23505; ON CONFLICT DO NOTHING puts the copy in the bin with no error.
- Steps 11 to 13 (part 4): slip 20 brings news (DO UPDATE, EXCLUDED); a late pending moves it back with no guard; the guard, RETURNING old and new; three rules (a unique target, one change per row in one statement, gaps in the ids).
- Steps 14 to 16 (part 5): the night job corrects the totals board with one MERGE and three classes; shop 1 updated, shop 2 deleted, shop 3 added; with no month test the two January rows go too.
- Steps 17 to 18 (part 6): two night jobs collide on shop 3 (a sequence diagram); ON CONFLICT waits and updates; each tool gets its writer.
- Step 19: how to do it on your computer. Step 20: the return.
- The first fix that fails: each barista looks along the rail before the insert. Both checks count 0, so both insert, and only the unique index stops the copy, with an error that ends a batch of 500.
- The turn: the hook itself decides, in the insert (ON CONFLICT): a copy goes in the bin, news moves a slip forward only.
- The real thing: the psql boxes and their measured output (the counts, the plans with Buffers, the races, RETURNING old and new, merge_action()), and the lab files ingest_payment.sql and settle_month.sql, in code panels.
- The cost or the limit: the GIN index helps only when it lets PostgreSQL read less; ON CONFLICT DO UPDATE cannot touch one row two times in one statement; ids get gaps; MERGE decides before the write, so two MERGEs of a new key collide.
- The return: the next morning Ivy orders again, the copy goes in the bin, and the board is right. In your code, look for a SELECT before an INSERT.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql09_stage import STAGE, NOTE_FRAUD, NOTE_20, BOARD_OLD, BOARD_NEW   # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-sql09/run")
LESSON = json.loads((ROOT / "content/lessons/sql-09.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "box4": _try_text(4), "box5": _try_text(5),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "ingest": (LAB / "solution/resources/sfz/sql/l09/ingest_payment.sql").read_text(),
    "risky": (LAB / "solution/resources/sfz/sql/l09/risky_payments.sql").read_text(),
    "risky0": (LAB / "main/resources/sfz/sql/l09/risky_payments.sql").read_text(),
    "settle": (LAB / "solution/resources/sfz/sql/l09/settle_month.sql").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in list(RUN.glob("run/*.out")) + list(RUN.glob("*.txt")) + list(RUN.glob("res1/*.xml")):
        SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        # a "..." marks a cut: each piece around it is copied from one line of the same source
        parts = [q.strip() for q in l.split("...") if q.strip()]
        if parts and not any(any(all(q in line for q in parts) for line in SRC.get(k, "").splitlines()) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


LR, MR, LB, MB, RN, RB = "lr", "mr", "lb", "mb", "rn", "rb"
ALL = ["board", "rail", "leo", "mia", "ivy", "cab", "cards", "note", "bin"]
START = {"rail": {"orders": ["12", "13"]}, "note": NOTE_FRAUD, "board": BOARD_OLD, "bin": {"ticket": None},
         "cab": {"open": None}, "cards": {"open": []}}
NOTE_JSON = {"title": "fraud", "rows": ["web", "score 91", "velocity"], "color": "#f5c95c"}


def links(*show):
    return {k: ("solid" if k in show else "hide") for k in (LR, MR, LB, MB, RN, RB)}


def st(**kw):
    d = json.loads(json.dumps(START))
    for k, v in kw.items():
        d[k] = v
    return d


SEQ_RACE = seq(["Leo: A", "payments", "Mia: B"], [
    {"from": "Leo: A", "to": "payments", "label": "count slip 17"},
    {"from": "payments", "to": "Leo: A", "label": "0", "kind": "reply"},
    {"from": "Mia: B", "to": "payments", "label": "count slip 17"},
    {"from": "payments", "to": "Mia: B", "label": "0", "kind": "reply"},
    {"from": "Leo: A", "to": "payments", "label": "INSERT slip 17"},
    {"from": "Mia: B", "to": "payments", "label": "INSERT: waits"},
    {"from": "Leo: A", "to": "payments", "label": "COMMIT"},
    {"from": "payments", "to": "Mia: B", "label": "23505", "kind": "reply"},
], label="Check, then insert: both counts are 0, and the unique index stops the second insert with 23505")

SEQ_MERGE = seq(["Leo: A", "Mia: B", "totals"], [   # Mia in the middle: her loop label has room
    {"from": "Leo: A", "to": "totals", "label": "MERGE shop 3"},
    {"from": "totals", "to": "Leo: A", "label": "MERGE 1", "kind": "reply"},
    {"from": "Mia: B", "to": "totals", "label": "MERGE shop 3"},
    {"from": "Mia: B", "to": "Mia: B", "label": "no row: INSERT"},
    {"from": "Leo: A", "to": "totals", "label": "COMMIT"},
    {"from": "totals", "to": "Mia: B", "label": "23505 after 1.5 s", "kind": "reply"},
], label="Two MERGEs of a new key: both choose INSERT, and the second fails with 23505")

THINGS = json.loads(json.dumps(STAGE["things"]))
THINGS["rail"]["tag"] = "over"

STORY = {
    "slug": "sql-09", "lesson": "sql-09", "section": 0,
    "title": "One latte, two slips: JSONB, upserts and MERGE",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    # the frame of the video keeps the bottom 118 px free for the captions: the view moves up a little, the side notes
    # sit higher than on the page, and the name of the rail goes over it, clear of Ivy
    "view": {"wide": [-350, -230, 700, 500], "phone": STAGE["view"]["phone"]},
    "slots": {"top": {"wide": [0, -214]}, "left": {"wide": [-250, 180]}, "right": {"wide": [250, 180]}},
    "things": THINGS,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: jsonb, the arrows, the text trap, containment
        {"part": 0, "title": "Ivy pays two times for one latte",
         "chips": ["Each slip is a payment", "One latte, two payments", "Nobody sees an error"],
         "show": ALL, "set": st(), "links": links(LR, MR, RN),
         "beats": [
             {"say": "It is the morning rush at the coffee counter of your shop. Leo and Mia make the drinks.",
              "mark": ["leo", "mia"], "notes": [["left", "Leo, barista", "sand"], ["right", "Mia, barista", "sand"]]},
             {"say": "Each order is a slip on the rail. In the code, each slip is a payment message in PostgreSQL.",
              "voice": "Each order is a slip on the rail. In the code, each slip is a payment message in Postgres.",
              "mark": ["rail"], "move": [[LR, "write", 0]], "notes": [["top", "a slip: one payment", "sand"]]},
             {"say": "Ivy orders a latte. Later, her bank shows two payments for that one latte.",
              "mark": ["ivy"], "notes": [["top", "one latte, paid two times", "danger"]]},
             {"say": "Nobody saw an error. Was it fraud, or a copy of her order?",
              "mark": ["ivy"]},
             {"say": "First, look at the fraud check. It writes a note on each slip.",
              "mark": ["note"], "move": [[RN, "write", 0]]},
         ]},
        {"part": 0, "title": "The fraud note is a JSON document",
         "chips": ["A `jsonb` column", "`jsonb` keeps a tree", "Bad JSON is refused"],
         "show": ALL, "set": st(), "links": links(RN),
         "code": {"title": "psql, database course", "lines": cut("box0 run_b0",
             "{\"channel\": \"web\", \"risk\": {\"score\": 91",
             "SELECT '{\"b\": 1, \"a\": 2, \"a\": 3}'::json",
             "         as_json          |     as_jsonb",
             " {\"b\": 1, \"a\": 2, \"a\": 3} | {\"a\": 3, \"b\": 1}",
             "ERROR:  invalid input syntax for type json",
             "DETAIL:  The input string ended...")},
         "beats": [
             {"say": "The note gives a channel, a score from 0 to 100, and the names of the rules that fired.",
              "voice": "The note gives a channel, a score from zero to one hundred, and the names of the rules that fired.",
              "mark": ["note"], "line": [0], "notes": [["top", "web, score 91, velocity", "sand"]]},
             {"say": "The fraud team adds new fields often. So the column `metadata` keeps the note as one JSON document.",
              "voice": "The fraud team adds new fields often. So the column metadata keeps the note as one J S O N document.",
              "mark": ["note"]},
             {"say": "The type `jsonb` parses the text when you store it. It keeps a tree of keys and values.",
              "voice": "The type J S O N B parses the text when you store it. It keeps a tree of keys and values.",
              "mark": ["note"], "notes": [["top", "jsonb: a tree of keys", "plain"]]},
             {"say": "The older type `json` keeps the exact text. For a repeated key, `jsonb` keeps the last value only.",
              "voice": "The older type J S O N keeps the exact text. For a repeated key, J S O N B keeps the last value only.",
              "mark": ["note"], "line": [1, 2, 3]},
             {"say": "A note that is not valid JSON never gets in. The cut-off note fails with an error.",
              "voice": "A note that is not valid J S O N never gets in. The cut-off note fails with an error.",
              "mark": ["note"], "line": [4, 5], "notes": [["top", "bad JSON: refused", "danger"]]},
         ]},
        {"part": 0, "title": "Read as text, eight beats fifty",
         "chips": ["`->` gives `jsonb`, `->>` gives text", "Text: 14 of 37; a cast: 8", "No error in either case"],
         "show": ALL, "set": st(), "links": links(LR, RN),
         "code": {"title": "psql, database course", "lines": cut("box0 run_b0",
             "metadata -> 'risk' -> 'score'  AS arrow,",
             "metadata -> 'risk' ->> 'score' AS ...",
             " 91    | 91           | jsonb      | text",
             "metadata -> 'risk' ->> 'score' > '50'",
             "(metadata -> 'risk' ->> 'score')::int > 50",
             " compared_as_text | compared_as_int",
             "               14 |               8")},
         "beats": [
             {"say": "Two operators go into the tree. The arrow returns `jsonb`, and the double arrow returns text.",
              "voice": "Two operators go into the tree. The arrow returns J S O N B, and the double arrow returns text.",
              "mark": ["note"], "line": [0, 1, 2]},
             {"say": "Leo wants the slips with a score over 50. He reads each score with the double arrow.",
              "voice": "Leo wants the slips with a score over fifty. He reads each score with the double arrow.",
              "mark": ["leo"], "line": [3], "move": [[LR, "ping", 0]]},
             {"say": "Make a guess: of 37 slips, 8 score more than 50. How many does Leo count?",
              "voice": "Make a guess: of thirty-seven slips, eight score more than fifty. How many does Leo count?",
              "mark": ["leo"]},
             {"say": "He counts 14. Text compares character by character, so the text 8 comes after the text 50.",
              "voice": "He counts fourteen. Text compares character by character, so the text eight comes after the text fifty.",
              "mark": ["leo"], "line": [5, 6], "notes": [["left", "as text: 14", "danger"]]},
             {"say": "Six scores from 6 to 9 came in too, with no error. With a cast to a number, the count is 8.",
              "voice": "Six scores from six to nine came in too, with no error. With a cast to a number, the count is eight.",
              "mark": ["mia"], "line": [4, 6], "notes": [["right", "as a number: 8", "mint"]]},
         ]},
        {"part": 0, "title": "Containment asks what the note holds",
         "chips": ["`metadata @> '{...}'`", "Payments 3, 15 and 18", "`LIKE` also finds `velocity_hourly`"],
         "show": ALL, "set": st(), "links": links(MR, RN),
         "code": {"title": "risky_payments.sql", "lines": cut("risky risky0 box0 run_b0",
             "WHERE metadata @> '{\"risk\": {\"rules\":",
             "  [\"velocity\"]}}'",
             " payment_id",
             "          3",
             "         15",
             "         18",
             "OR metadata::text LIKE '%velocity%'")},
         "beats": [
             {"say": "Now Mia asks a better question: does the note hold the rule velocity?",
              "mark": ["mia"], "move": [[MR, "ping", 0]]},
             {"say": "The operator for that is containment. It is true when one document holds another, with the same shape inside.",
              "mark": ["note"], "line": [0, 1], "notes": [["top", "@>: the note holds this", "plain"]]},
             {"say": "Mia gets payments 3, 15 and 18.",
              "voice": "Mia gets payments three, fifteen and eighteen.",
              "mark": ["mia"], "line": [2, 3, 4, 5], "notes": [["right", "velocity: 3, 15, 18", "mint"]]},
             {"say": "A search with `LIKE` gives the same 3 slips today. Tomorrow it also matches a new rule, `velocity_hourly`.",
              "voice": "A search with like gives the same three slips today. Tomorrow it also matches a new rule, velocity hourly.",
              "mark": ["leo"], "line": [6], "notes": [["left", "LIKE: velocity_hourly too", "danger"]]},
             {"say": "The fraud notes look normal. So where do the copies come from?",
              "mark": ["ivy"]},
         ]},
        # ================= part 2: the GIN index
        {"part": 1, "title": "The archive has a million slips",
         "chips": ["`@>` with no index", "23,818 pages for 478 rows", "35 to 41 ms, each page read"],
         "show": ALL, "set": st(cab={"open": 1}), "links": links(),
         "code": {"title": "EXPLAIN, no index", "lines": cut("box1 run_b1",
             "WHERE metadata @> '{\"injected_dup\": true}';",
             " Gather (actual time=38.4..41.1 rows=478.00",
             "   Buffers: shared read=23818",
             "   ->  Parallel Seq Scan on payments")},
         "beats": [
             {"say": "Leo opens the archive. It holds 1,000,000 old slips, and 478 of them are marked as copies.",
              "voice": "Leo opens the archive. It holds one million old slips, and four hundred seventy-eight of them are marked as copies.",
              "mark": ["cab"], "line": [0], "notes": [["top", "1,000,000 slips, 478 copies", "sand"]]},
             {"say": "With no index, PostgreSQL reads each eight-kilobyte page of the table and tests each row. This is a sequential scan.",
              "voice": "With no index, Postgres reads each eight kilobyte page of the table and tests each row. This is a sequential scan.",
              "mark": ["leo"], "line": [3]},
             {"say": "Make a guess: how many pages for 478 rows?",
              "voice": "Make a guess: how many pages for four hundred seventy-eight rows?",
              "mark": ["cab"]},
             {"say": "It read 23,818 pages, or 186 megabytes. Three runs took 35 to 41 milliseconds.",
              "voice": "It read twenty-three thousand eight hundred eighteen pages, or one hundred eighty-six megabytes. Three runs took thirty-five to forty-one milliseconds.",
              "mark": ["leo"], "line": [1, 2], "notes": [["left", "every page: 23,818", "danger"]]},
             {"say": "A B-tree index keeps whole values in order. It cannot answer: does this key occur somewhere inside?",
              "voice": "A B tree index keeps whole values in order. It cannot answer: does this key occur somewhere inside?",
              "mark": ["cab"]},
         ]},
        {"part": 1, "title": "The card index reads seventeen pages",
         "chips": ["`USING gin (metadata)`", "17 pages, 0.14 to 0.16 ms", "A recheck of each row"],
         "show": ALL, "set": st(cards={"open": [[1, "dup"]]}), "links": links(),
         "code": {"title": "EXPLAIN, with the GIN index", "lines": cut("box1 run_b1",
             "CREATE INDEX payments_metadata_gin",
             "  ON payments USING gin (metadata);",
             " Bitmap Heap Scan on payments",
             "   Recheck Cond: (metadata @> ...",
             "   Heap Blocks: exact=14",
             "   Buffers: shared hit=17",
             "   ->  Bitmap Index Scan on ...")},
         "beats": [
             {"say": "Mia uses the card index, as at the back of a book. For each key and each value, a card lists the slips.",
              "mark": ["cards"], "line": [0, 1], "notes": [["right", "a card for each value", "sand"]]},
             {"say": "In the code, the card index is a GIN index, a generalized inverted index.",
              "voice": "In the code, the card index is a G I N index, a generalized inverted index.",
              "mark": ["cards"], "notes": [["top", "card index: a GIN index", "sand"]]},
             {"say": "For containment, PostgreSQL looks up each key and value of the small document. It reads only the slips on each list.",
              "voice": "For containment, Postgres looks up each key and value of the small document. It reads only the slips on each list.",
              "mark": ["mia"], "line": [6]},
             {"say": "The same query read 17 pages: 3 of the index and 14 of the table. It took 0.14 to 0.16 milliseconds.",
              "voice": "The same query read seventeen pages: three of the index and fourteen of the table. It took zero point one four to zero point one six milliseconds.",
              "mark": ["mia"], "line": [4, 5], "notes": [["right", "17 pages, not 23,818", "mint"]]},
             {"say": "The plan has a recheck, because the index does not keep how the keys nest. The index was 8856 kilobytes.",
              "voice": "The plan has a recheck, because the index does not keep how the keys nest. The index was eight thousand eight hundred fifty-six kilobytes.",
              "mark": ["cards"], "line": [2, 3]},
         ]},
        {"part": 1, "title": "The card index has two limits",
         "chips": ["`->>` makes text", "Velocity: 88% of the pages", "46 to 49 ms against 62 to 66"],
         "show": ALL, "set": st(cards={"open": [[1, "dup"]]}), "links": links(),
         "code": {"title": "EXPLAIN, the same question", "lines": cut("box1 run_b1",
             "WHERE metadata ->> 'injected_dup' = 'true';",
             " Gather (actual time=27.0..29.5 rows=478.00",
             "   Buffers: shared hit=470 read=23348",
             "   ->  Parallel Seq Scan on payments")},
         "beats": [
             {"say": "First limit: the index serves the `jsonb` operators, such as containment. Leo asks the same question with the double arrow.",
              "voice": "First limit: the index serves the J S O N B operators, such as containment. Leo asks the same question with the double arrow.",
              "mark": ["leo"], "line": [0]},
             {"say": "That query read all 23,818 pages again. The double arrow makes text, and the index holds no text.",
              "voice": "That query read all twenty-three thousand eight hundred eighteen pages again. The double arrow makes text, and the index holds no text.",
              "mark": ["cab"], "line": [1, 2, 3], "set": {"cab": {"open": 1}}, "notes": [["left", "->>: every page again", "danger"]]},
             {"say": "Second limit: the index helps only when it lets PostgreSQL read less. The rule velocity fired on 50,188 payments.",
              "voice": "Second limit: the index helps only when it lets Postgres read less. The rule velocity fired on fifty thousand one hundred eighty-eight payments.",
              "mark": ["cards"]},
             {"say": "Those rows sit on 88% of the pages. Through the index, the count took 46 to 49 milliseconds.",
              "voice": "Those rows sit on eighty-eight percent of the pages. Through the index, the count took forty-six to forty-nine milliseconds.",
              "mark": ["mia"], "notes": [["right", "a common rule: small gain", "plain"]]},
             {"say": "The sequential scan took 62 to 66 milliseconds. Times change with the load, and the page counts stay.",
              "voice": "The sequential scan took sixty-two to sixty-six milliseconds. Times change with the load, and the page counts stay.",
              "mark": ["leo"]},
         ]},
        # ================= part 3: check, then insert; ON CONFLICT DO NOTHING
        {"part": 2, "title": "Both baristas look, and neither finds slip seventeen",
         "chips": ["A `SELECT`, then an `INSERT`", "Both checks count 0", "The latte is paid two times"],
         "show": ALL, "set": st(), "links": links(LR, MR),
         "code": {"title": "The plain plan, in Kotlin", "lines": cut("text",
             "if (payments.findByUid(msg.uid) == null) {",
             "    payments.insert(msg)",
             "}")},
         "beats": [
             {"say": "Back at the morning rush. Ivy hears nothing after her order, so she orders again.",
              "mark": ["ivy"]},
             {"say": "Leo gets slip 17, and Mia gets the copy of slip 17, at the same moment.",
              "voice": "Leo gets slip seventeen, and Mia gets the copy of slip seventeen, at the same moment.",
              "mark": ["leo", "mia"], "notes": [["top", "slip 17, two times", "sand"]]},
             {"say": "In the code, the slip number is `payment_uid`, an idempotency key. The same payment always has the same key.",
              "voice": "In the code, the slip number is payment U I D, an idempotency key. The same payment always has the same key.",
              "mark": ["rail"], "notes": [["top", "slip number: idempotency key", "sand"]]},
             {"say": "A card network delivers each message at least once. A sender that gets no reply sends it again.",
              "mark": ["ivy"]},
             {"say": "So each barista looks along the rail first. Each check counts 0, because the other slip is not committed yet.",
              "voice": "So each barista looks along the rail first. Each check counts zero, because the other slip is not committed yet.",
              "mark": ["rail"], "line": [0, 1, 2],
              "move": [[LR, "ping", 0], [MR, "ping", 200], [LR, "ping", 1300, "back"], [MR, "ping", 1500, "back"]],
              "notes": [["left", "check: 0 rows", "danger"], ["right", "check: 0 rows", "danger"]]},
         ]},
        {"part": 2, "title": "Only the unique index stops the copy",
         "chips": ["Two sessions, A and B", "B waits, then gets 23505", "One error ends a batch of 500"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Here is the race in two psql sessions. Leo is session A, and Mia is session B.",
              "voice": "Here is the race in two P S Q L sessions. Leo is session A, and Mia is session B.",
              "n": 2, "hi": ["p:Leo: A", "p:Mia: B"]},
             {"say": "Leo counts the slips with that uid and gets 0. Mia counts and gets 0 too.",
              "voice": "Leo counts the slips with that U I D and gets zero. Mia counts and gets zero too.",
              "n": 4, "hi": ["m1", "m3"]},
             {"say": "Leo inserts. His row goes into the unique index at once, marked as not committed yet.",
              "n": 5, "hi": ["m4"]},
             {"say": "Mia inserts. Her insert finds that entry, and it waits for Leo.",
              "n": 6, "hi": ["m5"]},
             {"say": "Leo commits, and Mia fails: duplicate key value, a unique violation. The data stays correct only because the column is unique.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "But an error ends the transaction. A worker that stores 500 messages in one transaction loses all 500.",
              "voice": "But an error ends the transaction. A worker that stores five hundred messages in one transaction loses all five hundred.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 2, "title": "The hook decides; the copy goes in the bin",
         "chips": ["`ON CONFLICT (payment_uid) DO NOTHING`", "B waits 1.5 s, then `INSERT 0 0`", "No row back means a repeat"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17"]}), "links": links(LR, MR, RB),
         "code": {"title": "psql, session B", "lines": cut("box2 run_b2",
             "INSERT INTO payments (payment_uid, ...",
             "ON CONFLICT (payment_uid) DO NOTHING",
             "RETURNING payment_id;",
             " payment_id",
             "------------",
             "(0 rows)",
             "INSERT 0 0")},
         "beats": [
             {"say": "Now the rail gets one hook for each slip number. In the code, the hook is the unique index.",
              "mark": ["rail"], "notes": [["top", "a hook: the unique index", "sand"]]},
             {"say": "Leo hangs slip 17. Mia finds the hook taken, and she waits to see if his slip stays.",
              "voice": "Leo hangs slip seventeen. Mia finds the hook taken, and she waits to see if his slip stays.",
              "mark": ["rail"], "move": [[LR, "write", 0], [MR, "write", 700]]},
             {"say": "In the code, the insert gets `ON CONFLICT DO NOTHING`. The insert asks the unique index and writes in one step.",
              "voice": "In the code, the insert gets on conflict do nothing. The insert asks the unique index and writes in one step.",
              "mark": ["rail"], "line": [0, 1, 2]},
             {"say": "Mia waited about 1.5 seconds for Leo. Then she got 0 rows and no error, and the copy went in the bin.",
              "voice": "Mia waited about one point five seconds for Leo. Then she got zero rows and no error, and the copy went in the bin.",
              "mark": ["bin"], "line": [5, 6], "set": {"bin": {"ticket": "17"}}, "move": [[RB, "empty", 0]],
              "notes": [["right", "0 rows, no error", "mint"]]},
             {"say": "With `RETURNING payment_id`, one row back means a new payment, and no row means a repeat.",
              "voice": "With returning payment id, one row back means a new payment, and no row means a repeat.",
              "mark": ["mia"], "line": [2, 3]},
             {"say": "A check in a separate statement can be out of date. The unique index sees the uncommitted row too.",
              "mark": ["rail"], "notes": [["top", "let the index decide", "mint"]]},
         ]},
        # ================= part 4: DO UPDATE with a guard
        {"part": 3, "title": "Slip twenty brings news, so the row changes",
         "chips": ["`ON CONFLICT ... DO UPDATE`", "20: pending to succeeded", "`EXCLUDED` is the new slip"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}, note=NOTE_20), "links": links(LR, RN),
         "code": {"title": "psql, database course", "lines": cut("box3 run_b3",
             "INSERT INTO payments AS p (payment_uid, ...",
             "ON CONFLICT (payment_uid) DO UPDATE",
             "SET status = EXCLUDED.status",
             "WHERE p.status = 'pending'",
             "  AND EXCLUDED.status <> 'pending'",
             "RETURNING p.payment_id, old.status ...",
             "         20 | pending    | succeeded")},
         "beats": [
             {"say": "Some copies carry news. A card payment comes in two messages with the same uid.",
              "voice": "Some copies carry news. A card payment comes in two messages with the same U I D.",
              "mark": ["note"]},
             {"say": "Slip 20 says pending: the bank holds the money. The second slip says succeeded.",
              "voice": "Slip twenty says pending: the bank holds the money. The second slip says succeeded.",
              "mark": ["note"], "notes": [["top", "20: pending, then succeeded", "sand"]]},
             {"say": "Leo takes the news to the hook, and the note now says succeeded.",
              "mark": ["note"], "set": {"note": {"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}},
              "move": [[LR, "write", 0], [RN, "write", 900]], "line": [6]},
             {"say": "In the code, this is `ON CONFLICT DO UPDATE`. `EXCLUDED` is the row that the insert proposed.",
              "voice": "In the code, this is on conflict do update. Excluded is the row that the insert proposed.",
              "mark": ["note"], "line": [1, 2]},
             {"say": "An insert that becomes an update is an upsert. But messages can arrive late, and out of order.",
              "mark": ["rail"], "notes": [["top", "an upsert", "plain"]]},
         ]},
        {"part": 3, "title": "A late copy moves slip twenty back",
         "chips": ["No `WHERE`: no guard", "succeeded back to pending", "With the guard: 0 rows"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]},
                                note={"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}),
         "links": links(MR, RN),
         "code": {"title": "Output of the box", "lines": cut("box3 run_b3",
             " payment_id | old_status | new_status",
             "         20 | succeeded  | pending",
             "(1 row)",
             "-- 2. the same capture again",
             "(0 rows)")},
         "beats": [
             {"say": "Then a late copy of slip 20 says pending again. Mia runs the upsert with no guard.",
              "voice": "Then a late copy of slip twenty says pending again. Mia runs the upsert with no guard.",
              "mark": ["mia"], "move": [[MR, "write", 0], [RN, "write", 900]]},
             {"say": "Make a guess: what does the note say now?",
              "mark": ["note"]},
             {"say": "It says pending. The late copy moved a finished payment back, with no error.",
              "mark": ["note"], "set": {"note": {"title": "slip 20", "rows": ["pending", "", ""], "color": "#9fd3f0"}},
              "line": [0, 1, 2], "notes": [["right", "no guard: back to pending", "danger"]]},
             {"say": "So the `WHERE` is the guard. Only a pending row moves, and only to a final status.",
              "voice": "So the where clause is the guard. Only a pending row moves, and only to a final status.",
              "mark": ["note"], "set": {"note": {"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}},
              "notes": [["right", "the guard: forward only", "mint"]]},
             {"say": "With the guard, a repeat of the capture returned 0 rows and changed nothing.",
              "voice": "With the guard, a repeat of the capture returned zero rows and changed nothing.",
              "mark": ["mia"], "line": [3, 4]},
         ]},
        {"part": 3, "title": "RETURNING says what changed, and three rules hold",
         "chips": ["`RETURNING old, new`", "One row cannot change two times", "Ids get gaps: 45, not 38"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]},
                                note={"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}),
         "links": links(LR, RN),
         "code": {"title": "psql, database course", "lines": cut("box3 run_b3 worked",
             "         45 | ∅          | pending",
             "ERROR:  ON CONFLICT DO UPDATE command cannot",
             "  affect row a second time",
             "SELECT DISTINCT ON (payment_uid) *",
             "FROM inbound",
             "ORDER BY payment_uid, status = 'pending'")},
         "beats": [
             {"say": "`RETURNING old.status, new.status` is new in PostgreSQL 18. For an insert, `old` is NULL.",
              "voice": "Returning old status and new status is new in Postgres eighteen. For an insert, old is null.",
              "mark": ["note"], "line": [0]},
             {"say": "For an update, both have values. For a skipped row, no row comes back.",
              "mark": ["leo"]},
             {"say": "So one statement tells the worker what it did.",
              "mark": ["leo"]},
             {"say": "Rule one: the conflict target needs a unique index or a unique constraint on that column.",
              "mark": ["rail"]},
             {"say": "Rule two: one statement cannot change one row two times. A batch with slip 20 two times failed.",
              "voice": "Rule two: one statement cannot change one row two times. A batch with slip twenty two times failed.",
              "mark": ["leo"], "line": [1, 2], "notes": [["left", "one row, two changes: error", "danger"]]},
             {"say": "The fix keeps one message for each uid, with `DISTINCT ON`, before the upsert.",
              "voice": "The fix keeps one message for each U I D, with distinct on, before the upsert.",
              "mark": ["leo"], "line": [3, 4, 5]},
             {"say": "Rule three: each try takes a number from the sequence, also on a conflict. The new payment got id 45, not 38.",
              "voice": "Rule three: each try takes a number from the sequence, also on a conflict. The new payment got id forty-five, not thirty-eight.",
              "mark": ["rail"], "line": [0], "notes": [["top", "ids have gaps", "plain"]]},
         ]},
        # ================= part 5: MERGE
        {"part": 4, "title": "At night, one MERGE corrects the totals board",
         "chips": ["`MERGE ... USING ... ON`", "Three classes of rows", "ON CONFLICT cannot delete"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}), "links": links(LB),
         "code": {"title": "settle_month.sql", "lines": cut("settle",
             "MERGE INTO merchant_month_totals AS t",
             "USING (SELECT merchant_id, ...",
             "ON t.merchant_id = s.merchant_id ...",
             "WHEN MATCHED AND ...",
             "  UPDATE SET gross_minor = ...",
             "WHEN NOT MATCHED THEN",
             "  INSERT (merchant_id, month, ...",
             "WHEN NOT MATCHED BY SOURCE AND ...")},
         "beats": [
             {"say": "After the shop closes, the totals board shows one line for each shop and month. Each line holds the sum of its paid slips.",
              "mark": ["board"], "notes": [["top", "the totals board", "sand"]]},
             {"say": "In the code, the board is the table `merchant_month_totals`. A night job computes the totals again.",
              "voice": "In the code, the board is the table merchant month totals. A night job computes the totals again.",
              "mark": ["board"], "line": [0]},
             {"say": "Leo runs the night job. The source is a query: the February totals, one row for each shop.",
              "mark": ["leo"], "line": [1], "move": [[LB, "msg", 0]]},
             {"say": "`MERGE` joins the board to the source. A line in both is matched, and a line in the source only is not matched.",
              "voice": "Merge joins the board to the source. A line in both is matched, and a line in the source only is not matched.",
              "mark": ["board"], "line": [2, 3, 4, 5, 6]},
             {"say": "A line on the board only is not matched by source. That class came in PostgreSQL 17.",
              "voice": "A line on the board only is not matched by source. That class came in Postgres seventeen.",
              "mark": ["board"], "line": [7], "notes": [["top", "matched, new, or gone", "plain"]]},
         ]},
        {"part": 4, "title": "Shop one updated, shop two out, shop three in",
         "chips": ["`merge_action()`", "6120 to 8620; 3 in with 275", "Right rows stay untouched"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}), "links": links(LB),
         "code": {"title": "Output of the MERGE", "lines": cut("box4 run_b4",
             " action | merchant_id | ... | new_gross",
             " UPDATE |           1 | ... |      8620",
             " DELETE |           2 | ... |         ∅",
             " INSERT |           3 | ... |       275",
             "MERGE 3")},
         "beats": [
             {"say": "Make a guess: which lines does the job change?",
              "mark": ["board"]},
             {"say": "Shop 1 goes from 6120 to 8620. A payment came after the last run.",
              "voice": "Shop one goes from six thousand one hundred twenty to eight thousand six hundred twenty. A payment came after the last run.",
              "mark": ["board"], "line": [1], "set": {"board": {"rows": ["!1: 8620", "2: old", "4: ok", "7: ok"]}},
              "move": [[LB, "msg", 0]]},
             {"say": "Shop 2 goes away, because its payment failed later.",
              "voice": "Shop two goes away, because its payment failed later.",
              "mark": ["board"], "line": [2], "set": {"board": {"rows": ["!1: 8620", "4: ok", "7: ok", ""]}}},
             {"say": "Shop 3 comes in with 275.",
              "voice": "Shop three comes in with two hundred seventy-five.",
              "mark": ["board"], "line": [3], "set": {"board": BOARD_NEW}, "notes": [["top", "update, delete, insert", "mint"]]},
             {"say": "Shops 4 and 7 were right. The test `IS DISTINCT FROM` on the matched branch leaves them alone.",
              "voice": "Shops four and seven were right. The test is distinct from, on the matched branch, leaves them alone.",
              "mark": ["board"], "line": [4], "set": {"board": BOARD_NEW}},
         ]},
        {"part": 4, "title": "No month test, and January goes too",
         "chips": ["`NOT MATCHED BY SOURCE`", "Two January rows deleted", "The source holds February only"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}, board=BOARD_NEW), "links": links(LB),
         "code": {"title": "The same MERGE, no month test", "lines": cut("box4 run_b4",
             "WHEN NOT MATCHED BY SOURCE THEN",
             "    DELETE",
             "RETURNING merge_action() AS action, ...",
             " DELETE |           1 | 2026-01-01",
             " DELETE |           4 | 2026-01-01",
             "MERGE 2")},
         "beats": [
             {"say": "Look at the delete branch. The source holds February only.",
              "mark": ["board"], "line": [0, 1]},
             {"say": "So each January line is also not matched by source. Leo runs the job again with no month test.",
              "mark": ["leo"], "move": [[LB, "msg", 0]]},
             {"say": "It deletes the two January lines.",
              "mark": ["board"], "line": [3, 4, 5], "notes": [["left", "January: deleted", "danger"]]},
             {"say": "So the delete branch needs its own month test. `RETURNING merge_action()` shows the action of each row.",
              "voice": "So the delete branch needs its own month test. Returning merge action shows the action of each row.",
              "mark": ["board"], "line": [2], "notes": [["top", "AND t.month = ...", "mint"]]},
             {"say": "One night, Leo and Mia both start the job. What happens then?",
              "mark": ["leo", "mia"]},
         ]},
        # ================= part 6: MERGE in a race
        {"part": 5, "title": "Two night jobs collide on shop three",
         "chips": ["Two MERGEs of a new key", "Both choose INSERT", "B fails after 1.5 s: 23505"],
         "flat": {"svg": SEQ_MERGE},
         "beats": [
             {"say": "The board has no line for shop 3 yet. Leo merges it in an open transaction: merge one.",
              "voice": "The board has no line for shop three yet. Leo merges it in an open transaction: merge one.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Mia runs the same merge. Merge puts each row in its class from the data that it sees when it starts.",
              "n": 3, "hi": ["m2"]},
             {"say": "The line of Leo is not committed, so Mia sees no line. She chooses insert, and her insert waits.",
              "n": 4, "hi": ["m3"]},
             {"say": "Leo commits. After 1.5 seconds, Mia fails with a unique violation on the primary key.",
              "voice": "Leo commits. After one point five seconds, Mia fails with a unique violation on the primary key.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Nothing in merge waits and looks again. Merge decides before the write.",
              "n": 6, "hi": ["m3"]},
         ]},
        {"part": 5, "title": "ON CONFLICT waits, then updates",
         "chips": ["`ON CONFLICT (merchant_id, month)`", "`INSERT 0 1`, then `00000`", "Two MERGEs: a lock, or a retry"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}), "links": links(LB, MB),
         "code": {"title": "psql, session B", "lines": cut("box5 run_ob",
             "INSERT INTO merchant_month_totals VALUES ...",
             "ON CONFLICT (merchant_id, month) DO UPDATE",
             "SET gross_minor = EXCLUDED.gross_minor, ...",
             "INSERT 0 1",
             "Time: 1505.123 ms (00:01.505)",
             "00000",
             "           3 | 2026-02-01 |         275 |")},
         "beats": [
             {"say": "Now the same race with `INSERT ON CONFLICT DO UPDATE`. Leo inserts the line for shop 3.",
              "voice": "Now the same race with insert on conflict do update. Leo inserts the line for shop three.",
              "mark": ["leo"], "line": [0, 1, 2], "move": [[LB, "msg", 0]]},
             {"say": "Mia waits again for Leo. Then she takes the update branch, with no error.",
              "mark": ["mia"], "line": [3, 4, 5], "move": [[MB, "msg", 0]], "notes": [["right", "INSERT 0 1, no error", "mint"]]},
             {"say": "The board holds one line for shop 3, with 275.",
              "voice": "The board holds one line for shop three, with two hundred seventy-five.",
              "mark": ["board"], "line": [6], "set": {"board": {"rows": ["1: 6120", "2: old", "!3: 275", "4: ok"]}}},
             {"say": "The difference is the place of the decision. On conflict asks the unique index in the same step as the write.",
              "mark": ["board"]},
             {"say": "So messages from a queue go through on conflict. Merge stays for one night job at a time.",
              "mark": ["leo", "mia"], "notes": [["left", "a queue: ON CONFLICT", "plain"], ["right", "one job: MERGE", "plain"]]},
             {"say": "If two merges can start together, take a lock first, or catch the unique violation and run the job again.",
              "mark": ["board"], "notes": [["top", "lock first, or run again", "plain"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "7 of 8 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub09 run_TEST-sfz.sql.l09.JsonbUpsertMergeTest",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz ...",
             "./gradlew :sql:test --tests 'sfz.sql.l09.*'",
             "8 tests completed, 7 failed",
             "labs/sql/src/main/resources/sfz/sql/l09/risky_payments.sql",
             "labs/sql/src/main/resources/sfz/sql/l09/ingest_payment.sql",
             "labs/sql/src/main/resources/sfz/sql/l09/settle_month.sql",
             "./gradlew :sql:test --tests 'sfz.sql.l09.*'",
             "ingest_payment stores a message once when two sessions...",
             "tests=\"8\" skipped=\"0\" failures=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL 18 with Docker, and open psql.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres eighteen with Docker, and open P S Q L.",
              "line": [0, 1, 2]},
             {"say": "Run the boxes by hand. For the races, open two terminals, A and B, and watch B wait.",
              "line": [2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, 7 of the 8 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, seven of the eight tests failed at first.",
              "line": [3, 4]},
             {"say": "Fix the three files: the score as a number, one upsert with the guard, and a merge for March only.",
              "line": [5, 6, 7]},
             {"say": "One test runs the ingest in two sessions at the same moment. With the reference answer, all 8 tests passed.",
              "voice": "One test runs the ingest in two sessions at the same moment. With the reference answer, all eight tests passed.",
              "line": [8, 9, 10]},
         ]},
        {"part": 5, "title": "Next morning, the copy goes in the bin",
         "chips": ["One `INSERT ... ON CONFLICT`", "No SELECT before the insert", "A check in the app"],
         "show": ALL, "set": st(rail={"orders": ["12", "13", "17", "20"]}, board=BOARD_NEW), "links": links(LR, MR, RB),
         "code": {"title": "ingest_payment.sql", "lines": cut("ingest",
             "INSERT INTO payments AS p (payment_uid, ...",
             "SELECT payment_uid, card_id, ...",
             "FROM inbound",
             "ON CONFLICT (payment_uid) DO UPDATE",
             "SET status = EXCLUDED.status",
             "WHERE p.status = 'pending'",
             "  AND EXCLUDED.status <> 'pending'",
             "RETURNING p.payment_id, ...")},
         "beats": [
             {"say": "The next morning, Ivy orders again. The copy of her slip finds the hook taken, and it goes in the bin.",
              "mark": ["bin"], "set": {"bin": {"ticket": "17"}}, "move": [[MR, "write", 0], [RB, "empty", 900]], "line": [3],
              "notes": [["top", "one latte, one payment", "mint"]]},
             {"say": "A late pending changes nothing, and the totals board is right.",
              "mark": ["board"], "line": [4, 5, 6]},
             {"say": "Commit to the database first, and acknowledge the batch to the queue second. A crash between them only sends the batch again.",
              "mark": ["leo"]},
             {"say": "In your code, look for a select before an insert, to be safe. Each test passes, because a test sends one message at a time.",
              "mark": ["rail"], "notes": [["top", "a SELECT before an INSERT?", "sand"]]},
             {"say": "Replace it with one statement: insert, on conflict on the idempotency key, and returning. Then the hook decides.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 7]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"returning", "morning", "nothing", "thing", "string", "pending", "something", "during"}
    for s, stp in enumerate(STORY["steps"]):
        if len(stp["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(stp['title'].split())} words")
        for b, bt in enumerate(stp["beats"]):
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
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/sql-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
