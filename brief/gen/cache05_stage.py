"""The stage of lesson cache-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: Ivy's small desk in the payments office. A book on the desk is a key in the memory of Redis, and the
   shelf across the room is the database.
2. The people: Ivy, who keeps the desks (Redis), and Leo, whose card reader sends each payment, and each retry, with a
   ticket number.
3. The stake: a payment note that vanishes lets a retry charge a card twice. A note that never leaves fills the desk:
   at 35 payments a second, that is about 3 million notes a day.
4. The search: watch the use-by stamps. A plain SET drops the stamp, and an old note leaves only when somebody touches
   it or the cleanup round finds it.
5. The first fix that fails: a desk with no limit (maxmemory 0) grows with no end. With 4 MB and noeviction, batch 3
   stops after 604 notes, and that error is right for notes.
6. The turn: a second desk holds copies of shelf books and sends one back when it is full. SIEVE beats LRU after a
   scan, and Redis samples 5 random books and sends back the one untouched longest.
7. The return: the next morning each retry finds its note, and the copies desk makes its own room. In your code: which
   Redis holds data that nobody can rebuild?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the desk and the shelf of the lesson on
the buffer pool (store-03), for the same idea (a small fast place, a full desk, which book goes back). The paper tabs of
that lesson are the visited bits of SIEVE, and the use-by stamp is the TTL. Each number of the stage is a number of
the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ivy stands on the centre line. The notes desk and the
copies desk are a mirror pair at the back, with links to Ivy along v = 0 and u = 0. The shelf is on the centre line at
the back, with a link to the copies desk along v = 11. Leo and the memory gauge are a mirror pair in front; Leo's link to
Ivy runs along u = 0.
"""

LI, IN, IC, CS = "li", "in", "ic", "cs"     # Leo and Ivy, Ivy and the notes desk, Ivy and the copies desk, copies and shelf

NOTES = ["navy", "red", "camel", "green"]
STAMPS = [["navy", "slip"], ["red", "slip"], ["camel", "slip"], ["green", "slip"]]
COPIES = ["plum", "grey", "camel", "navy"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. Ivy stands in the middle. A desk of payment notes stands at the back left, and a desk "
           "of book copies stands at the back right. A shelf of books stands at the back in the middle. Leo, with a "
           "card reader, stands in front on the left, and a memory gauge stands in front on the right.",
    "legend": [["a payment or a retry from Leo", "req"], ["an answer", "back"], ["a note or a copy that Ivy writes", "write"],
               ["a book that goes back", "empty"]],
    "view": {"wide": [-350, -226, 700, 430], "phone": [-170, -226, 340, 480]},
    "slots": {
        "top": {"wide": [0, -206], "phone": [0, -210]},
        "left": {"wide": [-200, 160], "phone": [0, 190]},
        "right": {"wide": [200, 160], "phone": [0, 220]},
    },
    "things": {
        "ivy": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Ivy",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "notes": {"kind": "SlipDesk", "at": [-11, 0], "phone": [-7, 0], "name": "Notes desk",
                  "opts": {"books": NOTES, "sign": "notes"}},
        "copies": {"kind": "SlipDesk", "at": [0, 11], "phone": [0, 7], "name": "Copies desk",
                   "opts": {"books": COPIES, "sign": "copies"}},
        "shelf": {"kind": "Shelf", "at": [-11, 11], "phone": [-7, 7], "name": "Shelf", "tag": "over"},
        "leo": {"kind": "Person", "at": [0, -8], "phone": [0, -7], "name": "Leo",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light",
                         "hair": "#a0703c"}},
        "gauge": {"kind": "Gauge", "at": [8, 0], "phone": [7, 0], "name": "Memory", "opts": {"value": .3}},
    },
    "links": {
        LI: ["leo", "ivy", {"heads": "both"}],
        IN: ["ivy", "notes", {"heads": "both"}],
        IC: ["ivy", "copies", {"heads": "both"}],
        CS: ["copies", "shelf", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the note with its use-by stamp, and the SET that drops it
            "part": 0,
            "title": "A plain SET drops the use-by stamp",
            "chips": ["`SET idem:7f3a pending EX 86400`", "A plain `SET` makes `TTL` answer -1",
                      "A lost note charges a card twice"],
            "callout": ["warn", "Rule", "A plain SET makes a key permanent. Add KEEPTTL to keep the deadline."],
            "show": ["ivy", "notes", "copies", "shelf", "leo", "gauge"],
            "links": {IC: "hide", CS: "hide"},
            "set": {"notes": {"books": [["navy", "slip"], ["red", "slip"], None, None]}, "copies": {"books": [None, None, None, None]}},
            "beats": [
                {"say": "Leo's card reader sends each payment with a ticket number. Ivy writes a note for each one.",
                 "mark": ["leo"], "move": [[LI, "req", 0], [IN, "write", 900]],
                 "notes": [["top", "the desk: the memory of Redis", "sand"]]},
                {"say": "A retry with the same ticket gets the first answer, so the card is not charged twice.",
                 "mark": ["notes"], "move": [[LI, "req", 0], [LI, "back", 900, "back"]]},
                {"say": "In the code, the note is an idempotency key. Its use-by stamp is a TTL: `EX 86400`.",
                 "voice": "In the code, the note is an idempotency key. Its use-by stamp is a time to live of one day.",
                 "mark": ["notes"],
                 "notes": [["left", "a stamp: the TTL of the key", "sand"]]},
                {"say": "At 35 payments a second, that is about 3 million notes a day.",
                 "voice": "At thirty-five payments a second, that is about three million notes a day.",
                 "mark": ["notes"], "set": {"notes": {"books": STAMPS}}},
                {"say": "Then a refactor writes a plain `SET`. The stamp falls out, and `TTL` answers -1.",
                 "voice": "Then a refactor writes a plain set. The stamp falls out, and the time to live answers minus one.",
                 "mark": ["notes"], "set": {"notes": {"books": [["navy", "slip"], ["red", "slip"], ["camel", "mark"], ["green", "slip"]]}},
                 "notes": [["left", "plain SET: TTL -1, it lives forever", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: lazy and active expiry
            "part": 1,
            "title": "An expired note leaves the desk later",
            "chips": ["`CONFIG GET hz` answers 10", "500,000 notes gone 1.7 to 2.1 s late",
                      "A wave holds the thread in 25 ms slices"],
            "show": ["ivy", "notes", "copies", "shelf", "leo", "gauge"],
            "links": {IC: "hide", CS: "hide"},
            "set": {"notes": {"books": STAMPS}, "copies": {"books": [None, None, None, None]}},
            "beats": [
                {"say": "When Leo asks for a note past its stamp, Ivy throws it away. She answers as if it never existed.",
                 "mark": ["notes"], "set": {"notes": {"books": [["navy", "slip"], ["red", "late"], ["camel", "slip"], ["green", "slip"]]}},
                 "move": [[LI, "req", 0], [LI, "back", 900, "back"]],
                 "notes": [["left", "lazy expiry: checked on each read", "plain"]]},
                {"say": "Most notes get no second read. So 10 times a second, Ivy checks 20 notes with a stamp.",
                 "voice": "Most notes get no second read. So ten times a second, Ivy checks twenty notes with a stamp.",
                 "mark": ["ivy"], "move": [[IN, "req", 0]]},
                {"say": "If over 10% are old, she checks 20 more. She stops after 25 ms.",
                 "voice": "If over ten percent are old, she checks twenty more. She stops after twenty-five milliseconds.",
                 "mark": ["ivy"], "move": [[IN, "empty", 0, "back"]],
                 "notes": [["left", "active expiry: 20 keys, 25 ms at most", "plain"]]},
                {"say": "In the code, 500,000 notes with one deadline left 1.7 to 2.1 seconds later.",
                 "voice": "In the code, five hundred thousand notes with one deadline left one point seven to two point one seconds later.",
                 "mark": ["notes"], "set": {"notes": {"books": [None, None, None, None]}},
                 "notes": [["left", "500,000 keys: gone after 1.7 to 2.1 s", "mint"]]},
                {"say": "So old notes leave on their own. But what stops new notes from filling the desk?",
                 "mark": ["gauge"], "set": {"notes": {"books": STAMPS}, "gauge": {"value": .6}}},
            ],
        },
        {   # chapter 3, part 3: a full notes desk refuses the write
            "part": 2,
            "title": "A full notes desk refuses new notes",
            "chips": ["`maxmemory 4mb` with `noeviction`", "Batch 3 stopped after 604 keys",
                      "With `maxmemory 0`, nothing stops it"],
            "show": ["ivy", "notes", "copies", "shelf", "leo", "gauge"],
            "links": {IC: "hide", CS: "hide"},
            "set": {"notes": {"books": STAMPS}, "copies": {"books": [None, None, None, None]}, "gauge": {"value": .6}},
            "beats": [
                {"say": "By default, Ivy's desk has no limit: `maxmemory` answers 0. Nothing stops the notes from growing.",
                 "voice": "By default, Ivy's desk has no limit: max memory answers zero. Nothing stops the notes from growing.",
                 "mark": ["gauge"], "set": {"gauge": {"value": .8}},
                 "notes": [["right", "maxmemory 0: no limit", "danger"]]},
                {"say": "So a lab desk gets 4 MB and `noeviction`. Then it takes batches of 800 keys.",
                 "voice": "So a lab desk gets four megabytes and no eviction. Then it takes batches of eight hundred keys.",
                 "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "4 MB"}, "gauge": {"value": .5}},
                 "move": [[LI, "req", 0], [IN, "write", 700]]},
                {"say": "Batch 3 stopped after 604 keys with an out-of-memory error. Reads and deletes still worked.",
                 "voice": "Batch three stopped after six hundred four keys with an out-of-memory error. Reads and deletes still worked.",
                 "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "gauge": {"value": .95}},
                 "move": [[LI, "req", 0], [LI, "back", 900, "back"]],
                 "notes": [["left", "OOM command not allowed", "danger"]]},
                {"say": "For payment notes, that error is right. A lost note lets a retry charge twice.",
                 "mark": ["notes"], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "gauge": {"value": .95}},
                 "notes": [["left", "an error gets seen; a lost note does not", "mint"]]},
                {"say": "In the code, keep `maxmemory` well below the container memory. But a desk of copies must make room.",
                 "voice": "In the code, keep max memory well below the container memory. But a desk of copies must make room.",
                 "mark": ["copies"], "set": {"notes": {"books": STAMPS, "sign": "4 MB", "bad": True}, "copies": {"books": COPIES}},
                 "links": {IC: "solid", CS: "solid"}},
            ],
        },
        {   # chapter 4, part 4: which copy goes back: LRU and SIEVE
            "part": 3,
            "title": "SIEVE beats LRU after a nightly scan",
            "chips": ["`PolicyDemo`: a million Zipf requests", "Misses: FIFO 29.8%, LRU 26.1%, SIEVE 21.6%",
                      "A scan pushes LRU to 29.0%"],
            "show": ["ivy", "notes", "copies", "shelf", "leo", "gauge"],
            "set": {"notes": {"books": STAMPS, "sign": "notes", "bad": False}, "copies": {"books": COPIES}, "gauge": {"value": .9}},
            "beats": [
                {"say": "The copies desk holds copies of shelf books. When it is full, one copy goes back.",
                 "mark": ["copies"], "move": [[CS, "empty", 0], [CS, "write", 1100, "back"]],
                 "notes": [["right", "a copy goes back: an eviction", "sand"]]},
                {"say": "LRU sends back the copy that nobody read for longest.",
                 "voice": "L R U sends back the copy that nobody read for longest.",
                 "mark": ["copies"], "move": [[IC, "req", 0], [IC, "back", 800, "back"]]},
                {"say": "A nightly report reads each copy once. Each scanned copy looks recent, and the popular copies go back.",
                 "mark": ["copies"], "set": {"copies": {"books": [["plum", "mark"], "grey", "camel", ["navy", "mark"]]}},
                 "notes": [["right", "a one-time scan pushes out the hot keys", "danger"]]},
                {"say": "SIEVE tabs a copy at each read. The hand sends back the first copy with no tab.",
                 "voice": "Sieve tabs a copy at each read. The hand sends back the first copy with no tab.",
                 "mark": ["copies"], "set": {"copies": {"books": [["plum", "tab"], "grey", ["camel", "tab"], ["navy", "tab"]]}},
                 "move": [[CS, "empty", 0]]},
                {"say": "In the code, LRU missed 26.1%, and SIEVE 21.6%. Which rule does Redis use?",
                 "voice": "In the code, L R U missed twenty-six point one percent, and Sieve twenty-one point six. Which rule does Redis use?",
                 "mark": ["copies"], "set": {"copies": {"books": [["plum", "tab"], "grey", ["camel", "tab"], ["navy", "tab"]]}},
                 "notes": [["right", "LRU 26.1% to 29.0%, SIEVE 21.6%", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: Redis samples 5 keys; back to the first scene
            "part": 4,
            "title": "Redis samples 5 books, sends one back",
            "chips": ["`maxmemory-policy allkeys-lru`", "LRU kept 200 of 200 hot keys, random 127 to 133",
                      "`allkeys-lru` on the notes charges twice"],
            "callout": ["insight", "Rule", "Data gets noeviction and an alert. A cache gets allkeys-lru."],
            "show": ["ivy", "notes", "copies", "shelf", "leo", "gauge"],
            "set": {"notes": {"books": STAMPS, "sign": "notes", "bad": False}, "copies": {"books": COPIES}, "gauge": {"value": .9}},
            "beats": [
                {"say": "Redis keeps no exact list. It picks 5 random keys, and keeps the best in a pool of 16.",
                 "voice": "Redis keeps no exact list. It picks five random keys, and keeps the best in a pool of sixteen.",
                 "mark": ["copies"], "set": {"copies": {"books": [["plum", "mark"], "grey", ["camel", "mark"], "navy"]}},
                 "move": [[IC, "req", 0]],
                 "notes": [["right", "5 random keys, a pool of 16", "plain"]]},
                {"say": "It sends back the key idle longest, until the desk is under the limit.",
                 "mark": ["copies"], "set": {"copies": {"books": [None, "grey", ["camel", "mark"], "navy"]}, "gauge": {"value": .7}},
                 "move": [[CS, "empty", 0]]},
                {"say": "With `allkeys-lru`, all 200 hot keys stayed. With `allkeys-random`, only 127 to 133 did.",
                 "voice": "With all keys L R U, all two hundred hot keys stayed. With random, only about one hundred thirty did.",
                 "mark": ["copies"],
                 "notes": [["right", "hot keys kept: 200 of 200, not 127", "mint"]]},
                {"say": "The same rule on the notes desk sends old notes away, and a retry charges twice.",
                 "mark": ["notes"],
                 "notes": [["left", "allkeys-lru on data: a double charge", "danger"]]},
                {"say": "Next morning, each retry of Leo finds its note. Which Redis in your code holds data that nobody can rebuild?",
                 "mark": ["leo"], "move": [[LI, "req", 0], [LI, "back", 900, "back"]]},
            ],
        },
    ],
}
