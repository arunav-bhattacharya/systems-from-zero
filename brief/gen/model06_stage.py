"""The stage of lesson model-06: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/model06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the counter of a bakery that uses your payment service. A customer paid 68.37 and brings most of it back.
2. The people: Anna and Ben, at two tills. They share one paper receipt and one pen, as in the course picture for a
   shared value and its lock.
3. The stake: Anna and Ben each refund 60.00 in the same second, and the bakery refunds 120.00.
4. The search: one refund from near: where is it written, and what does the second till read?
5. The first fix: loose refund slips in a box (a referenced collection). Each till checks the box, and both pass.
6. The turn: the refunds go on the receipt itself, next to a total, and one write checks the rule. The limits: a text
   amount slips past until a validator stops it, a read with no index reads each receipt, PostgreSQL does the same with
   a row lock, and the receipt picture breaks on copies, where an OK at w: 1 is rolled back.
7. The return: the next morning the refund rule still holds. In your code: which write concern does the connection
   string set?

The picture is the analogy of the lesson (brief/retrofit/model-06.md): two tills, one receipt with the refunds on it,
one pen. The loose slips are the referenced shape, and the oplog is the notebook of the course. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The receipt is in the middle of a cross, with the pen in
front of it on the centre line. Anna and Ben are a mirror pair at the front, left and right, with links along u = -3
and v = 3. The two places at the back, left and right, take the thing of each step (the index, the rule card, the
funnel, PostgreSQL, the two copies), with links to the receipt along v = 3 and u = -3. The box of slips and the oplog
take the place at the front of the centre line, with links to Anna along v = -7 and to Ben along u = 7.
"""

A_R, B_R, A_F, B_F = "ar", "br", "af", "bf"          # Anna and Ben to the receipt, and to the thing at the front
R_L, R_R = "rl", "rr"                                # the receipt to the thing at the back left, at the back right

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bakery counter. A paper receipt on a small till stands in the middle, with one pen in a "
           "holder in front of it. Anna sits at a till on the front left, and Ben sits at a till on the front right.",
    "legend": [["a write of a till", "req"], ["an answer", "back"], ["a copy or a read inside the store", "msg"],
               ["a write that the store refuses", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -214, 340, 410]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-236, -124], "phone": [0, 136]},
        "right": {"wide": [236, -124], "phone": [0, 167]},
    },
    "things": {
        "rcpt": {"kind": "LineSheet", "at": [-3, 3], "phone": [-3, 3], "name": "pay-81002 receipt", "tag": "over",
                 "opts": {"title": "receipt", "lines": ["line", "line", "line"]}},
        "pen": {"kind": "Pen", "at": [3, -3], "phone": [3, -3], "name": "One pen", "opts": {"state": "in"}},
        "anna": {"kind": "ServiceDesk", "at": [-3, -7], "phone": [-3, -5], "name": "Anna, till 1",
                 "opts": {"sign": "till 1", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [7, 3], "phone": [5, 3], "name": "Ben, till 2",
                "opts": {"sign": "till 2", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "slips": {"kind": "LetterTray", "at": [7, -7], "phone": [5, -5], "name": "Box of slips",
                  "opts": {"letters": 0}},
        "log": {"kind": "Ledger", "at": [7, -7], "phone": [5, -5], "name": "Oplog", "opts": {"rows": 5, "fresh": False}},
        "rule": {"kind": "RuleCard", "at": [-3, 15], "phone": [-3, 12], "name": "Validator", "tag": "over",
                 "opts": {"word": "schema", "tone": "blue", "lines": 2}},
        "idx": {"kind": "LineSheet", "at": [-15, 3], "phone": [-12, 3], "name": "Index", "tag": "over",
                "opts": {"title": "index", "lines": ["line"] * 5}},
        "fun": {"kind": "Funnel", "at": [-3, 13], "phone": [-3, 12], "name": "Pipeline", "tag": "over"},
        "pg": {"kind": "Cylinder", "at": [-15, 3], "phone": [-12, 3], "name": "PostgreSQL", "tag": "over"},
        "cp2": {"kind": "LineSheet", "at": [-16, 3], "phone": [-12, 3], "name": "mongo2",
                "opts": {"title": "copy", "lines": ["line", "line", "line", "new"]}},
        "cp3": {"kind": "LineSheet", "at": [-3, 16], "phone": [-3, 12], "name": "mongo3",
                "opts": {"title": "copy", "lines": ["line", "line", "line", "new"]}},
    },
    "links": {
        A_R: ["anna", "rcpt", {"heads": "end"}],
        B_R: ["ben", "rcpt", {"heads": "end"}],
        A_F: ["anna", "slips", {"heads": "end"}],
        B_F: ["ben", "slips", {"heads": "end"}],
        "il": ["rcpt", "idx", {"heads": "both"}],
        "rl": ["rcpt", "rule", {"heads": "both"}],
        "fl": ["rcpt", "fun", {"heads": "end"}],
        "pl": ["rcpt", "pg", {"heads": "end"}],
        "c2": ["rcpt", "cp2", {"heads": "end"}],
        "c3": ["rcpt", "cp3", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: slips in a box fail, the receipt with one pen works
            "part": 0,
            "title": "Refunds on the receipt: the second till finds the new total",
            "chips": ["One `updateOne` with the rule in its filter", "`modifiedCount` 1, then 0",
                      "Refunds in a second collection both pass"],
            "callout": ["insight", "Rule", "Put the rule in the filter of one write to one document."],
            "show": ["rcpt", "pen", "anna", "ben"],
            "links": {A_F: "hide", B_F: "hide"},
            "beats": [
                {"say": "A customer paid 68.37, and wants most back. Anna and Ben each refund 60.00 at once.",
                 "voice": "A customer paid sixty-eight point three seven, and wants most back. Anna and Ben each refund sixty at once.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "one payment of 68.37, two refunds of 60.00", "sand"]]},
                {"say": "First, the refunds go on loose slips in a box. Each till sees none, and drops one in.",
                 "mark": ["slips"], "add": ["slips"], "links": {A_F: "solid", B_F: "solid"},
                 "set": {"slips": {"letters": 2}}, "move": [[A_F, "req", 0], [B_F, "req", 0]]},
                {"say": "The bakery refunds 120.00. In the code, the box is a second collection.",
                 "voice": "The bakery refunds one hundred twenty. In the code, the box is a second collection.",
                 "mark": ["slips"],
                 "notes": [["top", "120.00 refunded on a 68.37 payment", "danger"]]},
                {"say": "So the refunds go on the receipt, next to a total, and one pen lets one till write.",
                 "mark": ["rcpt"], "remove": ["slips"], "links": {A_F: "hide", B_F: "hide"},
                 "set": {"pen": {"state": "out"}, "rcpt": {"lines": ["line", "line", "line", "new"]}}, "move": [[A_R, "req", 0]],
                 "notes": [["top", "embedded: the refunds inside the payment", "mint"]]},
                {"say": "Anna gets a count of 1, and Ben gets 0. What if an amount is text?",
                 "voice": "Anna gets a count of one, and Ben gets zero. What if an amount is text?",
                 "mark": ["anna", "ben"], "set": {"pen": {"state": "in"}, "rcpt": {"lines": ["line", "line", "line", "new"]}},
                 "move": [[A_R, "back", 0, "back"], [B_R, "kill", 300]],
                 "notes": [["left", "modifiedCount 1", "mint"], ["right", "modifiedCount 0", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: a text amount, and the rule card
            "part": 1,
            "title": "A text amount adds 0 to the sum, until a validator refuses it",
            "chips": ["A `$jsonSchema` validator", "`$sum` skips the text `\"42.50\"`",
                      "`strict` leaves old documents unchecked"],
            "show": ["rcpt", "pen", "anna", "ben"],
            "set": {"rcpt": {"lines": ["line", "line", "line", "new"]}},
            "beats": [
                {"say": "An old import job stored the amount \"42.50\" as text. MongoDB took it with no error.",
                 "voice": "An old import job stored one amount as text. MongoDB took it with no error.",
                 "mark": ["rcpt"],
                 "notes": [["top", "\"42.50\": an amount stored as text", "danger"]]},
                {"say": "A sum skips a value that is not a number. Each report total is now wrong by 42.50.",
                 "voice": "A sum skips a value that is not a number. Each report total is now wrong by forty-two point five zero.",
                 "mark": ["rcpt"],
                 "notes": [["top", "$sum of that payment: 0", "danger"]]},
                {"say": "So the bakery adds a rule card. In the code, it is a `$jsonSchema` validator.",
                 "voice": "So the bakery adds a rule card. In the code, it is a JSON schema validator.",
                 "mark": ["rule"], "add": ["rule"], "move": [["rl", "msg", 0]]},
                {"say": "Each new write must pass it, so a status of PENDING fails. The old text amount stays.",
                 "voice": "Each new write must pass it, so a status of pending fails. The old text amount stays.",
                 "mark": ["rule"], "move": [[B_R, "kill", 0]],
                 "notes": [["right", "Document failed validation", "plain"]]},
                {"say": "The level `constraint` checks each stored document and names `pay-79999`. How does a dashboard find receipts fast?",
                 "voice": "The level constraint checks each stored document and names the bad payment. How does a dashboard find receipts fast?",
                 "mark": ["rule"],
                 "notes": [["right", "constraint names pay-79999", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the index, a sorted list of keys
            "part": 2,
            "title": "With the index, 5 results cost 5 keys and no document",
            "chips": ["`{ merchantId: 1, status: 1, createdAt: -1 }`", "`IXSCAN`: 5 keys, 0 documents",
                      "A unique index allows one null"],
            "show": ["rcpt", "pen", "anna", "ben"],
            "set": {"rcpt": {"lines": ["line", "line", "line", "new"]}},
            "beats": [
                {"say": "The shop dashboard wants the 5 newest FAILED payments. With no index, Ben reads all 1,001 documents.",
                 "voice": "The shop dashboard wants the five newest failed payments. With no index, Ben reads all one thousand one documents.",
                 "mark": ["ben"], "move": [[B_R, "req", 0], [B_R, "back", 1200, "back"]],
                 "notes": [["top", "COLLSCAN: 1,001 documents for 5", "danger"]]},
                {"say": "An index is a sorted list of keys, and each key points to one document.",
                 "mark": ["idx"], "add": ["idx"], "move": [["il", "msg", 0]]},
                {"say": "With the index, the query reads 5 keys and 0 documents. The keys hold each field that it returns.",
                 "voice": "With the index, the query reads five keys and zero documents. The keys hold each field that it returns.",
                 "mark": ["idx"],
                 "notes": [["top", "covered query: 5 keys, 0 documents", "mint"]]},
                {"say": "A unique index has a trap. A document with no key counts as null, and a second null fails.",
                 "mark": ["idx"], "move": [[A_R, "kill", 0]],
                 "notes": [["top", "E11000 duplicate key: null", "danger"]]},
                {"say": "So the index takes only the documents that have a key. Then finance wants the full day.",
                 "mark": ["anna", "ben"], "remove": ["idx"]},
            ],
        },
        {   # chapter 4, part 4: the pipeline
            "part": 3,
            "title": "Match first, and the pipeline reads 200 of 1,001 payments",
            "chips": ["`$match`, then `$group`", "`GROUP > FETCH > IXSCAN`: 200 documents",
                      "A blocking stage over 100 MB goes to disk"],
            "show": ["rcpt", "pen", "anna", "ben"],
            "set": {"rcpt": {"lines": ["line", "line", "line", "new"]}},
            "beats": [
                {"say": "Finance wants the day of shop `M-0042`, for each status.",
                 "voice": "Finance wants the day of the shop, for each status.",
                 "mark": ["rcpt"]},
                {"say": "The pipeline is a list of stages, and each stage passes documents to the next.",
                 "mark": ["fun"], "add": ["fun"], "move": [["fl", "msg", 0]]},
                {"say": "With `$match` first, the index finds the 200 payments of the shop. The plan reads 200 documents.",
                 "voice": "With match first, the index finds the two hundred payments of the shop. The plan reads two hundred documents.",
                 "mark": ["fun"], "move": [["fl", "msg", 0]],
                 "notes": [["left", "GROUP > FETCH > IXSCAN: 200 documents", "mint"]]},
                {"say": "29 payments FAILED, for 155,317 cents. 171 SETTLED, for 892,617 cents.",
                 "voice": "Twenty-nine payments failed, for one hundred fifty-five thousand three hundred seventeen cents. One hundred seventy-one settled, for eight hundred ninety-two thousand six hundred seventeen cents.",
                 "mark": ["fun"],
                 "notes": [["right", "29 FAILED, 171 SETTLED", "plain"]]},
                {"say": "A group stage holds its documents in memory. Can PostgreSQL keep the same receipt?",
                 "mark": ["rcpt"], "remove": ["fun"]},
            ],
        },
        {   # chapter 5, part 5: the same receipt in PostgreSQL
            "part": 4,
            "title": "PostgreSQL keeps the receipt in a jsonb row, with a row lock",
            "chips": ["One guarded `UPDATE` on a `jsonb` column", "`UPDATE 1`, then `UPDATE 0`",
                      "GIN answers `@>`, not ranges"],
            "show": ["rcpt", "pen", "anna", "ben"],
            "set": {"rcpt": {"lines": ["line", "line", "line", "new"]}},
            "beats": [
                {"say": "The bakery tries the receipt in PostgreSQL: one row, with the document in a `jsonb` column.",
                 "voice": "The bakery tries the receipt in Postgres: one row, with the document in a J S O N B column.",
                 "mark": ["pg"], "add": ["pg"], "move": [["pl", "msg", 0]]},
                {"say": "One guarded `UPDATE` holds the rule. The first refund gives `UPDATE 1`, and the second `UPDATE 0`.",
                 "voice": "One guarded update holds the rule. The first refund gives update one, and the second update zero.",
                 "mark": ["anna", "ben"], "move": [[A_R, "req", 0], [B_R, "kill", 400]],
                 "notes": [["top", "UPDATE 1, then UPDATE 0", "mint"]]},
                {"say": "In a race, the second update waits for the row lock, the same pen. Then it finds the new total.",
                 "mark": ["pen"], "set": {"pen": {"state": "out"}},
                 "notes": [["top", "it waited 2.0 seconds for the lock", "plain"]]},
                {"say": "PostgreSQL adds joins and transactions over any rows, so the receipt sits next to the ledger.",
                 "voice": "Postgres adds joins and transactions over any rows, so the receipt sits next to the ledger.",
                 "mark": ["pg"], "set": {"pen": {"state": "in"}}},
                {"say": "MongoDB fits when the documents are the system and need sharding. Then the main server fails.",
                 "mark": ["rcpt"], "remove": ["pg"]},
            ],
        },
        {   # chapter 6, part 6: three copies, and a rolled-back OK; back to the first scene
            "part": 5,
            "title": "The cut-off primary said OK, and then rolled the write back",
            "chips": ["`w: 1` or `w: \"majority\"`", "mongo3 wins; `pay-81723` goes to a rollback file",
                      "The client of an OK is never told"],
            "callout": ["warn", "Rule", "Keep payments at the write concern w: \"majority\"."],
            "show": ["rcpt", "anna", "ben"],
            "set": {"rcpt": {"lines": ["line", "line", "line", "new"]}},
            "beats": [
                {"say": "Here the picture breaks. A receipt is one paper, and a replica set keeps three copies.",
                 "mark": ["cp2", "cp3"], "add": ["cp2", "cp3"], "move": [["c2", "msg", 0], ["c3", "msg", 0]],
                 "notes": [["top", "mongo1, the primary, takes each write", "sand"]]},
                {"say": "The primary writes each change in its oplog, the notebook, and the copies replay it.",
                 "mark": ["log"], "add": ["log"], "move": [["c2", "msg", 0], ["c3", "msg", 0]]},
                {"say": "Then the network cuts the primary off. Anna writes `pay-81723` with `w: 1`, and gets OK.",
                 "voice": "Then the network cuts the primary off. Anna writes one payment with W one, and gets OK.",
                 "mark": ["anna"], "links": {"c2": "off", "c3": "off"},
                 "move": [[A_R, "req", 0], [A_R, "back", 900, "back"]],
                 "notes": [["top", "w: 1 gives acknowledged: true", "plain"]]},
                {"say": "mongo3 becomes the primary. The OK write ends in a rollback file, and nobody tells Anna.",
                 "voice": "Mongo three becomes the primary. The OK write ends in a rollback file, and nobody tells Anna.",
                 "mark": ["cp3"], "links": {"c2": "off", "c3": "off"},
                 "notes": [["top", "pay-81723 is in a rollback file", "danger"]]},
                {"say": "Next morning, the refund rule still holds. Which write concern does your connection string set?",
                 "mark": ["rcpt"], "links": {"c2": "solid", "c3": "solid"},
                 "notes": [["top", "w: \"majority\" waits for 2 of 3", "mint"]]},
            ],
        },
    ],
}


def _links_follow_things(stage):
    """Hide each link while one of its things is off the stage, and show it in the beat that adds the thing."""
    for st in stage["steps"]:
        on = set(st["show"])
        st.setdefault("links", {})
        for lid, (a, b, *_) in stage["links"].items():
            if not (a in on and b in on):
                st["links"].setdefault(lid, "hide")
        for bt in st["beats"]:
            on |= set(bt.get("add", []))
            on -= set(bt.get("remove", []))
            for lid, (a, b, *_) in stage["links"].items():
                if set(bt.get("add", []) + bt.get("remove", [])) & {a, b}:
                    bt.setdefault("links", {}).setdefault(lid, "solid" if a in on and b in on else "hide")


_links_follow_things(STAGE)
