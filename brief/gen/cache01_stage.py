"""The stage of lesson cache-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the till of your coffee shop at the morning rush. The fraud check of each card payment needs the
   details of one shop, and the official details sit in the notebook in the back office.
2. The people: Anna, the cashier at the till, and Ben, the owner, who keeps the notebook.
3. The stake: each walk to the back office makes the next customer wait, and the back office gets one question for
   each tap.
4. The search: one lookup, from near: a note by the till answers at once (a hit); a walk to the notebook is the slow
   rung (an SSD read is about 750 RAM reads).
5. The first fix: more notes, and "98% hits" reads as nearly perfect. But the back office feels only the misses, and
   ten times the notes only halves the walks.
6. The turn: count the misses a second, give notes to the few shops that get most of the taps, and size the board
   from the miss-ratio curve. A note is a copy: the notebook stays the record.
7. The return: the next rush, Anna reads most shops from fresh notes. In your service: what are the misses a second?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the sticky note by the till (the
cache entry) in front of the notebook of the lesson "What a data system is" (the record), as the note
brief/retrofit/cache-01.md names it. The cache track builds on the same note. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna and the till are on the centre line. The notebook
(left, link along v = 0) and the gauge of the back office (right) are a mirror pair at the back. The sticky note
(left, link along u = 0) and the stopwatch (right, link along v = 0) are a mirror pair in front. Ben stands behind the
notebook (link along u = -10).
"""

AS, AB, AW, BB = "as", "ab", "aw", "bb"   # Anna-note, Anna-notebook, Anna-stopwatch, Ben-notebook

ALL = ["anna", "till", "sticky", "book", "gauge", "watch", "ben"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. Anna, the cashier, stands in the middle with the till in front of her. A sticky "
           "note stands on her left, and a stopwatch on her right. At the back, the notebook lies on the left. Ben, "
           "the owner, stands behind it. A gauge for the load of the back office stands on the right.",
    "legend": [["a walk to the notebook: a miss", "req"], ["the shop details that come back", "back"],
               ["a change to the record", "write"]],
    "view": {"wide": [-350, -186, 700, 382], "phone": [-170, -236, 340, 440]},
    "slots": {
        "top": {"wide": [0, -168], "phone": [0, -218]},
        "left": {"wide": [-215, 166], "phone": [0, 150]},
        "right": {"wide": [215, 166], "phone": [0, 180]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-10, 0], "phone": [-6, 0], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 9, "fresh": False}},
        "ben": {"kind": "Person", "at": [-10, 4], "phone": [-6, 6], "name": "Ben", "tag": "over",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "gauge": {"kind": "Gauge", "at": [0, 10], "phone": [0, 6], "name": "Back-office load", "tag": "over",
                  "opts": {"value": .45}},
        "anna": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Anna",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "till": {"kind": "Till", "at": [6, -6], "phone": [4, -4], "name": "Till"},
        "sticky": {"kind": "StickyNote", "at": [0, -8], "phone": [0, -6], "name": "Note by the till",
                   "opts": {"total": "shop"}},
        "watch": {"kind": "Stopwatch", "at": [8, 0], "phone": [6, 0], "name": "Stopwatch", "opts": {"value": .3}},
    },
    "links": {
        AS: ["anna", "sticky", {"heads": "both"}],
        AB: ["anna", "book", {"heads": "both"}],
        AW: ["anna", "watch", {"heads": "end"}],
        BB: ["ben", "book", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the ladder, and a copy one rung up
            "part": 0,
            "title": "A note by the till saves the walk",
            "chips": ["`LatencyDemo`: a chain of reads", "An SSD read: 91 microseconds, about 750 RAM reads",
                      "Each tap waits for the slow rung"],
            "show": ALL,
            "set": {"sticky": {"total": "", "bad": False}, "gauge": {"value": .8}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "Card payments pour in, and the fraud check needs the details of each shop.",
                 "mark": ["till"],
                 "notes": [["top", "each tap asks for one shop", "plain"]]},
                {"say": "Anna finds them in the notebook in the back office. Each walk makes the next customer wait.",
                 "mark": ["book"], "move": [[AB, "req", 0], [AB, "back", 900, "back"]],
                 "notes": [["left", "the notebook: the table merchants", "sand"]]},
                {"say": "On the test Mac, one SSD read took 91 microseconds. That is about 750 reads from RAM.",
                 "voice": "On the test Mac, one S S D read took ninety-one microseconds. That is about seven hundred fifty reads from RAM.",
                 "mark": ["watch"], "set": {"watch": {"value": .9}}, "move": [[AW, "req", 0]],
                 "notes": [["right", "an SSD read: about 750 RAM reads", "danger"]]},
                {"say": "So Anna copies the busiest shop onto a sticky note. In the code, the note is a cache.",
                 "mark": ["sticky"], "set": {"sticky": {"total": "shop", "fresh": True}},
                 "notes": [["left", "the note: a cache entry", "sand"]]},
                {"say": "The note answers at once: a hit. But the till holds a few notes, so which shops get one?",
                 "mark": ["sticky"], "set": {"watch": {"value": .1}}, "move": [[AS, "back", 0, "back"]],
                 "notes": [["top", "a hit: the copy is close", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: skew, a few keys get most of the requests
            "part": 1,
            "title": "A few shops get most of the taps",
            "chips": ["`SkewDemo`: Zipf shares over a million shops", "At α = 1, the top 1% get 68%",
                      "69% of the shops came once only"],
            "show": ALL,
            "set": {"sticky": {"total": "shop", "bad": False, "fresh": False}, "watch": {"value": .1}, "gauge": {"value": .5}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "Suppose each shop is equally popular. Then notes for 10% of the shops answer 10% of the taps.",
                 "voice": "Suppose each shop is equally popular. Then notes for ten percent of the shops answer ten percent of the taps.",
                 "mark": ["sticky"],
                 "notes": [["top", "equal shops: 10% of notes, 10% of taps", "danger"]]},
                {"say": "Real taps are not like that: a supermarket chain pays thousands of times a minute.",
                 "mark": ["anna"], "move": [[AS, "back", 0, "back"], [AS, "back", 500, "back"], [AS, "back", 1000, "back"]]},
                {"say": "At α = 1, the top 1% of the shops get 68% of the taps. That is skew.",
                 "voice": "At alpha one, the top one percent of the shops get sixty-eight percent of the taps. That is skew.",
                 "mark": ["sticky"],
                 "notes": [["left", "α = 1: the top 1% get 68%", "sand"]]},
                {"say": "In a million taps, 69% of the 217,407 shops came once only.",
                 "voice": "In a million taps, sixty-nine percent of the two hundred seventeen thousand four hundred seven shops came once only.",
                 "mark": ["book"], "move": [[AB, "req", 0], [AB, "back", 900, "back"]],
                 "notes": [["right", "217,407 shops, 69% once only", "danger"]]},
                {"say": "A note cannot help a shop that never comes back. How busy is the back office now?",
                 "mark": ["gauge"]},
            ],
        },
        {   # chapter 3, part 3: count the misses, not the hits
            "part": 2,
            "title": "99% hits sends a tenth of the walks",
            "chips": ["Queries = (1 - h) x lookups", "90% hits: 10,000 queries; 99%: 1,000",
                      "98% hits still sends 400 queries a second"],
            "callout": ["insight", "Rule", "Report misses a second next to the hit ratio."],
            "show": ALL,
            "set": {"sticky": {"total": "shop", "bad": False, "fresh": False}, "watch": {"value": .1}, "gauge": {"value": .5}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "At the busiest hour, Anna makes 100,000 lookups a second. With 90% hits, 10,000 still walk.",
                 "voice": "At the busiest hour, Anna makes one hundred thousand lookups a second. With ninety percent hits, ten thousand still walk.",
                 "mark": ["gauge"], "set": {"gauge": {"value": .9}}, "move": [[AB, "req", 0], [AB, "req", 400]],
                 "notes": [["left", "90% hits: 10,000 queries a second", "danger"]]},
                {"say": "More notes give 99% hits: nine points more, and a tenth of the walks.",
                 "voice": "More notes give ninety-nine percent hits: nine points more, and a tenth of the walks.",
                 "mark": ["gauge"], "set": {"gauge": {"value": .3}}, "move": [[AS, "back", 0, "back"]],
                 "notes": [["right", "99% hits: 1,000 queries a second", "mint"]]},
                {"say": "In the code, the walk is a database query. Only the misses reach the database.",
                 "mark": ["book"], "move": [[AB, "req", 0]],
                 "notes": [["top", "the database feels only the misses", "sand"]]},
                {"say": "At 99.9% hits, the mean lookup hardly moves. The database gets ten times fewer queries again.",
                 "voice": "At ninety-nine point nine percent hits, the mean lookup hardly moves. The database gets ten times fewer queries again.",
                 "mark": ["gauge"], "set": {"gauge": {"value": .1}},
                 "notes": [["right", "99.9% hits: 100 queries a second", "mint"]]},
                {"say": "About one payment in four with 30 lookups waits for a walk. So how many notes are enough?",
                 "voice": "About one payment in four with thirty lookups waits for a walk. So how many notes are enough?",
                 "mark": ["till"],
                 "notes": [["top", "30 lookups at 99%: about 74% all hit", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: size a cache with a miss-ratio curve
            "part": 3,
            "title": "Ten times the notes halves the walks",
            "chips": ["`MissRatioDemo`: LRU over 100,000 keys", "α = 1: 49.3% misses at 1,000, 26.1% at 10,000",
                      "A loop over 1,001 keys misses each time"],
            "show": ALL,
            "set": {"sticky": {"total": "shop", "bad": False, "fresh": False}, "watch": {"value": .1}, "gauge": {"value": .3}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "Anna keeps the board full with one rule: the note with the longest wait goes. In the code, that is LRU.",
                 "voice": "Anna keeps the board full with one rule: the note with the longest wait goes. In the code, that is L R U.",
                 "mark": ["sticky"],
                 "notes": [["top", "LRU: least recently used goes", "sand"]]},
                {"say": "She replays a million taps through boards of four sizes: the miss-ratio curve.",
                 "mark": ["sticky"], "move": [[AS, "back", 0, "back"], [AB, "req", 600]]},
                {"say": "With 1,000 notes, 49.3% of the taps still walk. With 10,000, 26.1% walk.",
                 "voice": "With one thousand notes, forty-nine point three percent of the taps still walk. With ten thousand, twenty-six point one percent walk.",
                 "mark": ["gauge"], "set": {"gauge": {"value": .5}}, "move": [[AB, "req", 0], [AB, "req", 500]],
                 "notes": [["left", "1,000 keys: 49.3% misses", "danger"], ["right", "10,000 keys: 26.1% misses", "plain"]]},
                {"say": "A nightly job reads 1,001 shops in a loop through 1,000 notes. Each tap misses.",
                 "voice": "A nightly job reads one thousand one shops in a loop through one thousand notes. Each tap misses.",
                 "mark": ["book"], "set": {"gauge": {"value": .95}},
                 "move": [[AB, "req", 0], [AB, "req", 300], [AB, "req", 600]],
                 "notes": [["top", "1,001 keys in 1,000 slots: each misses", "danger"]]},
                {"say": "The skew decides what each note buys. But what if a note goes wrong?",
                 "mark": ["sticky"], "set": {"gauge": {"value": .3}}},
            ],
        },
        {   # chapter 5, part 5: a copy can be lost or wrong; back to the first scene
            "part": 4,
            "title": "A note is a copy, never the record",
            "chips": ["`INFO stats`: keyspace hits and misses", "After `FLUSHALL`, each read misses",
                      "A stale note after the record changes"],
            "show": ALL,
            "set": {"sticky": {"total": "shop", "bad": False, "fresh": False}, "watch": {"value": .1}, "gauge": {"value": .3}},
            "beats": [
                {"say": "Ben changes the country of a shop in the notebook. Nobody tells the note.",
                 "mark": ["ben"], "move": [[BB, "write", 0]],
                 "notes": [["top", "the notebook: the system of record", "sand"]]},
                {"say": "Now the note is wrong. A date on the note, a TTL, limits how long it stays wrong.",
                 "voice": "Now the note is wrong. A date on the note, a T T L, limits how long it stays wrong.",
                 "mark": ["sticky"], "set": {"sticky": {"bad": True}},
                 "notes": [["left", "a TTL limits how long a copy is wrong", "plain"]]},
                {"say": "In the code, `FLUSHALL` empties Redis. Each read misses, and the database takes the full load.",
                 "voice": "In the code, flush all empties Redis. Each read misses, and the database takes the full load.",
                 "mark": ["gauge"], "set": {"sticky": {"total": "", "bad": False}, "gauge": {"value": .95}},
                 "move": [[AB, "req", 0], [AB, "req", 300], [AB, "req", 600]],
                 "notes": [["right", "after FLUSHALL, each read misses", "danger"]]},
                {"say": "So never keep the only copy on a note. A payment that went through belongs in the notebook.",
                 "mark": ["book"],
                 "notes": [["top", "never keep the only copy in a cache", "danger"]]},
                {"say": "Next rush, Anna reads most shops from fresh notes. In your service, what are the misses a second?",
                 "mark": ["sticky"], "set": {"sticky": {"total": "shop", "fresh": True}, "gauge": {"value": .3}},
                 "move": [[AS, "back", 0, "back"]],
                 "notes": [["top", "your cache: what are its misses a second?", "mint"]]},
            ],
        },
    ],
}
