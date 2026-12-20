"""The stage of lesson net-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the morning that the ledger moves to a new address. Your payments app finds the ledger by its name, and
   it asks directory enquiries for the number.
2. The people: Ben, your payments app (the program and its stub resolver), and Anna, the operator of directory
   enquiries (the recursive resolver), with three phone books (root, com, the company book).
3. The stake: the owner moves the ledger from .40 to .41 and tells nobody, and Ben keeps on calling the old address.
4. The search: one lookup, from near: the three books that Anna reads, the message that comes back, and the card
   with an expiry time that Anna writes.
5. The first fix: change the record and wait for it to "propagate". Nothing travels: Anna reads her old card for
   its full 30 seconds, and Ben keeps two copies of his own (the JVM cache, the open line of the pool).
6. The turn: lower the TTL one old TTL before a move, and give the pool a maximum connection lifetime. Then each
   copy runs out on a clock that you know.
7. The return: the next move of the ledger, and three known clocks. In your code: how many copies of an address
   does your service keep, and which clock ends each one?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): directory enquiries with three phone
books and a card with an expiry, the analogy of the lesson and of its video. The sticky note is the course picture for
a cached copy (found-01). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's desk and her card are on the centre line. The
root book (left) and the com book (right) are a mirror pair behind her, with links along v = 0 and u = 0. The company
book (front right) and Ben (front left) are the second mirror pair. Ben's own card stands at his side. The open line
of Ben's pool goes from Ben to the company book around the front, past Anna.
"""

BA, AR, AC, AO, BO = "ba", "ar", "ac", "ao", "bo"   # Ben-Anna, Anna-root, Anna-com, Anna-company, Ben-company (the pool)

ALL = ["anna", "root", "com", "corp", "ben", "card", "bcard", "clock"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor of directory enquiries. Anna sits at a desk with a telephone in the middle, with a "
           "sticky note card in front of her. Behind her stand two phone books on stands, the root book on the left "
           "and the com book on the right. In front, Ben stands on the left with his own card, and the company book "
           "stands on the right.",
    "legend": [["a question", "req"], ["a referral", "msg"], ["an answer with the address", "back"]],
    "view": {"wide": [-350, -196, 700, 392], "phone": [-170, -236, 340, 492]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -216]},
        "left": {"wide": [-236, 150], "phone": [0, 190]},
        "right": {"wide": [236, 150], "phone": [0, 221]},
    },
    "things": {
        "anna": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Anna",
                 "opts": {"skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "blue", "face": "left"}},
        "card": {"kind": "StickyNote", "at": [-7, 7], "phone": [-6, 6], "name": "Anna's card", "tag": "over",
                 "opts": {"total": ""}},
        "root": {"kind": "NameBook", "at": [-10, 0], "phone": [-6, 0], "name": "Root book", "tag": "over",
                 "opts": {"name": "root"}},
        "com": {"kind": "NameBook", "at": [0, 10], "phone": [0, 6], "name": "com book", "tag": "over",
                "opts": {"name": "com"}},
        "corp": {"kind": "NameBook", "at": [10, 0], "phone": [6, 0], "name": "Company book",
                 "opts": {"name": "ledger"}},
        "ben": {"kind": "Person", "at": [0, -10], "phone": [0, -6], "name": "Ben, your app", "tag": "over",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "bcard": {"kind": "StickyNote", "at": [-6, -10], "phone": [1, -9], "name": "Ben's card",
                  "opts": {"total": ""}},
        "clock": {"kind": "AlarmClock", "at": [10, 6], "phone": None, "name": "Pool clock"},
    },
    "links": {
        BA: ["ben", "anna", {"heads": "both"}],
        AR: ["anna", "root", {"heads": "both"}],
        AC: ["anna", "com", {"heads": "both"}],
        AO: ["anna", "corp", {"heads": "both"}],
        BO: ["ben", "corp", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a name is read from the right, one owner at each dot
            "part": 0,
            "title": "Each book knows only who keeps the next book to its left",
            "chips": ["`www.example.com.`, read from the right", "Root, then `com`, then the owner's servers",
                      "The owner changes a record and tells nobody"],
            "show": ALL,
            "links": {BO: "hide"},
            "beats": [
                {"say": "This morning the ledger moves to a new address. Ben, your payments app, knows it only by its name.",
                 "mark": ["ben"],
                 "notes": [["top", "Ben: your program", "sand"]]},
                {"say": "So Ben calls directory enquiries, and Anna reads the name from the right.",
                 "mark": ["anna"], "move": [[BA, "req", 0]],
                 "notes": [["top", "read www.example.com. from the right", "plain"]]},
                {"say": "The root book knows only who keeps `com`. The `com` book knows only who keeps the company.",
                 "voice": "The root book knows only who keeps com. The com book knows only who keeps the company.",
                 "mark": ["root", "com"],
                 "notes": [["left", "root: who runs com", "plain"], ["right", "com: who runs example.com", "plain"]]},
                {"say": "Only the company book has the address. In the code, each book is a zone, and its servers are authoritative.",
                 "mark": ["corp"],
                 "notes": [["top", "a book: a zone and its servers", "sand"]]},
                {"say": "The owner changes the company book and tells nobody. So how long does Ben call the old address?",
                 "mark": ["corp"],
                 "notes": [["top", "the owner tells nobody", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the stub asks one question, the resolver walks the tree
            "part": 1,
            "title": "Anna walks three books for one question from Ben",
            "chips": ["`getaddrinfo()` sends one question with RD", "Two referrals, then an answer with AA",
                      "One cold walk took 74 to 106 ms"],
            "show": ALL,
            "links": {BO: "hide"},
            "beats": [
                {"say": "Ben asks: do the whole job for me. In the code, that is the RD flag of the stub resolver.",
                 "voice": "Ben asks: do the whole job for me. In the code, that is the R D flag of the stub resolver.",
                 "mark": ["ben"], "move": [[BA, "req", 0]],
                 "notes": [["left", "the stub: RD, recursion desired", "plain"]]},
                {"say": "Anna is the recursive resolver. The root book gives her no address, only a referral to `com`.",
                 "voice": "Anna is the recursive resolver. The root book gives her no address, only a referral to com.",
                 "mark": ["root"], "move": [[AR, "req", 0], [AR, "msg", 900, "back"]],
                 "notes": [["top", "Anna: the recursive resolver", "sand"]]},
                {"say": "The `com` book refers her to the company book. It answers with the address and a TTL of 300.",
                 "voice": "The com book refers her to the company book. It answers with the address and a T T L of three hundred.",
                 "mark": ["corp"], "move": [[AC, "req", 0], [AC, "msg", 800, "back"], [AO, "req", 1600], [AO, "back", 2400, "back"]],
                 "notes": [["right", "AA: the original, TTL 300", "mint"]]},
                {"say": "One full walk took 74 to 106 ms.",
                 "voice": "One full walk took seventy-four to one hundred six milliseconds.",
                 "mark": ["anna"], "move": [[BA, "back", 0, "back"]],
                 "notes": [["top", "one walk: 74 to 106 ms", "plain"]]},
                {"say": "The referrals keep for 172,800 seconds, two days, so Anna rarely asks the root. But what comes back on the line?",
                 "voice": "The referrals keep for two days, so Anna rarely asks the root. But what comes back on the line?",
                 "mark": ["root"],
                 "notes": [["left", "referrals: TTL 172,800 s, two days", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: one message, from near
            "part": 2,
            "title": "The answer copies the ID of its question and repeats no name",
            "chips": ["A 12-byte header, the question, three lists", "Query 29 bytes, answer 61 bytes",
                      "UDP has no connection: only the ID matches"],
            "show": ALL,
            "links": {BO: "hide"},
            "beats": [
                {"say": "Up close, the question and the answer share one shape.",
                 "mark": ["anna"], "move": [[BA, "req", 0]],
                 "notes": [["top", "one shape for the query and the answer", "plain"]]},
                {"say": "The header starts with an ID, `0fe0`. UDP has no connection, so the answer copies the ID to match.",
                 "voice": "The header starts with an I D, four thousand sixty-four. U D P has no connection, so the answer copies the I D to match.",
                 "mark": ["ben"], "move": [[BA, "back", 0, "back"]],
                 "notes": [["left", "ID 0fe0 (4064) in both frames", "plain"]]},
                {"say": "The name goes as labels. Each answer record points back to it with 2 bytes, `c0 0c`.",
                 "voice": "The name goes as labels. Each answer record points back to it with two bytes.",
                 "mark": ["anna"],
                 "notes": [["top", "c0 0c: a pointer to offset 12", "plain"]]},
                {"say": "So the answer is only 61 bytes. A public resolver gave it a TTL of 30, not 300.",
                 "voice": "So the answer is only sixty-one bytes. A public resolver gave it a T T L of thirty, not three hundred.",
                 "mark": ["card"],
                 "notes": [["top", "answer: 61 bytes, TTL 30 from 1.1.1.1", "plain"]]},
                {"say": "A resolver keeps its copy for its own time. So what does Anna say when the ledger moves?",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 4, part 4: every answer is a copy with an expiry
            "part": 3,
            "title": "The ledger moves, and Anna reads her old card for 30 seconds",
            "chips": ["`ledger.pay.test` with a TTL of 30", "29 s, then 14 s left on the old copy",
                      "A no is a copy too, kept 60 s"],
            "callout": ["tip", "Rule", "Lower the TTL one old TTL before you move a name."],
            "show": ALL,
            "links": {BO: "hide"},
            "beats": [
                {"say": "Anna writes the address, `.40`, on a card for 30 seconds. In the code, the card is a cached copy.",
                 "voice": "Anna writes the address, ending in forty, on a card for thirty seconds. In the code, the card is a cached copy.",
                 "mark": ["card"], "set": {"card": {"total": ".40"}},
                 "notes": [["top", "the card: a copy with a TTL of 30", "sand"]]},
                {"say": "Then the owner moves the ledger to `.41`. The company book says `.41` at once.",
                 "voice": "Then the owner moves the ledger to forty-one. The company book says forty-one at once.",
                 "mark": ["corp"], "set": {"card": {"total": ".40"}},
                 "notes": [["right", "the authority: .41 at once", "mint"]]},
                {"say": "Ben asks again, and Anna reads her card: `.40`, with 29 seconds left, then 14.",
                 "voice": "Ben asks again, and Anna reads her card: forty, with twenty-nine seconds left, then fourteen.",
                 "mark": ["card"], "set": {"card": {"total": ".40", "bad": True}},
                 "move": [[BA, "req", 0], [BA, "back", 900, "back"]],
                 "notes": [["left", "the resolver: .40, 29 s then 14 s left", "danger"]]},
                {"say": "After 30 seconds the card runs out. Anna asks again and says `.41`, and nothing traveled.",
                 "voice": "After thirty seconds the card runs out. Anna asks again and says forty-one, and nothing traveled.",
                 "mark": ["card"], "set": {"card": {"total": ".41", "fresh": True}},
                 "move": [[AO, "req", 0], [AO, "back", 800, "back"]],
                 "notes": [["top", "propagation: each copy runs out alone", "plain"]]},
                {"say": "So lower the TTL one old TTL before a move. But Ben keeps copies of his own.",
                 "voice": "So lower the T T L one old T T L before a move. But Ben keeps copies of his own.",
                 "mark": ["ben"], "set": {"card": {"total": ".41"}}},
            ],
        },
        {   # chapter 5, part 5: Ben's own copies; back to the first scene
            "part": 4,
            "title": "Ben's own card and his open line keep the old address longest",
            "chips": ["`networkaddress.cache.ttl` and the pool", "The JVM saw .41 20 or 21 s after the change",
                      "A pooled connection never asks DNS again"],
            "callout": ["next", "Rule", "Give each pool a maximum connection lifetime."],
            "show": ALL,
            "set": {"card": {"total": ".41"}},
            "beats": [
                {"say": "Ben keeps a card too. The JVM keeps each lookup for 30 seconds, whatever the TTL.",
                 "voice": "Ben keeps a card too. The J V M keeps each lookup for thirty seconds, whatever the T T L.",
                 "mark": ["bcard"], "set": {"bcard": {"total": ".40", "bad": True}},
                 "notes": [["left", "JVM cache: 30 s, whatever the TTL", "plain"]]},
                {"say": "In the lab, the JVM saw `.41` 20 or 21 seconds after the change. With the cache off, it took 1 second.",
                 "voice": "The J V M saw the new address twenty or twenty-one seconds after the change. With the cache off, it took one second.",
                 "mark": ["bcard"], "set": {"bcard": {"total": ".41", "fresh": True}},
                 "notes": [["left", "default: 20 or 21 s; ttl=0: within 1 s", "plain"]]},
                {"say": "His open line keeps its first address.",
                 "mark": ["ben"], "set": {"bcard": {"total": ".41"}}, "links": {BO: "solid"},
                 "move": [[BO, "req", 0]],
                 "notes": [["right", "the pool: still on .40", "danger"]]},
                {"say": "So a payment reaches `.41` after three clocks: Anna's card, Ben's card and the pool.",
                 "voice": "So a payment reaches forty-one after three clocks: Anna's card, Ben's card and the pool.",
                 "mark": ["card", "bcard"], "set": {"bcard": {"total": ".41"}}, "links": {BO: "dashed"},
                 "notes": [["top", "three clocks: resolver, JVM, pool", "plain"]]},
                {"say": "On the next move, the pool clock ends each old line. How many copies of an address does your code keep?",
                 "mark": ["ben"], "set": {"bcard": {"total": ".41"}, "clock": {"ringing": True}}, "links": {BO: "hide"},
                 "notes": [["top", "which clock ends each copy in your code?", "mint"]]},
            ],
        },
    ],
}
