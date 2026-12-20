"""The stage of lesson shard-01: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments store as a supermarket, with a cloakroom by its door. Each payment is an item, and
   20,000 new items arrive each second.
2. The people: Anna, who shelves the items in aisles in key order (key ranges), and Ben, who hangs coats on his rail
   by their tickets (hash shards).
3. The stake: one aisle (one machine) takes 8,000 a second, and an uneven split leaves one aisle full while the
   others wait.
4. The search: where each new item lands, aisle by aisle and hook by hook.
5. The first fix: copies of the full aisle (each copy still takes each write). Then aisles in time order: all 10,000
   afternoon payments land in the last aisle, and a split only makes a new last aisle.
6. The turn: put the shop first in the key, or let a ticket (a hash) pick the hook. A hash spreads keys, not
   requests: a coach party on one ticket (M-0042, 3,094 on shard 7) still fills one hook. So each group of shops gets
   a cell of its own, and the biggest shop is placed by size.
7. The return: the next afternoon, the delivery spreads over each aisle and each cell. In your code: which field comes
   first in your partition key?

The picture is the analogy of the lesson (brief/retrofit/shard-01.md): the supermarket aisles of model-01 for key
ranges (an aisle is a sorted stretch) and the coat rail of cache-10 for hash shards (the ticket picks the hook). A
cloakroom with its own rail and clerk is a cell. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The delivery van is on the centre line in front, the
gauge on the centre line at the back. Anna stands in front on the left, and Ben's desk on the right. Aisle 7 (left) and the rail (right) are a mirror pair, each with a link to the van. Aisles 0 to 6 stand behind
Anna, on the left.
"""

V_A, V_B = "va", "vb"     # the van to Anna, the van to Ben

AISLES = {"a0": {"name": "Aisles 0-6"}, "a7": {"name": "Aisle 7"}}
BASE = ["van", "anna", "ben", "a0", "a7", "rail", "gauge"]
COATS = ["navy", "red", "camel", "grey"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket with a cloakroom by its door. A delivery van stands at the front. Anna stands by "
           "three aisles on the left. Ben stands at a cloakroom desk on the right, next to a coat rail split into "
           "hooks. A gauge at the back shows the load of the busiest aisle.",
    "legend": [["a new payment", "write"], ["a read across shards", "back"]],
    "view": {"wide": [-350, -186, 700, 370], "phone": [-170, -200, 340, 488]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -182]},
        "left": {"wide": [-215, -110], "phone": [0, 236]},
        "right": {"wide": [215, -110], "phone": [0, 264]},
    },
    "things": {
        "gauge": {"kind": "Gauge", "at": [-6, 6], "phone": [-8, 8], "name": "Busiest aisle", "tag": "over",
                  "opts": {"value": 0.45}},
        "a0": {"kind": "ShopShelf", "at": [-4, -10], "phone": [0, -8], "name": "Aisles 0-6"},
        "a7": {"kind": "ShopShelf", "at": [-4, -4], "phone": [-2, -3], "name": "Aisle 7", "tag": "over"},
        "rail": {"kind": "CoatRail", "at": [4, 4], "phone": [4, 3], "name": "Ben's rail", "tag": "over",
                 "opts": {"coats": COATS}},
        "anna": {"kind": "Person", "at": [-6, -12], "phone": [8, -11], "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [11, 4], "phone": [12, -7], "name": "Ben, cloakroom",
                "opts": {"sign": "coats", "skin": "deep", "hair": "#1f1a17", "shirt": "green"}},
        "van": {"kind": "Van", "at": [4, -4], "phone": [4, -3], "name": "Delivery", "opts": {"load": True}},
    },
    "links": {
        V_A: ["van", "a7", {"heads": "end"}],
        V_B: ["van", "rail", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: copies do not shrink the data; shards do
            "part": 0,
            "title": "Copies take every write; shards split it",
            "chips": ["Followers, then 8 shards with a leader each", "Each shard takes about 2,500 inserts a second",
                      "One shard with half the writes: only 2 times"],
            "show": BASE,
            "set": {"gauge": {"value": 1}},
            "links": {V_B: "hide"},
            "beats": [
                {"say": "Your payments store is a supermarket, and each payment is an item. Each second, 20,000 new items arrive.",
                 "voice": "Your payments store is a supermarket, and each payment is an item. Each second, twenty thousand new items arrive.",
                 "mark": ["van"],
                 "notes": [["top", "an item: a row; an aisle: a machine", "sand"]]},
                {"say": "Anna can shelve 8,000 a second in one aisle. So she adds copies of the full aisle.",
                 "voice": "Anna can shelve eight thousand a second in one aisle. So she adds copies of the full aisle.",
                 "mark": ["anna"],
                 "set": {"a0": {"name": "Copy 1"}, "a7": {"name": "Copy 2"}},
                 "notes": [["top", "one machine: 8,000 inserts a second", "plain"]]},
                {"say": "Copies help the readers, but each copy takes all 20,000.",
                 "voice": "Copies help the readers, but each copy takes all twenty thousand.",
                 "mark": ["gauge"],
                 "set": {"a0": {"name": "Copy 1"}, "a7": {"name": "Copy 2"}},
                 "notes": [["top", "each copy: 20,000 a second", "danger"]]},
                {"say": "So Anna cuts the items into 8 aisles. In the code, an aisle is a shard.",
                 "voice": "So Anna cuts the items into eight aisles. In the code, an aisle is a shard.",
                 "mark": ["a0"], "set": dict(AISLES, gauge={"value": 0.31}),
                 "notes": [["top", "8 shards: about 2,500 each", "mint"]]},
                {"say": "Each aisle takes about 2,500, if the split is even. Where does each new item go?",
                 "voice": "Each aisle takes about two thousand five hundred, if the split is even. Where does each new item go?",
                 "mark": ["gauge"], "set": AISLES},
            ],
        },
        {   # chapter 2, part 2: key ranges, and the time-first key
            "part": 1,
            "title": "Time-first keys pile on the last aisle",
            "chips": ["7 boundaries for 8 range shards", "All 10,000 afternoon payments on shard 7",
                      "A split only makes a new last shard"],
            "show": BASE,
            "set": dict(AISLES, gauge={"value": 0.31}),
            "links": {V_B: "hide"},
            "beats": [
                {"say": "Anna keeps the items in key order, so each aisle holds one stretch of keys. The key starts with the time.",
                 "mark": ["a0", "a7"],
                 "notes": [["left", "7 boundaries, a binary search", "plain"]]},
                {"say": "She cuts the stretches from 20,000 morning payments: 2,500 in each aisle.",
                 "voice": "She cuts the stretches from twenty thousand morning payments: two thousand five hundred in each aisle.",
                 "mark": ["a0"],
                 "notes": [["left", "20,000 morning keys, cut into 8", "plain"]]},
                {"say": "In the afternoon, each new payment sorts past the last boundary.",
                 "mark": ["anna"], "move": [[V_A, "write", 0], [V_A, "write", 400], [V_A, "write", 800]]},
                {"say": "All 10,000 land in aisle 7. A split only makes a new last aisle.",
                 "voice": "All ten thousand land in aisle seven. A split only makes a new last aisle.",
                 "mark": ["a7"], "set": {"gauge": {"value": 1}},
                 "notes": [["top", "[0, 0, 0, 0, 0, 0, 0, 10000]", "danger"]]},
                {"say": "With the shop first, each aisle gets 1,178 to 1,329. Ben, at the cloakroom, tries tickets.",
                 "voice": "With the shop first, each aisle gets one thousand one hundred seventy-eight to one thousand three hundred twenty-nine. Ben, at the cloakroom, tries tickets.",
                 "mark": ["ben"], "set": {"gauge": {"value": 0.31}},
                 "notes": [["top", "shop first: 1,178 to 1,329 a shard", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: hash shards spread keys, not requests
            "part": 2,
            "title": "A ticket spreads coats, not one party",
            "chips": ["`md5(key) mod 8`", "1,202 to 1,299 a shard; `M-0042`: 3,094",
                      "A range of times asks all 8 shards"],
            "show": BASE,
            "set": dict(AISLES, gauge={"value": 0.31}, rail={"coats": COATS, "signs": ["3", "7"]}),
            "links": {V_A: "hide"},
            "beats": [
                {"say": "Ben hangs each coat by its ticket. In the code, the ticket is a hash.",
                 "mark": ["rail"], "move": [[V_B, "write", 0]],
                 "notes": [["top", "a ticket: a hash; a hook: a shard", "sand"]]},
                {"say": "`pay-20000` lands on shard 3, and `pay-20001` on shard 7.",
                 "voice": "Pay twenty thousand lands on shard three, and pay twenty thousand one on shard seven.",
                 "mark": ["rail"],
                 "notes": [["right", "pay-20000: 3, pay-20001: 7", "plain"]]},
                {"say": "The afternoon payments spread evenly over the 8 shards. But a range of times asks all 8.",
                 "voice": "The afternoon payments spread evenly over the eight shards. But a range of times asks all eight.",
                 "mark": ["ben"], "set": {"gauge": {"value": 0.3}},
                 "notes": [["top", "1,202 to 1,299 on each shard", "mint"]]},
                {"say": "On Black Friday, shop `M-0042` takes each fifth payment: a coach party on one ticket. Shard 7 gets 3,094.",
                 "voice": "On Black Friday, shop M zero zero four two takes each fifth payment: a coach party on one ticket. Shard seven gets three thousand ninety-four.",
                 "mark": ["rail"], "set": {"rail": {"coats": [["navy", "mark"], ["red", "mark"], ["camel", "mark"], "grey"],
                                                    "signs": ["3", "7"]}, "gauge": {"value": 1}},
                 "move": [[V_B, "write", 0], [V_B, "write", 300], [V_B, "write", 600]],
                 "notes": [["top", "M-0042: 3,094 of 10,000 on shard 7", "danger"]]},
                {"say": "A hash spreads keys, not requests. So how do you fence off one big shop?",
                 "mark": ["gauge"]},
            ],
        },
        {   # chapter 4, part 4: tenants and cells; back to the first scene
            "part": 3,
            "title": "A cell for each group, big shops by size",
            "chips": ["The shop id as the partition key, cells", "By hash, cell 6 carries 3,573 a second",
                      "A bad deploy to cell 6 hits 17.9%"],
            "callout": ["insight", "Rule", "Choose the first field of the key from the query that must be cheap."],
            "show": BASE,
            "set": dict(AISLES, gauge={"value": 0.31}, rail={"coats": COATS, "name": "Cell 6"}),
            "links": {V_A: "hide"},
            "beats": [
                {"say": "Ben builds 10 cloakrooms, each with its own rail, clerk and door. In the code, each one is a cell.",
                 "voice": "Ben builds ten cloakrooms, each with its own rail, clerk and door. In the code, each one is a cell.",
                 "mark": ["rail"],
                 "notes": [["top", "a cell: no shared state, a thin router", "sand"]]},
                {"say": "A bad deploy closes one cloakroom, and 90% of requests do not notice.",
                 "voice": "A bad deploy closes one cloakroom, and ninety percent of requests do not notice.",
                 "mark": ["ben"],
                 "notes": [["top", "10 cells: 90% unaffected", "mint"]]},
                {"say": "By hash, the biggest shop shares cell 6 with 97 other shops. A bad deploy there hits 17.9%.",
                 "voice": "By hash, the biggest shop shares cell six with ninety-seven other shops. A bad deploy there hits seventeen point nine percent.",
                 "mark": ["rail"], "set": {"gauge": {"value": 0.9}},
                 "move": [[V_B, "write", 0], [V_B, "write", 300]],
                 "notes": [["top", "cell 6: 3,573 a second, 17.9%", "danger"]]},
                {"say": "Placed by size, the biggest shop gets a cell alone, and the other cells stay even.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.5}},
                 "notes": [["top", "by size: 1,923 to 1,926 a cell", "mint"]]},
                {"say": "The next afternoon, the delivery spreads over each aisle and cell. Which field comes first in your key?",
                 "mark": ["van"], "move": [[V_B, "write", 0], [V_B, "write", 400]]},
            ],
        },
    ],
}
