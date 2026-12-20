"""The stage of lesson os-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the auth service of your bank at the morning peak. Each login is one 4 KB record in auth.log, and the
   caller hears "saved".
2. The people: Anna runs the auth service (the program). It works like a Kafka producer: a record goes into a buffer
   in RAM (the page cache), and Ben, the sender at the back (the flusher threads), takes it to the broker log later
   (the disk).
3. The stake: Anna says "saved" when write() returns. A power cut before Ben comes back loses records that the
   callers think are safe.
4. The search: one record, from near. When write() returns, where is it? In the buffer, dirty, and not on the disk.
5. The first fix: wait for the disk after each record (future.get() on each send, fsync in the kernel). It is safe,
   and it costs 233 to 341 us a record, about 300 times a plain write: about 3000 records a second for one log.
6. The turn: collect the records that arrive during one force, and force once for all of them (linger.ms, group
   commit): about 330 us down to about 14 us a record. The limit: one file is not a stream. To replace routing.json,
   write a copy, force it, rename it, force the folder.
7. The return: the next morning peak, the power fails again, and each caller who heard "saved" still has a login on
   the disk. In your code: where do you say "saved", and which force comes before it?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson (`analogy` of
the record), a Kafka producer, told as a desk: send() puts the record in the buffer, future.get() waits for the broker,
linger.ms batches. The broker log is a Ledger, the course picture of a durable log on disk. The picture breaks at a
crash of the program, and the stage keeps to a power cut, where the picture and the kernel agree.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The buffer is on the centre line at the back, at [-6, 6].
Anna's desk and the broker log are a mirror pair at the front, with links along u = -6 and v = 6. Ben stands at the
back right, behind the link to the broker log, and the file routing.json is his mirror at the back left. The callers stand in front of Anna, on a link
along v = -10, and the stopwatch is their mirror in front of the broker log.
"""

A_T, T_L, C_A = "at", "tl", "ca"   # Anna to the buffer, the buffer to the broker log, the callers to Anna

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. A tray of letters in the middle is a buffer in RAM. Anna sits at a desk at the "
           "left front, and an open log book, the broker log, lies at the right front. Ben stands at the back left, and "
           "a form on a clipboard, routing.json, stands at the back right. A stopwatch stands behind the tray, and a "
           "group of callers waits at the front.",
    "legend": [["a record that goes in", "req"], ["pages that go to the disk", "write"],
               ["bytes or an answer that come back", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 420]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-240, 160], "phone": [0, 124]},
        "right": {"wide": [240, 160], "phone": [0, 154]},
    },
    "things": {
        "tray": {"kind": "LetterTray", "at": [-6, 6], "phone": [-6, 6], "name": "Buffer in RAM", "opts": {"letters": 0}},
        "anna": {"kind": "ServiceDesk", "at": [-6, -10], "phone": [-6, -1], "name": "Anna, auth",
                 "opts": {"sign": "auth", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "log": {"kind": "Ledger", "at": [10, 6], "phone": [1, 6], "name": "Broker log",
                "opts": {"rows": 4, "fresh": False}},
        "ben": {"kind": "Person", "at": [0, 12], "phone": [-4, 12], "name": "Ben, sender", "tag": "over",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "file": {"kind": "Form", "at": [-12, 0], "phone": [-12, 4], "name": "routing.json", "tag": "over"},
        "watch": {"kind": "Stopwatch", "at": [10, -2], "phone": [4, 2], "opts": {"value": .1}},
        "crowd": {"kind": "Crowd", "at": [2, -10], "phone": [1, -1], "name": "Callers",
                  "opts": {"people": 6, "face": "left"}},
    },
    "links": {
        A_T: ["anna", "tray", {"heads": "both"}],
        T_L: ["tray", "log", {"heads": "both"}],
        C_A: ["crowd", "anna", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the page cache serves the second read
            "part": 0,
            "title": "The second read stops at the buffer in RAM, not at the disk",
            "chips": ["`cat` of one 512 MB file, two times", "Cold 0.10 to 0.13 s, warm 0.023 to 0.027 s",
                      "The cache counts in the memory of the pod"],
            "show": ["tray", "anna", "log", "ben", "file"],
            "links": {C_A: "hide"},
            "beats": [
                {"say": "Morning peak at your bank: Anna runs the auth service. Each caller hears that the login is saved.",
                 "mark": ["anna"],
                 "notes": [["top", "your auth service at the morning peak", "sand"]]},
                {"say": "First, Anna reads a 512 MB file from the disk. That cold read takes 0.10 to 0.13 s.",
                 "voice": "First, Anna reads a half gigabyte file from the disk. That cold read takes about a tenth of a second.",
                 "mark": ["log"], "set": {"tray": {"letters": 3}},
                 "move": [[T_L, "back", 0, "back"], [A_T, "back", 900, "back"]],
                 "notes": [["right", "cold read: 0.10 to 0.13 s", "plain"]]},
                {"say": "The second read stops at the buffer, in 0.023 to 0.027 s. In the kernel, this buffer is the page cache.",
                 "voice": "The second read stops at the buffer, in about twenty-five milliseconds. In the kernel, this buffer is the page cache.",
                 "mark": ["tray"], "move": [[A_T, "back", 0, "back"]],
                 "notes": [["left", "warm read: 0.023 to 0.027 s", "mint"]]},
                {"say": "Her pod counts the cache too: its `file` line grew to 536891392 bytes.",
                 "voice": "Her pod counts the cache too: its file line grew to about half a gigabyte.",
                 "mark": ["tray"],
                 "notes": [["top", "the pod looks full, and owns little", "danger"]]},
                {"say": "So the buffer keeps what Anna reads. What does it do with what she writes?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 2, part 2: write() returns at the buffer, and writeback comes later
            "part": 1,
            "title": "write() returns at the buffer, and the disk gets the page later",
            "chips": ["`write()` into the page cache", "`file_dirty` fell to 0 after 5 to 20 s",
                      "A power cut loses each dirty page"],
            "show": ["tray", "anna", "log", "ben", "file"],
            "set": {"tray": {"letters": 0}},
            "links": {C_A: "hide"},
            "beats": [
                {"say": "Each login goes to `auth.log` with `write()`. Like `send()` of a Kafka producer, it returns at the buffer.",
                 "voice": "Each login goes to the auth log with write. Like send on a Kafka producer, it returns at the buffer.",
                 "mark": ["anna"], "set": {"tray": {"letters": 2}}, "move": [[A_T, "req", 0]],
                 "notes": [["left", "write(): about a microsecond", "plain"]]},
                {"say": "The page is now dirty, newer than the disk. Anna tells the caller: saved.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}},
                 "notes": [["top", "a dirty page: only in RAM", "plain"]]},
                {"say": "Ben, the sender, is the flusher of the kernel. He writes each page older than 30 s.",
                 "voice": "Ben, the sender, is the flusher of the kernel. He writes each page older than thirty seconds.",
                 "mark": ["ben"],
                 "notes": [["left", "the flusher: pages older than 30 s", "sand"]]},
                {"say": "In the lab box, 64 MB of dirty pages reached the disk after 5 to 20 s.",
                 "voice": "In the lab box, sixty-four megabytes of dirty pages reached the disk after five to twenty seconds.",
                 "mark": ["log"], "set": {"tray": {"letters": 1}, "log": {"rows": 6, "fresh": True}},
                 "move": [[T_L, "write", 0], [T_L, "write", 700]],
                 "notes": [["right", "on the disk after 5 to 20 s", "mint"]]},
                {"say": "But a power cut before Ben comes back loses each dirty page. How can Anna wait for the disk?",
                 "mark": ["tray"], "set": {"tray": {"letters": 0}},
                 "notes": [["top", "power cut: the dirty pages are gone", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: fsync after each record is safe, and costs about 300 times a write
            "part": 2,
            "title": "A force after each record is safe, and costs 300 plain writes",
            "chips": ["`force(false)` after each record", "233 to 341 µs, against about 1 µs",
                      "A failed `fsync` means lost data"],
            "callout": ["warn", "Rule", "Force the file before you tell a caller that a record is saved."],
            "show": ["tray", "anna", "log", "ben", "file"],
            "set": {"tray": {"letters": 0}, "log": {"rows": 6, "fresh": False}},
            "links": {C_A: "hide"},
            "beats": [
                {"say": "So Anna waits after each record, as `future.get()` waits for the broker. In the kernel, that wait is `fsync`.",
                 "voice": "So Anna waits after each record, as future dot get waits for the broker. In the kernel, that wait is F sync.",
                 "mark": ["anna"], "set": {"anna": {"sleep": True}, "log": {"rows": 7, "fresh": True}},
                 "move": [[A_T, "req", 0], [T_L, "write", 500], [T_L, "back", 1300, "back"], [A_T, "back", 1900, "back"]]},
                {"say": "`fsync` returns only when the device reports that the data is stored. Now the word saved is true.",
                 "voice": "F sync returns only when the device reports that the data is stored. Now the word saved is true.",
                 "mark": ["log"], "set": {"anna": {"sleep": False}},
                 "notes": [["right", "the device reports: stored", "mint"]]},
                {"say": "A plain write cost about 1 µs. With a force after each record, one record cost 233 to 341 µs.",
                 "voice": "A plain write cost about one microsecond. With a force after each record, one record cost about three hundred microseconds.",
                 "mark": ["watch"], "add": ["watch"], "set": {"watch": {"value": .9}},
                 "notes": [["top", "233 to 341 µs for each record", "danger"]]},
                {"say": "And when `fsync` fails, the kernel can forget the pages. Treat that record as lost.",
                 "voice": "And when F sync fails, the kernel can forget the pages. Treat that record as lost.",
                 "mark": ["tray"]},
                {"say": "Meanwhile, the callers of the peak queue up in front of Anna.",
                 "mark": ["crowd"], "add": ["crowd"], "links": {C_A: "solid"},
                 "move": [[C_A, "req", 0], [C_A, "req", 400]]},
            ],
        },
        {   # chapter 4, part 4: group commit, one force for many records
            "part": 3,
            "title": "The callers who wait share one force, and a record costs less",
            "chips": ["Group commit: one force for many records", "About 330 µs down to about 14 µs",
                      "One caller at a time gains nothing"],
            "show": ["tray", "anna", "log", "ben", "file", "watch", "crowd"],
            "set": {"tray": {"letters": 0}, "log": {"rows": 7, "fresh": False}, "watch": {"value": .9}},
            "beats": [
                {"say": "A force took about 0.3 ms, so one log saves about 3000 records a second. The queue grows.",
                 "voice": "A force took about a third of a millisecond, so one log saves about three thousand records a second. The queue grows.",
                 "mark": ["crowd"], "move": [[C_A, "req", 0], [C_A, "req", 300], [C_A, "req", 600]]},
                {"say": "So Anna collects the records that arrive during one force, as `linger.ms` batches records.",
                 "voice": "So Anna collects the records that arrive during one force, as the linger setting batches records.",
                 "mark": ["tray"], "set": {"tray": {"letters": 3}}, "move": [[A_T, "req", 0], [A_T, "req", 300]]},
                {"say": "Then one force covers them all, and she answers each caller. That is group commit.",
                 "mark": ["anna"], "set": {"tray": {"letters": 0}, "log": {"rows": 10, "fresh": True}},
                 "move": [[T_L, "write", 0], [C_A, "back", 900, "back"]],
                 "notes": [["top", "group commit: one force, many answers", "mint"]]},
                {"say": "One force for each 100 records cut a record from about 330 µs to 14 µs.",
                 "voice": "One force for each hundred records cut a record from three hundred thirty to fourteen microseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .15}},
                 "notes": [["right", "about 330 µs down to about 14 µs", "mint"]]},
                {"say": "PostgreSQL does the same for its write-ahead log. But Anna must also replace one file, `routing.json`.",
                 "voice": "Postgres does the same for its write-ahead log. But Anna must also replace one file, the routing file.",
                 "mark": ["file"]},
            ],
        },
        {   # chapter 5, part 5: the safe replace, and back to the morning peak
            "part": 4,
            "title": "Copy, force, rename, force the folder: a crash leaves one file",
            "chips": ["`routing.json.tmp`, `fsync`, `rename()`", "A crash leaves the old file or the new one",
                      "`O_TRUNC` can leave an empty file"],
            "callout": ["insight", "Rule", "Write a copy, force it, rename it, and force the folder."],
            "show": ["tray", "anna", "log", "ben", "file", "watch", "crowd"],
            "set": {"tray": {"letters": 0}, "log": {"rows": 10, "fresh": False}, "watch": {"value": .15}},
            "beats": [
                {"say": "The tempting way empties `routing.json` and writes it again. A power cut in between leaves an empty file.",
                 "voice": "The tempting way empties the routing file and writes it again. A power cut in between leaves an empty file.",
                 "mark": ["file"], "set": {"file": {"rows": []}},
                 "notes": [["top", "the zero-length problem", "danger"]]},
                {"say": "So Anna writes a copy, `routing.json.tmp`, and forces it. The old file stays.",
                 "voice": "So Anna writes a copy under a temporary name, and forces it. The old file stays.",
                 "mark": ["tray"], "set": {"file": {"rows": [{}, {}, {}, {"short": True}]}}, "move": [[A_T, "req", 0], [T_L, "write", 700]],
                 "notes": [["left", "1. copy  2. fsync", "plain"]]},
                {"say": "Then `rename()` swaps the name, and a force of the folder stores the new name.",
                 "voice": "Then rename swaps the name, and a force of the folder stores the new name.",
                 "mark": ["file"], "set": {"file": {"rows": [{"mark": "ok"}, {"mark": "ok"}, {"mark": "ok"}]}},
                 "notes": [["right", "3. rename()  4. fsync the folder", "mint"]]},
                {"say": "At the next peak, the power fails again. Each caller who heard saved still has a login on the disk.",
                 "mark": ["log"],
                 "notes": [["top", "each saved login is on the disk", "mint"]]},
                {"say": "In your code, where do you say saved, and which force comes before it?",
                 "mark": ["anna"]},
            ],
        },
    ],
}
