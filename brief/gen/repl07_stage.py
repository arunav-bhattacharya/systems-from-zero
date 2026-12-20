"""The stage of lesson repl-07: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/repl07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your card app keeps the balance of account A-1001 in the coffee shop notebook of the lesson on one
   leader, copied at three branches, and now with no head clerk. You phone each new line to all three.
2. The people: Anna (cass1), Ben (cass2) and Nina (cass3) keep the three copies. You make each call through the
   coordinator.
3. The stake: wait for all three, and one closed branch stops each write. Wait for one, and a read at another branch
   can miss the write.
4. The search: one balance, from near: which branches wrote the line, and which branches a read asks.
5. The first fix that fails: wait for one and ask one (cqlsh starts at ONE). A read can be old, and a read at ALL
   fails with Unavailable when one branch is closed.
6. The turn: wait for two and ask two (R + W > N): one branch is in both groups. A note on the door (a hint), read
   repair and a tree of hashes bring a stale copy back.
7. The return: a write at ALL times out and still stays (3000). The next morning you read and write at QUORUM, with
   one key for each payment. In your code: what does your client do after a timeout?

The picture is the analogy of the lesson (brief/retrofit/repl-07.md and the key "analogy"): the coffee shop notebook at
three branches with no head clerk, the phone call, and a note on the door for a hint. Each desk sign shows the balance
of A-1001 in that copy. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The coordinator (the phone line) is in the middle of the
floor. Anna (front left) and Nina (front right) are a mirror pair, Ben (back left) and you (back right) are a second
mirror pair. Each one has a link to the phone line. The door with the hint for Nina stands on the centre line at the front.
"""

Y_T, T_A, T_B, T_N = "yt", "ta", "tb", "tn"   # you to the coordinator, the coordinator to each branch

BASE = ["tel", "you", "anna", "ben", "nina"]


def desk(sign, bad=False, sleep=False):
    return {"sign": sign, "bad": bad, "sleep": sleep}


ALL7 = {"anna": desk("7000"), "ben": desk("7000"), "nina": desk("7000")}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor with a telephone on a small table in the middle: the coordinator. Three desks stand "
           "around it, each with a clerk and a sign with a balance. Ben is at the back left, Anna at the front left and "
           "Nina at the front right. You stand at the back right with a phone. A line joins each one to the telephone. "
           "Later a door with a parcel for Nina stands at the front.",
    "legend": [["your request", "req"], ["a line sent to a branch", "msg"], ["an answer from a branch", "back"],
               ["a repair write", "write"]],
    "view": {"wide": [-350, -170, 700, 380], "phone": [-170, -206, 340, 460]},
    "slots": {
        "top": {"wide": [0, -148], "phone": [0, -184]},
        "left": {"wide": [-232, 172], "phone": [0, 196]},
        "right": {"wide": [232, 172], "phone": [0, 224]},
    },
    "things": {
        "tel": {"kind": "Telephone", "at": [0, 0], "phone": [0, 0], "name": "Coordinator", "tag": "over"},
        "you": {"kind": "Person", "at": [0, 10], "phone": [0, 7], "name": "You", "tag": "over",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "medium",
                         "hair": "#2b211c"}},
        "anna": {"kind": "ServiceDesk", "at": [0, -10], "phone": [0, -7], "name": "Anna, cass1",
                 "opts": {"sign": "7000", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [-10, 0], "phone": [-7, 0], "name": "Ben, cass2", "tag": "over",
                "opts": {"sign": "7000", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "nina": {"kind": "ServiceDesk", "at": [10, 0], "phone": [7, 0], "name": "Nina, cass3",
                 "opts": {"sign": "7000", "skin": "light", "hair": "#a0703c"}},
        "door": {"kind": "FrontDoor", "at": [7, -7], "phone": [5, -5], "name": "Hint for Nina",
                 "opts": {"open": False, "parcel": True}},
    },
    "links": {
        Y_T: ["you", "tel", {"heads": "both"}],
        T_A: ["tel", "anna", {"heads": "both"}],
        T_B: ["tel", "ben", {"heads": "both"}],
        T_N: ["tel", "nina", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: three copies and no leader
            "part": 0,
            "title": "No head clerk: you call all three",
            "chips": ["N = 3: send to all, answer after W", "3 Cassandra nodes `UN`, each owns 100.0%",
                      "W = 3 stops when one node is down"],
            "show": BASE,
            "set": ALL7,
            "beats": [
                {"say": "Your card app keeps account A-1001 at three branches, and no branch is the head clerk.",
                 "voice": "Your card app keeps account A one zero zero one at three branches, and no branch is the head clerk.",
                 "mark": ["tel"],
                 "notes": [["top", "leaderless: any node can coordinate", "plain"]]},
                {"say": "You phone each new line to all three. In the code, each branch is a replica, and N = 3.",
                 "voice": "You phone each new line to all three. In the code, each branch is a replica, and N is three.",
                 "mark": ["you"], "move": [[Y_T, "req", 0], [T_A, "msg", 700], [T_B, "msg", 700], [T_N, "msg", 700]],
                 "notes": [["top", "N = 3 replicas", "sand"]]},
                {"say": "Wait for all three, and one closed branch stops each write.",
                 "mark": ["nina"], "set": {"nina": desk("7000", sleep=True)},
                 "move": [[T_A, "back", 0, "back"], [T_B, "back", 200, "back"]],
                 "notes": [["right", "W = 3: one node down, no write", "danger"]]},
                {"say": "Wait for one, and the write is fast. A read at another branch can miss it.",
                 "mark": ["anna", "ben"], "set": {"nina": desk("7000"), "ben": desk("7000", bad=True)},
                 "move": [[T_A, "back", 0, "back"]],
                 "notes": [["left", "W = 1: a read can be old", "danger"]]},
                {"say": "Each line carries the time of the call, and the newest wins. So how many must say written?",
                 "mark": ["tel"],
                 "notes": [["top", "last write wins on a read", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: R + W > N, quorums and consistency levels
            "part": 1,
            "title": "Two plus two is more than three",
            "chips": ["N = 3, W = 2, R = 2: `QUORUM`", "One down: `ALL` fails with `Unavailable`",
                      "Two down: `QUORUM` fails, `ONE` works"],
            "callout": ["insight", "Rule", "Choose R and W so that R + W > N."],
            "show": BASE,
            "set": ALL7,
            "beats": [
                {"say": "Wait for two branches, and ask two on each read. Two plus two is four, and four do not fit in three.",
                 "mark": ["tel"], "move": [[Y_T, "req", 0], [T_A, "msg", 600], [T_B, "msg", 600],
                                           [T_A, "back", 1400, "back"], [T_B, "back", 1400, "back"]],
                 "notes": [["top", "W = 2, R = 2: R + W > 3", "mint"]]},
                {"say": "So one branch is in both groups, and it has the write. That is a quorum.",
                 "mark": ["ben"],
                 "notes": [["left", "a quorum: 2 of 3", "sand"]]},
                {"say": "Then Nina closes. A write at `ONE` and a read at `QUORUM` still find 7000.",
                 "voice": "Then Nina closes. A write at level one and a read at quorum still find seven thousand.",
                 "mark": ["anna", "ben"], "set": {"nina": desk("7000", sleep=True)},
                 "move": [[T_A, "back", 0, "back"], [T_B, "back", 0, "back"]],
                 "notes": [["top", "cass3 down: QUORUM reads 7000", "mint"]]},
                {"say": "A read at `ALL` fails at once with `Unavailable`: the coordinator did not try.",
                 "voice": "A read at level all fails at once as unavailable: the coordinator did not try.",
                 "mark": ["tel"], "set": {"nina": desk("7000", sleep=True)},
                 "notes": [["top", "ALL: Unavailable, 3 required, 2 alive", "danger"]]},
                {"say": "`cqlsh` starts at `ONE`, so choose. And what does Nina miss while she is closed?",
                 "voice": "The shell starts at level one, so choose. And what does Nina miss while she is closed?",
                 "mark": ["nina"], "set": {"nina": desk("7000", sleep=True)},
                 "notes": [["right", "cqlsh starts at ONE: R = 1, W = 1", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: hints, read repair and anti-entropy
            "part": 2,
            "title": "A note on the door, then a repair",
            "chips": ["`max_hint_window: 3h`, digests, Merkle trees", "Stale `7000`, then `4000` after the repair",
                      "Past `gc_grace_seconds`, a delete comes back"],
            "show": BASE,
            "set": {"anna": desk("4000"), "ben": desk("4000"), "nina": desk("7000", sleep=True)},
            "beats": [
                {"say": "The coordinator keeps Nina's lines as a note on her door. In the code, that is a hint.",
                 "mark": ["door"], "add": ["door"],
                 "notes": [["right", "a hint: kept for 3 hours at most", "sand"]]},
                {"say": "Nina opens again and reads the note, so she has both missed writes.",
                 "mark": ["nina"], "remove": ["door"], "set": {"nina": desk("4000")},
                 "notes": [["right", "A-1001 7000, A-2002 6900: caught up", "mint"]]},
                {"say": "With hints off, Nina keeps the old 7000. A read at `QUORUM` sees a digest mismatch and writes back 4000.",
                 "voice": "With hints off, Nina keeps the old seven thousand. A read at quorum sees the hashes differ, and writes back four thousand.",
                 "mark": ["nina"], "set": {"nina": desk("4000")},
                 "move": [[T_N, "back", 0, "back"], [T_A, "back", 0, "back"], [T_N, "write", 1500]],
                 "notes": [["right", "read repair: 7000 becomes 4000", "mint"]]},
                {"say": "For rows that nobody reads, branches compare trees of hashes.",
                 "mark": ["anna", "nina"], "set": {"nina": desk("4000")},
                 "notes": [["top", "anti-entropy: nodetool repair, on a schedule", "plain"]]},
                {"say": "A branch that misses a delete for 10 days can bring the row back. And a write that half works?",
                 "voice": "A branch that misses a delete for ten days can bring the row back. And a write that half works?",
                 "mark": ["ben"], "set": {"nina": desk("4000")},
                 "notes": [["top", "gc_grace_seconds = 864000: 10 days", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: where R + W > N does not protect you; back to the first scene
            "part": 3,
            "title": "A timed-out write still stays",
            "chips": ["`Unavailable`: not tried; `WriteTimeout`: unknown", "Write 3000 at `ALL` fails, `ONE` reads 3000",
                      "Concurrent writes: one is lost, no error"],
            "callout": ["warn", "Rule", "Treat a timeout as possibly done, and make the retry idempotent."],
            "show": BASE,
            "set": {"anna": desk("4000"), "ben": desk("4000"), "nina": desk("4000")},
            "beats": [
                {"say": "Nina's branch freezes, but the others still think that it is open.",
                 "mark": ["nina"], "set": {"nina": desk("4000", sleep=True)}},
                {"say": "You write 3000 at `ALL`. It fails with `WriteTimeout`: 3 required, 2 received.",
                 "voice": "You write three thousand at level all. It fails with a write timeout: three required, two received.",
                 "mark": ["you"], "set": {"nina": desk("4000", sleep=True), "anna": desk("3000"), "ben": desk("3000")},
                 "move": [[Y_T, "req", 0], [T_A, "msg", 600], [T_B, "msg", 600], [T_N, "msg", 600], [Y_T, "back", 2000, "back"]],
                 "notes": [["top", "write_request_timeout: 2000ms", "danger"]]},
                {"say": "Then a read at `ONE` returns 3000. The write failed and still stays on two branches.",
                 "voice": "Then a read at level one returns three thousand. The write failed and still stays on two branches.",
                 "mark": ["anna", "ben"], "set": {"nina": desk("4000", sleep=True), "anna": desk("3000"), "ben": desk("3000")},
                 "move": [[T_A, "back", 0, "back"]],
                 "notes": [["left", "failed, and kept: 3000", "danger"]]},
                {"say": "So a timeout means tried, result unknown. Retry with the same request key.",
                 "mark": ["tel"], "set": {"nina": desk("4000", sleep=True), "anna": desk("3000"), "ben": desk("3000")},
                 "notes": [["top", "Unavailable: not tried; timeout: unknown", "plain"]]},
                {"say": "Next morning, you read and write the balance at `QUORUM`, with one key for each payment. What does your client do after a timeout?",
                 "voice": "Next morning, you read and write the balance at quorum, with one key for each payment. What does your client do after a timeout?",
                 "mark": ["you"], "set": {"anna": desk("3000"), "ben": desk("3000"), "nina": desk("3000")},
                 "move": [[Y_T, "req", 0], [T_A, "msg", 600], [T_B, "msg", 600], [T_A, "back", 1400, "back"], [T_B, "back", 1400, "back"]],
                 "notes": [["top", "QUORUM, and an idempotent retry", "mint"]]},
            ],
        },
    ],
}
