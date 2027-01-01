"""The stage of lesson repl-03: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/repl-03): Ivo with his phone, the program of the page, the main database, copy A, and in front on the
left Rosa or copy B. The way of the log from the main database to a copy has no line, because it would leave the picture. The places are those of enc-03, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, VD, BV, WF = "md", "dl", "di", "vd", "bv", "wf"
ROSA = ["ivo", "main", "page", "rosa", "a"]
WIFE = ["wife", "main", "page", "b", "a"]
TWO = ["main2", "main", "page", "b", "a"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the program of the page in the middle. Ivo stands behind it on the left with a phone, and the main database stands behind it on the right. In front stands copy A on the right. On the left in front stands Rosa, and in some steps copy B. In one step, the wife of Ivo stands at his place, and in another one a second main database.",
    "legend": [["a question", "req"], ["a payment", "write"], ["an answer", "msg"], ["an old answer", "heavy"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"main": {"wide": [182, -142], "phone": [88, -138]}, "ivo": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "ivo": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Ivo",
                "opts": {"role": "customer", "shirt": "blue", "face": "right", "hold": "phone", "skin": "light", "hair": "#4A3A30", "scale": 1.25}},
        "wife": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Ivo's wife",
                 "opts": {"role": "customer", "shirt": "green", "face": "right", "hold": "phone", "skin": "mid", "hair": "#2B2523", "bun": True, "scale": 1.25}},
        "main2": {"kind": "Cylinder", "at": [-13, 0], "phone": [-8, 0], "name": "Second main", "tag": "over"},
        "main": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "Main database", "tag": "over"},
        "page": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Page", "tag": "over"},
        "rosa": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Rosa",
                 "opts": {"role": "engineer", "shirt": "plum", "face": "right", "hold": "laptop", "skin": "mid", "hair": "#2B2523", "scale": 1.25}},
        "b": {"kind": "Cylinder", "at": [0, -13], "phone": [0, -7], "name": "Copy B"},
        "a": {"kind": "Cylinder", "at": [13, 0], "phone": [7, 0], "name": "Copy A"},
    },
    "links": {MD: ["ivo", "page", {"heads": "both"}], DL: ["page", "main", {"heads": "both"}], DI: ["page", "a", {"heads": "both"}], VD: ["rosa", "page", {"heads": "both"}],
              BV: ["b", "page", {"heads": "both"}], WF: ["wife", "page", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Paid, and the page says zero", "show": ROSA,
         "beats": [
             {"say": "Ivo pays fifty dollars. The payment goes into the log of the main database, at position forty-one.", "mark": ["ivo", "main"], "move": [[MD, "write", 0], [DL, "write", 700]], "notes": [["main", "position 41", "mint"]]},
             {"say": "Then he opens his page, and it asks copy A. This copy is only at thirty-eight.", "mark": ["a"], "move": [[MD, "req", 0], [DI, "req", 700]], "notes": [["right", "at 38", "sand"]]},
             {"say": "So the page says zero, and Ivo pays again.", "mark": ["ivo"], "move": [[DI, "heavy", 0, "back"], [MD, "heavy", 700, "back"]], "notes": [["ivo", "0 dollars", "danger"]]},
         ]},
        {"part": 1, "title": "Three seconds behind, on purpose", "show": ROSA,
         "beats": [
             {"say": "Rosa tells copy A to make each change three seconds later.", "mark": ["rosa", "a"], "notes": [["right", "waits 3 s", "sand"]]},
             {"say": "One second after a payment, the balance there is still zero.", "mark": ["a"], "move": [[DI, "heavy", 0, "back"]], "notes": [["right", "0 dollars", "danger"]]},
             {"say": "The position of the copy is smaller than the one of the main database. This is how you see it.", "mark": ["main", "a"], "notes": [["main", "41", "mint"], ["right", "38", "danger"]]},
         ]},
        {"part": 2, "title": "Why a copy falls behind", "show": ROSA,
         "beats": [
             {"say": "In a quiet time, a payment is on the copy after some milliseconds.", "mark": ["a"], "notes": [["right", "6 ms", "mint"]]},
             {"say": "Behind one very large change, it waited for two seconds in the slowest test.", "mark": ["main"], "notes": [["right", "2 s", "danger"]]},
             {"say": "Behind a long report on the copy, it can wait for half a minute.", "mark": ["a"], "notes": [["right", "30 s", "danger"]]},
         ]},
        {"part": 3, "title": "Three simple ideas, and their price", "show": ROSA,
         "beats": [
             {"say": "All pages can ask the main database. Then it has little time for payments.", "mark": ["main"], "move": [[DL, "req", 0], [DL, "req", 250], [DL, "req", 500]], "notes": [["main", "few payments", "danger"]]},
             {"say": "For one minute only? A copy can be behind for longer.", "mark": ["a"], "move": [[DI, "heavy", 0, "back"]], "notes": [["right", "still 0 dollars", "danger"]]},
             {"say": "The payment can wait for the copy. But then each payment is as slow as the copy.", "mark": ["ivo"], "notes": [["ivo", "waits", "danger"]]},
         ]},
        {"part": 4, "title": "The position goes with you", "show": ROSA,
         "beats": [
             {"say": "With the word paid, the phone gets the position forty-one. This is the token.", "mark": ["ivo"], "move": [[DL, "msg", 0, "back"], [MD, "msg", 700, "back"]], "notes": [["ivo", "token: 41", "mint"]]},
             {"say": "The next page brings the token. Copy A is at thirty-eight, so the program waits.", "mark": ["page"], "move": [[MD, "req", 0], [DI, "req", 700]], "notes": [["mid", "up to 200 ms", "sand"]]},
             {"say": "At forty-one, copy A answers: fifty dollars. If it takes too long, the main database answers.", "mark": ["a"], "move": [[DI, "msg", 0, "back"], [MD, "msg", 700, "back"]], "notes": [["right", "at 41", "mint"]]},
         ]},
        {"part": 5, "title": "Never go back", "show": WIFE,
         "beats": [
             {"say": "The wife of Ivo paid nothing, so she has no token. Copy A is at forty-one, and copy B at thirty-eight.", "mark": ["wife"], "notes": [["right", "at 41", "mint"], ["left", "at 38", "sand"]]},
             {"say": "One look goes to copy A, and the next one to copy B. The money comes and goes.", "mark": ["b"], "move": [[DI, "msg", 0, "back"], [BV, "heavy", 900]], "notes": [["left", "0 dollars", "danger"]]},
             {"say": "So each answer brings its position too. Below this token, no copy may answer.", "mark": ["a"], "dim": ["b"], "move": [[DI, "msg", 0, "back"], [WF, "msg", 700, "back"]], "notes": [["right", "50 dollars", "mint"], ["left", "may not answer", "sand"]]},
         ]},
        {"part": 6, "title": "A refund with no payment", "show": TWO,
         "beats": [
             {"say": "Now Cityline has two main databases. Copy A has the payments of one, and copy B the refunds of the other.", "mark": ["main", "main2"], "notes": [["right", "payments", "sand"], ["left", "refunds", "sand"]]},
             {"say": "Copy A is three seconds behind. So the page shows a refund, and no payment.", "mark": ["page"], "move": [[BV, "msg", 0], [DI, "heavy", 0, "back"]], "notes": [["mid", "only a refund", "danger"]]},
             {"say": "With both in one log, each copy shows the payment first.", "mark": ["main", "a"], "dim": ["b", "main2"], "notes": [["right", "51, then 52", "mint"], ["mid", "payment first", "mint"]]},
         ]},
        {"part": 7, "title": "Repair the harm", "show": ROSA,
         "callout": ["insight", "Rule", "Read your own change only from a copy that is at your position or later."],
         "beats": [
             {"say": "Rosa searches for two equal payments in two minutes. She finds Ivo, and one more card.", "mark": ["rosa", "main"], "move": [[VD, "req", 0], [DL, "req", 700]], "notes": [["left", "2 cards", "sand"]]},
             {"say": "Cityline asks both people, and gives the money back to Ivo.", "mark": ["main"], "move": [[DL, "write", 0]], "notes": [["main", "refund: 50", "mint"]]},
             {"say": "Some weeks later, his card is empty, and he pays again. Now his page shows fifty dollars.", "mark": ["ivo"], "move": [[MD, "req", 0], [MD, "msg", 800, "back"]], "notes": [["ivo", "50 dollars", "mint"]]},
         ]},
    ],
}
