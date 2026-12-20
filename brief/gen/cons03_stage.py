"""The stage of lesson cons-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your booking service keeps the coffee shop notebook copied at three branches. Anna, the head clerk,
   numbers each request, and each branch applies the lines in number order. Six customers race for seat 12A.
2. The people: Anna, the head clerk (the sequencer); Ben and Nina, two clerks who each try to take over.
3. The stake: Anna falls ill, and nothing gets a number. If a second head clerk starts while Anna is only slow, two
   branches see two different lines number 8.
4. The search: what the clerks must agree on, and the problems that are the same problem: consensus, compare-and-set,
   a log, atomic commit.
5. The first fix that fails: give up after 20 ms and call again at once. Ben and Nina cancel each other, and 1 run of
   1,000 decides. Clerks that ignore or forget promises choose two values.
6. The turn: Paxos. Each branch writes its promise first; any two majorities share one branch, so a later caller hears
   the chosen value and keeps it. A random wait and a long enough timeout let a run finish.
7. The return: the next morning Ben is the stable head clerk, and each new line needs one round trip to a majority.
   In your code: is your failover consensus, or a heartbeat and a timeout?

The picture is the analogy of the lesson (brief/retrofit/cons-03.md and the key "analogy"): the coffee shop notebook
copied at three branches, a head clerk who numbers each line, and the two notes of each branch clerk (the highest
ballot promised, the last line written), which the desk signs show. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The clerk who makes the calls (Anna, Ben or Nina, one at
a time) stands in the middle of the floor, with Anna's notebook behind on the centre line. Branch 1 and branch 2 are a
mirror pair at the back, with links along v = 0 and u = 0. Branch 3 stands on the centre line at the front; its link
bends once.
"""

ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium", "hair": "#2b211c"}
BEN = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
NINA = {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light", "hair": "#6b4a2e"}

CALLERS = ("anna", "ben", "nina")
DESKS = ("b1", "b2", "b3")
LINKS = {f"{c}-{d}": [c, d, {"heads": "both"}] for c in CALLERS for d in DESKS}


def to_all(who, kind, delay=0, back=False, gap=250):
    """A call from the clerk in the middle to each branch, or the answers back."""
    return [[f"{who}-{d}", kind, delay + i * gap] + (["back"] if back else []) for i, d in enumerate(DESKS)]


def desk(sign, k, **o):
    looks = {"b1": {"skin": "mid", "hair": "#3b2a20"}, "b2": {"skin": "light", "hair": "#a0703c", "bun": True},
             "b3": {"skin": "medium", "hair": "#2b211c", "glasses": True}}[k]
    return dict(looks, sign=sign, sleep=o.get("sleep", False), bad=o.get("bad", False))


def signs(a, b, c, **o):
    return {"b1": desk(a, "b1", **o.get("o1", {})), "b2": desk(b, "b2", **o.get("o2", {})),
            "b3": desk(c, "b3", **o.get("o3", {}))}


BASE = ["book", "b1", "b2", "b3"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. One clerk stands in the middle of the floor, with the open notebook behind. "
           "Three branch desks stand round the clerk. Branches 1 and 2 are at the back, "
           "and branch 3 is at the front. A link joins the clerk to each desk, and each desk sign shows the notes "
           "of its clerk.",
    "legend": [["a numbered line or a call", "msg"], ["the answer of a branch", "back"]],
    "view": {"wide": [-350, -186, 700, 364], "phone": [-170, -218, 340, 412]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -196]},
        "left": {"wide": [-218, 112], "phone": [0, 146]},
        "right": {"wide": [218, 112], "phone": [0, 177]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-8, 8], "phone": [-6, 6], "name": "Anna's notebook", "tag": "over",
                 "opts": {"rows": 4, "fresh": False}},
        "anna": {"kind": "Person", "at": [-2, 2], "phone": [-1, 1], "name": "Anna, head clerk", "tag": "over", "opts": ANNA},
        "ben": {"kind": "Person", "at": [-2, 2], "phone": [-1, 1], "name": "Ben", "tag": "over", "opts": BEN},
        "nina": {"kind": "Person", "at": [-2, 2], "phone": [-1, 1], "name": "Nina", "tag": "over", "opts": NINA},
        "b1": {"kind": "ServiceDesk", "at": [-11, 2], "phone": [-8, 1], "name": "Branch 1", "opts": desk("", "b1")},
        "b2": {"kind": "ServiceDesk", "at": [-2, 11], "phone": [-1, 8], "name": "Branch 2", "opts": desk("", "b2")},
        "b3": {"kind": "ServiceDesk", "at": [6, -6], "phone": [5, -5], "name": "Branch 3", "opts": desk("", "b3")},
    },
    "links": LINKS,
    "steps": [
        {   # chapter 1, part 1: same commands, same order
            "part": 0,
            "title": "One numbered log keeps the copies equal",
            "chips": ["`LogDemo`: a sequencer, three copies", "Each copy gives seat 12A to `c2`",
                      "A crashed sequencer numbers nothing"],
            "show": BASE + ["anna"],
            "set": signs("", "", ""),
            "beats": [
                {"say": "Your booking service keeps the coffee shop notebook at three branches. Six customers race for seat 12A.",
                 "voice": "Your booking service keeps the coffee shop notebook at three branches. Six customers race for seat twelve A.",
                 "mark": ["book"],
                 "notes": [["top", "six customers, one seat: 12A", "sand"]]},
                {"say": "Anna, the head clerk, numbers each request, and each branch applies them in order.",
                 "mark": ["anna"], "set": {"book": {"rows": 5, "fresh": True}},
                 "move": to_all("anna", "msg"),
                 "notes": [["top", "the sequencer numbers, the copies follow", "plain"]]},
                {"say": "`c5` sent first, at 1 ms, but `c2` reached Anna first. Each copy gives the seat to `c2`.",
                 "voice": "C five sent first, at one millisecond, but C two reached Anna first. Each copy gives the seat to C two.",
                 "mark": ["b1", "b2"], "set": signs("12A: c2", "12A: c2", "12A: c2"),
                 "notes": [["top", "each copy: c2 c5 c1 c3 c4 c6", "mint"]]},
                {"say": "In the code, reads that skip the log were stale in 2 of 200 histories. Through it: 0 of 200.",
                 "voice": "In the code, reads that skip the log were stale in two of two hundred histories. Through it: zero of two hundred.",
                 "mark": ["book"], "set": signs("12A: c2", "12A: c2", "12A: c2")},
                {"say": "Then Anna falls ill, and nothing gets a number. Who decides line 8?",
                 "voice": "Then Anna falls ill, and nothing gets a number. Who decides line eight?",
                 "mark": ["anna"], "dim": ["anna"], "set": signs("12A: c2", "12A: c2", "12A: c2"),
                 "notes": [["top", "no sequencer: who decides line 8?", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: consensus in many disguises
            "part": 1,
            "title": "Agree on one value, and get the rest",
            "chips": ["Consensus, compare-and-set, a log", "Agreement, validity, termination",
                      "Plain registers cannot do it"],
            "show": BASE + ["ben"],
            "set": signs("", "", ""),
            "beats": [
                {"say": "The clerks need consensus: each clerk can propose a value, and all decide the same one.",
                 "mark": ["ben"], "move": to_all("ben", "msg"),
                 "notes": [["top", "agreement, validity, termination", "plain"]]},
                {"say": "One clerk alone can decide. But then a crash of that clerk leaves each other clerk waiting.",
                 "mark": ["ben"],
                 "notes": [["top", "no termination: everyone waits", "danger"]]},
                {"say": "In the code, each proposer calls `compareAndExchange(null, myValue)`. Exactly one call finds the register empty.",
                 "voice": "In the code, each proposer calls compare and exchange, from null to its own value. Exactly one call finds the register empty.",
                 "mark": ["b2"], "set": signs("", "line 8", ""), "move": [["ben-b2", "msg", 0], ["ben-b2", "back", 900, "back"]],
                 "notes": [["right", "one call wins: the value is decided", "mint"]]},
                {"say": "So compare-and-set gives consensus. One round of consensus for each position gives a log.",
                 "mark": ["book"], "set": signs("line 8", "line 8", "line 8"), "move": to_all("ben", "msg")},
                {"say": "Plain read and write registers have consensus number 1, so they cannot do it. Can the clerks always finish?",
                 "voice": "Plain read and write registers have consensus number one, so they cannot do it. Can the clerks always finish?",
                 "mark": ["ben"], "set": signs("line 8", "line 8", "line 8")},
            ],
        },
        {   # chapter 3, part 3: FLP, no promise to finish
            "part": 2,
            "title": "A slow clerk looks like an ill one",
            "chips": ["`PaxosDemo -Pargs=timing`", "20 ms timeout, retry at once: 1 of 1,000",
                      "Ben and Nina cancel each other"],
            "callout": ["warn", "Rule", "Timing can decide if you finish. It must never decide what you decide."],
            "show": BASE + ["ben"],
            "set": signs("", "", ""),
            "beats": [
                {"say": "Ben calls branch 1, and no answer comes. Is that clerk ill, or slow?",
                 "voice": "Ben calls branch one, and no answer comes. Is that clerk ill, or slow?",
                 "mark": ["b1"], "set": signs("", "", "", o1={"sleep": True}), "move": [["ben-b1", "msg", 0]]},
                {"say": "With no time limit, both look the same. In 1985, Fischer, Lynch and Paterson proved it: no method can promise to finish.",
                 "voice": "With no time limit, both look the same. In nineteen eighty-five, Fischer, Lynch and Paterson proved it: no method can promise to finish.",
                 "mark": ["b1"], "set": signs("", "", "", o1={"sleep": True}),
                 "notes": [["top", "FLP: no promise to finish", "danger"]]},
                {"say": "Ben and Nina want line 8. Each gives up after 20 ms and retries at once.",
                 "voice": "Ben and Nina want line eight. Each gives up after twenty milliseconds and retries at once.",
                 "mark": ["ben"], "move": to_all("ben", "msg"),
                 "notes": [["top", "a 20 ms timeout, a retry at once", "plain"]]},
                {"say": "The calls cancel each other, and 1 run of 1,000 decided. With a random wait first, 97 decided.",
                 "voice": "The calls cancel each other, and one run of one thousand decided. With a random wait first, ninety-seven decided.",
                 "mark": ["nina"], "add": ["nina"], "remove": ["ben"], "move": to_all("nina", "msg"),
                 "notes": [["top", "1 of 1,000, then 97 of 1,000", "danger"]]},
                {"say": "With a 60 ms timeout, each run decided, and none chose two values. What keeps it safe?",
                 "voice": "With a sixty millisecond timeout, each run decided, and none chose two values. What keeps it safe?",
                 "mark": ["nina"], "notes": [["top", "8,000 runs: never two values", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: Paxos, two phases, one overlap
            "part": 3,
            "title": "Two majorities always share one clerk",
            "chips": ["Prepare and promise, then accept", "Ben wants captured, Nina wants voided",
                      "Forgotten promises: two values in 36 runs"],
            "show": BASE + ["ben"],
            "set": signs("", "", ""),
            "beats": [
                {"say": "Ben sends prepare with ballot 1.1. Each branch writes its promise on disk, then answers.",
                 "voice": "Ben sends prepare with ballot one point one. Each branch writes its promise on disk, then answers.",
                 "mark": ["ben"], "set": signs("1.1", "1.1", "1.1"),
                 "move": to_all("ben", "msg") + to_all("ben", "back", 1200, True)},
                {"say": "Ben sends accept: line 8 says `pay-77` is captured. Branches 1 and 2 accept, so it is chosen.",
                 "voice": "Ben sends accept: line eight says pay seventy-seven is captured. Branches one and two accept, so it is chosen.",
                 "mark": ["b1", "b2"], "set": signs("1.1 cap", "1.1 cap", "1.1"),
                 "move": [["ben-b1", "msg", 0], ["ben-b2", "msg", 250]],
                 "notes": [["top", "a majority accepted: captured", "mint"]]},
                {"say": "Then Nina calls with ballot 2.2, for voided. Branches 2 and 3 promise.",
                 "voice": "Then Nina calls with ballot two point two, for voided. Branches two and three promise.",
                 "mark": ["nina"], "add": ["nina"], "remove": ["ben"], "set": signs("1.1 cap", "2.2 cap", "2.2"),
                 "move": [["nina-b2", "msg", 0], ["nina-b3", "msg", 250], ["nina-b2", "back", 1200, "back"], ["nina-b3", "back", 1450, "back"]],
                 "notes": [["top", "ballot 2.2 beats 1.1", "plain"]]},
                {"say": "Branch 2 is in both majorities, and it reports captured. So Nina must propose captured, not voided.",
                 "voice": "Branch two is in both majorities, and it reports captured. So Nina must propose captured, not voided.",
                 "mark": ["b2"], "set": signs("1.1 cap", "2.2 cap", "2.2 cap"),
                 "move": [["nina-b2", "msg", 0], ["nina-b3", "msg", 250]],
                 "notes": [["right", "the shared branch keeps the value", "mint"]]},
                {"say": "In `PaxosDemo`, branches that forget promises chose two values in 36 of 500 runs. What does safety cost?",
                 "voice": "In the Paxos demo, branches that forget promises chose two values in thirty-six of five hundred runs. What does safety cost?",
                 "mark": ["b2"], "set": signs("1.1 cap", "2.2 cap", "2.2 cap"),
                 "notes": [["top", "forgotten promises: 36 of 500 runs", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: what consensus costs; back to the first scene
            "part": 4,
            "title": "Each step waits for a majority",
            "chips": ["2f + 1 nodes, Multi-Paxos", "3 acceptors: 11.9 messages for one value",
                      "A heartbeat is not consensus"],
            "show": BASE + ["ben"],
            "set": signs("", "", ""),
            "beats": [
                {"say": "To survive one ill clerk, you need three branches. A fourth buys nothing: a majority of four is three.",
                 "mark": ["b1", "b2"],
                 "notes": [["top", "2f + 1: 3 survive 1 crash, 5 survive 2", "plain"]]},
                {"say": "One decision with 3 branches took 11.9 messages. With 7 branches, it took 27.9.",
                 "voice": "One decision with three branches took eleven point nine messages. With seven branches, it took twenty-seven point nine.",
                 "mark": ["ben"], "move": to_all("ben", "msg") + to_all("ben", "back", 1100, True),
                 "notes": [["top", "3: 11.9 messages, 7: 27.9", "plain"]]},
                {"say": "ZooKeeper took 21,000 writes a second with 3 servers, and 8,000 with 13.",
                 "voice": "ZooKeeper took twenty-one thousand writes a second with three servers, and eight thousand with thirteen.",
                 "mark": ["book"],
                 "notes": [["top", "writes: 21,000 a second, then 8,000", "danger"]]},
                {"say": "The next morning, Ben is the stable head clerk. After phase 1, each new line needs one round trip.",
                 "voice": "The next morning, Ben is the stable head clerk. After phase one, each new line needs one round trip.",
                 "mark": ["ben"], "set": {"book": {"rows": 6, "fresh": True}, **signs("line 8", "line 8", "line 8")},
                 "move": to_all("ben", "msg") + to_all("ben", "back", 1100, True),
                 "notes": [["top", "Multi-Paxos: phase 2 only", "mint"]]},
                {"say": "Each branch has the same line 8. Is your failover consensus, or a heartbeat and a timeout?",
                 "voice": "Each branch has the same line eight. Is your failover consensus, or a heartbeat and a timeout?",
                 "mark": ["book"], "set": signs("line 8", "line 8", "line 8")},
            ],
        },
    ],
}
