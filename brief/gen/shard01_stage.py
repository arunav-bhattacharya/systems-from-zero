"""The stage of lesson shard-01: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/shard-01): the program in the middle, and the four servers around it. In the last step, Alice and one server.
The places are those of repl-03, whose stage was checked: one thing in the middle, four around it."""

L1, L2, L3, L4, AP, PO = "l1", "l2", "l3", "l4", "ap", "po"
ALL = ["s1", "s2", "prog", "s3", "s4"]
four = lambda kind, back=False: [[l, kind, 0, "back"] if back else [l, kind, 0] for l in (L1, L2, L3, L4)]
notes = lambda *v: [[s, t, h] for s, (t, h) in zip(("one", "two", "three", "four"), v) if t]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the program in the middle and four database servers around it. The servers 1 and 2 stand behind it, on the left and on the right. The servers 3 and 4 stand in front of it. In the last step, there are only Alice, the program and one server.",
    "legend": [["a question", "req"], ["a payment", "write"], ["an answer", "msg"], ["too much work", "heavy"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"two": {"wide": [182, -142], "phone": [88, -138]}, "one": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "three": {"wide": [-182, 208], "phone": [-88, 152]}, "four": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "s1": {"kind": "Cylinder", "at": [-13, 0], "phone": [-8, 1], "name": "Server 1", "tag": "over"},
        "alice": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Alice",
                  "opts": {"role": "engineer", "shirt": "plum", "face": "right", "hold": "laptop", "skin": "light", "hair": "#7A4A33", "bun": True, "scale": 1.25}},
        "s2": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "Server 2", "tag": "over"},
        "only": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "One server", "tag": "over"},
        "prog": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Program", "tag": "over"},
        "s3": {"kind": "Cylinder", "at": [0, -13], "phone": [0, -7], "name": "Server 3"},
        "s4": {"kind": "Cylinder", "at": [13, 0], "phone": [7, 0], "name": "Server 4"},
    },
    "links": {L1: ["prog", "s1", {"heads": "both"}], L2: ["prog", "s2", {"heads": "both"}], L3: ["prog", "s3", {"heads": "both"}], L4: ["prog", "s4", {"heads": "both"}],
              AP: ["alice", "prog", {"heads": "both"}], PO: ["prog", "only", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "One server has all the work", "show": ALL,
         "beats": [
             {"say": "Alice split the payments over four servers, three months for each. All four disks are equal.", "mark": ["prog"], "notes": notes(("5 TB", "sand"), ("5 TB", "sand"), ("5 TB", "sand"), ("5 TB", "sand"))},
             {"say": "But all new payments go to server four. The three others do nothing.", "mark": ["s4"], "move": [[L4, "heavy", 0], [L4, "heavy", 250], [L4, "heavy", 500]], "notes": notes(("0 of 100", "sand"), ("0 of 100", "sand"), ("0 of 100", "sand"), ("100 of 100", "danger"))},
         ]},
        {"part": 1, "title": "Cut the rows", "show": ALL,
         "beats": [
             {"say": "Each payment is on one server only. The rows of one server are called a shard.", "mark": ["prog"], "notes": notes(("a shard", "sand"), ("a shard", "sand"), ("a shard", "sand"), ("a shard", "sand"))},
             {"say": "The servers do not know each other. The program chooses the server, from one value of the payment.", "mark": ["prog"], "notes": [["mid", "date to server", "sand"]]},
             {"say": "March goes to server one, and October to server four.", "mark": ["s1", "s4"], "move": [[L1, "write", 0], [L4, "write", 700]], "notes": [["one", "March", "mint"], ["four", "October", "mint"]]},
         ]},
        {"part": 2, "title": "Split by date", "show": ALL,
         "beats": [
             {"say": "All payments of the third of March? The program asks only server one.", "mark": ["s1"], "move": [[L1, "req", 0], [L1, "msg", 800, "back"]], "notes": [["one", "3 March", "mint"]]},
             {"say": "But people pay today. All twelve cards of today go to server four.", "mark": ["s4"], "move": [[L4, "heavy", 0], [L4, "heavy", 300]], "notes": [["four", "12 of 12", "danger"]]},
             {"say": "The test had the payments of a full year, so each server had work. This hid the fault.", "mark": ["prog"], "move": four("write"), "notes": [["mid", "a full year", "sand"]] + notes(("1 quarter", "sand"), ("1 quarter", "sand"), ("1 quarter", "sand"), ("1 quarter", "sand"))},
         ]},
        {"part": 3, "title": "Split by hash", "show": ALL,
         "beats": [
             {"say": "A hash makes a mixed number from the payment number. Divide it by four, and what is left gives the server.", "mark": ["prog"], "notes": [["mid", "hash, then by 4", "sand"]]},
             {"say": "The twelve cards are on all four servers now.", "mark": ["prog"], "move": four("write"), "notes": notes(("4 cards", "mint"), ("2 cards", "mint"), ("3 cards", "mint"), ("3 cards", "mint"))},
             {"say": "But the third of March is on all four too. The program waits for the slowest one.", "mark": ["s3"], "move": four("req"), "notes": [["three", "slow: 211 ms", "danger"]]},
         ]},
        {"part": 4, "title": "Split by shop", "show": ALL,
         "beats": [
             {"say": "Nine of the ten questions name a shop. So the shop chooses the server.", "mark": ["prog"], "notes": [["mid", "shop to server", "sand"]]},
             {"say": "All payments of shop forty-two are on server one. One server answers all nine questions.", "mark": ["s1"], "move": [[L1, "req", 0], [L1, "msg", 800, "back"]], "notes": [["one", "shop 42", "mint"]]},
             {"say": "Only the question of the bank goes to all four, one time each night.", "mark": ["prog"], "move": four("req"), "notes": [["mid", "each night", "sand"]]},
         ]},
        {"part": 5, "title": "One very large shop", "show": ALL,
         "beats": [
             {"say": "Shop forty-two alone makes thirteen of one hundred payments. So server one gets thirty.", "mark": ["s1"], "move": [[L1, "heavy", 0]], "notes": [["one", "30 of 100", "danger"], ["two", "20 of 100", "sand"]]},
             {"say": "Now a list says which shop lives where. Alice fills it, the largest shop first.", "mark": ["prog"], "notes": [["mid", "the list", "sand"]]},
             {"say": "Each server gets one quarter of the work.", "mark": ["prog"], "move": four("write"), "notes": notes(("25", "mint"), ("25", "mint"), ("25", "mint"), ("25", "mint"))},
         ]},
        {"part": 6, "title": "Bring the old payments home", "show": ALL,
         "beats": [
             {"say": "First, the program looks for the invoice at the old place too. Then it saves the payment at the server of its shop.", "mark": ["prog"], "move": [[L4, "req", 0], [L4, "msg", 600, "back"], [L1, "write", 1300]], "notes": [["mid", "look at both", "sand"]]},
             {"say": "Now the queue at server four ends. Then the old payments move, shop after shop.", "mark": ["prog"], "move": [[L4, "write", 0, "back"], [L1, "write", 800]], "notes": [["mid", "old and new", "sand"], ["four", "no queue", "mint"]]},
             {"say": "Count and compare. Delete the old tables only when all is equal.", "mark": ["prog"], "notes": [["mid", "all equal", "mint"]]},
         ]},
        {"part": 7, "title": "When you do not split", "show": ["alice", "prog", "only"],
         "callout": ["insight", "Rule", "Choose the shard key from your questions, and never let it grow with the time."],
         "beats": [
             {"say": "Most apps need only one server. A larger one comes first, because all questions stay easy.", "mark": ["only"], "move": [[PO, "write", 0]], "notes": [["two", "4 processors", "mint"]]},
             {"say": "And before each split, write down your ten questions. Then ask where the rows of today go.", "mark": ["alice"], "move": [[AP, "req", 0]], "notes": [["one", "10 questions", "sand"]]},
         ]},
    ],
}
