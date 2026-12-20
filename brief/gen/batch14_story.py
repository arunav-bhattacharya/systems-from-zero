#!/usr/bin/env python3
"""The story video of batch-14, "What batch output is for: ETL, ML features and serving data": writes
content/story/batch-14.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch14_stage.py):
the same coffee shop, the same chargeback board, camera, album, store rack and till, and it plays alone.

The plan:
- The place: your coffee shop. Customers pay by card at the till, and some payments are fraud. A whiteboard counts the chargebacks of each card; the receipts stay in a shoebox.
- The people: Nina, the manager (the nightly jobs), Omar, who builds the training data of a fraud rule, and Ben at the till (the live app that approves payments).
- The stake: Omar's rule looks excellent on old payments and does worse at the till; one morning the till reads scores that are half old and half new.
- Steps 1 to 3 (part 1, ETL, ELT and dbt): a batch output has a reader; ETL sums the receipts elsewhere and throws them away (86% use out-of-date data, 62% wait for engineers); ELT keeps each receipt and transforms inside the warehouse; dbt models, ref() and the data tests.
- Steps 4 and 5 (part 2, the newest row leaks the future): labels and features; the fraud of 10 October and the board that says 1 from 13 October; label leakage; PointInTimeDemo: 150,000 leaks against 0, recall 98% and precision 16% against 62% and 31%, live 62%.
- Steps 6 to 10 (part 3, two times on each row): the midnight photo printed at 02:00 (asOf and computedAt); the history of card 1 and the payment at 01:00 that gets 0; a sequence diagram of the rows, the reprint and three labels; the three-part rule and the DuckDB ASOF JOIN that leaks; Feast and its option filter_by_created_timestamp.
- Steps 11 to 13 (part 4, build the store, then switch): one UPDATE per shop, three ways to break (2 ms assumed, 5,000 seconds); BulkLoadDemo: one read saw 576 new and 424 old; the sorted file of 23.0 MB and the switch of 594 to 895 microseconds; the RocksDB bulk load.
- Steps 14 to 16 (part 5, one rename of CURRENT): version folders and the tag current; ServingStore.publish with ATOMIC_MOVE and the POSIX rename; a sequence diagram of three nights (a crash, a bad build, a rollback); the clean-up, Iceberg, RocksDB, Elasticsearch aliases.
- Step 17: how to do it: the lab command, 8 of 8 tests fail, the exercises, the swap demo.
- Step 18: the return.
- The first fix that fails: a nightly photo of the board, joined by the moment that it is about. A photo of midnight printed at 02:00 still leaks into a payment at 01:00 (the DuckDB ASOF JOIN gave 1). For the till: rewrite the scores in place, and a read mixes two nights.
- The turn: a photo counts only when it is about a moment at or before the label, was in the album by then, and is inside the TTL. For the till, Nina builds the whole night in a new folder and moves one pointer, current, in one rename.
- The real thing: latestJoin and pointInTimeJoin of FraudData.kt, the test history of card 1, the output of PointInTimeDemo, BulkLoadDemo and SwapDemo, ServingStore.publish and open, the dbt and Feast facts of the lesson, in code panels.
- The cost or the limit: a join on one time alone leaks again; each version is a full copy, so ten changed scores still mean a build of all of them.
- The return: the next morning the till reads one whole night, and Omar trains on photos that were in the album. In your code, look for a join to a table of current values, and for a job that writes into a live table row by row.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch14_stage import STAGE, S_B, B_C, C_A, A_O        # noqa: E402
from flat import seq                                      # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/batch-14"
LESSON = json.loads((ROOT / "content/lessons/batch-14.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {}) or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "fd": (LAB / "solution/kotlin/sfz/batch/l14/FraudData.kt").read_text(),
    "ss": (LAB / "solution/kotlin/sfz/batch/l14/ServingStore.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/batch/l14/PointInTimeTest.kt").read_text(),
    "box1": _try(1), "box2": _try(2), "box3": _try(3), "box4": _try(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "retro": (ROOT / "brief/retrofit/batch-14.md").read_text().replace("`", ""),
}
if RUN.is_dir():
    for f in RUN.glob("*.txt"):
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


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["board", "box", "camera", "album", "omar", "nina", "rack", "till"]
ROWS0 = ["c1: 0", "c2: 0", "c3: 1"]
ROWS1 = ["c1: 1", "c2: 0", "c3: 1"]
P0 = {"pages": ["1 Nov", "", ""]}
P2 = {"pages": ["1 Nov", "2 Nov", ""]}
P3 = {"pages": ["1 Nov", "2 Nov", "2 Nov"]}
V1 = {"folders": [["v1"]], "cur": 0}
V3 = [["v1"], ["v2", "half"], ["v3"]]


def S(board=ROWS1, fill=3, album=P3, rack=V1):
    return {"board": {"rows": board, "torn": False}, "box": {"fill": fill}, "album": album, "rack": rack}


things = json.loads(json.dumps(STAGE["things"]))

# ---- flat pictures
SEQ_ROWS = seq(["Nina's job", "Album", "Omar's join"], [
    {"from": "Nina's job", "to": "Album", "label": "1 Nov row, at 02:00"},
    {"from": "Omar's join", "to": "Album", "label": "label 2 Nov 01:00?"},
    {"from": "Album", "to": "Omar's join", "label": "1 Nov row: 0", "kind": "reply"},
    {"from": "Nina's job", "to": "Album", "label": "2 Nov row: 1"},
    {"from": "Nina's job", "to": "Album", "label": "2 Nov fix, 6 Nov: 2"},
    {"from": "Omar's join", "to": "Album", "label": "label 6 Nov 03:00?"},
    {"from": "Album", "to": "Omar's join", "label": "the fix: 2", "kind": "reply"},
], label="The nightly job writes rows to the album; a label gets only a row that the album held at its time")

SEQ_SWAP = seq(["Nightly job", "CURRENT", "Ben's till"], [
    {"from": "Nightly job", "to": "CURRENT", "label": "night 1: v1"},
    {"from": "CURRENT", "to": "Ben's till", "label": "v1: score 17", "kind": "reply"},
    {"from": "Nightly job", "to": "Nightly job", "label": "v2 dies at 400"},
    {"from": "CURRENT", "to": "Ben's till", "label": "still v1: 17", "kind": "reply"},
    {"from": "Nightly job", "to": "CURRENT", "label": "night 3: v3"},
    {"from": "CURRENT", "to": "Ben's till", "label": "v3: score 0", "kind": "reply"},
    {"from": "Nightly job", "to": "CURRENT", "label": "rollback: v1"},
    {"from": "CURRENT", "to": "Ben's till", "label": "v1: score 17", "kind": "reply"},
], label="Three nights: a good build, a build that dies, a bad build and a rollback, each a move of CURRENT")

STORY = {
    "slug": "batch-14", "lesson": "batch-14", "section": 0,
    "title": "A photo in the album, a folder on the rack: honest batch output",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": dict(STAGE["slots"], left={"wide": [-262, 110], "phone": [0, 174]}, right={"wide": [262, 64], "phone": [0, 202]}),
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: ETL, ELT and what dbt does
        {"part": 0, "title": "The fraud rule looks excellent, then fails live",
         "chips": ["A fraud rule from a board", "Excellent on old payments", "Worse at the till"],
         "show": ALL, "set": S(ROWS0, album=P2),
         "beats": [
             B("It is your coffee shop. Customers pay by card at Ben's till, and some payments are fraud.",
               mark=["till"], notes=[["top", "your coffee shop", "sand"]]),
             B("A chargeback means that the bank takes the money back from the shop. The cardholder said: I did not make this payment.",
               mark=["till"]),
             B("Nina, the manager, keeps a whiteboard with the chargebacks of each card. Each night, Nina writes it from the receipts.",
               mark=["board"], move=[[S_B, "write", 0], [S_B, "write", 700]],
               notes=[["top", "chargebacks for each card", "sand"]]),
             B("Omar builds a fraud rule from that board. On old payments, the rule looks excellent.",
               mark=["omar"], move=[[A_O, "req", 0]]),
             B("At the till, it does much worse. And one morning, the till reads scores that are half old and half new.",
               mark=["till"], notes=[["top", "excellent old, worse live", "danger"]]),
             B("Both problems come from the output of a nightly batch job. So where does that output go?",
               mark=["nina"]),
         ]},
        {"part": 0, "title": "The old plan threw the receipts away",
         "chips": ["ETL: extract, transform, load", "Only finished data went in", "A new question needs a lost field"],
         "show": ALL, "set": S(ROWS0, album=P2),
         "beats": [
             B("A batch job ends with an output, and the output has a reader.",
               mark=["nina"]),
             B("Four readers are common: tables for analysts, reports, training data for machine learning, and data for the live app.",
               mark=["omar"], notes=[["top", "four readers of the output", "plain"]]),
             B("The old plan summed the receipts at another desk, wrote the board, and threw the receipts away.",
               mark=["box"], set={"box": {"fill": 0}}),
             B("In the code, that is ETL: extract, transform, then load. Warehouse computers cost a lot, so only finished data went in.",
               "In the code, that is E T L: extract, transform, then load. Warehouse computers cost a lot, so only finished data went in.",
               mark=["box"], set={"box": {"fill": 0}}, notes=[["left", "ETL: raw data gone", "danger"]]),
             B("Then Omar asks a new question, and it needs a field that the transform dropped. The receipts are gone.",
               mark=["omar"], set={"box": {"fill": 0}}),
             B("In one survey, 86% of analysts use out-of-date data. 62% wait for engineers many times a month.",
               "In one survey, eighty-six percent of analysts use out of date data. Sixty-two percent wait for engineers many times a month.",
               mark=["omar"], set={"box": {"fill": 0}}, notes=[["top", "86% use out-of-date data", "danger"]]),
         ]},
        {"part": 0, "title": "Keep every receipt, and shape it later",
         "chips": ["ELT, and dbt models with `ref()`", "Raw first, SQL in the warehouse", "dbt does not load raw tables"],
         "show": ALL, "set": S(ROWS0, album=P2),
         "code": {"title": "dbt, in the lesson", "lines": cut("text",
             "each transform is a model:",
             "one SELECT in one file",
             "ref('stg_payments')",
             "to build the dependency graph",
             "unique, not_null, accepted_values",
             "and relationships")},
         "beats": [
             B("So the shop keeps each receipt in the shoebox, and writes the board from it later.",
               mark=["box"], move=[[S_B, "write", 0], [S_B, "write", 700]],
               notes=[["left", "ELT: raw first, SQL later", "mint"]]),
             B("That is ELT: load the raw data first, then transform it inside the warehouse with SQL.",
               "That is E L T: load the raw data first, then transform it inside the warehouse with S Q L.",
               mark=["box"]),
             B("In dbt, each transform is a model: one `SELECT` in one file.",
               "In D B T, each transform is a model: one select in one file.",
               mark=["board"], line=[0, 1]),
             B("A model names the models that it reads with `ref`. dbt uses these references to run the models in the correct order.",
               "A model names the models that it reads with ref. D B T uses these references to run the models in the correct order.",
               mark=["board"], line=[2, 3]),
             B("dbt also runs data tests. A relationships test checks that the shop of each payment exists.",
               "D B T also runs data tests. A relationships test checks that the shop of each payment exists.",
               mark=["board"], line=[4, 5]),
             B("Now Omar wants training data from the board. Which value of the board belongs to each payment?",
               mark=["omar"], move=[[A_O, "req", 0]]),
         ]},
        # ================= part 2: the newest row leaks the future
        {"part": 1, "title": "Today's board tells the model the answer",
         "chips": ["A join to the newest feature row", "Fraud on 10 Oct, chargeback on 12 Oct", "Label leakage, with no error"],
         "show": ALL, "set": S(ROWS0, album=P2),
         "code": {"title": "FraudData.kt", "lines": cut("fd",
             "/** Given, and wrong: gives every label",
             "its card's newest feature row,",
             "whenever that was computed. */",
             "fun latestJoin(...",
             "...rows.maxWith(compareBy({ it.asOf },...",
             "labels.map { TrainingRow(it,",
             "  newest[it.cardId]) }")},
         "beats": [
             B("A fraud model learns from labels: past payments, each marked fraud or not. The mark comes weeks later, when a chargeback arrives or does not.",
               mark=["omar"]),
             B("It also learns from features, such as the chargebacks on this card in the last 30 days. In the code, the board is the feature table.",
               "It also learns from features, such as the chargebacks on this card in the last thirty days. In the code, the board is the feature table.",
               mark=["board"], notes=[["top", "the board: a feature table", "sand"]]),
             B("Omar takes the easy join. Each label gets the newest value of its card, the one on the board today.",
               mark=["omar"], line=[3, 4, 5, 6], move=[[A_O, "req", 0]]),
             B("Take a fraud on 10 October. Its chargeback arrives on 12 October, and from 13 October the board says 1.",
               "Take a fraud on the tenth of October. Its chargeback arrives on the twelfth, and from the thirteenth the board says one.",
               mark=["board"], set={"board": {"rows": ROWS1}},
               notes=[["top", "fraud 10, chargeback 12 Oct", "plain"]]),
             B("Joined to that label, the board tells the model that fraud comes with a chargeback on file. That is true only because this fraud caused it.",
               mark=["board"], set={"board": {"rows": ROWS1}}),
             B("That is label leakage: facts from after the decision reach the training data. No test fails.",
               mark=["omar"], line=[0, 1, 2], set={"board": {"rows": ROWS1}},
               notes=[["top", "label leakage", "danger"]]),
         ]},
        {"part": 1, "title": "The leaky data promised 98%, the till got 62%",
         "chips": ["`PointInTimeDemo`: 150,000 labels", "Recall 98% against 62%", "Only honest data predicts live"],
         "show": ALL, "set": S(album=P2),
         "code": {"title": "Output of PointInTimeDemo", "lines": cut("box1",
             "newest-row join:    150,000 labels",
             "point-in-time join: 0",
             "trained on the newest-row join",
             "...precision  16%, recall  98%",
             "trained on the point-in-time join",
             "...precision  31%, recall  62%",
             "in production (what it can see live)",
             "...precision  31%, recall  62%")},
         "beats": [
             B("The demo makes a month of payments on 5,000 cards. It has 150,000 labels, and 2,378 are fraud.",
               "The demo makes a month of payments on five thousand cards. It has one hundred fifty thousand labels, and two thousand three hundred seventy-eight are fraud.",
               mark=["omar"]),
             B("The newest-row join gave all 150,000 labels a value from after the payment. A point-in-time join gave 0.",
               "The newest row join gave all one hundred fifty thousand labels a value from after the payment. A point in time join gave zero.",
               mark=["board"], line=[0, 1], notes=[["left", "150,000 later values", "danger"]]),
             B("Then it scores one rule: flag the payment if the card had a chargeback in the last 30 days. Make a guess: which data makes it look better?",
               "Then it scores one rule: flag the payment if the card had a chargeback in the last thirty days. Make a guess: which data makes it look better?",
               mark=["omar"]),
             B("On the leaky data, the rule caught 98% of the fraud, with a precision of 16%.",
               "On the leaky data, the rule caught ninety-eight percent of the fraud, with a precision of sixteen percent.",
               mark=["omar"], line=[2, 3], notes=[["top", "leaky data: recall 98%", "danger"]]),
             B("Recall is the part of the fraud that the rule flags. Precision is the part of the flagged payments that are fraud.",
               mark=["omar"], line=[3]),
             B("On the honest data, it caught 62%, with a precision of 31%. At the till, it caught 62% too.",
               "On the honest data, it caught sixty-two percent, with a precision of thirty-one percent. At the till, it caught sixty-two percent too.",
               mark=["till"], line=[4, 5, 6, 7], notes=[["top", "honest data: 62%, as live", "mint"]]),
         ]},
        # ================= part 3: two times on each feature row
        {"part": 2, "title": "Each midnight, Nina photographs the board",
         "chips": ["`FeatureRow`: `asOf` and `computedAt`", "Midnight, printed at 02:00", "A reprint comes days later"],
         "show": ALL, "set": S(album=P0),
         "code": {"title": "FraudData.kt", "lines": cut("fd",
             "data class FeatureRow(val cardId: Int,",
             "  val asOf: Instant,",
             "  val computedAt: Instant,",
             "  val value: Int)",
             "store at [computedAt].",
             "A late correction is a second row")},
         "beats": [
             B("Nina takes a photo of the board each midnight. The photo goes into the album when it is printed, at 02:00.",
               "Nina takes a photo of the board each midnight. The photo goes into the album when it is printed, at two in the morning.",
               mark=["camera"], move=[[B_C, "msg", 0], [C_A, "msg", 1100]], set={"album": P2}),
             B("In the code, each photo is a feature row, and the album is the history of the feature.",
               mark=["album"], line=[0, 1, 2, 3], set={"album": P2},
               notes=[["top", "a photo: one feature row", "sand"]]),
             B("A row has two times. `asOf` is the moment that the value is about: midnight.",
               "A row has two times. As of is the moment that the value is about: midnight.",
               mark=["camera"], line=[1], set={"album": P2}, notes=[["left", "asOf: 00:00", "plain"]]),
             B("`computedAt` is the moment that the row was written: 02:00, or days later for a correction.",
               "Computed at is the moment that the row was written: two in the morning, or days later for a correction.",
               mark=["album"], line=[2, 4], set={"album": P2},
               notes=[["left", "asOf: 00:00", "plain"], ["right", "computedAt: 02:00", "plain"]]),
             B("A correction is a reprint: a second row with the same `asOf` and a later `computedAt`.",
               "A correction is a reprint: a second row with the same as of and a later computed at.",
               mark=["album"], line=[5], set={"album": P3}),
         ]},
        {"part": 2, "title": "At 01:00, the new photo is not there",
         "chips": ["The history of card 1", "01:00 on 2 Nov gets 0", "The row is about the past"],
         "show": ALL, "set": S(),
         "code": {"title": "PointInTimeTest.kt, card 1", "lines": cut("text test",
             "Row | asOf | computedAt | Value",
             "1 Nov | 1 Nov 00:00 | 1 Nov 02:00 | 0",
             "2 Nov | 2 Nov 00:00 | 2 Nov 02:00 | 1",
             "corrected | 2 Nov 00:00 | 6 Nov 02:00 | 2",
             "3 Nov | 3 Nov 00:00 | 3 Nov 02:00 | 1",
             'valueFor(label(1, "2026-11-02T01:00:00Z"))',
             "  .isEqualTo(0)")},
         "beats": [
             B("Here is the history of card 1 in the lab test. Each night gives a row about midnight, written at 02:00.",
               "Here is the history of card one in the lab test. Each night gives a row about midnight, written at two in the morning.",
               mark=["album"], line=[0, 1, 2, 4]),
             B("On 6 November, a correction of 2 November arrives, with the value 2.",
               "On the sixth of November, a correction of the second of November arrives, with the value two.",
               mark=["album"], line=[3]),
             B("Make a guess: a payment comes at 01:00 on 2 November. Which value does it get?",
               "Make a guess: a payment comes at one in the morning on the second of November. Which value does it get?",
               mark=["omar"], line=[5]),
             B("It gets 0, from the photo of 1 November. At 01:00, nobody had a print of 2 November.",
               "It gets zero, from the photo of the first of November. At one in the morning, nobody had a print of the second.",
               mark=["album"], line=[1, 6], set={"album": P0}, move=[[A_O, "req", 0]],
               notes=[["right", "01:00, 2 Nov: value 0", "mint"]]),
             B("The row of 2 November is about an earlier moment. But at 01:00, the row did not exist.",
               "The row of the second of November is about an earlier moment. But at one in the morning, the row did not exist.",
               mark=["album"], line=[2], set={"album": P0}),
         ]},
        {"part": 2, "title": "A reprint counts only after it reaches the album",
         "chips": ["Rows, a correction, three labels", "6 Nov at 03:00 gets the fix", "The order of writes decides"],
         "show": ALL, "set": S(),
         "flat": {"svg": SEQ_ROWS},
         "beats": [
             B("The nightly job writes the row of 1 November at 02:00.",
               "The nightly job writes the row of the first of November at two in the morning.",
               n=1, hi=["m0"]),
             B("A label at 01:00 on 2 November asks the album for its value.",
               "A label at one in the morning on the second of November asks the album for its value.",
               n=2, hi=["m1"]),
             B("The album holds only the row of 1 November, so the answer is 0.",
               "The album holds only the row of the first of November, so the answer is zero.",
               n=3, hi=["m2"]),
             B("At 02:00, the job writes the row of 2 November, with the value 1.",
               "At two in the morning, the job writes the row of the second of November, with the value one.",
               n=4, hi=["m3"]),
             B("On 6 November, the correction arrives, with 2. In the test, a label on 5 November, with a TTL of 5 days, still gets 1.",
               "On the sixth of November, the correction arrives, with two. In the test, a label on the fifth, with a T T L of five days, still gets one.",
               n=5, hi=["m4"]),
             B("A label at 03:00 on 6 November asks again. Now the correction counts, and the label gets 2.",
               "A label at three in the morning on the sixth asks again. Now the correction counts, and the label gets two.",
               n=7, hi=["m5", "m6"]),
         ]},
        {"part": 2, "title": "A join on one time alone leaks again",
         "chips": ["`asOf`, `computedAt` and a TTL", "Binary search, then walk back", "`ASOF JOIN` on `asOf` alone: 1"],
         "show": ALL, "set": S(),
         "callout": ["insight", "Rule", "Take the newest row with both times at or before the label."],
         "code": {"title": "FraudData.kt and the lesson", "lines": cut("fd text",
             "if (rows[mid].asOf <= label.at)",
             "val oldest = label.at.minus(ttl)",
             "while (i >= 0 && rows[i].asOf >= oldest) {",
             "  if (rows[i].computedAt <= label.at) {",
             "    chosen = rows[i]",
             "  i--",
             "ASOF JOIN on paid_at >= as_of",
             "with the value 1")},
         "beats": [
             B("So the rule has three parts. First, `asOf` is at or before the label time.",
               "So the rule has three parts. First, as of is at or before the label time.",
               mark=["album"], line=[0]),
             B("Second, `computedAt` is at or before the label time. The row existed then.",
               "Second, computed at is at or before the label time. The row existed then.",
               mark=["album"], line=[3, 4]),
             B("Third, `asOf` is no older than a time to live, a TTL, 2 days in the lab. An older row does not count.",
               "Third, as of is no older than a time to live, a T T L, two days in the lab. An older row does not count.",
               mark=["album"], line=[1, 2], notes=[["top", "both times, and a TTL", "mint"]]),
             B("On the test Mac, a DuckDB `ASOF JOIN` checked only the `asOf` time.",
               "On the test Mac, a Duck D B as of join checked only the as of time.",
               mark=["omar"], line=[6]),
             B("It gave the payment at 01:00 the row written at 02:00, with the value 1. The leak is back.",
               "It gave the payment at one in the morning the row written at two, with the value one. The leak is back.",
               mark=["omar"], line=[6, 7], notes=[["right", "one time only: value 1", "danger"]]),
         ]},
        {"part": 2, "title": "Feature stores do this join, with one option",
         "chips": ["Feast scans back to the TTL", "`filter_by_created_timestamp=True`", "By default, one time only"],
         "show": ALL, "set": S(),
         "code": {"title": "Feast, in the lesson", "lines": cut("text",
             "scans backward from each label time",
             "up to the TTL",
             "By default it checks only the event time",
             "filter_by_created_timestamp=True",
             "history for training, and the latest values",
             "in a key-value store for the live model")},
         "beats": [
             B("Tools called feature stores do this join. Feast scans backward from each label time, up to the TTL.",
               "Tools called feature stores do this join. Feast scans backward from each label time, up to the T T L.",
               mark=["album"], line=[0, 1], move=[[A_O, "req", 0]]),
             B("By default, Feast checks only the event time, our `asOf`.",
               "By default, Feast checks only the event time, our as of.",
               mark=["album"], line=[2], notes=[["top", "default: the event time only", "danger"]]),
             B("The option `filter_by_created_timestamp=True` adds the second check.",
               "The option filter by created timestamp, set to true, adds the second check.",
               mark=["album"], line=[3], notes=[["top", "add the created time check", "mint"]]),
             B("A feature store keeps two copies: the history for training, and the latest values for the live model.",
               mark=["board"], line=[4, 5]),
             B("That latest copy is what Ben's till reads. Tonight, Nina must give it new scores.",
               mark=["till"]),
         ]},
        # ================= part 4: build the store, then switch
        {"part": 3, "title": "Row by row into the live store breaks",
         "chips": ["One `UPDATE` for each shop", "5,000 seconds, at an assumed 2 ms", "Mixed reads, half a table"],
         "show": ALL, "set": S(),
         "code": {"title": "The plain plan, in the lesson", "lines": cut("text",
             "UPDATE merchant_risk SET score = ?",
             "WHERE merchant_id = ?",
             "one round trip takes 2 ms",
             "(assumed, not measured)",
             "with 20 connections",
             "50,000,000 card scores take 5,000 seconds")},
         "beats": [
             B("Tonight's job gave each of 1,000,000 shops a risk score. In the code, Ben's till is the app that approves payments.",
               "Tonight's job gave each of one million shops a risk score. In the code, Ben's till is the app that approves payments.",
               mark=["till"], notes=[["top", "1,000,000 new scores by morning", "plain"]]),
             B("The rack is the store that the till reads. The plain plan sends one update for each shop, one row at a time.",
               mark=["rack"], line=[0, 1], set={"rack": {"folders": [["v1", "half"]], "cur": 0}}),
             B("First, speed: say one round trip takes 2 ms, with 20 connections. That number is assumed, not measured.",
               "First, speed: say one round trip takes two milliseconds, with twenty connections. That number is assumed, not measured.",
               mark=["rack"], line=[2, 3, 4], set={"rack": {"folders": [["v1", "half"]], "cur": 0}}),
             B("Then 50,000,000 card scores take 5,000 seconds of database time.",
               "Then fifty million card scores take five thousand seconds of database time.",
               mark=["rack"], line=[5], set={"rack": {"folders": [["v1", "half"]], "cur": 0}}),
             B("Second, while the job runs, part of the rows hold tonight's scores and part yesterday's. Third, a job that dies halfway leaves half a table.",
               mark=["till"], set={"rack": {"folders": [["v1", "half"]], "cur": 0}},
               notes=[["top", "mixed reads, half a table", "danger"]]),
         ]},
        {"part": 3, "title": "One read saw 576 new and 424 old",
         "chips": ["`BulkLoadDemo`, in place", "7 to 9 of 9 to 11 reads mixed", "The till mixes two nights"],
         "show": ALL, "set": S(rack={"folders": [["v1", "half"]], "cur": 0}),
         "code": {"title": "Output of BulkLoadDemo, run 1", "lines": cut("box3",
             "in place: 1,000,000 writes in 259 ms",
             "the reader looked 10 times while it ran",
             "and 8 of those reads mixed both runs",
             "576 of the 1,000 sampled merchants",
             "had new scores and 424 still had old ones")},
         "beats": [
             B("The demo updates 1,000,000 scores in memory. A reader samples 1,000 of them every 20 ms.",
               "The demo updates one million scores in memory. A reader samples one thousand of them every twenty milliseconds.",
               mark=["rack"], line=[0]),
             B("Make a guess: what does the reader see halfway through the update?",
               mark=["till"]),
             B("In three runs, the writes took 256 to 289 ms. The reader looked 9 to 11 times.",
               "In three runs, the writes took two hundred fifty-six to two hundred eighty-nine milliseconds. The reader looked nine to eleven times.",
               mark=["rack"], line=[0, 1]),
             B("7 to 9 of those reads mixed the two runs.",
               "Seven to nine of those reads mixed the two runs.",
               mark=["till"], line=[2], notes=[["top", "7 to 9 reads mixed", "danger"]]),
             B("One read saw 576 new scores and 424 old ones. So Ben approves payments with two nights at once.",
               "One read saw five hundred seventy-six new scores and four hundred twenty-four old ones. So Ben approves payments with two nights at once.",
               mark=["till"], line=[3, 4], notes=[["right", "576 new, 424 old", "danger"]]),
         ]},
        {"part": 3, "title": "Build the whole night aside, then switch",
         "chips": ["A sorted file, then one switch", "23.0 MB in 70 to 83 ms", "RocksDB: `IngestExternalFile`"],
         "show": ALL, "set": S(rack={"folders": [["v1"], ["v2", "new"]], "cur": 0}),
         "code": {"title": "Output of BulkLoadDemo, and RocksDB", "lines": cut("box3 text",
             "offline: built a sorted file of 1,000,000",
             "entries (23.0 MB) in 83 ms,",
             "which no reader saw;",
             "then the switch took 594 microseconds:",
             "a reader sees run 1 or run 2, never both",
             "SstFileWriter",
             "IngestExternalFile")},
         "beats": [
             B("So Nina writes the whole night aside first, into a new folder that no reader opens.",
               mark=["rack"], notes=[["left", "v2: written aside", "mint"]]),
             B("The demo wrote the same scores as a sorted file of 23.0 MB, in 70 to 83 ms.",
               "The demo wrote the same scores as a sorted file of twenty-three megabytes, in seventy to eighty-three milliseconds.",
               mark=["rack"], line=[0, 1, 2]),
             B("Then the switch took 594 to 895 microseconds. Each reader saw run 1 or run 2.",
               "Then the switch took five hundred ninety-four to eight hundred ninety-five microseconds. Each reader saw run one or run two.",
               mark=["rack"], line=[3, 4], set={"rack": {"folders": [["v1"], ["v2"]], "cur": 1}},
               notes=[["top", "switch: 594 to 895 microseconds", "mint"]]),
             B("In the code, this is a bulk load. RocksDB has it as a feature.",
               "In the code, this is a bulk load. Rocks D B has it as a feature.",
               mark=["rack"], set={"rack": {"folders": [["v1"], ["v2"]], "cur": 1}}),
             B("`SstFileWriter` takes keys only in strictly increasing order. `IngestExternalFile` then copies or links the file into the database.",
               "S S T file writer takes keys only in a strict order, from low to high. Ingest external file then copies or links the file into the database.",
               mark=["rack"], line=[5, 6], set={"rack": {"folders": [["v1"], ["v2"]], "cur": 1}}),
             B("The data skips the log, the memtable and the compactions of a million single writes.",
               "The data skips the log, the mem table and the compactions of a million single writes.",
               mark=["rack"], set={"rack": {"folders": [["v1"], ["v2"]], "cur": 1}},
               notes=[["top", "no log, no memtable", "plain"]]),
         ]},
        # ================= part 5: publish with one rename of CURRENT
        {"part": 4, "title": "One rename of current publishes a night",
         "chips": ["`Files.move(tmp, CURRENT, ATOMIC_MOVE)`", "Old name or new name, never a gap", "Read `CURRENT` one time"],
         "show": ALL, "set": S(),
         "code": {"title": "ServingStore.kt", "lines": cut("ss",
             "val tmp = Files.createTempFile(root,",
             '  "CURRENT", ".tmp")',
             "Files.writeString(tmp, version)",
             'Files.move(tmp, root.resolve("CURRENT"),',
             "  StandardCopyOption.ATOMIC_MOVE,",
             "  StandardCopyOption.REPLACE_EXISTING)",
             "val version = checkNotNull(current())",
             "SortedFile.open(root.resolve(version)...")},
         "beats": [
             B("Each run writes a new version in a new folder: v1, v2, v3. Nobody reads a version before it is complete.",
               "Each run writes a new version in a new folder: V one, V two, V three. Nobody reads a version before it is complete.",
               mark=["rack"], set={"rack": {"folders": [["v1"], ["v2"], ["v3"]], "cur": 1}}),
             B("A file named `CURRENT` holds the name of the live version. On the rack, it is the tag.",
               "A file named current holds the name of the live version. On the rack, it is the tag.",
               mark=["rack"], set={"rack": {"folders": [["v1"], ["v2"], ["v3"]], "cur": 1}},
               notes=[["top", "the tag: the file CURRENT", "sand"]]),
             B("To publish, the job writes a temporary file, then renames it over `CURRENT` with an atomic move.",
               "To publish, the job writes a temporary file, then renames it over current with an atomic move.",
               mark=["rack"], line=[0, 1, 2, 3, 4, 5], set={"rack": {"folders": [["v1"], ["v2"], ["v3"]], "cur": 2}}),
             B("POSIX says that a rename removes the old target. Other readers see the old name or the new one, never a gap.",
               "Posix says that a rename removes the old target. Other readers see the old name or the new one, never a gap.",
               mark=["rack"], line=[3], set={"rack": {"folders": [["v1"], ["v2"], ["v3"]], "cur": 2}}),
             B("A reader reads `CURRENT` one time, then opens that version for the whole request.",
               "A reader reads current one time, then opens that version for the whole request.",
               mark=["till"], line=[6, 7], set={"rack": {"folders": [["v1"], ["v2"], ["v3"]], "cur": 2}}),
         ]},
        {"part": 4, "title": "A crash publishes nothing; a rollback is one move",
         "chips": ["`SwapDemo`: three nights", "Night 2 dies, night 3 is bad", "Roll back to v1"],
         "show": ALL, "set": S(),
         "flat": {"svg": SEQ_SWAP},
         "beats": [
             B("Night 1 builds v1 and moves `CURRENT` to it.",
               "Night one builds V one and moves current to it.",
               n=1, hi=["m0"]),
             B("Ben reads v1: merchant 42 scores 17.",
               "Ben reads V one: merchant forty-two scores seventeen.",
               n=2, hi=["m1"]),
             B("Night 2 dies after 400 of 1,000 lines.",
               "Night two dies after four hundred of one thousand lines.",
               n=3, hi=["m2"]),
             B("Nothing moved `CURRENT`, so Ben still reads 17.",
               "Nothing moved current, so Ben still reads seventeen.",
               n=4, hi=["m3"]),
             B("Night 3 publishes v3, with a bug that sets each score to 0. Ben reads 0.",
               "Night three publishes V three, with a bug that sets each score to zero. Ben reads zero.",
               n=6, hi=["m4", "m5"]),
             B("The rollback moves `CURRENT` back to v1. Ben reads 17 again.",
               "The rollback moves current back to V one. Ben reads seventeen again.",
               n=8, hi=["m6", "m7"]),
         ]},
        {"part": 4, "title": "Nobody changed v1, so the rollback is exact",
         "chips": ["A crashed build: an unnamed folder", "Iceberg, RocksDB, Elasticsearch", "Each version is a full copy"],
         "show": ALL, "set": S(rack={"folders": V3, "cur": 0}),
         "code": {"title": "Output of SwapDemo", "lines": cut("box4",
             "folders: v1 (1000 lines), v2 (400 lines)",
             "CURRENT=v3, merchant-0042 scores 0",
             "rollback: publish v1 again",
             "CURRENT=v1, merchant-0042 scores 17",
             "A clean-up can delete v2 now, and v3 when",
             "no reader holds it.")},
         "beats": [
             B("Three things come with this design. A crashed build is a folder that no pointer names.",
               mark=["rack"], line=[0], notes=[["left", "v2: no tag names it", "plain"]]),
             B("A rollback is exact, because nobody changed the old version.",
               mark=["rack"], line=[1, 2, 3], notes=[["right", "rollback: 17 again", "mint"]]),
             B("A clean-up deletes only versions that nothing names and no reader holds. Here, v2 now, and v3 later.",
               "A clean-up deletes only versions that nothing names and no reader holds. Here, V two now, and V three later.",
               mark=["rack"], line=[4, 5]),
             B("Other systems use this design. An Iceberg commit moves its metadata pointer with a compare-and-swap.",
               "Other systems use this design. An Iceberg commit moves its metadata pointer with a compare and swap.",
               mark=["rack"], notes=[["top", "the same move: Iceberg", "sand"]]),
             B("RocksDB keeps a `CURRENT` file for its latest manifest. Elasticsearch aliases move one alias to another index in one atomic operation.",
               "Rocks D B keeps a current file for its latest manifest. Elasticsearch aliases move one alias to another index in one atomic operation.",
               mark=["rack"]),
             B("The limit: each version is a full copy. Ten changed scores still mean a build of all of them.",
               mark=["rack"], notes=[["top", "each version: a full copy", "danger"]]),
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :sim:test`", "8 tests fail, then pass", "A join or a switch with a gap"],
         "show": ALL, "set": S(),
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text retro box4",
             "./gradlew :sim:test --tests 'sfz.batch.l14.*'",
             "8 tests completed, 8 failed",
             "",
             "Write TrainingSet.pointInTimeJoin.",
             "On a tie of asOf, take the later computedAt.",
             "Write ServingStore.build: refuse duplicate keys",
             "Write publish, current and open.",
             "",
             "./gradlew :sim:test --tests 'sfz.batch.l14.*'",
             "All 8 tests in PointInTimeTest and ServingStoreTest pass.",
             "",
             "./gradlew :sim:demo -Pmain=sfz.batch.l14.demo.SwapDemoKt",
             "a reader: CURRENT=v1, merchant-0042 scores 17")}},
         "beats": [
             B("From the labs folder, run the tests of the lab with Gradle. On the test Mac, all eight tests failed.",
               line=[0, 1]),
             B("Write the point-in-time join. On a tie of `asOf`, take the later `computedAt`.",
               "Write the point in time join. On a tie of as of, take the later computed at.",
               line=[3, 4]),
             B("Write `build`: refuse duplicate keys, then write the sorted entries to the next version folder. Then write `publish`, `current` and `open`.",
               "Write build: refuse duplicate keys, then write the sorted entries to the next version folder. Then write publish, current and open.",
               line=[5, 6]),
             B("Run the tests again, until all eight pass.",
               line=[8, 9]),
             B("Last, run the swap demo, and read what a reader gets after each night.",
               line=[11, 12]),
         ]},
        {"part": 4, "title": "Next morning, the till reads one whole night",
         "chips": ["Two times on each row", "One move of `CURRENT`", "A join to current values"],
         "show": ALL, "set": S(rack={"folders": [["v1"], ["v2"]], "cur": 1}),
         "code": {"title": "In your code", "lines": cut("text",
             "Look for a join to a table of current values",
             "Look for a job that writes into a live table",
             "row by row")},
         "beats": [
             B("The next morning, Ben's till reads one whole night of scores: the old night or the new one, never both.",
               mark=["till"], notes=[["top", "one whole night", "mint"]]),
             B("Omar trains on photos that were in the album at the time of each payment. The rule scores on old data as it scores live.",
               mark=["omar"], move=[[A_O, "req", 0]], notes=[["right", "honest photos", "mint"]]),
             B("In your code, look for a join to a table of current values in the training code.",
               mark=["board"], line=[0], notes=[["top", "a join to current values?", "sand"]]),
             B("Also look for a job that writes into a live table row by row.",
               mark=["rack"], line=[1, 2], notes=[["top", "row by row writes?", "sand"]]),
             B("Keep both times on each feature row, and switch the live store with one move.",
               mark=["rack"], notes=[["top", "both times, one move", "mint"]]),
         ]},
    ],
}

# The store rack stays faint until the story comes to it (step 11). So the scene keeps one size in each step.
for _i, _st in enumerate(STORY["steps"]):
    if _i < 10 and "flat" not in _st:
        for _b in _st["beats"]:
            _b["dim"] = _b.get("dim", []) + ["rack"]

OK_ING = {"thing", "things", "nothing", "string", "processing", "morning", "learning", "training"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        if "code" in st and any(len(l) > 44 for l in st["code"]["lines"]) or len(st.get("code", {}).get("lines", [])) > 8:
            bad.append(f"step {s + 1}: code panel too big")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b|n't\b|—|–", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal, contraction or dash")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            sents = [x for x in re.split(r"(?<=[.!?])\s+", t) if x.strip()]
            if len(sents) > 2:
                bad.append(f"step {s + 1} beat {b + 1}: {len(sents)} sentences")
            for sent in sents:
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for nt in bt.get("notes", []):
                if len(nt[1].split()) > 5 or len(nt[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {nt[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
                elif k in bt.get("dim", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and dim")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-14.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
