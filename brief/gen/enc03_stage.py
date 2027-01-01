"""The stage of lesson enc-03: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/enc-03): Edith, the old and the new program, the table of customers and Olivia.
The places are those of cache-06, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, VD = "md", "dl", "di", "vd"
ALL = ["edith", "old", "table", "olivia", "new"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the table of customers in the middle. Edith stands behind it on the left with a phone, and the old program stands behind it on the right. In front stands Olivia on the left, and the new program is on the right.",
    "legend": [["a question", "req"], ["a value is written", "write"], ["an answer", "msg"], ["a value is lost", "heavy"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"old": {"wide": [182, -142], "phone": [88, -138]}, "edith": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "edith": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Edith",
                  "opts": {"role": "customer", "shirt": "plum", "face": "right", "hold": "phone", "skin": "light", "hair": "#B9B4AE", "scale": 1.25}},
        "old": {"kind": "Server", "at": [0, 13], "phone": [-1, 8], "name": "Old program", "tag": "over"},
        "table": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Customers", "tag": "over"},
        "olivia": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Olivia",
                   "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "mid", "hair": "#2B2523", "scale": 1.25}},
        "new": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "New program"},
    },
    "links": {MD: ["edith", "table", {"heads": "both"}], DL: ["table", "old", {"heads": "both"}], DI: ["table", "new", {"heads": "both"}], VD: ["olivia", "table", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Who deleted the number?", "show": ALL,
         "beats": [
             {"say": "Edith saves the number of her daughter. The new program writes it into her row.", "mark": ["edith", "new"], "move": [[DI, "write", 0, "back"]], "notes": [["right", "a phone number", "mint"]]},
             {"say": "Then the old program reads the full row. It does not know this field.", "mark": ["old"], "move": [[DL, "msg", 0]], "notes": [["old", "knows two fields", "sand"]]},
             {"say": "It writes back what it knows, and the number is gone.", "mark": ["table"], "move": [[DL, "heavy", 0, "back"]], "notes": [["mid", "no number", "danger"]]},
         ]},
        {"part": 1, "title": "Two programs, one record", "show": ALL,
         "beats": [
             {"say": "A new program does not replace the old one in one moment.", "mark": ["old", "new"], "notes": [["mid", "both write", "sand"]]},
             {"say": "With three old copies of six, one change deletes half of the numbers.", "mark": ["old"], "move": [[DL, "heavy", 0, "back"]], "notes": [["old", "50% gone", "danger"]]},
             {"say": "After five changes, nearly all of them are gone.", "mark": ["table"], "move": [[DL, "heavy", 0, "back"], [DL, "heavy", 300, "back"], [DL, "heavy", 600, "back"]], "notes": [["mid", "97% gone", "danger"]]},
         ]},
        {"part": 2, "title": "Touch only your field", "show": ALL,
         "beats": [
             {"say": "Now the old program sends one command: change only the letters.", "mark": ["old"], "move": [[DL, "write", 0, "back"]], "notes": [["old", "one field", "mint"]]},
             {"say": "The database leaves all other fields as they are.", "mark": ["table"], "notes": [["mid", "the phone stays", "mint"]]},
             {"say": "Two programs can also change two fields at the same moment.", "mark": ["old", "new"], "move": [[DL, "write", 0, "back"], [DI, "write", 0, "back"]], "notes": [["mid", "both stay", "mint"]]},
         ]},
        {"part": 3, "title": "The bridge beside the bridge", "show": ALL,
         "beats": [
             {"say": "Olivia wants a column of its own for the phone.", "mark": ["olivia"], "notes": [["left", "a new place", "sand"]]},
             {"say": "She does not move all numbers in one night, because the old program looks at the old place.", "mark": ["old"], "move": [[DL, "req", 0, "back"]], "notes": [["old", "finds nothing", "danger"]]},
             {"say": "So she puts the new place beside the old one. This takes one millisecond.", "mark": ["table"], "move": [[VD, "write", 0]], "notes": [["mid", "two places", "mint"]]},
         ]},
        {"part": 4, "title": "One millisecond, seven seconds", "show": ALL,
         "beats": [
             {"say": "A report reads the table for eight seconds. So the change must wait.", "mark": ["olivia", "table"], "move": [[VD, "req", 0]], "notes": [["left", "ALTER waits", "danger"]]},
             {"say": "Edith only wants to read. But she stands behind the change, and waits too.", "mark": ["edith"], "move": [[MD, "req", 0]], "notes": [["edith", "waits for 6 s", "danger"]]},
             {"say": "With a limit of two seconds, the change gives up, and Edith goes on.", "mark": ["edith"], "move": [[MD, "msg", 0, "back"]], "notes": [["left", "limit: 2 s", "mint"]]},
         ]},
        {"part": 5, "title": "Write both, fill, and count", "show": ALL,
         "beats": [
             {"say": "The new program writes each number into both places.", "mark": ["new"], "move": [[DI, "write", 0, "back"], [DI, "write", 300, "back"]], "notes": [["right", "writes both", "mint"]]},
             {"say": "When the last old copy is gone, Olivia fills the old rows in parts of five thousand.", "mark": ["olivia"], "move": [[VD, "write", 0], [VD, "write", 500], [VD, "write", 1000]], "notes": [["left", "100 parts", "sand"]]},
             {"say": "Then she counts the rows with two different numbers. It must be zero.", "mark": ["table"], "move": [[VD, "msg", 0, "back"]], "notes": [["left", "0 different", "mint"]]},
         ]},
        {"part": 6, "title": "A switch, and the last step", "show": ALL,
         "callout": ["insight", "Rule", "Change only your own field. Put the new place beside the old one, and take the old one away last."],
         "beats": [
             {"say": "A switch tells the new program to read the new place. Off takes five seconds.", "mark": ["new"], "move": [[DI, "msg", 0]], "notes": [["right", "switch: on", "mint"]]},
             {"say": "When no program uses the old place, Olivia takes it away, and the switch too.", "mark": ["olivia", "old"], "dim": ["old"], "move": [[VD, "write", 0]], "notes": [["old", "not used", "sand"]]},
             {"say": "Edith opens her page, and the number of her daughter is there.", "mark": ["edith"], "dim": ["old"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["edith", "01632 960142", "mint"]]},
         ]},
    ],
}
