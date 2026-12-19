"""The stage of lesson txn-07: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cafe app at the morning rush. A customer pays 30.00 for a coffee from wallet w-17.
2. The people: Omar runs the payment (the coordinator). Nina keeps the wallets and Ben keeps the cafe balances, at
   two separate desks (the two databases).
3. The stake: the wallet drops to 7000 cents, the cafe still shows 0, and nobody gets an error.
4. The search: one payment, from near: two commits, and a dropped line between them.
5. The first fix: commit one desk, then the other, and refund if the second fails. The refund can fail too.
6. The turn: each desk promises first and keeps its row on hold. Then one line in Omar's notebook decides, and only
   then does Omar tell the desks. The limit: if Omar faints after the votes, the desks wait with their rows locked.
7. The return: the next morning the cafe total is correct. In your code: where does your coordinator keep its
   notebook, and does it survive a new container?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the lesson's own payment, told as an
office from daily life. Omar's notebook is the decision log, the same "notebook on disk" picture that the course uses
for the write-ahead log. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook and Omar are on the centre line, the two
desks are a mirror pair with links along u = -4 and v = 4, the two balances stand behind the desks, and the hourglass
is on the centre line at the front. The next customer comes in on v = -7, in front of Nina's desk.
"""

O_N, O_B, C_N = "on", "ob", "cn"     # Omar to Nina, Omar to Ben, the next customer to Nina

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Omar stands at the back in front of an open notebook. Two desks face him as a "
           "mirror pair: Nina keeps the wallets on the left, and Ben keeps the cafe balances on the right. A paper "
           "tally with a balance stands behind each desk. An hourglass stands at the front.",
    "legend": [["a call: prepare or commit", "msg"], ["a yes vote", "back"], ["a payment that waits", "req"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -72], "phone": [0, 98]},
        "right": {"wide": [218, -72], "phone": [0, 129]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-7, 7], "phone": [-10, 10], "name": "Omar's notebook", "tag": "over",
                 "opts": {"rows": 3, "fresh": False}},
        "omar": {"kind": "Person", "at": [-4, 4], "phone": [-7, 7], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "nina": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-7, -1], "name": "Nina, wallets",
                 "opts": {"sign": "wallets", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "ben": {"kind": "ServiceDesk", "at": [7, 4], "phone": [1, 7], "name": "Ben, payouts",
                "opts": {"sign": "payouts", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "tw": {"kind": "Tally", "at": [-6, -11], "phone": None, "name": "w-17", "opts": {"total": "10000", "marks": 5}},
        "tc": {"kind": "Tally", "at": [11, 6], "phone": None, "name": "m-cafe", "opts": {"total": "0", "marks": 0}},
        "glass": {"kind": "Hourglass", "at": [7, -7], "phone": None},
        "cust": {"kind": "Person", "at": [2, -7], "phone": [1, -1], "name": "Next customer",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#a0703c"}},
    },
    "links": {
        O_N: ["omar", "nina", {"heads": "both"}],
        O_B: ["omar", "ben", {"heads": "both"}],
        C_N: ["cust", "nina", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: two commits, and the money is gone
            "part": 0,
            "title": "The debit commits, the credit is lost, and 30.00 is gone",
            "chips": ["Two commits, one on each database", "`w-17` reads 7000, `m-cafe` reads 0",
                      "Neither database reports an error"],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "links": {C_N: "hide"},
            "beats": [
                {"say": "At the morning rush, a customer of your cafe app pays 30.00 for a coffee from wallet `w-17`.",
                 "voice": "At the morning rush, a customer of your cafe app pays thirty for a coffee from wallet W seventeen.",
                 "mark": ["tw"],
                 "notes": [["top", "one payment: 30.00 from w-17 to the cafe", "sand"]]},
                {"say": "Omar runs the payment, and Nina and Ben keep the two balances. In the code, each desk is one database.",
                 "mark": ["nina", "ben"],
                 "notes": [["left", "Nina: the wallets database", "sand"], ["right", "Ben: the payouts database", "sand"]]},
                {"say": "Nina commits the debit, and the wallet drops from 10000 to 7000 cents.",
                 "voice": "Nina commits the debit, and the wallet drops from ten thousand to seven thousand cents.",
                 "mark": ["nina"], "set": {"tw": {"total": "7000"}},
                 "move": [[O_N, "msg", 0], [O_N, "back", 1600, "back"]],
                 "notes": [["left", "debit committed: 7000", "plain"]]},
                {"say": "Then the line to Ben drops before Ben commits the credit. The cafe still shows 0.",
                 "voice": "Then the line to Ben drops before Ben commits the credit. The cafe still shows zero.",
                 "mark": ["ben"], "move": [[O_B, "msg", 0]],
                 "notes": [["right", "credit rolled back: 0", "danger"]]},
                {"say": "The customer paid, the cafe got nothing, and no error came. A refund can fail too.",
                 "mark": ["tc"],
                 "notes": [["top", "paid 30.00, and the cafe got 0", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: everyone promises first, then one line decides
            "part": 1,
            "title": "Each desk votes yes, then one notebook line commits the payment",
            "chips": ["Prepare, then commit", "Two yes votes, then `txf-1 COMMIT`", "The line must be on disk first"],
            "callout": ["insight", "Rule", "No desk commits until each desk promises, and one line on disk decides."],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "set": {"tw": {"total": "10000"}, "tc": {"total": "0"}},
            "links": {C_N: "hide"},
            "beats": [
                {"say": "So Omar changes the rule. First, he asks each desk to prepare its change.",
                 "mark": ["omar"], "move": [[O_N, "msg", 0], [O_B, "msg", 300]],
                 "notes": [["top", "phase 1: prepare", "plain"]]},
                {"say": "Nina and Ben write the change to disk and keep the row on hold. Then each desk says yes.",
                 "mark": ["nina", "ben"], "move": [[O_N, "back", 0, "back"], [O_B, "back", 400, "back"]],
                 "notes": [["left", "yes, w-17 on hold", "plain"], ["right", "yes, m-cafe on hold", "plain"]]},
                {"say": "Then Omar writes one line in his notebook: `txf-1 COMMIT`. That line is the commit point.",
                 "voice": "Then Omar writes one line in his notebook: T X F one, commit. That line is the commit point.",
                 "mark": ["book"], "set": {"book": {"rows": 4, "fresh": True}},
                 "notes": [["top", "txf-1 COMMIT: the commit point", "mint"]]},
                {"say": "Only then does Omar tell each desk to commit, and the cafe gets its 30.00.",
                 "voice": "Only then does Omar tell each desk to commit, and the cafe gets its thirty.",
                 "mark": ["tc"], "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}},
                 "move": [[O_N, "msg", 0], [O_B, "msg", 300]],
                 "notes": [["top", "phase 2: commit", "mint"]]},
                {"say": "In the code, this is two-phase commit, and the notebook is the decision log. So how does a desk keep its promise?",
                 "mark": ["book"],
                 "notes": [["top", "the notebook is the decision log", "sand"]]},
            ],
        },
        {   # chapter 3, part 3: how PostgreSQL keeps the promise
            "part": 2,
            "title": "A prepared change belongs to no session and keeps its hold",
            "chips": ["`PREPARE TRANSACTION 'txf-1@wallets'`", "The change waits on disk, with its locks",
                      "Only `COMMIT PREPARED` finishes it"],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "set": {"tw": {"total": "10000"}, "tc": {"total": "0"}},
            "links": {C_N: "hide"},
            "beats": [
                {"say": "In PostgreSQL, the yes of Nina is `PREPARE TRANSACTION`, with the id `txf-1@wallets`.",
                 "voice": "In Postgres, the yes of Nina is prepare transaction, with the id T X F one at wallets.",
                 "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1500, "back"]],
                 "notes": [["left", "PREPARE TRANSACTION", "plain"]]},
                {"say": "After that, the change belongs to no session. It stays on disk, and the row `w-17` stays locked.",
                 "voice": "After that, the change belongs to no session. It stays on disk, and the row W seventeen stays locked.",
                 "mark": ["tw"],
                 "notes": [["left", "no session owns it", "plain"], ["left", "w-17 stays locked", "danger"]]},
                {"say": "The view `pg_prepared_xacts` lists the change. A later session finishes it with `COMMIT PREPARED` or `ROLLBACK PREPARED`.",
                 "voice": "A system view lists the change. A later session finishes it with commit prepared, or with rollback prepared.",
                 "mark": ["nina"],
                 "notes": [["top", "pg_prepared_xacts lists it", "plain"]]},
                {"say": "That session can be a new one, after a restart of the server. The promise is on disk.",
                 "mark": ["nina", "ben"],
                 "notes": [["top", "the promise survives a restart", "mint"]]},
                {"say": "So a desk can wait as long as it must. Then Omar faints after the votes.",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 4, part 4: the coordinator crash, and recovery from the notebook
            "part": 3,
            "title": "Omar faints after the votes, and each desk waits in doubt",
            "chips": ["The coordinator crashes after prepare", "Rows stay locked, also after a restart",
                      "A second payment fails with 55P03"],
            "callout": ["warn", "Rule", "Read the decision log before you finish an in-doubt id by hand."],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "set": {"tw": {"total": "10000"}, "tc": {"total": "0"}},
            "beats": [
                {"say": "Both desks vote yes, and then Omar faints. Now Nina and Ben are in doubt.",
                 "mark": ["nina", "ben"], "dim": ["omar"],
                 "notes": [["top", "in doubt: yes, and then no answer", "danger"]]},
                {"say": "Nina cannot commit: Ben can have said no. She cannot roll back: the notebook can say COMMIT.",
                 "voice": "Nina cannot commit: Ben can have said no. She cannot roll back: the notebook can say commit.",
                 "mark": ["book"], "dim": ["omar"]},
                {"say": "A second customer pays from `w-17`. After 300 ms, it fails with 55P03.",
                 "voice": "A second customer pays from W seventeen. After three hundred milliseconds, the database refuses it: lock not available.",
                 "mark": ["cust"], "dim": ["omar"], "add": ["cust", "glass"], "links": {C_N: "solid"},
                 "move": [[C_N, "req", 0]],
                 "notes": [["left", "lock not available", "danger"]]},
                {"say": "Omar comes back and reads his notebook first. It says COMMIT, so he tells each desk to commit.",
                 "voice": "Omar comes back and reads his notebook first. It says commit, so he tells each desk to commit.",
                 "mark": ["book"], "remove": ["glass"], "set": {"tw": {"total": "7000"}, "tc": {"total": "3000"}},
                 "move": [[O_N, "msg", 0], [O_B, "msg", 300]],
                 "notes": [["top", "recovery reads the log first", "mint"]]},
                {"say": "In the code, recovery commits the ids in the log and rolls back the rest. Do all desks speak one language?",
                 "mark": ["omar"], "remove": ["cust"], "links": {C_N: "hide"}},
            ],
        },
        {   # chapter 5, part 5: XA, one script for different products
            "part": 4,
            "title": "Desks of different products follow one script: XA",
            "chips": ["`XAResource`: prepare, commit, recover", "The driver sends `PREPARE TRANSACTION`",
                      "A lost log needs a person to decide"],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "set": {"tw": {"total": "10000"}, "tc": {"total": "0"}},
            "links": {C_N: "hide"},
            "beats": [
                {"say": "Often the second desk is a different product, such as a message broker.",
                 "mark": ["ben"],
                 "notes": [["right", "a different product", "plain"]]},
                {"say": "The shared script is XA. In Java, each desk gives Omar an `XAResource` with prepare, commit, rollback and recover.",
                 "voice": "The shared script is X A. In Java, each desk gives Omar one resource object, with prepare, commit, rollback and recover.",
                 "mark": ["nina", "ben"], "move": [[O_N, "msg", 0], [O_B, "msg", 300]],
                 "notes": [["top", "XA: one script for each product", "plain"]]},
                {"say": "The PostgreSQL driver turns prepare into `PREPARE TRANSACTION`.",
                 "voice": "The Postgres driver turns prepare into prepare transaction.",
                 "mark": ["nina"]},
                {"say": "But the notebook of Omar sits on the local disk of his container. A new container starts with an empty notebook.",
                 "mark": ["book"], "set": {"book": {"rows": 0}},
                 "notes": [["top", "an empty log: a person must decide", "danger"]]},
                {"say": "Then a person must decide each in-doubt id. Can the desks finish a payment with no Omar?",
                 "mark": ["nina", "ben"]},
            ],
        },
        {   # chapter 6, part 6: the decision in the data, or a saga; back to the first scene
            "part": 5,
            "title": "Put the decision in the data, or split the payment into steps",
            "chips": ["A primary lock, or a saga of local steps", "No wait for a dead coordinator",
                      "A saga gives up isolation"],
            "show": ["book", "omar", "nina", "ben", "tw", "tc"],
            "set": {"tw": {"total": "10000"}, "tc": {"total": "0"}, "book": {"rows": 4, "fresh": False}},
            "links": {C_N: "hide"},
            "beats": [
                {"say": "One way puts the decision in the data. Percolator makes one lock the primary, and the commit replaces it.",
                 "mark": ["tw"],
                 "notes": [["left", "the primary lock holds the decision", "plain"]]},
                {"say": "A desk that finds a lock reads the primary and finishes it. The cleanup can take tens of seconds.",
                 "mark": ["ben"], "dim": ["omar"]},
                {"say": "The other way is a saga: debit, credit, done, and each step commits alone. A refund undoes a failed credit.",
                 "voice": "The other way is a saga: debit, credit, done, and each step commits on its own. A refund undoes a failed credit.",
                 "mark": ["nina", "ben"], "set": {"tw": {"total": "7000"}},
                 "move": [[O_N, "msg", 0], [O_B, "msg", 1800]],
                 "notes": [["top", "a saga: three local steps", "plain"]]},
                {"say": "The price is isolation: between the steps, readers see the debit without the credit.",
                 "mark": ["tw", "tc"],
                 "notes": [["top", "between steps: debit, no credit", "danger"]]},
                {"say": "The next morning, the cafe total is correct. Where does the coordinator in your code keep its notebook?",
                 "mark": ["book"], "set": {"tc": {"total": "3000"}},
                 "notes": [["top", "where does your decision log live?", "mint"]]},
            ],
        },
    ],
}
