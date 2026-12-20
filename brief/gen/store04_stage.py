"""The stage of lesson store-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your supermarket, where each question is "where is this payment?". In the code, the table `payments` has
   1,000,000 rows in 6,400 pages.
2. The people: Ivy, a customer with a list, and Leo, who works the shelves.
3. The stake: with no board at the door, Leo walks each aisle for each question: a scan of 6,400 pages, about 48
   seconds of reading for each second at 2,000 lookups a second.
4. The search: one lookup, from near: the board at the door, the sign over the aisle, the shelf.
5. The first fix: a sorted list of keys (about 12 reads, and an insert moves half the file), or a tree with one key in
   each node (20 levels). Both fail on disk.
6. The turn: a short, wide tree: a board, aisle signs and shelves in order (hundreds of keys on a page). A full shelf
   splits, and a new board goes on top. A range is one walk along the shelves, and the column of the exact match goes
   first. Copy-on-write is the second answer to a power cut in the middle of a split.
7. The return: the next morning Ivy's question takes 4 pages again. In your code: which column comes first in your
   index?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the supermarket of the lessons on
access patterns (model-01, model-02, model-04), where aisles in order already mean a sorted key and a range read, as
the note brief/retrofit/store-04.md names it (the board at the door is the root, a sign over an aisle is an internal
node, a shelf is a leaf, a new shelf next to a full one is a split). Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The path of a search goes from Ivy (front left) to the
board at the door (link along u = -2), to the aisle sign (u = -2) and to shelf C (v = 2). The four shelves stand in one
row along u = 5, each with a link to the shelf on its right. The new board of a root split comes in just behind the
door board and higher, with no link, and stays for the last step. Leo stands in front of the shelves. The cards face along U, so the path runs along V, where they do not
cover each other.
"""

IB, BS, SC, AB, BC, CD = "ib", "bs", "sc", "ab", "bc", "cd"

BOARD = ["aisle 1", "aisle 2", "aisle 3"]
SIGN = ["shelf A", "shelf B", "shelf C"]
PERSON = {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket. Ivy, a customer with a cart, stands at the door by a board that lists the aisles. "
           "Behind it, a sign over one aisle lists its shelves. Four shelves stand in one row on the right, each with "
           "a link to the next one. Leo, who works the shelves, stands in front of them.",
    "legend": [["a lookup that goes down", "req"], ["the answer", "back"], ["a walk along the shelves", "heavy"],
               ["a page that is written", "write"]],
    "view": {"wide": [-350, -186, 700, 372], "phone": [-170, -236, 340, 470]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -218]},
        "left": {"wide": [-215, 166], "phone": [0, 186]},
        "right": {"wide": [215, 166], "phone": [0, 214]},
    },
    "things": {
        "ivy": {"kind": "Shopper", "at": [-2, -7], "phone": [-2, -6], "name": "Ivy",
                "opts": {"shirt": "orange", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "board": {"kind": "NoteCard", "at": [-2, -4], "phone": [-2, -3], "name": "Door board",
                  "opts": {"title": "door", "rows": BOARD}},
        "sign": {"kind": "NoteCard", "at": [-2, 2], "phone": [-2, 2], "tag": "over", "name": "Aisle sign",
                 "opts": {"title": "aisle 2", "rows": SIGN, "color": "#a9c9ea"}},
        "sa": {"kind": "ShopShelf", "at": [5, -6], "phone": [4, -4], "name": "A"},
        "sb": {"kind": "ShopShelf", "at": [5, -2], "phone": [4, -1], "name": "B"},
        "sc": {"kind": "ShopShelf", "at": [5, 2], "phone": [4, 2], "name": "C"},
        "sd": {"kind": "ShopShelf", "at": [5, 5], "phone": [4, 4], "name": "D", "tag": "over", "opts": {"sign": True}},
        "leo": {"kind": "Person", "at": [9, 1], "phone": [7, 1], "name": "Leo", "opts": PERSON},
        "top": {"kind": "NoteCard", "at": [-6, 0], "phone": [-5, 0], "name": "New board", "tag": "over",
                "opts": {"title": "door", "rows": ["old board", "board 2", ""], "mark": "ok"}},
    },
    "links": {
        IB: ["ivy", "board", {"heads": "end"}],
        BS: ["board", "sign", {"heads": "end"}],
        SC: ["sign", "sc", {"heads": "end"}],
        AB: ["sa", "sb", {"heads": "end", "variant": "dashed"}],
        BC: ["sb", "sc", {"heads": "end", "variant": "dashed"}],
        CD: ["sc", "sd", {"heads": "end", "variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 1: a scan of each aisle, two plain fixes, the short wide tree
            "part": 0,
            "title": "A board, a sign, a shelf: 4 page reads",
            "chips": ["An index of type `btree` on the primary key", "Scan 22 to 24 ms; lookup `read=4`, 0.036 ms",
                      "With no index, each lookup reads each page"],
            "show": ["ivy", "board", "sign", "sa", "sb", "sc", "leo"],
            "links": {IB: "hide", BS: "hide", SC: "hide"},
            "beats": [
                {"say": "Ivy asks for one payment, and Leo walks each aisle to find it.",
                 "mark": ["leo"], "move": [[AB, "heavy", 0], [BC, "heavy", 700]],
                 "notes": [["top", "no board: a walk past each shelf", "danger"]]},
                {"say": "In the code, a scan reads 6,400 pages: about 48 seconds of reading for each second.",
                 "voice": "In the code, a scan reads six thousand four hundred pages: about forty-eight seconds of reading for each second.",
                 "mark": ["leo"],
                 "notes": [["top", "2,000 lookups a second: 48 s of reading", "danger"]]},
                {"say": "A sorted list needs about 12 reads, and a tree of single keys needs 20 levels.",
                 "voice": "A sorted list needs about twelve reads, and a tree of single keys needs twenty levels.",
                 "mark": ["sign"],
                 "notes": [["left", "one key on a page: 20 page reads", "danger"]]},
                {"say": "So the shop puts a board at the door, a sign over each aisle, and each shelf in order.",
                 "mark": ["board"], "links": {IB: "solid", BS: "solid", SC: "solid"},
                 "notes": [["top", "board, sign, shelf: a short, wide tree", "sand"]]},
                {"say": "Now the lookup reads 4 pages: 3 of the index and 1 of the table. How can so few signs do that?",
                 "voice": "Now the lookup reads four pages: three of the index and one of the table. How can so few signs do that?",
                 "mark": ["sc"], "links": {IB: "solid", BS: "solid", SC: "solid"},
                 "move": [[IB, "req", 0], [BS, "req", 600], [SC, "req", 1200], [IB, "back", 1900, "back"]],
                 "notes": [["right", "4 pages, then 0.005 ms from the pool", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: leaves and internal nodes, fanout
            "part": 1,
            "title": "Signs on top, products on the shelves",
            "chips": ["A leaf holds keys and ctids; a node, separators", "407 entries fit; the build put 367",
                      "Each search reads each level once"],
            "show": ["ivy", "board", "sign", "sa", "sb", "sc", "leo"],
            "beats": [
                {"say": "Each shelf keeps its products in order. In the code, a leaf holds each key with its ctid.",
                 "voice": "Each shelf keeps its products in order. In the code, a leaf holds each key with its C T I D.",
                 "mark": ["sc"],
                 "notes": [["right", "a shelf: a leaf, keys in order", "sand"]]},
                {"say": "The aisle sign holds only the first key of each shelf, so it can point at hundreds.",
                 "mark": ["sign"], "move": [[SC, "req", 0]],
                 "notes": [["left", "a sign: an internal node", "sand"]]},
                {"say": "An 8 KB leaf holds 407 entries, and the build fills it to 367.",
                 "voice": "An eight kilobyte leaf holds four hundred seven entries, and the build fills it to three hundred sixty-seven.",
                 "mark": ["sc"],
                 "notes": [["top", "fanout 407; fillfactor 90% gives 367", "plain"]]},
                {"say": "The full index has 2,733 leaves under 10 internal pages and one root.",
                 "voice": "The full index has two thousand seven hundred thirty-three leaves under ten internal pages and one root.",
                 "mark": ["board"], "move": [[BS, "req", 0], [SC, "req", 600]],
                 "notes": [["top", "2,733 leaves, 10 internal pages, 1 root", "mint"]]},
                {"say": "Each shelf also points to the shelf on its right. But what if a shelf is full?",
                 "mark": ["sb", "sc"], "move": [[AB, "req", 0], [BC, "req", 500]],
                 "notes": [["right", "the high key and the right link", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: splits, and the root split
            "part": 2,
            "title": "A full shelf splits, the board goes up",
            "chips": ["Split: copy up in a leaf, push up in a node", "Key 408 split 407 keys: 367 and 42",
                      "Random keys leave pages 65% to 70% full"],
            "show": ["ivy", "board", "sign", "sa", "sb", "sc", "leo"],
            "beats": [
                {"say": "New payments get higher numbers, so the last shelf fills up.",
                 "mark": ["sc"], "move": [[SC, "write", 0]],
                 "notes": [["right", "keys that only grow: the rightmost leaf", "plain"]]},
                {"say": "Leo puts a new shelf to its right and adds a line to the aisle sign: a split.",
                 "mark": ["sd"], "add": ["sd"], "set": {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}},
                 "move": [[CD, "write", 0]],
                 "notes": [["top", "a split writes 3 pages: old, new, parent", "plain"]]},
                {"say": "Key 408 split a full leaf: 367 keys stayed, and 42 moved.",
                 "voice": "Key four hundred eight split a full leaf: three hundred sixty-seven keys stayed, and forty-two moved.",
                 "mark": ["sc", "sd"], "set": {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}},
                 "notes": [["right", "367 left, 42 right: 90% on the left", "mint"]]},
                {"say": "When the root splits, a new board goes above it. The tree grows only at the top.",
                 "mark": ["top"], "add": ["top"], "set": {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}},
                 "notes": [["top", "a root split adds one level at the top", "sand"]]},
                {"say": "Random keys gave 993 to 1,055 leaf pages, time keys 767. Then Ivy asks for all the pasta.",
                 "voice": "Random keys gave nine hundred ninety-three to one thousand fifty-five leaf pages, time keys seven hundred sixty-seven. Then Ivy asks for all the pasta.",
                 "mark": ["ivy"], "set": {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}},
                 "notes": [["left", "uuidv7: 767 leaves at 90% full", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: ranges and indexes on two columns
            "part": 3,
            "title": "One walk for a range; exact match first",
            "chips": ["An index on `(region, batch_id)`", "Skip scan: 22 pages, not 5,440",
                      "`(created_at, merchant_id)` spreads one shop"],
            "callout": ["insight", "Rule", "Put the columns of exact matches first and the range column last."],
            "show": ["ivy", "board", "sign", "sa", "sb", "sc", "leo"],
            "beats": [
                {"say": "All the pasta is one walk along the shelves: a range of 1,000 ids read 13 pages.",
                 "voice": "All the pasta is one walk along the shelves: a range of one thousand ids read thirteen pages.",
                 "mark": ["sb", "sc"], "move": [[IB, "req", 0], [BS, "req", 500], [AB, "heavy", 1000], [BC, "heavy", 1600]],
                 "notes": [["right", "6 index pages and 7 table pages", "mint"]]},
                {"say": "In the code, an index on two columns sorts by the first, then the second. Both together read 4 pages.",
                 "voice": "In the code, an index on two columns sorts by the first, then the second. Both together read four pages.",
                 "mark": ["sign"],
                 "notes": [["top", "region = 2 AND batch_id = 7700: 4 pages", "plain"]]},
                {"say": "Batch 7700 alone sits in each region. A skip scan searched 6 times and read 22 pages.",
                 "voice": "Batch seven thousand seven hundred alone sits in each region. A skip scan searched six times and read twenty-two pages.",
                 "mark": ["leo"], "move": [[SC, "req", 0], [AB, "req", 500], [BC, "req", 1000]],
                 "notes": [["left", "Index Searches: 6, 22 pages", "mint"]]},
                {"say": "With no index, the same question read 5,440 pages.",
                 "voice": "With no index, the same question read five thousand four hundred forty pages.",
                 "mark": ["leo"], "move": [[AB, "heavy", 0], [BC, "heavy", 700]],
                 "notes": [["left", "no index: 5,440 table pages", "danger"]]},
                {"say": "Put the exact-match column first: `(merchant_id, created_at)`. Then the power fails during a split.",
                 "voice": "Put the exact match column first: merchant id, then created at. Then the power fails during a split.",
                 "mark": ["sign"],
                 "notes": [["top", "(merchant_id, created_at) for one shop", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: copy-on-write; back to the first question
            "part": 4,
            "title": "Copy the path, then swap the board",
            "chips": ["LMDB: copy-on-write, two meta pages", "A new path, and the rest of the tree is shared",
                      "One writer at a time; a copy for each level"],
            "show": ["ivy", "board", "sign", "sa", "sb", "sc", "sd", "leo", "top"],
            "set": {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}},
            "beats": [
                {"say": "A split writes three pages in place, and a power cut between them leaves half a split.",
                 "mark": ["sign"], "dim": ["sd"],
                 "notes": [["top", "a sign that points at a missing shelf", "danger"]]},
                {"say": "PostgreSQL writes its log first. LMDB never overwrites a page that the current tree uses.",
                 "voice": "Postgres writes its log first. L M D B never overwrites a page that the current tree uses.",
                 "mark": ["board"]},
                {"say": "Leo copies the shelf and the aisle sign, and makes a new board. The rest is shared.",
                 "mark": ["sign", "sc"], "set": {"sign": {"mark": "ok"}, "board": {"mark": "ok"}, "sc": {"sign": True}},
                 "move": [[SC, "write", 0], [BS, "write", 500, "back"]],
                 "notes": [["right", "a new copy of each page on the path", "plain"]]},
                {"say": "In the code, one write of a meta page swaps in the new root. Readers see the old tree until then.",
                 "mark": ["board"], "set": {"sign": {"mark": "ok"}, "board": {"mark": "ok"}, "sc": {"sign": True}},
                 "notes": [["top", "meta page N % 2: the new root", "mint"]]},
                {"say": "Next morning, Ivy's question takes 4 pages again. Which column comes first in your index?",
                 "voice": "Next morning, Ivy's question takes four pages again. Which column comes first in your index?",
                 "mark": ["ivy"], "set": {"sign": {"mark": "ok"}, "board": {"mark": "ok"}, "sc": {"sign": True}},
                 "move": [[IB, "req", 0], [BS, "req", 600], [SC, "req", 1200], [IB, "back", 1900, "back"]],
                 "notes": [["top", "which column is first in your index?", "mint"]]},
            ],
        },
    ],
}
