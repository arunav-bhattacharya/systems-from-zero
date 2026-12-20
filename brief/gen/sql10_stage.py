"""The stage of lesson sql-10: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/sql10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the post office of your payments service (the post office of the lesson on latency), where each
   request of your app goes to a window with its forms.
2. The people: Ben, who carries the requests of your app, and Mia, whose code borrows windows. The clerks behind the
   windows have no names.
3. The stake: the payments page is slow, and PostgreSQL does almost nothing.
4. The search: one request, from near. A new window costs 5 round trips (4.6 to 5.5 ms); a form at an open window
   costs 0.12 to 0.15 ms.
5. The first fix: keep four windows open (a pool). It works, until Mia leaves with all four windows reserved, and
   the next customer waits 1009 ms for an error.
6. The turn: count the waits, not the work. Values go in a box of the form (parameters), a stack of forms goes over
   with no wait between them (a batch: 9 round trips, not 2,000), one form holds the loop (LATERAL: 1, not 9), and
   numbered change forms run one time (Flyway).
7. The return: the next morning Ben borrows an open window and hands over a stack. In your code: where does each
   connection go back?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the post office clerk of found-02 is
the course picture for one worker that serves one request at a time. One window is one connection with one server
process behind it, a form is a statement, the stamp is the answer, the open windows are the pool, and a stack of
forms is a batch. The waiting room is the queue of borrowers, the same picture as in found-02. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The server, the windows and the waiting room are on
the centre line. Ben (left) and Mia (right) are a mirror pair, each with a link to the windows. The lookup form and
the history card are a mirror pair at the back. The stack of forms and the dashboard are a mirror pair at the front,
with links to the windows.
"""

BW, MW, TW, WD = "bw", "mw", "tw", "wd"   # Ben to the windows, Mia to the windows, the stack to the windows, windows to the dashboard

ALL = ["server", "windows", "ben", "mia", "room", "form", "history", "tray", "dash"]
DASH = {"title": "dashboard", "rows": ["8 shops", "", ""], "color": "#9fd3f0"}
LOOK_PASTE = {"title": "lookup", "rows": ["name =", "'$name'", ""], "color": "#f5c95c"}
LOOK_BOX = {"title": "lookup", "rows": ["name =", "?", ""], "color": "#f5c95c"}
HIST = {"title": "history", "rows": ["V1 ok", "V2 ok", ""], "color": "#b9e0a5"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office. A row of clerks at their windows stands in the middle. The server rack "
           "stands behind it, and a waiting room with chairs stands in front of it. Ben stands on the left with a lookup form "
           "behind him, and Mia stands on the right with a history card behind her. A stack of forms and a dashboard "
           "card stand at the front, on the two sides of the waiting room.",
    "legend": [["a form: a statement", "req"], ["a stamp: an answer", "back"], ["a stack of forms: a batch", "heavy"],
               ["typed text that turns into SQL", "poison"], ["an error", "kill"]],
    "view": {"wide": [-350, -246, 700, 500], "phone": [-170, -262, 340, 600]},
    "slots": {
        "top": {"wide": [0, -226], "phone": [0, -242]},
        "left": {"wide": [-215, 226], "phone": [0, 292]},
        "right": {"wide": [215, 226], "phone": [0, 320]},
    },
    "things": {
        "server": {"kind": "Server", "at": [-8, 8], "phone": [-12, 12], "name": "PostgreSQL", "tag": "over"},
        "windows": {"kind": "ClerkRow", "at": [1, -1], "phone": [-3, 3], "name": "Windows", "opts": {"n": 1}},
        "ben": {"kind": "Person", "at": [-8, -1], "phone": [-10, 3], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "book", "skin": "light",
                         "hair": "#a0703c"}},
        "mia": {"kind": "Person", "at": [1, 8], "phone": [-3, 10], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "room": {"kind": "ChairRoom", "at": [11, -11], "phone": [5, -5], "name": "Waiting room", "opts": {"n": 0}},
        "form": {"kind": "NoteCard", "at": [-15, -1], "phone": [7, -14], "name": "Lookup form", "opts": LOOK_BOX},
        "history": {"kind": "NoteCard", "at": [1, 15], "phone": [14, -7], "name": "History card", "opts": HIST},
        "tray": {"kind": "LetterTray", "at": [1, -8], "phone": [-3, -4], "name": "Stack", "opts": {"letters": 1}},
        "dash": {"kind": "NoteCard", "at": [8, -1], "phone": [4, 3], "name": "Dashboard", "opts": DASH},
    },
    "links": {
        BW: ["ben", "windows", {"heads": "both"}],
        MW: ["mia", "windows", {"heads": "both"}],
        TW: ["tray", "windows", {"heads": "end"}],
        WD: ["windows", "dash", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a connection costs a login, and each statement a round trip
            "part": 0,
            "title": "A new window costs 5 round trips; a form at an open one, 1",
            "chips": ["`DriverManager.getConnection(...)`, then `SELECT 1`", "Connect 4.6 to 5.5 ms; a query 0.12 to 0.15 ms",
                      "A new connection for each request costs 31 to 44 queries"],
            "show": ALL,
            "links": {MW: "hide", TW: "hide", WD: "hide"},
            "beats": [
                {"say": "Your page is slow, but PostgreSQL does almost nothing. Ben carries each request to the post office.",
                 "voice": "Your page is slow, but Postgres does almost nothing. Ben carries each request to the post office.",
                 "mark": ["ben"],
                 "notes": [["top", "a slow page, and an idle database", "danger"]]},
                {"say": "Ben opens a new window each time, and a clerk checks an ID: 5 round trips.",
                 "voice": "Ben opens a new window each time, and a clerk checks an I D: five round trips.",
                 "mark": ["windows"],
                 "move": [[BW, "req", 0], [BW, "back", 500, "back"], [BW, "req", 1000], [BW, "back", 1500, "back"]],
                 "notes": [["left", "a new window: 5 round trips", "danger"]]},
                {"say": "That costs 4.6 to 5.5 ms. At an open window, one form takes 0.12 to 0.15 ms.",
                 "voice": "That costs four point six to five point five milliseconds. At an open window, one form takes zero point one two to zero point one five milliseconds.",
                 "mark": ["windows"], "move": [[BW, "req", 0], [BW, "back", 600, "back"]],
                 "notes": [["left", "connect: 4.6 to 5.5 ms", "danger"], ["right", "one form: 0.12 to 0.15 ms", "mint"]]},
                {"say": "In the code, the window is a JDBC connection.",
                 "voice": "In the code, the window is a J D B C connection.",
                 "mark": ["windows"],
                 "notes": [["top", "one connection, one server process", "sand"]]},
                {"say": "So an open window is 31 to 44 times cheaper. Why not keep windows open?",
                 "voice": "So an open window is thirty-one to forty-four times cheaper. Why not keep windows open?",
                 "mark": ["windows"],
                 "notes": [["top", "31 to 44 times cheaper", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: a small pool, and a leak that drains it
            "part": 1,
            "title": "Four open windows serve ten customers in three waves",
            "chips": ["HikariCP: borrow, then `close()` gives it back", "Waits of 2, 321 and 624 ms; a borrow 0.001 ms",
                      "A leak drains the pool: a timeout after 1004ms"],
            "callout": ["insight", "Rule", "Borrow inside use { }, so each path gives the window back."],
            "show": ALL,
            "set": {"windows": {"n": 4}},
            "links": {TW: "hide", WD: "hide"},
            "beats": [
                {"say": "So the post office keeps four windows open. A borrow takes 0.001 ms.",
                 "voice": "So the post office keeps four windows open. A borrow takes zero point zero zero one milliseconds.",
                 "mark": ["windows"],
                 "notes": [["top", "a pool of 4 open windows", "sand"]]},
                {"say": "Ten customers come at once, and each form takes 300 ms.",
                 "voice": "Ten customers come at once, and each form takes three hundred milliseconds.",
                 "mark": ["room"], "set": {"room": {"n": 6}},
                 "move": [[BW, "req", 0], [MW, "req", 200]],
                 "notes": [["top", "10 customers, 300 ms each", "plain"]]},
                {"say": "They go in three waves: 2, 321 and 624 ms of wait.",
                 "voice": "They go in three waves: two, three hundred twenty-one, and six hundred twenty-four milliseconds of wait.",
                 "mark": ["room"], "set": {"room": {"n": 2}},
                 "move": [[BW, "back", 0, "back"], [MW, "back", 300, "back"]],
                 "notes": [["left", "waits: 2, 321 and 624 ms", "plain"], ["right", "all ten done: 954 ms", "plain"]]},
                {"say": "Then Mia reserves all four windows and leaves. The next customer waits 1009 ms, then gets an error.",
                 "voice": "Then Mia reserves all four windows and leaves. The next customer waits one thousand nine milliseconds, then gets an error.",
                 "mark": ["mia"], "set": {"windows": {"idle": True}, "room": {"n": 1}},
                 "move": [[MW, "req", 0], [BW, "kill", 900, "back"]],
                 "notes": [["right", "a leak: timeout after 1009 ms", "danger"]]},
                {"say": "In the code, that is a leaked connection, and `use { }` gives it back. So what does Ben write on a form?",
                 "voice": "In the code, that is a leaked connection, and a use block gives it back. So what does Ben write on a form?",
                 "mark": ["windows"], "set": {"windows": {"idle": False}, "room": {"n": 0}},
                 "notes": [["top", "use { } gives it back on each path", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: parameters keep typed text out of the SQL
            "part": 2,
            "title": "A pasted name rewrites the form; a name in a box stays a name",
            "chips": ["`prepareStatement` with `?` and `setString`", "Pasted: all 8 shops; as a parameter: 0 rows",
                      "A table or column name cannot be a `?`"],
            "show": ALL,
            "set": {"windows": {"n": 4}, "form": LOOK_PASTE},
            "links": {MW: "hide", TW: "hide", WD: "hide"},
            "beats": [
                {"say": "Ben looks up a shop by name, and he writes the name into the sentence of the form.",
                 "mark": ["form"]},
                {"say": "The name `' OR '1'='1` makes the question true for each row. The clerk returns all 8 shops.",
                 "voice": "The name quote, or one equals one, makes the question true for each row. The clerk returns all eight shops.",
                 "mark": ["windows"], "move": [[BW, "poison", 0], [BW, "back", 900, "back"]],
                 "notes": [["left", "pasted: all 8 shops", "danger"]]},
                {"say": "That is SQL injection. So the form gets a separate box for the value.",
                 "voice": "That is S Q L injection. So the form gets a separate box for the value.",
                 "mark": ["form"], "set": {"form": LOOK_BOX}},
                {"say": "The clerk reads the form first, and the box after it. The same name now finds 0 rows.",
                 "voice": "The clerk reads the form first, and the box after it. The same name now finds zero rows.",
                 "mark": ["windows"], "move": [[BW, "req", 0], [BW, "back", 900, "back"]],
                 "notes": [["right", "in a box: 0 rows", "mint"]]},
                {"say": "In the code, the box is a `?` with `setString`. Then Ben brings 2,000 forms.",
                 "voice": "In the code, the box is a question mark with set string. Then Ben brings two thousand forms.",
                 "mark": ["form"],
                 "notes": [["top", "from run 5: a prepared statement, S_1", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: a batch sends 2,000 rows in 9 round trips
            "part": 3,
            "title": "A stack of 2,000 forms costs 9 waits, not 2,000",
            "chips": ["`addBatch()`, then one `executeBatch()`", "2,000 round trips and 317 to 331 ms, or 9 and 13 to 16 ms",
                      "With the rewrite, each row counts as -2"],
            "show": ALL,
            "set": {"windows": {"n": 4}},
            "links": {MW: "hide", WD: "hide"},
            "beats": [
                {"say": "Ben hands over one form and waits for its stamp, 2,000 times. It takes 317 to 331 ms.",
                 "voice": "Ben hands over one form and waits for its stamp, two thousand times. It takes three hundred seventeen to three hundred thirty-one milliseconds.",
                 "mark": ["ben"],
                 "move": [[BW, "req", 0], [BW, "back", 500, "back"], [BW, "req", 1000], [BW, "back", 1500, "back"]],
                 "notes": [["left", "a loop: 2,000 round trips", "danger"]]},
                {"say": "One transaction does not help: the 2,000 waits stay.",
                 "voice": "One transaction does not help: the two thousand waits stay.",
                 "mark": ["windows"],
                 "notes": [["left", "one transaction: 2,001 round trips", "danger"]]},
                {"say": "So Ben hands over a stack of forms, with no wait between them.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}}, "move": [[TW, "heavy", 0], [TW, "heavy", 400]]},
                {"say": "The clerk still stamps 2,000 forms, and Ben waits 9 times. The time falls to 13 to 16 ms.",
                 "voice": "The clerk still stamps two thousand forms, and Ben waits nine times. The time falls to thirteen to sixteen milliseconds.",
                 "mark": ["windows"], "set": {"tray": {"letters": 0}}, "move": [[BW, "back", 0, "back"]],
                 "notes": [["right", "a batch: 9 round trips, 13 to 16 ms", "mint"]]},
                {"say": "In the code, this is `addBatch` and `executeBatch`. But a page of 8 shops can hide 9 trips.",
                 "voice": "In the code, this is add batch and execute batch. But a page of eight shops can hide nine trips.",
                 "mark": ["dash"]},
            ],
        },
        {   # chapter 5, part 5: the N+1 queries that an ORM can hide
            "part": 4,
            "title": "The dashboard sends 9 queries for 8 shops; LATERAL sends 1",
            "chips": ["`LEFT JOIN LATERAL`, or `= ANY (?)`", "N+1: 9 round trips; LATERAL: 1",
                      "`rs.getLong` gives 0 for NULL"],
            "show": ALL,
            "set": {"windows": {"n": 4}, "tray": {"letters": 0}},
            "links": {MW: "hide", TW: "hide"},
            "beats": [
                {"say": "The shop dashboard needs the 8 shops and the last payment of each. Ben asks for the list first.",
                 "voice": "The shop dashboard needs the eight shops and the last payment of each. Ben asks for the list first.",
                 "mark": ["dash"], "move": [[BW, "req", 0], [WD, "back", 700]]},
                {"say": "Then he goes back for each shop. That makes 9 round trips, and each one looks fast.",
                 "voice": "Then he goes back for each shop. That makes nine round trips, and each one looks fast.",
                 "mark": ["ben"], "set": {"dash": {"rows": ["8 shops", "9 trips", ""]}},
                 "move": [[BW, "req", 0], [WD, "back", 500], [BW, "req", 1000], [WD, "back", 1500]],
                 "notes": [["left", "N+1: 9 round trips", "danger"]]},
                {"say": "In the code, a lazy ORM sends this loop for you. It is the N+1 pattern.",
                 "voice": "In the code, a lazy O R M sends this loop for you. It is the N plus one pattern.",
                 "mark": ["ben"]},
                {"say": "So Ben hands over one form that holds the loop: 1 round trip.",
                 "voice": "So Ben hands over one form that holds the loop: one round trip.",
                 "mark": ["dash"], "set": {"dash": {"rows": ["8 shops", "1 trip", ""]}},
                 "move": [[BW, "req", 0], [WD, "back", 700]],
                 "notes": [["right", "LATERAL: 1 round trip", "mint"]]},
                {"say": "That form is a `LEFT JOIN LATERAL`. Then the payouts table needs a new column.",
                 "voice": "That form is a left join lateral. Then the payouts table needs a new column.",
                 "mark": ["history"]},
            ],
        },
        {   # chapter 6, part 6: numbered migrations; back to the first scene
            "part": 5,
            "title": "Each numbered change runs one time, and an edited one is refused",
            "chips": ["Flyway: `V1__`, `V2__`, then `migrate()`", "2 applied, then 0; an edit: checksum mismatch",
                      "`NOT NULL` with no default fails on old rows"],
            "callout": ["warn", "Rule", "Never edit a migration that ran. Fix forward with a new version."],
            "show": ALL,
            "set": {"windows": {"n": 4}, "tray": {"letters": 1}, "dash": {"rows": ["8 shops", "1 trip", ""]}},
            "links": {MW: "hide", TW: "hide", WD: "hide"},
            "beats": [
                {"say": "Changes come as numbered forms, and a history card lists each form that ran.",
                 "mark": ["history"],
                 "notes": [["top", "flyway_schema_history: one row per version", "sand"]]},
                {"say": "The first run applies 2 changes, and the second applies 0. Then somebody edits form 2.",
                 "voice": "The first run applies two changes, and the second applies zero. Then somebody edits form two.",
                 "mark": ["history"], "set": {"history": {"rows": ["V1 ok", "V2 edited", ""], "mark": "bad"}}},
                {"say": "The checksums do not match, and Flyway stops the next run. In the code, fix forward with a V3.",
                 "voice": "The checksums do not match, and Flyway stops the next run. In the code, fix forward with a V three.",
                 "mark": ["history"],
                 "notes": [["right", "checksum mismatch for version 2", "danger"]]},
                {"say": "A `NOT NULL` column works on the empty test table but fails on a table with rows.",
                 "voice": "A not null column works on the empty test table but fails on a table with rows.",
                 "mark": ["server"], "set": {"history": {"rows": ["V1 ok", "V2 ok", "V3 new"], "mark": None}},
                 "notes": [["left", "contains null values: nothing is left", "danger"], ["right", "DEFAULT 'pending' fills 2 rows", "mint"]]},
                {"say": "Next morning, Ben borrows an open window and hands over a stack. Where does your code give each connection back?",
                 "mark": ["ben"], "set": {"tray": {"letters": 3}}, "move": [[TW, "heavy", 0]],
                 "notes": [["top", "where does your code give it back?", "mint"]]},
            ],
        },
    ],
}
