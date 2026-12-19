"""The stage of lesson txn-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/txn06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the post office of the lesson on how Redis executes commands (cache-02). Your payments app keeps the
   prepaid card `balance:7` there, with 100 on it.
2. The people: Rosa, the one clerk (the one thread of Redis), and two copies of your app, pod A and pod B, at two
   windows.
3. The stake: a coffee for 30 at pod A and fuel for 50 at pod B, at the same moment. The card pays 80, and the balance
   goes down by only 50.
4. The search: the forms at the two windows, from near: GET, GET, SET, SET. Between your GET and your SET, Rosa
   serves the other window.
5. The first fix: one form (DECRBY) loses nothing, but it has no floor (-10). A stack of forms (MULTI/EXEC) cannot
   decide, because a GET in the stack answers QUEUED.
6. The turn: WATCH marks the card, and EXEC runs nothing if anybody wrote it (check-and-set). Better: a Lua script, an
   instruction sheet that Rosa follows to the end, so the read, the test and the write are one command.
7. The return: the limits (a window that waits for each answer, one clerk), a pipeline and the hash slots of Redis
   Cluster; then the windows again: the coffee and the fuel both pay, and the card shows 20. In your code: where does
   a GET come before a SET of the same key?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the post office clerk of cache-02 is
the one thread of Redis. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Rosa at her counter is on the centre line, and the two
pods are a mirror pair with links along u = -4 and v = 4. The card tally and the script card stand behind them as a
mirror pair, the stack of forms is on the centre line in front of the counter, and the watch list and the hash slots
are a mirror pair at the front.
"""

A, B = "a", "b"     # pod A to Rosa, pod B to Rosa: "req" is a form (a command), "back" is its answer

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office. Rosa, the one clerk, stands behind a counter in the middle. Pod A waits at a "
           "window on the left and pod B at a window on the right. A paper tally with the card balance stands at the "
           "back left, and a script card at the back right. A tray of forms stands in front of the counter.",
    "legend": [["a form: one command", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, 148], "phone": [0, 104]},
        "right": {"wide": [218, 148], "phone": [0, 128]},
    },
    "things": {
        "rosa": {"kind": "PostCounter", "at": [-3, 3], "phone": [-6, 6], "name": "Rosa, the clerk",
                 "opts": {"parcel": False, "skin": "medium", "hair": "#2b211c", "bun": True}},
        "pa": {"kind": "Person", "at": [-3, -7], "phone": [-6, -2], "name": "Pod A",
               "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light",
                        "hair": "#5a3a24"}},
        "pb": {"kind": "Person", "at": [7, 3], "phone": [2, 6], "name": "Pod B",
               "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "deep",
                        "hair": "#1f1a17"}},
        "card": {"kind": "Tally", "at": [-10, 0], "phone": [-13, 5], "name": "balance:7", "tag": "over",
                 "opts": {"total": "100", "marks": 4}},
        "script": {"kind": "NoteCard", "at": [0, 10], "phone": None, "name": "Lua script", "tag": "over",
                   "opts": {"title": "script", "blank": True}},
        "stack": {"kind": "LetterTray", "at": [2, -2], "phone": [1, -1], "name": "Stack of forms",
                  "opts": {"letters": 3}},
        "watch": {"kind": "Form", "at": [-7, 3], "phone": None, "name": "Watch list", "tag": "over",
                  "opts": {"rows": [{}, {}, {}]}},
        "slots": {"kind": "Trays", "at": [7, -7], "phone": None, "name": "Hash slots",
                  "opts": {"bins": [{"n": 2}, {"n": 1}, {"n": 3}, {"n": 1}, {"n": 2}, {"n": 1}]}},
    },
    "links": {
        A: ["pa", "rosa", {"heads": "both"}],
        B: ["pb", "rosa", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one clerk, one form at a time, no locks; the card and the two pods
            "part": 0,
            "title": "One clerk does one form at a time, so no form needs a lock",
            "chips": ["Redis: one thread, `io_threads_active:0`", "1 waiting client: 24,420 to 25,445 SETs/s",
                      "A client that waits leaves the thread idle"],
            "show": ["rosa", "pa", "pb", "card"],
            "beats": [
                {"say": "Your payments app keeps its balances at the post office of Redis. One clerk, Rosa, serves each window in turn.",
                 "mark": ["rosa"],
                 "notes": [["top", "Rosa: the one thread of Redis", "sand"]]},
                {"say": "She finishes one form before the next, so no form needs a lock. In the code, each command is a transaction.",
                 "mark": ["rosa"],
                 "move": [[A, "req", 0], [A, "back", 1000, "back"], [B, "req", 1600], [B, "back", 2600, "back"]]},
                {"say": "One window that waits for each answer gets about 25,000 answers a second. 50 windows get 224,467 to 233,645.",
                 "voice": "One window that waits for each answer gets about twenty-five thousand answers a second. Fifty windows get about two hundred thirty thousand.",
                 "mark": ["pa", "pb"],
                 "notes": [["left", "1 client: 24,420 to 25,445 a second", "plain"],
                           ["right", "50 clients: 224,467 to 233,645", "plain"]]},
                {"say": "Now the card `balance:7` holds 100. A coffee for 30 comes to pod A, and fuel for 50 comes to pod B.",
                 "voice": "Now the card, balance seven, holds one hundred. A coffee for thirty comes to pod A, and fuel for fifty comes to pod B.",
                 "mark": ["card"],
                 "notes": [["top", "balance:7 holds 100", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: two commands are two transactions: a lost update; DECRBY has no floor
            "part": 1,
            "title": "Rosa serves pod B between the GET and the SET, and 30 is lost",
            "chips": ["`get`, then `set`, from two pods", "Both GETs read 100; the last SET writes 50",
                      "The card pays 80, and the balance drops 50"],
            "show": ["rosa", "pa", "pb", "card"],
            "beats": [
                {"say": "Each pod sends a GET, checks the balance, and sends a SET. Both GETs come back with 100.",
                 "voice": "Each pod sends a get, checks the balance, and sends a set. Both gets come back with one hundred.",
                 "mark": ["pa", "pb"],
                 "move": [[A, "req", 0], [B, "req", 400], [A, "back", 1100, "back"], [B, "back", 1500, "back"]]},
                {"say": "Between your GET and your SET, Rosa serves the other window. Pod A writes 70, then pod B writes 50.",
                 "voice": "Between your get and your set, Rosa serves the other window. Pod A writes seventy, then pod B writes fifty.",
                 "mark": ["rosa"], "set": {"card": {"total": "50"}},
                 "move": [[A, "req", 0], [B, "req", 1200]]},
                {"say": "The card paid 80, but the balance went down by 50. That is a lost update.",
                 "voice": "The card paid eighty, but the balance went down by fifty. That is a lost update.",
                 "mark": ["card"],
                 "notes": [["top", "paid 80, and the balance dropped 50", "danger"]]},
                {"say": "`DECRBY` loses nothing: one form reads and writes. But from 100, three debits gave 70, 20 and -10.",
                 "voice": "Decrement by loses nothing: one form reads and writes. But from one hundred, three debits gave seventy, twenty and minus ten.",
                 "mark": ["card"], "set": {"card": {"total": "-10"}},
                 "move": [[A, "req", 0], [A, "back", 900, "back"]],
                 "notes": [["top", "DECRBY has no floor: -10", "danger"]]},
                {"say": "Can a stack of forms keep the read, the test and the write together?",
                 "mark": ["rosa"]},
            ],
        },
        {   # chapter 3, part 3: MULTI/EXEC cannot decide; WATCH checks the decision of your code
            "part": 2,
            "title": "A stack of forms cannot decide, and WATCH turns a clash into nil",
            "chips": ["`MULTI`/`EXEC`, then `WATCH balance:7`", "EXEC answers nil if the key changed",
                      "A batch does not roll back"],
            "callout": ["insight", "Rule", "On nil, read again and decide again."],
            "show": ["rosa", "pa", "pb", "card", "stack"],
            "set": {"card": {"total": "100"}},
            "beats": [
                {"say": "Pod A hands Rosa a stack of forms with `MULTI`. At `EXEC`, she does the full stack in one go.",
                 "voice": "Pod A hands Rosa a stack of forms with multi. At exec, she does the full stack in one go.",
                 "mark": ["stack"], "move": [[A, "req", 0], [A, "req", 300], [A, "req", 600]]},
                {"say": "But a GET in the stack answers only `QUEUED`, so pod A cannot decide from it.",
                 "voice": "But a get in the stack answers only queued, so pod A cannot decide from it.",
                 "mark": ["pa"], "move": [[A, "back", 0, "back"]],
                 "notes": [["left", "GET in MULTI: QUEUED", "danger"]]},
                {"say": "So pod A asks Rosa to `WATCH` the card. She marks it if anybody writes it.",
                 "voice": "So pod A asks Rosa to watch the card. She marks it if anybody writes it.",
                 "mark": ["watch"], "add": ["watch"], "set": {"card": {"total": "10000"}}},
                {"say": "Pod A reads 10000. Then pod B takes 8000, and the `EXEC` of pod A answers nil.",
                 "voice": "Pod A reads ten thousand. Then pod B takes eight thousand, and the exec of pod A answers nil.",
                 "mark": ["pb"], "set": {"card": {"total": "2000"}, "watch": {"rows": [{"mark": "bad"}, {}, {}]}},
                 "move": [[A, "back", 0, "back"], [B, "req", 800], [A, "req", 1800]],
                 "notes": [["right", "EXEC: (nil)", "mint"]]},
                {"say": "Nothing ran, so the card shows 2000, not -1000. Pod A reads again and decides again.",
                 "voice": "Nothing ran, so the card shows two thousand, not minus one thousand. Pod A reads again and decides again.",
                 "mark": ["card"], "set": {"watch": {"rows": [{"mark": "bad"}, {}, {}]}},
                 "notes": [["top", "check-and-set: a check, not a lock", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: a Lua script: the whole decision runs on the thread
            "part": 3,
            "title": "A script is a sheet that Rosa follows to its end",
            "chips": ["`EVAL` and `EVALSHA`, with KEYS and ARGV", "207,684 to 230,415 transfers a second",
                      "A long script stops each client"],
            "show": ["rosa", "pa", "pb", "card", "script"],
            "beats": [
                {"say": "A better way hands Rosa the whole decision on one sheet: a Lua script.",
                 "mark": ["script"]},
                {"say": "The sheet reads, tests and writes in one command. Nothing comes in between, so nothing needs a retry.",
                 "mark": ["rosa"], "move": [[A, "req", 0], [A, "back", 1200, "back"]],
                 "notes": [["top", "read, test, write: one command", "mint"]]},
                {"say": "In the code, this is the stored procedure of Redis. A transfer script ran 207,684 to 230,415 times a second.",
                 "voice": "In the code, this is the stored procedure of Redis. A transfer script ran over two hundred thousand times a second.",
                 "mark": ["script"],
                 "notes": [["left", "207,684 to 230,415 a second", "plain"]]},
                {"say": "While Rosa follows a sheet, every window waits. Keep each script short.",
                 "mark": ["pb"],
                 "notes": [["top", "a script blocks all server activity", "danger"]]},
                {"say": "After a restart, Rosa forgets each sheet, so the client gets `NOSCRIPT` and loads it again.",
                 "voice": "After a restart, Rosa forgets each sheet, so the client gets a no script error and loads it again.",
                 "mark": ["pa"], "move": [[A, "req", 0], [A, "back", 900, "back"]],
                 "notes": [["right", "NOSCRIPT: load it, and retry", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the two limits; back to the windows
            "part": 4,
            "title": "A pipeline fills the wait, and more clerks need keys in one slot",
            "chips": ["Pipelines, and the hash slots of Redis Cluster", "5,000 SETs: 1,617 ms, or 8.6 ms in a pipeline",
                      "`CROSSSLOT` for the keys of two slots"],
            "callout": ["warn", "Rule", "A pipeline is not a transaction: keep a decision in a script."],
            "show": ["rosa", "pa", "pb", "card", "script", "stack"],
            "set": {"card": {"total": "100"}},
            "beats": [
                {"say": "Rosa has two limits. A window that waits for each answer leaves her idle, and she is one clerk.",
                 "mark": ["rosa"]},
                {"say": "A pipeline sends 5,000 forms with no wait: 8.6 ms, not 1,617 ms.",
                 "voice": "A pipeline sends five thousand forms with no wait: nine milliseconds, not one point six seconds.",
                 "mark": ["stack"], "move": [[A, "req", 0], [A, "req", 150], [A, "req", 300], [A, "back", 1100, "back"]],
                 "notes": [["left", "one by one: 1,617 ms", "danger"], ["right", "one pipeline: 8.6 ms", "mint"]]},
                {"say": "More speed needs more clerks. Redis Cluster splits the keys into 16,384 slots, and a hash tag keeps two keys in one slot.",
                 "voice": "More speed needs more clerks. Redis Cluster splits the keys into about sixteen thousand slots, and a hash tag keeps two keys in one slot.",
                 "mark": ["slots"], "add": ["slots"],
                 "notes": [["top", "keys in two slots: CROSSSLOT", "danger"]]},
                {"say": "Back at the windows, both pods pay, and the card shows 20. Where does your code send a GET before a SET?",
                 "voice": "Back at the windows, both pods pay, and the card shows twenty. Where does your code send a get before a set?",
                 "mark": ["card"], "set": {"card": {"total": "20"}},
                 "move": [[A, "req", 0], [B, "req", 900]],
                 "notes": [["top", "your code: a GET, then a SET of one key?", "mint"]]},
            ],
        },
    ],
}
