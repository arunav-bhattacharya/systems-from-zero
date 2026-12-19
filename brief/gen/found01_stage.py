"""The stage of lesson found-01: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your café, at the till. Each card payment goes on the next empty line of the notebook by the till.
2. The people: Anna, who owns the café and answers the questions of support, and Nina, the analyst.
3. The stake: to find one payment, Anna reads from the top: 44 to 50 ms. At 200 questions a second, that is 9.2
   seconds of reading for each second.
4. The search: one question, from near. Each search starts again at the first line.
5. The first fix: copies by the till, an index at the back and a sticky note with the balance. They are fast, but the
   message of a refund of 40.00 is lost, and the note says 4900 against 900.
6. The turn: the notebook is the record. Clear a wrong copy and replay the notebook. The questions about the full
   history go to a separate copy in columns (a warehouse, a lake, a lakehouse), so the till stays fast.
7. The return: the next morning the till is fast, and the sticky note agrees with the notebook. In your code: which
   store can you not rebuild?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the notebook is the picture that the
course uses for a log that only grows (the write-ahead log, the decision log), and the analogy of this lesson adds the
index at the back and the sticky note (a cache). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line, with four links: to
the sticky note (u = -4, left) and the index (v = 4, right), a mirror pair, and to Nina (v = 4) and her copy (u = -4)
at the back, a second mirror pair. The till is on the centre line at the front, with links to the sticky note and the
index. Anna stands between the notebook and the till.
"""

TI, TS, BS, BI, BN, BC = "ti", "ts", "bs", "bi", "bn", "bc"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric café counter. An open notebook lies in the middle, and Anna stands in front of it. A till "
           "stands at the front. A sticky note with the balance stands on the left, and an index card on the right. "
           "At the back, Nina the analyst stands on the left, and her copy, a table in columns, is on the right.",
    "legend": [["a question from the till", "req"], ["an answer", "back"], ["a message to a copy", "msg"],
               ["a read of each line", "heavy"], ["a question that waits", "slow"]],
    "view": {"wide": [-350, -190, 700, 384], "phone": [-170, -240, 340, 390]},
    "slots": {
        "top": {"wide": [0, -168], "phone": [0, -224]},
        "left": {"wide": [-215, 172], "phone": [0, 100]},
        "right": {"wide": [215, 172], "phone": [0, 128]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-4, 4], "phone": [-7, 7], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 7, "fresh": False}},
        "anna": {"kind": "Person", "at": [0, 0], "phone": [-3, 3], "name": "Anna",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "till": {"kind": "Till", "at": [7, -7], "phone": [1, -1], "name": "Till"},
        "sticky": {"kind": "StickyNote", "at": [-4, -7], "phone": [-7, -1], "name": "Sticky note",
                   "opts": {"total": "4900"}},
        "index": {"kind": "NoteCard", "at": [7, 4], "phone": [1, 7], "name": "Index",
                  "opts": {"title": "index", "rows": ["id → line", "id → line", "id → line"]}},
        "nina": {"kind": "Person", "at": [-11, 4], "phone": [-14, 7], "name": "Nina", "tag": "over",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "deep",
                          "hair": "#1f1a17"}},
        "copy": {"kind": "Table", "at": [-4, 11], "phone": [-7, 14], "name": "Nina's copy",
                 "opts": {"rows": 3, "cols": 4}},
    },
    "links": {
        TI: ["till", "index", {"heads": "both"}],
        TS: ["till", "sticky", {"heads": "both"}],
        BS: ["book", "sticky", {"heads": "end"}],
        BI: ["book", "index", {"heads": "end"}],
        BN: ["book", "nina", {"heads": "end"}],
        BC: ["book", "copy", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one file, a slow search, and the index
            "part": 0,
            "title": "A search reads the notebook from the top, and an index fixes it",
            "chips": ["`payments.log`: one line for each payment", "Search 44 to 50 ms; index lookup 1.2 to 1.4 µs",
                      "The index costs memory and a read at each restart"],
            "show": ["book", "anna", "till", "sticky", "index"],
            "links": {BN: "hide", BC: "hide"},
            "set": {"sticky": {"total": "4900"}},
            "beats": [
                {"say": "Each card payment at your café goes on the next line of the notebook.",
                 "mark": ["book"],
                 "notes": [["top", "the notebook: one line for each payment", "sand"]]},
                {"say": "Support asks about one payment, so Anna reads from the top.",
                 "mark": ["anna"]},
                {"say": "With 1,000,000 payments, a search takes 44 to 50 ms. 200 questions a second need 9.2 seconds of reading each second.",
                 "voice": "With one million payments, a search takes forty-four to fifty milliseconds. Two hundred questions a second need nine point two seconds of reading each second.",
                 "mark": ["book"],
                 "notes": [["top", "200 questions: 9.2 s of reading each second", "danger"]]},
                {"say": "So Anna keeps an index at the back. A lookup takes 1.2 to 1.4 µs.",
                 "voice": "So Anna keeps an index at the back. A lookup takes about one microsecond.",
                 "mark": ["index"], "move": [[TI, "req", 0], [TI, "back", 900, "back"]],
                 "notes": [["right", "a lookup: 1.2 to 1.4 µs", "mint"]]},
                {"say": "In the code, the notebook is `payments.log`, and the sticky note with the balance is a cache. Which copy can Anna lose?",
                 "voice": "In the code, the notebook is payments dot log, and the sticky note with the balance is a cache. Which copy can Anna lose?",
                 "mark": ["sticky"], "move": [[TS, "req", 0], [TS, "back", 900, "back"]],
                 "notes": [["left", "the sticky note: a cache", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: the record and the derived copies; the lost message and the rebuild
            "part": 1,
            "title": "The refund reaches the notebook, but the sticky note keeps 4900",
            "chips": ["Record: `payments.log`; derived: index, cache, views", "The cache says 4900, the log says 900",
                      "A lost message, and no error"],
            "callout": ["insight", "Rule", "Write the record first. Rebuild a wrong copy from the record."],
            "show": ["book", "anna", "till", "sticky", "index"],
            "links": {BN: "hide", BC: "hide"},
            "set": {"sticky": {"total": "4900"}},
            "beats": [
                {"say": "Anna asks of each store: if it is lost, can I get it back?",
                 "mark": ["sticky", "index"]},
                {"say": "Yes for the copies, and no for the notebook. In the code, it is the system of record, and each copy is derived data.",
                 "mark": ["book"],
                 "notes": [["top", "the record: the notebook; derived: each copy", "sand"]]},
                {"say": "A refund of 40.00 goes into the notebook, and its message to the note is lost.",
                 "voice": "A refund of forty goes into the notebook, and its message to the note is lost.",
                 "mark": ["book"], "set": {"book": {"rows": 8, "fresh": True}}, "move": [[BS, "msg", 0]],
                 "notes": [["left", "the message is lost", "danger"]]},
                {"say": "The note still says 4900 cents, and the notebook says 900, with no error.",
                 "voice": "The note still says forty-nine hundred cents, and the notebook says nine hundred, with no error.",
                 "mark": ["sticky"], "set": {"book": {"rows": 8, "fresh": True}, "sticky": {"total": "4900", "bad": True}},
                 "notes": [["left", "the cache: 4900; the log: 900", "danger"]]},
                {"say": "Anna replays the notebook into a clean note: 900. Then Nina, the analyst, asks about two years.",
                 "voice": "Anna replays the notebook into a clean note: nine hundred. Then Nina, the analyst, asks about two years.",
                 "mark": ["sticky"], "set": {"book": {"rows": 8, "fresh": False}, "sticky": {"total": "900", "fresh": True}},
                 "move": [[BS, "heavy", 0]],
                 "notes": [["left", "rebuilt from the record: 900", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: operational and analytical work; the scan slows the till; a copy in columns
            "part": 2,
            "title": "Nina's scan slows the till, so she gets a copy in columns",
            "chips": ["A lookup by key, and a scan of each line", "Rows 5.2 to 7.2 ms; columns 3.1 to 3.5 ms",
                      "A scan on the payments database slows payments"],
            "show": ["book", "anna", "till", "sticky", "index", "nina"],
            "set": {"book": {"rows": 8, "fresh": False}, "sticky": {"total": "900"}},
            "links": {BC: "hide"},
            "beats": [
                {"say": "The card reader asks thousands of times a second: did `pay-0412233` go through?",
                 "voice": "The card reader asks thousands of times a second: did this payment go through?",
                 "mark": ["till"], "move": [[TI, "req", 0], [TI, "back", 900, "back"]],
                 "notes": [["right", "one record, by its key", "plain"]]},
                {"say": "Nina asks about refunds over two years. Her question reads each line, but only three fields.",
                 "mark": ["nina"],
                 "notes": [["top", "the full history, three fields of each line", "plain"]]},
                {"say": "On the notebook, it takes disk and memory from the till. Payments get slower.",
                 "mark": ["till"], "move": [[BN, "heavy", 0], [TI, "slow", 300], [TI, "back", 2000, "back"]],
                 "notes": [["right", "payments get slower", "danger"]]},
                {"say": "Nina gets her own copy, with each field in its own column. There it takes 3.1 to 3.5 ms, against 5.2 to 7.2 ms in rows.",
                 "voice": "Nina gets her own copy, with each field in its own column. There it takes about three milliseconds, against five to seven in rows.",
                 "mark": ["copy"], "add": ["copy"], "links": {BC: "solid"}, "move": [[BC, "heavy", 0]],
                 "notes": [["top", "columns: 3.1 to 3.5 ms; rows: 5.2 to 7.2 ms", "mint"]]},
                {"say": "In the code, the till does operational work, and Nina does analytical work. Where does her copy live?",
                 "mark": ["till", "nina"]},
            ],
        },
        {   # chapter 4, part 4: warehouse, lake, lakehouse; back to the till
            "part": 3,
            "title": "The copy moves to a lakehouse, and each reader sees one version",
            "chips": ["ETL to a warehouse; Iceberg or Delta Lake on a lake", "One atomic swap of the table pointer",
                      "A folder of files can show half of an update"],
            "show": ["book", "anna", "till", "sticky", "index", "nina", "copy"],
            "set": {"book": {"rows": 8, "fresh": False}, "sticky": {"total": "900"}},
            "beats": [
                {"say": "Each night, Nina's copy fills from the notebook and other records. In the code, that is ETL into a warehouse.",
                 "voice": "Each night, Nina's copy fills from the notebook and other records. In the code, that is E T L into a warehouse.",
                 "mark": ["copy"], "move": [[BC, "heavy", 0]],
                 "notes": [["top", "a warehouse: one big materialized view", "plain"]]},
                {"say": "A lake keeps files, but a folder of files is not a table. A reader can see half an update.",
                 "mark": ["copy"], "set": {"copy": {"status": ["ok", "bad", "ok"]}},
                 "notes": [["top", "a folder of files: half of an update", "danger"]]},
                {"say": "A lakehouse adds metadata: one atomic swap moves the table pointer to the new version.",
                 "mark": ["copy"], "set": {"copy": {"status": ["ok", "ok", "ok"]}},
                 "notes": [["top", "a reader sees the old version or the new one", "mint"]]},
                {"say": "The payment itself is still decided in the notebook.",
                 "mark": ["book"]},
                {"say": "Next morning, the till is fast, and the note agrees with the notebook. Which store in your code can you not rebuild?",
                 "mark": ["sticky"], "move": [[TS, "req", 0], [TS, "back", 900, "back"]],
                 "notes": [["top", "which store in your code is the record?", "mint"]]},
            ],
        },
    ],
}
