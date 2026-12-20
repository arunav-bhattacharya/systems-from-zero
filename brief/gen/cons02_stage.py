"""The stage of lesson cons-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments app keeps the status of one payment in the coffee shop notebook, copied at two branches.
   1 means authorized, 2 means captured.
2. The people: Anna, the head clerk, writes the capture; your friend Leo is the fraud check; you are the email service.
3. The stake: Leo sees 2 at the east branch at 30 ms and texts "it shows paid". At 40 ms you ask the west branch and
   hear the old value. The text is the second channel.
4. The search: the bars of the history, and a checker that searches for one order (no after 7 steps; the search grows
   fast with each client that overlaps).
5. The first fix that fails: read at a branch, or ask a plain quorum. Branch reads fail 424 of 1,000 histories, a
   plain quorum 20 of 1,000. A message that starts a branch read finds no payment.
6. The turn: the branch phones the head clerk before it answers, or the reader writes the value back to a majority
   first (ABD), or the message carries a bookmark. Each fix is a wait: etcd, a partition, `volatile`.
7. The return: the next day Leo texts again, your branch phones Anna first, and you read 2. In your code: which reads
   does a message start?

The picture is the analogy of the lesson (brief/retrofit/cons-02.md and the key "analogy"): the coffee shop notebook
copied at branches (the course picture for replication), with a text from a friend as the second channel. A branch
that phones the head clerk is a leader read (the same picture as cons-01). The bookmark is the log position of repl-03.
The lens is the checker. Each desk sign shows the status in that copy. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's notebook and Anna are on the centre line at the
back. The two branch desks are a mirror pair with links along u = -4 and v = 4. Leo and you are a mirror pair in
front (links along v = -7 and u = 7), with the text link between you. The checker (step 2) and the bookmark (step 3)
stand on the centre line at the front.
"""

A_E, A_W, L_E, Y_W, L_Y = "ae", "aw", "le", "yw", "ly"   # Anna to each branch, Leo to east, you to west, Leo to you

BASE = ["book", "anna", "east", "west", "le_", "lw_", "leo", "you"]

ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium", "hair": "#2b211c"}


def east(sign, **k):
    return dict({"skin": "deep", "hair": "#1f1a17", "glasses": True, "sign": sign, "bad": False}, **k)


def west(sign, **k):
    return dict({"skin": "light", "hair": "#6b4a2e", "bun": True, "sign": sign, "bad": False}, **k)


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna, the head clerk, stands at the back in front of the open notebook. Two "
           "branch desks face her as a mirror pair: the east branch on the left, the west branch on the right. Each "
           "desk sign shows the status of the payment in that copy. Leo stands in front of the east branch, and you "
           "stand in front of the west branch.",
    "legend": [["a line that Anna copies to a branch", "msg"], ["a read and its answer", "req"],
               ["a text on a second channel", "mine"], ["a branch phones Anna first", "ping"],
               ["a value written back", "write"]],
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
        "east": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-6, -2], "name": "East branch", "opts": east("1")},
        "west": {"kind": "ServiceDesk", "at": [7, 4], "phone": [2, 6], "name": "West branch", "opts": west("1")},
        "le_": {"kind": "Ledger", "at": [-6, -11], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "lw_": {"kind": "Ledger", "at": [11, 6], "phone": None, "opts": {"rows": 3, "fresh": False}},
        "leo": {"kind": "Person", "at": [2, -7], "phone": [-1, -2], "name": "Leo",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "mid",
                         "hair": "#3b2a20"}},
        "you": {"kind": "Person", "at": [7, -2], "phone": [2, 1], "name": "You",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "light",
                         "hair": "#a0703c"}},
        "lens": {"kind": "Lens", "at": [4, -4], "phone": [0, 0], "name": "Checker"},
        "mark": {"kind": "Bookmark", "at": [4, -4], "phone": [0, 0], "name": "Bookmark", "opts": {"text": ""}},
    },
    "links": {
        A_E: ["anna", "east", {"heads": "both"}],
        A_W: ["anna", "west", {"heads": "both"}],
        L_E: ["leo", "east", {"heads": "both"}],
        Y_W: ["you", "west", {"heads": "both"}],
        L_Y: ["leo", "you", {"heads": "end", "prefer": "V"}],
    },
    "steps": [
        {   # chapter 1, part 1: one copy, one instant; the text arrives first
            "part": 0,
            "title": "Leo saw 2 at 30 ms, so you must see 2",
            "chips": ["A register: `status` 1, then 2", "Email at 40 ms reads the old value",
                      "A second channel shows the break"],
            "show": BASE,
            "set": {"east": east("1"), "west": west("1")},
            "beats": [
                {"say": "One payment status lives in the coffee shop notebook, copied at two branches.",
                 "mark": ["book"],
                 "notes": [["top", "status: 1 authorized, 2 captured", "sand"]]},
                {"say": "Anna writes the capture, `status = 2`, and the write takes 60 ms from request to answer.",
                 "voice": "Anna writes the capture, status two, and the write takes sixty milliseconds from request to answer.",
                 "mark": ["anna"], "set": {"book": {"rows": 4, "fresh": True}, "east": east("2")},
                 "move": [[A_E, "msg", 0], [A_W, "msg", 300]]},
                {"say": "Leo, your friend, is the fraud check. At 30 ms he sees 2 at the east branch and texts you: paid.",
                 "voice": "Leo, your friend, is the fraud check. At thirty milliseconds he sees two at the east branch and texts you: paid.",
                 "mark": ["leo"], "set": {"east": east("2")},
                 "move": [[L_E, "req", 0], [L_E, "req", 700, "back"], [L_Y, "mine", 1500]],
                 "notes": [["left", "fraud check at 30 ms: 2", "plain"]]},
                {"say": "At 40 ms you, the email service, ask the west branch. It says 1, the old value.",
                 "voice": "At forty milliseconds you, the email service, ask the west branch. It says one, the old value.",
                 "mark": ["you"], "set": {"east": east("2")},
                 "move": [[Y_W, "req", 0], [Y_W, "req", 800, "back"]],
                 "notes": [["right", "email at 40 ms: the old value", "danger"]]},
                {"say": "Once one read sees 2, each later read must see it. How does a checker prove the break?",
                 "voice": "Once one read sees two, each later read must see it. How does a checker prove the break?",
                 "mark": ["you"], "set": {"east": east("2")},
                 "notes": [["top", "not linearizable", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the checker searches for one order
            "part": 1,
            "title": "Each overlap makes the search longer",
            "chips": ["The search of Wing and Gong, with a cache", "8 clients: 17,117 steps",
                      "No cache, 4 clients: over 5,000,000"],
            "show": BASE + ["lens"],
            "set": {"east": east("2"), "west": west("1")},
            "beats": [
                {"say": "The checker lays the bars in one order, one operation at a time.",
                 "mark": ["lens"]},
                {"say": "At each step it asks one plain copy: is this answer possible? At a dead end, it goes back.",
                 "mark": ["lens"]},
                {"say": "For your history: `linearizable no` after 7 steps. With your read changed to 2: yes after 6.",
                 "voice": "For your history: linearizable no after seven steps. With your read changed to two: yes after six.",
                 "mark": ["you"],
                 "notes": [["top", "no after 7 steps, yes after 6", "plain"]]},
                {"say": "Each overlap of bars is a choice of order. With a cache, 2 clients took 31 steps, and 8 took 17,117.",
                 "voice": "Each overlap of bars is a choice of order. With a cache, two clients took thirty-one steps, and eight took seventeen thousand one hundred seventeen.",
                 "mark": ["lens"],
                 "notes": [["top", "8 clients: 17,117 steps", "plain"]]},
                {"say": "Without the cache, 4 clients passed 5,000,000. Which jobs need the promise?",
                 "voice": "Without the cache, four clients passed five million. Which jobs need the promise?",
                 "mark": ["lens"],
                 "notes": [["top", "no cache, 4 clients: over 5,000,000", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: jobs that need it; the message comes before the change
            "part": 2,
            "title": "The message arrives before the change",
            "chips": ["One winner, one owner, one story", "Payout reads a branch and finds nothing",
                      "Two channels disagree, with no error"],
            "callout": ["insight", "Rule", "A read that decides something must see each finished write."],
            "show": BASE,
            "set": {"east": east("1"), "west": west("1"), "book": {"rows": 3, "fresh": False}},
            "beats": [
                {"say": "Three jobs need one copy: one winner, one owner, and one story across channels.",
                 "mark": ["book"],
                 "notes": [["top", "one winner, one owner, one story", "plain"]]},
                {"say": "Checkout saves a payment with Anna, then sends payment saved on a Kafka topic: Leo's text again.",
                 "mark": ["leo"], "set": {"book": {"rows": 4, "fresh": True}, "east": east("2")},
                 "move": [[A_E, "msg", 0], [L_Y, "mine", 900]],
                 "notes": [["top", "the message: payment saved", "sand"]]},
                {"say": "As the payout service, you read the west branch. The change is not there yet, so you find no payment.",
                 "mark": ["you"], "set": {"east": east("2")},
                 "move": [[Y_W, "req", 0], [Y_W, "req", 800, "back"]],
                 "notes": [["right", "no payment: the message fails", "danger"]]},
                {"say": "One fix reads at Anna. Another puts her log position in the message, as a bookmark that the branch waits for.",
                 "mark": ["mark"], "add": ["mark"], "set": {"east": east("2")},
                 "notes": [["right", "the branch waits for the bookmark", "mint"]]},
                {"say": "A third fix puts the data in the message. Which ways of copying give one copy?",
                 "mark": ["leo"], "remove": ["mark"], "set": {"east": east("2")}},
            ],
        },
        {   # chapter 4, part 4: which replication gives it
            "part": 3,
            "title": "Branch reads fail 424 of 1,000",
            "chips": ["`QuorumDemo`: four stores, 1,000 histories", "Leader 0, follower 424, quorum 20",
                      "The fix doubles the mean read"],
            "show": BASE,
            "set": {"east": east("2"), "west": west("1")},
            "beats": [
                {"say": "`QuorumDemo` records 1,000 histories from four stores. Reads at Anna fail 0, and branch reads fail 424.",
                 "voice": "The quorum demo records one thousand histories from four stores. Reads at Anna fail zero, and branch reads fail four hundred twenty-four.",
                 "mark": ["anna"], "move": [[Y_W, "req", 0], [Y_W, "req", 800, "back"]],
                 "notes": [["top", "leader 0, follower 424 of 1,000", "plain"]]},
                {"say": "A plain quorum fails 20: a later reader can miss a write still on its way.",
                 "voice": "A plain quorum fails twenty: a later reader can miss a write still on its way.",
                 "mark": ["east", "west"],
                 "notes": [["top", "quorum n = 3, w = 2, r = 2: 20 fail", "danger"]]},
                {"say": "Before it answers, the reader writes the value back to a majority.",
                 "mark": ["west"], "set": {"west": west("2")},
                 "move": [[Y_W, "req", 0], [A_W, "write", 700, "back"], [A_E, "write", 1300]],
                 "notes": [["right", "a write-back before the answer", "mint"]]},
                {"say": "This read is ABD, from 1995. It doubled the mean read, from 15.3 to 30.7 ms.",
                 "voice": "This read is A B D, from nineteen ninety-five. It doubled the mean read, from fifteen point three to thirty point seven milliseconds.",
                 "mark": ["west"], "set": {"west": west("2")},
                 "notes": [["top", "ABD: 0 fail, 15.3 to 30.7 ms", "mint"]]},
                {"say": "Yet 20 of 1,000 passes each test of a week. Who pays for one copy?",
                 "voice": "Yet twenty of one thousand passes each test of a week. Who pays for one copy?",
                 "mark": ["you"], "set": {"west": west("2")}},
            ],
        },
        {   # chapter 5, part 5: what it costs; back to the first scene
            "part": 4,
            "title": "One copy costs a wait, everywhere",
            "chips": ["etcd reads, `volatile` fields", "1 client: 0.7 ms against 0.3 ms",
                      "Plain arrays break one copy"],
            "show": BASE,
            "set": {"east": east("2"), "west": west("1")},
            "beats": [
                {"say": "etcd publishes the price. With 1 client, a linearizable read takes 0.7 ms, a serializable read 0.3 ms.",
                 "voice": "E T C D publishes the price. With one client, a linearizable read takes zero point seven milliseconds, a serializable read zero point three.",
                 "mark": ["anna"], "move": [[A_W, "ping", 0, "back"], [A_W, "ping", 900]],
                 "notes": [["top", "1 client: 0.7 ms against 0.3 ms", "plain"]]},
                {"say": "Cut off, a branch cannot confirm the latest value, so it must refuse or wait.",
                 "mark": ["west"], "links": {A_W: "cut"},
                 "notes": [["right", "cut off: refuse or wait", "danger"]]},
                {"say": "On your laptop, plain arrays failed in at least 725,153 of 5,000,000 trials. With `volatile`, 0 failed.",
                 "voice": "On your laptop, plain arrays failed in at least seven hundred twenty-five thousand one hundred fifty-three of five million trials. With volatile, zero failed.",
                 "mark": ["book"],
                 "notes": [["top", "plain: 725,153 or more of 5,000,000", "danger"]]},
                {"say": "The next day, Leo texts again. Your branch phones Anna first, and you read 2.",
                 "voice": "The next day, Leo texts again. Your branch phones Anna first, and you read two.",
                 "mark": ["you"], "set": {"west": west("2")}, "links": {A_W: "solid"},
                 "move": [[L_Y, "mine", 0], [Y_W, "req", 900], [A_W, "ping", 1600, "back"], [A_W, "ping", 2400],
                          [Y_W, "req", 3100, "back"]],
                 "notes": [["right", "you read 2", "mint"]]},
                {"say": "Somebody always waits. Which reads in your code does a message start?",
                 "mark": ["you"], "set": {"west": west("2")}},
            ],
        },
    ],
}
