"""The stage of lesson txn-07: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are the software of the film (videos/films/txn-07): the customer, the payment service, its log, the two databases.
The film tells the story and the page has the commands, so the stage only shows where each part runs and what moves."""

CS, SW, SP, SL = "cs", "sw", "sp", "sl"

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the payment service in the middle. The customer stands behind it on the left, and the log lies behind it on the right. In front stand the two databases: wallets on the left, and payouts on the right.",
    "legend": [["prepare or commit", "msg"], ["an answer", "back"], ["a payment", "req"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    # each note stands beside its thing: over the log, under the service, under a database
    "slots": {"log": {"wide": [182, -142], "phone": [100, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "cust": {"kind": "Person", "at": [-13, 0], "phone": [-7, 0], "name": "Customer",
                 "opts": {"role": "customer", "shirt": "slate", "face": "right", "hold": "phone", "skin": "light", "hair": "#4a4542", "scale": 1.25}},
        "log": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Log", "opts": {"rows": 2, "fresh": False, "scale": 1.15}},
        "svc": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Payment service", "tag": "over"},
        "max": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Max", "tag": "over",
                "opts": {"role": "engineer", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "tan", "hair": "#241D1B", "scale": 1.4}},
        "w": {"kind": "Cylinder", "at": [0, -13], "phone": [0, -7], "name": "wallets"},
        "c": {"kind": "Cylinder", "at": [13, 0], "phone": [7, 0], "name": "payouts"},
        "q": {"kind": "Conveyor", "at": [13, 0], "phone": [7, 0], "name": "Message queue"},
        "card": {"kind": "Globe", "at": [13, 0], "phone": [7, 0], "name": "Card company"},
    },
    "links": {CS: ["cust", "svc", {"heads": "end"}], SW: ["svc", "w", {"heads": "both"}], SP: ["svc", "c", {"heads": "both"}], SL: ["svc", "log", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "Two commits, one payment", "show": ["log", "svc", "w", "c", "cust"], "links": {SL: "hide"},
         "callout": ["insight", "Rule", "Two commits are two separate decisions."],
         "beats": [
             {"say": "A customer pays 30.00 for lunch, and the payment service must change two databases.",
              "voice": "A customer pays thirty for lunch, and the payment service must change two databases.",
              "mark": ["cust"], "move": [[CS, "req", 200]], "notes": [["mid", "one payment: 30.00", "sand"]]},
             {"say": "`wallets` commits first, so the customer has 70.00 now.", "voice": "The wallets database commits first, so the customer has seventy now.",
              "mark": ["w"], "move": [[SW, "msg", 0]], "notes": [["left", "committed: 70.00", "plain"]]},
             {"say": "Then the connection to `payouts` breaks, and the café gets nothing.", "voice": "Then the connection to payouts breaks, and the coffee shop gets nothing.",
              "mark": ["c"], "links": {SP: "off"}, "notes": [["right", "not saved: 0", "danger"]]},
         ]},
        {"part": 1, "title": "Promise, line, commit", "show": ["log", "svc", "w", "c", "cust"], "links": {SL: "hide"},
         "beats": [
             {"say": "Now the service is the coordinator, and it sends prepare to each database.", "mark": ["svc"],
              "move": [[SW, "msg", 0], [SP, "msg", 300]], "notes": [["mid", "1. prepare", "plain"]]},
             {"say": "Each database locks its row, and it answers yes.", "mark": ["w", "c"],
              "move": [[SW, "back", 0, "back"], [SP, "back", 300, "back"]], "notes": [["left", "yes, row locked", "plain"], ["right", "yes, row locked", "plain"]]},
             {"say": "The coordinator writes one line to its log: `txf-1 COMMIT`.", "voice": "The coordinator writes one line to its log: commit.",
              "mark": ["log"], "links": {SL: "solid"}, "set": {"log": {"rows": 3, "fresh": True}}, "notes": [["log", "2. txf-1 COMMIT", "mint"]]},
             {"say": "Only then does it tell each database to commit, and the café has its 30.00.", "voice": "Only then does it tell each database to commit, and the coffee shop has its thirty.",
              "mark": ["w", "c"], "move": [[SW, "msg", 0], [SP, "msg", 300]], "notes": [["left", "70.00, row free", "mint"], ["right", "30.00, row free", "mint"]]},
         ]},
        {"part": 2, "title": "One no stops it", "show": ["log", "svc", "w", "c", "cust"], "links": {SL: "hide"},
         "beats": [
             {"say": "This time, `payouts` refuses the change and answers no.", "voice": "This time, the payouts database refuses the change and answers no.",
              "mark": ["c"], "move": [[SP, "back", 200, "back"]], "notes": [["left", "yes, row locked", "plain"], ["right", "no", "danger"]]},
             {"say": "The log gets no line, and the service tells `wallets` to roll back.", "voice": "The log gets no line, and the service tells the wallets database to roll back.",
              "mark": ["log"], "move": [[SW, "msg", 900]], "notes": [["log", "no line", "plain"]]},
             {"say": "The customer still has 100.00, and no row is locked.", "voice": "The customer still has one hundred, and no row is locked.",
              "mark": ["w"], "notes": [["left", "100.00, row free", "mint"]]},
         ]},
        {"part": 3, "title": "The commands in PostgreSQL", "show": ["max", "w", "c"], "links": {SL: "hide"},
         "beats": [
             {"say": "Max takes the place of the coordinator, with one console for each database.", "mark": ["max"], "notes": [["mid", "two SQL consoles", "sand"]]},
             {"say": "Phase one is `PREPARE TRANSACTION`, with a name for each part.", "voice": "Phase one is prepare transaction, with a name for each part.",
              "mark": ["w", "c"], "move": [["mw", "msg", 0], ["mc", "msg", 300]], "notes": [["left", "txf-1@wallets", "plain"], ["right", "txf-1@payouts", "plain"]]},
             {"say": "Phase two is `COMMIT PREPARED`, with the same names.", "voice": "Phase two is commit prepared, with the same names.",
              "mark": ["w", "c"], "move": [["mw", "msg", 0], ["mc", "msg", 300]], "notes": [["left", "committed", "mint"], ["right", "committed", "mint"]]},
         ]},
        {"part": 4, "title": "In doubt after a crash", "show": ["log", "svc", "w", "c", "cust"], "set": {"log": {"rows": 3, "fresh": True}}, "links": {SL: "solid"},
         "callout": ["warn", "Rule", "Read the log before you finish an old prepared change."],
         "beats": [
             {"say": "The coordinator writes its line, and then its computer stops.", "mark": ["log"], "notes": [["log", "txf-1 COMMIT", "mint"], ["mid", "the service stops", "danger"]]},
             {"say": "The two databases are in doubt: they wait, and they keep their locks.", "mark": ["w", "c"], "dim": ["svc"], "links": {CS: "hide", SW: "off", SP: "off"},
              "notes": [["left", "in doubt, locked", "danger"], ["right", "in doubt, locked", "danger"]]},
             {"say": "The customer buys a coffee, and this payment waits for the locked row.", "mark": ["cust", "w"], "dim": ["svc"], "links": {CS: "hide", SW: "off", SP: "off"},
              "notes": [["left", "timeout after 10 s", "danger"]]},
             {"say": "The service starts again, reads its log first, and sends commit.", "mark": ["svc", "log"], "links": {SW: "solid", SP: "solid"},
              "move": [[SW, "msg", 1200], [SP, "msg", 1500]], "notes": [["mid", "it reads the log first", "mint"], ["left", "70.00, row free", "mint"], ["right", "30.00, row free", "mint"]]},
         ]},
        {"part": 5, "title": "Where you meet it", "show": ["log", "svc", "w", "q"], "set": {"log": {"rows": 3}}, "links": {SL: "solid", SP: "hide"},
         "beats": [
             {"say": "In a Java service, a library is the coordinator: the transaction manager.", "mark": ["svc"], "notes": [["mid", "transaction manager", "sand"]]},
             {"say": "With the standard XA, one side can be a message queue.", "voice": "With the standard X A, one side can be a message queue.",
              "mark": ["q"], "move": [["sq", "msg", 0], [SW, "msg", 300]], "notes": [["right", "it can prepare too", "plain"]]},
             {"say": "Its log must stand on a disk that stays, also when the service gets a new computer.", "mark": ["log"], "notes": [["log", "a disk that stays", "mint"]]},
         ]},
        {"part": 6, "title": "When to use it", "show": ["log", "svc", "w", "card"], "links": {SL: "hide", SP: "hide"},
         "beats": [
             {"say": "Here one side is the web service of a card company, and it cannot prepare.", "voice": "Now one side is the web service of a card company, and it cannot prepare.",
              "mark": ["card"], "notes": [["right", "no prepare", "danger"]]},
             {"say": "So each step commits alone, and this chain is a saga.", "mark": ["svc"], "move": [[SW, "msg", 0], ["sk", "msg", 900]], "notes": [["left", "step 1: committed", "plain"]]},
             {"say": "If the second step fails, a refund goes back to the wallet.", "mark": ["w"], "move": [["sk", "back", 0, "back"], [SW, "msg", 1300]],
              "notes": [["right", "step 2: failed", "danger"], ["left", "refund: 100.00", "mint"]]},
         ]},
        {"part": 7, "title": "Dos and don’ts", "show": ["log", "max", "w", "c"], "set": {"log": {"rows": 3}}, "links": {SL: "hide"},
         "beats": [
             {"say": "Max asks each database for old prepared changes.", "mark": ["max"], "move": [["mw", "req", 0], ["mc", "req", 300]], "notes": [["mid", "pg_prepared_xacts", "plain"]]},
             {"say": "An empty list is good, but `wallets` has an old one.", "voice": "An empty list is good, but the wallets database has an old one.", "mark": ["w"],
              "notes": [["left", "one old row", "danger"], ["right", "empty", "mint"]]},
             {"say": "So he reads the log before he sends commit or roll back.", "mark": ["log"], "links": {"ml": "solid"}, "move": [["mw", "msg", 1500]], "notes": [["left", "as the log says", "mint"]]},
         ]},
    ],
}
# the links of Max, of the queue and of the card company: each step shows only its own
STAGE["links"].update({"mw": ["max", "w", {"heads": "both"}], "mc": ["max", "c", {"heads": "both"}], "ml": ["max", "log", {"heads": "end"}],
                       "sq": ["svc", "q", {"heads": "both"}], "sk": ["svc", "card", {"heads": "both"}]})
