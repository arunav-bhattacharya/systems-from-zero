"""The stage of lesson store-01: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your café at closing time. Each card payment goes on the next line of the notebook by the till, in pen,
   and the card reader shows Approved.
2. The people: Anna, the owner, who writes the notebook, and Ben, a customer who pays by card.
3. The stake: the reader shows Approved for Ben, the lights go out, and the next morning his line is not in the
   notebook.
4. The search: one payment, from near: `write` puts the bytes in RAM, and only `force` waits for the drive.
5. The first fix: force each line. It is safe, and it costs about 4 ms a line, 200 to 250 payments a second. Later
   plain fixes fail too: a read from the top, a line written over in place, no cut after a torn line, live lines moved
   inside the same notebook.
6. The turn: one force for a group, append with an index at the back (the keydir), cut the torn tail at restart, and
   copy the newest line of each key into a new notebook that one rename swaps in.
7. The return: the next evening the lights go out again, and each approved payment is in the notebook. In your code:
   is there a force between your write and your OK?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the café notebook of found-01 (the
notebook is the log, the index at the back is the keydir), with the half line after the lights go out (the torn tail)
and a new notebook (the merge), as the note brief/retrofit/store-01.md names it. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line at the back. The till
is on the left (link along u = -4) and the index on the right (link along v = 4). Ben, in front of the till, and
the index are a mirror pair; the stopwatch takes the place of the index in the first step, where the index is not shown.
The new notebook is behind on the left (v = 4). Anna stands in the
middle, and the lamp is on the centre line at the front.
"""

TB, BI, BN = "tb", "bi", "bn"     # till to notebook, notebook to index, notebook to the new notebook

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric café counter. An open notebook lies at the back in the middle, and Anna stands in front of it. "
           "A till stands on the left with Ben, a customer, in front of it. An index card stands on the right, with a "
           "stopwatch behind it. A floor lamp stands at the front, and a second, new notebook lies at the back on the left.",
    "legend": [["a payment that is written", "req"], ["an OK or an answer", "back"], ["a read of each line", "heavy"]],
    "view": {"wide": [-350, -186, 700, 372], "phone": [-170, -236, 340, 386]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -218]},
        "left": {"wide": [-215, 160], "phone": [0, 104]},
        "right": {"wide": [215, -112], "phone": [0, 132]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-4, 4], "phone": [-7, 7], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 7, "fresh": False}},
        "anna": {"kind": "Person", "at": [0, 0], "phone": [-3, 3], "name": "Anna",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "till": {"kind": "Till", "at": [-4, -7], "phone": [-7, -1], "name": "Till"},
        "ben": {"kind": "Person", "at": [-4, -11], "phone": [-3, -5], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "index": {"kind": "NoteCard", "at": [11, 4], "phone": [1, 7], "name": "Index",
                  "opts": {"title": "index", "rows": ["auth:1 92", "auth:2 59", ""]}},
        "watch": {"kind": "Stopwatch", "at": [11, 4], "phone": [5, 3], "name": "Force time",
                  "opts": {"value": .3}},
        "lamp": {"kind": "FloorLamp", "at": [6, -6], "phone": [1, -1], "name": "Lights", "opts": {"on": True}},
        "fresh": {"kind": "Ledger", "at": [-11, 4], "phone": [-14, 7], "name": "New notebook", "tag": "over",
                  "opts": {"rows": 0, "fresh": False}},
    },
    "links": {
        TB: ["till", "book", {"heads": "both"}],
        BI: ["book", "index", {"heads": "both"}],
        BN: ["book", "fresh", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: Approved, then the power cut; force, and group commit
            "part": 0,
            "title": "Approved, then the lights go out",
            "chips": ["`write`, then `force`, then the OK", "1,000 forces took 4,075 to 5,237 ms",
                      "An OK before `force` can lose the payment"],
            "callout": ["warn", "Rule", "Call force before you reply OK."],
            "show": ["book", "anna", "till", "ben", "lamp", "watch"],
            "links": {BI: "hide", BN: "hide"},
            "beats": [
                {"say": "Ben pays by card at closing time, and Anna writes the payment on the next line.",
                 "mark": ["ben"], "move": [[TB, "req", 0], [TB, "back", 900, "back"]],
                 "notes": [["top", "one payment: the next line of the notebook", "sand"]]},
                {"say": "The reader shows Approved, and then the lights go out. Next morning, Ben's line is not there.",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}},
                 "notes": [["top", "Approved, and the line is gone", "danger"]]},
                {"say": "In the code, `write` puts the bytes in the page cache, in RAM. Only `force` waits for the drive.",
                 "voice": "In the code, write puts the bytes in the page cache, in memory. Only force waits for the drive.",
                 "mark": ["book"]},
                {"say": "So Anna forces each line before the OK. That costs about 4 ms a line.",
                 "voice": "So Anna forces each line before the OK. That costs about four milliseconds a line.",
                 "mark": ["watch"], "set": {"watch": {"value": .9}},
                 "notes": [["right", "a force after each line: about 4 ms", "danger"]]},
                {"say": "One force for a batch of 50 lines makes 20 forces, not 1,000. How does Anna find a line again?",
                 "voice": "One force for a batch of fifty lines makes twenty forces, not one thousand. How does Anna find a line again?",
                 "mark": ["watch"], "set": {"watch": {"value": .1}},
                 "notes": [["right", "group commit: 81 to 113 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: append, and the index at the back is the keydir
            "part": 1,
            "title": "Each change on a new line, and an index",
            "chips": ["A `put` appends; the keydir maps the key", "`auth:1` points at byte 92",
                      "The keydir is in RAM, so a restart loses it"],
            "show": ["book", "anna", "till", "ben", "lamp", "index"],
            "links": {BN: "hide"},
            "beats": [
                {"say": "Support asks about one payment. A read from the top reads 40 MB each time.",
                 "voice": "Support asks about one payment. A read from the top reads forty megabytes each time.",
                 "mark": ["book"], "move": [[TB, "heavy", 0]],
                 "notes": [["top", "a read from the top: 40 MB each time", "danger"]]},
                {"say": "Anna cannot write over the old line either. `CAPTURED` has 8 bytes, and `PENDING` has only 7.",
                 "voice": "Anna cannot write over the old line either. Captured has eight bytes, and pending has only seven.",
                 "mark": ["anna"]},
                {"say": "So each change goes on a new line, and the index at the back points at the newest one.",
                 "mark": ["index"], "move": [[BI, "req", 0, "back"], [BI, "back", 900]],
                 "notes": [["right", "the index: the newest line of each key", "sand"]]},
                {"say": "In the code, the index is the keydir. The old line at byte 0 is dead.",
                 "voice": "In the code, the index is the keydir. The old line at byte zero is dead.",
                 "mark": ["index"],
                 "notes": [["top", "one lookup in RAM, one read of the drive", "mint"]]},
                {"say": "But the keydir lives in RAM. What is left of it when the lights go out?",
                 "mark": ["lamp"]},
            ],
        },
        {   # chapter 3, part 3: the torn tail, three checks, the cut
            "part": 2,
            "title": "A torn last line, cut off at restart",
            "chips": ["Three checks: header, sizes, CRC-32C", "Truncate at the first bad record",
                      "No truncate, and the next put is lost"],
            "show": ["book", "anna", "till", "ben", "lamp", "index"],
            "links": {BN: "hide"},
            "beats": [
                {"say": "The lights go out while Anna writes. Half a line stays at the end of the notebook.",
                 "mark": ["book"], "set": {"lamp": {"on": False}, "book": {"rows": 8, "fresh": True}, "index": {"rows": ["", "", ""]}},
                 "notes": [["top", "a torn tail: half of the last line", "danger"]]},
                {"say": "At restart, she reads each line from the top. In the code, the scan checks the header, the sizes and the checksum.",
                 "mark": ["book"], "set": {"lamp": {"on": True}, "index": {"rows": ["auth:1 92", "auth:2 59", ""]}},
                 "move": [[BI, "heavy", 0]],
                 "notes": [["right", "the keydir is built again from the file", "plain"]]},
                {"say": "At the first failed check, she cuts the notebook, or the next line lands after the garbage.",
                 "mark": ["book"], "set": {"book": {"rows": 7, "fresh": False}},
                 "notes": [["top", "cut at the end of the last good line", "mint"]]},
                {"say": "Is the torn line a loss? No: the reader got no OK, so it sends the payment again.",
                 "mark": ["till"], "move": [[TB, "req", 0]]},
                {"say": "Each Approved payment survives. But each update leaves one more dead line.",
                 "mark": ["book"], "set": {"book": {"rows": 12, "fresh": False}}},
            ],
        },
        {   # chapter 4, part 4: the merge into a new notebook; back to the first evening
            "part": 3,
            "title": "A new notebook with one line per key",
            "chips": ["Write `data.log.merge`, force it, rename it", "35,920 bytes become 370",
                      "A hash map has no order, so a range reads each key"],
            "callout": ["insight", "Rule", "Change nothing in the old file until the new file is complete."],
            "show": ["book", "anna", "till", "ben", "lamp", "index", "fresh"],
            "set": {"book": {"rows": 12, "fresh": False}},
            "beats": [
                {"say": "Ten balances change 100 times each: 35,920 bytes, and only 370 are live.",
                 "voice": "Ten balances change one hundred times each: thirty-five thousand nine hundred twenty bytes, and only three hundred seventy are live.",
                 "mark": ["book"],
                 "notes": [["top", "35,920 bytes for 370 live: about 97", "danger"]]},
                {"say": "Anna does not move live lines in place: a power cut in the middle destroys them.",
                 "mark": ["anna"]},
                {"say": "She copies the newest line of each card into a new notebook, and forces it.",
                 "mark": ["fresh"], "set": {"fresh": {"rows": 3, "fresh": True}}, "move": [[BN, "heavy", 0]],
                 "notes": [["left", "one line for each live key", "mint"]]},
                {"say": "In the code, a rename with `ATOMIC_MOVE` swaps the files. A crash leaves the old file or the new one.",
                 "voice": "In the code, an atomic rename swaps the files. A crash leaves the old file or the new one.",
                 "mark": ["fresh"]},
                {"say": "Next evening, the lights go out again, and no Approved payment is lost. Do you force before your OK?",
                 "mark": ["lamp"], "set": {"lamp": {"on": False}},
                 "notes": [["top", "is there a force before your OK?", "mint"]]},
            ],
        },
    ],
}
