"""The stage of lesson batch-14: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch14.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop, with a whiteboard that counts the chargebacks of each card. The receipts stay in a
   shoebox, and the board is written from them.
2. The people: Nina, the manager (the nightly jobs), Omar, who builds the training data of a fraud model, and Ben at
   the till (the live app that approves payments).
3. The stake: a fraud rule trained on today's board catches 98% of the fraud on old data and 62% live. Later, the till
   reads a board that is half old and half new.
4. The search: one fraud label from near: the fraud of 10 October, its chargeback on 12 October, and the board that
   says 1 from 13 October.
5. The first fix: a nightly photo of the board, joined by the date that the photo is about. A photo of midnight that is
   printed at 02:00 still leaks into a payment at 01:00.
6. The turn: a photo counts only when it is about a moment at or before the label and was in the album then, within a
   TTL. For the till, Nina builds the whole night aside and moves one pointer, `current`, in one step. The limits: each
   version is a full copy, and a join on one time alone leaks again.
7. The return: the next morning, the till reads one whole night, and Omar trains on honest photos. In your code: is
   there a join to a table of current values, or a job that writes a live table row by row?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the whiteboard, the midnight photo and
the album are the analogy of the lesson text, and the shoebox of receipts is the course picture for raw rows. The
switch of the store is the deploy folder with its link `current`, the picture of the lesson on Iceberg, as the
lesson text says. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The whiteboard is on the centre line. The shoebox (front
left, link along u = -5) and the camera (right, link along v = 5) are a mirror pair. The album is in front of the
camera (link along u = 6), and Omar reads it (link along v = -5). The store rack (back left) and the till (back
right) are a mirror pair; each is faint until the story comes to it.
"""

S_B, B_C, C_A, A_O = "sb", "bc", "ca", "ao"     # shoebox to board, board to camera, camera to album, album to Omar


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["board", "box", "camera", "album", "omar", "nina", "rack", "till"]
V3 = [["v1"], ["v2", "half"], ["v3"]]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. A whiteboard with the chargebacks of each card stands in the middle. A shoebox of "
           "receipts at the front left has a line to the board. The board has a line to an old camera on the "
           "right. The camera has a line to a photo album, and Omar reads the album. A "
           "rack of store folders with the tag current stands at the back left, and Ben's till at the back right.",
    "legend": [["receipts written onto the board", "write"], ["the nightly photo", "msg"],
               ["a read for the training data", "req"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -268, 340, 504]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -246]},
        "left": {"wide": [-225, 20], "phone": [0, 174]},
        "right": {"wide": [225, 20], "phone": [0, 202]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [-5, 5], "phone": [-8, 9], "name": "chargeback board", "tag": "over",
                  "opts": {"rows": ["c1: 0", "c2: 0", "c3: 1"]}},
        "box": {"kind": "Shoebox", "at": [-5, -6], "phone": [-8, 0], "name": "receipts", "opts": {"fill": 3}},
        "camera": {"kind": "OldCamera", "at": [6, 5], "phone": [0, 9], "name": "camera"},
        "album": {"kind": "PhotoAlbum", "at": [6, -5], "phone": [0, -7], "name": "album",
                  "opts": {"pages": ["1 Nov", "2 Nov", ""]}},
        "omar": {"kind": "Person", "at": [0, -5], "phone": [5, -7], "name": "Omar",
                 "opts": {"role": "engineer", "shirt": "green", "face": "right", "hold": "laptop"}},
        "nina": {"kind": "Person", "at": [1, -11], "phone": [6, 0], "name": "Nina",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none"}},
        "rack": {"kind": "ReleaseRack", "at": [-15, -1], "phone": [-15, 8], "name": "store", "tag": "over",
                 "opts": {"folders": [["v1"]], "cur": 0}},
        "till": {"kind": "ServiceDesk", "at": [1, 15], "phone": [-8, 15], "name": "Ben, till", "tag": "over",
                 "opts": {"sign": "till", "face": "left"}},
    },
    "links": {
        S_B: ["box", "board", {"heads": "end"}],
        B_C: ["board", "camera", {"heads": "end"}],
        C_A: ["camera", "album", {"heads": "end"}],
        A_O: ["album", "omar", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: ETL, ELT and dbt
            "part": 0,
            "title": "Keep the receipts, shape them later",
            "chips": ["dbt models: one `SELECT` each, linked by `ref()`", "ELT loads raw data, then SQL shapes it",
                      "ETL drops a field that a new question needs"],
            "show": ALL,
            "set": {"board": {"rows": ["c1: 0", "c2: 0", "c3: 1"], "torn": False}, "box": {"fill": 3}},
            "beats": [
                B("Your coffee shop keeps a whiteboard of chargebacks for each card. Omar wants it for a fraud model.",
                  mark=["board"],
                  notes=[["top", "the board: a chargeback count per card", "sand"]]),
                B("The old plan summed the receipts elsewhere and threw them away. In the code, that is ETL.",
                  "The old plan summed the receipts elsewhere and threw them away. In the code, that is E T L.",
                  mark=["box"], set={"box": {"fill": 0}},
                  notes=[["left", "ETL: the raw data is gone", "danger"]]),
                B("In one survey, 86% of analysts used out-of-date data.",
                  "In one survey, eighty-six percent of analysts used out of date data.",
                  mark=["omar"]),
                B("So the shop keeps each receipt and writes the board later: ELT. Then dbt runs each step as one `SELECT`.",
                  "So the shop keeps each receipt and writes the board later: E L T. Then D B T runs each step as one select.",
                  mark=["box"], set={"box": {"fill": 3}}, move=[[S_B, "write", 0], [S_B, "write", 800]],
                  notes=[["left", "ELT: raw first, SQL later", "mint"]]),
                B("Omar's fraud rule looks excellent on old data, and worse live.",
                  mark=["omar"],
                  notes=[["top", "excellent on old data, worse live", "danger"]]),
            ],
        },
        {   # chapter 2, part 1: the newest row leaks the future
            "part": 1,
            "title": "Today's board leaks the future",
            "chips": ["A join to the newest feature row", "All 150,000 labels get a later value",
                      "Recall 98% on old data, 62% live"],
            "show": ALL,
            "set": {"board": {"rows": ["c1: 1", "c2: 0", "c3: 1"], "torn": False}, "box": {"fill": 3}},
            "beats": [
                B("Take a fraud on 10 October. From 13 October, after its chargeback, the board says 1.",
                  "Take a fraud on the tenth of October. From the thirteenth, after its chargeback, the board says one.",
                  mark=["board"],
                  notes=[["top", "fraud 10 Oct, chargeback 12 Oct", "plain"]]),
                B("Omar joins each label to today's board, so fraud seems to come with a chargeback on file.",
                  mark=["omar"]),
                B("That is label leakage. In the code, all 150,000 labels got a later value.",
                  "That is label leakage. In the code, all one hundred fifty thousand labels got a later value.",
                  mark=["board"],
                  notes=[["left", "150,000 later values", "danger"]]),
                B("On that data, the rule caught 98% of the fraud. Honest data gave 62%, as live.",
                  "On that data, the rule caught ninety-eight percent of the fraud. Honest data gave sixty-two percent, as live.",
                  mark=["omar"],
                  notes=[["right", "honest data: 62%, as live", "mint"]]),
                B("So Nina photographs the board each midnight, and the album keeps the photos. Which photo counts?",
                  mark=["camera"], move=[[B_C, "msg", 0], [C_A, "msg", 1100]]),
            ],
        },
        {   # chapter 3, part 2: two times on each feature row
            "part": 2,
            "title": "A photo counts once it is in the album",
            "chips": ["`asOf`, `computedAt` and a TTL", "A payment at 01:00 on 2 Nov gets 0",
                      "An `ASOF JOIN` on `asOf` alone leaks"],
            "callout": ["insight", "Rule", "Take the newest row with both times at or before the label."],
            "show": ALL,
            "set": {"board": {"rows": ["c1: 1", "c2: 0", "c3: 1"], "torn": False}, "box": {"fill": 3},
                    "album": {"pages": ["1 Nov", "", ""]}},
            "beats": [
                B("The photo of 2 November is about midnight and reaches the album at 02:00: `asOf` and `computedAt`.",
                  "The photo of November second is about midnight and reaches the album at two: as of, and computed at.",
                  mark=["camera"], move=[[B_C, "msg", 0]],
                  notes=[["top", "asOf 00:00, computedAt 02:00", "plain"]]),
                B("A payment at 01:00 that night gets the older photo, with 0. The new one was not printed yet.",
                  "A payment at one that night gets the older photo, with zero. The new one was not printed yet.",
                  mark=["album"], move=[[A_O, "req", 0]],
                  notes=[["right", "01:00 on 2 Nov: value 0", "mint"]]),
                B("A reprint reaches the album on 6 November, with 2. A label at 03:00 that day gets it.",
                  "A reprint reaches the album on the sixth of November, with two. A label at three that day gets it.",
                  mark=["album"], set={"album": {"pages": ["1 Nov", "2 Nov", "2 Nov"]}}, move=[[C_A, "msg", 0]]),
                B("In the code, a join on `asOf` alone gave that payment the value 1.",
                  "In the code, a join on as of alone gave that payment the value one.",
                  mark=["omar"],
                  notes=[["right", "ASOF JOIN on asOf alone: 1", "danger"]]),
                B("So check both times and a TTL. Then the till needs new scores.",
                  "So check both times and a time to live. Then the till needs new scores.",
                  mark=["till"],
                  notes=[["top", "both times, and a TTL", "mint"]]),
            ],
        },
        {   # chapter 4, part 3: build the store, then switch
            "part": 3,
            "title": "Rewrite line by line, and the till mixes",
            "chips": ["An `UPDATE` per row, or a bulk load", "One read: 576 new and 424 old scores",
                      "A job that dies halfway leaves half a table"],
            "show": ALL,
            "set": {"board": {"rows": ["c1: 1", "c2: 0", "c3: 1"], "torn": False}, "box": {"fill": 3},
                    "album": {"pages": ["1 Nov", "2 Nov", "2 Nov"]}, "rack": {"folders": [["v1"]], "cur": 0}},
            "beats": [
                B("Tonight's job scores 1,000,000 shops, and Ben's till needs the scores by morning.",
                  "Tonight's job scores one million shops, and Ben's till needs the scores by morning.",
                  mark=["till"],
                  notes=[["top", "1,000,000 new scores by morning", "plain"]]),
                B("The plain plan rewrites the scores in place, one line at a time, while Ben reads them.",
                  mark=["nina"], set={"board": {"torn": True}}),
                B("In the demo, one read saw 576 new and 424 old scores.",
                  "In the demo, one read saw five hundred seventy-six new and four hundred twenty-four old scores.",
                  mark=["till"],
                  notes=[["right", "576 new, 424 old in one read", "danger"]]),
                B("So Nina writes the whole night aside first: a sorted file that no reader sees.",
                  mark=["rack"], set={"board": {"torn": False}, "rack": {"folders": [["v1"], ["v2", "new"]], "cur": 0}}),
                B("In the code, that is a bulk load. The switch took 594 to 895 microseconds, and each reader saw one night.",
                  "In the code, that is a bulk load. The switch took five hundred ninety-four to eight hundred ninety-five microseconds, and each reader saw one night.",
                  mark=["rack"], set={"rack": {"folders": [["v1"], ["v2"]], "cur": 1}},
                  notes=[["top", "switch: 594 to 895 microseconds", "mint"]]),
            ],
        },
        {   # chapter 5, part 4: publish with one rename of CURRENT; back to the shop
            "part": 4,
            "title": "One move of current publishes a night",
            "chips": ["`Files.move(tmp, CURRENT, ATOMIC_MOVE)`", "Night 3 sets each score to 0",
                      "Each version is a full copy"],
            "show": ALL,
            "set": {"board": {"rows": ["c1: 1", "c2: 0", "c3: 1"], "torn": False}, "box": {"fill": 3},
                    "album": {"pages": ["1 Nov", "2 Nov", "2 Nov"]}, "rack": {"folders": [["v1"]], "cur": 0}},
            "beats": [
                B("This switch is the deploy folder of the lesson on Iceberg. Each night writes a folder, and the link `current` names one.",
                  "This switch is the deploy folder of the lesson on Iceberg. Each night writes a folder, and the link current names one.",
                  mark=["rack"],
                  notes=[["top", "write CURRENT.tmp, then rename it", "sand"]]),
                B("Night 1 publishes v1: merchant 42 scores 17. Night 2 dies after 400 of 1,000 lines.",
                  "Night one publishes V one: merchant forty-two scores seventeen. Night two dies after four hundred of one thousand lines.",
                  mark=["rack"], set={"rack": {"folders": [["v1"], ["v2", "half"]], "cur": 0}},
                  notes=[["left", "night 2: no link names it", "plain"]]),
                B("Nothing moved `current`, so Ben still reads 17. Night 3 publishes a bug: each score is 0.",
                  "Nothing moved current, so Ben still reads seventeen. Night three publishes a bug: each score is zero.",
                  mark=["till"], set={"rack": {"folders": V3, "cur": 2, "bad": True}},
                  notes=[["right", "v3: each score is 0", "danger"]]),
                B("A rollback moves `current` back to v1, and the score is 17 again.",
                  "A rollback moves current back to V one, and the score is seventeen again.",
                  mark=["rack"], set={"rack": {"folders": V3, "cur": 0, "bad": False}},
                  notes=[["right", "rollback: 17 again", "mint"]]),
                B("Next morning, the till reads one whole night. Does your code join to current values?",
                  mark=["board"],
                  notes=[["top", "a join to current values in your code?", "mint"]]),
            ],
        },
    ],
}

# The store rack and the till stand in the scene from the start, faint until the story comes to them (the till in beat
# 5 of step 3, the rack in step 4). So the scene keeps one size in each step.
for _i, _st in enumerate(STAGE["steps"]):
    for _k, _b in enumerate(_st["beats"]):
        _d = [t for t, faint in (("rack", _i < 3), ("till", _i < 2 or (_i == 2 and _k < 4))) if faint]
        if _d:
            _b["dim"] = _b.get("dim", []) + _d
