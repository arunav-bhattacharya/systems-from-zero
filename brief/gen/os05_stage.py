"""The stage of lesson os-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the till of your cafe at the morning rush. Anna and Ben share the shop tally (ACC-1001), and one pen
   in a holder is its lock.
2. The people: Anna and Ben, the two cashiers. The manager in the back office is the kernel (no name).
3. The stake: both cashiers look at the holder, both see the pen, and both write the tally at once.
4. The search: one pen, from near: the look and the grab are two moves.
5. The first fix: one grab in one move (CAS), and loop on it. The loop burns the turn, and a call to the manager for
   each lock costs 156 to 162 ns.
6. The turn: call the manager only when the holder is empty, with a sticky note (the value 2): the futex. Then a
   refund and a payment need two pens, each cashier holds one and waits for the other, and the shop stops in
   silence. One lock order (the smaller account first) removes the loop.
7. The return: the next rush, both transfers start at the shop pen; a jstack dump shows the loop of the old code.
   In your code: which lock does each transfer take first?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the course picture of a lock, two
cashiers with one tally and one pen (JVM Workbench), and the analogy of the lesson (`analogy` of the record): the
sticky note is the value 2, the manager is the kernel, two tallies with two pens give the deadlock.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna and Ben are a mirror pair. The shop pen stands on
the centre line at the back, the customer pen on the centre line at the front. The four links Anna and Ben to the two pens make a square, and the deadlock is that square.
The manager (the kernel) stands on the centre line behind the shop pen, and his two links to Anna and Ben go around
the square. The two tallies are a mirror pair at the back.
"""

A1, B1, A2, B2, AM, MB = "a1", "b1", "a2", "b2", "am", "mb"   # Anna or Ben to the shop pen (1) or the customer pen (2); Anna to the manager, the manager to Ben

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. Anna stands at the left and Ben at the right. One pen in a holder stands "
           "between them at the back, and a second pen at the front. Two paper tallies stand at the back left and "
           "right. A manager at a desk stands behind the first pen.",
    "legend": [["a cashier takes or returns a pen", "mine"], ["a call to the manager", "req"], ["a wake-up", "ping"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 420]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -100], "phone": [0, 156]},
        "right": {"wide": [218, -100], "phone": [0, 186]},
    },
    "things": {
        "mgr": {"kind": "ServiceDesk", "at": [-7, 7], "phone": [-5, 5],
                "opts": {"sign": "kernel", "skin": "medium", "hair": "#2b211c", "glasses": True}},
        "t1": {"kind": "Tally", "at": [-12, -5], "phone": [-9, 2], "name": "ACC-1001", "tag": "over", "opts": {"marks": 7}},
        "t2": {"kind": "Tally", "at": [5, 12], "phone": [-2, 9], "name": "ACC-2002", "tag": "over", "opts": {"marks": 4}},
        "p1": {"kind": "Pen", "at": [-2, 2], "phone": [-1, 1], "name": "Shop pen"},
        "note": {"kind": "StickyNote", "at": [0, 4], "phone": [0, 3], "name": "Note",
                 "opts": {"total": "2"}},
        "anna": {"kind": "Person", "at": [-2, -7], "phone": [-1, -6], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [7, 2], "phone": [6, 1], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "p2": {"kind": "Pen", "at": [7, -7], "phone": [6, -6], "name": "Customer pen"},
    },
    "links": {
        A1: ["anna", "p1", {"heads": "both"}],
        B1: ["ben", "p1", {"heads": "both"}],
        A2: ["anna", "p2", {"heads": "both"}],
        B2: ["ben", "p2", {"heads": "both"}],
        AM: ["anna", "mgr", {"heads": "end", "prefer": "U"}],
        MB: ["mgr", "ben", {"heads": "both", "prefer": "U"}],
    },
    "steps": [
        {   # chapter 1, part 1: a look and a grab are two moves; CAS; the spin and the price of a system call
            "part": 0,
            "title": "A look and a grab in two moves let both cashiers in",
            "chips": ["`if (!locked) { locked = true }`", "Both threads read `false`, both enter",
                      "A spinlock burns its turn on a lock"],
            "show": ["t1", "t2", "p1", "anna", "ben", "mgr"],
            "links": {A2: "hide", B2: "hide", AM: "hide", MB: "hide"},
            "beats": [
                {"say": "At the morning rush, Anna and Ben share one tally. One pen in a holder is its lock.",
                 "mark": ["p1"],
                 "notes": [["top", "one tally, one pen", "sand"]]},
                {"say": "Each cashier looks at the holder, then takes the pen. Both look before either one takes it.",
                 "mark": ["anna", "ben"], "move": [[A1, "mine", 0, "back"], [B1, "mine", 200, "back"]],
                 "notes": [["top", "both read false, both write true", "danger"]]},
                {"say": "Now both write the tally at once. In the code, the pen is a lock.",
                 "mark": ["t1"],
                 "notes": [["top", "two threads in the critical section", "danger"]]},
                {"say": "So the grab must be one compare-and-swap, which no core can split. A loop on it burns the turn.",
                 "mark": ["p1"],
                 "notes": [["top", "CAS: check and write in one step", "mint"]]},
                {"say": "One call to the manager costs 156 to 162 ns. So when must a cashier call the manager?",
                 "voice": "One call to the manager costs about one hundred sixty nanoseconds. So when must a cashier call the manager?",
                 "mark": ["mgr"],
                 "notes": [["left", "one system call: 156 to 162 ns", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the futex: the manager hears of the pen only when a cashier must wait
            "part": 1,
            "title": "A cashier calls the manager only when the holder is empty",
            "chips": ["`FUTEX_WAIT(addr, 2)`, `FUTEX_WAKE(addr, 1)`", "0 free, 1 locked, 2 with waiters",
                      "No check in WAIT: a lost wake-up"],
            "callout": ["insight", "Rule", "A free lock costs the kernel nothing. Call it only to sleep or to wake."],
            "show": ["p1", "anna", "ben", "mgr"],
            "links": {A2: "hide", B2: "hide"},
            "beats": [
                {"say": "Anna finds the pen in the holder and takes it with one grab. She asks nobody.",
                 "mark": ["anna"], "set": {"p1": {"state": "out"}}, "move": [[A1, "mine", 0, "back"]],
                 "notes": [["top", "lock: CAS 0 to 1, no system call", "mint"]]},
                {"say": "With one cashier, one million locks made 1 call to the manager.",
                 "voice": "With one cashier, one million locks made one call to the manager.",
                 "mark": ["mgr"],
                 "notes": [["left", "1 thread: 1 futex call", "plain"]]},
                {"say": "Ben finds the holder empty. He puts a sticky note with 2 on it and calls the manager.",
                 "voice": "Ben finds the holder empty. He puts a sticky note with two on it and calls the manager.",
                 "mark": ["note"], "add": ["note"], "move": [[MB, "req", 0, "back"]],
                 "notes": [["right", "FUTEX_WAIT: sleep if the word is 2", "plain"]]},
                {"say": "Anna brings the pen back, sees the note, and tells the manager. The manager wakes Ben.",
                 "mark": ["mgr"], "set": {"p1": {"state": "in"}},
                 "move": [[A1, "mine", 0], [AM, "ping", 700], [MB, "ping", 1500]],
                 "notes": [["left", "FUTEX_WAKE: wake 1 waiter", "plain"]]},
                {"say": "In the code, the holder is the futex word, and the manager is the kernel. But a refund needs two pens.",
                 "mark": ["p1"], "remove": ["note"],
                 "notes": [["top", "the holder is the futex word", "sand"]]},
            ],
        },
        {   # chapter 3, part 3: two tallies, two pens, a loop
            "part": 2,
            "title": "Each cashier holds one pen and waits for the other, forever",
            "chips": ["Refund locks 1001 then 2002; payment the other way", "Two threads at 0.0% CPU in `futex_wait_queue`",
                      "Nothing times out; only a restart frees them"],
            "show": ["t1", "p1", "anna", "ben", "p2", "t2", "mgr"],
            "links": {AM: "hide", MB: "hide"},
            "beats": [
                {"say": "A customer sends back a cold coffee, and Anna starts a refund of 120.",
                 "voice": "A customer sends back a cold coffee, and Anna starts a refund of one hundred twenty.",
                 "mark": ["p2"], "add": ["p2"],
                 "notes": [["top", "refund 120: ACC-1001 to ACC-2002", "sand"]]},
                {"say": "Ben starts the payment of 80 back. Each cashier takes the pen of the source first.",
                 "voice": "Ben starts the payment of eighty back. Each cashier takes the pen of the source first.",
                 "mark": ["anna", "ben"], "set": {"p1": {"state": "out"}, "p2": {"state": "out"}},
                 "move": [[A1, "mine", 0, "back"], [B2, "mine", 200, "back"]],
                 "links": {A2: "dashed", B1: "dashed"},
                 "notes": [["top", "each one holds the pen of the source", "plain"]]},
                {"say": "Anna waits for the customer pen, and Ben waits for the shop pen. Neither one can go on.",
                 "mark": ["p1", "p2"], "links": {A2: "dashed", B1: "dashed"},
                 "notes": [["top", "still waiting after 3 s: deadlock", "danger"]]},
                {"say": "In the code, that is a deadlock. The kernel sees two sleeping threads at 0.0% CPU.",
                 "voice": "In the code, that is a deadlock. The kernel sees two sleeping threads at zero percent C P U.",
                 "mark": ["mgr"], "links": {A2: "dashed", B1: "dashed"}, "dim": ["anna", "ben"]},
                {"say": "Nothing times out, and no CPU alarm fires. So how do you stop a loop before it forms?",
                 "voice": "Nothing times out, and no C P U alarm fires. So how do you stop a loop before it forms?",
                 "mark": ["anna", "ben"], "links": {A2: "dashed", B1: "dashed"}},
            ],
        },
        {   # chapter 4, part 4: remove one condition: one lock order
            "part": 3,
            "title": "Both cashiers take the shop pen first, so no loop can form",
            "chips": ["Lock the smaller account id first", "Naive: 2 of 6 orders deadlock; ordered: 0 of 2",
                      "Each piece of code must follow the order"],
            "callout": ["tip", "Rule", "Take two locks in one order: the smaller account id first."],
            "show": ["t1", "p1", "anna", "ben", "p2", "t2", "mgr"],
            "links": {AM: "hide", MB: "hide"},
            "beats": [
                {"say": "A deadlock needs four conditions at once. Remove one, and it cannot occur.",
                 "mark": ["p1", "p2"],
                 "notes": [["top", "four conditions, all at once", "plain"]]},
                {"say": "So the shop sets one order: the pen of the smaller account first, whichever way the money goes.",
                 "mark": ["p1"],
                 "notes": [["top", "ACC-1001 first, then ACC-2002", "mint"]]},
                {"say": "Now Anna and Ben both start at the shop pen. Ben waits for it, and he holds nothing.",
                 "mark": ["ben"], "set": {"p1": {"state": "out"}},
                 "move": [[A1, "mine", 0, "back"]], "links": {B1: "dashed"},
                 "notes": [["right", "Ben waits, and holds no pen", "mint"]]},
                {"say": "The lab tries each order of the steps. The naive transfers deadlock in 2 of 6 orders, and the ordered ones never.",
                 "voice": "The lab tries each order of the steps. The naive transfers deadlock in two of six orders, and the ordered ones never.",
                 "mark": ["anna", "ben"], "set": {"p1": {"state": "in"}},
                 "move": [[A1, "mine", 0], [B1, "mine", 900, "back"]],
                 "notes": [["top", "naive 2 of 6, ordered 0 of 2", "mint"]]},
                {"say": "A timeout with a random wait also works. But the old code still hangs on one till.",
                 "mark": ["anna", "ben"]},
            ],
        },
        {   # chapter 5, part 5: the wait-for graph in a jstack dump; back to the first scene
            "part": 4,
            "title": "One arrow from each waiter to the holder shows the loop",
            "chips": ["`jstack -l` before the restart", "`waiting to lock` and `locked` give one arrow",
                      "The JVM only reports, and never breaks the loop"],
            "show": ["t1", "p1", "anna", "ben", "p2", "t2"],
            "set": {"p1": {"state": "out"}, "p2": {"state": "out"}},
            "links": {AM: "hide", MB: "hide", A2: "dashed", B1: "dashed"},
            "beats": [
                {"say": "Before the restart, you take a `jstack -l` dump of the stuck service.",
                 "voice": "Before the restart, you take a J stack dump of the stuck service.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "jstack -l: one section per thread", "plain"]]},
                {"say": "Each waiting thread gets an arrow to the holder of its lock. The arrows make a wait-for graph.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "an arrow: waiter to holder", "plain"]]},
                {"say": "The refund holds `d30` and waits for `d78`. The payment does the opposite.",
                 "voice": "The refund holds lock D thirty and waits for D seventy-eight. The payment does the opposite.",
                 "mark": ["p1", "p2"],
                 "notes": [["top", "two arrows, one loop", "danger"]]},
                {"say": "The dump prints \"Found one Java-level deadlock\". The JVM only reports it, so you fix the order and restart.",
                 "voice": "The dump prints: found one Java level deadlock. The JVM only reports it, so you fix the order and restart.",
                 "mark": ["anna", "ben"]},
                {"say": "At the next rush, both transfers start at the shop pen, and no till stops. Which lock does your transfer take first?",
                 "mark": ["p1"], "set": {"p1": {"state": "in"}, "p2": {"state": "in"}},
                 "links": {A2: "solid", B1: "solid"},
                 "notes": [["top", "which lock does your code take first?", "mint"]]},
            ],
        },
    ],
}
