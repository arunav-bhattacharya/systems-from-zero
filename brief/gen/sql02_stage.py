"""The stage of lesson sql-02: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your card company. Each night a partner bank sends a sheet of payments, and Mia keeps
   it as it comes, with each detail on each row (payments_export).
2. The people: Mia, who keeps the sheets (the schema and the database), and the writers who change them: a repair
   script, a person in psql, a second service.
3. The stake: the sheet says two things at once. Payment 17 says Farid Hadad, payment 18 says Farid Haddad, and
   nobody can say which is true.
4. The search: one fact from near: what decides what? The chain from the payment to the category description.
5. The first fix that fails: a copy kept on purpose (the stored balance) and a plain check against it. The check
   compares with NULL and misses account 112.
6. The turn: each fact gets one row with a key, and the rules go into the table, where the server checks each write:
   CHECK with NOT NULL, a foreign key, and the temporal key that refuses an overlap.
7. The return: the next night the file loads again, and each fact sits on one row. In your code: which rule lives only
   in the app?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, a shared sheet
of orders where each detail is typed on each row, fixed by a second sheet with one row for each thing and its key. A
sheet is a LineSheet (a table and its rows, as in the lessons on transactions), the ledger is a Ledger (a file that
only grows), the stored balance is a Tally, and a rule at the door is a Gate. The stamp on a LineSheet refuses an
overlap, its meaning in the course. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The fee sheet, Mia and the gate are on the centre line.
The two sheets are a mirror pair at the back with links to Mia along v = 0 and u = 0. The category sheet
is empty until Mia cuts the chain. The ledger and the stored balance
are a mirror pair in front, with links to Mia along u = 0 and v = 0.
"""

MO, MC, ML, MB = "mo", "mc", "ml", "mb"     # Mia and the order sheet, the category sheet, the ledger, the balance

ROWS = ["line", "line", "line", "line", "line", "line"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. Mia stands behind a counter in the middle. An order sheet stands on a board at the "
           "back left, and a category sheet at the back right. A fee sheet stands at the back in the middle. A ledger "
           "lies on the front left, and a paper tally with the stored balance stands on the front right. A gate "
           "with a barrier stands at the front.",
    "legend": [["a row that Mia writes", "write"], ["a row that Mia reads", "back"], ["a read of many rows", "heavy"]],
    "view": {"wide": [-350, -258, 700, 472], "phone": [-170, -215, 340, 480]},
    "slots": {
        "top": {"wide": [0, -236], "phone": [0, 247]},
        "left": {"wide": [-215, -150], "phone": [0, 185]},
        "right": {"wide": [215, -150], "phone": [0, 216]},
    },
    "things": {
        "fees": {"kind": "LineSheet", "at": [-13, 13], "phone": [-11, 11], "name": "Fee sheet", "tag": "over",
                 "opts": {"title": "fees", "lines": ["line", "line", "free"]}},
        "mia": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Mia",
                "opts": {"sign": "office", "skin": "deep", "hair": "#1f1a17", "shirt": "orange", "bun": True}},
        "orders": {"kind": "LineSheet", "at": [-14, 0], "phone": [-8, 0], "name": "Order sheet", "tag": "over",
                   "opts": {"title": "orders", "lines": ROWS}},
        "cats": {"kind": "LineSheet", "at": [0, 14], "phone": [0, 8], "name": "Category sheet", "tag": "over",
                 "opts": {"title": "mcc", "lines": ["line", "line", "line", "line"]}},
        "ledger": {"kind": "Ledger", "at": [0, -10], "phone": [0, -8], "name": "Ledger rows",
                   "opts": {"rows": 7, "fresh": False}},
        "bal": {"kind": "Tally", "at": [10, 0], "phone": [8, 0], "name": "Stored balance",
                "opts": {"total": "", "marks": 5}},
        "gate": {"kind": "Gate", "at": [9, -9], "phone": [8, -8], "name": "Rule at the door",
                 "opts": {"state": "closed"}},
    },
    "links": {
        MO: ["mia", "orders", {"heads": "both"}],
        MC: ["mia", "cats", {"heads": "both"}],
        ML: ["mia", "ledger", {"heads": "both"}],
        MB: ["mia", "bal", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: repeated facts drift apart (the stake)
            "part": 0,
            "title": "Category 5732 sits on 4 rows, and the copies already disagree",
            "chips": ["`payments_export`: each detail on each row", "Payment 18 spells the category another way",
                      "The table says two things at once"],
            "show": ["mia", "orders", "cats", "ledger", "bal"],
            "set": {"cats": {"lines": ["free", "free", "free", "free"]}},
            "beats": [
                {"say": "Each night, a partner bank sends a sheet of payments, and Mia keeps it as it comes.",
                 "mark": ["orders"], "move": [[MO, "write", 0]],
                 "notes": [["top", "payments_export: 10 rows, 10 columns", "plain"]]},
                {"say": "Category 5732 is on 4 rows, and payment 18 spells its name another way.",
                 "voice": "Category five seven three two is on four rows, and payment eighteen spells its name another way.",
                 "mark": ["orders"],
                 "set": {"orders": {"lines": ["line", "line", "line", ["clash", True], "line", "line"]}},
                 "notes": [["left", "Electronic stores, not Electronics", "danger"]]},
                {"say": "Payment 17 says Farid Hadad, and payment 18 says Farid Haddad. The sheet cannot say which is true.",
                 "voice": "Payment seventeen says Farid Hadad, and payment eighteen says Farid Haddad. The sheet cannot "
                          "say which is true.",
                 "mark": ["orders"],
                 "set": {"orders": {"lines": ["line", "line", ["clash", True], "clash", "line", "line"]}},
                 "notes": [["left", "Farid Hadad or Farid Haddad?", "danger"]]},
                {"say": "Delete payment 21, and the sheet forgets that Quick Bite is a restaurant.",
                 "voice": "Delete payment twenty-one, and the sheet forgets that Quick Bite is a restaurant.",
                 "mark": ["orders"],
                 "set": {"orders": {"lines": ["line", "line", "clash", "clash", "line", ["torn", True]]}},
                 "notes": [["left", "the only Quick Bite row is gone", "danger"]]},
                {"say": "In the code, these are the anomalies of a repeated fact. So where does each fact belong?",
                 "mark": ["mia"],
                 "notes": [["top", "update, insert and delete anomalies", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: functional dependencies show where to cut
            "part": 1,
            "title": "Mia cuts the chain, and each fact gets one row with a key",
            "chips": ["`mcc → mcc_description`", "A primary key refuses a second row for 5732",
                      "Each read now needs a join"],
            "show": ["mia", "orders", "cats", "ledger", "bal"],
            "set": {"orders": {"lines": ["line", "line", "clash", "clash", "line", "line"]},
                    "cats": {"lines": ["free", "free", "free", "free"]}},
            "beats": [
                {"say": "Mia writes rules of one form: X decides Y. One shop has one category.",
                 "mark": ["mia"],
                 "notes": [["top", "a functional dependency: X → Y", "sand"]]},
                {"say": "Payment decides shop, shop decides category, and category decides its description. "
                        "The description hangs at the end of a chain.",
                 "mark": ["orders"],
                 "notes": [["left", "payment_id → merchant → mcc → text", "plain"]]},
                {"say": "So Mia moves each category to a sheet of its own, with the code as its key.",
                 "mark": ["cats"], "move": [[MC, "write", 0]],
                 "set": {"orders": {"lines": ROWS}, "cats": {"lines": ["new", "new", "new", "new"]}},
                 "notes": [["right", "mcc_codes: 7 rows, one for each code", "mint"]]},
                {"say": "Now the key refuses a second row for 5732. In the code, that is Boyce-Codd normal form.",
                 "voice": "Now the key refuses a second row for five seven three two. In the code, that is Boyce-Codd "
                          "normal form.",
                 "mark": ["cats"], "move": [[MC, "write", 0]],
                 "notes": [["right", "duplicate key: Key (mcc)=(5732)", "mint"]]},
                {"say": "The price is a join on each read. Then finance wants a balance on each card tap.",
                 "mark": ["ledger"]},
            ],
        },
        {   # chapter 3, part 3: a copy kept on purpose, and measured
            "part": 2,
            "title": "The sum reads 750,000 rows, so Mia keeps one balance on purpose",
            "chips": ["`accounts.balance_minor`, a stored copy", "The copy answers about 1,800 times faster",
                      "Each ledger row now needs two writes"],
            "show": ["mia", "orders", "cats", "ledger", "bal"],
            "beats": [
                {"say": "A balance is the sum of its ledger rows, and account 42 has 46.",
                 "voice": "A balance is the sum of its ledger rows, and account forty-two has forty-six.",
                 "mark": ["ledger"],
                 "notes": [["left", "account 42: 46 ledger rows", "plain"]]},
                {"say": "With no index, that sum takes 43.2 to 45.2 ms. An index cuts it to 0.329 ms at most.",
                 "voice": "With no index, that sum takes about forty-five milliseconds. An index cuts it to a third of "
                          "a millisecond at most.",
                 "mark": ["ledger"], "move": [[ML, "back", 0, "back"]],
                 "notes": [["left", "no index: 43.2 to 45.2 ms", "danger"], ["right", "index: 0.037 to 0.329 ms", "mint"]]},
                {"say": "The clearing account has 750,000 rows. With an index, its sum takes 28.2 to 42.1 ms.",
                 "voice": "The clearing account has seven hundred fifty thousand rows. With an index, its sum "
                          "takes twenty-eight to forty-two milliseconds.",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 12}}, "move": [[ML, "heavy", 0, "back"]],
                 "notes": [["left", "750,000 rows: 28.2 to 42.1 ms", "danger"]]},
                {"say": "The stored balance answers in 0.127 ms at most. A copy kept on purpose is denormalization.",
                 "voice": "The stored balance answers in about a tenth of a millisecond. A copy kept on purpose is "
                          "denormalization.",
                 "mark": ["bal"], "move": [[MB, "back", 0, "back"]],
                 "notes": [["right", "stored: 0.011 to 0.127 ms", "mint"]]},
                {"say": "In the code, write the row and the balance in one transaction. What if a writer forgets?",
                 "mark": ["ledger", "bal"], "move": [[ML, "write", 0], [MB, "write", 300]],
                 "notes": [["top", "two writes in one transaction", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: a copy needs a check that handles NULL (the first fix fails)
            "part": 3,
            "title": "One writer skips the balance, and the plain check misses 112",
            "chips": ["`balance_minor <> ledger`", "Accounts 103 and 900 drift by 1000 cents",
                      "`700 <> NULL` is never reported"],
            "show": ["mia", "orders", "cats", "ledger", "bal"],
            "set": {"ledger": {"rows": 7}, "bal": {"total": "9086"}},
            "beats": [
                {"say": "A deposit moves from account 900 to 103, and the writer skips the balances.",
                 "voice": "A deposit moves from account nine hundred to one hundred three, and the writer skips the "
                          "balances.",
                 "mark": ["ledger"], "set": {"ledger": {"rows": 8}}, "move": [[ML, "write", 0]],
                 "notes": [["left", "ledger of 103: 10086", "plain"], ["right", "balance of 103: 9086", "danger"]]},
                {"say": "Mia sums the ledger: a reconciliation. Accounts 103 and 900 are off by 1000 cents.",
                 "voice": "Mia sums the ledger: a reconciliation. Accounts one hundred three and nine hundred "
                          "are off by one thousand cents.",
                 "mark": ["ledger", "bal"], "move": [[ML, "back", 0, "back"], [MB, "back", 300, "back"]],
                 "notes": [["top", "103 and 900: off by 1000 cents", "mint"]]},
                {"say": "Account 112 has no ledger rows, so its sum is NULL. Picture a balance of 700 there.",
                 "voice": "Account one hundred twelve has no ledger rows, so its sum is null. Picture a balance of "
                          "seven hundred there.",
                 "mark": ["bal"], "set": {"bal": {"total": "700"}},
                 "notes": [["left", "account 112: sum is NULL", "plain"], ["right", "balance of 112: 700", "plain"]]},
                {"say": "The check compares 700 with NULL, gets unknown, and stays quiet.",
                 "voice": "The check compares seven hundred with null, gets unknown, and stays quiet.",
                 "mark": ["mia"],
                 "notes": [["top", "700 <> NULL: unknown, no report", "danger"]]},
                {"say": "`coalesce` makes the empty sum 0, so 112 shows up. Why not refuse bad writes at the door?",
                 "voice": "Coalesce makes the empty sum zero, so account one hundred twelve shows up. Why not refuse bad "
                          "writes at the door?",
                 "mark": ["bal"],
                 "notes": [["top", "coalesce(sum(...), 0): 700 <> 0", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: constraints are checked on each write
            "part": 4,
            "title": "CHECK refuses only false, so a NULL fee walks in",
            "chips": ["`CHECK (fee_bps BETWEEN 0 AND 1000)`", "2000 is refused, and NULL is stored",
                      "A NULL passes each CHECK"],
            "callout": ["warn", "Rule", "CHECK refuses only false. Put `NOT NULL` next to it."],
            "show": ["mia", "orders", "cats", "ledger", "bal", "gate"],
            "set": {"bal": {"total": ""}},
            "beats": [
                {"say": "Scripts, people in psql and other services write here, and none of them runs the app.",
                 "voice": "Scripts, people in P S Q L and other services write here, and none of them runs the app.",
                 "mark": ["orders", "cats"], "move": [[MO, "write", 0], [MC, "write", 500]]},
                {"say": "Mia puts a rule at the door: a fee from 0 to 1000. The door refuses 2000.",
                 "voice": "Mia puts a rule at the door: a fee from zero to one thousand. The door refuses two thousand.",
                 "mark": ["gate"],
                 "notes": [["top", "fee_bps 2000: refused by the CHECK", "mint"]]},
                {"say": "A NULL fee walks through. The test gives unknown, and CHECK refuses only false.",
                 "voice": "A null fee walks through. The test gives unknown, and the check refuses only false.",
                 "mark": ["gate"], "set": {"gate": {"state": "open"}},
                 "notes": [["top", "fee_bps NULL: stored", "danger"]]},
                {"say": "Mia adds `NOT NULL` next to it. A foreign key also stops the delete of merchant 6.",
                 "voice": "Mia adds not null next to it. A foreign key also stops the delete of merchant six.",
                 "mark": ["gate"], "set": {"gate": {"state": "closed"}},
                 "notes": [["top", "account 306 still points to merchant 6", "mint"]]},
                {"say": "In the code, that is a constraint. One rule needs two rows: fee periods must not overlap.",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 6, part 6: ranges that must not overlap; back to the first scene
            "part": 5,
            "title": "UNIQUE stores two June fees, and the temporal key refuses one",
            "chips": ["`PRIMARY KEY (merchant_id, valid_during WITHOUT OVERLAPS)`", "The overlap fails with `23P01`",
                      "UNIQUE lets two periods overlap"],
            "show": ["mia", "orders", "cats", "ledger", "bal", "gate", "fees"],
            "beats": [
                {"say": "Fees change over time, and each payment needs exactly one fee at its instant.",
                 "mark": ["fees"],
                 "notes": [["top", "merchant 1: 290, then 250", "plain"]]},
                {"say": "Mia keys the fee sheet on shop and start date. It takes January to July and June to "
                        "September for merchant 6.",
                 "voice": "Mia keys the fee sheet on shop and start date. It takes January to July and June to "
                          "September for merchant six.",
                 "mark": ["fees"], "set": {"fees": {"lines": ["line", "line", "new"]}},
                 "notes": [["top", "UNIQUE (merchant_id, valid_from)", "plain"]]},
                {"say": "A payment on 15 June finds 2 fees, because UNIQUE sees two different start dates.",
                 "voice": "A payment on the fifteenth of June finds two fees, because the unique key sees two different "
                          "start dates.",
                 "mark": ["fees"], "set": {"fees": {"lines": ["line", ["clash", True], "clash"]}},
                 "notes": [["top", "15 June: 2 fees", "danger"]]},
                {"say": "The temporal key of PostgreSQL 18 refuses the overlap, with error 23P01.",
                 "voice": "The temporal key of Postgres eighteen refuses the overlap, with an exclusion error.",
                 "mark": ["fees"], "set": {"fees": {"lines": ["line", "line", ["torn", True]], "stamp": True}},
                 "notes": [["top", "23P01: merchant_fee_schedules_pkey", "mint"]]},
                {"say": "Next night, the file loads again, and each fact sits on one row. Which rule lives only in your app?",
                 "mark": ["orders"], "move": [[MO, "write", 0]],
                 "notes": [["top", "which rule lives only in your app?", "mint"]]},
            ],
        },
    ],
}
