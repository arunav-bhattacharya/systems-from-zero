"""The stage of lesson sql-09: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/sql-09): the card company, two workers, the database, and its table.
The places are those of sql-08, whose stage was checked: one thing in the middle and one on each side."""

AD, BD, DT, MD = "ad", "bd", "dt", "md"
ALL = ["a", "table", "db", "max", "b"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a database in the middle. Worker A stands behind it on the left, and the table of the messages lies behind it on the right. In front stands Max on the left, and worker B on the right.",
    "legend": [["a question", "req"], ["an answer", "back"], ["a write", "msg"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"table": {"wide": [182, -142], "phone": [88, -114]}, "a": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "a": {"kind": "Server", "at": [-13, 0], "phone": [-7, 0], "name": "Worker A"},
        "table": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Messages", "opts": {"rows": 0, "fresh": False, "scale": 1.15}},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "max": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Max",
                "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#4A3526", "scale": 1.25}},
        "b": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "Worker B"},
    },
    "links": {AD: ["a", "db", {"heads": "both"}], DT: ["db", "table", {"heads": "both"}], BD: ["db", "b", {"heads": "both"}], MD: ["max", "db", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "One coffee, two payments", "show": ALL,
         "beats": [
             {"say": "One message comes two times, and two workers take it.", "mark": ["a", "b"], "notes": [["a", "message 77", "sand"], ["right", "message 77", "sand"]]},
             {"say": "Both look first, and both see nothing.", "mark": ["db"], "move": [[AD, "req", 0], [BD, "req", 200, "back"]], "notes": [["mid", "0 rows, 0 rows", "sand"]]},
             {"say": "So the table gets two rows for one coffee.", "mark": ["table"], "set": {"table": {"rows": 2}}, "move": [[AD, "msg", 0], [BD, "msg", 200, "back"]], "notes": [["table", "two rows", "danger"]]},
         ]},
        {"part": 1, "title": "A message as a document", "show": ALL,
         "beats": [
             {"say": "Max stores each message as a document, in one column.", "mark": ["max", "table"], "set": {"table": {"rows": 6}}, "move": [[MD, "msg", 0]], "notes": [["table", "jsonb", "sand"]]},
             {"say": "An arrow opens it, and takes one value out as text.", "mark": ["max"], "set": {"table": {"rows": 6}}, "notes": [["left", "-> and ->>", "sand"]]},
             {"say": "With a GIN index, the database opens only the documents that fit.", "voice": "With an index for documents, the database opens only the documents that fit.", "mark": ["db"], "set": {"table": {"rows": 6}}, "move": [[DT, "back", 0, "back"]], "notes": [["mid", "500 of 1,000,000", "mint"]]},
         ]},
        {"part": 2, "title": "Look, then write", "show": ALL,
         "beats": [
             {"say": "Worker A looks, and it sees zero rows.", "mark": ["a"], "move": [[AD, "req", 0], [AD, "back", 600, "back"]], "notes": [["a", "0 rows", "sand"]]},
             {"say": "Before it writes, worker B looks, and it sees zero rows too.", "mark": ["b"], "move": [[BD, "req", 0, "back"], [BD, "back", 600]], "notes": [["right", "0 rows", "sand"]]},
             {"say": "This is the gap. Now both write.", "mark": ["table"], "set": {"table": {"rows": 2}}, "move": [[AD, "msg", 0], [BD, "msg", 300, "back"]], "notes": [["table", "two rows", "danger"]]},
         ]},
        {"part": 3, "title": "Insert, or do nothing", "show": ALL,
         "callout": ["insight", "Rule", "Let a unique rule decide, in one step."],
         "beats": [
             {"say": "Now the number of a message is unique in the table.", "mark": ["table"], "notes": [["table", "uid is unique", "mint"]]},
             {"say": "Worker A writes. Worker B writes too, and it waits.", "mark": ["a", "b"], "move": [[AD, "msg", 0], [BD, "msg", 300, "back"]], "notes": [["a", "1 row", "mint"], ["right", "waits", "sand"]]},
             {"say": "Then worker B gets zero rows, and no error.", "mark": ["b"], "set": {"table": {"rows": 1}}, "move": [[BD, "back", 0]], "notes": [["right", "0 rows", "mint"], ["table", "one row", "mint"]]},
         ]},
        {"part": 4, "title": "Only forward", "show": ALL,
         "beats": [
             {"say": "Sometimes, the second message has news: the payment is paid.", "mark": ["b"], "set": {"table": {"rows": 1}}, "move": [[BD, "msg", 0, "back"]], "notes": [["right", "77, paid", "sand"]]},
             {"say": "The database changes the row that is there.", "mark": ["table"], "set": {"table": {"rows": 1}}, "move": [[DT, "msg", 0]], "notes": [["table", "open, then paid", "mint"]]},
             {"say": "A late message cannot turn it back, because of a condition.", "mark": ["a"], "set": {"table": {"rows": 1}}, "move": [[AD, "msg", 0], [AD, "back", 600, "back"]], "notes": [["a", "0 rows", "mint"]]},
         ]},
        {"part": 5, "title": "One job, three changes", "show": ALL,
         "callout": ["warn", "Rule", "MERGE is for one job that works alone."],
         "beats": [
             {"say": "Each night, one job makes a table right.", "mark": ["max"], "move": [[MD, "req", 0]], "notes": [["left", "MERGE", "sand"]]},
             {"say": "It updates, inserts and deletes in one statement.", "mark": ["table"], "set": {"table": {"rows": 3}}, "move": [[DT, "msg", 0], [DT, "msg", 300], [DT, "msg", 600]], "notes": [["table", "3 changes", "mint"]]},
             {"say": "For messages at the same moment, it can fail. Use ON CONFLICT there.", "voice": "For messages at the same moment, it can fail. Use on conflict there.", "mark": ["a", "b"], "notes": [["right", "duplicate key", "danger"]]},
         ]},
    ],
}
