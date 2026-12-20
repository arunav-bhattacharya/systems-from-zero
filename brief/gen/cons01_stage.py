"""The stage of lesson cons-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your card app keeps the balance acct-1001 in the coffee shop notebook of the lesson on one leader,
   copied at two branches. You pay 30.00, and the balance goes from 100 to 70.
2. The people: Anna, the head clerk (the leader); Ben (f1) and Nina (f2) keep the two branch copies.
3. The stake: checkout heard "ok", then the ledger service reads at Nina's busy branch and gets 100. No copy is broken,
   and nobody sees an error.
4. The search: the bars of one history: who saw which value, and when. The checker says linearizable no, sequential yes.
5. The first fix that fails: a serializable database. A report on Nina's branch, 50 ms late, still reads 100; a lag of
   5 ms only makes the window shorter.
6. The turn: choose the promise for each read, and pay for it: in a cut, a branch must answer stale or refuse (CAP);
   on a quiet day, each wait for a second copy costs time (PACELC).
7. The return: the next morning the ledger reads with the promise that its job needs, and it gets 70. In your code:
   which promise does each read ask for? The defaults sit below linearizable.

The picture is the analogy of the lesson (brief/retrofit/cons-01.md and the key "analogy"): the coffee shop notebook
copied at branches, the same picture as repl-01 and repl-03 for copies of one log that lag. "Linearizable" is a branch
that phones the head clerk before it answers; read your writes is the bookmark of repl-03. Each desk sign shows the
balance in that copy. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's notebook and Anna are on the centre line at the
back. The two branch desks are a mirror pair with links along u = -4 and v = 4, and each branch copy lies behind its
desk. Checkout and the ledger service are a mirror pair in front (links along v = -7 and u = 7). The bookmark (step 2)
and the stopwatch (step 5) stand on the centre line at the front.
"""

A_B, A_N, C_B, L_N = "ab", "an", "cb", "ln"   # Anna to Ben, Anna to Nina, checkout to Ben, the ledger service to Nina

BASE = ["book", "anna", "ben", "nina", "cb_", "cn_", "co", "lg"]

ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium", "hair": "#2b211c"}


def desk(sign, who, sleep=False, bad=False):
    base = {"ben": {"skin": "deep", "hair": "#1f1a17", "glasses": True},
            "nina": {"skin": "light", "hair": "#6b4a2e", "bun": True}}[who]
    return dict(base, sign=sign, sleep=sleep, bad=bad)


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna, the head clerk, stands at the back in front of the open notebook. Two "
           "branch desks face her as a mirror pair: Ben on the left, Nina on the right. A copy of the notebook "
           "lies behind each desk. Each desk sign shows the balance in that copy. Checkout stands in front of Ben, and "
           "the ledger service stands in front of Nina.",
    "legend": [["a line that Anna copies to a branch", "msg"], ["a request of a service", "req"],
               ["an answer", "back"], ["a branch phones Anna first", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 392]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 118]},
        "right": {"wide": [218, -72], "phone": [0, 149]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-9, 9], "name": "Anna's notebook", "tag": "over",
                 "opts": {"rows": 3, "fresh": False}},
        "anna": {"kind": "Person", "at": [-4, 4], "phone": [-6, 6], "name": "Anna, head clerk", "opts": ANNA},
        "ben": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-6, -2], "name": "Ben, f1", "opts": desk("100", "ben")},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [2, 6], "name": "Nina, f2", "opts": desk("100", "nina")},
        "cb_": {"kind": "Ledger", "at": [-6, -11], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "cn_": {"kind": "Ledger", "at": [11, 6], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "co": {"kind": "Person", "at": [2, -7], "phone": [-1, -2], "name": "Checkout",
               "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "light",
                        "hair": "#a0703c"}},
        "lg": {"kind": "Person", "at": [7, -2], "phone": [2, 1], "name": "Ledger",
               "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "laptop", "skin": "mid",
                        "hair": "#3b2a20"}},
        "mark": {"kind": "Bookmark", "at": [4, -4], "phone": [0, 0], "name": "Bookmark", "opts": {"text": ""}},
        "watch": {"kind": "Stopwatch", "at": [4, -4], "phone": [0, 0], "name": "Stopwatch", "opts": {"value": 0.1}},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "both"}],
        A_N: ["anna", "nina", {"heads": "both"}],
        C_B: ["co", "ben", {"heads": "both"}],
        L_N: ["lg", "nina", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the stale read, and the promise behind it
            "part": 0,
            "title": "Checkout heard ok, and f2 still says 100",
            "chips": ["A read at the follower `f2`", "Checkout writes 70, the ledger reads 100",
                      "No copy is broken, and no error comes"],
            "show": BASE,
            "set": {"ben": desk("100", "ben"), "nina": desk("100", "nina")},
            "beats": [
                {"say": "Your card app keeps the balance of `acct-1001` in the coffee shop notebook, copied at two branches. It holds 100.00.",
                 "voice": "Your card app keeps one balance in the coffee shop notebook, copied at two branches. It holds one hundred.",
                 "mark": ["book"],
                 "notes": [["top", "acct-1001 holds 100.00", "sand"]]},
                {"say": "You pay 30.00. Anna, the head clerk, writes 70 on a new line, and checkout hears ok.",
                 "voice": "You pay thirty. Anna, the head clerk, writes seventy on a new line, and checkout hears ok.",
                 "mark": ["anna"], "set": {"book": {"rows": 4, "fresh": True}, "ben": desk("70", "ben")},
                 "move": [[A_B, "msg", 0], [A_N, "msg", 300]],
                 "notes": [["left", "Ben, f1: 70", "plain"]]},
                {"say": "Nina's machine is busy, so her copy of the line is late.",
                 "mark": ["nina"],
                 "notes": [["right", "Nina, f2: still 100", "danger"]]},
                {"say": "Then the ledger service reads at Nina's branch, after the ok. It gets 100, and no copy is broken.",
                 "voice": "Then the ledger service reads at Nina's branch, after the ok. It gets one hundred, and no copy is broken.",
                 "mark": ["lg"], "move": [[L_N, "req", 0], [L_N, "back", 900, "back"]],
                 "notes": [["top", "a stale read, and no error", "danger"]]},
                {"say": "In the code, the checker reads the bars of this history: `linearizable no`, `sequential yes`. Which rule allows that?",
                 "voice": "In the code, the checker reads the bars of this history: linearizable no, sequential yes. Which rule allows that?",
                 "mark": ["book"]},
            ],
        },
        {   # chapter 2, part 2: the ladder of six house rules
            "part": 1,
            "title": "Six house rules, each one looser",
            "chips": ["Linearizable down to eventual", "Each step down drops one demand",
                      "Strict rules stop in a partition"],
            "show": BASE,
            "set": {"ben": desk("70", "ben"), "nina": desk("100", "nina")},
            "beats": [
                {"say": "A consistency model is the house rule for what a branch may say. Six rules make a ladder, from strict to loose.",
                 "mark": ["nina"],
                 "notes": [["top", "six models, from strict to loose", "plain"]]},
                {"say": "At the top, Nina phones Anna before each answer. The branches act as one notebook: linearizable.",
                 "mark": ["nina"], "move": [[A_N, "ping", 0, "back"], [A_N, "back", 1000]],
                 "set": {"nina": desk("70", "nina")},
                 "notes": [["top", "linearizable: one copy, real time", "mint"]]},
                {"say": "Lower down, a bookmark in your pocket keeps your own line in sight: read your writes.",
                 "mark": ["mark"], "add": ["mark"],
                 "notes": [["top", "read your writes: the bookmark", "sand"]]},
                {"say": "At the bottom, eventual promises only that the copies agree in the end.",
                 "mark": ["ben", "nina"]},
                {"say": "In a partition, no rule at sequential or above lets each branch keep answering. Is a serializable database safe?",
                 "mark": ["anna"], "remove": ["mark"]},
            ],
        },
        {   # chapter 3, part 3: serializable is not linearizable
            "part": 2,
            "title": "Serializable, and still 50 ms behind",
            "chips": ["`SnapshotDemo`: reports on a follower", "`T3` reads `balance=100, pay-7=-`",
                      "Serializable yes, strict serializable no"],
            "callout": ["insight", "Rule", "Serializable is about transactions. Linearizable is about recency."],
            "show": BASE,
            "set": {"ben": desk("100", "ben"), "nina": desk("100", "nina")},
            "beats": [
                {"say": "The ledger report runs on Nina's branch, and Nina applies each commit 50 ms late.",
                 "voice": "The ledger report runs on Nina's branch, and Nina applies each commit fifty milliseconds late.",
                 "mark": ["nina"],
                 "notes": [["right", "the follower: 50 ms behind", "plain"]]},
                {"say": "Checkout writes 70 and the payment `pay-7` from 20 to 30 ms. The report starts at 60 ms.",
                 "voice": "Checkout writes seventy and the payment pay seven from twenty to thirty milliseconds. The report starts at sixty milliseconds.",
                 "mark": ["co"], "move": [[A_B, "msg", 0], [A_N, "msg", 300]], "set": {"ben": desk("70", "ben")}},
                {"say": "The report reads 100, and no `pay-7`. The picture is consistent, only old.",
                 "voice": "The report reads one hundred, and no pay seven. The picture is consistent, only old.",
                 "mark": ["lg"], "move": [[L_N, "req", 0], [L_N, "back", 900, "back"]],
                 "notes": [["right", "T3: balance=100, pay-7=-", "danger"]]},
                {"say": "So the checker says serializable yes, strict serializable no. One order exists, but not the order of the clock.",
                 "mark": ["book"],
                 "notes": [["top", "serializable yes, strict no", "danger"]]},
                {"say": "With Nina 5 ms behind, the report saw the payment, and the promise stayed the same. Then a phone line breaks.",
                 "voice": "With Nina five milliseconds behind, the report saw the payment, and the promise stayed the same. Then a phone line breaks.",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 4, part 4: CAP, answer or refuse during a cut
            "part": 3,
            "title": "Cut off, Ben must answer stale or refuse",
            "chips": ["`CapDemo`: copies `eu`, `us`, `apac`", "`eu` is cut off from 1,000 to 3,000 ms",
                      "Available mode loses the 40"],
            "show": BASE,
            "set": {"ben": desk("70", "ben"), "nina": desk("70", "nina")},
            "beats": [
                {"say": "In `CapDemo`, Ben's copy is `eu`. From 1,000 to 3,000 ms, it is cut off.",
                 "voice": "In the cap demo, Ben's copy is E U. From one thousand to three thousand milliseconds, it is cut off.",
                 "mark": ["ben"], "links": {A_B: "cut"},
                 "notes": [["left", "eu: cut off", "danger"]]},
                {"say": "Checkout writes 40 at Ben's branch, and Ben accepts it. Nina still tells the ledger 70.",
                 "voice": "Checkout writes forty at Ben's branch, and Ben accepts it. Nina still tells the ledger seventy.",
                 "mark": ["ben", "nina"], "links": {A_B: "cut"}, "set": {"ben": desk("40", "ben")},
                 "move": [[C_B, "req", 0], [C_B, "back", 800, "back"], [L_N, "req", 1400], [L_N, "back", 2100, "back"]]},
                {"say": "Anna takes 55 from fraud. After the heal, each copy keeps 55, and the 40 is gone.",
                 "voice": "Anna takes fifty-five from fraud. After the heal, each copy keeps fifty-five, and the forty is gone.",
                 "mark": ["anna"], "set": {"ben": desk("55", "ben"), "nina": desk("55", "nina")}, "links": {A_B: "solid"},
                 "move": [[A_B, "msg", 0], [A_N, "msg", 300]],
                 "notes": [["left", "the 40 is lost, with no error", "danger"]]},
                {"say": "In consistent mode, a request needs 2 of 3 copies. Ben refuses the 40 after 500 ms.",
                 "voice": "In consistent mode, a request needs two of three copies. Ben refuses the forty after five hundred milliseconds.",
                 "mark": ["ben"], "links": {A_B: "cut"}, "set": {"ben": desk("70", "ben", bad=True), "nina": desk("70", "nina")},
                 "move": [[C_B, "req", 0], [C_B, "back", 900, "back"]],
                 "notes": [["left", "refused after 500 ms", "mint"]]},
                {"say": "So CAP is a choice: answer stale, or refuse. What does a wait cost on a quiet day?",
                 "mark": ["ben"], "links": {A_B: "cut"}, "set": {"ben": desk("70", "ben", bad=True), "nina": desk("70", "nina")}},
            ],
        },
        {   # chapter 5, part 5: PACELC, and back to the first scene
            "part": 4,
            "title": "A quiet day still pays for each wait",
            "chips": ["`w: 1` or `w: \"majority\"`, read concerns", "81 ms against 1 ms in `CapDemo`",
                      "Defaults sit below linearizable"],
            "callout": ["warn", "Rule", "A setting buys a model only for the operations that use it."],
            "show": BASE + ["watch"],
            "set": {"ben": desk("70", "ben"), "nina": desk("70", "nina")},
            "beats": [
                {"say": "With no cut, consistent mode took 81 ms, and available mode took 1 ms.",
                 "voice": "With no cut, consistent mode took eighty-one milliseconds, and available mode took one millisecond.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.8}},
                 "notes": [["top", "PACELC: else, latency or consistency", "plain"]]},
                {"say": "In MongoDB, a lock stops both branches of Anna, the primary. `w: 1` is ok in 9 to 12 ms.",
                 "voice": "In MongoDB, a lock stops both branches of Anna, the primary. A write to one copy is ok in nine to twelve milliseconds.",
                 "mark": ["ben", "nina"], "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)}},
                {"say": "`w: \"majority\"` times out after about 2,015 ms. A `local` read returns 4400, which no majority holds.",
                 "voice": "A majority write times out after about two thousand fifteen milliseconds. A local read returns four thousand four hundred, which no majority holds.",
                 "mark": ["anna"], "set": {"ben": desk("70", "ben", sleep=True), "nina": desk("70", "nina", sleep=True)},
                 "notes": [["top", "local 4400: it can be rolled back", "danger"]]},
                {"say": "The next morning, the ledger asks for the promise that its job needs. It reads 70.",
                 "voice": "The next morning, the ledger asks for the promise that its job needs. It reads seventy.",
                 "mark": ["lg"], "remove": ["watch"], "set": {"ben": desk("70", "ben"), "nina": desk("70", "nina")},
                 "move": [[L_N, "req", 0], [A_N, "ping", 700, "back"], [A_N, "back", 1500], [L_N, "back", 2300, "back"]],
                 "notes": [["top", "the next morning", "sand"], ["right", "the read waits, and gets 70", "mint"]]},
                {"say": "Defaults sit below linearizable. Which promise does each read in your code ask for?",
                 "mark": ["book"]},
            ],
        },
    ],
}
