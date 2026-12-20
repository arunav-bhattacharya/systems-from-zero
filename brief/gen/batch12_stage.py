"""The stage of lesson batch-12: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch12.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop, with its printed price list on the counter. Each evening, 30 prices change (in the code: 30
   refunds for a table of 300,000 payments).
2. The people: Mia makes the changes (the writer), Leo runs the clean-up jobs and is a second writer, and Ivy is a
   customer who reads the list (the reader).
3. The stake: a full reprint for 30 changes copies 299,970 rows that did not change. Stapled sheets are cheap, but Ivy
   reads more paper on each visit, and nothing fails.
4. The search: one correction sheet from near: what does it name?
5. The first fix: staple sheets and schedule nothing. After twelve appends and three merges, 15 lists and 12 sheets
   wait for each read, and the drawer of old lists grows.
6. The turn: a clean reprint on a schedule (compaction), a clear drawer (expire snapshots, remove orphan files), and a
   catalog that swaps the list only if it is still the one that the writer read. The limits: expiry ends time travel,
   and a sheet costs each read until the reprint.
7. The return: the next evening, Mia staples one sheet for the 30 changes, and Leo reprints on a schedule. In your
   code: which write mode does the table use, and who runs its clean-up?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the printed price list with a stapled
correction sheet is the analogy of the lesson text (a scene from daily life). A list is a data file, a sheet is a
delete file, a reprint is copy-on-write or compaction, and the drawer holds old snapshots. The catalog is the same
database picture as in the stage of the lesson on Iceberg tables. Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The price list is on the centre line. Mia (front left,
link along u = -4) and Leo (front right, link along v = 4) are a mirror pair. Ivy and the printer stand at the front
as a mirror pair. The catalog (back left) and the drawer of old lists (back right) are a mirror pair; each is faint
until the story comes to it.
"""

M_L, L_L = "ml", "ll"     # Mia to the list, Leo to the list


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


ALL = ["list", "mia", "leo", "ivy", "printer", "cat", "drawer"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor with a printed price list on a stand in the middle. Mia stands at the front left and "
           "Leo at the front right, each with a line to the list. Ivy, a customer, and a printer stand at the front. A "
           "catalog database stands at the back left, and a cabinet of old lists at the back right.",
    "legend": [["a full reprint", "heavy"], ["a small correction sheet", "write"], ["a swap of the pointer", "msg"],
               ["a swap that the check refuses", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -240, 340, 476]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -218]},
        "left": {"wide": [-225, 20], "phone": [0, 174]},
        "right": {"wide": [225, 20], "phone": [0, 202]},
    },
    "things": {
        "list": {"kind": "PriceList", "at": [-4, 4], "phone": [-8, 8], "name": "price list",
                 "opts": {"title": "prices"}},
        "cat": {"kind": "Cylinder", "at": [-14, 1], "phone": [-14, 6], "name": "catalog", "tag": "over"},
        "drawer": {"kind": "Cabinet", "at": [-1, 14], "phone": [-6, 14], "name": "old lists", "tag": "over"},
        "mia": {"kind": "Person", "at": [-4, -7], "phone": [-8, -2], "name": "Mia",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none"}},
        "leo": {"kind": "Person", "at": [7, 4], "phone": [2, 8], "name": "Leo",
                "opts": {"role": "engineer", "shirt": "green", "face": "left", "hold": "laptop"}},
        "ivy": {"kind": "Person", "at": [2, -8], "phone": [-1, -5], "name": "Ivy",
                "opts": {"role": "customer", "shirt": "violet", "face": "right", "hold": "none"}},
        "printer": {"kind": "CopyMachine", "at": [8, -2], "phone": [5, 1], "name": "printer",
                    "opts": {"sheets": 0}},
    },
    "links": {
        M_L: ["mia", "list", {"heads": "end"}],
        L_L: ["leo", "list", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: reprint, or staple a sheet
            "part": 0,
            "title": "Reprint it all, or staple a sheet",
            "chips": ["`MERGE INTO` with copy-on-write or merge-on-read", "30 refunds: 3.1 MB, or 5.9 KB of deletes",
                      "The reader opens 6 data files and 3 delete files"],
            "show": ALL,
            "set": {"list": {"sheets": 0, "strike": [], "vector": False, "fresh": False}, "printer": {"sheets": 0}},
            "beats": [
                B("Each evening, 30 prices of your shop change. The printed list cannot change, so Mia needs new paper.",
                  "Each evening, thirty prices of your shop change. The printed list cannot change, so Mia needs new paper.",
                  mark=["list"],
                  notes=[["top", "a printed list is never edited", "sand"]]),
                B("She can print the full list again. In the code, that copy-on-write wrote 3.1 MB.",
                  "She can print the full list again. In the code, that copy-on-write wrote three point one megabytes.",
                  mark=["printer"], set={"printer": {"sheets": 3}, "list": {"fresh": True}},
                  move=[[M_L, "heavy", 0]],
                  notes=[["left", "copy-on-write: 3.1 MB", "plain"]]),
                B("That reprint copied 299,970 rows that did not change.",
                  "That reprint copied two hundred ninety-nine thousand nine hundred seventy rows that did not change.",
                  mark=["list"],
                  notes=[["left", "299,970 rows copied again", "danger"]]),
                B("Or she staples a correction sheet: merge-on-read. Its delete files took 5.9 KB.",
                  "Or she staples a correction sheet: merge on read. Its delete files took five point nine kilobytes.",
                  mark=["mia"], set={"list": {"sheets": 1, "fresh": False}, "printer": {"sheets": 0}},
                  move=[[M_L, "write", 0]],
                  notes=[["left", "merge-on-read: 5.9 KB of deletes", "mint"]]),
                B("Now Ivy, a customer, opens 6 data files and 3 delete files, not 3 files. What does a sheet say?",
                  "Now Ivy, a customer, opens six data files and three delete files, not three files. What does a sheet say?",
                  mark=["ivy"],
                  notes=[["right", "the reader pays: 6 + 3 files, not 3", "danger"]]),
            ],
        },
        {   # chapter 2, part 1: delete files and deletion vectors
            "part": 1,
            "title": "A sheet names the rows to skip",
            "chips": ["Position deletes, equality deletes, deletion vectors", "Positions 0, 1,000 and 2,000 in one file",
                      "Each engine must read v3 first"],
            "show": ALL,
            "set": {"list": {"sheets": 1, "strike": [], "vector": False, "fresh": False}, "printer": {"sheets": 0}},
            "beats": [
                B("Ivy reads one sheet. In the code, it is a position delete: rows 0, 1,000 and 2,000 of one file.",
                  "Ivy reads one sheet. In the code, it is a position delete: rows zero, one thousand and two thousand of one file.",
                  mark=["list"], set={"list": {"strike": [0, 2, 4]}},
                  notes=[["top", "a position delete: a file and a row", "plain"]]),
                B("An equality delete names a value, such as `payment_id = 1042`. Each reader compares rows with it.",
                  "An equality delete names a value, such as payment id one thousand forty-two. Each reader compares rows with it.",
                  mark=["ivy"],
                  notes=[["right", "equality delete: payment_id = 1042", "plain"]]),
                B("Format v3 gives each list one strip of boxes: a deletion vector, one bit for each row.",
                  "Format version three gives each list one strip of boxes: a deletion vector, one bit for each row.",
                  mark=["list"], set={"list": {"sheets": 0, "vector": True}},
                  notes=[["top", "a deletion vector: one bitmap per file", "mint"]]),
                B("A list has one vector at most. The v3 merge wrote 3 vectors in 1.4 KB.",
                  "A list has one vector at most. The version three merge wrote three vectors in one point four kilobytes.",
                  mark=["mia"], move=[[M_L, "write", 0]],
                  notes=[["left", "3 vectors in one Puffin file, 1.4 KB", "mint"]]),
                B("But Mia changes prices every few minutes, and sheets pile up.",
                  mark=["mia"], set={"list": {"sheets": 3, "vector": False}}, move=[[M_L, "write", 0], [M_L, "write", 900]]),
            ],
        },
        {   # chapter 3, part 2: compaction
            "part": 2,
            "title": "A clean reprint replaces 12 sheets",
            "chips": ["`rewrite_data_files`", "15 data files and 12 delete files become 1 file",
                      "It races with writers: leave out the hot partition"],
            "callout": ["insight", "Rule", "Compact, then expire, then remove orphans, on a schedule."],
            "show": ALL,
            "set": {"list": {"sheets": 12, "strike": [], "vector": False, "fresh": False}, "printer": {"sheets": 0}},
            "beats": [
                B("Twelve appends and three merges later, Mia has 15 lists and 12 sheets.",
                  "Twelve appends and three merges later, Mia has fifteen lists and twelve sheets.",
                  mark=["list"],
                  notes=[["top", "15 data files, 12 delete files", "danger"]]),
                B("Nothing fails, and each read gets slower. So Leo runs a clean reprint, `rewrite_data_files`: compaction.",
                  "Nothing fails, and each read gets slower. So Leo runs a clean reprint, rewrite data files: compaction.",
                  mark=["leo"], move=[[L_L, "heavy", 0]]),
                B("It rewrote 15 data files into 1 and removed the 12 delete files.",
                  "It rewrote fifteen data files into one and removed the twelve delete files.",
                  mark=["list"], set={"list": {"sheets": 0, "fresh": True}},
                  notes=[["top", "after: 1 file task, no delete file", "mint"]]),
                B("The counts stay the same: 59,940 captured and 60 refunded.",
                  "The counts stay the same: fifty-nine thousand nine hundred forty captured and sixty refunded.",
                  mark=["list"],
                  notes=[["right", "59,940 captured, 60 refunded", "plain"]]),
                B("In the code, compaction is a normal commit, so it can race with Mia. And the old lists still sit in the drawer.",
                  mark=["drawer"]),
            ],
        },
        {   # chapter 4, part 3: expire snapshots, remove orphans
            "part": 3,
            "title": "Old lists fill the drawer until expiry",
            "chips": ["`expire_snapshots`, `remove_orphan_files`", "`data/` goes from 18 Parquet files to 3",
                      "Time travel to an expired snapshot fails"],
            "show": ALL,
            "set": {"list": {"sheets": 0, "strike": [], "vector": False, "fresh": True}, "printer": {"sheets": 0},
                    "drawer": {"open": 2}},
            "beats": [
                B("The current list names 3 files, but the drawer holds 18. Old snapshots still list the other 15.",
                  "The current list names three files, but the drawer holds eighteen. Old snapshots still list the other fifteen.",
                  mark=["drawer"],
                  notes=[["right", "data/: 18 files, 3 in use", "danger"]]),
                B("Leo clears the drawer with `expire_snapshots`. It deletes 15 data files, 5 manifests and 5 manifest lists.",
                  "Leo clears the drawer with expire snapshots. It deletes fifteen data files, five manifests and five manifest lists.",
                  mark=["leo"], set={"drawer": {"open": None}},
                  notes=[["right", "data/: 18 files down to 3", "mint"]]),
                B("The price is history: in the code, time travel to the first snapshot now fails.",
                  mark=["drawer"],
                  notes=[["top", "Cannot find snapshot with ID", "danger"]]),
                B("A jammed print that no snapshot lists is an orphan file. `remove_orphan_files` deletes it after 3 days by default.",
                  "A jammed print that no snapshot lists is an orphan file. Remove orphan files deletes it after three days by default.",
                  mark=["printer"], set={"printer": {"sheets": 1}},
                  notes=[["top", "orphans: older than the cut-off", "plain"]]),
                B("So a print in progress stays. Then Mia and Leo both change the list at once.",
                  mark=["mia", "leo"], set={"printer": {"sheets": 0}}),
            ],
        },
        {   # chapter 5, part 4: the catalog holds the pointer
            "part": 4,
            "title": "The catalog swaps only the list you read",
            "chips": ["`UPDATE ... WHERE metadata_location = ?`", "A and B both start from `00002`",
                      "B fails with stale table metadata"],
            "show": ALL,
            "set": {"list": {"sheets": 0, "strike": [], "vector": False, "fresh": True}, "printer": {"sheets": 0}},
            "beats": [
                B("The catalog keeps one row per table: the current list. In the code, a commit is one SQL `UPDATE`.",
                  "The catalog keeps one row per table: the current list. In the code, a commit is one S Q L update.",
                  mark=["cat"],
                  notes=[["top", "one row per table: the pointer", "sand"]]),
                B("Its `WHERE` holds the old pointer, so a pointer that moved first matches no row.",
                  "Its where clause holds the old pointer, so a pointer that moved first matches no row.",
                  mark=["cat"]),
                B("Mia and Leo both start from `00002`. Mia moves the row to `00003`.",
                  "Mia and Leo both start from version two. Mia moves the row to version three.",
                  mark=["mia"], move=[[M_L, "msg", 0]],
                  notes=[["left", "Mia: 00002 to 00003", "mint"]]),
                B("Leo gets stale table metadata, and the row stays at `00003`.",
                  "Leo gets a stale metadata error, and the row stays at version three.",
                  mark=["leo"], move=[[L_L, "kill", 0]],
                  notes=[["right", "Leo: stale table metadata", "danger"]]),
                B("A REST catalog does the same over HTTP, and answers 409 on a failed requirement. Do other formats agree?",
                  "A rest catalog does the same over H T T P, and answers four hundred nine on a failed requirement. Do other formats agree?",
                  mark=["cat"],
                  notes=[["top", "REST: 409 when a requirement fails", "plain"]]),
            ],
        },
        {   # chapter 6, part 5: Delta Lake, Hudi and DuckLake; back to the evening
            "part": 5,
            "title": "Delta, Hudi and DuckLake make one trade",
            "chips": ["`_delta_log/`, Hudi table types, DuckLake rows", "Version 7 can exist only one time",
                      "Each DuckLake reader needs the database"],
            "show": ALL,
            "set": {"list": {"sheets": 0, "strike": [], "vector": False, "fresh": True}, "printer": {"sheets": 0}},
            "beats": [
                B("Other shops keep the same rule: print once, and commit in one step. Delta Lake writes a log of numbered commit files.",
                  mark=["list"],
                  notes=[["top", "_delta_log/: one file per version", "plain"]]),
                B("Version 7 can exist only one time, so one of two writers wins. Hudi names the two modes as table types.",
                  "Version seven can exist only one time, so one of two writers wins. Hudi names the two modes as table types.",
                  mark=["mia", "leo"]),
                B("In the code, DuckLake keeps the file lists as rows in a SQL database.",
                  "In the code, DuckLake keeps the file lists as rows in an S Q L database.",
                  mark=["cat"],
                  notes=[["top", "DuckLake: metadata as rows in a database", "plain"]]),
                B("The next evening, Mia staples one sheet for the 30 changes, and Leo reprints on a schedule.",
                  "The next evening, Mia staples one sheet for the thirty changes, and Leo reprints on a schedule.",
                  mark=["list"], set={"list": {"sheets": 1, "fresh": False}}, move=[[M_L, "write", 0]],
                  notes=[["top", "one sheet tonight, a reprint on schedule", "mint"]]),
                B("Which write mode does your table use, and who runs its clean-up?",
                  mark=["leo"],
                  notes=[["top", "who runs your compaction and expiry?", "mint"]]),
            ],
        },
    ],
}

# The catalog and the drawer of old lists stand in the scene from the start, faint until the story comes to them (the
# drawer in beat 5 of step 3, the catalog in step 5). So the scene keeps one size in each step.
for _i, _st in enumerate(STAGE["steps"]):
    for _k, _b in enumerate(_st["beats"]):
        _d = [t for t, faint in (("cat", _i < 4), ("drawer", _i < 2 or (_i == 2 and _k < 4))) if faint]
        if _d:
            _b["dim"] = _b.get("dim", []) + _d
