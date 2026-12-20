"""The stage of lesson shard-06: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the office with no manager of the lesson on the Cassandra ring, on the day the cabinets get full. Three
   clerks keep full copies of the account files.
2. The people: Anna (cass1), Ben (cass2) and Cleo (cass3), the clerks of the lesson on the ring. The new clerk (cass4)
   and the clerk of the branch office (cass5) have no names.
3. The stake: you hire a clerk to get room, and the cabinets keep growing. The old clerks keep each file that they
   handed over, and nothing warns you.
4. The search: the desk of the new clerk, the files that move to it, and the count of each old clerk.
5. The first fix that fails: hire the clerk and stop there. After the join, each old clerk still shows 1.18 MiB and
   holds all 5,000 accounts.
6. The turn: cleanup on each old clerk, one at a time: 3,700, 3,725 and 3,886. Then the jobs that nobody starts for you:
   repair, drain and snapshots, and a rebuild before a branch office serves.
7. The return: each cabinet of the first office holds its share. In your runbook: does cleanup follow each join?

The picture is the analogy of the lesson (brief/retrofit/shard-06.md, the key "analogy" of the record): the office with
no manager of shard-05, where a fourth clerk takes over a share of the files and the old clerks keep their copies
until somebody tells them to shred (cleanup). A tally next to a clerk is the count of the accounts in his cabinet (wide drawing only).
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The desk of the new clerk is in the centre, and the desk
of the branch clerk takes its place in the last step. Anna (back left) and Ben (back right) are a mirror pair, with
links to the centre along v = 0 and u = 0. Cleo is at the front left, with a link along u = 0. A tally stands next to
each old clerk, and the gauge (step 1) or the stopwatch stands at the front right, the mirror of Cleo's tally.
"""

A_N, B_N, C_N = "an", "bn", "cn"        # old clerk to the new clerk
A_X, B_X, C_X = "ax", "bx", "cx"        # old clerk to the branch clerk
B_C = "bc"                              # Ben to Cleo (the repair)

ANNA = {"sign": "cass1", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "blue"}
BEN = {"sign": "cass2", "skin": "deep", "hair": "#1f1a17", "shirt": "green", "glasses": True}
CLEO = {"sign": "cass3", "skin": "medium", "hair": "#2b211c", "shirt": "orange"}
OLD = ["anna", "ben", "cleo"]
COUNTS = ["ta", "tb", "tc"]
FULL = {"ta": {"total": "5000"}, "tb": {"total": "5000"}, "tc": {"total": "5000"}}
SHARE = {"ta": {"total": "3700"}, "tb": {"total": "3725"}, "tc": {"total": "3886"}}
HIDE_X = {A_X: "hide", B_X: "hide", C_X: "hide", B_C: "hide"}
HIDE_N = {A_N: "hide", B_N: "hide", C_N: "hide", B_C: "hide"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor with no manager. The desk of a new clerk, cass4, stands in the centre. Anna "
           "(cass1) sits at the back left, Ben (cass2) at the back right and Cleo (cass3) at the front left. Each old "
           "clerk has a tally of the accounts in the cabinet. A gauge or a stopwatch stands at the front right. In the last "
           "step, the desk of a branch clerk, cass5, takes the place of the new desk.",
    "legend": [["files that move", "write"], ["a question or an answer", "msg"], ["a read", "req"]],
    "view": {"wide": [-350, -206, 700, 386], "phone": [-170, -206, 340, 386]},
    "slots": {
        "top": {"wide": [0, -188], "phone": [0, -188]},
        "left": {"wide": [0, 122], "phone": [0, 134]},
        "right": {"wide": [0, 148], "phone": [0, 160]},
    },
    "things": {
        "new": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "New clerk, cass4",
                "opts": {"sign": "cass4", "skin": "light", "hair": "#a0703c", "shirt": "purple"}},
        "branch": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Branch, cass5",
                   "opts": {"sign": "cass5", "skin": "medium", "hair": "#3b2a20", "shirt": "teal"}},
        "anna": {"kind": "ServiceDesk", "at": [-12, 0], "phone": [-8, 0], "name": "Anna, cass1", "tag": "over", "opts": ANNA},
        "ben": {"kind": "ServiceDesk", "at": [0, 12], "phone": [0, 8], "name": "Ben, cass2", "tag": "over", "opts": BEN},
        "cleo": {"kind": "ServiceDesk", "at": [0, -12], "phone": [8, 0], "name": "Cleo, cass3", "opts": CLEO},
        "ta": {"kind": "Tally", "at": [-18, -2], "phone": None, "name": "cass1 count",
               "opts": {"total": "5000", "marks": 8}},
        "tb": {"kind": "Tally", "at": [2, 18], "phone": None, "name": "cass2 count",
               "opts": {"total": "5000", "marks": 8}},
        "tc": {"kind": "Tally", "at": [-6, -14], "phone": None, "name": "cass3 count",
               "opts": {"total": "5000", "marks": 8}},
        "gauge": {"kind": "Gauge", "at": [14, 6], "phone": [0, -8], "name": "Heap of cass4", "opts": {"value": 0.26}},
        "watch": {"kind": "Stopwatch", "at": [14, 6], "phone": [0, -8], "name": "Stopwatch", "opts": {"value": 0.3}},
    },
    "links": {
        A_N: ["anna", "new", {"heads": "end"}],
        B_N: ["ben", "new", {"heads": "end"}],
        C_N: ["cleo", "new", {"heads": "end"}],
        A_X: ["anna", "branch", {"heads": "end"}],
        B_X: ["ben", "branch", {"heads": "end"}],
        C_X: ["cleo", "branch", {"heads": "end"}],
        B_C: ["ben", "cleo", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a node is one JVM and four folders
            "part": 0,
            "title": "Set the heap by hand: free shows 7 GB",
            "chips": ["`MAX_HEAP_SIZE: 320M`", "Heap 83.87 of 320 MB; four folders",
                      "A node over its container limit is killed"],
            "show": ["new"] + OLD + COUNTS + ["gauge"],
            "set": FULL,
            "links": HIDE_X,
            "beats": [
                {"say": "Your office is almost full, so you hire a fourth clerk, `cass4`. Grow it wrong, and the cabinets keep growing.",
                 "voice": "Your office is almost full, so you hire a fourth clerk, cass four. Grow it wrong, and the cabinets keep growing.",
                 "mark": ["new"],
                 "notes": [["top", "the new clerk is the new node cass4", "sand"]]},
                {"say": "In the code, a clerk is one Java program with four folders.",
                 "mark": ["new"],
                 "notes": [["top", "commitlog, data, hints, saved_caches", "plain"]]},
                {"say": "In a container, `free` shows the Docker VM: 7 GB, not the 1 GB limit.",
                 "voice": "In a container, free shows the Docker V M: seven gigabytes, not the one gigabyte limit.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.95}},
                 "notes": [["right", "free: 7 GB; the limit: 1 GB", "danger"]]},
                {"say": "The kernel kills a node over its limit. So you set the heap by hand: 320 MB.",
                 "voice": "The kernel kills a node over its limit. So you set the heap by hand: three hundred twenty megabytes.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.26}},
                 "notes": [["right", "-Xms320M -Xmx320M", "mint"]]},
                {"say": "The page cache gets the rest, and it serves most reads. What must the clerk know before day one?",
                 "mark": ["new"]},
            ],
        },
        {   # chapter 2, part 2: six choices in cassandra.yaml
            "part": 1,
            "title": "Six choices come before the first start",
            "chips": ["`cassandra.yaml`: 2,486 lines", "`seeds: cass1`, `num_tokens: 16`",
                      "`system_auth` with 1 copy locks users out"],
            "show": ["new"] + OLD + COUNTS,
            "set": FULL,
            "links": HIDE_X,
            "beats": [
                {"say": "The new clerk needs the office name, `sfz-ring`, and a seed to ask first: Anna.",
                 "voice": "The new clerk needs the office name, S F Z ring, and a seed to ask first: Anna.",
                 "mark": ["anna"],
                 "notes": [["top", "cluster_name: sfz-ring; seeds: cass1", "plain"]]},
                {"say": "He also needs his address, his rack and 16 tokens, which he reads only at his first start.",
                 "voice": "He also needs his address, his rack and sixteen tokens, which he reads only at his first start.",
                 "mark": ["new"],
                 "notes": [["top", "num_tokens: 16, read only at the first start", "plain"]]},
                {"say": "The commit log reaches the disk every 10 seconds, so a power cut can lose those writes.",
                 "voice": "The commit log reaches the disk every ten seconds, so a power cut can lose those writes.",
                 "mark": ["new"],
                 "notes": [["top", "commitlog_sync: periodic, 10000ms", "plain"]]},
                {"say": "Then you read the keyspaces: `system_auth` keeps the passwords, with one copy.",
                 "voice": "Then you read the keyspaces: system auth keeps the passwords, with one copy.",
                 "mark": ["ben"],
                 "notes": [["top", "system_auth: SimpleStrategy, 1 copy", "danger"]]},
                {"say": "Lose that node, and each user is locked out. So you give it 3 copies, and the clerk starts.",
                 "voice": "Lose that node, and each user is locked out. So you give it three copies, and the clerk starts.",
                 "mark": ["new"]},
            ],
        },
        {   # chapter 3, part 3: the join
            "part": 2,
            "title": "The new clerk copies his share in 70 s",
            "chips": ["`nodetool status`: UJ, then UN", "Sleep 30 s, then 266, 292 and 297 KiB",
                      "Two joins at once use a ring that moves"],
            "show": ["new"] + OLD + COUNTS + ["watch"],
            "set": dict(FULL, watch={"value": 0.1}),
            "links": HIDE_X,
            "beats": [
                {"say": "The new clerk asks Anna for the map, picks 16 tokens, and waits 30 seconds. The others show him as joining.",
                 "voice": "The new clerk asks Anna for the map, picks sixteen tokens, and waits thirty seconds. The others show him as joining.",
                 "mark": ["new"], "move": [[A_N, "msg", 0], [A_N, "msg", 900, "back"]],
                 "notes": [["top", "UJ: up and joining", "plain"]]},
                {"say": "Then each old clerk hands over the files of the new ranges.",
                 "mark": ["new"], "move": [[A_N, "write", 0], [B_N, "write", 200], [C_N, "write", 400]],
                 "notes": [["top", "a bootstrap: 266, 292 and 297 KiB", "plain"]]},
                {"say": "After about 70 seconds, he is up and normal, and he owns 73.2% of the data.",
                 "voice": "After about seventy seconds, he is up and normal, and he owns seventy-three point two percent of the data.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.7}},
                 "notes": [["top", "UN: owns 73.2%", "mint"]]},
                {"say": "But the old clerks still show 1.18 MiB each, as before the join. Each one still holds all 5,000 accounts.",
                 "voice": "But the old clerks still show one point one eight mebibytes each, as before the join. Each one still holds all five thousand accounts.",
                 "mark": ["anna", "ben"], "set": {"watch": {"value": 0.7}},
                 "notes": [["top", "1.18 MiB on each old node, as before", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: cleanup, then decommission
            "part": 3,
            "title": "Cleanup shreds the copies given away",
            "chips": ["`nodetool cleanup`, one node at a time", "5,000 to 3,700, 3,725 and 3,886",
                      "Skip it, and the disks keep growing"],
            "callout": ["warn", "Rule", "After the last join, run cleanup on each old node, one at a time."],
            "show": ["new"] + OLD + COUNTS + ["watch"],
            "set": dict(FULL, watch={"value": 0.1}),
            "links": HIDE_X,
            "beats": [
                {"say": "Nobody told the old clerks to shred. In the code, the shredder is `nodetool cleanup`.",
                 "voice": "Nobody told the old clerks to shred. In the code, the shredder is node tool cleanup.",
                 "mark": ["anna"]},
                {"say": "You run it on Anna, then Ben, then Cleo. Their counts drop to 3,700, 3,725 and 3,886.",
                 "voice": "You run it on Anna, then Ben, then Cleo. Their counts drop to three thousand seven hundred, three thousand seven hundred twenty-five and three thousand eight hundred eighty-six.",
                 "mark": ["anna", "ben"], "set": SHARE,
                 "notes": [["top", "each old node keeps only its share", "mint"]]},
                {"say": "Cleanup reads and writes each file. On a big node, it costs hours of disk work.",
                 "mark": ["cleo"], "set": SHARE,
                 "notes": [["top", "so: one node at a time", "plain"]]},
                {"say": "Later, the new clerk leaves: his decommission streams his ranges back in 63 seconds.",
                 "voice": "Later, the new clerk leaves: his decommission streams his ranges back in sixty-three seconds.",
                 "mark": ["new"], "set": dict(FULL, watch={"value": 0.6}), "move": [[A_N, "write", 0, "back"], [B_N, "write", 200, "back"]],
                 "notes": [["top", "LEAVING, then DECOMMISSIONED", "plain"]]},
                {"say": "Three clerks again. But what if one clerk misses a write?",
                 "mark": ["cleo"], "remove": ["new", "watch"], "set": FULL},
            ],
        },
        {   # chapter 5, part 5: repair, drain and snapshots
            "part": 4,
            "title": "Nobody repairs Cleo until you ask",
            "chips": ["`repair --full`, `drain`, `snapshot`", "0 rows on cass3, then the row in 1.6 s",
                      "A tombstone that a replica misses brings a row back"],
            "show": OLD + COUNTS + ["watch"],
            "set": dict(FULL, watch={"value": 0.1}),
            "links": dict(HIDE_N, **{A_X: "hide", B_X: "hide", C_X: "hide"}),
            "beats": [
                {"say": "Cleo is away when Anna and Ben take a refund. Back at her desk, she reads 0 rows.",
                 "voice": "Cleo is away when Anna and Ben take a refund. Back at her desk, she reads zero rows.",
                 "mark": ["cleo"],
                 "notes": [["left", "cass3 at ONE: (0 rows)", "danger"]]},
                {"say": "You run `nodetool repair --full` on her. It streams the ranges that differ.",
                 "voice": "You run node tool repair, full, on her. It streams the ranges that differ.",
                 "mark": ["cleo"], "links": {B_C: "solid"}, "move": [[B_C, "write", 0]],
                 "notes": [["top", "3 ranges differ", "plain"]]},
                {"say": "After 1.6 seconds, the row is back. Repair each node at least every 7 days.",
                 "voice": "After one point six seconds, the row is back. Repair each node at least every seven days.",
                 "mark": ["watch"], "links": {B_C: "solid"}, "set": {"watch": {"value": 0.2}},
                 "notes": [["left", "the row is back", "mint"], ["right", "gc_grace_seconds: 10 days", "plain"]]},
                {"say": "Before a restart, Ben drains. The others mark him down at once, and he replays 0 writes.",
                 "voice": "Before a restart, Ben drains. The others mark him down at once, and he replays zero writes.",
                 "mark": ["ben"], "dim": ["ben"],
                 "notes": [["top", "DRAINED; 0 replayed mutations in 19 ms", "plain"]]},
                {"say": "A snapshot is hard links until you copy it off the node. Then a branch office opens.",
                 "mark": ["ben"],
                 "notes": [["top", "a snapshot is not a backup yet", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: a second datacenter; back to the first office
            "part": 5,
            "title": "The branch reads 0 rows until rebuild",
            "chips": ["`nodetool rebuild -- dc1`", "396, 447 and 402 KiB from dc1",
                      "Clients in dc2 before the rebuild get 0 rows"],
            "show": ["branch"] + OLD + COUNTS,
            "set": FULL,
            "links": HIDE_N,
            "beats": [
                {"say": "A branch office in a second region gets one clerk, `cass5`, with no copy yet.",
                 "voice": "A branch office in a second region gets one clerk, cass five, with no copy yet.",
                 "mark": ["branch"],
                 "notes": [["top", "dc2: auto_bootstrap false, owns 0.0%", "plain"]]},
                {"say": "You add the branch to the keyspace. A read there at `LOCAL_ONE` returns 0 rows, and no error.",
                 "voice": "You add the branch to the keyspace. A read there at local one returns zero rows, and no error.",
                 "mark": ["branch"],
                 "notes": [["top", "(0 rows) at LOCAL_ONE", "danger"]]},
                {"say": "So he runs `nodetool rebuild`, and each old clerk hands over his files.",
                 "voice": "So he runs a rebuild, and each old clerk hands over his files.",
                 "notes": [["top", "rebuild: 396, 447 and 402 KiB", "plain"]],
                 "mark": ["branch"], "move": [[A_X, "write", 0], [B_X, "write", 200], [C_X, "write", 400]]},
                {"say": "Now the same read returns the row, and only then do the clients of that region use it.",
                 "mark": ["branch"],
                 "notes": [["top", "the row, and 100.0% in dc2", "mint"]]},
                {"say": "Back in the first office, no clerk keeps files he gave away. Does your runbook clean up after each join?",
                 "mark": ["anna", "ben"]},
            ],
        },
    ],
}
