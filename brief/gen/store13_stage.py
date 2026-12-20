"""The stage of lesson store-13: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store13.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the wall of station lockers where the pinboard of the fraud team now lives. A card payment waits while
   Nina checks account A-3101.
2. The people: Nina, the fraud analyst who walks the lockers, and Leo, the keeper of the station (the Neo4j server).
3. The stake: each card payment waits for the walk of Nina. A slow walk, or a walk that finds lost lockers after a
   crash, holds up the payments.
4. The search: one walk, from near: locker 2 says open 28, then 26, 5 and 4. Five reads for four relationships, and
   the number of a locker times its width says where it is.
5. The first fix: test on the lab wall with the default memory. The 2 MB lab graph fits on the desk, so each walk
   looks fast. The real wall does not fit, and a read from the SSD is more than 100 times slower.
6. The turn: size the desk (the page cache) from the files, times 1.2. Leo writes each change first in his notebook
   (the transaction log), and the lockers catch up later. A dump keeps a copy while the station is closed, and three
   keepers who vote keep the payments going when one station fails.
7. The return: the next morning Nina walks A-3101 again, locker 2, 28, 26, 5 and 4, all from the desk. In your
   code: is your page cache sized from your files?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the wall of lockers with a note that
names the next locker, as the note brief/retrofit/store-13.md names it (the picture of the video graph-records). A
locker is a record, its number is the id, the note is a pointer. The desk with places is the buffer pool of the
lesson "The buffer pool" (the page cache), and Leo's notebook is the "notebook of the database", the course picture
for the log. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The desk is in the middle, on the centre line, and the
notebook is on the centre line at the back. The node lockers (left, link along v = 0) and the relationship lockers
(right, link along u = 0) are a mirror pair. Leo stands next to the notebook on the left (link along u = -10). Nina (link along u = 0) and the dump
box (link along v = 0, in step 4) or the ballot box of the keepers (step 5) are a mirror pair in front of the desk.
"""

DN, DR, ND, LL, PL, VD = "dn", "dr", "nd", "ll", "pl", "vd"   # desk-nodes, desk-relationships, Nina-desk, Leo-notebook, box-desk, vote-desk

ALL = ["log", "nodes", "rels", "leo", "desk", "nina"]
NODES = ["0", "1", "2", "3"]
RELS = ["4", "5", "26", "28"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric station hall. A desk with places for open books stands in the middle. Narrow numbered "
           "lockers stand at the back on the left, and wider ones on the right. An open notebook lies at the back in the middle, with Leo, the keeper, next to it. Nina stands in "
           "front of the desk.",
    "legend": [["a read of one locker", "back"], ["a change that Leo writes", "write"], ["a copy to another keeper", "msg"]],
    "view": {"wide": [-350, -226, 700, 420], "phone": [-170, -290, 340, 506]},
    "slots": {
        "top": {"wide": [0, -208], "phone": [0, -272]},
        "left": {"wide": [-215, 170], "phone": [0, 160]},
        "right": {"wide": [215, 170], "phone": [0, 190]},
    },
    "things": {
        "log": {"kind": "Ledger", "at": [-10, 10], "phone": [-14, 14], "name": "Leo's notebook", "tag": "over",
                "opts": {"rows": 3, "fresh": False}},
        "nodes": {"kind": "NumLockers", "at": [-14, 0], "phone": [-7, 0], "name": "Node lockers", "tag": "over",
                  "opts": {"nums": NODES}},
        "rels": {"kind": "WideLockers", "at": [0, 14], "phone": [0, 7], "name": "Relationship lockers", "tag": "over",
                 "opts": {"nums": RELS}},
        "leo": {"kind": "Person", "at": [-10, 7], "phone": [-14, 10], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "box": {"kind": "Parcel", "at": [9, 0], "phone": [7, 0], "name": "Dump", "opts": {"label": "dump", "tone": "sand"}},
        "desk": {"kind": "PlaceDesk", "at": [0, 0], "phone": [0, 0], "name": "Reading desk", "opts": {"places": 4, "books": 1}},
        "nina": {"kind": "Person", "at": [0, -6], "phone": [0, -5], "name": "Nina",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "vote": {"kind": "BallotBox", "at": [6, 0], "phone": [5, 0], "name": "Keepers' vote"},
    },
    "links": {
        DN: ["desk", "nodes", {"heads": "both"}],
        DR: ["desk", "rels", {"heads": "both"}],
        ND: ["nina", "desk", {"heads": "both"}],
        LL: ["leo", "log", {"heads": "end"}],
        PL: ["box", "desk", {"heads": "both"}],
        VD: ["vote", "desk", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: fixed-size records, a hop is arithmetic
            "part": 0,
            "title": "Locker 2 says open 28: no map needed",
            "chips": ["Record N starts at byte N times its size", "Node 2 at byte 30, relationship 28 at byte 952",
                      "A table pays a B+tree search for each hop"],
            "show": ALL,
            "set": {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}},
            "links": {PL: "hide", VD: "hide"},
            "beats": [
                {"say": "A card payment waits while Nina checks account A-3101. The fraud graph now lives in station lockers.",
                 "voice": "A card payment waits while Nina checks account A three one zero one. The fraud graph now lives in station lockers.",
                 "mark": ["nina"],
                 "notes": [["top", "a card payment waits for one walk", "danger"]]},
                {"say": "Each locker has one width and a number. A-3101 is node 2, in the narrow lockers.",
                 "voice": "Each locker has one width and a number. A three one zero one is node two, in the narrow lockers.",
                 "mark": ["nodes"], "set": {"nodes": {"hot": [2]}},
                 "move": [[DN, "back", 0, "back"]],
                 "notes": [["left", "node 2: 15 bytes, at byte 30", "sand"]]},
                {"say": "Its note says open 28. Locker 28 starts at byte 952, so Nina needs no map.",
                 "voice": "Its note says open twenty-eight. Locker twenty-eight starts at byte nine hundred fifty-two, so Nina needs no map.",
                 "mark": ["rels"], "set": {"nodes": {"open": 2, "note": "28"}, "rels": {"hot": [3]}},
                 "move": [[DR, "back", 0, "back"]],
                 "notes": [["right", "28 times 34 bytes: byte 952", "sand"]]},
                {"say": "Then 26, 5 and 4: five reads for four relationships.",
                 "voice": "Then twenty-six, five and four: five reads for four relationships.",
                 "mark": ["rels"], "set": {"rels": {"hot": [0, 1, 2, 3], "open": 3, "note": "26"}},
                 "move": [[DR, "back", 0, "back"], [DR, "back", 700, "back"], [DR, "back", 1400, "back"]],
                 "notes": [["right", "five reads, and no index search", "mint"]]},
                {"say": "In the code, a locker is a record, and the note is a pointer. But how fast is one read?",
                 "mark": ["desk"],
                 "notes": [["top", "a hop: one multiplication and one read", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: the page cache and the heap
            "part": 1,
            "title": "A miss is more than 100 times slower",
            "chips": ["`server.memory.pagecache.size`", "One 8 KB page: 0.56 microseconds, or 91 from the SSD",
                      "The 2 MB lab graph fits any cache"],
            "callout": ["insight", "Rule", "Size the page cache from the data and indexes, times 1.2."],
            "show": ALL,
            "set": {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}, "desk": {"books": 4}},
            "links": {PL: "hide", VD: "hide"},
            "beats": [
                {"say": "Nina tests on the lab graph. Its 2 MB fit on the desk, so each walk looks fast.",
                 "voice": "Nina tests on the lab graph. Its two megabytes fit on the desk, so each walk looks fast.",
                 "mark": ["desk"], "move": [[ND, "back", 0, "back"]],
                 "notes": [["left", "the lab graph: 2 MB", "plain"]]},
                {"say": "The real graph arrives. The desk holds a small part, so walks go to the lockers.",
                 "mark": ["nodes", "rels"], "set": {"desk": {"books": 1}},
                 "move": [[DN, "back", 0, "back"], [DR, "back", 400, "back"]],
                 "notes": [["top", "default memory, real data", "danger"]]},
                {"say": "One 8 KB page takes 0.56 microseconds from memory. From the SSD, it takes 91.",
                 "voice": "One eight kilobyte page takes zero point five six microseconds from memory. From the S S D, it takes ninety-one.",
                 "mark": ["rels"],
                 "notes": [["left", "from memory: 0.56 microseconds", "mint"], ["right", "from the SSD: 91 microseconds", "danger"]]},
                {"say": "In the code, the desk is the page cache. Size it from the files, times 1.2.",
                 "voice": "In the code, the desk is the page cache. Size it from the files, times one point two.",
                 "mark": ["desk"], "set": {"desk": {"books": 4}},
                 "notes": [["top", "page cache: data and indexes x 1.2", "mint"]]},
                {"say": "For 64 GB, the tool gave a 28 GB desk. But when does a change reach the lockers?",
                 "voice": "For sixty-four gigabytes, the tool gave a twenty-eight gigabyte desk. But when does a change reach the lockers?",
                 "mark": ["leo"],
                 "notes": [["top", "64 GB: a 28 GB page cache, a 24 GB heap", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: commits go to the log, the files catch up
            "part": 2,
            "title": "A commit waits only for Leo's notebook",
            "chips": ["Append to the log, fsync, then change the pages", "2,000 transfers: the log grows to 270,910 bytes",
                      "A kill leaves the files behind the log"],
            "show": ALL,
            "set": {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}, "desk": {"books": 4},
                    "log": {"rows": 3, "fresh": False}},
            "links": {PL: "hide", VD: "hide"},
            "beats": [
                {"say": "Leo keeps the lockers. Right after the load, the relationship file is 0 bytes.",
                 "voice": "Leo keeps the lockers. Right after the load, the relationship file is zero bytes.",
                 "mark": ["rels"],
                 "notes": [["right", "relationship file: 0 bytes", "plain"]]},
                {"say": "A write to each file at each commit scatters writes. A crash can leave a chain half done.",
                 "mark": ["nodes", "rels"],
                 "notes": [["top", "each file at each commit: scattered", "danger"]]},
                {"say": "So Leo appends each change to his notebook and forces it to disk. In the code, that is the transaction log.",
                 "mark": ["log"], "set": {"log": {"rows": 6, "fresh": True}},
                 "move": [[LL, "write", 0]],
                 "notes": [["top", "a commit is durable when the log is on disk", "sand"]]},
                {"say": "Nina adds 2,000 transfers. The log grows to 270,910 bytes.",
                 "voice": "Nina adds two thousand transfers. The log grows to two hundred seventy thousand nine hundred ten bytes.",
                 "mark": ["log"], "set": {"log": {"rows": 11, "fresh": True}},
                 "move": [[LL, "write", 0], [LL, "write", 500]],
                 "notes": [["left", "log: 270,910 bytes", "plain"], ["right", "relationship file: 8,192", "plain"]]},
                {"say": "The server dies, and recovery brings back all 2,001 transfers. But what if the disk dies too?",
                 "voice": "The server dies, and recovery brings back all two thousand one transfers. But what if the disk dies too?",
                 "mark": ["leo"],
                 "notes": [["top", "recovery: 1 transaction, 130 to 161 ms", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: one server, a dump and a load
            "part": 3,
            "title": "Community backs up only when closed",
            "chips": ["`neo4j-admin database dump` and `load`", "A dump of 70,893 to 71,016 bytes",
                      "The server is down, and later changes are gone"],
            "show": ALL + ["box"],
            "set": {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}, "desk": {"books": 4},
                    "log": {"rows": 11, "fresh": False}},
            "links": {VD: "hide"},
            "beats": [
                {"say": "One server has one settings file, one data folder and the tool `neo4j-admin`.",
                 "voice": "One server has one settings file, one data folder and the tool Neo four J admin.",
                 "mark": ["leo"],
                 "notes": [["top", "one settings file, one data folder", "plain"]]},
                {"say": "In Community Edition, Leo closes the station first. Then he dumps the wall into one box.",
                 "mark": ["box"], "move": [[PL, "write", 0, "back"], [PL, "write", 600, "back"]],
                 "notes": [["left", "dump: 70,893 to 71,016 bytes", "plain"]]},
                {"say": "Later, somebody deletes the 2,001 transfers by mistake. Leo closes again and loads the box.",
                 "voice": "Later, somebody deletes the two thousand one transfers by mistake. Leo closes again and loads the box.",
                 "mark": ["box"], "move": [[PL, "write", 0]],
                 "notes": [["top", "2,001 transfers deleted by mistake", "danger"]]},
                {"say": "All 2,001 transfers come back, and each change after the dump is gone.",
                 "voice": "All two thousand one transfers come back, and each change after the dump is gone.",
                 "mark": ["rels"],
                 "notes": [["top", "all 2,001 back, later changes gone", "mint"]]},
                {"say": "In the code, only Enterprise Edition backs up a running server. Can payments go on when one station fails?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 5, part 5: primaries vote, secondaries read; back to the first scene
            "part": 4,
            "title": "Two of three keepers decide a write",
            "chips": ["Raft between 3 primaries, a `neo4j://` address", "A write commits on 2 of 3",
                      "A read on a secondary that is behind"],
            "callout": ["next", "Rule", "Choose by the cost of downtime."],
            "show": ALL + ["vote"],
            "set": {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}, "desk": {"books": 4},
                    "log": {"rows": 11, "fresh": False}},
            "links": {PL: "hide"},
            "beats": [
                {"say": "Card payments wait for the risk flags, so Leo gets two more stations with copies.",
                 "mark": ["vote"],
                 "notes": [["top", "a cluster: Enterprise Edition only", "plain"]]},
                {"say": "Leo sends each change to the other two keepers. A write commits when 2 of the 3 have it.",
                 "voice": "Leo sends each change to the other two keepers. A write commits when two of the three have it.",
                 "mark": ["vote"], "move": [[VD, "msg", 0, "back"], [VD, "back", 900]],
                 "notes": [["right", "a write commits on 2 of 3", "mint"]]},
                {"say": "Three keepers survive one failure, and five survive two. A secondary never votes.",
                 "mark": ["vote"],
                 "notes": [["right", "2F + 1 primaries survive F failures", "plain"]]},
                {"say": "A bookmark of the last commit sends the next read of Nina to a server that has it.",
                 "mark": ["nina"], "move": [[ND, "back", 0, "back"]],
                 "notes": [["left", "a bookmark: read your writes", "sand"]]},
                {"say": "Next morning, Nina walks A-3101 again, all from the desk. Is your page cache sized from your files?",
                 "voice": "Next morning, Nina walks A three one zero one again, all from the desk. Is your page cache sized from your files?",
                 "mark": ["desk"], "set": {"rels": {"hot": [0, 1, 2, 3]}, "nodes": {"hot": [2]}},
                 "notes": [["top", "is your page cache sized from the files?", "mint"]]},
            ],
        },
    ],
}
