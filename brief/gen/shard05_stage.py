"""The stage of lesson shard-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments office with no manager. Three clerks sit round the big clock face of the lesson on
   consistent hashing (the ring), and each clerk keeps a copy of the staff list (the map).
2. The people: Anna (cass1), Ben (cass2, who takes the write of A-2002) and Cleo (cass3).
3. The stake: Ben must decide alone which clerks hold A-2002 and which of them are alive. There is nobody to ask, and a
   wrong answer sends the write to the wrong desks.
4. The search: the staff list of one clerk, line by line, and how a new line reaches each desk.
5. The first fix that fails: each clerk phones each other clerk each second: 870 calls for 30 clerks, and a missed call
   is lost. Then Cleo restarts, and her new low count (25) loses to her old lines (157).
6. The turn: one random call a second with only the new lines (6 rounds for 600 nodes), the start date before the count
   (the generation), and silence measured against the usual gap (phi passes 8 after about 20 seconds).
7. The return: the write of A-2002 again. Ben sends it to three clerks and answers after two. In your code: a DN line is
   the view of one node, so ask a second node before you act.

The picture is the analogy of the lesson (brief/retrofit/shard-05.md, the key "analogy" of the record): an office with
no manager, where each clerk keeps a copy of the staff list and phones one colleague at random. The ring is the clock
face of shard-02 (the same picture for the same idea). A flag is a token, and a letter on a flag names its clerk. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The clock is in the centre and the staff list at the back,
both on the centre line. Ben sits at the front on the centre line. Anna (left) and Cleo (right) are a mirror pair, with
links to Ben along v = -7 and u = 7. Your app stands at the front right on the line of Ben and Anna, and the phi gauge
is its mirror at the front left.
"""

APP_B, B_A, B_C = "ab", "ba", "bc"     # your app to Ben, Ben to Anna, Ben to Cleo

# 16 flags for each clerk: A is Anna (cass1), B is Ben (cass2), C is Cleo (cass3)
FLAGS = [[round(i * 12 / 48 + 0.1, 2), "ABC"[(i * 2) % 3]] for i in range(48)]
KEY = 3.5                               # the token of A-2002 on the face (a place, not a scale)
BEN = {"sign": "cass2", "skin": "deep", "hair": "#1f1a17", "shirt": "green", "glasses": True}
ANNA = {"sign": "cass1", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "blue"}
CLEO = {"sign": "cass3", "skin": "medium", "hair": "#2b211c", "shirt": "orange"}
LIST = ["cass1 UN", "cass2 UN", "cass3 UN"]
BASE = ["clock", "card", "anna", "ben", "cleo", "app"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor with no manager. A large clock face lies flat in the centre, with coloured flags "
           "on its rim: the ring. Ben's staff list stands on a stand at the back. Ben sits at a desk at the "
           "front, with your app at his left and a gauge for phi at his right. Anna sits at a desk on the left and Cleo "
           "at a desk on the right.",
    "legend": [["a write from your app", "req"], ["a call between clerks", "msg"], ["a reply or a confirmation", "back"]],
    "view": {"wide": [-350, -196, 700, 414], "phone": [-170, -222, 340, 548]},
    "slots": {
        "top": {"wide": [0, -178], "phone": [0, -200]},
        "left": {"wide": [-230, -110], "phone": [0, 266]},
        "right": {"wide": [230, -110], "phone": [0, 294]},
    },
    "things": {
        "clock": {"kind": "RingClock", "at": [-2, 2], "phone": [4, -4], "name": "The clock: the ring",
                  "opts": {"marks": FLAGS}},
        "card": {"kind": "NoteCard", "at": [-11, 11], "phone": [11, -11], "name": "Ben's staff list",
                 "opts": {"title": "staff", "rows": LIST}},
        "anna": {"kind": "ServiceDesk", "at": [-7, -7], "phone": [-7, -1], "name": "Anna, cass1", "opts": ANNA},
        "ben": {"kind": "ServiceDesk", "at": [7, -7], "phone": [-7, 7], "name": "Ben, cass2", "opts": BEN},
        "cleo": {"kind": "ServiceDesk", "at": [7, 7], "phone": [1, 7], "name": "Cleo, cass3", "opts": CLEO},
        "app": {"kind": "Person", "at": [7, -12], "phone": None, "name": "Your app",
                "opts": {"role": "person", "shirt": "purple", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "gauge": {"kind": "Gauge", "at": [12, -7], "phone": [6, -14], "name": "Phi of cass3",
                  "opts": {"value": 0.05}},
    },
    "links": {
        APP_B: ["app", "ben", {"heads": "end"}],
        B_A: ["ben", "anna", {"heads": "both"}],
        B_C: ["ben", "cleo", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: each node keeps the full map
            "part": 0,
            "title": "Each clerk keeps the full staff list",
            "chips": ["`nodetool status` on two nodes", "The same 3 host IDs, 16 tokens each",
                      "Each node decides alone who is up"],
            "show": BASE,
            "set": {"card": {"rows": LIST}},
            "beats": [
                {"say": "Your app sends a write for `A-2002` to Ben, a clerk in an office with no manager.",
                 "voice": "Your app sends a write for A two thousand two to Ben, a clerk in an office with no manager.",
                 "mark": ["ben"], "move": [[APP_B, "req", 0]],
                 "notes": [["top", "a write for A-2002 to cass2", "sand"]]},
                {"say": "Ben must know two things alone. Which clerks hold the copies, and which are alive?",
                 "mark": ["ben"]},
                {"say": "Kafka asks one controller. Here each clerk keeps the full staff list: host ID, rack, 16 tokens and state.",
                 "voice": "Kafka asks one controller. Here each clerk keeps the full staff list: host ID, rack, sixteen tokens and state.",
                 "mark": ["card"],
                 "notes": [["top", "the staff list is the map of the ring", "sand"]]},
                {"say": "Anna and Cleo show the same three host IDs. Only the load differs.",
                 "mark": ["anna", "cleo"],
                 "notes": [["left", "same host IDs", "plain"], ["right", "a different load", "plain"]]},
                {"say": "In the code, each node computes the replicas alone. So where on the clock does `A-2002` land?",
                 "voice": "In the code, each node computes the replicas alone. So where on the clock does A two thousand two land?",
                 "mark": ["clock"]},
            ],
        },
        {   # chapter 2, part 2: from a key to three nodes
            "part": 1,
            "title": "A-2002 walks clockwise to three clerks",
            "chips": ["Murmur3 and `NetworkTopologyStrategy`", "Token 1517767796525818520; replicas cass2, cass1, cass3",
                      "Racks of 2, 2 and 1: the lone node holds each row"],
            "show": BASE,
            "set": {"card": {"rows": LIST}},
            "beats": [
                {"say": "Ben hashes `A-2002` with Murmur3 to one token. The token is one place on the clock.",
                 "voice": "Ben hashes A two thousand two with Murmur three to one token. The token is one place on the clock.",
                 "mark": ["clock"], "set": {"clock": {"marks": FLAGS, "key": KEY}},
                 "notes": [["top", "token 1517767796525818520", "plain"]]},
                {"say": "Each clerk owns 16 flags on the rim, so the clock has 48 ranges.",
                 "voice": "Each clerk owns sixteen flags on the rim, so the clock has forty-eight ranges.",
                 "mark": ["clock"], "set": {"clock": {"marks": FLAGS, "key": KEY}}},
                {"say": "Ben walks clockwise from the token. The first three different clerks get the copies: Ben, Anna and Cleo.",
                 "mark": ["clock"], "set": {"clock": {"marks": FLAGS, "key": KEY, "walk": [KEY, 4.1]}},
                 "notes": [["top", "replicas: cass2, cass1, cass3", "mint"]]},
                {"say": "In the code, that walk is `NetworkTopologyStrategy`. It skips a rack that already holds a copy.",
                 "voice": "In the code, that walk is network topology strategy. It skips a rack that already holds a copy.",
                 "mark": ["clock"], "set": {"clock": {"marks": FLAGS, "key": KEY, "walk": [KEY, 4.1]}},
                 "notes": [["top", "racks of 2, 2 and 1: the lone node gets all", "danger"]]},
                {"say": "So keep the racks the same size. But how does a new flag reach each staff list?",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 3, part 3: gossip
            "part": 2,
            "title": "One random call a second spreads news",
            "chips": ["Gossip: Syn, Ack, Ack2", "A median of 6 rounds for 600 nodes",
                      "Calls to each node: 870 a second for 30"],
            "show": BASE,
            "set": {"card": {"rows": LIST}},
            "beats": [
                {"say": "Each clerk must hear each new line, and hear that each colleague is alive.",
                 "mark": ["card"]},
                {"say": "The plain way is a call to each colleague each second: 870 calls for 30 clerks.",
                 "voice": "The plain way is a call to each colleague each second: eight hundred seventy calls for thirty clerks.",
                 "mark": ["ben"], "move": [[B_A, "msg", 0], [B_C, "msg", 0]],
                 "notes": [["top", "870 calls a second, and a missed one is lost", "danger"]]},
                {"say": "So each second, Ben calls one colleague at random, and the two copy only the newer lines.",
                 "mark": ["anna"], "move": [[B_A, "msg", 0], [B_A, "back", 900, "back"]],
                 "notes": [["top", "Syn, Ack, Ack2: only the new states", "plain"]]},
                {"say": "In the code, this is gossip. News doubles each round: 600 clerks hear it in a median of 6 rounds.",
                 "voice": "In the code, this is gossip. News doubles each round: six hundred clerks hear it in a median of six rounds.",
                 "mark": ["cleo"], "move": [[B_C, "msg", 0], [B_C, "back", 900, "back"]],
                 "notes": [["top", "a median of 6 rounds for 600 nodes", "mint"]]},
                {"say": "Each clerk also counts a heartbeat once a second. Then one morning, Cleo stops for a restart.",
                 "mark": ["cleo"]},
            ],
        },
        {   # chapter 4, part 4: a restart, generation beats version
            "part": 3,
            "title": "A new start date beats an old count",
            "chips": ["`generation` before each version", "Heartbeat 25 after the restart, not 157",
                      "A new node that lists itself as a seed"],
            "callout": ["warn", "Rule", "Never list a new node as its own seed: a seed does not bootstrap."],
            "show": BASE,
            "beats": [
                {"say": "Cleo stops cleanly, and her last line says shutdown. Anna and Ben mark her down within 1 ms.",
                 "voice": "Cleo stops cleanly, and her last line says shutdown. Anna and Ben mark her down within one millisecond.",
                 "mark": ["card"], "dim": ["cleo"], "set": {"card": {"rows": ["cass1 UN", "cass2 UN", "cass3 DN"]}},
                 "notes": [["right", "STATUS: shutdown", "plain"]]},
                {"say": "She comes back with heartbeat 25, where her old line says 157. By count alone, her old state wins.",
                 "voice": "She comes back with heartbeat twenty-five, where her old line says one hundred fifty-seven. By count alone, her old state wins.",
                 "mark": ["cleo"], "move": [[B_C, "msg", 0], [B_C, "back", 900, "back"]],
                 "set": {"card": {"rows": ["cass1 UN", "cass2 UN", "cass3 DN"]}},
                 "notes": [["right", "heartbeat 25, old line 157", "danger"]]},
                {"say": "So each line starts with a start date, the generation. A newer date wins, whatever the count.",
                 "mark": ["card"], "set": {"card": {"rows": LIST}},
                 "notes": [["top", "generation 1797777847, not 1797777700", "mint"]]},
                {"say": "A new clerk asks a seed, Anna, for the list. A seed copies no data, so a new clerk is never a seed.",
                 "mark": ["anna"],
                 "notes": [["left", "the seed: cass1", "plain"]]},
                {"say": "But what if Cleo goes quiet with no goodbye?",
                 "mark": ["cleo"]},
            ],
        },
        {   # chapter 5, part 5: phi
            "part": 4,
            "title": "Phi passes 8 after about 20 s of silence",
            "chips": ["`phi_convict_threshold`: 8", "DOWN after 19.5 to 20.3 s",
                      "A fixed timeout marks healthy nodes down"],
            "show": BASE + ["gauge"],
            "set": {"card": {"rows": LIST}, "gauge": {"value": 0.05}},
            "beats": [
                {"say": "Cleo freezes with no goodbye. Frozen, dead or cut off, she sounds the same: silent.",
                 "mark": ["cleo"], "dim": ["cleo"], "links": {B_C: "dashed"}},
                {"say": "A fixed timeout fails, because the gaps between calls vary.",
                 "mark": ["gauge"], "dim": ["cleo"], "links": {B_C: "dashed"}},
                {"say": "So each clerk learns the usual gap from the last 1,000 calls. Phi grows with the silence.",
                 "voice": "So each clerk learns the usual gap from the last one thousand calls. Phi grows with the silence.",
                 "mark": ["gauge"], "dim": ["cleo"], "links": {B_C: "dashed"}, "set": {"gauge": {"value": 0.5}},
                 "notes": [["top", "phi of cass3: about 0.42 more a second", "plain"]]},
                {"say": "At phi 8, a healthy clerk is this quiet 1 time in 100 million. Anna marks Cleo down after about 20 s.",
                 "voice": "At phi eight, a healthy clerk is this quiet one time in one hundred million. Anna marks Cleo down after about twenty seconds.",
                 "mark": ["anna"], "dim": ["cleo"], "links": {B_C: "dashed"}, "set": {"gauge": {"value": 0.9},
                 "card": {"rows": ["cass1 UN", "cass2 UN", "cass3 DN"]}},
                 "notes": [["top", "is now DOWN: 19.5, 19.8, 20.3 s", "danger"]]},
                {"say": "In the code, this is the phi accrual failure detector. Down is not gone, so where does the next write go?",
                 "mark": ["gauge"], "dim": ["cleo"], "links": {B_C: "dashed"}, "set": {"gauge": {"value": 0.9},
                 "card": {"rows": ["cass1 UN", "cass2 UN", "cass3 DN"]}}},
            ],
        },
        {   # chapter 6, part 6: one QUORUM write; back to the first scene
            "part": 5,
            "title": "Two of three confirm, and Ben answers",
            "chips": ["`CONSISTENCY QUORUM`", "Answer after 28 ms, before cass3 gets it",
                      "Two nodes can disagree about who is up"],
            "callout": ["insight", "Rule", "Before you act on a DN line, ask a second node."],
            "show": BASE,
            "set": {"card": {"rows": LIST}},
            "beats": [
                {"say": "Cleo is back, and your app sends the same write again. `QUORUM` of 3 needs 2.",
                 "voice": "Cleo is back, and your app sends the same write again. Quorum of three needs two.",
                 "mark": ["ben"], "move": [[APP_B, "req", 0]],
                 "notes": [["top", "QUORUM of 3 needs 2", "plain"]]},
                {"say": "Ben writes his copy and sends the change to Anna and Cleo. Anna confirms first.",
                 "mark": ["anna"], "move": [[B_A, "msg", 0], [B_C, "msg", 0], [B_A, "back", 900, "back"]]},
                {"say": "With two copies, Ben answers your app after 28 ms. Cleo gets the change after that.",
                 "voice": "With two copies, Ben answers your app after twenty-eight milliseconds. Cleo gets the change after that.",
                 "mark": ["ben"], "move": [[APP_B, "back", 0, "back"]],
                 "notes": [["top", "Request complete: 28 ms", "mint"]]},
                {"say": "With Cleo stopped, a write at `ALL` fails at once, and `QUORUM` succeeds.",
                 "voice": "With Cleo stopped, a write at all fails at once, and quorum succeeds.",
                 "mark": ["ben"],
                 "notes": [["top", "ALL: required 3, alive 2", "danger"]]},
                {"say": "Two staff lists can disagree for a second. In your code, ask a second node before you act on a DN line.",
                 "voice": "Two staff lists can disagree for a second. In your code, ask a second node before you act on a D N line.",
                 "mark": ["card"]},
            ],
        },
    ],
}
