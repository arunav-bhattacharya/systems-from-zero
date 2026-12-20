"""The stage of lesson batch-11: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch11.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the payments table of your team at month end, kept as a deploy folder: `releases/` with one folder for
   each release, and the link `current`.
2. The people: Anna loads the new payments (writer A), Nina changes the table at the same time (writer B), and Ben runs
   the month-end report.
3. The stake: Ben's report counts 3,000 payments while Anna copies 8 files of 1,000 into the live folder. No write ever
   had 3,000 rows, and nobody gets an error.
4. The search: one release from near: the link names one number, and four levels of files lead to the data.
5. The first fix: a plain deploy script that writes a release and moves the link. It moves the link with no check, so
   two deploys can both move it.
6. The turn: the move is a compare-and-swap. Nina's swap fails ("Version 3 already exists"), and she builds her change
   again on the new version. The link lives where a swap is safe: a catalog. The limit: a Hadoop catalog on S3 or on
   a laptop is not safe, and old releases go when an expire job runs.
7. The return: the next month end, Ben counts only whole commits and keeps the snapshot id of each report. In your
   code: where does the pointer of your tables live?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the deploy folder with `releases/` and
the link `current` is the analogy of the lesson text (a scene of backend work). A release folder is a snapshot, and
`current` is the pointer. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The release rack is on the centre line, with the catalog
behind it. Anna (front left, link along u = -4) and Nina (front right, link along v = 4) are a mirror pair. Ben and
his report card stand at the front as a mirror pair. The catalog (back left, from step 4) and the schema card (back
right, step 6) are a mirror pair.
"""

A_R, N_R = "ar", "nr"     # Anna to the rack, Nina to the rack


def B(say, voice=None, **kw):
    b = {"say": say}
    if voice:
        b["voice"] = voice
    b.update(kw)
    return b


R2 = [["r1"], ["r2"]]
R3 = [["r1"], ["r2"], ["r3"]]
R4 = [["r1"], ["r2"], ["r3"], ["r4"]]
ALL = ["rack", "anna", "nina", "ben", "tally", "cat", "schema"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor with a low rack of release folders in the middle and a green tag current over one folder. "
           "Anna stands at the front left and Nina at the front right, each with a line to the rack. Ben and his report "
           "card stand at the front. A catalog database stands at the back left, and a schema card at the back right.",
    "legend": [["a data file that a write adds", "write"], ["a swap of the pointer", "msg"],
               ["a swap that the check refuses", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -240, 340, 476]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -218]},
        "left": {"wide": [-225, 20], "phone": [0, 174]},
        "right": {"wide": [225, 20], "phone": [0, 202]},
    },
    "things": {
        "rack": {"kind": "ReleaseRack", "at": [-4, 4], "phone": [-8, 8], "name": "releases/",
                 "opts": {"folders": R3, "cur": 2}},
        "cat": {"kind": "Cylinder", "at": [-14, 1], "phone": [-14, 6], "name": "catalog", "tag": "over"},
        "anna": {"kind": "Person", "at": [-4, -7], "phone": [-8, -2], "name": "Anna",
                 "opts": {"role": "engineer", "shirt": "blue", "face": "right", "hold": "laptop"}},
        "nina": {"kind": "Person", "at": [7, 4], "phone": [2, 8], "name": "Nina",
                 "opts": {"role": "engineer", "shirt": "green", "face": "left", "hold": "laptop"}},
        "ben": {"kind": "Person", "at": [1, -7], "phone": [-1, -5], "name": "Ben",
                "opts": {"role": "person", "shirt": "violet", "face": "right", "hold": "none"}},
        "tally": {"kind": "NoteCard", "at": [7, -1], "phone": [5, 1], "name": "Ben's report",
                  "opts": {"title": "report", "rows": ["rows:", "0"]}},
        "schema": {"kind": "NoteCard", "at": [-1, 14], "phone": [-6, 14], "name": "schema", "tag": "over",
                   "opts": {"title": "schema", "rows": ["field id 4", "old: cents", "new: minor"]}},
    },
    "links": {
        A_R: ["anna", "rack", {"heads": "end"}],
        N_R: ["nina", "rack", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: the live folder, and a count that belongs to no write
            "part": 0,
            "title": "A report counts half a write",
            "chips": ["A folder read by listing its files", "8 files of 1,000 land one by one",
                      "A count of 3,000 belongs to no write"],
            "show": ALL,
            "set": {"rack": {"folders": [["pay", "half"]], "cur": None}, "tally": {"rows": ["rows:", "0"], "mark": None}},
            "beats": [
                B("At month end, Anna loads 8 files of 1,000 payments into the table folder, one by one.",
                  "At month end, Anna loads eight files of one thousand payments into the table folder, one by one.",
                  mark=["anna"], move=[[A_R, "write", 0], [A_R, "write", 900], [A_R, "write", 1800]],
                  notes=[["top", "the old way: one live folder", "sand"]]),
                B("Midway, Ben runs the report, and his count says 3,000. No write had that many rows.",
                  "Midway, Ben runs the report, and his count says three thousand. No write had that many rows.",
                  mark=["tally"], set={"tally": {"rows": ["rows:", "3,000"], "mark": "bad"}},
                  notes=[["right", "3,000: a count of no write", "danger"]]),
                B("In the code, this folder is a Hive table, and each file counts as it lands.",
                  mark=["rack"]),
                B("So Anna loads the way a deploy does: a full release folder, then one move of the link `current`.",
                  "So Anna loads the way a deploy does: a full release folder, then one move of the link current.",
                  mark=["rack"], set={"rack": {"folders": R3, "cur": 2}, "tally": {"rows": ["rows:", "24,000"], "mark": "ok"}},
                  move=[[A_R, "write", 0], [A_R, "msg", 1200]],
                  notes=[["top", "a release folder, then one move of current", "mint"],
                         ["right", "only whole commits, 8,000 each", "mint"]]),
                B("Now Ben sees only 0, 8,000, 16,000 and 24,000. But what is inside one release?",
                  "Now Ben sees only zero, eight thousand, sixteen thousand and twenty-four thousand. But what is inside one release?",
                  mark=["tally"]),
            ],
        },
        {   # chapter 2, part 1: four levels of files, and the reuse of old manifests
            "part": 1,
            "title": "A new release reuses old manifests",
            "chips": ["`version-hint.text`, then `v4.metadata.json`", "3 manifests, each with `added_files 3`",
                      "A file copied in by hand is in no snapshot"],
            "show": ALL,
            "set": {"rack": {"folders": R3, "cur": 2}, "tally": {"rows": ["rows:", "24,000"], "mark": None}},
            "beats": [
                B("The link holds one number, 4, and it names the file `v4.metadata.json`.",
                  "The link holds one number, four, and it names the file V four dot metadata.",
                  mark=["rack"],
                  notes=[["top", "version-hint.text holds 4", "plain"]]),
                B("In the code, that file lists the snapshots. Each snapshot leads down through manifests to its Parquet files.",
                  mark=["rack"],
                  notes=[["left", "pointer, metadata, manifests", "plain"]]),
                B("The third append wrote 1 new manifest and named the 2 old ones again.",
                  "The third append wrote one new manifest and named the two old ones again.",
                  mark=["rack"], set={"rack": {"folders": [["r1"], ["r2"], ["r3", "new"]], "cur": 2}},
                  notes=[["top", "1 new manifest, 2 named again", "mint"]]),
                B("One manifest gives `amount_cents` from 149 to 250,067. Ben wants more, so he skips its 3 files.",
                  "One manifest gives amounts from one hundred forty-nine to two hundred fifty thousand sixty-seven. Ben wants more, so he skips its three files.",
                  mark=["ben"],
                  notes=[["right", "149 to 250,067: 3 files skipped", "plain"]]),
                B("A reader never lists the folder. So what if Anna and Nina change the table at once?",
                  mark=["nina"]),
            ],
        },
        {   # chapter 3, part 2: the race, and the compare-and-swap
            "part": 2,
            "title": "The second swap fails, then retries",
            "chips": ["`commit(base, new)`, then `updateProperties().commit()`", "A and B both start from `v2`",
                      "B's old base fails with `CommitFailedException`"],
            "callout": ["insight", "Rule", "Swap the pointer only if it still names the version that you read."],
            "show": ALL,
            "set": {"rack": {"folders": R2, "cur": 1}, "tally": {"rows": ["rows:", "24,000"]}},
            "beats": [
                B("Anna and Nina both start from release 2. A deploy script moves the link with no check.",
                  "Anna and Nina both start from release two. A deploy script moves the link with no check.",
                  mark=["anna", "nina"],
                  notes=[["top", "two writers, one base: v2", "plain"]]),
                B("Iceberg checks first. Anna's swap moves the pointer to `v3`, because it still named `v2`.",
                  "Iceberg checks first. Anna's swap moves the pointer to V three, because it still named V two.",
                  mark=["anna"], set={"rack": {"folders": R3, "cur": 2}},
                  move=[[A_R, "write", 0], [A_R, "msg", 1100]],
                  notes=[["left", "A: v2 to v3", "mint"]]),
                B("Then Nina tries with her old base. The swap fails: version 3 already exists.",
                  "Then Nina tries with her old base. The swap fails: version three already exists.",
                  mark=["nina"], set={"rack": {"bad": True}}, move=[[N_R, "kill", 0]],
                  notes=[["right", "Version 3 already exists", "danger"]]),
                B("Nina did not wait for a lock. She loads `v3`, applies her change again, and ends at `v4`.",
                  "Nina did not wait for a lock. She loads V three, applies her change again, and ends at V four.",
                  mark=["nina"], set={"rack": {"folders": R4, "cur": 3, "bad": False}}, move=[[N_R, "msg", 0]],
                  notes=[["right", "B: retry on v3, ends at v4", "mint"]]),
                B("In the code, this is a compare-and-swap, and a retry writes only small top files. Where must the pointer live?",
                  mark=["rack"],
                  notes=[["top", "optimistic: no lock, a check at the end", "sand"]]),
            ],
        },
        {   # chapter 4, part 3: where the pointer lives
            "part": 3,
            "title": "A catalog keeps the pointer safe",
            "chips": ["A Hadoop catalog, or a metastore table", "Swap V for V+1 only if V is current",
                      "A rename on S3 or a laptop is unsafe"],
            "show": ALL,
            "set": {"rack": {"folders": R3, "cur": 2}, "tally": {"rows": ["rows:", "24,000"]}},
            "beats": [
                B("In the lab, the highest file name is the pointer, so `v3.metadata.json` is current.",
                  "In the lab, the highest file name is the pointer, so V three is current.",
                  mark=["rack"],
                  notes=[["top", "Hadoop catalog: the highest vN wins", "plain"]]),
                B("A commit renames a file to the next version, and the rename must fail if that file exists.",
                  mark=["rack"]),
                B("On object stores and local disks, that is unsafe, so the spec deprecates it.",
                  mark=["rack"],
                  notes=[["top", "deprecated: unsafe on S3 and a laptop", "danger"]]),
                B("The team moves the pointer into a catalog. It swaps V for V+1 only if V is current.",
                  "The team moves the pointer into a catalog. It swaps V for V plus one only if V is current.",
                  mark=["cat"],
                  notes=[["top", "catalog: check-and-put on one row", "mint"]]),
                B("In 2024, S3 added conditional writes: `If-None-Match` and `If-Match`. Then Ben asks why a report changed.",
                  "In twenty twenty-four, S three added conditional writes: if none match, and if match. Then Ben asks why a report changed.",
                  mark=["ben"]),
            ],
        },
        {   # chapter 5, part 4: time travel
            "part": 4,
            "title": "An old release still answers",
            "chips": ["`VERSION AS OF <snapshot id>`", "Now 2,000 rows, the first snapshot 1,000",
                      "An expire job ends the window"],
            "show": ALL,
            "set": {"rack": {"folders": R3, "cur": 2}, "tally": {"rows": ["rows:", "2,000"]}},
            "beats": [
                B("The ledger got 1,000 payments, then two appends of 500. Today Ben counts 2,000.",
                  "The ledger got one thousand payments, then two appends of five hundred. Today Ben counts two thousand.",
                  mark=["tally"],
                  notes=[["right", "now: 2,000 rows", "plain"]]),
                B("With `VERSION AS OF` the first snapshot, he reads 1,000 again. Each snapshot still lists its own files.",
                  "With version as of the first snapshot, he reads one thousand again. Each snapshot still lists its own files.",
                  mark=["rack"], set={"tally": {"rows": ["rows:", "1,000"]}},
                  notes=[["right", "first snapshot: 1,000 rows", "mint"]]),
                B("In the code, that is time travel. A query on one snapshot reads it to the end, also when Anna commits.",
                  mark=["anna"], move=[[A_R, "write", 0], [A_R, "msg", 1000]]),
                B("So Ben keeps the snapshot id of each report, to run it again on the same data.",
                  mark=["ben"],
                  notes=[["top", "keep the snapshot id of each report", "mint"]]),
                B("An expire job deletes old snapshots and ends the window. Then finance wants a column renamed.",
                  mark=["rack"], set={"rack": {"folders": [["r1", "old"], ["r2"], ["r3"]], "cur": 2}},
                  notes=[["top", "an expire job removes r1", "danger"]]),
            ],
        },
        {   # chapter 6, part 5: rename and repartition, and back to month end
            "part": 5,
            "title": "A rename moves no data file",
            "chips": ["`ALTER TABLE`, `ADD PARTITION FIELD`", "Field id 4; 0 data files change",
                      "An engine that cannot read v3"],
            "show": ALL,
            "set": {"rack": {"folders": R3, "cur": 2}, "tally": {"rows": ["rows:", "1,000"]}},
            "beats": [
                B("Finance wants `amount_cents` renamed to `amount_minor`. Each Parquet file stores that column with field id 4.",
                  "Finance wants amount cents renamed to amount minor. Each Parquet file stores that column with field id four.",
                  mark=["schema"],
                  notes=[["top", "a column is a number: field id 4", "plain"]]),
                B("Anna renames it, adds a column and drops one. The count of changed data files is 0.",
                  "Anna renames it, adds a column and drops one. The count of changed data files is zero.",
                  mark=["anna"], set={"rack": {"folders": R4, "cur": 3}}, move=[[A_R, "msg", 0]],
                  notes=[["left", "0 data files changed", "mint"]]),
                B("In the code, the partition is a transform too. A filter on one day plans 1 of 3 data files.",
                  "In the code, the partition is a transform too. A filter on one day plans one of three data files.",
                  mark=["rack"]),
                B("Next month end, Ben counts only whole commits. Where does the pointer of your tables live?",
                  mark=["tally"], set={"tally": {"rows": ["rows:", "24,000"]}},
                  notes=[["top", "where does your pointer live?", "mint"]]),
            ],
        },
    ],
}


# The catalog and the schema card stand in the scene from the start, faint until the story comes to them (the
# catalog in beat 4 of step 4, the schema in step 6). So the scene keeps one size in each step.
for _i, _st in enumerate(STAGE["steps"]):
    for _k, _b in enumerate(_st["beats"]):
        _d = [t for t, faint in (("cat", _i < 3 or (_i == 3 and _k < 3)), ("schema", _i < 5)) if faint]
        if _d:
            _b["dim"] = _b.get("dim", []) + _d
