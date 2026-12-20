"""The stage of lesson store-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your car park at the station. Each level has the same size, and in the code the table `ledger` is one
   file of 8 KB pages.
2. The people: Mia, who runs the car park, and Leo, a driver with the ticket "level 0, line 4".
3. The stake: Leo must find his car with that ticket, also after the staff move cars. In the code, an index keeps the
   address `(0,4)` of a row, so the item number must not change while the row stays on its page.
4. The search: one level, from near: where the cars stand, and how a driver finds one.
5. The first fix: cars back to back with no board. A search walks past cars 1 to 3, and a car that moves leaves the
   ticket pointing into the middle of another car.
6. The turn: a board at the entrance (the slot array) grows from the front, and the cars park from the back. Two cars
   leave (a DELETE marks them), VACUUM moves the other cars closer and corrects the board, and line 4 stays line 4.
7. The return: Leo comes back, and his ticket still finds the car. In your code: rows are in no order, so which index
   points at them?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): one level of a car park with a numbered
board at the entrance, as the note brief/retrofit/store-02.md names it (the level is the page, the board is the slot
array, a car is a row, the ticket is the ctid). Each line of the board shows the colour of its car. A yard next to the level takes what
does not fit (TOAST). Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The level lies on the centre line, long along U, with its
board at the far end (back left) and its bays at the near end. Leo stands past the bays (v = 0, link to the level) and
Mia stands in front on the left (u = 0), a mirror pair. The level is drawn 1.8 times the normal size. The TOAST yard comes in at the back on the right, across from the board.
"""

LV = "lv"     # Leo to the level

B4 = ["1 blue", "2 red", "3 green", "4 orange"]       # line n shows the colour of car n
B4V = ["1 blue", "!2", "!3", "4 orange"]              # after VACUUM: lines 2 and 3 are free, car 4 has moved
B4N = ["1 blue", "2 plum", "!3", "4 orange"]          # the next new row takes line 2
CARS = ["blue", "red", "green", "orange"]             # the far bay first
CARSV = ["blue", "orange", "", ""]
CARSN = ["blue", "orange", "plum", ""]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric car park level, long from back left to front right. A dark board with four numbered lines stands "
           "at the entrance end, and four bays with cars are at the other end. Leo, a driver, stands past the bays, and "
           "Mia, who runs the car park, stands in front on the left. Later a second yard appears at the back.",
    "legend": [["a driver looks for a car", "req"], ["the car is found", "back"]],
    "view": {"wide": [-350, -186, 700, 372], "phone": [-170, -236, 340, 410]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -218]},
        "left": {"wide": [-205, 150], "phone": [0, 124]},
        "right": {"wide": [205, 150], "phone": [0, 152]},
    },
    "things": {
        "level": {"kind": "ParkLevel", "at": [0, 0], "phone": [0, 0], "name": "Level 0",
                  "opts": {"board": B4, "cars": CARS}},
        "leo": {"kind": "Person", "at": [9, 0], "phone": [7, 0], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "mia": {"kind": "Person", "at": [0, -9], "phone": [0, -7], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#a0703c", "bun": True}},
        "yard": {"kind": "ParkYard", "at": [-2, 9], "phone": [-5, 8], "name": "TOAST yard", "tag": "over",
                 "opts": {"cars": ["", "", "", ""]}},
    },
    "links": {
        LV: ["leo", "level", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a level of one size; the ticket is the address; the stake
            "part": 0,
            "title": "Every level has one size: 8 KB pages",
            "chips": ["One file of 8 KB pages for `ledger`", "1,000 rows fill 7 pages; row 158 is `(1,1)`",
                      "An index keeps `(0,4)`, so line 4 must stay"],
            "show": ["level", "leo", "mia"],
            "beats": [
                {"say": "Each level of your car park has one size. In the code, a table is a file of 8 KB pages.",
                 "voice": "Each level of your car park has one size. In the code, a table is a file of eight kilobyte pages.",
                 "mark": ["level"],
                 "notes": [["top", "a level: one page of 8,192 bytes", "sand"]]},
                {"say": "1,000 rows fill 7 pages, with 157 rows on a full page.",
                 "voice": "One thousand rows fill seven pages, with one hundred fifty-seven rows on a full page.",
                 "mark": ["level"],
                 "notes": [["top", "page n starts at byte n × 8192", "plain"]]},
                {"say": "Leo parks, and his ticket says: level 0, line 4. In the code, that is the ctid `(0,4)`.",
                 "voice": "Leo parks, and his ticket says: level zero, line four. In the code, that is the C T I D, zero, four.",
                 "mark": ["leo"], "move": [[LV, "req", 0]],
                 "notes": [["right", "the ticket: (page, item) = (0,4)", "sand"]]},
                {"say": "An index keeps that address, so line 4 must stay line 4.",
                 "voice": "An index keeps that address, so line four must stay line four.",
                 "mark": ["leo"],
                 "notes": [["top", "the item number must not change", "danger"]]},
                {"say": "A new car takes any level with room. How does a level keep its line numbers?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 2, part 2: the slotted page
            "part": 1,
            "title": "A board at the front, cars at the back",
            "chips": ["Line pointers from the front, rows from the back", "`lower` 652, `upper` 656: 4 bytes free",
                      "A moved row with no slot breaks each index"],
            "callout": ["insight", "Rule", "The slot number of a row stays the same while the row lives."],
            "show": ["level", "leo", "mia"],
            "beats": [
                {"say": "The plain way parks cars back to back. To find car 4, Mia walks past cars 1 to 3.",
                 "voice": "The plain way parks cars back to back. To find car four, Mia walks past cars one to three.",
                 "mark": ["mia"], "set": {"level": {"board": False}},
                 "notes": [["top", "no board: a walk past each car", "danger"]]},
                {"say": "And when a car moves, Leo's ticket points into the middle of another car.",
                 "mark": ["leo"], "set": {"level": {"board": False}}, "move": [[LV, "req", 0]],
                 "notes": [["right", "the old offset: the wrong row", "danger"]]},
                {"say": "So Mia puts a board at the entrance. Line 4 says where car 4 stands.",
                 "voice": "So Mia puts a board at the entrance. Line four says where car four stands.",
                 "mark": ["level"], "set": {"level": {"board": B4}},
                 "move": [[LV, "req", 0], [LV, "back", 1000, "back"]],
                 "notes": [["top", "the board: the slot array", "sand"]]},
                {"say": "In the code, the board is the slot array. Slots grow from the front, and rows from the back.",
                 "mark": ["level"],
                 "notes": [["left", "24 + 157 × 4 bytes: lower = 652", "plain"]]},
                {"say": "Page 0 has 4 bytes free, and a row needs 52: full. Then two drivers leave.",
                 "voice": "Page zero has four bytes free, and a row needs fifty-two: full. Then two drivers leave.",
                 "mark": ["level"],
                 "notes": [["top", "one more row needs 52 bytes: full", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: DELETE marks, VACUUM moves the cars and keeps the lines
            "part": 2,
            "title": "Two cars leave, and line 4 stays line 4",
            "chips": ["`DELETE`, then `VACUUM ledger`", "Row 4 moves from byte 8,000 to 8,096",
                      "The file stays 57,344 bytes"],
            "show": ["level", "leo", "mia"],
            "beats": [
                {"say": "A DELETE only marks the two cars. A query that started earlier can still need them.",
                 "voice": "A delete only marks the two cars. A query that started earlier can still need them.",
                 "mark": ["level"], "set": {"level": {"cars": ["blue", "xred", "xgreen", "orange"]}},
                 "notes": [["top", "rows 2 and 3: t_xmax = 858", "plain"]]},
                {"say": "Later, VACUUM frees lines 2 and 3, and Mia moves car 4 up.",
                 "voice": "Later, vacuum frees lines two and three, and Mia moves car four up.",
                 "mark": ["mia"], "set": {"level": {"cars": CARSV, "board": B4V}},
                 "notes": [["left", "lines 2 and 3: unused", "plain"]]},
                {"say": "In the code, row 4 moves from byte 8,000 to 8,096.",
                 "voice": "In the code, row four moves from byte eight thousand to eight thousand ninety-six.",
                 "mark": ["level"], "set": {"level": {"cars": CARSV, "board": B4V}},
                 "notes": [["left", "row 4: byte 8,000 to 8,096", "mint"]]},
                {"say": "Leo comes back with line 4 on his ticket, and the board sends him to his car.",
                 "voice": "Leo comes back with line four on his ticket, and the board sends him to his car.",
                 "mark": ["leo"], "set": {"level": {"cars": CARSV, "board": B4V}},
                 "move": [[LV, "req", 0], [LV, "back", 1000, "back"]],
                 "notes": [["right", "row 4 is still (0,4)", "mint"]]},
                {"say": "The file stays at 57,344 bytes, and the next new row takes line 2. Then a coach arrives.",
                 "voice": "The file stays at fifty-seven thousand three hundred forty-four bytes, and the next new row takes line two. Then a coach arrives.",
                 "mark": ["level"], "set": {"level": {"cars": CARSN, "board": B4N}},
                 "notes": [["top", "VACUUM frees space for this table only", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the row header, TOAST; back to Leo's ticket
            "part": 3,
            "title": "Half a row is header; big values move",
            "chips": ["24 bytes of header, 4 of line pointer", "12,800 hex digits: row 46 bytes, rest in TOAST",
                      "Narrow tables pay the most overhead"],
            "show": ["level", "leo", "mia"],
            "set": {"level": {"cars": CARSN, "board": B4N}},
            "beats": [
                {"say": "In the code, row 1 takes 48 bytes, and 24 of them are its header.",
                 "voice": "In the code, row one takes forty-eight bytes, and twenty-four of them are its header.",
                 "mark": ["level"],
                 "notes": [["top", "row 1: 48 bytes, half of it header", "plain"]]},
                {"say": "A row must fit on one level, because a board line points only inside its level.",
                 "mark": ["level"]},
                {"say": "So the coach, a row over about 2 kB, is first compressed. 20,000 letters `A` shrink to 241 bytes.",
                 "voice": "So the coach, a row over about two kilobytes, is first compressed. Twenty thousand letters A shrink to two hundred forty-one bytes.",
                 "mark": ["level"],
                 "notes": [["top", "20,000 × A: 241 bytes, in the row", "mint"]]},
                {"say": "12,800 hex digits do not shrink, so they go to the TOAST yard. The row keeps 46 bytes.",
                 "voice": "Twelve thousand eight hundred hex digits do not shrink, so they go to the toast yard. The row keeps forty-six bytes.",
                 "mark": ["yard"], "add": ["yard"], "set": {"yard": {"cars": ["grey", "grey", "grey", "grey"]}},
                 "notes": [["top", "6 chunks of 1,996 bytes and one of 824", "plain"]]},
                {"say": "Leo's ticket still finds his car. But which index finds one payment by its id?",
                 "mark": ["leo"], "move": [[LV, "req", 0], [LV, "back", 1000, "back"]],
                 "notes": [["right", "a heap has no order: who finds the row?", "mint"]]},
            ],
        },
    ],
}
