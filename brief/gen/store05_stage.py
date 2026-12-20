"""The stage of lesson store-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments service at the evening rush. Anna, the clerk, files each new payment form.
2. The people: Anna, who files the forms, and Ben from support, who asks for one form.
3. The stake: random keys send Anna to a different shelf of the supermarket (the B+tree) for each form. 10,000 inserts
   dirty 4,238 to 4,319 pages and write over 100 bytes of log for each byte that they keep.
4. The search: one payment, `auth:2`, from near: PENDING in one booklet, CAPTURED in a newer one.
5. The first fix: a sorted pile on the desk (the memtable), bound into booklets on a shelf, newest in front (SSTables).
   It fails on reads: each booklet is one more place to look, and a key in the oldest of 20 costs 19 useless reads.
6. The turn: a tag on each booklet (a Bloom filter) skips the booklets that lack the form, and a merge at night
   (compaction) keeps the shelf short. The limit: a tag knows exact keys only, and a range scan reads each level.
7. The return: the next evening Anna files each form in her pile, with no walk. In your code: which table takes that
   many writes?

The picture is the analogy of the lesson (brief/retrofit/store-05.md): the clerk who files payment forms, the
supermarket of the lesson on B+trees, the pile on the desk and the booklets on the shelf. The analogy breaks at the
Bloom filter, and the stage says so. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's desk is on the centre line in front, the booklet
shelf on the centre line at the back. The pile and the supermarket are a mirror pair, with links to Anna along v = -4
and u = 4. The pile and the shelf share u = -6. Ben stands on the front right, on v = -4.
"""

AM, AP, PS, BA = "am", "ap", "ps", "ba"     # Anna and the supermarket, Anna and the pile, pile and shelf, Ben and Anna

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Anna sits at a desk in front with the sign forms. A small table with a neat pile "
           "of forms stands on the left, and a supermarket shelf stands on the right. At the back, in the middle, a low "
           "shelf holds bound booklets, the newest in front. Ben from support stands on the front right.",
    "legend": [["a form that Anna files", "write"], ["a request for one form", "req"], ["the form that answers", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -190, 340, 440]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -172]},
        "left": {"wide": [-236, 112], "phone": [0, 162]},
        "right": {"wide": [236, 112], "phone": [0, 193]},
    },
    "things": {
        "anna": {"kind": "ServiceDesk", "at": [4, -4], "phone": [2, -2], "name": "Anna, the clerk",
                 "opts": {"sign": "forms", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "blue"}},
        "shelf": {"kind": "BookletShelf", "at": [-6, 6], "phone": [-5, 5], "name": "Booklets (SSTables)", "tag": "over",
                  "opts": {"books": []}},
        "pile": {"kind": "FormPile", "at": [-6, -4], "phone": [-5, -2], "name": "Pile (memtable)", "opts": {"forms": 0}},
        "market": {"kind": "ShopShelf", "at": [4, 6], "phone": [2, 5], "name": "Supermarket"},
        "ben": {"kind": "Person", "at": [10, -4], "phone": [2, -7], "name": "Ben, support",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
    },
    "links": {
        AM: ["anna", "market", {"heads": "end"}],
        AP: ["anna", "pile", {"heads": "both"}],
        PS: ["pile", "shelf", {"heads": "both"}],
        BA: ["ben", "anna", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: random keys cost the B+tree a page each; the fix is a sorted pile
            "part": 0,
            "title": "Random keys dirty 4,238 pages, not 105",
            "chips": ["10,000 inserts after a `CHECKPOINT`", "A new leaf page for each random key",
                      "Over 100 bytes of log for each byte kept"],
            "show": ["anna", "market", "pile", "shelf"],
            "links": {AP: "hide", PS: "hide", BA: "hide"},
            "set": {"pile": {"forms": 0}, "shelf": {"books": []}},
            "beats": [
                {"say": "At the evening rush, Anna files each payment form in the supermarket.",
                 "mark": ["market"],
                 "notes": [["top", "the supermarket: the B+tree, a shelf a leaf", "sand"]]},
                {"say": "Random keys send her to a new shelf each time, and 4,238 to 4,319 pages got dirty.",
                 "voice": "Random keys send her to a new shelf each time, and more than four thousand two hundred pages got dirty.",
                 "mark": ["market"], "move": [[AM, "write", 0], [AM, "write", 450], [AM, "write", 900]],
                 "notes": [["right", "random keys: 4,238 to 4,319 dirty pages", "danger"]]},
                {"say": "Keys in time order dirtied 105. Random keys wrote over 100 bytes of log for each byte kept.",
                 "voice": "Keys in time order dirtied one hundred five. Random keys wrote over one hundred bytes of log for each byte kept.",
                 "mark": ["market"],
                 "notes": [["right", "time order: 105 dirty pages", "mint"],
                           ["right", "random keys: 26.3 to 26.6 MB of log", "danger"]]},
                {"say": "So Anna keeps new forms in a sorted pile. In the code, that is the memtable.",
                 "mark": ["pile"], "links": {AP: "solid"}, "set": {"pile": {"forms": 5, "hot": True}},
                 "move": [[AP, "write", 0], [AP, "write", 500]],
                 "notes": [["left", "the pile: the memtable, sorted in memory", "sand"]]},
                {"say": "A full pile becomes one booklet on the shelf, an SSTable. How does Ben find a form now?",
                 "voice": "A full pile becomes one booklet on the shelf, an S S table. How does Ben find a form now?",
                 "mark": ["shelf"], "links": {PS: "solid"},
                 "set": {"pile": {"forms": 0, "hot": False}, "shelf": {"books": ["1"]}},
                 "move": [[PS, "write", 0]],
                 "notes": [["top", "one sequential write, and it never changes", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the read asks the pile, then the booklets from the newest; tombstones; read amplification
            "part": 1,
            "title": "The newest booklet with the form answers",
            "chips": ["The memtable, then the SSTables, newest first", "SSTable 2 answers, SSTable 1 waits",
                      "20 SSTables: 19 useless block reads"],
            "show": ["anna", "market", "pile", "shelf", "ben"],
            "links": {AM: "hide"},
            "set": {"pile": {"forms": 2}, "shelf": {"books": ["2", "1"]}},
            "beats": [
                {"say": "Ben from support asks for payment `auth:2`. It went in twice: PENDING in booklet 1, then CAPTURED in booklet 2.",
                 "voice": "Ben from support asks for payment auth two. It went in twice: pending in booklet one, then captured in booklet two.",
                 "mark": ["ben"], "move": [[BA, "req", 0]],
                 "notes": [["left", "booklet 1: PENDING", "plain"], ["left", "booklet 2: CAPTURED", "plain"]]},
                {"say": "Anna looks in the pile, then in the newest booklet. Booklet 2 says CAPTURED, and she stops there.",
                 "voice": "Anna looks in the pile, then in the newest booklet. Booklet two says captured, and she stops there.",
                 "mark": ["shelf"], "set": {"shelf": {"hot": 0}},
                 "move": [[AP, "req", 0], [PS, "req", 600], [PS, "back", 1300, "back"], [BA, "back", 2000, "back"]],
                 "notes": [["top", "newest first: booklet 1 is never asked", "mint"]]},
                {"say": "A delete files a tombstone, and a read that meets it first says not found.",
                 "mark": ["shelf"], "set": {"shelf": {"hot": None, "books": ["3", "2", "1"], "tomb": [0]}},
                 "notes": [["top", "a tombstone: this key is deleted", "plain"]]},
                {"say": "In the code, that is read amplification. A key in the oldest of 20 SSTables costs 19 useless reads.",
                 "voice": "In the code, that is read amplification. A key in the oldest of twenty S S tables costs nineteen useless reads.",
                 "mark": ["shelf"], "set": {"shelf": {"books": ["5", "4", "3", "2", "1"], "tomb": [], "hot": 4}},
                 "move": [[PS, "req", 0], [PS, "req", 450], [PS, "req", 900]],
                 "notes": [["top", "each extra booklet: one more block read", "danger"]]},
                {"say": "Can Anna know that a booklet lacks a form, with no look inside?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 3, part 3: the Bloom filter, where the picture breaks
            "part": 2,
            "title": "A tag skips 99% of the wrong booklets",
            "chips": ["A Bloom filter: 10 bits for each key", "10 bits and 7 hashes: 0.81% false positives",
                      "A range query cannot use it"],
            "callout": ["insight", "Rule", "A tag can say maybe in error, but it never says no in error."],
            "show": ["anna", "market", "pile", "shelf", "ben"],
            "links": {AM: "hide"},
            "set": {"pile": {"forms": 2}, "shelf": {"books": ["5", "4", "3", "2", "1"]}},
            "beats": [
                {"say": "No real clerk can know that without a look inside. So each booklet gets a tag, a Bloom filter of 10 bits for each key.",
                 "voice": "No real clerk can know that without a look inside. So each booklet gets a tag, a Bloom filter of ten bits for each key.",
                 "mark": ["shelf"], "set": {"shelf": {"tags": True}},
                 "notes": [["top", "the tag: a Bloom filter, no or maybe", "sand"]]},
                {"say": "A tag says no or maybe. Anna skips each booklet whose tag says no, and a wrong no never occurs.",
                 "mark": ["shelf"], "set": {"shelf": {"skip": [0, 1, 2, 3], "hot": 4}},
                 "move": [[BA, "req", 0], [PS, "req", 700], [PS, "back", 1400, "back"]],
                 "notes": [["top", "four tags say no: four reads saved", "mint"]]},
                {"say": "On the test Mac, 10 bits for each key gave 0.81% false positives. The formula gives 0.82%.",
                 "voice": "On the test Mac, ten bits for each key gave zero point eight one percent false positives. The formula gives zero point eight two percent.",
                 "mark": ["shelf"],
                 "notes": [["left", "10 bits, 7 hashes: 0.81%", "mint"], ["left", "a wrong maybe: one wasted read", "plain"]]},
                {"say": "A tag knows exact keys only, so a range query opens each booklet. And each flush adds one more booklet.",
                 "mark": ["pile"], "set": {"shelf": {"skip": [], "hot": None}},
                 "notes": [["top", "a range query cannot use the tags", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: compaction merges the booklets; leveled against size-tiered
            "part": 3,
            "title": "Merge the booklets, keep the newest form",
            "chips": ["Compaction merges SSTables in the background", "Leveled: write amplification often over 10",
                      "A tombstone dropped early brings a row back"],
            "show": ["anna", "market", "pile", "shelf"],
            "links": {AM: "hide", BA: "hide"},
            "set": {"pile": {"forms": 2}, "shelf": {"books": ["5", "4", "3", "2", "1"], "tags": True}},
            "beats": [
                {"say": "At night, Anna merges the booklets like sorted card piles. She keeps the newest form of each key.",
                 "mark": ["shelf"], "set": {"shelf": {"books": [["6", 2]]}},
                 "notes": [["top", "a merge of sorted piles: one new booklet", "sand"]]},
                {"say": "In the code, this is compaction. A tombstone goes only when no older booklet can hold its key.",
                 "mark": ["shelf"],
                 "notes": [["top", "too early, and the old value returns", "danger"]]},
                {"say": "Leveled compaction, the RocksDB default, keeps reads to one file for each level. Its write amplification is often larger than 10.",
                 "voice": "Leveled compaction, the Rocks D B default, keeps reads to one file for each level. Its write amplification is often larger than ten.",
                 "mark": ["shelf"],
                 "notes": [["left", "leveled: 4 files in level 0, then merge", "plain"]]},
                {"say": "Size-tiered compaction, the Cassandra default, merges 4 files of a similar size. It writes less, and reads check more files.",
                 "voice": "Size-tiered compaction, the Cassandra default, merges four files of a similar size. It writes less, and reads check more files.",
                 "mark": ["shelf"], "set": {"shelf": {"books": [["7", 2], ["6", 2]]}},
                 "notes": [["right", "size-tiered: fewer rewrites, more files", "plain"]]},
                {"say": "So which design wins, the supermarket or the booklets?",
                 "mark": ["market"]},
            ],
        },
        {   # chapter 5, part 5: when an LSM tree wins; back to the first scene
            "part": 4,
            "title": "Many writes by key: the booklets win",
            "chips": ["An LSM tree for writes, a B+tree for range reads", "MyRocks: 62.3% less space, 75% fewer bytes",
                      "A short benchmark has nothing to compact"],
            "callout": ["next", "Rule", "Test your own mix for long enough that compaction starts."],
            "show": ["anna", "market", "pile", "shelf"],
            "links": {AM: "hide", BA: "hide"},
            "set": {"pile": {"forms": 2}, "shelf": {"books": [["7", 2], ["6", 2]], "tags": True}},
            "beats": [
                {"say": "Each design pays somewhere. The supermarket pays on each random insert, and the booklets pay on reads and merges.",
                 "mark": ["market", "shelf"],
                 "notes": [["top", "read, update, memory: pick two", "plain"]]},
                {"say": "Facebook moved its user database from InnoDB to MyRocks. It took 62.3% less space and wrote 75% fewer bytes to flash.",
                 "voice": "Facebook moved its user database from Inno D B to My Rocks. It took sixty-two point three percent less space and wrote seventy-five percent fewer bytes to flash.",
                 "mark": ["shelf"],
                 "notes": [["left", "UDB: less than half the servers", "mint"]]},
                {"say": "That database was heavy on writes. A range scan still merges each level, and no tag helps it.",
                 "mark": ["shelf"],
                 "notes": [["right", "range scans and reads: the B+tree", "danger"]]},
                {"say": "The next evening, Anna files each form in her pile, with no walk. Which table in your services takes that many writes?",
                 "mark": ["pile"], "set": {"pile": {"forms": 6, "hot": True}},
                 "move": [[AP, "write", 0], [AP, "write", 450], [AP, "write", 900]],
                 "notes": [["top", "which of your tables takes many writes?", "mint"]]},
            ],
        },
    ],
}
