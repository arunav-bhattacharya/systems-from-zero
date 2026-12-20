"""The stage of lesson shard-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments cluster as a big clock face on the office floor. Each node puts flags on the rim, and
   each key walks clockwise to the next flag.
2. The people: Nina, who runs the cluster, and Omar, who opens the desk of a new node, node-E.
3. The stake: with one flag for each of six nodes, one node owns 44% of the clock and another 1.6%. One machine
   stores and answers almost half of everything.
4. The search: the walk of one key, and the length of each gap between flags.
5. The first fix: more flags, put down at random. With 16 random flags each, one node still owns 24.3%, more than
   with 4 (23.4%). And no number of flags spreads one busy key.
6. The turn: many flags (256: 17.4%), so a new node takes keys from many old nodes (17,842 from A, B and D). Cassandra
   places its 16 flags on purpose, and the walk for copies skips a node that is already on the list. A busy key is
   split into ten keys, and the busiest gets 454.
7. The return: the next Black Friday, the clock stays even. In your code: which key gets a fifth of the requests?

The picture is the analogy of the lesson (brief/retrofit/shard-02.md): a clock face with marks on the rim, the same
picture as the ring of shard-05. A flag is a token, a slice of the face is the arc that one token owns, and the red
dot is a key. The picture breaks at a busy key: a gap counts places, not visits. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The clock is in the centre. Nina (left) and Omar's desk (right) are a mirror pair, each with a link to the clock. The gauge
stands in the place of Omar's desk in the steps where the desk is not there.
"""

import random

N_C, C_O = "nc", "co"     # Nina to the clock (a key), the clock to Omar's desk (keys that move)


def spread(letters, each, seed):
    """Flags at random hours: each letter gets `each` flags."""
    rnd = random.Random(seed)
    return [[round(rnd.uniform(0, 12), 2), l] for l in letters for _ in range(each)]


SIX = "ABCDEF"
ONE_EACH = [[0.6, "A"], [2.0, "B"], [3.1, "F"], [8.4, "E"], [9.9, "D"], [10.1, "C"]]   # E owns 3.1 to 8.4: 44%
EVEN = [[round(i * 12 / 36 + 0.12, 2), SIX[(i * 5) % 6]] for i in range(36)]          # many flags, close together
FOUR = [[1.0, "A"], [4.0, "B"], [5.5, "C"], [11.0, "D"]]                               # D owns 5.5 to 11.0
CASS = [[0.4, "2"], [1.3, "3"], [2.6, "4"], [3.3, "3"], [4.1, "3"], [5.0, "4"], [5.8, "2"], [7.0, "3"],
        [7.9, "4"], [8.8, "2"], [9.9, "4"], [11.0, "2"]]
NINA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e",
        "bun": True}
BASE = ["clock", "nina"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor with a large clock face that lies flat in the centre. Coloured flags stand on its "
           "rim, one colour for each node, and a red dot on the face is a key. Nina stands at the front left. Omar's "
           "desk for a new node stands at the front right. In the other steps, a gauge stands in that place.",
    "legend": [["a key", "req"], ["keys that move to a new node", "write"]],
    "view": {"wide": [-350, -134, 700, 310], "phone": [-170, -124, 340, 344]},
    "slots": {
        "top": {"wide": [0, -112], "phone": [0, -102]},
        "left": {"wide": [-215, -80], "phone": [0, 176]},
        "right": {"wide": [215, -80], "phone": [0, 204]},
    },
    "things": {
        "clock": {"kind": "RingClock", "at": [0, 0], "phone": [0, 0], "name": "The clock: the ring",
                  "opts": {"marks": ONE_EACH}},
        "gauge": {"kind": "Gauge", "at": [10, 0], "phone": [8, 0], "name": "Busiest node",
                  "opts": {"value": 0.45}},
        "nina": {"kind": "Person", "at": [0, -12], "phone": [0, -10], "name": "Nina", "opts": NINA},
        "omar": {"kind": "ServiceDesk", "at": [10, 0], "phone": [8, 0], "name": "Omar, new node",
                 "opts": {"sign": "node-E", "skin": "medium", "hair": "#2b211c", "shirt": "green"}},
    },
    "links": {
        N_C: ["nina", "clock", {"heads": "end"}],
        C_O: ["clock", "omar", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one token per node is unfair; many tokens even it out
            "part": 0,
            "title": "One flag per node: one node owns 44%",
            "chips": ["A `TreeMap` from token to node", "1 token: 44.0%; 256 tokens: 17.4%",
                      "16 random tokens still give 24.3%"],
            "show": BASE + ["gauge"],
            "set": {"clock": {"marks": ONE_EACH}, "gauge": {"value": 0.45}},
            "beats": [
                {"say": "Your cluster is a big clock face. Each node puts flags on the rim.",
                 "mark": ["clock"],
                 "notes": [["top", "a flag: a token; a node: a colour", "sand"]]},
                {"say": "A key walks clockwise to the next flag. In the code, the clock is the ring.",
                 "mark": ["clock"], "set": {"clock": {"marks": ONE_EACH, "key": 6.5, "walk": [6.5, 8.3]}},
                 "move": [[N_C, "req", 0]],
                 "notes": [["top", "the first token at or after the key", "plain"]]},
                {"say": "With one flag for each of 6 nodes, one node owns 44%. A fair share is 16.7%.",
                 "voice": "With one flag for each of six nodes, one node owns forty-four percent. A fair share is sixteen point seven percent.",
                 "mark": ["gauge"], "set": {"clock": {"marks": ONE_EACH, "gap": [3.1, 8.4, "E"], "key": None, "walk": None}, "gauge": {"value": 0.95}},
                 "notes": [["top", "node-E 44.0%, node-C 1.6%", "danger"]]},
                {"say": "Nina gives each node 16 random flags. One node still owns 24.3%.",
                 "voice": "Nina gives each node sixteen random flags. One node still owns twenty-four point three percent.",
                 "mark": ["nina"], "set": {"clock": {"marks": spread(SIX, 4, 7), "gap": None, "key": None, "walk": None}, "gauge": {"value": 0.6}},
                 "notes": [["top", "16 tokens: 24.3%; 4 tokens: 23.4%", "danger"]]},
                {"say": "With 256 flags each, the top share falls to 17.4%. Then Omar opens a new node.",
                 "voice": "With two hundred fifty-six flags each, the top share falls to seventeen point four percent. Then Omar opens a new node.",
                 "mark": ["clock"], "set": {"clock": {"marks": EVEN, "gap": None, "key": None, "walk": None}, "gauge": {"value": 0.3}},
                 "notes": [["top", "64 tokens: 18.6%; 256 tokens: 17.4%", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: a join takes keys from token neighbours
            "part": 1,
            "title": "A new node takes keys from many flags",
            "chips": ["Ring, rendezvous and jump hash", "16 tokens: 17,842 keys move, all to node-E",
                      "`hash mod S` moves 80,221 keys"],
            "show": BASE + ["omar"],
            "set": {"clock": {"marks": FOUR}},
            "links": {N_C: "hide"},
            "beats": [
                {"say": "Four nodes hold 100,000 keys, and Omar adds node-E.",
                 "voice": "Four nodes hold one hundred thousand keys, and Omar adds node E.",
                 "mark": ["omar"],
                 "notes": [["top", "100,000 keys on 4 nodes, then node-E", "plain"]]},
                {"say": "With `hash mod S`, 80,221 keys move, and they shuffle among all five nodes.",
                 "voice": "With hash modulo S, eighty thousand two hundred twenty-one keys move, and they shuffle among all five nodes.",
                 "mark": ["clock"],
                 "notes": [["top", "hash mod S: 80,221 keys move", "danger"]]},
                {"say": "With one flag each, 43,894 keys move, and all come from node-D.",
                 "voice": "With one flag each, forty-three thousand eight hundred ninety-four keys move, and all come from node D.",
                 "mark": ["clock"], "set": {"clock": {"marks": FOUR + [[8.0, "E"]], "gap": [5.5, 8.0, "E"]}},
                 "move": [[C_O, "write", 0]],
                 "notes": [["top", "1 token: 43,894, all from node-D", "danger"]]},
                {"say": "With 16 flags each, 17,842 move, from A, B and D at once. In the code, many old nodes share the copy.",
                 "voice": "With sixteen flags each, seventeen thousand eight hundred forty-two move, from A, B and D at once. In the code, many old nodes share the copy.",
                 "mark": ["omar"], "set": {"clock": {"marks": spread("ABCDE", 4, 11), "gap": None}},
                 "move": [[C_O, "write", 0], [C_O, "write", 350], [C_O, "write", 700]],
                 "notes": [["top", "16 tokens: 17,842 from A, B and D", "mint"]]},
                {"say": "A copy walks on to the next different node. So which nodes does Cassandra pick?",
                 "mark": ["clock"]},
            ],
        },
        {   # chapter 3, part 3: Cassandra, Murmur3 and 16 tokens, the walk for copies
            "part": 2,
            "title": "Cassandra keeps three different nodes",
            "chips": ["`num_tokens: 16`, `nodetool getendpoints`", "`A-1001`: `.4`, `.3`, skip, skip, `.2`",
                      "3 tokens, 2 nodes down: 33.3% unreadable"],
            "callout": ["insight", "Rule", "Walk clockwise, and keep only nodes that are not on the list yet."],
            "show": BASE + ["gauge"],
            "set": {"clock": {"marks": CASS}, "gauge": {"value": 0.45}},
            "beats": [
                {"say": "Nina starts a three-node Cassandra cluster, and each node puts 16 flags on the clock.",
                 "voice": "Nina starts a three-node Cassandra cluster, and each node puts sixteen flags on the clock.",
                 "mark": ["nina"],
                 "notes": [["top", "48 tokens; num_tokens: 16", "plain"]]},
                {"say": "Key `A-1001` meets `.4`, `.3`, `.3`, `.4` and `.2`, clockwise.",
                 "voice": "Key A one zero zero one meets dot four, dot three, dot three, dot four and dot two, clockwise.",
                 "mark": ["clock"], "set": {"clock": {"marks": CASS, "key": 2.2, "walk": [2.2, 5.7]}},
                 "move": [[N_C, "req", 0]],
                 "notes": [["top", "next tokens: .4, .3, .3, .4, .2", "plain"]]},
                {"say": "The walk keeps `.4` and `.3`, skips the repeats, and ends on `.2`. `nodetool getendpoints` agrees.",
                 "voice": "The walk keeps dot four and dot three, skips the repeats, and ends on dot two. Node tool get endpoints agrees.",
                 "mark": ["clock"], "set": {"clock": {"marks": CASS, "key": 2.2, "walk": [2.2, 5.7]}},
                 "notes": [["top", "getendpoints: .4, .3, .2", "mint"]]},
                {"say": "With 3 flags each and 2 of 6 nodes down, 33.3% of the rows were unreadable.",
                 "voice": "With three flags each and two of six nodes down, thirty-three point three percent of the rows were unreadable.",
                 "mark": ["clock"],
                 "notes": [["top", "1 token: all readable; 3 tokens: 33.3% not", "danger"]]},
                {"say": "Then Black Friday comes, and one shop takes a fifth of all payments.",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 4, part 4: the ring spreads keys, not requests; back to the first scene
            "part": 3,
            "title": "Ten suffixes cut a busy key to 454",
            "chips": ["`MERCH#M-0042#0` to `#9`", "4,000 writes a second on one key; 454 after",
                      "A read asks 10 keys and merges them"],
            "show": BASE + ["gauge"],
            "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": True}, "gauge": {"value": 0.95}},
            "beats": [
                {"say": "On Black Friday, shop `M-0042` takes 4,000 payments a second, a fifth of all.",
                 "voice": "On Black Friday, shop M zero zero four two takes four thousand payments a second, a fifth of all.",
                 "mark": ["clock"], "move": [[N_C, "req", 0], [N_C, "req", 250], [N_C, "req", 500]],
                 "notes": [["top", "MERCH#M-0042: 4,000 writes a second", "danger"]]},
                {"say": "One key sits at one hour, so its node gets 6,777 writes.",
                 "voice": "One key sits at one hour, so its node gets six thousand seven hundred seventy-seven writes.",
                 "mark": ["gauge"],
                 "notes": [["top", "its node 6,777; others 2,489 to 2,906", "danger"]]},
                {"say": "One partition takes 1,000 writes a second, so about 3,000 are throttled.",
                 "voice": "One partition takes one thousand writes a second, so about three thousand are throttled.",
                 "mark": ["gauge"],
                 "notes": [["top", "1,000 write units a second a partition", "plain"]]},
                {"say": "So Nina splits the key into ten, by a hash of the payment id. The busiest gets 454.",
                 "voice": "So Nina splits the key into ten, by a hash of the payment id. The busiest gets four hundred fifty-four.",
                 "mark": ["nina"], "set": {"clock": {"marks": EVEN, "key": 7.3, "hot": False}, "gauge": {"value": 0.35}},
                 "notes": [["top", "10 suffixes: the busiest key gets 454", "mint"]]},
                {"say": "Next Black Friday, the clock stays even. Which key in your code gets a fifth?",
                 "mark": ["clock"], "set": {"clock": {"marks": EVEN, "key": None}, "gauge": {"value": 0.35}}},
            ],
        },
    ],
}
