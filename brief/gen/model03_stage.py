"""The stage of lesson model-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee counter at the morning rush. Order slips go on one rail (the DynamoDB table): one hook for
   each customer (the partition key), and the slips on a hook in order (the sort key).
2. The people: Leo and Nina, two baristas (two workers of your code), and Ivy, a customer (the client that retries).
3. The stake: Ivy hears nothing and orders again, and she pays twice.
4. The search: the rail from near: how the slips hang, and what a second slip on the same place does (a plain put
   replaces, with no error: one item, 9900).
5. The first fix: look at the hook first, then pin. Leo and Nina both see nothing, and both pin a slip.
6. The turn: check and pin in one move (a conditional write, `attribute_not_exists(pk)`), with the receipt number as
   the key. The second slip goes in the bin. Then read one hook, not the whole rail (5 slips, not 2,000), and count
   what a slip costs (400.0 units for 399 KB; one hook takes 1,000 write units a second). The limit: the claim and
   the payment are still two writes.
7. The return: the next morning, Ivy orders twice, and the second slip goes in the bin. In your code: which key claims
   a payment?

The picture is the analogy of the lesson (brief/retrofit/model-03.md): the coffee counter of found-03, the course
picture for retries. The order rail is the table, a reorder is a retry, and the bin is the second slip that the
conditional write refuses. The coins are a cost, as in the other lessons. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is at the back on the centre line, Leo and
Nina are a mirror pair with links to the rail (u = -4 and v = 4) and to the bin at the front on the centre line
(v = -6 and u = 6). Ivy stands in front of Leo (u = -4), and the coins mirror her on the right.
"""

I_L, L_R, N_R, L_B, N_B = "il", "lr", "nr", "lb", "nb"

ALL = ["rail", "leo", "nina", "bin", "ivy", "coins"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. An order rail with slips is at the back in the middle. Leo, a barista, "
           "stands at a counter on the left, and Nina, a second barista, stands at a counter on the right. A bin "
           "stands at the front in the middle. Ivy, a customer, stands in front of Leo, and a stack of coins stands "
           "on the right.",
    "legend": [["an order: a write", "req"], ["a read", "back"], ["a second order: a retry", "kill"],
               ["a walk through each slip: a scan", "slow"], ["a slip in the bin", "empty"]],
    "view": {"wide": [-350, -190, 700, 400], "phone": [-170, -218, 340, 440]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -196]},
        "left": {"wide": [-222, -100], "phone": [0, 170]},
        "right": {"wide": [222, -100], "phone": [0, 198]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [-4, 4], "phone": [-7, 7], "name": "Order rail", "tag": "over",
                 "opts": {"orders": ["12", "13", "14"], "slots": 6}},
        "leo": {"kind": "ServiceDesk", "at": [-4, -6], "phone": [-7, -1], "name": "Leo",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "nina": {"kind": "ServiceDesk", "at": [6, 4], "phone": [1, 7], "name": "Nina",
                 "opts": {"sign": "coffee", "skin": "medium", "hair": "#2b211c", "shirt": "blue", "bun": True}},
        "bin": {"kind": "Bin", "at": [6, -6], "phone": [1, -1], "name": "Bin"},
        "ivy": {"kind": "Person", "at": [-4, -12], "phone": None, "name": "Ivy",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "coins": {"kind": "Coins", "at": [12, 4], "phone": [5, -5], "name": "Cost", "opts": {"stacks": [1]}},
    },
    "links": {
        I_L: ["ivy", "leo", {"heads": "end"}],
        L_R: ["leo", "rail", {"heads": "both"}],
        N_R: ["nina", "rail", {"heads": "both"}],
        L_B: ["leo", "bin", {"heads": "end"}],
        N_B: ["nina", "bin", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a hash map of small sorted maps
            "part": 0,
            "title": "One hook for each customer, and the slips on it stay sorted",
            "chips": ["`pk = ACCT#A-1001`, `sk = PAY#...`", "The Query returns `META`, 2 `PAY#`, `REFUND#`",
                      "A time with no milliseconds sorts wrong"],
            "show": ALL,
            "set": {"bin": {"ticket": ""}, "coins": {"stacks": [1]}},
            "beats": [
                {"say": "At the morning rush, Ivy orders, and Leo pins her slip on the rail.",
                 "mark": ["leo"], "move": [[I_L, "req", 0], [L_R, "req", 1000]],
                 "notes": [["top", "the order rail: one DynamoDB table", "sand"]]},
                {"say": "The rail of your coffee counter has a hook for each customer, with its slips in order.",
                 "mark": ["rail"],
                 "notes": [["left", "the hook: the partition key", "sand"], ["right", "the order on it: the sort key", "sand"]]},
                {"say": "In the code, the hook is `pk`, such as `ACCT#A-1001`, and the order on it comes from `sk`.",
                 "voice": "In the code, the hook is the partition key, and the order on it comes from the sort key.",
                 "mark": ["rail"]},
                {"say": "Leo reads one hook: `META`, two `PAY#` slips, then `REFUND#`. The account `A-2002` is not there.",
                 "voice": "Leo reads one hook: the meta item, two payments, then a refund. The other account is not there.",
                 "mark": ["leo"], "move": [[L_R, "back", 0, "back"]],
                 "notes": [["top", "META, PAY#, PAY#, REFUND#", "mint"]]},
                {"say": "But a time with no milliseconds sorts after `10:15:03.120Z`. What else does the rail do quietly?",
                 "voice": "But a time with no milliseconds sorts after a time with them. What else does the rail do quietly?",
                 "mark": ["rail"],
                 "notes": [["top", "03Z sorts after 03.120Z", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the Enhanced Client, and a put that replaces
            "part": 1,
            "title": "A plain put on the same key replaces the slip with no error",
            "chips": ["`@DynamoDbBean class PaymentItem`", "Two puts, one item: `amountMinor` 9900",
                      "A new key each time gives two items"],
            "show": ALL,
            "set": {"bin": {"ticket": ""}, "coins": {"stacks": [1]}},
            "beats": [
                {"say": "Leo writes each order on a printed slip. In the code, the Enhanced Client turns a Kotlin class into an item.",
                 "mark": ["leo"],
                 "notes": [["left", "a Kotlin class becomes an item", "plain"]]},
                {"say": "Then Ivy orders again with the same number, and Leo pins a second slip on the same place.",
                 "mark": ["leo"], "move": [[I_L, "kill", 0], [L_R, "req", 1000]]},
                {"say": "The new slip replaces the old one, with no error. The rail keeps one item, and its amount is 9900.",
                 "voice": "The new slip replaces the old one, with no error. The rail keeps one item, and its amount is nine thousand nine hundred.",
                 "mark": ["rail"],
                 "notes": [["right", "two puts, one item: 9900", "plain"]]},
                {"say": "With a new key each time, the same order becomes two items. So how does the rail refuse a second slip?",
                 "mark": ["rail"],
                 "notes": [["top", "a new key each time: two items", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the conditional write
            "part": 2,
            "title": "Check and pin in one move, and the second slip goes in the bin",
            "chips": ["`attribute_not_exists(pk)`", "The second put: `ConditionalCheckFailedException`",
                      "A key with the arrival time lets both through"],
            "callout": ["insight", "Rule", "Make the key of the claim from the idempotency key only."],
            "show": ALL,
            "set": {"bin": {"ticket": ""}, "coins": {"stacks": [1]}},
            "beats": [
                {"say": "Ivy's card reader hears nothing and sends the order again. Leo and Nina each get one copy.",
                 "mark": ["leo", "nina"], "move": [[I_L, "kill", 0]]},
                {"say": "First plan: each one looks at the hook, sees nothing, and pins a slip. Ivy pays twice.",
                 "mark": ["leo", "nina"], "move": [[L_R, "req", 0], [N_R, "req", 200]],
                 "notes": [["top", "read, then write: two payments", "danger"]]},
                {"say": "So the put carries a condition, `attribute_not_exists(pk)`. DynamoDB checks it and writes in one step.",
                 "voice": "So the put carries a condition: the key must not exist yet. DynamoDB checks it and writes in one step.",
                 "mark": ["rail"], "move": [[L_R, "req", 0]],
                 "notes": [["top", "check and write in one step", "mint"]]},
                {"say": "Nina's put fails with a conditional check error, and her slip goes in the bin.",
                 "mark": ["bin"], "set": {"bin": {"ticket": "12"}}, "move": [[N_B, "empty", 0]],
                 "notes": [["right", "ConditionalCheckFailedException", "mint"]]},
                {"say": "One gap is left: the claim and the payment are two writes. Now, how does Leo find Ivy's newest slips?",
                 "mark": ["leo"],
                 "notes": [["left", "claim and payment: two writes", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: Query, not Scan
            "part": 3,
            "title": "One hook gives 5 slips, and a walk of the rail reads 2,000",
            "chips": ["`sortBeginsWith(\"PAY#\")`, newest first", "The Query reads 5; the Scan reads 2,000 for 20",
                      "A filter costs what the read touched"],
            "show": ALL,
            "set": {"bin": {"ticket": "12"}, "coins": {"stacks": [1]}},
            "beats": [
                {"say": "Leo goes to Ivy's hook, starts at the newest payment, and reads 5 slips for 0.5 capacity units.",
                 "voice": "Leo goes to Ivy's hook, starts at the newest payment, and reads five slips for zero point five capacity units.",
                 "mark": ["leo"], "move": [[L_R, "back", 0, "back"]],
                 "notes": [["left", "Query: 5 read, 0.5 units", "mint"]]},
                {"say": "In the code, that is a Query on the prefix `PAY#`, read backward.",
                 "voice": "In the code, that is a Query on the payment prefix, read backward.",
                 "mark": ["rail"]},
                {"say": "Asked only for payments over 80.00, Leo still reads all 20 slips on the hook, and returns 4.",
                 "voice": "Asked only for payments over eighty, Leo still reads all twenty slips on the hook, and returns four.",
                 "mark": ["leo"], "move": [[L_R, "back", 0, "back"]],
                 "notes": [["left", "the filter: 20 read, 4 returned", "danger"]]},
                {"say": "Nina walks the whole rail for the same 20 slips. She reads 2,000 and uses 20.0 units.",
                 "voice": "Nina walks the whole rail for the same twenty slips. She reads two thousand and uses twenty point zero units.",
                 "mark": ["nina"], "move": [[N_R, "slow", 0, "back"], [N_R, "slow", 600, "back"], [N_R, "slow", 1200, "back"]],
                 "notes": [["right", "Scan: 2,000 read, 20.0 units", "danger"]]},
                {"say": "Her cost grows with the rail, not with the answer. But what does each slip cost?",
                 "mark": ["coins"]},
            ],
        },
        {   # chapter 5, part 5: what an item costs; back to the morning rush
            "part": 4,
            "title": "A big slip costs 400 units, and one hook takes 1,000 a second",
            "chips": ["`ReturnConsumedCapacity`", "399 KB: 400.0 to write; 50.0 or 100.0 to read",
                      "A hot key meets the partition ceiling"],
            "callout": ["warn", "Limit", "One partition key takes at most 1,000 write units a second."],
            "show": ALL,
            "set": {"bin": {"ticket": ""}, "coins": {"stacks": [1]}},
            "beats": [
                {"say": "A small slip costs 1.0 write unit. An order of 399 KB costs 400.0 units.",
                 "voice": "A small slip costs one point zero write unit. An order of three hundred ninety-nine kilobytes costs four hundred point zero units.",
                 "mark": ["coins"], "set": {"coins": {"stacks": [10]}},
                 "notes": [["right", "399 KB: 400.0 write units", "danger"]]},
                {"say": "To read it costs 50.0 units, or 100.0 for a strong read. One field costs the same.",
                 "voice": "To read it costs fifty point zero units, or one hundred point zero for a strong read. One field costs the same.",
                 "mark": ["coins"], "set": {"coins": {"stacks": [10]}},
                 "notes": [["right", "read: 50.0, or 100.0 strong", "plain"]]},
                {"say": "In the code, one partition key takes at most 1,000 write units a second. A big shop on a sale day meets that ceiling.",
                 "voice": "In the code, one partition key takes at most one thousand write units a second. A big shop on a sale day meets that ceiling.",
                 "mark": ["rail"],
                 "notes": [["top", "one hook: 1,000 write units a second", "danger"]]},
                {"say": "Next morning, Ivy orders twice, and the second slip goes in the bin. Which key claims a payment in your code?",
                 "mark": ["bin"], "set": {"bin": {"ticket": "12"}},
                 "move": [[I_L, "kill", 0], [L_B, "empty", 1000]],
                 "notes": [["top", "which key claims your payment?", "mint"]]},
            ],
        },
    ],
}
