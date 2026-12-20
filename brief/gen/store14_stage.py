"""The stage of lesson store-14: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/store14.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the post office of your payments database, PostgreSQL. Each connection of your service is one clerk at
   one window, with one server process behind it.
2. The people: Ben, who carries the requests of the payments service, and Mia, who runs the office (the settings,
   the list at the door, the roles).
3. The stake: at the busy hour, each request opens a new window and pays a fork and a login. At 100 windows, the
   door says too many clients.
4. The search: one connection, from near: the postmaster forks a clerk, the guard reads the list at the door from the
   top, and the role says what the clerk may do.
5. The first fix: raise the cap to 2,000 windows. The error goes, and 2,000 processes fight for the same CPU cores.
   Earlier plain fixes fail too: a reload for a restart setting, and a reject line that misses the socket and IPv6.
6. The turn: keep a few windows open and busy, with PgBouncer as one queue in front of them. Narrow lines first at
   the door, and a login role with only its verbs.
7. The return: the next busy hour, Ben waits in one short queue, and each window stays busy. In your code: how many
   connections do all your pools hold together?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the post office of the lesson on JDBC
(sql-10), one clerk at one window with one server process behind it, as the note brief/retrofit/store-14.md names it.
Added for this lesson: the guard with the list at the door is pg_hba.conf, and PgBouncer is one queue in front of a few
windows (the waiting room of sql-10, the same picture for a queue). Each number of the stage is a number of the lesson
text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The postmaster (the server rack) and the windows are on
the centre line. The guard at the door (left, link along u = -2) and the settings card (right, link along v = 2) are
a mirror pair. Ben (link to the door along u = -2) and Mia (link to the card along v = 2) are a mirror pair in front.
The role card (step 4) and the queue of PgBouncer (step 5) take one place on the centre line at the front.
"""

BD, DW, MC, CW = "bd", "dw", "mc", "cw"   # Ben-door, door-windows, Mia-card, card-windows

ALL = ["server", "windows", "door", "ben", "card", "mia"]
CARD0 = {"title": "auto.conf", "rows": ["", "", ""], "color": "#9fd3f0"}
CARD1 = {"title": "auto.conf", "rows": ["16MB", "256MB", ""], "color": "#9fd3f0"}
ROLE0 = {"title": "role", "rows": ["superuser", "", ""], "color": "#f5c95c", "mark": "bad"}
ROLE1 = {"title": "role", "rows": ["SELECT", "INSERT", "UPDATE"], "color": "#b9e0a5", "mark": "ok"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office. A row of clerks at their windows stands in the middle, and the server rack of "
           "the postmaster stands behind it. A guard stands at a door on the left, with Ben in front of it. A settings "
           "card stands on the right, with Mia in front of it.",
    "legend": [["a request that comes in", "req"], ["an answer", "back"], ["a change to the settings", "write"],
               ["a refusal", "kill"]],
    "view": {"wide": [-350, -176, 700, 440], "phone": [-170, -266, 340, 560]},
    "slots": {
        "top": {"wide": [0, -158], "phone": [0, -248]},
        "left": {"wide": [-215, 244], "phone": [0, 236]},
        "right": {"wide": [215, 244], "phone": [0, 266]},
    },
    "things": {
        "server": {"kind": "Server", "at": [-7, 7], "phone": [-10, 10], "name": "Postmaster"},
        "windows": {"kind": "ClerkRow", "at": [-2, 2], "phone": [-4, 4], "name": "Windows", "opts": {"n": 0}},
        "door": {"kind": "CurtainDoor", "at": [-2, -6], "phone": [-4, -2], "name": "Door guard",
                 "opts": {"open": True}},
        "ben": {"kind": "Person", "at": [-2, -12], "phone": [-4, -6], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "book", "skin": "light",
                         "hair": "#a0703c"}},
        "card": {"kind": "NoteCard", "at": [6, 2], "phone": [2, 4], "name": "Settings", "opts": CARD0},
        "mia": {"kind": "Person", "at": [12, 2], "phone": [7, 4], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "role": {"kind": "NoteCard", "at": [8, -8], "phone": [6, -6], "name": "Ben's role", "opts": ROLE0},
        "room": {"kind": "ChairRoom", "at": [8, -8], "phone": [7, -7], "name": "PgBouncer queue", "opts": {"n": 0}},
    },
    "links": {
        BD: ["ben", "door", {"heads": "end"}],
        DW: ["door", "windows", {"heads": "both"}],
        MC: ["mia", "card", {"heads": "end"}],
        CW: ["card", "windows", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one process for each connection
            "part": 0,
            "title": "Each new client gets its own process",
            "chips": ["`ps` in the container, `pg_stat_activity`", "Nine processes, then 2 more with parent 1",
                      "Each backend costs its own memory"],
            "show": ALL,
            "set": {"windows": {"n": 0}, "card": CARD0},
            "links": {MC: "hide", CW: "hide"},
            "beats": [
                {"say": "Your payments service talks to PostgreSQL through a post office. Ben carries each request of the service.",
                 "voice": "Your payments service talks to Postgres through a post office. Ben carries each request of the service.",
                 "mark": ["ben"],
                 "notes": [["top", "one connection: one clerk at one window", "sand"]]},
                {"say": "Before any client comes, nine processes run. Process 1, the postmaster, listens at the back.",
                 "voice": "Before any client comes, nine processes run. Process one, the postmaster, listens at the back.",
                 "mark": ["server"],
                 "notes": [["right", "nine processes before any client", "plain"]]},
                {"say": "Ben opens two windows. The postmaster forks one clerk for each, and both have parent 1.",
                 "voice": "Ben opens two windows. The postmaster forks one clerk for each, and both have parent one.",
                 "mark": ["windows"], "set": {"windows": {"n": 2}},
                 "move": [[BD, "req", 0], [DW, "req", 700]],
                 "notes": [["top", "fork(): one backend for each client", "plain"]]},
                {"say": "In the code, each window is a backend. An idle one keeps about 2.7 MB of its own memory.",
                 "voice": "In the code, each window is a backend. An idle one keeps about two point seven megabytes of its own memory.",
                 "mark": ["windows"],
                 "notes": [["left", "an idle backend: about 2.7 MB", "plain"]]},
                {"say": "The office has room for 100 windows by default. Who changes that number, and when does a change apply?",
                 "voice": "The office has room for one hundred windows by default. Who changes that number, and when does a change apply?",
                 "mark": ["windows"],
                 "notes": [["right", "max_connections: 100", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the data folder, reload or restart
            "part": 1,
            "title": "A reload misses the shared buffers",
            "chips": ["`ALTER SYSTEM`, then `pg_reload_conf()`", "`work_mem` is 16MB after the reload",
                      "`shared_buffers` waits for a restart"],
            "show": ALL,
            "set": {"windows": {"n": 2}, "card": CARD0},
            "links": {CW: "dashed"},
            "beats": [
                {"say": "Mia runs the office from one data folder. `ALTER SYSTEM` writes her changes to `postgresql.auto.conf`.",
                 "voice": "Mia runs the office from one data folder. Alter system writes her changes to the auto conf file.",
                 "mark": ["mia"], "move": [[MC, "write", 0]],
                 "notes": [["top", "ALTER SYSTEM: postgresql.auto.conf", "sand"]]},
                {"say": "She raises `work_mem` to 16MB and `shared_buffers` to 256MB, then reloads.",
                 "voice": "She raises work mem to sixteen megabytes and shared buffers to two hundred fifty-six, then reloads.",
                 "mark": ["card"], "set": {"card": CARD1}, "move": [[CW, "write", 0]]},
                {"say": "After the reload, `work_mem` is 16MB. But `shared_buffers` still shows 128MB.",
                 "voice": "After the reload, work mem is sixteen megabytes. But shared buffers still shows one hundred twenty-eight.",
                 "mark": ["windows"],
                 "notes": [["left", "work_mem: 16MB, live", "mint"], ["right", "shared_buffers: still 128MB", "danger"]]},
                {"say": "In the code, the context of each setting says when it applies. A postmaster setting waits for a restart.",
                 "mark": ["server"],
                 "notes": [["top", "context postmaster: a restart", "plain"]]},
                {"say": "A restart drops each window, and then the shared buffers are 256MB. Who may come in after it?",
                 "voice": "A restart drops each window, and then the shared buffers are two hundred fifty-six megabytes. Who may come in after it?",
                 "mark": ["windows"], "set": {"windows": {"n": 0}},
                 "notes": [["right", "after the restart: 256MB", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: pg_hba.conf, the first match decides
            "part": 2,
            "title": "The first matching line decides",
            "chips": ["`pg_hba.conf` and `pg_hba_file_rules`", "A reject line for 127.0.0.1 stops 1 of 4",
                      "The socket and IPv6 walk past it"],
            "callout": ["warn", "Rule", "Put narrow lines first and a reject line last."],
            "show": ALL,
            "set": {"windows": {"n": 0}, "card": CARD1},
            "links": {MC: "hide", CW: "hide"},
            "beats": [
                {"say": "At the door, a guard reads a list from the top. The first line that fits decides.",
                 "mark": ["door"], "set": {"door": {"open": False}},
                 "notes": [["top", "pg_hba.conf: the list at the door", "sand"]]},
                {"say": "Mia puts a reject line at the top, for TCP from 127.0.0.1.",
                 "voice": "Mia puts a reject line at the top, for T C P from one two seven, zero, zero, one.",
                 "mark": ["door"],
                 "notes": [["left", "line 1: host course sfz 127.0.0.1/32 reject", "plain"]]},
                {"say": "Ben tries four ways in. TCP to `course` from that address fails, and the other three get in.",
                 "voice": "Ben tries four ways in. T C P to the course database from that address fails, and the other three get in.",
                 "mark": ["ben"], "set": {"windows": {"n": 3}},
                 "move": [[BD, "kill", 0], [BD, "req", 600], [DW, "req", 1100]],
                 "notes": [["left", "TCP from 127.0.0.1: rejected", "danger"]]},
                {"say": "The socket and `::1`, an IPv6 address, walk past the line. The line must cover all three.",
                 "voice": "The socket and an I P version six address walk past the line. The line must cover all three.",
                 "mark": ["windows"],
                 "notes": [["right", "the socket and ::1 get in", "danger"]]},
                {"say": "Once Ben is inside, what may he do at the window?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 4, part 4: roles, an owner and an app role
            "part": 3,
            "title": "The service gets only its three verbs",
            "chips": ["`GRANT SELECT, INSERT, UPDATE`", "A count of 37 works; DROP fails",
                      "A superuser can drop `payments`"],
            "show": ALL + ["role"],
            "set": {"windows": {"n": 2}, "card": CARD1, "role": ROLE0},
            "links": {MC: "hide", CW: "hide"},
            "beats": [
                {"say": "Ben logs in as `sfz`, a superuser. One bug or one SQL injection can drop `payments`.",
                 "voice": "Ben logs in as S F Z, a superuser. One bug or one S Q L injection can drop the payments table.",
                 "mark": ["role"],
                 "notes": [["top", "a superuser: no check applies", "danger"]]},
                {"say": "So Mia gives Ben a new role, `payments_app`, with three verbs: SELECT, INSERT and UPDATE.",
                 "voice": "So Mia gives Ben a new role, payments app, with three verbs: select, insert and update.",
                 "mark": ["role"], "set": {"role": ROLE1}},
                {"say": "A role with no login, `ledger_owner`, owns the tables. In the code, only the owner can drop a table.",
                 "voice": "A role with no login, ledger owner, owns the tables. In the code, only the owner can drop a table.",
                 "mark": ["mia"],
                 "notes": [["top", "ledger_owner owns, payments_app logs in", "sand"]]},
                {"say": "Ben counts 37 payments. A read of `customers` and a `DROP TABLE` both fail with a permission error.",
                 "voice": "Ben counts thirty-seven payments. A read of customers and a drop table both fail with a permission error.",
                 "mark": ["ben"], "move": [[BD, "req", 0], [DW, "req", 500], [DW, "back", 1100, "back"]],
                 "notes": [["left", "SELECT count(*): 37", "mint"], ["right", "DROP TABLE: must be owner", "danger"]]},
                {"say": "So each window is safe now. But what does each new window cost?",
                 "mark": ["windows"]},
            ],
        },
        {   # chapter 5, part 5: a connection costs a fork and a login; back to the first scene
            "part": 4,
            "title": "A new window costs a fork and a login",
            "chips": ["`pgbench -C`: a new connection each time", "Socket: 2,668 to 2,727 a second, not 76,398 to 91,003",
                      "A cap of 2,000: processes fight for the cores"],
            "callout": ["insight", "Rule", "Count the connections of all pools together."],
            "show": ALL + ["room"],
            "set": {"windows": {"n": 4}, "card": CARD1, "room": {"n": 0}},
            "links": {MC: "hide", CW: "hide"},
            "beats": [
                {"say": "Open windows did 76,398 to 91,003 transactions a second.",
                 "voice": "Open windows did seventy-six thousand three hundred ninety-eight to ninety-one thousand three transactions a second.",
                 "mark": ["windows"], "move": [[DW, "req", 0], [DW, "back", 400, "back"], [DW, "req", 800]],
                 "notes": [["left", "open windows: 76,398 to 91,003", "mint"]]},
                {"say": "A new window for each one did 2,668 to 2,727.",
                 "voice": "A new window for each one did two thousand six hundred sixty-eight to two thousand seven hundred twenty-seven.",
                 "mark": ["server"], "move": [[BD, "req", 0], [DW, "req", 600]],
                 "notes": [["right", "a new window each time: 2,668 to 2,727", "danger"]]},
                {"say": "A cap of 2,000 removes the error of too many clients. Then 2,000 processes fight for the same cores.",
                 "voice": "A cap of two thousand removes the error of too many clients. Then two thousand processes fight for the same cores.",
                 "mark": ["windows"], "set": {"windows": {"n": 8}},
                 "notes": [["top", "2,000 processes on the same cores", "danger"]]},
                {"say": "So Mia puts PgBouncer in front: one queue for a few windows. It breaks `SET` and `LISTEN`.",
                 "voice": "So Mia puts PgBouncer in front: one queue for a few windows. It breaks set and listen.",
                 "mark": ["room"], "set": {"windows": {"n": 4}, "room": {"n": 6}},
                 "notes": [["top", "PgBouncer: a few server connections", "sand"]]},
                {"say": "Next busy hour, Ben waits in one short queue. How many connections do all your pools hold?",
                 "mark": ["room"], "set": {"room": {"n": 2}},
                 "move": [[BD, "req", 0], [DW, "req", 600], [DW, "back", 1200, "back"]],
                 "notes": [["top", "your pools: how many connections in all?", "mint"]]},
            ],
        },
    ],
}
