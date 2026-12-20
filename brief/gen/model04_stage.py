"""The stage of lesson model-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your supermarket of the lessons "Why other data models exist" and "Model the access patterns first".
   Aisle A-1001 holds one account, aisle A-2002 another, a stand by the door holds a second order, and Ben runs the
   checkout.
2. The people: Anna, who opens the account screen and moves money, and Ben, the cashier at the checkout.
3. The stake: with two tables the account screen costs two requests; and five separate writes of a transfer can stop
   after the debit, so 30.00 leaves A-1001 and never arrives.
4. The search: the order of the labels on the shelf, the stand by the door, and one basket at the checkout.
5. The first fix: five separate requests (or a batch, which can partly succeed).
6. The turn: the whole account in one aisle, with labels that put the profile right after the newest payment (one
   backward read); a stand for each question with no account; and one basket of five writes at the checkout
   (TransactWriteItems): a false condition voids the whole basket. The limit: the picture breaks at the cost (a void
   basket costs nothing; five items cost 10 write units, also when cancelled), and a Query can see half a transfer.
7. The return: the account screen is one read again, and a retry with the same token writes nothing. In your code:
   which writes must share one basket?

The picture is the analogy of the lesson (brief/retrofit/model-04.md): the supermarket of model-01 and model-02, the
same picture for the same idea (aisle = item collection, shelf order = sort key, the stand by the door = a GSI), plus
its checkout: a declined card voids the basket, all or nothing. The coins are a cost, as in the other lessons. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The stand by the door is at the back and Ben's
checkout at the front, both on the centre line. The two aisles are a mirror pair, each with a link to the checkout
(v = -6 and u = 6). Aisle A-1001 also has a link to the stand (u = -6). Anna stands in front of it, and the coins mirror
her on the right.
"""

C_1, C_2, R_S = "c1", "c2", "rs"

ALL = ["stand", "a1", "a2", "ben", "anna", "coins"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric supermarket floor. A stand by the door is at the back in the middle. Aisle A-1001 stands on "
           "the left and aisle A-2002 on the right. Ben runs the checkout at the front in the middle. Anna stands with "
           "a cart in front of aisle A-1001, and a stack of coins stands on the right.",
    "legend": [["a write", "write"], ["a read", "back"], ["a refill of the stand, later", "slow"],
               ["a cancelled write", "kill"]],
    "view": {"wide": [-350, -200, 700, 420], "phone": [-170, -218, 340, 490]},
    "slots": {
        "top": {"wide": [0, -180], "phone": [0, -196]},
        "left": {"wide": [-222, -110], "phone": [0, 218]},
        "right": {"wide": [222, -110], "phone": [0, 246]},
    },
    "things": {
        "stand": {"kind": "GoodsShelf", "at": [-6, 6], "phone": [-6, 6], "name": "Stand by the door", "tag": "over",
                  "opts": {"goods": "card", "items": 4, "sign": "index"}},
        "a1": {"kind": "ShopShelf", "at": [-6, -6], "phone": [-6, -2], "name": "Aisle A-1001"},
        "a2": {"kind": "ShopShelf", "at": [6, 6], "phone": [2, 6], "name": "Aisle A-2002"},
        "ben": {"kind": "ServiceDesk", "at": [6, -6], "phone": [2, -2], "name": "Ben, checkout",
                "opts": {"sign": "till", "skin": "deep", "hair": "#1f1a17", "shirt": "green"}},
        "anna": {"kind": "Shopper", "at": [-6, -14], "phone": [6, -11], "name": "Anna",
                 "opts": {"shirt": "blue", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "coins": {"kind": "Coins", "at": [14, 6], "phone": [11, -6], "name": "Cost", "opts": {"stacks": [5]}},
    },
    "links": {
        C_1: ["ben", "a1", {"heads": "end"}],
        C_2: ["ben", "a2", {"heads": "end"}],
        R_S: ["a1", "stand", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: single-table design
            "part": 0,
            "title": "One backward read returns the profile and the newest payments",
            "chips": ["`sk BETWEEN \"PAY#\" AND \"PROFILE\"`, backward", "`PROFILE`, then the 3 newest payments",
                      "Without the key design, nobody can read the table"],
            "show": ALL,
            "set": {"coins": {"stacks": [5]}},
            "beats": [
                {"say": "Back in your supermarket, Anna opens the account screen of `A-1001`. With two tables, it costs two requests.",
                 "voice": "Back in your supermarket, Anna opens the account screen of A one zero zero one. With two tables, it costs two requests.",
                 "mark": ["anna"],
                 "notes": [["top", "the account screen: two requests", "danger"]]},
                {"say": "So the whole account goes in one aisle. In the code, that is one partition key.",
                 "mark": ["a1"],
                 "notes": [["left", "one aisle: one item collection", "sand"]]},
                {"say": "The shelf order comes only from the labels. `PA` sorts before `PR`, so the profile stands right after the newest payment.",
                 "voice": "The shelf order comes only from the labels. P A sorts before P R, so the profile stands right after the newest payment.",
                 "mark": ["a1"]},
                {"say": "One backward read between `PAY#` and `PROFILE` returns the profile, then the 3 newest payments.",
                 "voice": "One backward read between pay and profile returns the profile, then the three newest payments.",
                 "mark": ["anna"],
                 "notes": [["left", "PROFILE, then the 3 newest payments", "mint"]]},
                {"say": "But support has only a receipt number. Which aisle holds that?",
                 "mark": ["a1"]},
            ],
        },
        {   # chapter 2, part 2: global secondary indexes
            "part": 1,
            "title": "The stand by the door holds only the items with its key",
            "chips": ["The GSIs `byPayment` and `byMerchant`", "13 items; 9 and 7 in the indexes",
                      "The index is updated later, not at once"],
            "show": ALL,
            "set": {"coins": {"stacks": [5]}},
            "beats": [
                {"say": "So a stand by the door holds the same items in a second order: a global secondary index.",
                 "mark": ["stand"],
                 "notes": [["right", "the stand: a global secondary index", "sand"]]},
                {"say": "One index orders by shop, status and time. Skip the status, and the query fails.",
                 "mark": ["stand"],
                 "notes": [["right", "skip status: ValidationException", "danger"]]},
                {"say": "Profiles and ledger lines have no payment id, so they stay off. Of 13 items, the indexes hold 9 and 7.",
                 "voice": "Profiles and ledger lines have no payment id, so they stay off. Of thirteen items, the indexes hold nine and seven.",
                 "mark": ["stand"],
                 "notes": [["left", "13 items: 9 and 7 in the indexes", "plain"]]},
                {"say": "Staff refill the stand after the aisle changes, not at once. A payment now costs three writes.",
                 "mark": ["a1"], "move": [[R_S, "slow", 0]]},
                {"say": "A strong read of the stand fails, so the balance check reads the aisle. Now Anna moves money.",
                 "mark": ["a1"]},
            ],
        },
        {   # chapter 3, part 3: transactions, all or nothing
            "part": 2,
            "title": "One false condition voids the whole basket of five writes",
            "chips": ["`TransactWriteItems` with 5 actions", "500.00 cancelled: reason 0, `ConditionalCheckFailed`",
                      "Five separate requests can stop after the debit"],
            "callout": ["insight", "Rule", "Put the writes that must agree in one transaction, each with its condition."],
            "show": ALL,
            "set": {"coins": {"stacks": [5]}},
            "beats": [
                {"say": "Anna moves 30.00 from `A-1001` to `A-2002`. That is a debit, a credit, two ledger lines and a claim.",
                 "voice": "Anna moves thirty from A one zero zero one to A two zero zero two. That is a debit, a credit, two ledger lines and a claim.",
                 "mark": ["a1", "a2"],
                 "notes": [["top", "one transfer: five writes", "plain"]]},
                {"say": "Five separate requests can stop after the debit. Then the 30.00 never arrives.",
                 "voice": "Five separate requests can stop after the debit. Then the thirty never arrives.",
                 "mark": ["a1"],
                 "notes": [["top", "debit done, credit lost", "danger"]]},
                {"say": "So Ben scans all five in one basket. In the code, that is one `TransactWriteItems`: all or nothing.",
                 "voice": "So Ben scans all five in one basket. In the code, that is one transaction: all or nothing.",
                 "mark": ["ben"], "move": [[C_1, "write", 0], [C_2, "write", 300]],
                 "notes": [["top", "committed: balances 7000 and 8000", "mint"]]},
                {"say": "Then Anna sends 500.00, more than she has. The debit fails, and the whole basket is void.",
                 "voice": "Then Anna sends five hundred, more than she has. The debit fails, and the whole basket is void.",
                 "mark": ["ben"], "move": [[C_1, "kill", 0], [C_2, "kill", 300]],
                 "notes": [["left", "reason 0: ConditionalCheckFailed", "plain"]]},
                {"say": "The other four say `None`, and nothing changed. What does a void basket cost?",
                 "voice": "The other four say none, and nothing changed. What does a void basket cost?",
                 "mark": ["a1", "a2"]},
            ],
        },
        {   # chapter 4, part 4: cost and promises; back to the account screen
            "part": 3,
            "title": "Five items cost 10 write units, and a retry needs two guards",
            "chips": ["The client request token, and the claim item", "The same token: success, no write, 7000",
                      "A Query can see half a transfer"],
            "show": ALL,
            "set": {"coins": {"stacks": [5]}},
            "beats": [
                {"say": "Here the picture breaks: a void basket costs nothing. Five items cost 10 write units, also when cancelled.",
                 "voice": "Here the picture breaks: a void basket costs nothing. Five items cost ten write units, also when cancelled.",
                 "mark": ["coins"], "set": {"coins": {"stacks": [10]}},
                 "notes": [["right", "5 items: 10 write units", "danger"]]},
                {"say": "And a Query during the transfer can see some items changed and others not yet.",
                 "mark": ["a1"],
                 "notes": [["left", "a Query: read-committed", "danger"]]},
                {"say": "Anna sends the same transfer again with the same token. It returns success, and `A-1001` stays at 7000.",
                 "voice": "Anna sends the same transfer again with the same token. It returns success, and the balance stays at seven thousand.",
                 "mark": ["ben"],
                 "notes": [["top", "same token: success, no write", "mint"]]},
                {"say": "A queue that sends it an hour later has a new token. Only the claim item stops that one.",
                 "mark": ["ben"]},
                {"say": "Back at the screen, one read shows the account. Which writes in your code must share one basket?",
                 "mark": ["anna"],
                 "notes": [["top", "which writes share one basket?", "mint"]]},
            ],
        },
    ],
}
