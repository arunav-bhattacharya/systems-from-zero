"""The stage of lesson repl-04: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/repl-04): Mia, the main database, the copy, the store with the backup and the stored log, and the restored
database at the place of Mia's second computer. The places are those of repl-03, whose stage was checked: one thing in the middle, four around it."""

MM, MC, MS, SR, RM = "mm", "mc", "ms", "sr", "rm"
ALL = ["mia", "copy", "main", "store"]
REST = ["restored", "copy", "main", "store"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the main database in the middle. Mia stands behind it on the left with a laptop, and the copy stands behind it on the right. In front on the right stands the store with the backup and the stored log. In some steps, a restored database stands in front on the left.",
    "legend": [["a question", "req"], ["a change", "write"], ["good rows", "msg"], ["the mistake", "heavy"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"copy": {"wide": [182, -142], "phone": [88, -138]}, "mia": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-100, 166]}, "right": {"wide": [182, 208], "phone": [100, 166]}},
    "things": {
        "mia": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Mia",
                "opts": {"role": "engineer", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "light", "hair": "#5A3A2A", "bun": True, "scale": 1.25}},
        "copy": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "Copy", "tag": "over"},
        "main": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Main database", "tag": "over"},
        "restored": {"kind": "Cylinder", "at": [0, -13], "phone": [0, -8], "name": "Restored"},
        "store": {"kind": "Server", "at": [13, 0], "phone": [8, 0], "name": "Store"},
    },
    "links": {SR: ["store", "restored", {"heads": "end", "prefer": "V"}], MM: ["mia", "main", {"heads": "both"}], MC: ["main", "copy", {"heads": "both"}], MS: ["main", "store", {"heads": "both"}], RM: ["restored", "main", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "The copy deleted them too", "show": ["mia", "copy", "main"],
         "beats": [
             {"say": "Mia wants to delete one bank account. She runs only the first line, and not the one with WHERE.", "mark": ["mia"], "move": [[MM, "heavy", 0]], "notes": [["mid", "0 accounts", "danger"]]},
             {"say": "The main database sends each change to the copy, also this one.", "mark": ["copy"], "move": [[MC, "heavy", 0]], "notes": [["copy", "0 accounts", "danger"]]},
             {"say": "So a copy helps when a computer breaks. It does not help after a mistake.", "mark": ["main", "copy"], "notes": [["copy", "like a mirror", "sand"]]},
         ]},
        {"part": 1, "title": "Build a copy", "show": ["mia", "copy", "main"],
         "beats": [
             {"say": "The copy began as an empty computer. First, it takes all files.", "mark": ["copy"], "move": [[MC, "write", 0], [MC, "write", 250], [MC, "write", 500]], "notes": [["copy", "all files", "sand"]]},
             {"say": "Then it follows the log of the main database, change after change.", "mark": ["main"], "move": [[MC, "write", 0]], "notes": [["mid", "the log", "sand"]]},
             {"say": "A new shop is there after about two milliseconds.", "mark": ["copy"], "move": [[MM, "write", 0], [MC, "write", 700]], "notes": [["copy", "2 ms", "mint"]]},
         ]},
        {"part": 2, "title": "What does saved wait for?", "show": ["mia", "copy", "main"],
         "beats": [
             {"say": "Saved can mean: only in the memory. Then a crash takes payments away.", "mark": ["main"], "notes": [["mid", "in the memory", "danger"]]},
             {"say": "Normally, it means: on the disk of the main database. The copy gets the payment a bit later.", "mark": ["main"], "move": [[MC, "write", 400]], "notes": [["mid", "on the disk", "sand"]]},
             {"say": "It can also wait for the disk of the copy. This is safer, and each payment needs more time.", "mark": ["copy"], "move": [[MC, "write", 0], [MC, "msg", 700, "back"]], "notes": [["copy", "on both disks", "mint"]]},
         ]},
        {"part": 3, "title": "The copy takes over", "show": ["mia", "copy", "main"],
         "beats": [
             {"say": "One night, the main computer dies. Mia makes the copy the new main database.", "mark": ["copy"], "dim": ["main"], "notes": [["copy", "the new main", "mint"]]},
             {"say": "Then the old one starts again, and it takes payments too. Now two databases give out the same number.", "mark": ["main", "copy"], "notes": [["mid", "payment 9034", "danger"], ["copy", "payment 9034", "danger"]]},
             {"say": "So first lock the old one out, and then let the copy take over.", "mark": ["mia"], "dim": ["main"], "notes": [["mid", "locked out", "sand"], ["copy", "takes payments", "mint"]]},
         ]},
        {"part": 4, "title": "The backup and the stored log", "show": ALL,
         "beats": [
             {"say": "Each night at two, all files go to the store. This is the backup.", "mark": ["store"], "move": [[MS, "write", 0]], "notes": [["right", "backup, 02:00", "sand"]]},
             {"say": "After that, each piece of the log goes there too. There it waits, and nobody makes its changes.", "mark": ["store"], "move": [[MS, "write", 0], [MS, "write", 500]], "notes": [["right", "backup and log", "mint"]]},
             {"say": "The log also knows the second of the mistake: fourteen thirty-one, and eight seconds.", "mark": ["mia", "store"], "notes": [["right", "14:31:08", "danger"]]},
         ]},
        {"part": 5, "title": "One second before", "show": REST,
         "beats": [
             {"say": "Beside the main database, Mia starts an empty one. It gets the backup and the log from the store.", "mark": ["restored", "store"], "move": [[SR, "write", 0], [SR, "write", 500]], "notes": [["left", "files and log", "sand"]]},
             {"say": "It stops one second before the mistake. All forty thousand accounts are there.", "mark": ["restored"], "notes": [["left", "40,000 accounts", "mint"]]},
             {"say": "Only the lost rows go back. The payments since the mistake stay.", "mark": ["main"], "move": [[RM, "msg", 0], [MC, "msg", 800]], "notes": [["left", "39,998 rows", "mint"]]},
         ]},
        {"part": 6, "title": "Try your backup", "show": REST,
         "beats": [
             {"say": "One piece of the stored log is missing. The files of the backup still look right.", "mark": ["store"], "notes": [["right", "a hole", "danger"]]},
             {"say": "A full restore finds the hole. It stops there with an error.", "mark": ["restored"], "notes": [["left", "error", "danger"]]},
             {"say": "Then the piece is there again. A program restores the backup each week, counts the rows, and writes down the time.", "mark": ["restored"], "notes": [["left", "40,000, 20 min", "mint"], ["right", "no hole", "mint"]]},
         ]},
        {"part": 7, "title": "Before the next DELETE", "show": ALL,
         "callout": ["insight", "Rule", "The copy is for a broken computer. The backup with the stored log is for a mistake."],
         "beats": [
             {"say": "The daily login of Mia can only read now. The same command gives an error.", "mark": ["mia"], "move": [[MM, "req", 0]], "notes": [["mia", "can only read", "sand"]]},
             {"say": "For a repair, a script counts its rows, and it stops if the number is wrong.", "mark": ["main"], "move": [[MM, "write", 0]], "notes": [["mid", "deleted: 1 row", "mint"]]},
             {"say": "The copy has one account less too. This time, it is right.", "mark": ["copy"], "move": [[MC, "write", 0]], "notes": [["copy", "one less", "mint"]]},
         ]},
    ],
}
