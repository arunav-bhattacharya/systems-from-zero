"""The stage of lesson os-10: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the records room of your bank, kept as a library: numbered books, and a catalogue of cards at the
   front (the disk, its inodes and its folders). The disk alarm rings at 98 percent full.
2. The people: Nina, the librarian (the kernel); Omar, a reader who borrows books (a program); Leo, his helper (the
   child process after fork).
3. The stake: Nina threw away the cards of the biggest log, and the shelves stay full. No card shows where the space
   went.
4. The search: one book, from near. A card holds only a book number (an inode). A borrow gives a slip with a bookmark
   (an fd and its offset).
5. The first fix: throw away the card (rm). It frees nothing while Omar still holds the book.
6. The turn: find the book through Omar's slip (/proc/<pid>/fd/4) and empty it in place: df shows 0 MB while Omar
   still writes. The limits: each borrow is a slip, and a reader can hold only so many; a power cut in the middle of a
   change needs Nina's notebook (the journal).
7. The return: the next morning, the shelves have space, and the catalogue agrees with them after the power cut. In
   your code: which program still holds a file that you deleted?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson (`analogy` of
the record), a library catalogue: a card says "this title, book 13", a second card is a hard link, a card that says
"see ledger.csv" is a symlink, a borrowed book stays in the building after its cards go. The journal is Nina's
notebook, the course picture of a write-ahead log. The bookmark is a Tally, the course picture of a shared value.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Book 13 is in the middle, on the centre line. The
catalogue (back left) and Nina (back right) are a mirror pair with links to the book along v = 0 and u = 0. Omar
(front left) and Leo (front right) are a mirror pair with links to the book along u = 0 and v = 0. The shared bookmark
stands between them on the centre line; the two own bookmarks are a mirror pair at the far left and right. The disk
gauge (back left) and Nina's notebook (back right) are a mirror pair, in each step. Omar's slips (a step of their own)
stand at the place of the shared bookmark.
"""

C_B, N_B, O_B, L_B = "cb", "nb", "ob", "lb"   # catalogue, Nina, Omar and Leo to the book

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric records room kept as a library. A thick book with the number 13 stands on a table in the "
           "middle. A catalogue cabinet stands at the back left, and Nina, the librarian, at the back right. Omar, a "
           "reader, stands at the front left, and Leo, his helper, at the front right. Paper bookmarks, a disk gauge "
           "and Nina's notebook stand around them.",
    "legend": [["a card leads to a book", "req"], ["a line that a reader writes", "write"],
               ["Nina empties the book", "empty"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 420]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-215, 158], "phone": [0, 154]},
        "right": {"wide": [215, 158], "phone": [0, 179]},
    },
    "things": {
        "book": {"kind": "LibraryBook", "at": [-2, 2], "phone": [-2, 2], "name": "Book",
                 "opts": {"num": "13", "stamp": "1"}},
        "cat": {"kind": "CardCabinet", "at": [-12, 2], "phone": [-9, 2], "name": "Catalogue", "tag": "over"},
        "nina": {"kind": "ServiceDesk", "at": [-2, 12], "phone": [-2, 9], "name": "Nina, librarian",
                 "opts": {"sign": "loans", "skin": "deep", "hair": "#9aa0aa", "bun": True, "glasses": True, "shirt": "green"}},
        "omar": {"kind": "Person", "at": [-2, -8], "phone": [-2, -5], "name": "Omar, reader",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "leo": {"kind": "Person", "at": [8, 2], "phone": [5, 2], "name": "Leo, helper",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "mark": {"kind": "Tally", "at": [5, -5], "phone": [5, -5], "name": "Shared mark",
                 "opts": {"total": "0", "marks": 0}},
        "markO": {"kind": "Tally", "at": [-10, -10], "phone": [3, -9], "name": "Omar's mark",
                  "opts": {"total": "0", "marks": 0}},
        "markL": {"kind": "Tally", "at": [10, 10], "phone": [9, -3], "name": "Leo's mark",
                  "opts": {"total": "0", "marks": 0}},
        "gauge": {"kind": "Gauge", "at": [-16, -2], "phone": [-10, 10], "name": "Disk used", "opts": {"value": .98}},
        "notes": {"kind": "Ledger", "at": [2, 16], "phone": [-7, 12], "name": "Notebook",
                  "opts": {"rows": 3, "fresh": False}},
        "slips": {"kind": "Tally", "at": [5, -5], "phone": [5, -5], "name": "Omar's slips",
                  "opts": {"total": "4", "marks": 4}},
    },
    "links": {
        C_B: ["cat", "book", {"heads": "end"}],
        N_B: ["nina", "book", {"heads": "end"}],
        O_B: ["omar", "book", {"heads": "both"}],
        L_B: ["leo", "book", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a name is a card that points at a book number
            "part": 0,
            "title": "A card holds only a book number, so a second card costs no copy",
            "chips": ["`ln ledger.csv ledger-2026.csv`", "One inode with 2 links", "`rm` removes a name, not a file"],
            "show": ["book", "cat", "nina", "gauge", "notes"],
            "links": {O_B: "hide", L_B: "hide", N_B: "hide"},
            "beats": [
                {"say": "Your records room is 98 percent full. Nina, the librarian, threw away the cards of the biggest log.",
                 "voice": "Your records room is ninety-eight percent full. Nina, the librarian, threw away the cards of the biggest log.",
                 "mark": ["gauge"],
                 "notes": [["top", "98 percent full, and du finds much less", "danger"]]},
                {"say": "Look at one card: the card for `ledger.csv` holds only book 13.",
                 "voice": "Look at one card: the card for the ledger file holds only book thirteen.",
                 "mark": ["cat"], "set": {"cat": {"open": [[0, "13"]]}}, "move": [[C_B, "req", 0]],
                 "notes": [["left", "a card: a name and a book number", "sand"]]},
                {"say": "A second card with the same number is a hard link: a second name, no copy.",
                 "mark": ["book"], "set": {"cat": {"open": [[0, "13"], [1, "13"]]}, "book": {"stamp": "2"}},
                 "notes": [["right", "the book is the inode: 2 links", "sand"]]},
                {"say": "A card that says \"see ledger.csv\" is a symlink. `rm ledger.csv` throws away one card.",
                 "voice": "A card that says see the ledger file is a symlink. R M on the ledger file throws away one card.",
                 "mark": ["cat"], "set": {"cat": {"open": [[1, "13"], [2, "see"]]}, "book": {"stamp": "1"}},
                 "notes": [["left", "rm: one card less, 1 link left", "plain"]]},
                {"say": "Book 13 keeps its second card, and the symlink leads nowhere. Who keeps a book with no card?",
                 "voice": "Book thirteen keeps its second card, and the symlink leads nowhere. Who keeps a book with no card?",
                 "mark": ["book"], "move": [[C_B, "req", 0]],
                 "notes": [["right", "the symlink: No such file", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: one borrow has one bookmark, the offset
            "part": 1,
            "title": "Two borrows have two bookmarks, and one writes over the other",
            "chips": ["`open()` before or after `fork`", "One open: 84 bytes; two opens: 42 bytes",
                      "Records lost, with no error"],
            "show": ["book", "cat", "nina", "omar", "leo", "mark", "gauge", "notes"],
            "set": {"book": {"num": "log", "stamp": "1"}, "cat": {"open": []}},
            "links": {N_B: "hide"},
            "beats": [
                {"say": "Omar borrows the visitors' book, `auth.log`, and gets a slip with a bookmark. The slip is a file descriptor.",
                 "voice": "Omar borrows the visitors' book, the auth log, and gets a slip with a bookmark. The slip is a file descriptor.",
                 "mark": ["omar"],
                 "notes": [["top", "the bookmark is the offset", "sand"]]},
                {"say": "He borrows once and shares the book with Leo, as `fork` does. One bookmark: each line follows the last.",
                 "voice": "He borrows once and shares the book with Leo, as fork does. One bookmark: each line follows the last.",
                 "mark": ["mark"], "set": {"mark": {"total": "84", "marks": 6}},
                 "move": [[L_B, "write", 0], [O_B, "write", 900]],
                 "notes": [["top", "open, then fork: 84 bytes", "mint"]]},
                {"say": "Next day, each borrows the book, and each bookmark starts at 0.",
                 "voice": "Next day, each borrows the book, and each bookmark starts at zero.",
                 "mark": ["markO", "markL"], "remove": ["mark"], "add": ["markO", "markL"],
                 "notes": [["top", "two opens: two marks at 0", "plain"]]},
                {"say": "Omar writes over Leo's three records: 42 bytes, no error.",
                 "voice": "Omar writes over Leo's three records: forty-two bytes, no error.",
                 "mark": ["book"], "set": {"markO": {"total": "42", "marks": 3}, "markL": {"total": "42", "marks": 3}},
                 "move": [[L_B, "write", 0], [O_B, "write", 900]],
                 "notes": [["top", "two opens: 42 bytes, 3 records", "danger"]]},
                {"say": "With `O_APPEND`, each mark jumps to the end first, and six records stay. What if the cards go and the borrow stays?",
                 "voice": "With the append flag, each mark jumps to the end first, and six records stay. What if the cards go and the borrow stays?",
                 "mark": ["omar"],
                 "notes": [["top", "O_APPEND: 84 bytes again", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: the deleted book that a reader still holds
            "part": 2,
            "title": "The card is gone, and Omar still holds the book and its space",
            "chips": ["`rm` while `LogHolder` writes", "`df` 41 MB used, `du` 0",
                      "A full disk, and no name to find"],
            "show": ["book", "cat", "nina", "omar", "gauge", "notes"],
            "set": {"book": {"num": "log", "stamp": "0", "red": True}, "omar": {"hold": "book"}, "gauge": {"value": .98}},
            "links": {L_B: "hide"},
            "beats": [
                {"say": "Back to the alarm. Omar's `LogHolder` still has the 40 MB log open, and its only card is gone.",
                 "voice": "Back to the alarm. Omar's log holder still has the forty megabyte log open, and its only card is gone.",
                 "mark": ["omar"], "move": [[O_B, "write", 0]],
                 "notes": [["left", "no card, and the borrow stays", "danger"]]},
                {"say": "`df` counts the shelves in use: 41 MB. `du` adds up the books that cards reach: 0.",
                 "voice": "D F counts the shelves in use: forty-one megabytes. D U adds up the books that cards reach: zero.",
                 "mark": ["gauge"],
                 "notes": [["top", "df: 41 MB used; du: 0", "danger"]]},
                {"say": "Nina finds the book through Omar's slip, `/proc/<pid>/fd/4`, marked deleted.",
                 "voice": "Nina finds the book through Omar's slip in the proc folder, marked deleted.",
                 "mark": ["nina"],
                 "notes": [["right", "fd/4: auth.log (deleted)", "plain"]]},
                {"say": "She empties it in place, and `df` shows 0 MB while Omar still writes.",
                 "voice": "She empties it in place, and D F shows zero megabytes while Omar still writes.",
                 "mark": ["book"], "set": {"book": {"thin": True}, "gauge": {"value": .2}},
                 "move": [[N_B, "empty", 0]],
                 "notes": [["top", "truncate through /proc: 0 MB used", "mint"]]},
                {"say": "So a delete frees nothing while a slip is out. How many slips can one reader hold?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 4, part 4: each open file uses a slip, and the hard limit stops a leak
            "part": 3,
            "title": "Each open file is one slip, and at the hard limit the next fails",
            "chips": ["`ulimit -n 256`", "Open number 253 fails: `EMFILE`", "A higher limit only moves the failure"],
            "callout": ["warn", "Rule", "Close each file and each connection where you open it."],
            "show": ["book", "cat", "nina", "omar", "slips", "gauge", "notes"],
            "set": {"book": {"num": "log", "stamp": "1", "red": False, "thin": False}, "omar": {"hold": "book"},
                    "slips": {"total": "4", "marks": 4}},
            "links": {L_B: "hide"},
            "beats": [
                {"say": "Each open file or connection costs one slip. A pool of 20 connections holds 20.",
                 "voice": "Each open file or connection costs one slip. A pool of twenty connections holds twenty.",
                 "mark": ["slips"]},
                {"say": "Omar's `FdLeak` never gives a slip back. Under a soft limit of 256, it opened 5000 files.",
                 "voice": "Omar's leak demo never gives a slip back. Under a soft limit of two hundred fifty-six, it opened five thousand files.",
                 "mark": ["omar"], "set": {"slips": {"total": "5000", "marks": 10}},
                 "move": [[O_B, "write", 0], [O_B, "write", 400], [O_B, "write", 800]],
                 "notes": [["top", "soft limit 256: no error", "plain"]]},
                {"say": "Before the code ran, the JVM raised its soft limit to the hard limit, 1048576.",
                 "voice": "Before the code ran, the J V M raised its soft limit to the hard limit, about one million.",
                 "mark": ["slips"],
                 "notes": [["top", "the hard limit decides: 1048576", "plain"]]},
                {"say": "Under a hard limit of 256, open number 253 failed: Too many open files.",
                 "voice": "Under a hard limit of two hundred fifty-six, open number two hundred fifty-three failed: too many open files.",
                 "mark": ["slips"], "set": {"slips": {"total": "256", "marks": 10}},
                 "notes": [["top", "Too many open files", "danger"]]},
                {"say": "A higher limit only moves the failure later. That evening, the power fails during a change.",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 5, part 5: the journal, Nina's notebook; back to the first scene
            "part": 4,
            "title": "Nina notes each change first, so the room opens in seconds",
            "chips": ["The ext4 journal, `data=ordered`", "Replay each change with a commit record",
                      "Data that no program forced can be missing"],
            "callout": ["insight", "Rule", "The journal keeps the structure correct. Only a force keeps the data."],
            "show": ["book", "cat", "nina", "notes", "gauge"],
            "set": {"book": {"num": "13", "stamp": "2", "red": False, "thin": False}, "gauge": {"value": .2},
                    "cat": {"open": [[0, "13"], [1, "13"]]}},
            "links": {O_B: "hide", L_B: "hide"},
            "beats": [
                {"say": "A new block changes three places: data, free list, inode. A power cut between them leaves a contradiction.",
                 "mark": ["book"],
                 "notes": [["top", "three writes, one at a time", "danger"]]},
                {"say": "The old fix, `fsck`, read each inode after a crash. On a big disk, nothing started until it ended.",
                 "voice": "The old fix, F S C K, read each inode after a crash. On a big disk, nothing started until it ended.",
                 "mark": ["cat"]},
                {"say": "So Nina writes the change in her notebook, then a commit line, then copies it home.",
                 "mark": ["notes"], "set": {"notes": {"rows": 5, "fresh": True}},
                 "notes": [["right", "the notebook is the journal", "sand"]]},
                {"say": "After the power cut, she replays each committed change, and the room opens in seconds.",
                 "mark": ["nina"], "move": [[N_B, "req", 0]],
                 "notes": [["top", "replay the committed changes", "mint"]]},
                {"say": "The next morning, the shelves have space again. Which program of yours holds a deleted file?",
                 "mark": ["gauge"], "move": [[C_B, "req", 0]],
                 "notes": [["left", "inode 13, Links: 2", "mint"]]},
            ],
        },
    ],
}
