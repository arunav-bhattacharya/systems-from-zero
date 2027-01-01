"""The stage of lesson txn-01: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/txn-01): the database with the accounts of Ivy in the middle, the report and Ivy behind it, and the photo
(the snapshot) or the bank in front on the right, never both. The places behind are those of repl-04."""

RD, ID, DP, DB = "rd", "id", "dp", "db"
TWO = ["report", "ivy", "main"]
SNAP = ["report", "ivy", "main", "photo"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the database in the middle, which has the two accounts of Ivy. The program of the report stands behind it on the left, and Ivy stands behind it on the right with a phone. In some steps, a photo stands in front on the right: the snapshot. In one step, the program of the bank stands there.",
    "legend": [["a query", "req"], ["a transfer", "write"], ["an answer", "msg"], ["trouble", "heavy"]],
    "view": {"wide": [-354, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"ivy": {"wide": [182, -142], "phone": [88, -138]}, "rep": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "front": {"wide": [182, 208], "phone": [88, 166]}},
    "things": {
        "report": {"kind": "Server", "at": [-13, 0], "phone": [-8, 1], "name": "Report", "tag": "over"},
        "ivy": {"kind": "Person", "at": [0, 13], "phone": [0, 8], "name": "Ivy",
                "opts": {"role": "person", "shirt": "plum", "face": "left", "hold": "phone", "skin": "mid", "hair": "#3A2A22", "bun": True, "scale": 1.25}},
        "main": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "photo": {"kind": "Photo", "at": [13, 0], "phone": [7, 0], "name": "Snapshot"},
        "bank": {"kind": "Vault", "at": [13, 0], "phone": [8, -1], "name": "Bank"},
    },
    "links": {RD: ["report", "main", {"heads": "both"}], ID: ["ivy", "main", {"heads": "both"}], DP: ["main", "photo", {"heads": "end"}], DB: ["main", "bank", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "The sum is wrong only at night", "show": TWO,
         "beats": [
             {"say": "The report reads the main account of Ivy: fifty.", "mark": ["report"], "move": [[RD, "req", 0], [RD, "msg", 700, "back"]], "notes": [["rep", "main: 50", "sand"], ["mid", "50 and 50", "sand"]]},
             {"say": "Then Ivy moves twenty dollars from savings to main.", "mark": ["ivy"], "move": [[ID, "write", 0]], "notes": [["rep", "main: 50", "sand"], ["mid", "70 and 30", "sand"]]},
             {"say": "The report reads the savings: thirty. Its sum is eighty, and nobody took money.", "mark": ["report"], "move": [[RD, "req", 0], [RD, "msg", 700, "back"]], "notes": [["rep", "50 + 30 = 80", "danger"], ["mid", "70 and 30", "sand"]]},
         ]},
        {"part": 1, "title": "Both changes, or none", "show": TWO,
         "beats": [
             {"say": "A transfer is two changes. With no transaction, a crash between them takes twenty dollars away.", "mark": ["main"], "move": [[ID, "heavy", 0]], "notes": [["mid", "50 and 30", "danger"]]},
             {"say": "With BEGIN, the same crash takes nothing away. The database throws the half transfer out.", "voice": "With begin, the same crash takes nothing away. The database throws the half transfer out.", "mark": ["main"], "notes": [["mid", "50 and 50", "mint"]]},
             {"say": "Before COMMIT, nobody else sees a change. After it, all see both.", "voice": "Before commit, nobody else sees a change. After it, all see both.", "mark": ["report"], "move": [[ID, "write", 0], [RD, "req", 900]], "notes": [["mid", "70 and 30", "mint"], ["ivy", "COMMIT", "sand"]]},
         ]},
        {"part": 2, "title": "One snapshot for all queries", "show": SNAP,
         "beats": [
             {"say": "At the normal level, each query has a new snapshot. So the sum is eighty again.", "mark": ["photo"], "move": [[DP, "msg", 0], [DP, "msg", 900]], "notes": [["front", "one for each query", "danger"]]},
             {"say": "At Repeatable Read, the first query makes one snapshot, and all others read from it.", "mark": ["photo"], "move": [[DP, "msg", 0]], "notes": [["front", "50 and 50", "mint"]]},
             {"say": "Ivy can move money all the time. The report still says one hundred.", "mark": ["report"], "move": [[ID, "write", 0], [RD, "msg", 900, "back"]], "notes": [["front", "50 and 50", "mint"], ["rep", "50 + 50 = 100", "mint"]]},
         ]},
        {"part": 3, "title": "Four promises", "show": TWO,
         "beats": [
             {"say": "Atomic means all or nothing. Consistent means that your rules hold, and only the rules that you wrote.", "mark": ["main"], "notes": [["mid", "your rules", "sand"]]},
             {"say": "Isolated means that others do not disturb you. Your level says how far this goes.", "mark": ["report", "ivy"], "notes": [["mid", "your level", "sand"]]},
             {"say": "Durable means that a saved change stays, also after a crash of the database.", "mark": ["main"], "notes": [["mid", "70 and 30", "mint"]]},
         ]},
        {"part": 4, "title": "What each level lets through", "show": TWO,
         "beats": [
             {"say": "Two payments of forty dollars come at the same moment. Each one reads one hundred and says: allowed.", "mark": ["ivy"], "move": [[ID, "write", 0], [ID, "write", 350]], "notes": [["ivy", "40 and 40", "sand"], ["mid", "50 and 50", "sand"]]},
             {"say": "At Repeatable Read, both are saved. Only twenty dollars stay, and the rule says fifty.", "mark": ["main"], "notes": [["mid", "10 and 10", "danger"]]},
             {"say": "At Serializable, the database refuses one of them. So the rule holds.", "voice": "At serialyzable, the database refuses one of them. So the rule holds.", "mark": ["main"], "move": [[ID, "heavy", 0, "back"]], "notes": [["mid", "10 and 50", "mint"], ["ivy", "error 40001", "sand"]]},
         ]},
        {"part": 5, "title": "Refused, so try again", "show": ["report", "ivy", "main", "bank"],
         "beats": [
             {"say": "A refused payment begins again. If the bank is called inside it, the bank pays two times.", "mark": ["bank"], "move": [[DB, "heavy", 0], [DB, "heavy", 600]], "notes": [["front", "sent 40", "danger"]]},
             {"say": "So the payment saves an order, in the same transaction. The call comes after it.", "mark": ["main"], "move": [[ID, "write", 0], [DB, "write", 900]], "notes": [["mid", "order 7001", "sand"], ["front", "sent 20", "mint"]]},
             {"say": "If the answer gets lost, the next call has the same number. The bank knows it.", "mark": ["bank"], "move": [[DB, "write", 0], [DB, "msg", 800, "back"]], "notes": [["mid", "order 7001", "sand"], ["front", "sent 20", "mint"]]},
         ]},
        {"part": 6, "title": "When the normal level is enough", "show": SNAP,
         "beats": [
             {"say": "One query for the sum is right at each level, because it has one snapshot.", "mark": ["report"], "move": [[RD, "req", 0], [RD, "msg", 800, "back"]], "notes": [["rep", "one query", "mint"]]},
             {"say": "Many queries that must fit together need Repeatable Read.", "mark": ["photo"], "move": [[DP, "msg", 0]], "notes": [["front", "one snapshot", "mint"]]},
             {"say": "A rule over more than one account needs Serializable, and a loop around the payment.", "voice": "A rule over more than one account needs serialyzable, and a loop around the payment.", "mark": ["ivy"], "move": [[ID, "write", 0]], "notes": [["ivy", "five tries", "sand"]]},
         ]},
        {"part": 7, "title": "The old nights", "show": TWO,
         "callout": ["insight", "Rule", "Changes that belong together need one transaction. Queries that belong together need one snapshot."],
         "beats": [
             {"say": "Each transfer wrote two bookings that make zero, and each balance is the sum of its bookings. So no money was lost.", "mark": ["main"], "notes": [["mid", "-20 + 20 = 0", "mint"]]},
             {"say": "The first fifty dollars of each account are a booking too. So all bookings before two o’clock give the right sum of each old night.", "mark": ["report"], "move": [[RD, "req", 0], [RD, "msg", 800, "back"]], "notes": [["rep", "100,000", "mint"]]},
         ]},
    ],
}
