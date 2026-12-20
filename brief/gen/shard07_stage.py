"""The stage of lesson shard-07: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cloakroom on a concert night, with the coat rail of the lesson on Redis Cluster.
2. The people: Anna, the clerk who writes each coat in her notebook (the primary, later shard1), Ben, the second clerk
   (shard2), and Leo, the porter at the door (mongos). Two assistants (the secondaries) have no names.
3. The stake: no coat may get lost when a clerk goes silent, and the coats must not pile up at one clerk.
4. The search: Anna's notebook line by line, then the board that says which clerk keeps which hooks.
5. The first fix that fails: keep the ticket that only grows (createdAt) and let the balancer even the rail. It moves
   8 ranges to Ben, and the next 1,000 coats still go to Anna (12,576).
6. The turn: a key that starts with a hashed field of many values ({ accountId: "hashed", createdAt: 1 }), and the
   tools that change a key: refine, reshard, moveCollection.
7. The return: back at the door, Leo reads the new board. Where do your next 1,000 inserts land?

The picture is the analogy of the lesson (brief/retrofit/shard-07.md): the coat rail of cache-10, the board for the
config servers, the porter for mongos, the notebook for the oplog and the assistants for the secondaries. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is in the centre from step 3. Anna (left) and
Ben (right) are a mirror pair; Leo stands at the front on the centre line, with a link to each clerk (they share v or
u). The board stands at the upper left. In steps 1 and 2 the rail is not there yet: the two assistants stand on the
right, with a link from Anna to each, and the notebook lies in front of Anna.
"""

L_A, L_B = "la", "lb"
C_1, C_2, VOTE = "c1", "c2", "vote"

ANNA = {"skin": "light", "hair": "#6b4a2e", "shirt": "purple", "sign": "mongo1"}
BEN = {"skin": "deep", "hair": "#1f1a17", "shirt": "green", "sign": "shard2"}
RS = ["anna", "a1", "a2", "book"]
SH = ["rail", "anna", "ben", "leo", "board"]
HASH = {"rail": {"coats": ["navy", "red", "camel", "grey"], "signs": ["2", "1"]},
        "anna": {"sign": "shard1", "sleep": False}, "board": {"rows": ["<0: Ben", "0+: Anna", "by _id"]}}
TIME = {"rail": {"coats": ["navy", "red", "camel", "grey"], "signs": ["2", "1"]},
        "anna": {"sign": "shard1", "sleep": False}, "board": {"rows": ["all: Anna", "createdAt", ""]}}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. Anna, a clerk, stands at a desk on the left with her notebook in front of her. "
           "Later a coat rail stands in the centre, and Ben, a second clerk, stands on the right. Leo, the porter, "
           "stands at the front door. A board at the upper left says which clerk keeps which hooks.",
    "legend": [["a coat or a guest", "req"], ["a copied line", "write"], ["a vote", "ping"]],
    "view": {"wide": [-350, -178, 700, 380], "phone": [-170, -272, 340, 488]},
    "slots": {
        "top": {"wide": [0, -156], "phone": [0, -250]},
        "left": {"wide": [-236, 168], "phone": [0, 162]},
        "right": {"wide": [236, 168], "phone": [0, 190]},
    },
    "things": {
        "rail": {"kind": "CoatRail", "at": [0, 0], "phone": [0, 0], "name": "Rail: the shard key", "tag": "over",
                 "opts": {"coats": ["navy", "red", "camel", "grey"], "signs": ["2", "1"]}},
        "anna": {"kind": "ServiceDesk", "at": [-8, -8], "phone": [-4, -4], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "ServiceDesk", "at": [8, 8], "phone": [4, 4], "name": "Ben", "opts": BEN},
        "leo": {"kind": "Person", "at": [8, -8], "phone": [5, -5], "name": "Leo, the porter",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "board": {"kind": "NoteCard", "at": [-16, 2], "phone": [-12, 12], "name": "Board: config servers",
                  "opts": {"title": "chunks", "rows": ["<0: Ben", "0+: Anna", "by _id"]}},
        "book": {"kind": "Ledger", "at": [-2, -14], "phone": [2, -10], "name": "Notebook: the oplog",
                 "opts": {"rows": 7}},
        "a1": {"kind": "Person", "at": [5, 11], "phone": [1, 6], "name": "Assistant, mongo2", "tag": "over",
               "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "book", "skin": "light",
                        "hair": "#a0703c"}},
        "a2": {"kind": "Person", "at": [11, 5], "phone": [6, 1], "name": "Assistant, mongo3",
               "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "book", "skin": "deep",
                        "hair": "#1f1a17"}},
    },
    "links": {
        C_1: ["anna", "a1", {}],
        C_2: ["anna", "a2", {}],
        VOTE: ["a1", "a2", {}],
        L_A: ["leo", "anna", {"heads": "both"}],
        L_B: ["leo", "ben", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the oplog
            "part": 0,
            "title": "The notebook keeps 4350, not +100",
            "chips": ["`local.oplog.rs`, `$inc`", "`op: 'u'` with `amountMinor: 4350`",
                      "Away past the window: an initial sync"],
            "show": RS,
            "links": {VOTE: "hide"},
            "beats": [
                {"say": "Concert night in your cloakroom. Anna writes each coat in her notebook, and two assistants copy it.",
                 "mark": ["anna"], "move": [[C_1, "write", 0], [C_2, "write", 200]],
                 "notes": [["top", "Anna: the primary; the assistants copy", "sand"]]},
                {"say": "In the code, the notebook is the oplog, `local.oplog.rs`. A payment holds `amountMinor: 4250`.",
                 "voice": "In the code, the notebook is the oplog. A payment holds an amount of four thousand two hundred fifty.",
                 "mark": ["book"],
                 "notes": [["left", "amountMinor: 4250, AUTHORIZED", "plain"]]},
                {"say": "The box adds 100 with `$inc`. Anna writes the new value, `amountMinor: 4350`.",
                 "voice": "The box adds one hundred with the inc operator. Anna writes the new value, four thousand three hundred fifty.",
                 "mark": ["book"], "move": [[C_1, "write", 0], [C_2, "write", 200]],
                 "notes": [["left", "op: 'u', amountMinor: 4350", "mint"]]},
                {"say": "A second copy of that line changes nothing. The notebook has a fixed size: 990 MB.",
                 "voice": "A second copy of that line changes nothing. The notebook has a fixed size: nine hundred ninety megabytes.",
                 "mark": ["book"],
                 "notes": [["right", "990 MB; window 14 s", "plain"]]},
                {"say": "An assistant away past the window must copy each coat again. And if Anna goes silent?",
                 "mark": ["a1"],
                 "notes": [["right", "too late: an initial sync", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: elections
            "part": 1,
            "title": "10 s of silence, then 2 of 3 votes",
            "chips": ["`electionTimeoutMillis: 10000`", "A new primary after 9.9 to 10.8 s",
                      "An arbiter blocks `w: \"majority\"`"],
            "show": RS,
            "beats": [
                {"say": "Each member sends a heartbeat every 2 seconds. Then Anna freezes, and the assistants hear nothing.",
                 "voice": "Each member sends a heartbeat every two seconds. Then Anna freezes, and the assistants hear nothing.",
                 "mark": ["anna"], "set": {"anna": {"sleep": True}},
                 "notes": [["top", "heartbeatIntervalMillis: 2000", "plain"]]},
                {"say": "After 10 seconds, the second assistant adds 1 to the term and votes for herself.",
                 "voice": "After ten seconds, the second assistant adds one to the term and votes for herself.",
                 "mark": ["a2"],
                 "notes": [["top", "electionTimeoutMillis: 10000", "plain"]]},
                {"say": "The first assistant votes for her, because her notebook is as new as his. 2 of 3 votes make her the primary.",
                 "voice": "The first assistant votes for her, because her notebook is as new as his. Two of three votes make her the primary.",
                 "mark": ["a2", "a1"], "move": [[VOTE, "ping", 0], [VOTE, "back", 900, "back"]],
                 "notes": [["right", "new primary after 9.9 to 10.8 s", "mint"]]},
                {"say": "A planned `rs.stepDown(20, 5)` is faster: the term goes from 1 to 2.",
                 "voice": "A planned step down is faster: the term goes from one to two.",
                 "mark": ["a1"],
                 "notes": [["left", "term 3: priorityTakeover", "plain"]]},
                {"say": "Avoid an arbiter that votes and holds no data. But what if the coats do not fit one clerk?",
                 "mark": ["anna"], "set": {"anna": {"sleep": False}},
                 "notes": [["left", "arbiter: w: \"majority\" can stop", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: shards, a map and a router
            "part": 2,
            "title": "Leo reads the board and finds the clerk",
            "chips": ["`mongos`, `config.chunks`", "10,079 and 9,921 of 20,000",
                      "No shard key: `SHARD_MERGE`"],
            "show": SH,
            "set": HASH,
            "beats": [
                {"say": "So the coats move to a rail with two parts, and Ben takes the second part.",
                 "mark": ["ben"],
                 "notes": [["top", "a clerk: a shard, a replica set", "sand"]]},
                {"say": "The board says which clerk keeps which hooks. In the code, it is the config servers and `config.chunks`.",
                 "voice": "The board says which clerk keeps which hooks. In the code, it is the config servers.",
                 "mark": ["board"],
                 "notes": [["top", "a chunk: a key range on one shard", "plain"]]},
                {"say": "Leo is `mongos`. He reads the board and sends each guest straight to one clerk.",
                 "voice": "Leo is the router, mongos. He reads the board and sends each guest straight to one clerk.",
                 "mark": ["leo"], "move": [[L_A, "req", 0], [L_A, "back", 1100, "back"]],
                 "notes": [["left", "by _id: SINGLE_SHARD", "mint"]]},
                {"say": "On a hash of `_id`, 20,000 payments land like this. Anna gets 10,079, and Ben gets 9,921.",
                 "voice": "On a hash of the id, twenty thousand payments land like this. Anna gets ten thousand seventy-nine, and Ben gets nine thousand nine hundred twenty-one.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "10,079 on shard1; 9,921 on shard2", "plain"]]},
                {"say": "A guest with no ticket makes Leo ask both clerks and merge the answers.",
                 "voice": "A guest with no ticket makes Leo ask both clerks and merge the answers.",
                 "mark": ["leo"], "move": [[L_A, "req", 0], [L_B, "req", 0], [L_A, "back", 1100, "back"], [L_B, "back", 1100, "back"]],
                 "notes": [["right", "by merchantId: SHARD_MERGE", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the shard key
            "part": 3,
            "title": "A ticket that only grows finds one clerk",
            "chips": ["`{ accountId: \"hashed\", createdAt: 1 }`", "On `createdAt`: 20,000 on shard1",
                      "A time or an `ObjectId` as the key"],
            "show": SH,
            "set": HASH,
            "beats": [
                {"say": "Which ticket does Leo read? A key with 3 values, such as a currency, uses 3 clerks at most.",
                 "voice": "Which ticket does Leo read? A key with three values, such as a currency, uses three clerks at most.",
                 "mark": ["rail"],
                 "notes": [["top", "test 1: cardinality", "plain"]]},
                {"say": "The shop M-0042 has a fifth of all payments. On `merchantId`, its coats make one chunk.",
                 "voice": "The shop M zero zero four two has a fifth of all payments. On the merchant id, its coats make one chunk.",
                 "mark": ["rail"],
                 "notes": [["top", "test 2: frequency", "plain"]]},
                {"say": "A ticket that only grows sends each coat to the last hook. On `createdAt`, all 20,000 go to Anna.",
                 "voice": "A ticket that only grows sends each coat to the last hook. On the created time, all twenty thousand go to Anna.",
                 "mark": ["anna"], "set": TIME, "move": [[L_A, "req", 0], [L_A, "req", 300], [L_A, "req", 600]],
                 "notes": [["left", "test 3: monotonic growth", "danger"]]},
                {"say": "A hashed field first spreads the accounts, and each one stays in time order.",
                 "mark": ["board"],
                 "notes": [["top", "{ accountId: \"hashed\", createdAt: 1 }", "mint"]]},
                {"say": "But you keep `createdAt`, and you hope the balancer helps.",
                 "voice": "But you keep the created time, and you hope the balancer helps.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 5, part 5: the balancer
            "part": 4,
            "title": "The balancer moves 8 ranges, not writes",
            "chips": ["`chunkSize: 128`, then 1 MB", "11,576 and 8,424, then 12,576",
                      "Balanced, and one shard takes each insert"],
            "callout": ["warn", "Rule", "The balancer evens the data between shards, not the writes."],
            "show": SH,
            "set": TIME,
            "beats": [
                {"say": "The balancer lives with the board. Under three times 128 MB apart counts as balanced.",
                 "voice": "The balancer lives with the board. Under three times one hundred twenty-eight megabytes apart counts as balanced.",
                 "mark": ["board"],
                 "notes": [["top", "chunkSize: 128; 20 MB is compliant", "plain"]]},
                {"say": "The box sets the range size to 1 MB. In 8 seconds, 8 ranges roll from Anna to Ben.",
                 "voice": "The box sets the range size to one megabyte. In eight seconds, eight ranges roll from Anna to Ben.",
                 "mark": ["ben"], "set": {"board": {"rows": ["old: Ben", "new: Anna", "createdAt"]}},
                 "notes": [["top", "8 migrations, shard1 to shard2", "plain"]]},
                {"say": "Anna ends with 11,576, and Ben with 8,424. Anna deletes her old copies later.",
                 "voice": "Anna ends with eleven thousand five hundred seventy-six, and Ben with eight thousand four hundred twenty-four. Anna deletes her old copies later.",
                 "mark": ["anna", "ben"],
                 "notes": [["left", "orphans: 8,424", "plain"]]},
                {"say": "Then the next 1,000 coats arrive, and Leo sends each one to Anna: 12,576.",
                 "voice": "Then the next one thousand coats arrive, and Leo sends each one to Anna: twelve thousand five hundred seventy-six.",
                 "mark": ["anna"], "move": [[L_A, "req", 0], [L_A, "req", 300], [L_A, "req", 600]],
                 "notes": [["left", "the chunk to MaxKey stays on shard1", "danger"]]},
                {"say": "The board says balanced, and one clerk takes each insert. Nothing warns.",
                 "mark": ["board"]},
            ],
        },
        {   # chapter 6, part 6: refine or reshard
            "part": 5,
            "title": "A second key field splits the jumbo",
            "chips": ["`refineCollectionShardKey`, `reshardCollection`", "5,000 docs moved in 35 s",
                      "300000 ms minimum, 5 minutes"],
            "callout": ["tip", "Before you shard", "Write down the top three reads and where the next write goes."],
            "show": SH,
            "set": TIME,
            "beats": [
                {"say": "Under `{ merchantId: \"hashed\" }`, the 4,000 payments of M-0042 fill one chunk of 4 MB. Nobody moves it.",
                 "voice": "Under a hashed merchant id, the four thousand payments of the big shop fill one chunk of four megabytes. Nobody moves it.",
                 "mark": ["rail"],
                 "notes": [["top", "a jumbo chunk; the limit is 1 MB", "danger"]]},
                {"say": "`refineCollectionShardKey` adds `createdAt` to the key. The coats split by time into 4 chunks or more.",
                 "voice": "A refine adds the created time to the key. The coats split by time into four chunks or more.",
                 "mark": ["rail"],
                 "notes": [["top", "{ merchantId: \"hashed\", createdAt: 1 }", "mint"]]},
                {"say": "`reshardCollection` rebuilds the rail under a new key, and it needs room for a second copy.",
                 "voice": "A reshard rebuilds the rail under a new key, and it needs room for a second copy.",
                 "mark": ["board"], "set": {"board": {"rows": ["accountId", "hashed", "createdAt"]}}},
                {"say": "`moveCollection` took 5,000 merchants to Ben in 35 seconds.",
                 "voice": "A move collection took five thousand merchants to Ben in thirty-five seconds.",
                 "mark": ["ben"],
                 "notes": [["right", "unsplittable: true", "plain"]]},
                {"say": "Back at the door, Leo reads the new board. Where do your next 1,000 inserts land?",
                 "voice": "Back at the door, Leo reads the new board. Where do your next one thousand inserts land?",
                 "mark": ["leo"], "move": [[L_A, "req", 0], [L_B, "req", 300]]},
            ],
        },
    ],
}
