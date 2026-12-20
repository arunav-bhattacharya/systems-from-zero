"""The stage of lesson dist-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your club room, on the evening that the club elects its chair with paper ballots (the election of the
   nodes n1, n2 and n3 for term 1). A winner needs 2 of the 3 votes.
2. The people: Anna and Nina, the two candidates (n1 and n3), and Ben, the member who votes for the first one who asks
   (n2).
3. The stake: two chairs. Anna votes, faints, forgets her vote and votes again, so Anna and Nina both win (the explorer:
   two leaders after 6 steps).
4. The search: one ballot, from near: when does the member write down that the ballot went in?
5. The first fix: a tick in the register before the ballot goes in (the vote on disk before the reply). It keeps one
   chair, but a count can stall when Ben goes home, and a timeout is only a bet about time.
6. The turn: name the faults first. Safety must hold in each run; a timeout may only cost a round. A liar needs four
   members, and a check number on each line catches a smudge but not a wrong sum.
7. The return: the club room again, with one chair and a register whose lines carry a check. In your code: which
   faults does your proof list?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the club election of the `analogy` of
the lesson, a daily scene that is nearest to an election. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The ballot box stands in the middle. Anna and Nina, the
two candidates, are a mirror pair at the front; Ben and the fourth member are a mirror pair at the back. Each member has
a link to the box (u = 0 or v = 0). The register stands on the centre line at the front, and the clock on the centre
line at the back.
"""

AX, NX, BX, FX = "ax", "nx", "bx", "fx"   # Anna, Nina, Ben and the fourth member to the ballot box

ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
NINA = {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "medium", "hair": "#3b2a20"}
BEN = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
ALL = ["box", "anna", "nina", "ben", "register"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric club room. A ballot box stands in the middle. Anna and Nina, the two candidates, stand at the "
           "front left and front right, and Ben stands at the back left. A register book lies at the front, and a "
           "clock stands at the back. Later, a fourth member stands at the back right.",
    "legend": [["a ballot or a request for a vote", "msg"], ["a verdict that is not true", "poison"]],
    "view": {"wide": [-350, -190, 700, 380], "phone": [-170, -176, 340, 400]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -154]},
        "left": {"wide": [-232, 34], "phone": [0, 168]},
        "right": {"wide": [232, 34], "phone": [0, 198]},
    },
    "things": {
        "box": {"kind": "BallotBox", "at": [0, 0], "phone": [0, 0], "name": "Ballot box"},
        "anna": {"kind": "Person", "at": [0, -9], "phone": [0, -8], "name": "Anna", "opts": ANNA},
        "nina": {"kind": "Person", "at": [9, 0], "phone": [8, 0], "name": "Nina", "opts": NINA},
        "ben": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Ben", "opts": BEN},
        "fourth": {"kind": "Person", "at": [0, 9], "phone": [0, 8], "name": "Fourth",
                   "opts": {"role": "person", "shirt": "purple", "face": "left", "hold": "none", "skin": "light",
                            "hair": "#a0703c"}},
        "register": {"kind": "Ledger", "at": [8, -8], "phone": [7, -7], "name": "Register", "opts": {"rows": 0}},
        "clock": {"kind": "AlarmClock", "at": [-6, 6], "phone": [-5, 5], "name": "Clock"},
    },
    "links": {
        AX: ["anna", "box", {"heads": "both"}],
        NX: ["nina", "box", {"heads": "both"}],
        BX: ["ben", "box", {"heads": "both"}],
        FX: ["fourth", "box", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a proof holds only for its faults
            "part": 0,
            "title": "A forgetful member makes two chairs",
            "chips": ["A vote kept in memory only", "n1 restarts and votes again", "Two leaders after 6 steps"],
            "show": ALL,
            "links": {FX: "hide"},
            "beats": [
                {"say": "Your club elects its chair with paper ballots. Anna and Nina stand, and 2 of 3 votes win.",
                 "voice": "Your club elects its chair with paper ballots. Anna and Nina stand, and two of three votes win.",
                 "mark": ["box"],
                 "notes": [["top", "a winner needs 2 of 3 votes", "sand"]]},
                {"say": "Each member votes once, so two winners need 4 votes. Only 3 exist, if each member remembers.",
                 "voice": "Each member votes once, so two winners need four votes. Only three exist, if each member remembers.",
                 "mark": ["box"]},
                {"say": "Anna votes for herself, and Ben votes for Anna. Then Anna faints and forgets her vote.",
                 "mark": ["anna"], "move": [[AX, "msg", 0], [BX, "msg", 700]],
                 "notes": [["left", "Anna: 2 votes, then a restart", "plain"]]},
                {"say": "She votes again, for Nina, so Nina also has 2. The lab explorer found this after 6 steps.",
                 "voice": "She votes again, for Nina, so Nina also has two. The lab explorer found this after six steps.",
                 "mark": ["anna", "nina"], "move": [[AX, "msg", 0], [NX, "msg", 600]],
                 "notes": [["top", "two chairs after 6 steps", "danger"]]},
                {"say": "So each member ticks the register before the ballot goes in. In the code, the vote goes to disk first.",
                 "mark": ["register"], "set": {"register": {"rows": 3}},
                 "notes": [["top", "the vote on disk before the reply", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: safety and liveness
            "part": 1,
            "title": "No second chair, but a count can stall",
            "chips": ["Safety and liveness", "Crash-stop: 144 states, 5 stuck", "Two leaders cannot be undone"],
            "show": ALL,
            "set": {"register": {"rows": 3}},
            "links": {FX: "hide"},
            "beats": [
                {"say": "With the register, the club never gets a second chair. That is safety: nothing bad ever happens.",
                 "mark": ["register"],
                 "notes": [["top", "safety: one chair in all 268 states", "mint"]]},
                {"say": "But one evening, Ben goes home before he votes. Anna and Nina each wait for his ballot forever.",
                 "mark": ["ben"], "dim": ["ben"], "move": [[AX, "msg", 0], [NX, "msg", 300]],
                 "notes": [["left", "Anna waits", "plain"], ["right", "Nina waits", "plain"]]},
                {"say": "In the code, the crash-stop election had 144 states, and 5 were stuck. That is a liveness failure.",
                 "voice": "In the code, the crash-stop election had one hundred forty-four states, and five were stuck. That is a liveness failure.",
                 "mark": ["anna", "nina"], "dim": ["ben"],
                 "notes": [["top", "liveness: 5 of 144 states stuck", "danger"]]},
                {"say": "A stuck count can still end later. A second chair acts at once, and nothing undoes it.",
                 "mark": ["box"], "dim": ["ben"]},
                {"say": "So a member who waits too long starts a new round. But how long is too long?",
                 "mark": ["clock"], "add": ["clock"], "dim": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: timing models, FLP and timeouts
            "part": 2,
            "title": "A timeout may stall, never split",
            "chips": ["The partially synchronous model", "Raft: a random 150 to 300 ms", "A timeout that guards safety"],
            "callout": ["warn", "Rule", "Use a timeout only in a design that is safe without it."],
            "show": ALL + ["clock"],
            "set": {"register": {"rows": 3}},
            "links": {FX: "hide"},
            "beats": [
                {"say": "In the club, everybody sees the clock. A node cannot tell a dead member from a slow one.",
                 "mark": ["clock"],
                 "notes": [["top", "dead or slow: nothing tells them apart", "danger"]]},
                {"say": "Fischer, Lynch and Paterson proved it in 1985. With no limits on time, consensus can fail to finish.",
                 "voice": "Fischer, Lynch and Paterson proved it in nineteen eighty-five. With no limits on time, consensus can fail to finish.",
                 "mark": ["box"]},
                {"say": "So each member waits a random time. In the code, Raft picks 150 to 300 ms.",
                 "voice": "So each member waits a random time. In the code, Raft picks one hundred fifty to three hundred milliseconds.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}},
                 "notes": [["top", "a wrong timeout costs one more round", "mint"]]},
                {"say": "On November 2, 2020, a switch failed in part. The etcd cluster stayed read-only until it recovered.",
                 "voice": "On November second, twenty twenty, a switch failed in part. The etcd cluster stayed read-only until it recovered.",
                 "mark": ["box"],
                 "notes": [["top", "etcd stalled, and never disagreed", "plain"]]},
                {"say": "It stalled, and never disagreed with itself. What if a member lies?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 4, part 4: Byzantine faults, one liar takes four
            "part": 3,
            "title": "One liar needs four members",
            "chips": ["Byzantine faults: 3f + 1 nodes", "3 nodes broke in 16 rounds or fewer",
                      "A bug lies the same way four times"],
            "show": ALL + ["clock"],
            "set": {"register": {"rows": 3}},
            "links": {FX: "hide"},
            "beats": [
                {"say": "Nina, now the chair, sends her verdict to Anna and Ben. They tell each other what she said.",
                 "mark": ["nina"], "move": [[NX, "msg", 0], [AX, "msg", 700, "back"], [BX, "msg", 700, "back"]],
                 "notes": [["right", "the verdict: APPROVE", "plain"]]},
                {"say": "Ben lies, and tells Anna the opposite. Or Nina lies, and tells each member a different verdict.",
                 "mark": ["ben", "nina"], "move": [[BX, "poison", 0], [AX, "poison", 700, "back"]],
                 "notes": [["left", "Anna: APPROVE and DECLINE", "danger"]]},
                {"say": "Anna hears the same in both worlds. With 3 nodes, each tie rule broke in 16 rounds or fewer.",
                 "voice": "Anna hears the same in both worlds. With three nodes, each tie rule broke in sixteen rounds or fewer.",
                 "mark": ["anna"],
                 "notes": [["top", "3 nodes: each tie rule broke", "danger"]]},
                {"say": "A fourth member joins, and one liar spoils one verdict at most. In the code, f liars need 3f + 1 nodes.",
                 "voice": "A fourth member joins, and one liar spoils one verdict at most. In the code, f liars need three f plus one nodes.",
                 "mark": ["fourth"], "add": ["fourth"], "links": {FX: "solid"},
                 "notes": [["top", "4 nodes: all 40 rounds held", "mint"]]},
                {"say": "But an honest member can misread a ballot. Who checks the paper?",
                 "mark": ["register"], "remove": ["fourth"], "links": {FX: "hide"}},
            ],
        },
        {   # chapter 5, part 5: small lies, and the checks that catch them
            "part": 4,
            "title": "A check number guards bytes, not sums",
            "chips": ["A CRC-32C with each record", "A word swap passes the Internet checksum",
                      "A wrong amount passes both checksums"],
            "show": ALL + ["clock"],
            "set": {"register": {"rows": 3}},
            "links": {FX: "hide"},
            "beats": [
                {"say": "Each register line now carries a check number: in the code, a CRC-32C.",
                 "voice": "Each register line now carries a check number: in the code, a C R C thirty-two C.",
                 "mark": ["register"], "set": {"register": {"rows": 4}},
                 "notes": [["top", "a check number on each line", "sand"]]},
                {"say": "The record `pay-7731` holds 40.00 EUR. A flipped bit makes 50.00 EUR, and both catch it.",
                 "voice": "The record pay seven seven three one holds forty euros. A flipped bit makes fifty, and both catch it.",
                 "mark": ["register"], "set": {"register": {"rows": 4}},
                 "notes": [["left", "a bit flip: both caught", "mint"]]},
                {"say": "Two swapped words make 4,000.00 EUR. The Internet checksum misses it, and CRC-32C catches it.",
                 "voice": "Two swapped words make four thousand euros. The Internet checksum misses it, and the C R C catches it.",
                 "mark": ["register"], "set": {"register": {"rows": 4}},
                 "notes": [["left", "word swap: Internet sum missed", "danger"]]},
                {"say": "A wrong amount from before the check passes both. A limit of 5,000.00 EUR catches it.",
                 "voice": "A wrong amount from before the check passes both. A limit of five thousand euros catches it.",
                 "mark": ["register"], "set": {"register": {"rows": 4}},
                 "notes": [["right", "wrong at source: limit caught it", "mint"]]},
                {"say": "Back in the club, one chair stands. In your code, which faults does your proof list?",
                 "mark": ["box"], "set": {"register": {"rows": 4}}},
            ],
        },
    ],
}
