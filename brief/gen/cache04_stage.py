"""The stage of lesson cache-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the town fair, where each visitor pays at the stalls by card. Mia keeps the counts for the card team: who
   came, how many different cards, and where.
2. The people: Mia, who keeps the counts at the fair office, and Omar, who checks each card at the gate (the fraud
   check).
3. The stake: Mia's first list is a set of card ids. A million cards take 37,277,582 bytes, and a set for each stall and
   hour grows with each new card.
4. The search: ask which question you need: did card 417 come today? How many different cards came? Which terminals
   are near? Is this card on the stolen list?
5. The first fix that fails: a peg for each card number (a bitmap) is 280 times smaller, but a random big card id has
   no hole: the offset is out of range.
6. The turn: each visitor flips a coin, and Mia keeps the longest run of tails in 16,384 groups (a HyperLogLog, 12 KB).
   A map in cells finds near terminals, and Omar's row of bits gives a "no" that is always right (a Bloom filter).
7. The return: at closing time, each of Mia's counts fits in kilobytes, and each one is roughly right. In your code:
   must this answer be exact?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the fair with
the coin flips (a daily scene, and not used for another idea in the course). The peg board, the map in cells and the
gate stand at the same fair. The gate is the check before the database, as in the rest of the course. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Mia's desk is on the centre line. The peg board and the
coin slate are a mirror pair at the back, with links to Mia along v = 0 and u = 0. The map and the gate are a mirror
pair in front, with links to Mia along u = 0 and v = 0. The stolen-card table stands behind the gate (link along
u = 9), and the visitors stand on the far left, at the mirror place of the table, with a link to the map along v = -9.
"""

MP, MS, MM, MG, GD, VM = "mp", "ms", "mm", "mg", "gd", "vm"   # Mia and the board, slate, map, gate; gate and table; visitors and map

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric fair office. Mia sits at a desk in the middle. A peg board with two rows of holes stands at "
           "the back left, and a chalk slate with a coin stands at the back right. A map of the fair lies on a low "
           "table in front on the left, with visitors beside it. A gate with Omar stands in front on the right, and "
           "a database of stolen cards stands behind the gate.",
    "legend": [["a card that pays, or a question", "req"], ["an answer", "back"], ["a mark that Mia writes", "write"],
               ["a card that goes on to the database", "msg"]],
    "view": {"wide": [-350, -200, 700, 440], "phone": [-170, -200, 340, 470]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -184]},
        "left": {"wide": [-190, 214], "phone": [0, 200]},
        "right": {"wide": [190, 214], "phone": [0, 230]},
    },
    "things": {
        "mia": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Mia, counts",
                "opts": {"sign": "counts", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "pegs": {"kind": "PegBoard", "at": [-11, 0], "phone": [-8, 0], "name": "Peg board", "tag": "over",
                 "opts": {"title": "day 1", "on": []}},
        "slate": {"kind": "CoinSlate", "at": [0, 11], "phone": [0, 8], "name": "Coin slate", "tag": "over",
                  "opts": {"run": "0", "coin": "none"}},
        "map": {"kind": "FairMap", "at": [0, -9], "phone": [0, -7], "name": "Map of terminals",
                "opts": {"pins": [[0, 0], [1, 1], [1, 2], [2, 1], [3, 0]]}},
        "gate": {"kind": "Gate", "at": [9, 0], "phone": [6, 0], "name": "Gate", "opts": {"arm": "-V"}},
        "omar": {"kind": "Person", "at": [13, 1], "phone": [10, 0], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "db": {"kind": "Cylinder", "at": [9, 9], "phone": None, "name": "Stolen cards", "tag": "over"},
        "crowd": {"kind": "Crowd", "at": [-9, -9], "phone": None, "name": "Visitors", "opts": {"people": 5}},
    },
    "links": {
        MP: ["mia", "pegs", {"heads": "end"}],
        MS: ["mia", "slate", {"heads": "end"}],
        MM: ["mia", "map", {"heads": "both"}],
        MG: ["mia", "gate", {"heads": "both"}],
        GD: ["gate", "db", {"heads": "both"}],
        VM: ["crowd", "map", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a set of card ids is big; one peg for each card number
            "part": 0,
            "title": "One peg for each card, 280 times less",
            "chips": ["`SETBIT cards:active:day1 417 1`", "A set: 37,277,582 bytes; a bitmap: 131,094",
                      "A random big id: offset out of range"],
            "show": ["mia", "pegs", "slate", "map", "gate", "omar", "db", "crowd"],
            "links": {GD: "hide"},
            "beats": [
                {"say": "At the town fair, each visitor pays by card. Mia counts the active cards each day.",
                 "mark": ["mia"], "move": [[VM, "req", 0]],
                 "notes": [["top", "the fair: a day of card payments", "sand"]]},
                {"say": "Her first list, a set of a million card ids, takes 37,277,582 bytes.",
                 "voice": "Her first list, a set of a million card ids, takes about thirty-seven million bytes.",
                 "mark": ["mia"],
                 "notes": [["left", "a set: 37,277,582 bytes", "danger"]]},
                {"say": "So each card gets a small number and a hole. A peg goes in when the card pays.",
                 "mark": ["pegs"], "set": {"pegs": {"on": [2, 7, 9, 12]}}, "move": [[MP, "write", 0]]},
                {"say": "In the code, that is a bitmap. A million bits take 131,094 bytes, about 280 times less.",
                 "voice": "In the code, that is a bitmap. A million bits take about one hundred thirty-one thousand bytes, about almost three hundred times less.",
                 "mark": ["pegs"], "set": {"pegs": {"on": [2, 7, 9, 12]}},
                 "notes": [["left", "a bitmap: 131,094 bytes", "mint"]]},
                {"say": "But a random big card id has no hole. How do you count cards with no number?",
                 "mark": ["pegs"], "set": {"pegs": {"on": [2, 7, 9, 12], "mark": 15}},
                 "notes": [["left", "4294967296: offset out of range", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the coin runs, in 16,384 groups
            "part": 1,
            "title": "Coin runs count 100,000 cards in 12 KB",
            "chips": ["`PFADD`, `PFCOUNT`, `PFMERGE`", "100,000 cards came out as 101,058",
                      "Add hourly counts, and a card counts twice"],
            "show": ["mia", "pegs", "slate", "map", "gate", "omar", "db", "crowd"],
            "set": {"pegs": {"on": [2, 7, 9, 12]}},
            "links": {GD: "hide"},
            "beats": [
                {"say": "Now the team wants different cards per stall and hour, and sets grow.",
                 "mark": ["mia"],
                 "notes": [["left", "a set of 100,000 cards: 4,361,843 bytes", "danger"]]},
                {"say": "So each visitor flips a coin until heads. Mia keeps only the longest run of tails.",
                 "mark": ["slate"], "set": {"slate": {"run": "4", "coin": "tails"}}, "move": [[MS, "write", 0]]},
                {"say": "A run of 10 tails turns up about once in 1,024 tries: about a thousand people.",
                 "voice": "A run of ten tails turns up about once in one thousand twenty-four tries: about a thousand people.",
                 "mark": ["slate"], "set": {"slate": {"run": "10", "coin": "heads"}}, "move": [[MS, "write", 0]],
                 "notes": [["right", "a run of 10: about 1,024 tries", "sand"]]},
                {"say": "In the code, a HyperLogLog uses hashes and 16,384 groups, in 14,364 bytes.",
                 "voice": "In the code, a hyper log log uses hashes and about sixteen thousand groups, in about fourteen thousand bytes.",
                 "mark": ["slate"], "set": {"slate": {"cells": True, "coin": "none"}},
                 "notes": [["right", "a HyperLogLog: 14,364 bytes", "mint"]]},
                {"say": "For 100,000 cards, it said 101,058: close, not exact. Then the fraud team asks where a card paid.",
                 "voice": "For one hundred thousand cards, it said one hundred one thousand fifty-eight: close, not exact. Then the fraud team asks where a card paid.",
                 "mark": ["slate"], "set": {"slate": {"cells": True, "coin": "none"}},
                 "notes": [["right", "100,000 cards: 101,058", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: the map in cells, a geo index
            "part": 2,
            "title": "Near terminals share a cell on the map",
            "chips": ["`GEOSEARCH terminals ... BYRADIUS 5 km`", "`t-centraal` shares 26 bits, `t-utrecht` 16",
                      "Latitude 89 fails; distances err up to 0.5%"],
            "show": ["mia", "pegs", "slate", "map", "gate", "omar", "db", "crowd"],
            "set": {"pegs": {"on": [2, 7, 9, 12]}, "slate": {"cells": True, "coin": "none"}},
            "links": {GD: "hide"},
            "beats": [
                {"say": "Mia pins each terminal on a map of cells. Points in one cell share the first bits.",
                 "mark": ["map"], "move": [[MM, "req", 0], [MM, "back", 900, "back"]]},
                {"say": "In the code, the map is a sorted set, scored by a 52-bit geohash.",
                 "voice": "In the code, the map is a sorted set, scored by a fifty-two bit geohash.",
                 "mark": ["map"],
                 "notes": [["top", "a geo index: a sorted set of geohashes", "plain"]]},
                {"say": "`t-centraal`, 0.81 km from `t-dam`, shares 26 bits. `t-utrecht`, 35.05 km away, shares 16.",
                 "voice": "T centraal, zero point eight one kilometres from T dam, shares twenty-six bits. T Utrecht, thirty-five kilometres away, shares sixteen.",
                 "mark": ["map"], "set": {"map": {"mark": [1, 1]}},
                 "notes": [["top", "0.81 km: 26 bits; 35.05 km: 16 bits", "plain"]]},
                {"say": "A point near a border shares few bits, so a search reads its cell and 8 neighbours.",
                 "voice": "A point near a border shares few bits, so a search reads its cell and eight neighbours.",
                 "mark": ["map"], "set": {"map": {"near": [1, 1]}},
                 "notes": [["top", "a search: one cell and 8 neighbours", "mint"]]},
                {"say": "A card pays at `t-dam`, then 12 minutes later at `t-utrecht`. Omar must stop it at the gate.",
                 "voice": "A card pays at T dam, then twelve minutes later at T Utrecht. Omar must stop it at the gate.",
                 "mark": ["omar"], "set": {"map": {"near": [1, 1]}}, "move": [[MG, "msg", 0]],
                 "notes": [["top", "35.05 km in 12 minutes: 175 km an hour", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the Bloom filter at the gate; back to the first scene
            "part": 3,
            "title": "The filter's no is always right",
            "chips": ["`BF.EXISTS breached:cards fp:0b77e310`", "A million others gave 503 false maybes",
                      "A false maybe blocks an honest customer"],
            "callout": ["insight", "Rule", "Decide first if the answer must be exact."],
            "show": ["mia", "pegs", "slate", "map", "gate", "omar", "db", "crowd"],
            "set": {"pegs": {"on": [2, 7, 9, 12]}, "slate": {"cells": True, "coin": "none"}, "map": {"near": [1, 1]}},
            "beats": [
                {"say": "Omar keeps a row of bits, and each stolen card sets several of them. A 0 proves the card was never added.",
                 "voice": "Omar keeps a row of bits, and each stolen card sets several of them. A zero proves the card was never added.",
                 "mark": ["gate"], "move": [[MG, "req", 0], [MG, "back", 900, "back"]],
                 "notes": [["right", "a 0: never added, skip the database", "mint"]]},
                {"say": "In the code, that is a Bloom filter, built into Redis 8. A maybe goes on to the database.",
                 "voice": "In the code, that is a Bloom filter, built into Redis eight. A maybe goes on to the database.",
                 "mark": ["gate"], "set": {"gate": {"state": "open"}}, "move": [[GD, "msg", 0], [GD, "back", 1000, "back"]],
                 "notes": [["right", "a 1: maybe, ask the database", "plain"]]},
                {"say": "Sized for 0.1% errors, it took 1,977,672 bytes. A million other cards gave 503 false maybes.",
                 "voice": "Sized for zero point one percent errors, it took about two million bytes. A million other cards gave five hundred three false maybes.",
                 "mark": ["gate"],
                 "notes": [["right", "503 false maybes in a million", "danger"]]},
                {"say": "At closing time, Mia's counts are small, but some are only roughly right. Does your code need an exact answer?",
                 "mark": ["mia"], "move": [[VM, "req", 0]],
                 "notes": [["top", "roughly right: fine for a chart, not a bill", "plain"]]},
            ],
        },
    ],
}
