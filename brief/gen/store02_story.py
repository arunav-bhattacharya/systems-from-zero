#!/usr/bin/env python3
"""The story video of store-02, "Pages, tuples and heap files": writes content/story/store-02.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/store02_stage.py): the same car park level with its
numbered board, Mia and Leo, the same TOAST yard, and it plays alone.

The plan:
- The place: your car park at the station. Each level has the same size; in the code the table ledger is one file of 8 KB pages, and a level is a page.
- The people: Mia, who runs the car park (the database), and Leo, a driver with the ticket "level 0, line 4" (the ctid that an index keeps).
- The stake: Leo must find his car with that ticket in the evening, also after cars leave and Mia moves cars. If line 4 changes, each index points at the wrong row.
- Steps 1 to 4 (part 1): the place and the stake; 1,000 rows fill 7 pages, 57,344 bytes, 157 rows a page and 58 on page 6; the ctid (0,4), (0,157), (1,1); the file under base/<db>/<filenode>, 1 GB segments, the free space map, a heap in no order.
- Steps 5 to 8 (part 2): cars back to back with no board (the first fix that fails); the board at the entrance is the slot array (the insert of SlottedPage.kt); page 0 in pageinspect: lower 652, upper 656, 4 bytes free; a sequence diagram: index, line pointer, row, and the promise that a line pointer never moves.
- Steps 9 to 13 (part 3): a DELETE only marks rows 2 and 3 (t_xmax 858); a sequence diagram: why the bytes stay; VACUUM frees slots 2 and 3 and moves row 4 from byte 8,000 to 8,096, upper 656 to 752; the file stays 57,344 bytes and the next row is (0,2), VACUUM FULL locks; the lab page: delete and compact keep each slot id.
- Steps 14 to 16 (part 4): row 1 from near: 24 bytes of header, 48 in all; a row must fit on a page, TOAST compresses 20,000 letters A to 241 bytes; 12,800 hex digits go to the TOAST yard, 6 chunks of 1,996 and one of 824, the row keeps 46 bytes.
- Step 17: how to do it on your computer (Docker, psql, pageinspect, the lab: 10 tests fail, then all 10 pass).
- Step 18: the return.
- The first fix that fails: cars back to back with no board. A search walks past each earlier car, and a car that moves leaves the ticket pointing into the middle of another car. Later: the expectation that a DELETE and a VACUUM shrink the file.
- The turn: a board at the entrance. The index points at a line of the board, and the line points at the car, so a car can move and its line number stays.
- The real thing: the psql boxes and their measured output (pg_relation_size, ctid, page_header, heap_page_items, the TOAST chunks), insert, delete and compact of SlottedPage.kt, the Gradle runs of the lab, in code panels and large code steps.
- The cost or the limit: one more step for each lookup; 24 bytes of header and 4 of line pointer for each row, so narrow tables pay the most; a row must fit on one page; VACUUM keeps the file size, and VACUUM FULL locks the table; a heap has no order, so a search by id reads each page.
- The return: in the evening Leo's ticket still finds his car. In your code, look for the size of each row, for a wide JSON column behind SELECT *, and for a table that does not shrink after a large DELETE.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store02_stage import STAGE, LV, B4, B4V, B4N, CARS, CARSV, CARSN   # noqa: E402
from flat import seq                                                     # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "w-store-01"              # the measured runs of the lesson
OWN = Path(__file__).parent / "runs" / "store-02"    # the Gradle runs of this video
LESSON = json.loads((ROOT / "content/lessons/store-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _read(p):
    return p.read_text() if p.exists() else ""


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "lab": (LAB / "solution/kotlin/sfz/store/l02/SlottedPage.kt").read_text(),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n./gradlew :internals:solutionTest --tests 'sfz.store.l02.*'",
    "run": _read(RUN / "s02.txt"),
    "xml": _read(RUN / "res02/TEST-sfz.store.l02.SlottedPageTest.xml"),
    "stub": _read(OWN / "stub.txt"), "sol": _read(OWN / "sol.txt"),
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


ML = "ml"                                  # Mia to the level
BASE = ["level", "leo", "mia"]
T = BASE + ["ticket"]
OFF = {ML: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Leo's ticket, the address that an index keeps
things["ticket"] = {"kind": "NoteCard", "at": [5, 10], "phone": None, "name": "Leo's ticket",
                    "opts": {"title": "ticket", "rows": ["level 0", "line 4"]}}
links = json.loads(json.dumps(STAGE["links"]))
links[ML] = ["mia", "level", {"heads": "end"}]

SEQ_SLOT = seq(["Index", "Line pointer", "Row", "Cleanup"], [
    {"from": "Index", "to": "Line pointer", "label": "(0,4): slot 4"},
    {"from": "Line pointer", "to": "Row", "label": "offset, length"},
    {"from": "Row", "to": "Index", "label": "the row", "kind": "reply"},
    {"from": "Cleanup", "to": "Row", "label": "move the bytes"},
    {"from": "Cleanup", "to": "Line pointer", "label": "new offset"},
    {"from": "Index", "to": "Line pointer", "label": "(0,4): slot 4"},
    {"from": "Line pointer", "to": "Row", "label": "new offset, length"},
    {"from": "Row", "to": "Index", "label": "the same row", "kind": "reply"},
], label="A lookup: the index names a slot, the slot names the bytes; a move changes only the slot")

SEQ_DEL = seq(["Old query", "DELETE", "Page 0", "VACUUM"], [
    {"from": "Old query", "to": "Page 0", "label": "start: read page 0"},
    {"from": "DELETE", "to": "Page 0", "label": "rows 2, 3: t_xmax = 858"},
    {"from": "Old query", "to": "Page 0", "label": "read rows 2 and 3"},
    {"from": "Page 0", "to": "Old query", "label": "rows 2 and 3", "kind": "reply"},
    {"from": "VACUUM", "to": "Page 0", "label": "free slots 2 and 3"},
    {"from": "VACUUM", "to": "Page 0", "label": "move row 4 up"},
], label="A DELETE marks the rows; a query that started earlier still reads them; VACUUM frees the space later")

STORY = {
    "slug": "store-02", "lesson": "store-02", "section": 0,
    "title": "A level, a board and a ticket: the slotted page",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"] + " A ticket card stands next to Leo.",
    "legend": STAGE["legend"] + [["a walk past each car", "heavy"]],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: a table is a file of 8 KB pages
        {"part": 0, "title": "Each level of your car park has one size",
         "chips": ["Table `ledger`: one file", "Pages of 8,192 bytes", "An index needs a fixed address"],
         "show": BASE, "set": {"level": {"board": B4, "cars": CARS}}, "links": OFF,
         "code": {"title": "psql", "lines": cut("box1",
             "CREATE TABLE ledger (id bigint,",
             "  account text, amount_cents bigint);",
             "INSERT INTO ledger SELECT g, ...",
             "  ... generate_series(1, 1000) g;")},
         "beats": [
             {"say": "It is morning at the station, and you run the car park. Each level has the same size.",
              "mark": ["level"], "notes": [["top", "one size for each level", "sand"]]},
             {"say": "Mia runs the car park. Leo parks, and his ticket says: level 0, line 4.",
              "voice": "Mia runs the car park. Leo parks, and his ticket says: level zero, line four.",
              "mark": ["leo"], "move": [[LV, "req", 0]]},
             {"say": "In the evening, Leo must find his car with that ticket, also after Mia moves cars.",
              "mark": ["leo"], "notes": [["right", "the ticket must still work", "danger"]]},
             {"say": "In the code, the car park is the table `ledger`. Each level is one page of 8 KB, in one file.",
              "voice": "In the code, the car park is the table ledger. Each level is one page of eight kilobytes, in one file.",
              "mark": ["level"], "line": [0, 1, 2, 3], "notes": [["top", "a level: one page", "sand"]]},
             {"say": "PostgreSQL reads and writes only whole pages. Page `n` starts at byte `n × 8192`.",
              "voice": "Postgres reads and writes only whole pages. Page N starts at byte N times eight thousand one hundred ninety-two.",
              "mark": ["level"], "notes": [["top", "page n: byte n×8192", "plain"]]},
         ]},
        {"part": 0, "title": "1,000 rows fill exactly 7 pages",
         "chips": ["`pg_relation_size('ledger')`", "57,344 bytes: 7 pages", "Page 6 holds only 58 rows"],
         "show": BASE, "links": OFF,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run",
             "       file       | bytes",
             " base/16384/17602 | 57344",
             " page | rows",
             "    0 |  157",
             "    5 |  157",
             "    6 |   58",
             "(7 rows)")},
         "beats": [
             {"say": "Make a guess: how many pages do 1,000 small rows of three columns need?",
              "voice": "Make a guess: how many pages do one thousand small rows of three columns need?",
              "mark": ["level"]},
             {"say": "On the test Mac, the file had 57,344 bytes: exactly 7 pages.",
              "voice": "On the test Mac, the file had fifty-seven thousand three hundred forty-four bytes: exactly seven pages.",
              "mark": ["level"], "line": [0, 1], "notes": [["top", "57,344 bytes = 7 pages", "mint"]]},
             {"say": "Pages 0 to 5 held 157 rows each, and page 6 held 58.",
              "voice": "Pages zero to five held one hundred fifty-seven rows each, and page six held fifty-eight.",
              "mark": ["level"], "line": [2, 3, 4, 5, 6]},
             {"say": "The picture shows four bays. A real level of this table holds 157 cars.",
              "voice": "The picture shows four bays. A real level of this table holds one hundred fifty-seven cars.",
              "mark": ["level"], "notes": [["top", "157 rows: a full page", "plain"]]},
         ]},
        {"part": 0, "title": "Each car has an address: level and line",
         "chips": ["`SELECT ctid, * FROM ledger`", "Row 158 starts page 1: `(1,1)`", "An index keeps the ctid"],
         "show": T, "links": OFF,
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run",
             "  ctid   | id  | account | amount_cents",
             " (0,1)   |   1 | acct-1  |          100",
             " (0,2)   |   2 | acct-2  |          200",
             " (0,157) | 157 | acct-7  |        15700",
             " (1,1)   | 158 | acct-8  |        15800")},
         "beats": [
             {"say": "Leo's ticket is an address: the level, and the line on that level.",
              "mark": ["ticket"], "notes": [["right", "level 0, line 4", "sand"]]},
             {"say": "In the code, that address is the ctid, written as page and item. Leo's car is at `(0,4)`.",
              "voice": "In the code, that address is the C T I D, written as page and item. Leo's car is at zero, four.",
              "mark": ["ticket"], "line": [0], "notes": [["right", "the ticket: the ctid", "sand"]]},
             {"say": "Row 157 is at `(0,157)`. Row 158 starts page 1, at `(1,1)`.",
              "voice": "Row one hundred fifty-seven is at zero, one hundred fifty-seven. Row one hundred fifty-eight starts page one, at one, one.",
              "mark": ["level"], "line": [3, 4]},
             {"say": "An index keeps this address next to each value. So the item number must not change while the row stays on its page.",
              "mark": ["ticket"], "notes": [["top", "line 4 must stay", "danger"]]},
         ]},
        {"part": 0, "title": "A new car takes any level with room",
         "chips": ["`base/<db>/<filenode>`", "An insert asks the free space map", "Rows in no order: a heap"],
         "show": T, "links": OFF,
         "code": {"title": "The table on disk", "lines": cut("box1 run text",
             "SELECT pg_relation_filepath('ledger') ...",
             " base/16384/17602 | 57344",
             "A table over 1 GB is cut into files of 1 GB,",
             "On the test Mac its file was 17602_fsm.")},
         "beats": [
             {"say": "Where is that file? Each table is a separate file, in the folder of its database.",
              "mark": ["level"], "line": [0, 1]},
             {"say": "A table over 1 GB is cut into files of 1 GB, still one row of numbered pages.",
              "voice": "A table over one gigabyte is cut into files of one gigabyte, still one row of numbered pages.",
              "mark": ["level"], "line": [2]},
             {"say": "Next to it, a small file, the free space map, keeps one byte for each page: its free space.",
              "mark": ["level"], "line": [3], "notes": [["top", "the free space map", "plain"]]},
             {"say": "A new car takes any level with room, in no order. In the code, that table file is a heap.",
              "mark": ["mia"], "notes": [["top", "a heap: no order", "sand"]]},
             {"say": "Only when no page has room does PostgreSQL add a page at the end. But how does one level keep its line numbers?",
              "voice": "Only when no page has room does Postgres add a page at the end. But how does one level keep its line numbers?",
              "mark": ["level"]},
         ]},
        # ================= part 2: the slotted page
        {"part": 1, "title": "Cars back to back: a long walk",
         "chips": ["Rows packed from the start", "Find row 4: read rows 1 to 3", "A moved row breaks the index"],
         "show": T, "set": {"level": {"board": False, "cars": CARS}}, "links": {ML: "solid"},
         "beats": [
             {"say": "The plain way parks cars back to back from the entrance, with no board.",
              "mark": ["level"], "notes": [["top", "first fix: no board", "danger"]]},
             {"say": "Cars have different lengths, as rows do. To find car 4, Mia walks past cars 1 to 3.",
              "voice": "Cars have different lengths, as rows do. To find car four, Mia walks past cars one to three.",
              "mark": ["mia"], "move": [[ML, "heavy", 0]], "notes": [["left", "a walk past each car", "danger"]]},
             {"say": "Then car 2 leaves. Mia must move cars 3 and 4 up, or leave a hole.",
              "voice": "Then car two leaves. Mia must move cars three and four up, or leave a hole.",
              "mark": ["level"], "set": {"level": {"board": False, "cars": ["blue", "", "green", "orange"]}}},
             {"say": "She moves them up. Leo comes back, and his ticket points at the old place, into the middle of another car.",
              "mark": ["leo"], "set": {"level": {"board": False, "cars": ["blue", "green", "orange", ""]}},
              "move": [[LV, "req", 0]], "notes": [["right", "the old place: wrong car", "danger"]]},
             {"say": "In the code, an index that keeps a byte offset points into the middle of a row after a move.",
              "mark": ["ticket"]},
         ]},
        {"part": 1, "title": "A board at the front, cars at the back",
         "chips": ["A slot array, rows from the back", "Slots grow up, rows grow down", "Free space: one gap"],
         "show": T, "set": {"level": {"board": B4, "cars": CARS}}, "links": OFF,
         "code": {"title": "SlottedPage.kt", "lines": cut("lab",
             "const val PAGE_SIZE = 4096",
             "const val SLOT_SIZE = 4",
             "fun insert(record: ByteArray): Int? {",
             "  upper -= record.size",
             "  buf.put(upper, record)",
             "  val slot = slotCount()",
             "  setSlot(slot, upper, record.size)",
             "  lower += SLOT_SIZE")},
         "beats": [
             {"say": "So Mia puts a board at the entrance. Line 4 of the board says where car 4 stands.",
              "voice": "So Mia puts a board at the entrance. Line four of the board says where car four stands.",
              "mark": ["level"], "move": [[LV, "req", 0], [LV, "back", 1000, "back"]],
              "notes": [["top", "the board: the slot array", "sand"]]},
             {"say": "In the code, the board is the slot array. Each slot holds the offset and the length of one row.",
              "mark": ["level"]},
             {"say": "A new row goes just below `upper`, the start of the rows. Its slot goes after the last slot, and `lower` grows.",
              "voice": "A new row goes just below upper, the start of the rows. Its slot goes after the last slot, and lower grows.",
              "mark": ["level"], "line": [3, 4, 5, 6, 7]},
             {"say": "The page of the lab has 4,096 bytes, and each slot has 4 bytes.",
              "voice": "The page of the lab has four thousand ninety-six bytes, and each slot has four bytes.",
              "mark": ["level"], "line": [0, 1]},
             {"say": "Slots grow from the front, and rows from the back. So free space is always one gap in the middle.",
              "mark": ["level"], "notes": [["top", "free space: one gap", "mint"]]},
         ]},
        {"part": 1, "title": "Page 0 is full with 4 bytes free",
         "chips": ["`page_header(get_raw_page(...))`", "`lower` 652, `upper` 656", "One more row needs 52 bytes"],
         "show": T, "set": {"level": {"board": B4, "cars": CARS}}, "links": OFF,
         "code": {"title": "pageinspect, page 0 of ledger", "lines": cut("box2 run",
             " lower | upper | special | pagesize",
             "   652 |   656 |    8192 |     8192",
             " lp  | lp_off | lp_flags | lp_len | t_hoff",
             "   1 |   8144 |        1 |     48 |     24",
             "   2 |   8096 |        1 |     48 |     24",
             " 157 |    656 |        1 |     48 |     24")},
         "beats": [
             {"say": "Now look at page 0 of the real table. Make a guess: where do the slots end?",
              "voice": "Now look at page zero of the real table. Make a guess: where do the slots end?",
              "mark": ["level"]},
             {"say": "PostgreSQL calls a slot a line pointer. `pd_lower` is the end of the slots, and `pd_upper` is the start of the rows.",
              "voice": "Postgres calls a slot a line pointer. P D lower is the end of the slots, and P D upper is the start of the rows.",
              "mark": ["level"], "line": [0]},
             {"say": "The page header has 24 bytes, and 157 line pointers of 4 bytes add 628. So `lower` is 652.",
              "voice": "The page header has twenty-four bytes, and one hundred fifty-seven line pointers of four bytes add six hundred twenty-eight. So lower is six hundred fifty-two.",
              "mark": ["level"], "line": [0, 1], "notes": [["left", "24 + 157×4 = 652", "plain"]]},
             {"say": "Row 1 is at the end of the page, at byte 8,144. Each next row is 48 bytes lower, down to 656.",
              "voice": "Row one is at the end of the page, at byte eight thousand one hundred forty-four. Each next row is forty-eight bytes lower, down to six hundred fifty-six.",
              "mark": ["level"], "line": [2, 3, 4, 5]},
             {"say": "That leaves 4 free bytes. One more row needs 52 bytes with its slot, so the page is full.",
              "voice": "That leaves four free bytes. One more row needs fifty-two bytes with its slot, so the page is full.",
              "mark": ["level"], "line": [1], "notes": [["top", "4 bytes free: full", "danger"]]},
         ]},
        {"part": 1, "title": "Index, then slot, then row",
         "chips": ["Line pointer: offset and length", "A line pointer never moves", "One more step for each lookup"],
         "flat": {"svg": SEQ_SLOT},
         "beats": [
             {"say": "Leo's ticket is the entry of the index. It names page 0 and slot 4.",
              "voice": "Leo's ticket is the entry of the index. It names page zero and slot four.",
              "n": 1, "hi": ["m0"]},
             {"say": "The slot gives the offset and the length, and the database reads the row.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Later, the cleanup moves the bytes of the row inside the page, and the slot gets the new offset.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The index still says slot 4, and slot 4 still finds the same row.",
              "voice": "The index still says slot four, and slot four still finds the same row.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "The docs promise that a line pointer never moves until it is freed. The cost is one more step for each lookup.",
              "n": 8, "hi": ["p:Line pointer"]},
         ]},
        # ================= part 3: a delete marks, VACUUM frees
        {"part": 2, "title": "A DELETE only marks the two cars",
         "chips": ["`DELETE ... WHERE id IN (2, 3)`", "`t_xmax = 858` on rows 2 and 3", "The bytes stay in the file"],
         "show": T, "set": {"level": {"board": B4, "cars": CARS}}, "links": OFF,
         "code": {"title": "psql, rows 1 to 4 of page 0", "lines": cut("box3 run",
             "DELETE FROM ledger WHERE id IN (2, 3);",
             "DELETE 2",
             "... | lp_len | t_xmin | t_xmax",
             "... |     48 |    857 |      0",
             "... |     48 |    857 |    858",
             "... |     48 |    857 |    858",
             "... |     48 |    857 |      0")},
         "beats": [
             {"say": "In the afternoon, the drivers of cars 2 and 3 leave. In the code, that is a DELETE of rows 2 and 3.",
              "voice": "In the afternoon, the drivers of cars two and three leave. In the code, that is a delete of rows two and three.",
              "mark": ["level"], "line": [0, 1]},
             {"say": "Make a guess: does PostgreSQL remove their bytes now?",
              "voice": "Make a guess: does Postgres remove their bytes now?",
              "mark": ["level"]},
             {"say": "No. Mia only puts a red cross on the two cars, and they stay in their bays.",
              "mark": ["level"], "set": {"level": {"cars": ["blue", "xred", "xgreen", "orange"]}},
              "notes": [["top", "marked, not removed", "plain"]]},
             {"say": "A query that started before the DELETE can still need those rows. It reads the data as it was when it started.",
              "voice": "A query that started before the delete can still need those rows. It reads the data as it was when it started.",
              "mark": ["mia"], "set": {"level": {"cars": ["blue", "xred", "xgreen", "orange"]}}},
             {"say": "In the code, the DELETE writes its transaction id, 858, into `t_xmax` of each row. The field means: deleted by.",
              "voice": "In the code, the delete writes its transaction id, eight hundred fifty-eight, into T X max of each row. The field means: deleted by.",
              "mark": ["level"], "line": [2, 4, 5], "set": {"level": {"cars": ["blue", "xred", "xgreen", "orange"]}},
              "notes": [["left", "t_xmax = 858", "plain"]]},
         ]},
        {"part": 2, "title": "An old query still reads the marked rows",
         "chips": ["`t_xmax`: deleted by", "Old readers keep their view", "Space comes back later"],
         "flat": {"svg": SEQ_DEL},
         "beats": [
             {"say": "Here is the order. A query starts, and it reads page 0.",
              "voice": "Here is the order. A query starts, and it reads page zero.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then the DELETE marks rows 2 and 3 with its transaction id.",
              "voice": "Then the delete marks rows two and three with its transaction id.",
              "n": 2, "hi": ["m1"]},
             {"say": "The old query reads rows 2 and 3 again, and it still gets them. A new query does not see them.",
              "voice": "The old query reads rows two and three again, and it still gets them. A new query does not see them.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "So the bytes must stay for a while. Later, VACUUM gives the space back.",
              "voice": "So the bytes must stay for a while. Later, vacuum gives the space back.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 2, "title": "VACUUM moves car 4, and line 4 stays",
         "chips": ["`VACUUM ledger`", "Row 4: byte 8,000 to 8,096", "`upper` 656 to 752"],
         "show": T, "set": {"level": {"board": B4, "cars": ["blue", "xred", "xgreen", "orange"]}}, "links": OFF,
         "code": {"title": "psql, after VACUUM", "lines": cut("box3 run",
             "VACUUM ledger;",
             " lower | upper",
             "   652 |   752",
             " lp | lp_off | lp_flags | lp_len ...",
             "  1 |   8144 |        1 |     48 ...",
             "  2 |      0 |        0 |      0 ...",
             "  3 |      0 |        0 |      0 ...",
             "  4 |   8096 |        1 |     48 ...")},
         "beats": [
             {"say": "Later, Mia runs VACUUM, the cleanup of the table. It does two things on page 0.",
              "voice": "Later, Mia runs vacuum, the cleanup of the table. It does two things on page zero.",
              "mark": ["mia"], "line": [0]},
             {"say": "First, lines 2 and 3 of the board become free: offset 0, length 0.",
              "voice": "First, lines two and three of the board become free: offset zero, length zero.",
              "mark": ["level"], "line": [5, 6],
              "set": {"level": {"board": ["1 blue", "!2", "!3", "4 orange"], "cars": ["blue", "", "", "orange"]}}},
             {"say": "Second, Mia moves car 4 up, next to car 1. In the code, row 4 moves from byte 8,000 to 8,096.",
              "voice": "Second, Mia moves car four up, next to car one. In the code, row four moves from byte eight thousand to eight thousand ninety-six.",
              "mark": ["level"], "line": [7], "set": {"level": {"board": B4V, "cars": CARSV}},
              "notes": [["left", "row 4: 8,000 to 8,096", "mint"]]},
             {"say": "The rows slide together, and `upper` rises from 656 to 752. That gives 96 free bytes in one gap.",
              "voice": "The rows slide together, and upper rises from six hundred fifty-six to seven hundred fifty-two. That gives ninety-six free bytes in one gap.",
              "mark": ["level"], "line": [1, 2], "set": {"level": {"board": B4V, "cars": CARSV}}},
             {"say": "Leo comes back with line 4 on his ticket, and the board sends him to his car. Row 4 is still `(0,4)`.",
              "voice": "Leo comes back with line four on his ticket, and the board sends him to his car. Row four is still zero, four.",
              "mark": ["leo"], "set": {"level": {"board": B4V, "cars": CARSV}},
              "move": [[LV, "req", 0], [LV, "back", 1200, "back"]], "notes": [["right", "row 4 is still (0,4)", "mint"]]},
         ]},
        {"part": 2, "title": "The file keeps its size, and line 2 returns",
         "chips": ["`pg_relation_size`: 57,344", "The next row is `(0,2)`", "`VACUUM FULL` locks the table"],
         "show": T, "set": {"level": {"board": B4V, "cars": CARSV}}, "links": OFF,
         "code": {"title": "psql, after VACUUM", "lines": cut("box3 run",
             "SELECT pg_relation_size('ledger') AS bytes;",
             " 57344",
             "INSERT INTO ledger VALUES (5000, ...",
             "  ... RETURNING ctid;",
             " (0,2)")},
         "beats": [
             {"say": "Make a guess: after the DELETE and VACUUM, is the file smaller?",
              "voice": "Make a guess: after the delete and the vacuum, is the file smaller?",
              "mark": ["level"]},
             {"say": "No. The file is still 57,344 bytes.",
              "voice": "No. The file is still fifty-seven thousand three hundred forty-four bytes.",
              "mark": ["level"], "line": [0, 1], "notes": [["top", "still 57,344 bytes", "danger"]]},
             {"say": "VACUUM frees space inside the file for new rows of the same table. It does not give the disk space back.",
              "voice": "Vacuum frees space inside the file for new rows of the same table. It does not give the disk space back.",
              "mark": ["level"]},
             {"say": "A new car comes, and it takes line 2 of level 0. In the code, the next insert returned `(0,2)`, not a row on a new page 7.",
              "voice": "A new car comes, and it takes line two of level zero. In the code, the next insert returned zero, two, not a row on a new page seven.",
              "mark": ["level"], "line": [2, 3, 4], "set": {"level": {"board": B4N, "cars": CARSN}},
              "notes": [["top", "the new row: (0,2)", "mint"]]},
             {"say": "To get the disk back, `VACUUM FULL` writes a new file. The docs say that it holds an `ACCESS EXCLUSIVE` lock on the table for the full run.",
              "voice": "To get the disk back, vacuum full writes a new file. The docs say that it holds an access exclusive lock on the table for the full run.",
              "mark": ["mia"], "set": {"level": {"board": B4N, "cars": CARSN}},
              "notes": [["top", "VACUUM FULL locks the table", "danger"]]},
         ]},
        {"part": 2, "title": "The lab page never gives a slot twice",
         "chips": ["`delete` and `compact`", "Same slot id, new offset", "A dead slot stays dead"],
         "show": BASE, "set": {"level": {"board": B4V, "cars": CARSV}}, "links": OFF,
         "code": {"title": "SlottedPage.kt", "lines": cut("lab",
             "fun delete(slot: Int) {",
             "  setSlot(slot, 0, 0)",
             "fun compact() {",
             "  val live = (0 until slotCount())",
             "    .filter { slotLength(it) > 0 }",
             "  for (slot in live) {",
             "   System.arraycopy(bytes, slotOffset(slot),",
             "    setSlot(slot, top, len)")},
         "beats": [
             {"say": "The page of the lab is stricter. It has no VACUUM and no index.",
              "voice": "The page of the lab is stricter. It has no vacuum and no index.",
              "mark": ["level"]},
             {"say": "A delete sets the slot to offset 0 and length 0. That slot number stays dead for the life of the page.",
              "voice": "A delete sets the slot to offset zero and length zero. That slot number stays dead for the life of the page.",
              "mark": ["level"], "line": [0, 1]},
             {"say": "The function `compact` moves the live records, from the highest offset down. Each one moves only into free space.",
              "voice": "The function compact moves the live records, from the highest offset down. Each one moves only into free space.",
              "mark": ["mia"], "line": [2, 3, 4, 5, 6]},
             {"say": "Each record keeps its slot id, with a new offset. An insert calls `compact` when the holes make enough room.",
              "voice": "Each record keeps its slot id, with a new offset. An insert calls compact when the holes make enough room.",
              "mark": ["level"], "line": [7], "notes": [["top", "same slot, new offset", "mint"]]},
             {"say": "So a row can move, and its address stays. But what does one row cost on the page?",
              "mark": ["level"]},
         ]},
        # ================= part 4: what a row costs, and TOAST
        {"part": 3, "title": "Half of a small row is header",
         "chips": ["`heap_page_items`, row 1", "24 bytes of header, 48 in all", "Narrow tables pay the most"],
         "flat": {"code": {"title": "Row 1 of ledger: 48 bytes", "lines": cut("text",
             "The tuple header: 23 bytes of fields in the docs,",
             "plus 1 byte of padding, so the data starts at t_hoff = 24.",
             "id: 8 bytes.",
             "'acct-1': 7 bytes, a length byte and 6 letters.",
             "1 byte of padding, so that the next 8-byte value starts",
             "amount_cents: 8 bytes.")}},
         "beats": [
             {"say": "Now look at one car from near. Row 1 holds two numbers and a name of six letters, and it takes 48 bytes.",
              "voice": "Now look at one car from near. Row one holds two numbers and a name of six letters, and it takes forty-eight bytes."},
             {"say": "First comes the tuple header: 23 bytes of fields, plus 1 byte of padding. So the data starts at byte 24.",
              "voice": "First comes the tuple header: twenty-three bytes of fields, plus one byte of padding. So the data starts at byte twenty-four.",
              "line": [0, 1]},
             {"say": "Then the id takes 8 bytes, and `acct-1` takes 7: a length byte and six letters.",
              "voice": "Then the id takes eight bytes, and acct one takes seven: a length byte and six letters.",
              "line": [2, 3]},
             {"say": "One byte of padding follows, so that the amount starts at a multiple of 8. The amount takes 8 bytes.",
              "voice": "One byte of padding follows, so that the amount starts at a multiple of eight. The amount takes eight bytes.",
              "line": [4, 5]},
             {"say": "The header holds `t_xmin` and `t_xmax`, the transactions that inserted and deleted the row. So half of this row is overhead.",
              "voice": "The header holds T X min and T X max, the transactions that inserted and deleted the row. So half of this row is overhead.",
              "line": [0]},
         ]},
        {"part": 3, "title": "A coach does not fit on one level",
         "chips": ["TOAST starts at about 2 kB", "20,000 letters `A`: 241 bytes", "A row must fit in one page"],
         "show": BASE, "set": {"level": {"board": B4N, "cars": CARSN}}, "links": OFF,
         "code": {"title": "psql, table receipts", "lines": cut("box4 run",
             " id | chars | stored_bytes",
             "  1 | 20000 |          241",
             "  2 | 12800 |        12800",
             " lp | lp_len",
             "  1 |    269",
             "  2 |     46")},
         "beats": [
             {"say": "Narrow rows pay the most. A row of two `int` columns pays 28 bytes for 8 bytes of data.",
              "voice": "Narrow rows pay the most. A row of two integer columns pays twenty-eight bytes for eight bytes of data.",
              "mark": ["level"], "notes": [["top", "28 bytes for 8 data", "danger"]]},
             {"say": "Then a coach comes. A row must fit on one level, because a board line points only inside its own level.",
              "mark": ["level"]},
             {"say": "In the code, TOAST starts when a row is wider than about 2 kB. First, it compresses the large values.",
              "voice": "In the code, toast starts when a row is wider than about two kilobytes. First, it compresses the large values.",
              "mark": ["level"], "notes": [["top", "over about 2 kB: TOAST", "plain"]]},
             {"say": "Make a guess: 20,000 letters `A`, or 12,800 hex digits from `md5`. Which one stays in the row?",
              "voice": "Make a guess: twenty thousand letters A, or twelve thousand eight hundred hex digits from M D five. Which one stays in the row?",
              "mark": ["level"], "line": [0]},
             {"say": "The letters compressed to 241 bytes and stayed, in a row of 269 bytes. The hex digits did not compress.",
              "voice": "The letters compressed to two hundred forty-one bytes and stayed, in a row of two hundred sixty-nine bytes. The hex digits did not compress.",
              "mark": ["level"], "line": [1, 2, 4], "notes": [["top", "20,000 × A: 241 bytes", "mint"]]},
         ]},
        {"part": 3, "title": "Big values go to the TOAST yard",
         "chips": ["Chunks of about 2,000 bytes", "The row keeps 46 bytes", "`SELECT *` reads each chunk"],
         "show": BASE + ["yard"], "set": {"level": {"board": B4N, "cars": CARSN}}, "links": OFF,
         "code": {"title": "psql, the TOAST table", "lines": cut("box4 run",
             "SELECT chunk_seq, length(chunk_data) ...",
             " chunk_seq | bytes",
             "         0 |  1996",
             "         5 |  1996",
             "         6 |   824",
             "(7 rows)",
             " lp | lp_len",
             "  2 |     46")},
         "beats": [
             {"say": "So TOAST moved the hex digits to a separate table: the yard next to the level.",
              "voice": "So toast moved the hex digits to a separate table: the yard next to the level.",
              "mark": ["yard"], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}},
              "notes": [["top", "the yard: the TOAST table", "sand"]]},
             {"say": "The yard keeps seven chunks: 6 of 1,996 bytes, and one of 824. That is 12,800 bytes.",
              "voice": "The yard keeps seven chunks: six of one thousand nine hundred ninety-six bytes, and one of eight hundred twenty-four. That is twelve thousand eight hundred bytes.",
              "mark": ["yard"], "line": [0, 1, 2, 3, 4, 5], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}}},
             {"say": "The row on the page keeps a pointer of 18 bytes, and it shrinks to 46 bytes.",
              "voice": "The row on the page keeps a pointer of eighteen bytes, and it shrinks to forty-six bytes.",
              "mark": ["level"], "line": [6, 7], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}},
              "notes": [["top", "the row: 46 bytes", "mint"]]},
             {"say": "One value can be up to 1 GB. The lab page is stricter: it refuses a record over a quarter of its 4 KB.",
              "voice": "One value can be up to one gigabyte. The lab page is stricter: it refuses a record over a quarter of its four kilobytes.",
              "mark": ["yard"], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}}},
             {"say": "`SELECT id` does not read the chunks, and `SELECT *` does. A list of named columns can skip them.",
              "voice": "Select I D does not read the chunks, and select star does. A list of named columns can skip them.",
              "mark": ["yard"], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}},
              "notes": [["top", "SELECT * reads each chunk", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "10 tests fail, then pass", "Docker only for psql"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box2 stub xml sol",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "SELECT lp, lp_off, lp_flags, lp_len, t_hoff",
             "FROM heap_page_items(get_raw_page('ledger', 0))",
             "./gradlew :internals:test --tests 'sfz.store.l02.*'",
             "10 tests completed, 10 failed",
             "labs/internals/src/main/kotlin/sfz/store/l02/SlottedPage.kt",
             "./gradlew :internals:solutionTest --tests 'sfz.store.l02.*'",
             "... insert compacts by itself when the holes make room()",
             "tests=\"10\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "BUILD SUCCESSFUL in 1s",
             "docker compose -f env/postgres.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L.",
              "line": [0, 1, 2]},
             {"say": "Run the boxes of the lesson. The extension pageinspect shows the slots of page 0 of `ledger`.",
              "voice": "Run the boxes of the lesson. The extension page inspect shows the slots of page zero of ledger.",
              "line": [3, 4]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all ten tests failed at first.",
              "line": [5, 6]},
             {"say": "Write `freeSpace`, `get`, `insert`, `delete` and `compact` in `SlottedPage.kt`.",
              "voice": "Write free space, get, insert, delete and compact, in slotted page dot K T.",
              "line": [7]},
             {"say": "With the reference answer, all 10 tests passed. When you finish, stop PostgreSQL and remove its data.",
              "voice": "With the reference answer, all ten tests passed. When you finish, stop Postgres and remove its data.",
              "line": [8, 9, 10, 11, 12]},
         ]},
        {"part": 3, "title": "Leo's ticket still finds his car",
         "chips": ["A heap: rows in no order", "An index points at the ctid", "The file does not shrink"],
         "show": T, "set": {"level": {"board": B4N, "cars": CARSN}}, "links": OFF,
         "code": {"title": "psql, on your tables", "lines": cut("box1 box3",
             "SELECT ctid, * FROM ledger",
             "  WHERE id IN (1, 2, 157, 158);",
             "SELECT pg_relation_size('ledger') AS bytes;")},
         "beats": [
             {"say": "In the evening, Leo comes back. Cars left and Mia moved cars, and line 4 still finds his car.",
              "voice": "In the evening, Leo comes back. Cars left and Mia moved cars, and line four still finds his car.",
              "mark": ["leo"], "move": [[LV, "req", 0], [LV, "back", 1200, "back"]], "line": [0, 1],
              "notes": [["right", "the ticket still works", "mint"]]},
             {"say": "The board, the slot array, gives that promise. The bytes of a row can move, and its slot number stays.",
              "mark": ["level"]},
             {"say": "But a level keeps its cars in no order. A search for one payment by its id reads each page, until an index points at the address.",
              "mark": ["ticket"], "notes": [["top", "which index finds the row?", "sand"]]},
             {"say": "In your code, look for the size of each row. 24 bytes of header and 4 bytes of line pointer come first.",
              "voice": "In your code, look for the size of each row. Twenty-four bytes of header and four bytes of line pointer come first.",
              "mark": ["level"]},
             {"say": "Look also for a wide JSON column behind `SELECT *`. And a table that does not shrink after a big DELETE is normal: VACUUM keeps the space.",
              "voice": "Look also for a wide J S O N column behind select star. And a table that does not shrink after a big delete is normal: vacuum keeps the space.",
              "mark": ["level"], "line": [2]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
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
                if w.lower() not in {"morning", "evening", "nothing", "thing", "padding"}:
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
    out = ROOT / "content/story/store-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
