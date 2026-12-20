"""The stage of lesson os-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the front desk of your hotel, which takes tour groups. Each letter of a group says rooms 1 to 40.
2. The people: Mia at the front desk (the hardware that translates), Omar the manager (the kernel), and two tour
   groups (two processes).
3. The stake: both groups have a room 12. If the desk gives out the number on the letter, the two groups meet in one
   room, and a guest can walk into the room of another group.
4. The search: one room number, from near: the list of each group gives the real room (the page table), and the list
   is a binder with tabs (the walk through four tables).
5. The first fix that fails: four pages of the binder before each guest goes up is slow. A note on the desk (the TLB)
   saves the walk, until a big group overflows the note; one line for a whole floor (a 2 MB page) helps.
6. The turn: a booking costs nothing. A room is made up only when a guest first opens its door (demand paging):
   the desk stops, Omar makes up a room and writes it on the list, and the guest opens the door again.
7. The return: the next season, a big group (a JVM) books 7.0 GB and uses 177 MB. Pre-touch makes up each room at the
   start, so a limit that is too small fails at once. In your code: does your dashboard alert on RSS or on VSZ?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): no course picture exists for virtual
memory, and the hotel of the lesson (`analogy` of the record, and the video `page-fault`) is a daily scene nearest
to the topic: a private number that the desk maps to a real room. The door numbers on the rooms are the room numbers
of the letters (A12 is room 12 of group A), so the drawing adds no number.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rooms, the desk and Omar are on the centre line,
from the back to the front. The two lists and the two groups are mirror pairs. A lookup goes from a group to the desk
(along u = 1 or v = -1), from the desk to the list of the group (v = -1 or u = 1), and from the list to the rooms
(u = -9 or v = 9).
"""

GA, GB, DA, DB, AR, BR = "ga", "gb", "da", "db", "ar", "br"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric hotel floor. A wing of rooms with numbered doors stands at the back. Mia stands at the front "
           "desk in the middle, with a sticky note next to it. Two lists on boards stand left and right of the desk, "
           "and two tour groups wait at the left and right front. Omar, the manager, stands at the front.",
    "legend": [["a guest asks for a room", "req"], ["the real room comes back", "back"], ["a room is made up", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -200, 340, 445]},
    "slots": {
        "left": {"wide": [-218, -140], "phone": [0, 185]},
        "right": {"wide": [218, -140], "phone": [0, 215]},
    },
    "things": {
        "rooms": {"kind": "HotelRooms", "at": [-9, 9], "phone": [-8, 8], 
                  "opts": {"rooms": ["A12", "", "B12", "A1", "B1", ""], "ready": [0, 2, 3, 4]}},
        "la": {"kind": "LineSheet", "at": [-9, -1], "phone": [-8, -1], "name": "List of A", "tag": "over",
               "opts": {"title": "A", "lines": ["line", "line", "free", "free"]}},
        "lb": {"kind": "LineSheet", "at": [1, 9], "phone": [1, 8], "name": "List of B", "tag": "over",
               "opts": {"title": "B", "lines": ["line", "line", "free", "free"]}},
        "desk": {"kind": "ServiceDesk", "at": [1, -1], "phone": [1, -1],
                 "opts": {"sign": "Mia", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "note": {"kind": "StickyNote", "at": [3, -4], "phone": [3, -4], "name": "Note", "opts": {"total": "12"}},
        "ga": {"kind": "Crowd", "at": [1, -10], "phone": [1, -8], "name": "Group A", "opts": {"people": 4, "face": "right"}},
        "gb": {"kind": "Crowd", "at": [10, -1], "phone": [8, -1], "name": "Group B",
               "opts": {"people": 4, "from": 4, "face": "left"}},
        "omar": {"kind": "Person", "at": [7, -7], "phone": [6, -6], "name": "Omar, manager",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
    },
    "links": {
        GA: ["ga", "desk", {"heads": "end"}],
        GB: ["gb", "desk", {"heads": "end"}],
        DA: ["desk", "la", {"heads": "end"}],
        DB: ["desk", "lb", {"heads": "end"}],
        AR: ["la", "rooms", {"heads": "end"}],
        BR: ["lb", "rooms", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: own numbers, and a list for each group
            "part": 0,
            "title": "Room 12 of group A and room 12 of group B are two rooms",
            "chips": ["`cat /proc/self/maps`", "Each process has its own addresses", "Code that assumes 4096 breaks on the Mac"],
            "show": ["rooms", "la", "lb", "desk", "ga", "gb"],
            "beats": [
                {"say": "Your hotel takes two tour groups. Each letter says rooms 1 to 40, so both have a room 12.",
                 "voice": "Your hotel takes two tour groups. Each letter says rooms one to forty, so both have a room twelve.",
                 "mark": ["ga", "gb"],
                 "notes": [["left", "two groups, two letters", "sand"]]},
                {"say": "Mia at the front desk keeps one list for each group: the real room of each number.",
                 "mark": ["desk"], "move": [[GA, "req", 0], [DA, "req", 700], [AR, "req", 1400]]},
                {"say": "So room 12 of A and room 12 of B are two rooms. Nobody reaches a room off the list.",
                 "voice": "So room twelve of A and room twelve of B are two rooms. Nobody reaches a room off the list.",
                 "mark": ["rooms"], "move": [[GB, "req", 0], [DB, "req", 700], [BR, "req", 1400]],
                 "notes": [["right", "same number, two rooms", "mint"]]},
                {"say": "In the code, a group is a process, and its list is the page table.",
                 "mark": ["la", "lb"],
                 "notes": [["left", "the list is the page table", "sand"]]},
                {"say": "A page is 4096 bytes in the box. How does Mia find one line fast?",
                 "voice": "A page is four kilobytes in the box. How does Mia find one line fast?",
                 "mark": ["desk"],
                 "notes": [["right", "page size: 4096, or 16384 on the Mac", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: the list is a binder with tabs: four tables
            "part": 1,
            "title": "Four tabs and one line of a binder find the real room",
            "chips": ["Four 9-bit indices and a 12-bit offset", "`0xffff42401234`: 511, 509, 18, 1, `0x234`",
                      "Four reads from memory before each read"],
            "show": ["rooms", "la", "lb", "desk", "ga", "gb"],
            "set": {"la": {"pages": 2}, "lb": {"pages": 2}},
            "beats": [
                {"say": "One flat list is too long: 512 GB for each group, in a box with 7,935 MB.",
                 "voice": "One flat list is too long: five hundred twelve gigabytes for each group, in a box with almost eight.",
                 "mark": ["la"],
                 "notes": [["left", "one flat list: 512 GB for each process", "danger"]]},
                {"say": "So each list is a binder with tabs. Each part of the number picks a tab, then a page, then a line.",
                 "mark": ["la"], "move": [[GA, "req", 0], [DA, "req", 700]]},
                {"say": "In the code, an address splits into four 9-bit indices and a 12-bit offset.",
                 "voice": "In the code, an address splits into four nine-bit indices and a twelve-bit offset.",
                 "mark": ["la"], "move": [[AR, "req", 0]],
                 "notes": [["left", "511, 509, 18, 1, then the byte 0x234", "plain"]]},
                {"say": "A tab exists only for numbers that a group uses, so a small program needs few tables.",
                 "mark": ["lb"]},
                {"say": "But now Mia reads four pages for each guest. Can she skip the binder?",
                 "mark": ["desk"]},
            ],
        },
        {   # chapter 3, part 3: the note on the desk is the TLB; huge pages
            "part": 2,
            "title": "A note on the desk saves the walk, until the group is too big",
            "chips": ["`tlb.c`: one visit in each page", "16 MB: 29.2 to 30.1 ns, or 7.0 to 7.1 ns",
                      "More pages than the TLB holds"],
            "callout": ["insight", "Rule", "The TLB covers its entries times the page size. Past that, each visit pays a walk."],
            "show": ["rooms", "la", "lb", "desk", "ga", "gb", "note"],
            "beats": [
                {"say": "Mia writes the last few lookups on a note on the desk. A guest on the note goes up at once.",
                 "mark": ["note"], "move": [[GA, "req", 0], [GA, "back", 700, "back"]],
                 "notes": [["left", "the note: the last few lookups", "sand"]]},
                {"say": "In the code, the note is the TLB. A miss walks the four tables.",
                 "mark": ["note"],
                 "notes": [["left", "the note is the TLB", "sand"]]},
                {"say": "With 1 MB of data, a visit took 0.9 ns.",
                 "voice": "With one megabyte of data, a visit took zero point nine nanoseconds.",
                 "mark": ["desk"],
                 "notes": [["right", "1 MB: 0.9 ns", "mint"]]},
                {"say": "At 16 MB, the note overflows, and a visit took 29.2 to 30.1 ns.",
                 "voice": "At sixteen megabytes, the note overflows, and a visit took about thirty nanoseconds.",
                 "mark": ["la"], "move": [[GA, "req", 0], [DA, "req", 600], [AR, "req", 1200]],
                 "notes": [["right", "16 MB, 4 KB pages: 29.2 to 30.1 ns", "danger"]]},
                {"say": "One line for a full floor, a 2 MB page, cut it to 7.0 to 7.1 ns. But what if a room is not ready?",
                 "voice": "One line for a full floor, a two megabyte page, cut it to about seven nanoseconds. But what if a room is not ready?",
                 "mark": ["rooms"],
                 "notes": [["right", "2 MB pages: 7.0 to 7.1 ns", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: a room is made up on the first touch: the page fault
            "part": 3,
            "title": "A room is made up only when a guest first opens its door",
            "chips": ["`mmap` of 1 GB, then one write in each page", "262,147 faults in 121 to 131 ms",
                      "An address in no region gets `SIGSEGV`"],
            "show": ["rooms", "la", "lb", "desk", "ga", "gb", "omar"],
            "set": {"rooms": {"rooms": ["A12", "", "B12", "A1", "", ""], "ready": [0, 2, 3]},
                    "lb": {"lines": ["line", "free", "free", "free"]}},
            "beats": [
                {"say": "Group B books 1 GB of rooms, and RSS stays at 1 MB.",
                 "voice": "Group B books one gigabyte of rooms, and R S S stays at one megabyte.",
                 "mark": ["gb"],
                 "notes": [["right", "booked 1 GB, RSS 1 MB", "plain"]]},
                {"say": "A guest opens a door, and the line is empty. In the code, that stop is a page fault.",
                 "mark": ["lb"], "move": [[GB, "req", 0], [DB, "req", 700]],
                 "notes": [["right", "an empty line: a page fault", "danger"]]},
                {"say": "Omar, the manager, makes up a room and writes it on the list. The guest tries again.",
                 "mark": ["omar"], "set": {"rooms": {"ready": [0, 2, 3, 4], "rooms": ["A12", "", "B12", "A1", "B1", ""]},
                                           "lb": {"lines": ["line", "new", "free", "free"]}},
                 "move": [[BR, "write", 0]],
                 "notes": [["left", "in the code: the kernel fills the table", "sand"]]},
                {"say": "One write to each 4 KB page gave 262,147 faults in 121 to 131 ms.",
                 "voice": "One write to each four kilobyte page gave about two hundred sixty thousand faults, in about one hundred thirty milliseconds.",
                 "mark": ["rooms"],
                 "notes": [["right", "4 KB: 262,147 faults; 2 MB: 515", "plain"]]},
                {"say": "Room 99 of a 40-room booking gives `SIGSEGV`. What does a big booking cost?",
                 "voice": "Room ninety-nine of a forty-room booking gives a segmentation fault. What does a big booking cost?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 5, part 5: VSZ and RSS of a JVM, and pre-touch; back to the first scene
            "part": 4,
            "title": "A JVM books about 7.0 GB of rooms and uses 177 MB of them",
            "chips": ["`-Xmx4g`, then `ps -o vsz,rss`", "VSZ 7,304,260 kB, RSS 181,212 kB",
                      "A heap that grows into the limit dies late"],
            "callout": ["warn", "Rule", "Watch RSS, not VSZ. Pre-touch in a test to see if the heap fits."],
            "show": ["rooms", "la", "lb", "desk", "ga", "gb", "omar"],
            "beats": [
                {"say": "Next season, a JVM with `-Xmx4g` books about 7.0 GB and uses 177 MB.",
                 "voice": "Next season, a Java program with a big heap books about seven gigabytes and uses one hundred seventy-seven megabytes.",
                 "mark": ["ga"],
                 "notes": [["left", "VSZ about 7.0 GB, RSS 177 MB", "plain"]]},
                {"say": "In the code, the booking is VSZ, and the rooms in use are RSS.",
                 "voice": "In the code, the booking is V S Z, and rooms in use are R S S.",
                 "mark": ["rooms"],
                 "notes": [["right", "a limit counts RSS, not VSZ", "sand"]]},
                {"say": "In a 300 MB container, `-Xms400m` started fine. Pre-touch readies each room first.",
                 "voice": "In a three hundred megabyte container, a four hundred megabyte heap started fine. Pre-touch readies each room first.",
                 "mark": ["rooms"], "set": {"rooms": {"ready": [0, 1, 2, 3, 4, 5]}}},
                {"say": "Then Omar stops it at once: exit code 137. Without pre-touch, it dies hours later.",
                 "voice": "Then Omar stops it at once: exit code one hundred thirty-seven. Without pre-touch, it dies hours later.",
                 "mark": ["omar"],
                 "notes": [["right", "pre-touch: killed at start, 137", "danger"]]},
                {"say": "Mia now watches rooms in use. does your alert watch RSS or VSZ?",
                 "voice": "Mia now watches rooms in use. does your alert watch R S S or V S Z?",
                 "mark": ["desk"],
                 "notes": [["left", "which number does your alert watch?", "mint"]]},
            ],
        },
    ],
}
