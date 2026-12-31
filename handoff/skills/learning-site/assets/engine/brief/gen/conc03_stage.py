"""The stage of lesson conc-03: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/conc03.py reads STAGE and writes it as the key "stage" of the record.

The stage is one story: a day in your shop. Anna and Ben are the two cashiers, and they share one paper tally. At closing
time the total is wrong. You watch one sale, you buy a pen, the pen is not enough, a customer pays two times, you change
the rule, and at the next closing time the total is correct. A cashier is a thread, the tally is the shared counter (or
the map), and the pen is the lock. One chapter for each part of the lesson, in the order of the parts. Each number in the
text below is a number of the lesson text.

The narration: "say" is the caption of a beat, and "voice" is the same text as the voice says it (numbers in words, code
as it is said). The voice says a long number as a round number with "about" or "almost", and the caption keeps the
exact number. site/stagevoice.py makes the audio from this text (content/stage/conc-03/).
How code is said: `count++` is "count plus plus", `putIfAbsent` is "put if absent", `AtomicInteger` is "atomic integer",
p7 is "P seven", ms is "milliseconds".

A place is [u, v]: cells along U (down-right) and along V (up-right) from the middle of the floor. Node (u, v) mirrors
node (-v, -u), so the tally and the pen are on the centre line and the two cashiers have the same distance from it.
The four objects make a diamond with sides of 11 cells (8 cells in the phone drawing), so each link runs on an axis.
"""

# packets: "req" is a write (cashier to tally), "back" is a read (tally to cashier), "mine" is the pen
A_WRITES, B_WRITES = "at", "bt"          # the links from a cashier to the tally; "back" moves a packet from the tally
PEN_A, PEN_B = "pa", "pb"                # the links from the pen to a cashier

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor with two cashiers, each next to a till. One paper tally stands between the two cashiers, "
           "and a holder with one pen stands in front of it. Each cashier has a link to the tally and a link to the pen.",
    "legend": [["a write", "req"], ["a read", "back"], ["the pen", "mine"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "tally": {"kind": "Tally", "at": [-4, 4], "phone": [-7, 7], "name": "Paper tally", "tag": "over"},
        "tillA": {"kind": "Till", "at": [-7, -7], "phone": None},   # no room for a till in the phone drawing
        "tillB": {"kind": "Till", "at": [7, 7], "phone": None},
        "a": {"kind": "Person", "at": [-4, -7], "phone": [-7, -1], "name": "Anna",
              "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#5a3a24"}},
        "b": {"kind": "Person", "at": [7, 4], "phone": [1, 7], "name": "Ben",
              "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "pen": {"kind": "Pen", "at": [7, -7], "phone": [1, -1], "name": "One pen"},
        "watch": {"kind": "Stopwatch", "at": [2, -2], "phone": None, "opts": {"value": 0.27}},   # no room in the phone drawing
    },
    "links": {
        "at": ["a", "tally", {"heads": "both"}],
        "bt": ["b", "tally", {"heads": "both"}],
        "pa": ["pen", "a", {"heads": "none", "variant": "dashed"}],
        "pb": ["pen", "b", {"heads": "none", "variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: closing time, and the total is wrong
            "part": 0,
            "title": "Anna and Ben share one tally, and the evening total is too low",
            "chips": ["`count++` on two threads", "Each thread adds 1,000,000", "395,729 lost, with no error"],
            "show": ["tally", "tillA", "tillB", "a", "b"],
            "beats": [
                {"say": "It is the busiest day of your shop. Anna and Ben sell, and they share one paper tally.",
                 "mark": ["tally"],
                 "notes": [["top", "one paper tally for the full shop", "sand"]]},
                {"say": "Each cashier adds 1,000,000 sales. So in the evening, you expect 2,000,000.",
                 "voice": "Each cashier adds one million sales. So in the evening, you expect two million.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 700], [A_WRITES, "req", 1700], [B_WRITES, "req", 2400]],
                 "notes": [["top", "you expect 2,000,000", "plain"]]},
                {"say": "You look at the tally, and it shows 1,604,271. The number is wrong, and nobody tells you.",
                 "voice": "You look at the tally, and it shows about one point six million. "
                          "The number is wrong, and nobody tells you.",
                 "mark": ["tally"],
                 "notes": [["top", "expected 2,000,000, got 1,604,271", "danger"]]},
                {"say": "In the code, Anna and Ben are two threads, and the tally is one shared counter.",
                 "mark": ["a", "b"],
                 "notes": [["left", "Anna is thread a", "sand"], ["right", "Ben is thread b", "sand"],
                           ["top", "the tally is the shared counter", "sand"]]},
                {"say": "So where did 395,729 sales go? You stay, and you watch one sale.",
                 "voice": "So where did almost four hundred thousand sales go? You stay, and you watch one sale.",
                 "mark": ["tally"],
                 "notes": [["top", "expected 2,000,000, got 1,604,271", "danger"], ["top", "395,729 lost, and no error", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: one sale, seen from near: a read, an add and a write
            "part": 1,
            "title": "Anna and Ben each read 41, so one of two sales is gone",
            "chips": ["The three steps of `count++`", "Read 41, add 1, write 42", "A lost update"],
            "show": ["tally", "tillA", "tillB", "a", "b"],
            "set": {"tally": {"total": "41"}},
            "beats": [
                {"say": "The tally shows 41. A sale looks like one move, but it is three: read, add 1, write.",
                 "voice": "The tally shows forty-one. A sale looks like one move, but it is three: read, add one, write.",
                 "mark": ["tally"],
                 "notes": [["top", "one sale: read, add 1, write", "plain"]]},
                {"say": "Anna reads 41. Before Anna writes, Ben also reads 41.",
                 "voice": "Anna reads forty-one. Before Anna writes, Ben also reads forty-one.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "back", 0, "back"], [B_WRITES, "back", 2600, "back"]],
                 "notes": [["left", "Anna reads 41", "plain"], ["right", "Ben reads 41", "plain"]]},
                {"say": "Anna adds 1 and writes 42. Ben adds 1, and writes the same 42.",
                 "voice": "Anna adds one and writes forty-two. Ben adds one, and writes the same forty-two.",
                 "mark": ["tally"], "set": {"tally": {"total": "42"}},
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 2900]],
                 "notes": [["left", "Anna writes 42", "plain"], ["right", "Ben writes 42", "plain"]]},
                {"say": "The shop made two sales, and the tally moved by one. Nobody made an error, and a sale is gone.",
                 "mark": ["tally"],
                 "notes": [["top", "two sales, and the tally moved by one", "danger"]]},
                {"say": "That is a lost update, and `count++` has the same three steps. So the next morning, you buy one pen.",
                 "voice": "That is a lost update, and count plus plus has the same three steps. "
                          "So the next morning, you buy one pen.",
                 "add": ["pen"], "mark": ["pen"],
                 "notes": [["top", "a lost update", "danger"], ["top", "count++ is a read, an add and a write", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the first fix: the pen for one visit. A thread-safe map still loses deposits
            "part": 2,
            "title": "The pen for one visit is not enough: a deposit still goes",
            "chips": ["`put(get() + 1)` on a map", "Two safe calls, with a gap", "1,398,463 cents lost"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "Your new rule is simple: no pen, no visit to the tally. One visit is one read, or one write.",
                 "mark": ["pen"],
                 "move": [[PEN_A, "mine", 2600], [PEN_A, "mine", 4100, "back"]],
                 "notes": [["top", "the pen is for one visit", "plain"]]},
                {"say": "Anna takes the pen, reads the balance and puts the pen back. Then Ben reads the same balance.",
                 "mark": ["a", "b"],
                 "move": [[PEN_A, "mine", 0], [A_WRITES, "back", 1100, "back"], [PEN_A, "mine", 2500, "back"],
                          [PEN_B, "mine", 3700], [B_WRITES, "back", 4500, "back"]],
                 "notes": [["left", "get: Anna reads the balance", "plain"], ["right", "get: Ben reads the same balance", "plain"]]},
                {"say": "Each cashier writes the old balance plus 1, and one deposit is gone.",
                 "voice": "Each cashier writes the old balance plus one, and one deposit is gone.",
                 "mark": ["tally"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 1000]],
                 "notes": [["left", "put: Anna writes the balance", "plain"], ["right", "put: Ben writes the same balance", "plain"],
                           ["top", "one deposit is gone", "danger"]]},
                {"say": "A thread-safe map is this rule: each visit is safe, and the gap between two visits is not.",
                 "mark": ["pen"],
                 "notes": [["top", "two calls: 201,537 of 1,600,000 cents", "danger"]]},
                {"say": "`get`, then `put`, makes two visits. `merge` does the full update in one visit, and loses nothing.",
                 "voice": "Get, then put, makes two visits. Merge does the full update in one visit, and loses nothing.",
                 "mark": ["tally"],
                 "notes": [["top", "two calls: 201,537 of 1,600,000 cents", "danger"],
                           ["top", "one call, merge: 1,600,000 cents", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the same gap takes money: check-then-act records one payment two times
            "part": 3,
            "title": "Payment p7 comes two times, and the gap lets the two in",
            "chips": ["`containsKey`, then `put`", "A check, a gap, an action", "1,394 duplicates in one run"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "In the afternoon, the gap costs real money. A phone app sends payment p7 two times, one to each cashier.",
                 "voice": "In the afternoon, the gap costs real money. A phone app sends payment P seven two times, one to each cashier.",
                 "mark": ["a", "b"],
                 "notes": [["top", "payment p7 arrives two times", "plain"]]},
                {"say": "Anna checks the tally, and p7 is not there. Before Anna writes, Ben checks, and gets the same answer.",
                 "voice": "Anna checks the tally, and P seven is not there. Before Anna writes, Ben checks, and gets the same answer.",
                 "mark": ["a", "b"],
                 "move": [[A_WRITES, "back", 0, "back"], [B_WRITES, "back", 4200, "back"]],
                 "notes": [["left", "Anna checks: p7 is not there", "plain"], ["right", "Ben checks: p7 is not there", "plain"]]},
                {"say": "Anna and Ben each record p7, and your customer pays two times.",
                 "voice": "Anna and Ben each record P seven, and your customer pays two times.",
                 "mark": ["tally"], "set": {"tally": {"total": "p7 p7"}},
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 900]],
                 "notes": [["top", "1,000 payments, 2,394 times recorded", "danger"]]},
                {"say": "This is check-then-act: a check, a gap, and then the action. `putIfAbsent` does the two in one visit.",
                 "voice": "This is check, then act: a check, a gap, and then the action. Put if absent does the two in one visit.",
                 "mark": ["tally"],
                 "notes": [["top", "1,000 payments, 2,394 times recorded", "danger"],
                           ["top", "one call, putIfAbsent: no gap", "mint"]]},
                {"say": "So the pen is good, and your rule is wrong.",
                 "mark": ["pen"]},
            ],
        },
        {   # chapter 5, part 5: the second fix: the pen for the full sale, and the limit of one call
            "part": 4,
            "title": "Anna keeps the pen for the full sale, and no sale is gone",
            "chips": ["One atomic call, or a lock", "One thread at a time", "A lock that does not cover the reads"],
            "callout": ["next", "Rule", "Choose the first fix that fits: do not share, use one atomic call, or put a lock around the full group of steps."],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "set": {"tally": {"total": "41"}, "pen": {"state": "out"}},
            "beats": [
                {"say": "You change the rule: keep the pen for the full sale. Anna takes the pen, and Ben waits.",
                 "mark": ["a"], "dim": ["b"], "links": {"bt": "off"},
                 "move": [[PEN_A, "mine", 3900]],
                 "notes": [["left", "Anna holds the pen", "mint"], ["right", "Ben waits for the pen", "plain"]]},
                {"say": "Anna reads 41, adds 1 and writes 42.",
                 "voice": "Anna reads forty-one, adds one and writes forty-two.",
                 "mark": ["a"], "dim": ["b"], "set": {"tally": {"total": "42"}},
                 "move": [[A_WRITES, "back", 0, "back"], [A_WRITES, "req", 1500]],
                 "notes": [["left", "Anna reads 41, and writes 42", "mint"]]},
                {"say": "Only then, Ben takes the pen and reads 42. The gap is gone, and no sale goes with it.",
                 "voice": "Only then, Ben takes the pen and reads forty-two. The gap is gone, and no sale goes with it.",
                 "mark": ["b"], "links": {"bt": "solid"},
                 "move": [[PEN_B, "mine", 600], [B_WRITES, "back", 1900, "back"]],
                 "notes": [["left", "Anna wrote 42", "plain"], ["right", "Ben holds the pen, and reads 42", "mint"]]},
                {"say": "The three steps are now one atomic step. In the code, the pen is a lock.",
                 "mark": ["pen"],
                 "notes": [["top", "read, add, write: one atomic step", "mint"]]},
                {"say": "One atomic call covers one key. A transfer changes two accounts, so it needs the lock.",
                 "mark": ["pen"],
                 "notes": [["top", "one atomic call: one key", "plain"], ["top", "a transfer: two accounts, so a lock", "plain"]]},
            ],
        },
        {   # chapter 6, part 6: closing time again: the total is correct, and the story goes to the code of the learner
            "part": 5,
            "title": "At the next closing time, the tally shows 2,000,000",
            "chips": ["A lock, or `AtomicInteger`", "Each run is correct", "One small test as proof of speed"],
            "show": ["tally", "tillA", "tillB", "a", "b", "pen"],
            "beats": [
                {"say": "The evening comes again, and the tally shows 2,000,000 in each run.",
                 "voice": "The evening comes again, and the tally shows two million in each run.",
                 "mark": ["tally"],
                 "move": [[A_WRITES, "req", 0], [B_WRITES, "req", 900], [A_WRITES, "req", 1800], [B_WRITES, "req", 2400]],
                 "notes": [["top", "2,000,000 in ten runs of ten", "mint"]]},
                {"say": "The lock gives this total, and an `AtomicInteger` gives it too. But Ben waited for the pen: is the shop slow?",
                 "voice": "The lock gives this total, and an atomic integer gives it too. "
                          "But Ben waited for the pen: is the shop slow?",
                 "add": ["watch"], "mark": ["pen"],
                 "notes": [["right", "Ben waited for the pen", "plain"]]},
                {"say": "Ten runs took 7 to 56 ms with the lock, and 8 to 16 ms with `AtomicInteger`.",
                 "voice": "Ten runs took seven to fifty-six milliseconds with the lock, "
                          "and eight to sixteen milliseconds with atomic integer.",
                 "mark": ["watch"],
                 "notes": [["left", "synchronized: 7 to 56 ms", "plain"], ["right", "AtomicInteger: 8 to 16 ms", "plain"],
                           ["top", "2,000,000 in ten runs of ten", "mint"], ["top", "the broken counter: 13 to 41 ms", "sand"]]},
                {"say": "One small test does not show the faster fix. But you can trust the tally, and that is first.",
                 "mark": ["tally"]},
                {"say": "Now look at your own code. Where do two threads share one tally, and who holds the pen?",
                 "mark": ["a", "b"]},
            ],
        },
    ],
}
