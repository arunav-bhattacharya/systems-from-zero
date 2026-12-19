#!/usr/bin/env python3
"""The story video of txn-03, "Write skew and phantoms: when there is no row to lock": writes content/story/txn-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn03_stage.py): the same front desk, the same
sheet, pen, people and hourglass, and it plays alone.

The plan:
- The place: the front desk of your office. One paper sheet keeps the lunch duty of the desk and the bookings of room 4.
- The people: Mia and Leo, two colleagues who use the same sheet (two database sessions). The manager of Serializable comes in at the end.
- The stake: both leave the lunch duty, so nobody stays at the desk. Then both book room 4 at noon, and room 4 has two bookings from 12:30 to 13:00. Nobody gets an error.
- Steps 1 to 4 (part 1): the rule "one stays on duty" over two rows; both count 2 and both leave (write skew); a sequence diagram of the order and why Repeatable Read finds nothing; a hand on each line (FOR UPDATE) makes Leo wait, and he sees one name.
- Steps 5 to 7 (part 2): room 4 and its bookings (tstzrange, half-open, &&); the same hand on the empty 12:00 line holds nothing, both checks print (0 rows), and two bookings overlap; the name phantom, and the same shape in sign-ups, payouts and refunds.
- Steps 8 to 10 (part 3): the pen of room 4 (a lock on the parent row, book_room.sql of the lab), Leo waits and counts 1; the stamp (an exclusion constraint) refuses Leo with 23P01; UNIQUE and the temporal key WITHOUT OVERLAPS.
- Steps 11 to 13 (part 4): a hand on the search itself (a predicate lock); MySQL next-key locks on an entry and the gap before it, Empty set and four rows of data_locks, error 1205 for a harmless 13:30 booking; Read Committed drops the gap locks; PostgreSQL has no gap locks.
- Steps 14 and 15 (part 5): the manager (Serializable, SSI) notes each read with SIREAD locks, nobody waits, Leo's COMMIT fails with 40001 and his retry counts 1; a false alarm with no index; MySQL Serializable with FOR SHARE, a deadlock and error 1213.
- Step 16: how to do it on your computer (the lab: 4 of 12 tests fail, then all 12 pass).
- Step 17: the return, with the ladder of fixes.
- The first fix that fails: a hand on each line in the way (FOR UPDATE). It saves the lunch duty, and it holds nothing on the empty 12:00 line of room 4.
- The turn: give the clash a thing to hold: the one pen of room 4 (a lock on a parent row), or a stamp on the sheet that refuses an overlap (an exclusion constraint).
- The real thing: the psql boxes of the lesson (the rota race, the double booking, the lock on rooms, 23P01, 40001), the MySQL data_locks output, and off_call.sql and book_room.sql of the lab, in code panels.
- The cost or the limit: one path that forgets the pen; a total fits no constraint; a MySQL next-key lock also stops harmless bookings; Serializable costs retries and false alarms in PostgreSQL, and waits and deadlocks in MySQL.
- The return: the next day, room 4 has one booking at noon. In your code, look for a SELECT that checks for an absent row before an INSERT.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn03_stage import STAGE, M_S, L_S, P_M, P_L, DUTY   # noqa: E402
from flat import seq                                      # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-03/run")
LESSON = json.loads((ROOT / "content/lessons/txn-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "offcall": (LAB / "solution/resources/sfz/txn/l03/off_call.sql").read_text(),
    "bookroom": (LAB / "solution/resources/sfz/txn/l03/book_room.sql").read_text(),
    "nooverlap": (LAB / "solution/resources/sfz/txn/l03/no_overlap.sql").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("*.out"):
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


DESK = ["sheet", "pen", "mia", "leo"]
DESK0 = ["sheet", "mia", "leo"]          # before the pen comes in
NO_PEN = {P_M: "hide", P_L: "hide"}
ROOM = {"sheet": {"lines": DUTY + ["line", "free", "line"]}}
CLASH = {"sheet": {"lines": DUTY + ["line", "clash", "clash", "line"]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the manager of Serializable (the same picture as in the lesson on ACID), in the place of the pen
things["boss"] = {"kind": "Waiter", "at": [3, -3], "phone": None, "name": "Manager",
                  "opts": {"manager": True, "face": "left", "skin": "mid", "hair": "#6a4a33", "bun": True}}

SEQ_SKEW = seq(["Mia", "on_call", "Leo"], [
    {"from": "Mia", "to": "on_call", "label": "count(*)"},
    {"from": "on_call", "to": "Mia", "label": "2", "kind": "reply"},
    {"from": "Leo", "to": "on_call", "label": "count(*)"},
    {"from": "on_call", "to": "Leo", "label": "2", "kind": "reply"},
    {"from": "Mia", "to": "on_call", "label": "UPDATE her row"},
    {"from": "Leo", "to": "on_call", "label": "UPDATE his row"},
    {"from": "Mia", "to": "on_call", "label": "COMMIT"},
    {"from": "Leo", "to": "on_call", "label": "COMMIT"},
], label="Write skew: both count two names, then each one changes a different row")

STORY = {
    "slug": "txn-03", "lesson": "txn-03", "section": 0,
    "title": "One sheet, one empty line: write skew and phantoms",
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
        # ================= part 1: write skew
        {"part": 0, "title": "One sheet keeps the lunch duty and room 4",
         "chips": ["The table `on_call`", "Two names on shift 1201", "One must stay on duty"],
         "show": DESK0, "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "CREATE TABLE on_call (shift_id bigint ...",
             "  doctor text NOT NULL,",
             "  on_call boolean NOT NULL DEFAULT true,",
             "  PRIMARY KEY (shift_id, doctor));",
             "INSERT INTO on_call VALUES",
             "  (1201, 'Okafor', true),",
             "  (1201, 'Lind', true), ...")},
         "beats": [
             {"say": "At the front desk of your office, one paper sheet keeps the lunch duty and the bookings of room 4.",
              "voice": "At the front desk of your office, one paper sheet keeps the lunch duty and the bookings of room four.",
              "mark": ["sheet"], "notes": [["top", "one sheet, two uses", "sand"]]},
             {"say": "Mia and Leo both have lunch duty today. The rule says that one of them stays at the desk.",
              "mark": ["mia", "leo"], "notes": [["left", "Mia: on duty", "sand"], ["right", "Leo: on duty", "sand"]]},
             {"say": "In the code, the sheet is a table, and each line is a row. Mia and Leo are two database sessions.",
              "mark": ["sheet"], "line": [0, 1, 2, 3], "notes": [["top", "a line: one row", "sand"]]},
             {"say": "The lab keeps the duty in the table `on_call`. Its two doctors of shift 1201 are Okafor and Lind.",
              "voice": "The lab keeps the duty in the table on call. Its two doctors of shift twelve oh one are Okafor and Lind.",
              "mark": ["sheet"], "line": [4, 5, 6]},
             {"say": "Each colleague counts the names first, and leaves only if another name stays. Make a guess: what can go wrong?",
              "mark": ["mia", "leo"]},
         ]},
        {"part": 0, "title": "Both count 2 names, and both leave",
         "chips": ["Count, then update your own row", "Both count 2, both commit", "Nobody on duty, no error"],
         "show": DESK0, "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, two sessions", "lines": cut("box1",
             "BEGIN ISOLATION LEVEL REPEATABLE READ;",
             "SELECT count(*) FROM on_call WHERE ...",
             "-- A: 2 on call, so Okafor may go",
             "UPDATE on_call SET on_call = false ...",
             "-- B: 2 on call, so Lind may go",
             "COMMIT;",
             " Lind   | f",
             " Okafor | f")},
         "beats": [
             {"say": "Mia and Leo ask to leave at the same moment. Each opens a transaction at Repeatable Read.",
              "mark": ["mia", "leo"], "line": [0]},
             {"say": "Each counts the names on duty, and each sees 2. So another person stays, and each may go.",
              "voice": "Each counts the names on duty, and each sees two. So another person stays, and each may go.",
              "mark": ["mia", "leo"], "line": [1, 2, 4], "move": [[M_S, "back", 0, "back"], [L_S, "back", 300, "back"]],
              "notes": [["left", "Mia counts 2", "plain"], ["right", "Leo counts 2", "plain"]]},
             {"say": "Mia marks her line off, and Leo marks his line off. Both updates go through at once.",
              "mark": ["sheet"], "line": [3], "set": {"sheet": {"lines": ["clash", "clash", "line", "free", "line"]}},
              "move": [[M_S, "write", 0], [L_S, "write", 300]]},
             {"say": "Both commit. Nobody stays at the desk, and no statement reports an error.",
              "mark": ["sheet"], "line": [5, 6, 7], "set": {"sheet": {"lines": ["clash", "clash", "line", "free", "line"]}},
              "notes": [["top", "nobody on duty", "danger"]]},
             {"say": "This race is write skew: two transactions each write a different row, and together they break one rule.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["clash", "clash", "line", "free", "line"]}},
              "notes": [["top", "write skew", "sand"]]},
         ]},
        {"part": 0, "title": "Both read first, so no write looks wrong",
         "chips": ["Two snapshots before any write", "Two different rows", "Read Committed: the same"],
         "flat": {"svg": SEQ_SKEW},
         "beats": [
             {"say": "Here is the order, from top to bottom. Mia counts, and she gets 2.",
              "voice": "Here is the order, from top to bottom. Mia counts, and she gets two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Leo counts before Mia writes. His snapshot is older than her change, so he also gets 2.",
              "voice": "Leo counts before Mia writes. His snapshot is older than her change, so he also gets two.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Each update locks one row, and the two rows are different. So neither waits for the other.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Repeatable Read refuses a write only to a row that changed after the snapshot. Here, no row did, so both commits pass.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "At Read Committed, the same race gave the same result on the test Mac.",
              "n": 8},
             {"say": "Each write skew has three moves. A query checks a rule over several rows, the program decides, and each transaction writes a different row.",
              "n": 8, "hi": ["m0", "m2", "m4", "m5"]},
         ]},
        {"part": 0, "title": "A hand on each line makes Leo wait",
         "chips": ["`FOR UPDATE` on the rows of the rule", "Leo waits, then sees Lind alone", "Rows must exist"],
         "show": DESK0 + ["glass"], "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, two sessions", "lines": cut("box1",
             "BEGIN;",
             "SELECT doctor FROM on_call WHERE ...",
             "  ... ORDER BY doctor FOR UPDATE;",
             "-- B (waits)",
             "-- A: two rows came back, so Okafor may go",
             "-- B: one row came back, so Lind must stay",
             " doctor",
             " Lind")},
         "beats": [
             {"say": "Next time, each colleague puts a hand on each duty line before the count. Then nobody else can change those lines.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["held", "held", "line", "free", "line"]}},
              "notes": [["top", "a hand on each line", "sand"]]},
             {"say": "In the code, the hand is a row lock: `SELECT ... FOR UPDATE`, at Read Committed.",
              "voice": "In the code, the hand is a row lock: select for update, at Read Committed.",
              "mark": ["mia"], "line": [0, 1, 2], "set": {"sheet": {"lines": ["held", "held", "line", "free", "line"]}},
              "move": [[M_S, "back", 0, "back"]], "notes": [["left", "Mia holds both lines", "plain"]]},
             {"say": "Leo asks for the same lines, and he waits. Mia marks her line off and commits.",
              "mark": ["glass"], "line": [3, 4], "set": {"sheet": {"lines": ["new", "held", "line", "free", "line"]}},
              "move": [[M_S, "write", 0]], "notes": [["right", "Leo waits", "plain"]]},
             {"say": "Then PostgreSQL checks each locked row again. Mia is off duty now, so Leo sees one name, his own.",
              "voice": "Then Postgres checks each locked row again. Mia is off duty now, so Leo sees one name, his own.",
              "mark": ["leo"], "line": [5, 6, 7], "set": {"sheet": {"lines": ["new", "line", "line", "free", "line"]}},
              "move": [[L_S, "back", 0, "back"]], "notes": [["right", "Leo sees 1 name: stays", "mint"]]},
             {"say": "Leo stays, and the fix works, because the duty lines exist. But what about a line that is not there yet?",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["new", "line", "line", "free", "line"]}}},
         ]},
        # ================= part 2: phantoms
        {"part": 1, "title": "Room 4 keeps its bookings as time ranges",
         "chips": ["`rooms` and `room_bookings`", "`during` is a `tstzrange`", "`&&`: two ranges overlap"],
         "show": DESK0, "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, database course", "lines": cut("box2",
             "CREATE TABLE rooms (room_id bigint ...",
             "CREATE TABLE room_bookings (...",
             "  room_id bigint NOT NULL REFERENCES rooms,",
             "  during tstzrange NOT NULL, ...",
             "VALUES (4, '[2026-12-01 09:00+00, ...",
             "  2026-12-01 10:00+00)', 'risk team');")},
         "beats": [
             {"say": "The lower lines of the sheet are the bookings of room 4. Room 4 also has its own row in the table `rooms`.",
              "voice": "The lower lines of the sheet are the bookings of room four. Room four also has its own row in the table rooms.",
              "mark": ["sheet"], "line": [0], "notes": [["top", "room 4: its bookings", "sand"]]},
             {"say": "Each booking is a row of `room_bookings`. Its column `during` is a `tstzrange`, a range of timestamps.",
              "voice": "Each booking is a row of room bookings. Its column during is a T S T Z range, a range of timestamps.",
              "mark": ["sheet"], "line": [1, 2, 3]},
             {"say": "The ranges are half-open. The range from 09:00 to 10:00 includes 09:00 and stops before 10:00.",
              "voice": "The ranges are half-open. The range from nine to ten includes nine o'clock and stops before ten.",
              "mark": ["sheet"], "line": [4, 5], "notes": [["top", "[09:00,10:00)", "plain"]]},
             {"say": "The operator `&&`, two ampersands, is true when two ranges overlap.",
              "voice": "The operator double ampersand is true when two ranges overlap.",
              "mark": ["sheet"]},
             {"say": "At noon, Mia wants room 4 from 12:00 to 13:00. Leo wants it from 12:30 to 13:30.",
              "voice": "At noon, Mia wants room four from twelve to one. Leo wants it from twelve thirty to one thirty.",
              "mark": ["mia", "leo"], "set": {"sheet": {"lines": DUTY + ["line", ["free", True], "line"]}},
              "notes": [["left", "Mia: 12:00 to 13:00", "plain"], ["right", "Leo: 12:30 to 13:30", "plain"]]},
         ]},
        {"part": 1, "title": "The empty 12:00 line gives the hand nothing",
         "chips": ["`FOR UPDATE` on the check of room 4", "Both checks print `(0 rows)`", "Two bookings overlap"],
         "show": DESK0, "set": {"sheet": {"lines": DUTY + ["line", ["free", True], "line"]}}, "links": NO_PEN,
         "code": {"title": "psql, two sessions", "lines": cut("box2",
             "SELECT booking_id FROM room_bookings ...",
             "...'2026-12-01 13:00+00') FOR UPDATE;",
             "(0 rows)",
             "INSERT 0 1",
             "  2 | [\"2026-12-01 12:00:00+00\",...",
             "  3 | [\"2026-12-01 12:30:00+00\",...")},
         "beats": [
             {"say": "Each colleague uses the fix of the lunch duty. Each puts a hand on each booking in the way, with `FOR UPDATE`.",
              "voice": "Each colleague uses the fix of the lunch duty. Each puts a hand on each booking in the way, with for update.",
              "mark": ["mia", "leo"], "line": [0, 1], "move": [[M_S, "back", 0, "back"], [L_S, "back", 300, "back"]]},
             {"say": "The 12:00 line is empty. Both checks print zero rows, so the hands hold nothing, and Leo does not wait.",
              "voice": "The noon line is empty. Both checks print zero rows, so the hands hold nothing, and Leo does not wait.",
              "mark": ["sheet"], "line": [2], "notes": [["top", "both checks: (0 rows)", "plain"]]},
             {"say": "Both insert a booking, and both commit.",
              "mark": ["sheet"], "line": [3], "set": CLASH, "move": [[M_S, "write", 0], [L_S, "write", 300]]},
             {"say": "Room 4 now has two bookings from 12:30 to 13:00, and no error came.",
              "voice": "Room four now has two bookings from twelve thirty to one, and no error came.",
              "mark": ["sheet"], "line": [4, 5], "set": CLASH, "notes": [["top", "two bookings: 12:30-13:00", "danger"]]},
             {"say": "So the first fix fails. A row lock is a mark on a row that exists, and the check found no row.",
              "mark": ["sheet"], "set": CLASH, "notes": [["top", "first fix fails", "danger"]]},
         ]},
        {"part": 1, "title": "The second booking is a phantom",
         "chips": ["A row that came after the search", "Repeatable Read does not help", "Each check for an absent row"],
         "show": DESK0, "set": CLASH, "links": NO_PEN,
         "beats": [
             {"say": "Neither colleague can see the line of the other before that line commits.",
              "mark": ["mia", "leo"]},
             {"say": "The second booking is a phantom. It matches the search of a query, but another transaction writes it after the query ran.",
              "mark": ["sheet"], "notes": [["top", "a phantom: a later row", "sand"]]},
             {"say": "Repeatable Read does not help. Its snapshot hides the other booking from your reads, and the other insert still goes in.",
              "mark": ["sheet"]},
             {"say": "The same shape comes back each time that a rule says that no row like this exists yet.",
              "mark": ["sheet"]},
             {"say": "Examples are a unique user name, one payout for each shop on each day, and the refunds of one payment.",
              "mark": ["sheet"], "notes": [["top", "check, then insert", "plain"]]},
             {"say": "A hand cannot hold a line that is not there. So what can Leo wait for?",
              "mark": ["leo"]},
         ]},
        # ================= part 3: a row to lock, or a constraint
        {"part": 2, "title": "The pen of room 4 makes Leo wait",
         "chips": ["Lock the row of room 4 first", "Leo waits, then counts 1", "One path forgets the pen"],
         "show": DESK + ["glass"], "set": ROOM,
         "code": {"title": "book_room.sql, the lab", "lines": cut("bookroom",
             "BEGIN;",
             "SELECT m.room_id",
             "FROM rooms m, booking_request r",
             "WHERE m.room_id = r.room_id",
             "FOR UPDATE OF m;",
             "INSERT INTO room_bookings ...",
             "WHERE NOT EXISTS (SELECT 1",
             "COMMIT;")},
         "beats": [
             {"say": "So the sheet gets one pen for room 4, and only the holder of the pen books room 4. Mia takes the pen first.",
              "voice": "So the sheet gets one pen for room four, and only the holder of the pen books room four. Mia takes the pen first.",
              "mark": ["pen"], "set": {"pen": {"state": "out"}}, "move": [[P_M, "mine", 0]],
              "notes": [["left", "Mia has the pen", "sand"]]},
             {"say": "In the code, the pen is a lock on the row of room 4 in `rooms`. That row always exists.",
              "voice": "In the code, the pen is a lock on the row of room four in rooms. That row always exists.",
              "mark": ["pen"], "line": [0, 1, 2, 3, 4], "set": {"pen": {"state": "out"}}, "notes": [["top", "the pen: a row lock", "sand"]]},
             {"say": "Leo waits for the pen. Mia books 14:00 to 15:00 and commits.",
              "voice": "Leo waits for the pen. Mia books two to three and commits.",
              "mark": ["glass"], "line": [5, 6, 7], "set": {"pen": {"state": "out"}, "sheet": {"lines": DUTY + ["line", "free", "new"]}},
              "move": [[M_S, "write", 0]], "notes": [["right", "Leo waits", "plain"]]},
             {"say": "Then Leo counts again with a new snapshot, and he gets 1. So he does not book.",
              "voice": "Then Leo counts again with a new snapshot, and he gets one. So he does not book.",
              "mark": ["leo"], "set": {"sheet": {"lines": DUTY + ["line", "free", "new"]}}, "move": [[L_S, "back", 0, "back"]],
              "notes": [["right", "Leo counts 1", "mint"]]},
             {"say": "This method is called materializing the conflict: a clash over absent rows becomes a lock on a row that exists. The risk is one path that forgets the pen.",
              "voice": "This method is called materializing the conflict: a clash over absent rows becomes a lock on a row that exists. The risk is one path that forgets the pen.",
              "mark": ["pen"], "set": {"sheet": {"lines": DUTY + ["line", "free", "new"]}}},
         ]},
        {"part": 2, "title": "A stamp on the sheet refuses each overlap",
         "chips": ["`EXCLUDE USING gist`", "Leo's insert waits, then 23P01", "An index, and an error to handle"],
         "show": DESK + ["glass"], "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, two sessions", "lines": cut("box3",
             "ALTER TABLE room_bookings ADD CONSTRAINT",
             "  no_double_booking",
             "  EXCLUDE USING gist (room_id WITH =,",
             "    during WITH &&);",
             "ERROR:  conflicting key value violates",
             "  exclusion constraint \"no_double_booking\"",
             "23P01")},
         "beats": [
             {"say": "A stamp on the sheet has no such hole. The sheet itself refuses each line that breaks the rule.",
              "mark": ["sheet"], "set": {"sheet": {"lines": DUTY + ["line", "free", "line"], "stamp": True}},
              "notes": [["top", "the stamp: a constraint", "sand"]]},
             {"say": "In the code, the stamp is an exclusion constraint. No two rows have the same room and ranges that overlap.",
              "voice": "In the code, the stamp is an exclusion constraint. No two rows have the same room and ranges that overlap.",
              "mark": ["sheet"], "line": [0, 1, 2, 3], "set": {"sheet": {"lines": DUTY + ["line", "free", "line"], "stamp": True}}},
             {"say": "PostgreSQL checks it with a GiST index. The extension `btree_gist` puts the equal sign on a number in that index.",
              "voice": "Postgres checks it with a gist index. The extension B tree gist puts the equal sign on a number in that index.",
              "mark": ["sheet"], "line": [2], "set": {"sheet": {"lines": DUTY + ["line", "free", "line"], "stamp": True}}},
             {"say": "Mia books 15:00 to 16:00 and keeps her transaction open. Leo's insert of 15:30 waits for her open line.",
              "voice": "Mia books three to four and keeps her transaction open. Leo's insert of three thirty waits for her open line.",
              "mark": ["glass"], "set": {"sheet": {"lines": DUTY + ["line", "free", "new"], "stamp": True}},
              "move": [[M_S, "write", 0], [L_S, "write", 900]], "notes": [["right", "Leo waits", "plain"]]},
             {"say": "Mia commits, and Leo fails with SQLSTATE 23P01, an exclusion violation. A booking from 16:00, and room 7 at 15:30, both worked.",
              "voice": "Mia commits, and Leo fails with the error code two three P zero one, an exclusion violation. A booking from four, and room seven at three thirty, both worked.",
              "mark": ["leo"], "line": [4, 5, 6], "set": {"sheet": {"lines": DUTY + ["line", "free", "new"], "stamp": True}},
              "notes": [["right", "23P01: refused", "mint"]]},
         ]},
        {"part": 2, "title": "If the rule fits a constraint, make it one",
         "chips": ["`UNIQUE` for an exact match", "`WITHOUT OVERLAPS` in PostgreSQL 18", "A total fits no constraint"],
         "callout": ["insight", "Rule", "If the rule fits a constraint, make it one. Then lock a row that you can name."],
         "show": DESK, "set": {"sheet": {"lines": DUTY + ["line", "free", "new"], "stamp": True}}, "links": NO_PEN,
         "code": {"title": "Constraints, from the lesson", "lines": cut("text nooverlap",
             "UNIQUE (merchant_id, payout_day)",
             "UNIQUE (room_id, during WITHOUT OVERLAPS)")},
         "beats": [
             {"say": "For an exact match, the stamp is `UNIQUE`. One payout for each shop on each day is a unique key.",
              "voice": "For an exact match, the stamp is unique. One payout for each shop on each day is a unique key.",
              "mark": ["sheet"], "line": [0]},
             {"say": "PostgreSQL 18 also has a temporal key, `WITHOUT OVERLAPS`. On the test Mac, it refused the same overlap with 23P01.",
              "voice": "Postgres eighteen also has a temporal key, without overlaps. On the test Mac, it refused the same overlap with two three P zero one.",
              "mark": ["sheet"], "line": [1], "notes": [["top", "a temporal key", "plain"]]},
             {"say": "The pen and the stamp each give the second booker a thing to wait for, or a clear refusal.",
              "mark": ["pen", "sheet"]},
             {"say": "Some rules fit no stamp. They add numbers across rows: a total, a count of doctors, a sum of refunds.",
              "mark": ["sheet"], "notes": [["top", "a total fits no stamp", "danger"]]},
             {"say": "Can a hand hold the empty space itself?",
              "mark": ["mia"]},
         ]},
        # ================= part 4: predicate locks and next-key locks
        {"part": 3, "title": "A hand on the search covers later lines",
         "chips": ["A predicate lock: a `WHERE` part", "MySQL locks index entries and gaps", "The check finds nothing"],
         "show": DESK, "set": ROOM, "links": NO_PEN,
         "code": {"title": "mysql, session A", "lines": cut("box4",
             "START TRANSACTION;",
             "SELECT booking_id, starts_at, ends_at ...",
             "WHERE room_id = 4 AND starts_at < ...",
             "FOR UPDATE;",
             "Empty set")},
         "beats": [
             {"say": "Picture a hand on the search itself. It holds each line that matches the search, also a line that comes later.",
              "mark": ["sheet"], "notes": [["top", "a hand on the search", "sand"]]},
             {"say": "In the code, that hand is a predicate lock. A predicate is the WHERE part of a query.",
              "voice": "In the code, that hand is a predicate lock. A predicate is the where part of a query.",
              "mark": ["sheet"], "notes": [["top", "a predicate lock", "sand"]]},
             {"say": "A check of each write against each held search is slow. So real databases lock a part of an index, which is quick to check.",
              "mark": ["sheet"]},
             {"say": "MySQL stores its tables with InnoDB. At its default level, Repeatable Read, a locking read puts a next-key lock on each index entry that it scans.",
              "voice": "My S Q L stores its tables with inno D B. At its default level, Repeatable Read, a locking read puts a next-key lock on each index entry that it scans.",
              "mark": ["mia"], "line": [0, 1, 2, 3]},
             {"say": "A next-key lock holds the entry, plus the gap before it. Mia checks room 4 from 12:00 to 13:00, and gets an empty set.",
              "voice": "A next-key lock holds the entry, plus the gap before it. Mia checks room four from twelve to one, and gets an empty set.",
              "mark": ["sheet"], "line": [4], "set": {"sheet": {"lines": DUTY + ["held", "gap", "held"]}},
              "move": [[M_S, "back", 0, "back"]], "notes": [["left", "Mia: Empty set", "plain"]]},
         ]},
        {"part": 3, "title": "In MySQL, a harmless 13:30 booking waits",
         "chips": ["Next-key locks on 09:00 and 14:00", "Leo's 13:30: error 1205", "Harmless bookings also wait"],
         "show": DESK + ["glass"], "set": {"sheet": {"lines": DUTY + ["held", "gap", "held"]}}, "links": NO_PEN,
         "flat": {"code": {"title": "mysql, sessions B and C", "lines": cut("box4 run_b3",
             "SET innodb_lock_wait_timeout = 5;",
             "INSERT INTO room_bookings (room_id, starts_at, ...",
             "VALUES (4, '2026-12-01 13:30', '2026-12-01 14:00', ...",
             "| index_name | lock_mode              | lock_status |",
             "...| GRANTED     | 4, 0x99BB829000, 1 |",
             "...| GRANTED     | 4, 0x99BB82E000, 2 |",
             "| room_time  | X,GAP,INSERT_INTENTION | WAITING     |",
             "ERROR 1205 (HY000) at line 3: Lock wait timeout exceeded",
             "Query OK, 1 row affected")}},
         "beats": [
             {"say": "Now Leo books room 4 from 13:30 to 14:00. That booking overlaps nothing that Mia asked about.",
              "voice": "Now Leo books room four from one thirty to two. That booking overlaps nothing that Mia asked about.",
              "line": [0, 1, 2]},
             {"say": "A third session reads `performance_schema.data_locks`. Mia holds next-key locks on the entries of 09:00 and 14:00.",
              "voice": "A third session reads the table data locks of the performance schema. Mia holds next-key locks on the entries of nine and two.",
              "line": [3, 4, 5]},
             {"say": "Leo's insert waits for an insert intention lock on the gap before 14:00. Mia holds that gap.",
              "voice": "Leo's insert waits for an insert intention lock on the gap before two. Mia holds that gap.",
              "line": [6]},
             {"say": "After 5 seconds, Leo gets error 1205, a lock wait timeout.",
              "voice": "After five seconds, Leo gets error twelve oh five, a lock wait timeout.",
              "line": [7]},
             {"say": "So a next-key lock covers more than the search. Bookings in other gaps went in at once: 15:30 in room 4, 12:30 in room 7.",
              "voice": "So a next-key lock covers more than the search. Bookings in other gaps went in at once: three thirty in room four, twelve thirty in room seven.",
              "line": [8]},
         ]},
        {"part": 3, "title": "Read Committed drops the gaps, and the phantom returns",
         "chips": ["No gap locks at Read Committed", "Leo's 13:30 goes in at once", "PostgreSQL has no gap locks"],
         "show": DESK, "set": ROOM, "links": NO_PEN,
         "beats": [
             {"say": "At Read Committed, InnoDB takes no gap locks for searches and scans, the docs say.",
              "voice": "At Read Committed, inno D B takes no gap locks for searches and scans, the docs say.",
              "mark": ["sheet"], "notes": [["top", "no gap locks", "plain"]]},
             {"say": "On the test Mac, the same check at Read Committed let Leo's 13:30 booking in at once. Then the phantom comes back.",
              "voice": "On the test Mac, the same check at Read Committed let Leo's one thirty booking in at once. Then the phantom comes back.",
              "mark": ["leo"], "move": [[L_S, "write", 0]], "set": {"sheet": {"lines": DUTY + ["line", "free", "new", "line"]}},
              "notes": [["right", "13:30: in at once", "danger"]]},
             {"say": "PostgreSQL has no gap locks. Its `FOR UPDATE` locks only the rows that it returns, at each level.",
              "voice": "Postgres has no gap locks. Its for update locks only the rows that it returns, at each level.",
              "mark": ["sheet"]},
             {"say": "PostgreSQL keeps predicate locks only at Serializable, and they never make a session wait. So who stops the clash there?",
              "voice": "Postgres keeps predicate locks only at Serializable, and they never make a session wait. So who stops the clash there?",
              "mark": ["mia", "leo"]},
         ]},
        # ================= part 5: Serializable
        {"part": 4, "title": "The manager tears up Leo's line at COMMIT",
         "chips": ["Check and insert at Serializable", "Leo's `COMMIT`: 40001", "Retry from the start"],
         "callout": ["next", "Rule", "Keep Serializable for sums across rows, and give it a retry loop."],
         "show": ["sheet", "mia", "leo", "boss"], "set": ROOM, "links": NO_PEN,
         "code": {"title": "psql, two sessions", "lines": cut("box5",
             "BEGIN ISOLATION LEVEL SERIALIZABLE;",
             "SELECT count(*) FROM room_bookings ...",
             "-- A: 0, so book",
             "-- B: 0, so book",
             "ERROR:  could not serialize access due",
             "  to read/write dependencies ...",
             "40001")},
         "beats": [
             {"say": "In PostgreSQL, a manager notes each read of each colleague and checks each write against the notes. Nobody waits for a pen.",
              "voice": "In Postgres, a manager notes each read of each colleague and checks each write against the notes. Nobody waits for a pen.",
              "mark": ["boss"], "notes": [["top", "the manager notes reads", "sand"]]},
             {"say": "In the code, the manager is Serializable Snapshot Isolation, S S I. Each read leaves a SIREAD lock, a note that never blocks.",
              "voice": "In the code, the manager is Serializable Snapshot Isolation, S S I. Each read leaves an S I read lock, a note that never blocks.",
              "mark": ["boss"], "line": [0]},
             {"say": "Mia and Leo count the bookings of room 4. Both get 0, and both write a line.",
              "voice": "Mia and Leo count the bookings of room four. Both get zero, and both write a line.",
              "mark": ["mia", "leo"], "line": [1, 2, 3], "set": CLASH,
              "move": [[M_S, "back", 0, "back"], [L_S, "back", 300, "back"], [M_S, "write", 1500], [L_S, "write", 1800]]},
             {"say": "Mia commits first, and the manager sees that each wrote under the note of the other. She tears up Leo's line at `COMMIT`: 40001.",
              "voice": "Mia commits first, and the manager sees that each wrote under the note of the other. She tears up Leo's line at commit: four zero zero zero one.",
              "mark": ["sheet"], "line": [4, 5, 6], "set": {"sheet": {"lines": DUTY + ["line", "new", "torn", "line"]}},
              "notes": [["right", "COMMIT: 40001", "danger"]]},
             {"say": "Leo runs again from the start. His retry counts 1, so he does not book.",
              "voice": "Leo runs again from the start. His retry counts one, so he does not book.",
              "mark": ["leo"], "set": {"sheet": {"lines": DUTY + ["line", "new", "line"]}},
              "move": [[L_S, "back", 0, "back"]], "notes": [["right", "the retry counts 1", "mint"]]},
         ]},
        {"part": 4, "title": "False alarms in PostgreSQL, deadlocks in MySQL",
         "chips": ["No index on `room_id`", "Room 7 still gets 40001", "MySQL: error 1213"],
         "show": ["sheet", "mia", "leo", "boss"], "set": {"sheet": {"lines": DUTY + ["line", "new", "line"]}}, "links": NO_PEN,
         "code": {"title": "mysql, at Serializable", "lines": cut("text run_b3b",
             "SELECT ... FOR SHARE",
             "ERROR 1213 (40001) ...",
             "Deadlock found when trying to get lock;",
             "try restarting transaction")},
         "beats": [
             {"say": "In PostgreSQL, a second run gave a false alarm. Mia booked room 4, Leo booked room 7, and Leo still got 40001.",
              "voice": "In Postgres, a second run gave a false alarm. Mia booked room four, Leo booked room seven, and Leo still got four zero zero zero one.",
              "mark": ["leo"], "notes": [["right", "room 7: 40001", "danger"]]},
             {"say": "The table has no index on `room_id`, so each count read the whole table. The docs advise index scans, and READ ONLY for readers.",
              "voice": "The table has no index on room I D, so each count read the whole table. The docs advise index scans, and read only for readers.",
              "mark": ["boss"]},
             {"say": "MySQL Serializable uses locks. With autocommit off, InnoDB turns each plain SELECT into `SELECT ... FOR SHARE`.",
              "voice": "My S Q L Serializable uses locks. With autocommit off, inno D B turns each plain select into select for share.",
              "mark": ["sheet"], "line": [0]},
             {"say": "Both checks took shared locks on the same gap, and each insert waited for the other.",
              "mark": ["mia", "leo"], "move": [[M_S, "write", 0], [L_S, "write", 0]]},
             {"say": "InnoDB ended the deadlock with error 1213 for Leo. Mia's insert went in after 2.20 seconds.",
              "voice": "Inno D B ended the deadlock with error twelve thirteen for Leo. Mia's insert went in after two point two seconds.",
              "mark": ["leo"], "line": [1, 2, 3], "notes": [["right", "error 1213: a deadlock", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "4 of 12 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub03 run_sol03",
             "cd labs",
             "./gradlew :sql:test --tests 'sfz.txn.l03.*'",
             "12 tests completed, 4 failed",
             "    expected: \"23P01\"",
             "     but was: null",
             "labs/sql/src/main/resources/sfz/txn/l03/off_call.sql",
             "labs/sql/src/main/resources/sfz/txn/l03/book_room.sql",
             "labs/sql/src/main/resources/sfz/txn/l03/no_overlap.sql",
             "./gradlew :sql:test --tests 'sfz.txn.l03.*'",
             "...bookings at the same moment both get the room() PASSED",
             "BUILD SUCCESSFUL in 5s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, and Testcontainers starts PostgreSQL 18.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, and Testcontainers starts Postgres eighteen.",
              "line": [0, 1]},
             {"say": "On the test Mac, 4 of the 12 tests failed. One test expected 23P01 from an overlap, and it got nothing.",
              "voice": "On the test Mac, four of the twelve tests failed. One test expected two three P zero one from an overlap, and it got nothing.",
              "line": [2, 3, 4]},
             {"say": "Lock the rows of the rule in `off_call.sql`. Lock the row of the room in `book_room.sql`.",
              "voice": "Lock the rows of the rule in off call dot S Q L. Lock the row of the room in book room dot S Q L.",
              "line": [5, 6]},
             {"say": "Then write the exclusion constraint in `no_overlap.sql`.",
              "voice": "Then write the exclusion constraint in no overlap dot S Q L.",
              "line": [7]},
             {"say": "Run the tests again. With the reference answer, all 12 tests passed in 5 seconds.",
              "voice": "Run the tests again. With the reference answer, all twelve tests passed in five seconds.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "Back at the desk, room 4 has one booking",
         "chips": ["Constraint, lock, or Serializable", "One booking at noon", "A check for an absent row"],
         "show": DESK, "set": {"sheet": {"lines": DUTY + ["line", "new", "line"], "stamp": True}}, "links": NO_PEN,
         "code": {"title": "The ladder of fixes", "lines": cut("text",
             "FOR UPDATE on the rows read",
             "Lock a parent row",
             "UNIQUE or exclusion constraint",
             "Serializable, PostgreSQL",
             "Serializable, MySQL")},
         "beats": [
             {"say": "The next day, Mia and Leo both want room 4 at noon. The stamp refuses the second line, and room 4 has one booking.",
              "voice": "The next day, Mia and Leo both want room four at noon. The stamp refuses the second line, and room four has one booking.",
              "mark": ["sheet"], "notes": [["top", "one booking at noon", "mint"]]},
             {"say": "A hand on each line works when the rows exist. The pen of a parent row works when one row stands for the clash.",
              "mark": ["pen"], "line": [0, 1]},
             {"say": "A stamp works when the rule is a key or no overlap. Use it first, and handle 23505 or 23P01.",
              "voice": "A stamp works when the rule is a key or no overlap. Use it first, and handle two three five zero five or two three P zero one.",
              "mark": ["sheet"], "line": [2]},
             {"say": "Keep Serializable for sums across rows that you cannot name. Pay with retries in PostgreSQL, and with waits in MySQL.",
              "voice": "Keep Serializable for sums across rows that you cannot name. Pay with retries in Postgres, and with waits in My S Q L.",
              "mark": ["mia", "leo"], "line": [3, 4]},
             {"say": "In your code, look for a SELECT that checks for an absent row before an INSERT. Who holds the pen there?",
              "voice": "In your code, look for a select that checks for an absent row before an insert. Who holds the pen there?",
              "mark": ["sheet"], "notes": [["top", "a check, then an INSERT?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "materializing", "booking", "during", "locking"}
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
                elif "show" in st and k not in st["show"] + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
            for l in bt.get("line", []):
                lines = (st.get("code") or (st.get("flat") or {}).get("code") or {}).get("lines", [])
                if l >= len(lines):
                    bad.append(f"step {s + 1} beat {b + 1}: line {l} is out of the panel")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/txn-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {words} spoken words, about {words / 150:.1f} min")
