"""The stage of lesson sql-09: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your shop at the morning rush (the counter of the lesson on faults). Each order
   slip goes on the rail, and the fraud check writes a note on it.
2. The people: Leo and Mia, two baristas (two workers, sessions A and B), and Ivy, a customer who orders again when
   she hears nothing (the retry).
3. The stake: Ivy pays two times for one latte, and nobody sees an error.
4. The search: the notes on the slips (a text compare counts 14 risky slips, not 8), then the archive of 1,000,000
   slips with 478 marked copies (a card index reads 17 pages, not 23,818).
5. The first fix: each barista looks along the rail before making the drink (check, then insert). Both checks count
   0, and the latte is made two times.
6. The turn: the rail gets one hook for each order number, and the hang itself decides (ON CONFLICT): the copy goes
   in the bin, news moves a slip forward only, and the night job corrects the totals board (MERGE). The limit: two
   night jobs that start together collide, because MERGE decides before the write.
7. The return: the next morning Ivy orders again, the copy goes in the bin, and the board is right. In your code:
   where does your worker check, then insert?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter of found-03 is the
course picture for retries, and a repeated order is a retry. The hook for each order number is the unique index, the
bin is a copy that the insert drops, the card index is the GIN index (the index at the back of a book, the picture
of the lesson text), and the totals board is the summary table. Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The totals board, the rail and Ivy are on the centre
line. Leo (left) and Mia (right) are a mirror pair, each with a link to the rail and to the board. The archive
cabinet and the card index are a mirror pair at the back, with links to Leo and to Mia. The note card and the bin
are a mirror pair at the front, with links to the rail.
"""

LR, MR, LB, MB, RN, RB = "lr", "mr", "lb", "mb", "rn", "rb"

ALL = ["board", "rail", "leo", "mia", "ivy", "cab", "cards", "note", "bin"]
NOTE_FRAUD = {"title": "fraud", "rows": ["web", "score 91", "velocity"], "color": "#f5c95c"}
NOTE_20 = {"title": "slip 20", "rows": ["pending", "", ""], "color": "#9fd3f0"}
BOARD_OLD = {"rows": ["1: 6120", "2: old", "4: ok", "7: ok"]}
BOARD_NEW = {"rows": ["!1: 8620", "!3: 275", "4: ok", "7: ok"]}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. An order rail with hooks stands in the middle, with a totals board behind "
           "it. Leo, a barista, stands at his counter on the left, and Mia, a barista, on the right. An archive "
           "cabinet stands behind Leo and a card index behind Mia. A note card and a bin stand at the front, and "
           "Ivy, a customer, stands in front of them.",
    "legend": [["a look along the rail: a check", "ping"], ["a slip on a hook: a write", "write"],
               ["a duplicate-key error", "kill"], ["a copy in the bin", "empty"],
               ["a line of the night job", "msg"]],
    "view": {"wide": [-350, -246, 700, 500], "phone": [-170, -192, 340, 530]},
    "slots": {
        "top": {"wide": [0, -226], "phone": [0, -172]},
        "left": {"wide": [-215, 226], "phone": [0, 282]},
        "right": {"wide": [215, 226], "phone": [0, 310]},
    },
    "things": {
        "board": {"kind": "WallBoard", "at": [-8, 8], "phone": [-7, 7], "name": "Totals board", "tag": "over",
                  "opts": BOARD_OLD},
        "rail": {"kind": "Rail", "at": [3, -3], "phone": [0, 0], "name": "Order rail",
                 "opts": {"orders": ["12", "13"], "slots": 6}},
        "leo": {"kind": "ServiceDesk", "at": [-8, -3], "phone": [-7, 0], "name": "Leo, barista",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "mia": {"kind": "ServiceDesk", "at": [3, 8], "phone": [0, 7], "name": "Mia, barista",
                "opts": {"sign": "coffee", "skin": "deep", "hair": "#1f1a17", "shirt": "orange", "bun": True}},
        "ivy": {"kind": "Person", "at": [10, -10], "phone": [7, -7], "name": "Ivy",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "phone", "skin": "medium",
                         "hair": "#2b211c", "bun": True}},
        "cab": {"kind": "Cabinet", "at": [-16, -3], "phone": [9, -15], "name": "Archive"},
        "cards": {"kind": "CardCabinet", "at": [3, 15], "phone": [15, -9], "name": "Card index"},
        "note": {"kind": "NoteCard", "at": [3, -10], "phone": [0, -7], "name": "Note", "opts": NOTE_FRAUD},
        "bin": {"kind": "Bin", "at": [10, -3], "phone": [7, 0], "name": "Bin"},
    },
    "links": {
        LR: ["leo", "rail", {"heads": "both"}],
        MR: ["mia", "rail", {"heads": "both"}],
        LB: ["leo", "board", {"heads": "end"}],
        MB: ["mia", "board", {"heads": "end"}],
        RN: ["rail", "note", {"heads": "end"}],
        RB: ["rail", "bin", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: jsonb, and a text compare that counts wrong
            "part": 0,
            "title": "Read as text, 8 beats 50, so 14 slips look risky, not 8",
            "chips": ["`->` gives `jsonb`, `->>` gives text", "Text counted 14 of 37; the cast counted 8",
                      "No error comes in either case"],
            "show": ALL,
            "links": {LB: "hide", MB: "hide", RB: "hide"},
            "beats": [
                {"say": "At the morning rush, Ivy pays two times for one latte, and nobody sees an error.",
                 "mark": ["ivy"],
                 "notes": [["top", "one latte, paid two times", "danger"]]},
                {"say": "Was it fraud? The fraud check notes a score from 0 to 100 on each slip.",
                 "voice": "Was it fraud? The fraud check notes a score from zero to one hundred on each slip.",
                 "mark": ["note"], "move": [[RN, "write", 0]],
                 "notes": [["top", "the note: score 91, rule velocity", "sand"]]},
                {"say": "Leo reads each score as text, and text compares character by character. So 8 comes after 50.",
                 "voice": "Leo reads each score as text, and text compares character by character. So eight comes after fifty.",
                 "mark": ["leo"], "move": [[LR, "ping", 0]]},
                {"say": "Of 37 slips, 8 score more than 50. Leo counts 14, with no error.",
                 "voice": "Of thirty-seven slips, eight score more than fifty. Leo counts fourteen, with no error.",
                 "mark": ["leo"],
                 "notes": [["left", "as text: 14 risky", "danger"], ["right", "as a number: 8 risky", "mint"]]},
                {"say": "In the code, the note is a `jsonb` column, and `->>` returns text. So which slips are copies?",
                 "voice": "In the code, the note is a J S O N B column, and the double arrow returns text. So which slips are copies?",
                 "mark": ["note"],
                 "notes": [["top", "cast it: (... ->> 'score')::int > 50", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: a GIN index reads 17 pages, not 23,818
            "part": 1,
            "title": "The card index finds 478 copies in 17 pages, not 23,818",
            "chips": ["`USING gin (metadata)`, then ask with `@>`", "17 pages in 0.14 to 0.16 ms, not 23,818",
                      "`->>` skips the index; a common rule gains little"],
            "show": ALL,
            "links": {LB: "hide", MB: "hide", RN: "hide", RB: "hide"},
            "beats": [
                {"say": "The archive holds 1,000,000 old slips, and 478 are marked as copies.",
                 "voice": "The archive holds one million old slips, and four hundred seventy-eight are marked as copies.",
                 "mark": ["cab"], "set": {"cab": {"open": 1}},
                 "notes": [["top", "1,000,000 slips, 478 marked copies", "sand"]]},
                {"say": "Leo reads each drawer: 23,818 pages, in 35 to 41 ms.",
                 "voice": "Leo reads each drawer: twenty-three thousand eight hundred eighteen pages, in thirty-five to forty-one milliseconds.",
                 "mark": ["leo"],
                 "notes": [["left", "every page: 23,818", "danger"]]},
                {"say": "Mia opens the card index first, as at the back of a book.",
                 "mark": ["cards"], "set": {"cards": {"open": [[1, "dup"]]}}},
                {"say": "She reads 17 pages in 0.14 to 0.16 ms. In the code, the cards are a GIN index.",
                 "voice": "She reads seventeen pages in zero point one four to zero point one six milliseconds. In the code, the cards are a G I N index.",
                 "mark": ["mia"],
                 "notes": [["right", "the card index: 17 pages", "mint"]]},
                {"say": "`->>` skips the cards, and a common rule gains little. Where do the copies come from?",
                 "voice": "The double arrow skips the cards, and a common rule gains little. Where do the copies come from?",
                 "mark": ["cards"],
                 "notes": [["top", "a rule on 88% of pages: a small gain", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: check, then insert, and the hook that decides
            "part": 2,
            "title": "Both checks find no slip 17, and only the hook stops the copy",
            "chips": ["`INSERT ... ON CONFLICT (payment_uid) DO NOTHING`", "Both checks count 0; B waits, then gets 0 rows",
                      "One 23505 error ends a batch of 500"],
            "callout": ["insight", "Rule", "Let the unique index decide if a message is new, in the insert itself."],
            "show": ALL,
            "set": {"cab": {"open": None}, "cards": {"open": []}, "note": NOTE_FRAUD},
            "links": {LB: "hide", MB: "hide", RN: "hide"},
            "beats": [
                {"say": "Ivy hears nothing, so she orders again. Leo gets slip 17, and Mia gets the copy.",
                 "voice": "Ivy hears nothing, so she orders again. Leo gets slip seventeen, and Mia gets the copy.",
                 "mark": ["leo", "mia"],
                 "notes": [["top", "the same slip 17, on two workers", "sand"]]},
                {"say": "Each barista looks along the rail for slip 17. Each check counts 0.",
                 "voice": "Each barista looks along the rail for slip seventeen. Each check counts zero.",
                 "mark": ["rail"], "move": [[LR, "ping", 0], [MR, "ping", 200], [LR, "ping", 1300, "back"], [MR, "ping", 1500, "back"]],
                 "notes": [["left", "check: 0 rows", "danger"], ["right", "check: 0 rows", "danger"]]},
                {"say": "Now the rail gets one hook for each number. Leo hangs slip 17, and Mia waits at the taken hook.",
                 "voice": "Now the rail gets one hook for each number. Leo hangs slip seventeen, and Mia waits at the taken hook.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["12", "13", "17"]}},
                 "move": [[LR, "write", 0], [MR, "write", 600]]},
                {"say": "Leo commits, and Mia gets a duplicate-key error. It ends her batch of 500 slips.",
                 "voice": "Leo commits, and Mia gets a duplicate key error. It ends her batch of five hundred slips.",
                 "mark": ["mia"], "move": [[MR, "kill", 0, "back"]],
                 "notes": [["right", "23505: duplicate key", "danger"]]},
                {"say": "In the code, the hook is a unique index, and `ON CONFLICT DO NOTHING` drops the copy. What if a slip brings news?",
                 "voice": "In the code, the hook is a unique index, and on conflict do nothing drops the copy. What if a slip brings news?",
                 "mark": ["bin"], "set": {"bin": {"ticket": "17"}}, "move": [[MR, "write", 0], [RB, "empty", 900]],
                 "notes": [["right", "ON CONFLICT: 0 rows, no error", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: DO UPDATE with a guard
            "part": 3,
            "title": "The guard lets slip 20 move from pending to succeeded only",
            "chips": ["`ON CONFLICT ... DO UPDATE ... WHERE p.status = 'pending'`", "Pending to succeeded; a repeat returns 0 rows",
                      "No guard: a late pending moves it back"],
            "show": ALL,
            "set": {"rail": {"orders": ["12", "13", "17", "20"]}, "bin": {"ticket": "17"}, "note": NOTE_20},
            "links": {LB: "hide", MB: "hide", RB: "hide"},
            "beats": [
                {"say": "Slip 20 says pending: the bank holds the money. A second slip with the same number says succeeded.",
                 "voice": "Slip twenty says pending: the bank holds the money. A second slip with the same number says succeeded.",
                 "mark": ["note"],
                 "notes": [["top", "slip 20: pending, then succeeded", "sand"]]},
                {"say": "Leo takes the news to the hook, and the note now says succeeded.",
                 "mark": ["note"], "set": {"note": {"rows": ["succeeded", "", ""]}},
                 "move": [[LR, "write", 0], [RN, "write", 900]]},
                {"say": "Then a late copy says pending again. With no guard, Mia moves slip 20 back to pending.",
                 "voice": "Then a late copy says pending again. With no guard, Mia moves slip twenty back to pending.",
                 "mark": ["mia"], "set": {"note": {"rows": ["pending", "", ""]}},
                 "move": [[MR, "write", 0], [RN, "write", 900]],
                 "notes": [["right", "no guard: back to pending", "danger"]]},
                {"say": "So only a pending slip moves, and only to a final status. A repeat now changes nothing.",
                 "mark": ["note"], "set": {"note": {"rows": ["succeeded", "", ""]}},
                 "notes": [["right", "the guard: forward only, 0 rows", "mint"]]},
                {"say": "In the code, this is `ON CONFLICT DO UPDATE` with a `WHERE` guard. At closing time, who fixes the totals board?",
                 "voice": "In the code, this is on conflict do update, with a where clause as the guard. At closing time, who fixes the totals board?",
                 "mark": ["board"],
                 "notes": [["top", "RETURNING old.status, new.status", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: MERGE corrects the totals board
            "part": 4,
            "title": "One MERGE fixes shop 1, deletes shop 2 and adds shop 3",
            "chips": ["`MERGE` with `MATCHED`, `NOT MATCHED`, `BY SOURCE`", "6120 to 8620, shop 2 out, shop 3 in at 275",
                      "No month condition: the January rows go too"],
            "show": ALL,
            "set": {"rail": {"orders": ["12", "13", "17", "20"]}, "bin": {"ticket": "17"},
                    "note": {"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}},
            "links": {MB: "hide", RN: "hide", RB: "hide", MR: "hide"},
            "beats": [
                {"say": "After closing, Leo runs the night job. It adds up the paid February slips of each shop.",
                 "mark": ["leo"],
                 "notes": [["top", "the source: February totals", "sand"]]},
                {"say": "Then it corrects the totals board in one pass. Each line is matched, new, or gone from the source.",
                 "mark": ["board"], "move": [[LB, "msg", 0], [LB, "msg", 500]]},
                {"say": "Shop 1 goes from 6120 to 8620. Shop 2 goes away.",
                 "voice": "Shop one goes from six thousand one hundred twenty to eight thousand six hundred twenty. Shop two goes away.",
                 "mark": ["board"], "set": {"board": {"rows": ["!1: 8620", "4: ok", "7: ok", ""]}},
                 "notes": [["top", "BY SOURCE: shop 2 out, its payment failed", "plain"]]},
                {"say": "Shop 3 comes in with 275. In the code, this is one `MERGE`.",
                 "voice": "Shop three comes in with two hundred seventy-five. In the code, this is one merge.",
                 "mark": ["board"], "set": {"board": BOARD_NEW},
                 "notes": [["top", "NOT MATCHED: insert 3 with 275", "mint"]]},
                {"say": "Without a month condition, it also deletes the two January rows. What if two night jobs start together?",
                 "mark": ["board"],
                 "notes": [["left", "no month check: January deleted", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: two MERGEs collide; ON CONFLICT waits; back to the first scene
            "part": 5,
            "title": "Two MERGEs of shop 3 collide; ON CONFLICT waits, then updates",
            "chips": ["`MERGE` for one job, `ON CONFLICT` for a queue", "B fails after 1.5 s with 23505; the upsert: `INSERT 0 1`",
                      "Two runs at once: take a lock, or catch 23505"],
            "callout": ["next", "Rule", "Use ON CONFLICT for messages that arrive together, and MERGE for one job at a time."],
            "show": ALL,
            "set": {"rail": {"orders": ["12", "13", "17", "20"]}, "bin": {"ticket": None}, "board": BOARD_OLD,
                    "note": {"title": "slip 20", "rows": ["succeeded", "", ""], "color": "#9fd3f0"}},
            "links": {RN: "hide", RB: "hide"},
            "beats": [
                {"say": "One night, Leo and Mia both start the job. Each sees no line for shop 3, so each adds it.",
                 "voice": "One night, Leo and Mia both start the job. Each sees no line for shop three, so each adds it.",
                 "mark": ["leo", "mia"], "move": [[LB, "msg", 0], [MB, "msg", 300]]},
                {"say": "Mia waits for the line of Leo. Leo commits, and Mia fails with a duplicate-key error.",
                 "voice": "Mia waits for the line of Leo. Leo commits, and Mia fails with a duplicate key error.",
                 "mark": ["mia"], "set": {"board": {"rows": ["1: 6120", "2: old", "!3: 275", "4: ok"]}},
                 "move": [[MB, "kill", 0, "back"]],
                 "notes": [["right", "MERGE: 23505 after 1.5 s", "danger"]]},
                {"say": "MERGE chooses its action before the write, and nothing in it looks again.",
                 "voice": "Merge chooses its action before the write, and nothing in it looks again.",
                 "mark": ["board"]},
                {"say": "With `ON CONFLICT DO UPDATE`, Mia waits, then updates the line. The board holds one line for shop 3.",
                 "voice": "With on conflict do update, Mia waits, then updates the line. The board holds one line for shop three.",
                 "mark": ["board"], "move": [[MB, "msg", 0]],
                 "notes": [["right", "ON CONFLICT: INSERT 0 1, one row", "mint"]]},
                {"say": "Next morning, Ivy orders again, and the copy goes in the bin. Where does your worker check, then insert?",
                 "mark": ["ivy"], "set": {"bin": {"ticket": "17"}}, "move": [[RB, "empty", 0]],
                 "notes": [["top", "where does your worker check, then insert?", "mint"]]},
            ],
        },
    ],
}
