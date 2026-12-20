"""The stage of lesson model-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your supermarket of the lesson "Why other data models exist". Each account has its own aisle, with its
   payments in time order along the shelf.
2. The people: Anna, who plans the shelves and keeps the list of questions, and Ben, who answers at the till.
3. The stake: a shop owner asks for the payments of shop M-0042. The shop is not in the address, so Ben walks each
   aisle: 200,000 entries touched for 201 answers.
4. The search: Anna writes down each question of the app as the query that the code sends (AP1 to AP6).
5. The first fix: a filter at the till. It costs what the read touched; Cassandra refuses the walk outright.
6. The turn: a stand by the door with the same payments in shop order (a second copy: a GSI, a second Cassandra table,
   a MongoDB index in the order equality, sort, range). Each delivery now fills two places.
7. The return: at the till, the shop owner gets the answer from the stand (5 keys for 5 payments). In your code:
   which question has no stand of its own?

The picture is the analogy of the lesson (brief/retrofit/model-02.md): the supermarket of the video on access
patterns, the same picture as in model-01 and model-04. Aisle = partition key, place along the shelf = sort key, the
stand by the door = a global secondary index, each delivery fills two places = one more write per copy. Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's list is in the middle of the floor, as the
price list of model-01. The delivery door is at the back and Ben is at the front, both on the centre line. The
aisle (left) and the stand by the door (right) are a mirror pair, each with a link to the door and to Ben. Anna and
the stopwatch are a mirror pair at the far left and right.
"""

D_A, D_S, A_B, S_B = "da", "ds", "ab", "sb"

ALL = ["list", "door", "aisle", "stand", "ben", "anna", "watch"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket floor. Anna's list of questions on a clipboard stands in the middle. A delivery "
           "door is at the back. An aisle shelf for one account stands on the left, and a stand by the door stands "
           "on the right. Ben stands at the front, at the till. Anna stands at the far left, and a stopwatch stands "
           "at the far right.",
    "legend": [["a delivery: a write", "write"], ["a read", "back"], ["a walk through each item: a scan", "slow"],
               ["a refused query", "kill"]],
    "view": {"wide": [-350, -200, 700, 420], "phone": [-170, -218, 340, 500]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -196]},
        "left": {"wide": [-222, -110], "phone": [0, 230]},
        "right": {"wide": [222, -110], "phone": [0, 258]},
    },
    "things": {
        "list": {"kind": "Form", "at": [-2, 2], "phone": [8, -8], "name": "Anna's list",
                 "opts": {"rows": [{"label": ""}, {"label": ""}, {"label": ""}, {"label": ""}]}},
        "door": {"kind": "Gate", "at": [-6, 6], "phone": [-6, 6], "name": "Delivery door",
                 "opts": {"state": "open"}},
        "aisle": {"kind": "ShopShelf", "at": [-6, -6], "phone": [-6, -2], "name": "Aisle A-1001"},
        "stand": {"kind": "GoodsShelf", "at": [6, 6], "phone": [2, 6], "name": "Stand",
                  "opts": {"goods": "card", "items": 4, "sign": "shop"}},
        "ben": {"kind": "Person", "at": [6, -6], "phone": [2, -2], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "anna": {"kind": "Person", "at": [-11, -11], "phone": None, "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "watch": {"kind": "Stopwatch", "at": [11, 11], "phone": None, "name": "Stopwatch", "opts": {"value": 0.3}},
    },
    "links": {
        D_A: ["door", "aisle", {"heads": "end"}],
        D_S: ["door", "stand", {"heads": "end"}],
        A_B: ["aisle", "ben", {"heads": "end"}],
        S_B: ["stand", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the address, and the question that is not in it
            "part": 0,
            "title": "A key finds one aisle fast, and a shop question walks them all",
            "chips": ["A partition key, then a sort key", "20 entries for a range, 200,000 for a scan",
                      "A question that is not in the key is a scan"],
            "show": ALL,
            "set": {"stand": {"items": 0}},
            "links": {D_S: "hide", S_B: "hide"},
            "beats": [
                {"say": "Back in your supermarket, each account has its own aisle, with its payments in time order.",
                 "mark": ["aisle"],
                 "notes": [["top", "aisle: partition key; shelf: sort key", "sand"]]},
                {"say": "In the code, these are the partition key and the sort key.",
                 "mark": ["aisle"]},
                {"say": "Ben gets one payment by its full address, and the 20 newest of an account touch 20 entries.",
                 "voice": "Ben gets one payment by its full address, and the twenty newest of an account touch twenty entries.",
                 "mark": ["ben"], "move": [[A_B, "back", 0]],
                 "notes": [["left", "range read: 20 entries touched", "mint"]]},
                {"say": "Then a shop owner asks for the payments of shop `M-0042`. The shop is not in the address.",
                 "voice": "Then a shop owner asks for the payments of shop M zero zero four two. The shop is not in the address.",
                 "mark": ["ben"]},
                {"say": "So Ben walks each aisle and touches 200,000 entries for 201 answers. How do you stop that walk?",
                 "voice": "So Ben walks each aisle and touches two hundred thousand entries for two hundred one answers. How do you stop that walk?",
                 "mark": ["aisle"], "move": [[A_B, "slow", 0], [A_B, "slow", 700], [A_B, "slow", 1400]], "dim": ["stand"],
                 "notes": [["right", "scan: 200,000 touched, 201 found", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the list of access patterns, and a copy for each one
            "part": 1,
            "title": "Each question that the key cannot answer gets its own copy",
            "chips": ["The list AP1 to AP6", "AP2 and AP3 are scans of the first key",
                      "Each copy is one more write for each payment"],
            "callout": ["insight", "Rule", "Write the questions down before you choose the keys."],
            "show": ALL,
            "set": {"stand": {"items": 0}},
            "links": {D_S: "hide", S_B: "hide"},
            "beats": [
                {"say": "So Anna writes down each question of the app, as the query that the code sends.",
                 "mark": ["list"],
                 "notes": [["top", "the access patterns: AP1 to AP6", "plain"]]},
                {"say": "Against the aisle key, AP1 is a range read. AP2 and AP3 are scans.",
                 "voice": "Against the aisle key, A P one is a range read. A P two and A P three are scans.",
                 "mark": ["list"],
                 "notes": [["left", "AP2, AP3: not in the address", "danger"]]},
                {"say": "So Anna adds a stand by the door, with the same payments in shop order. That copy is a global secondary index.",
                 "mark": ["stand"], "set": {"stand": {"items": 4}}, "links": {D_S: "solid", S_B: "solid"},
                 "notes": [["right", "the stand by the door: a second copy", "sand"]]},
                {"say": "Now each delivery fills two places. Each copy is one more write.",
                 "mark": ["door"], "move": [[D_A, "write", 0], [D_S, "write", 300]]},
                {"say": "A filter at the till costs what the read touched. What if the store refuses the walk?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: Cassandra, one table for each question
            "part": 2,
            "title": "Cassandra refuses the walk and asks for one table per question",
            "chips": ["`PRIMARY KEY ((merchant_id, day), status, ...)`", "The query by shop fails: `ALLOW FILTERING`",
                      "No gaps: skip `status`, and the query fails"],
            "show": ALL,
            "beats": [
                {"say": "Now the store refuses the walk: a query by shop on the account table fails.",
                 "mark": ["ben"], "move": [[A_B, "kill", 0]],
                 "notes": [["left", "the query fails: use ALLOW FILTERING", "danger"]]},
                {"say": "The error names the way out, `ALLOW FILTERING`. It means that a table is missing.",
                 "voice": "The error names the way out, allow filtering. It means that a table is missing.",
                 "mark": ["aisle"]},
                {"say": "So the stand becomes its own table, keyed by shop and day, and the code writes each payment twice.",
                 "mark": ["stand"], "move": [[D_A, "write", 0], [D_S, "write", 300]],
                 "notes": [["right", "payments_by_merchant_day", "plain"]]},
                {"say": "Ben asks for the FAILED payments after 09:00 and gets 2 rows. Without `status`, the query fails.",
                 "voice": "Ben asks for the failed payments after nine o'clock and gets two rows. Without status, the query fails.",
                 "mark": ["stand"], "move": [[S_B, "back", 0]],
                 "notes": [["right", "2 FAILED rows after 09:00", "mint"]]},
                {"say": "The day keeps a busy shop under 100,000 values a partition. What if the store can index any field?",
                 "voice": "The day keeps a busy shop under one hundred thousand values a partition. What if the store can index any field?",
                 "mark": ["stand"],
                 "notes": [["top", "under 100,000 values and 100 MB", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: MongoDB, the shape of a document and an ESR index; back to the till
            "part": 3,
            "title": "The ESR index reads 5 keys, and no index reads 1,000 documents",
            "chips": ["`{ merchantId: 1, status: 1, createdAt: -1 }`", "`IXSCAN`: 5 keys and 5 documents",
                      "Skip `status`: 200 keys and a sort"],
            "show": ALL,
            "beats": [
                {"say": "In MongoDB, each account can hold a short summary inside it: its last 3 payments.",
                 "voice": "In MongoDB, each account can hold a short summary inside it: its last three payments.",
                 "mark": ["aisle"],
                 "notes": [["left", "embed the last 3, not all: 16 MiB", "plain"]]},
                {"say": "Payments grow for years, so each payment stays its own document, with the id of its account.",
                 "mark": ["aisle"]},
                {"say": "With no index, the shop question reads 1,000 documents and sorts them. That is Ben's walk again.",
                 "voice": "With no index, the shop question reads one thousand documents and sorts them. That is Ben's walk again.",
                 "mark": ["aisle"], "move": [[A_B, "slow", 0], [A_B, "slow", 700]],
                 "notes": [["right", "no index: 1,000 documents", "danger"]]},
                {"say": "Anna orders the stand by equality, sort, then range: shop, status, newest first. Ben reads 5 keys for 5 payments.",
                 "voice": "Anna orders the stand by equality, sort, then range: shop, status, newest first. Ben reads five keys for five payments.",
                 "mark": ["stand"], "move": [[S_B, "back", 0]],
                 "notes": [["right", "the ESR index: 5 keys, 5 documents", "mint"]]},
                {"say": "Back at the till, the shop owner gets the answer from the stand. Which of your questions has no stand?",
                 "mark": ["ben"],
                 "notes": [["top", "which question has no copy?", "mint"]]},
            ],
        },
    ],
}
