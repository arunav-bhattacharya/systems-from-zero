"""The stage of lesson txn-02: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/txn-02): the database with the row of the rose in the middle, Oskar and Mila behind it, and in some steps the
workers, or Olivia in front on the right. The places are those of txn-01."""

OD, MD, FD, SD, TD, VD = "od", "md", "fd", "sd", "td", "vd"
TWO = ["oskar", "mila", "rows"]
WORK = ["w1", "w2", "w3", "rows"]
# a number on the two sides and in the middle
n = lambda left=None, mid=None, right=None, front=None: [[s, v[0], v[1]] for s, v in (("left", left), ("mid", mid), ("right", right), ("front", front)) if v]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the database in the middle, which has the row of the rose. Oskar stands behind it on the left with a phone, and Mila stands behind it on the right. In one step, three workers stand around the database in place of them. In the last step, Olivia stands in front on the right with a laptop.",
    "legend": [["a read", "req"], ["a write", "write"], ["an answer", "msg"], ["trouble", "heavy"]],
    "view": {"wide": [-354, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"right": {"wide": [182, -142], "phone": [88, -138]}, "left": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "front": {"wide": [182, 208], "phone": [88, 166]}},
    "things": {
        "oskar": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Oskar",
                  "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "phone", "skin": "light", "hair": "#7A4A33", "scale": 1.25}},
        "mila": {"kind": "Person", "at": [0, 13], "phone": [0, 8], "name": "Mila",
                 "opts": {"role": "person", "shirt": "plum", "face": "left", "hold": "phone", "skin": "mid", "hair": "#3A2A22", "bun": True, "scale": 1.25}},
        "rows": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "w1": {"kind": "Server", "at": [-13, 0], "phone": [-8, 1], "name": "Worker 1", "tag": "over"},
        "w2": {"kind": "Server", "at": [0, 13], "phone": [-1, 8], "name": "Worker 2", "tag": "over"},
        "w3": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "Worker 3"},
        "olivia": {"kind": "Person", "at": [13, 0], "phone": [7, 0], "name": "Olivia",
                   "opts": {"role": "engineer", "shirt": "blue", "face": "left", "hold": "laptop", "skin": "light", "hair": "#4A3326", "scale": 1.25}},
    },
    "links": {OD: ["oskar", "rows", {"heads": "both"}], MD: ["mila", "rows", {"heads": "both"}], FD: ["w1", "rows", {"heads": "both"}], SD: ["w2", "rows", {"heads": "both"}], TD: ["rows", "w3", {"heads": "both"}], VD: ["rows", "olivia", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Ten minus three minus two is eight", "show": TWO,
         "beats": [
             {"say": "Ten roses. The page of Oskar reads ten, and the page of Mila reads ten.", "mark": ["oskar", "mila"], "move": [[OD, "msg", 0, "back"], [MD, "msg", 300, "back"]], "notes": n(("sees 10", "sand"), ("10", "sand"), ("sees 10", "sand"))},
             {"say": "Oskar sells three, and his page writes seven.", "mark": ["oskar"], "move": [[OD, "write", 0]], "notes": n(("10 - 3 = 7", "sand"), ("7", "sand"), ("sees 10", "sand"))},
             {"say": "Mila sells two, and her page writes eight. The three are lost.", "mark": ["mila"], "move": [[MD, "heavy", 0]], "notes": n(("10 - 3 = 7", "sand"), ("8", "danger"), ("10 - 2 = 8", "sand"))},
         ]},
        {"part": 1, "title": "The lock comes too late", "show": TWO,
         "beats": [
             {"say": "Oskar writes seven. The database locks the row until his transaction ends.", "mark": ["rows"], "move": [[OD, "write", 0]], "notes": n(("has the lock", "sand"), ("7", "sand"), ("8 is ready", "sand"))},
             {"say": "Mila waits. But her eight was ready before the wait.", "mark": ["mila"], "notes": n(("has the lock", "sand"), ("7", "sand"), ("8, and waits", "sand"))},
             {"say": "Then the lock is free, and she writes the eight all the same.", "mark": ["rows"], "move": [[MD, "heavy", 0]], "notes": n(("ready", "sand"), ("8", "danger"), ("writes 8", "sand"))},
         ]},
        {"part": 2, "title": "Let the database calculate", "show": TWO,
         "beats": [
             {"say": "Now each page sends only the difference: minus three, and minus two.", "mark": ["oskar", "mila"], "notes": n(("- 3", "sand"), ("10", "sand"), ("- 2", "sand"))},
             {"say": "Mila waits again. Then the database takes the new seven, and calculates: five.", "mark": ["rows"], "move": [[OD, "write", 0], [MD, "write", 900]], "notes": n(("- 3", "sand"), ("7 - 2 = 5", "mint"), ("- 2", "sand"))},
             {"say": "Somebody wants six of the five, and zero rows are changed. So the program must look at the answer.", "mark": ["mila"], "move": [[MD, "msg", 0, "back"]], "notes": n(("5 are left", "sand"), ("5", "sand"), ("UPDATE 0", "sand"))},
         ]},
        {"part": 3, "title": "Lock the row first, or check a version", "show": TWO,
         "beats": [
             {"say": "Does the program need the number first? Then it locks the row before it reads.", "mark": ["oskar"], "move": [[OD, "req", 0]], "notes": n(("FOR UPDATE", "mint"), ("10", "sand"), ("waits", "sand"))},
             {"say": "Is a page open for minutes? Then both pages keep the version of the row, and nobody locks it.", "mark": ["oskar", "mila"], "notes": n(("10, version 1", "sand"), ("10, version 1", "sand"), ("10, version 1", "sand"))},
             {"say": "Oskar saves, and the version goes up. Mila gets zero rows, and she sees both numbers.", "mark": ["mila"], "move": [[OD, "write", 0], [MD, "msg", 900, "back"]], "notes": n(("saved 7", "sand"), ("7, version 2", "sand"), ("was 10, now 7", "mint"))},
         ]},
        {"part": 4, "title": "The database refuses, and which way to take", "show": TWO,
         "beats": [
             {"say": "At Repeatable Read, PostgreSQL refuses the late write. The program of Mila begins again.", "mark": ["mila"], "move": [[MD, "heavy", 0, "back"]], "notes": n(("saved 7", "sand"), ("7", "sand"), ("error 40001", "sand"))},
             {"say": "MySQL has a level with the same name, and it writes the eight with no error.", "mark": ["rows"], "move": [[MD, "heavy", 0]], "notes": n(("saved 7", "sand"), ("8", "danger"), ("writes 8", "sand"))},
             {"say": "For plus and minus, let the database calculate. It lost nothing, and it was the quickest way.", "mark": ["oskar", "mila"], "move": [[OD, "write", 0], [MD, "write", 400]], "notes": n(("- 3", "mint"), ("5", "mint"), ("- 2", "mint"))},
         ]},
        {"part": 5, "title": "Three workers, one list of jobs", "show": WORK,
         "beats": [
             {"say": "With a plain read, all three workers take the same job. So the customer gets three bills.", "mark": ["rows"], "move": [[FD, "heavy", 0, "back"], [SD, "heavy", 200, "back"], [TD, "heavy", 400]], "notes": n(("job 1", "danger"), ("6 jobs", "sand"), ("job 1", "danger"), ("job 1", "danger"))},
             {"say": "With SKIP LOCKED, each worker jumps over the rows that others hold.", "voice": "With skip locked, each worker jumps over the rows that others hold.", "mark": ["w2", "w3"], "move": [[FD, "write", 0, "back"], [SD, "write", 200, "back"], [TD, "write", 400]], "notes": n(("job 1", "mint"), ("6 jobs", "sand"), ("job 2", "mint"), ("job 3", "mint"))},
             {"say": "If worker one dies, its lock is gone, and the next worker takes job one. It can run two times, so it needs a key.", "mark": ["w2"], "move": [[SD, "write", 0, "back"]], "notes": n(("dead", "danger"), ("6 jobs", "sand"), ("job 1, again", "mint"), ("job 3", "sand"))},
         ]},
        {"part": 6, "title": "Each one waits for the other", "show": TWO,
         "beats": [
             {"say": "Oskar holds row seven, the greenhouse, and wants row eight. Mila holds row eight, the market, and wants row seven.", "mark": ["oskar", "mila"], "notes": n(("has 7, wants 8", "danger"), ("a circle", "danger"), ("has 8, wants 7", "danger"))},
             {"say": "After one second, PostgreSQL finds the circle, and ends one of them.", "mark": ["rows"], "move": [[OD, "heavy", 0, "back"]], "notes": n(("error 40P01", "sand"), ("1 second", "sand"), ("goes on", "sand"))},
             {"say": "Better: both take row seven first. Then Mila waits, and holds nothing.", "mark": ["oskar", "mila"], "move": [[OD, "write", 0]], "notes": n(("7, then 8", "mint"), ("no circle", "mint"), ("waits for 7", "mint"))},
         ]},
        {"part": 7, "title": "No cure, no number, and the repair", "show": TWO + ["olivia"],
         "callout": ["insight", "Rule", "Send the difference, and not the result. Then look at how many rows were changed."],
         "beats": [
             {"say": "Ten roses came, and five were sold. So five is right, and Olivia finds the eight.", "mark": ["olivia"], "move": [[VD, "msg", 0]], "notes": n(("sold 3", "sand"), ("8", "danger"), ("sold 2", "sand"), ("10 - 5 = 5", "sand"))},
             {"say": "She does not write five. She writes minus three, because somebody can sell a rose at this moment.", "mark": ["rows"], "move": [[VD, "write", 0, "back"]], "notes": n(("sold 3", "sand"), ("8 - 3 = 5", "mint"), ("sold 2", "sand"), ("- 3", "mint"))},
         ]},
    ],
}
