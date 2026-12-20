"""The stage of lesson msg-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your coffee-shop app at closing time: the café notebook of card payments (the topic
   `payments`) and the balance of each account.
2. The people: Nina, the clerk who books each line into the accounts (consumer 1 of the group `ledger`), and Omar,
   the clerk who takes over when she faints (consumer 2).
3. The stake: Nina faints in the middle of a batch, and `acct-1` shows 70.00 EUR in place of 100.00, with no error.
4. The search: one batch of five lines, from near: where are her finger and her bookmark when she faints?
5. The first fix: move the bookmark first and book after (commit before the work), or let a timer move it while
   helpers do the work (auto-commit). Each one loses lines.
6. The turn: book first, then move the bookmark (at-least-once), and skip each slip number that is booked already
   (the idempotency key), so a repeat changes nothing.
7. The return: closing time again, and `acct-1` shows 100.00 EUR. In your code: where does your consumer commit, and
   what does it do with a repeat?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the café notebook is the course
picture for a log, the finger is the position, the bookmark is the committed offset (the same bookmark as in the lesson
on poison pills), and the slip number of the coffee counter is the idempotency key. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Nina's desk is in the middle. The notebook (front left)
and the balance of `acct-1` (front right) are a mirror pair with links to Nina along u = 0 and v = 0. Omar (back left)
has a link to Nina along v = 0; the alarm clock of auto-commit is his mirror (back right). The card of booked slips and
the helpers stand at the front, in two places near the centre line.
"""

B_N, N_T, O_N = "bn", "nt", "on"     # the notebook to Nina, Nina to the balance, Omar to Nina

PAYS = ["pay-00", "pay-01", "pay-02", "pay-03", "pay-04", "pay-05", "pay-06", "pay-07", "pay-08", "pay-09"]


def book(finger=None, mark=None, start=0, lines=None, red=(), new=()):
    ls = []
    for i, t in enumerate(lines if lines is not None else PAYS):
        k = "red" if i in red else "new" if i in new else None
        ls.append({"t": t, "k": k} if k else t)
    o = {"lines": ls, "from": start}
    if finger is not None:
        o["finger"] = finger
    if mark is not None:
        o["mark"] = mark
    return o


P40 = ["pay"] * 10

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. Nina, the clerk, sits behind a desk in the middle. An open notebook of payments "
           "stands at the front on the left, with her finger on a line and a red bookmark ribbon. A paper tally with the "
           "balance of acct-1 stands at the front on the right. Omar stands at the back on the left, and an alarm clock "
           "stands at the back on the right. A card of booked slips stands at the front on the right.",
    "legend": [["a batch of lines that Nina asks for", "req"], ["a payment booked into the balance", "write"],
               ["a line booked a second time", "poison"]],
    "view": {"wide": [-350, -180, 700, 420], "phone": [-170, -226, 340, 470]},
    "slots": {
        "top": {"wide": [0, -162], "phone": [0, -208]},
        "left": {"wide": [-200, -110], "phone": [0, 196]},
        "right": {"wide": [200, -110], "phone": [0, 226]},
    },
    "things": {
        "nina": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 3], "name": "Nina, ledger clerk",
                 "opts": {"sign": "ledger", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "book": {"kind": "ReadBook", "at": [0, -10], "phone": [0, -5], "name": "Notebook: payments", "tag": "over",
                 "opts": book(finger=0, mark=0)},
        "tally": {"kind": "Tally", "at": [11, 0], "phone": [5, 2], "name": "acct-1, EUR",
                  "opts": {"total": "0", "marks": 0}},
        "omar": {"kind": "Person", "at": [-9, 0], "phone": [-6, 3], "name": "Omar, next clerk", "tag": "over",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "alarm": {"kind": "AlarmClock", "at": [0, 9], "phone": [-2, 8], "name": "Auto-commit"},
        "card": {"kind": "NoteCard", "at": [8, -4], "phone": [5, -4], "name": "Booked slips",
                 "opts": {"title": "booked", "rows": ["pay-03", "pay-04", "pay-05"]}},
        "help": {"kind": "Crowd", "at": [5, -7], "phone": [5, -4], "name": "Helpers",
                 "opts": {"people": 3}},
    },
    "links": {
        B_N: ["book", "nina", {"heads": "end"}],
        N_T: ["nina", "tally", {"heads": "end"}],
        O_N: ["omar", "nina", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the poll loop asks when it is ready
            "part": 0,
            "title": "Nina asks for lines when she is ready",
            "chips": ["`poll`, process, commit, `poll` again", "30 payments: 3 polls of 10, then 7 empty",
                      "One thread owns the consumer"],
            "show": ["nina", "book", "tally"],
            "links": {O_N: "hide"},
            "beats": [
                {"say": "At closing time, Nina, the ledger clerk, books each card payment of your coffee-shop app.",
                 "voice": "At closing time, Nina, the ledger clerk, books each card payment of your coffee shop app.",
                 "mark": ["nina"],
                 "notes": [["top", "Nina: a consumer in the group ledger", "sand"]]},
                {"say": "Nobody pushes lines at her. She asks for up to 10 lines, books them, and asks again.",
                 "voice": "Nobody pushes lines at her. She asks for up to ten lines, books them, and asks again.",
                 "mark": ["book"], "set": {"book": book(finger=9, mark=0, new=range(10))},
                 "move": [[B_N, "req", 0], [N_T, "write", 900]]},
                {"say": "In the code, that is the poll loop. The demo wrote 30 payments: three polls of 10, then 7 empty polls.",
                 "voice": "In the code, that is the poll loop. The demo wrote thirty payments: three polls of ten, then seven empty polls.",
                 "mark": ["book"], "set": {"book": book(finger=9, mark=0)},
                 "move": [[B_N, "req", 0], [B_N, "req", 600], [B_N, "req", 1200]],
                 "notes": [["left", "max.poll.records=10", "plain"]]},
                {"say": "A slow clerk falls behind, but loses nothing.",
                 "mark": ["book"], "set": {"book": book(finger=9, mark=0)}},
                {"say": "But if Nina faints in the middle of a batch, `acct-1` can show 70.00 EUR, not 100.00. Where does she stop?",
                 "voice": "But if Nina faints in the middle of a batch, account one can show seventy euros, not one hundred. Where does she stop?",
                 "mark": ["tally"], "set": {"book": book(finger=9, mark=0), "tally": {"total": "70.00", "marks": 7}},
                 "notes": [["top", "70.00 EUR in place of 100.00, no error", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the position and the committed offset
            "part": 1,
            "title": "The finger moves now, the bookmark later",
            "chips": ["The position, and the committed offset", "Offsets 41 to 45: the position is 46",
                      "A reset to the start books each payment again"],
            "show": ["nina", "book", "tally"],
            "set": {"book": book(finger=1, mark=1, start=40, lines=["", "", "", "", "", "", "", "", "", ""])},
            "links": {O_N: "hide"},
            "beats": [
                {"say": "Nina reads lines 41 to 45, and her finger moves to 46 at once. In the code, the finger is the position.",
                 "voice": "Nina reads lines forty-one to forty-five, and her finger moves to forty-six at once. In the code, the finger is the position.",
                 "mark": ["book"], "set": {"book": book(finger=6, mark=1, start=40, lines=P40, new=range(1, 6))},
                 "move": [[B_N, "req", 0]]},
                {"say": "The bookmark moves only when she commits. It is the committed offset, and it lives in Kafka.",
                 "mark": ["book"], "set": {"book": book(finger=6, mark=1, start=40, lines=P40)},
                 "notes": [["left", "the bookmark is in __consumer_offsets", "sand"]]},
                {"say": "She commits the next line to read: the last booked line plus 1.",
                 "voice": "She commits the next line to read: the last booked line plus one.",
                 "mark": ["book"], "set": {"book": book(finger=6, mark=6, start=40, lines=P40)},
                 "move": [[N_T, "write", 0]],
                 "notes": [["left", "last booked 45, so commit 46", "mint"]]},
                {"say": "Then a colleague puts the bookmarks back to 0. The next run reads 90 lines, and each payment reaches the ledger twice.",
                 "voice": "Then a colleague puts the bookmarks back to zero. The next run reads ninety lines, and each payment reaches the ledger twice.",
                 "mark": ["book"], "set": {"book": book(finger=0, mark=0)},
                 "move": [[B_N, "poison", 0], [B_N, "poison", 600]],
                 "notes": [["top", "--reset-offsets --to-earliest", "danger"]]},
                {"say": "So when does Nina move the bookmark: before or after she books?",
                 "mark": ["nina"], "set": {"book": book(finger=0, mark=0)}},
            ],
        },
        {   # chapter 3, part 3: commit before or after the work
            "part": 2,
            "title": "Book first, then move the bookmark",
            "callout": ["insight", "Rule", "Commit after the work: a crash repeats some records and loses none."],
            "chips": ["Commit after the work", "Before: 7 of 10 payments; after: 10 of 10",
                      "At-most-once loses the rest of the batch"],
            "show": ["nina", "book", "tally", "omar"],
            "set": {"tally": {"total": "0", "marks": 0}},
            "beats": [
                {"say": "Ten payments of 10.00 EUR wait for `acct-1`. Nina reads batches of 5 and faints at `pay-07`.",
                 "voice": "Ten payments of ten euros wait for account one. Nina reads batches of five and faints at payment seven.",
                 "mark": ["nina"], "set": {"book": book(finger=7, mark=5), "nina": {"sleep": True},
                                          "tally": {"total": "70.00", "marks": 7}},
                 "move": [[B_N, "req", 0]]},
                {"say": "First, she moved the bookmark before her work. Omar starts at `pay-10`, and the account shows 70.00 EUR.",
                 "voice": "First, she moved the bookmark before her work. Omar starts at payment ten, and the account shows seventy euros.",
                 "mark": ["omar"], "set": {"book": book(mark=10, red=(7, 8, 9)), "nina": {"sleep": True},
                                          "tally": {"total": "70.00", "marks": 7}},
                 "move": [[O_N, "req", 0]],
                 "notes": [["left", "at-most-once: 7 of 10 payments", "danger"]]},
                {"say": "Now she books first. Omar starts at `pay-05` and sees `pay-05` and `pay-06` again.",
                 "voice": "Now she books first. Omar starts at payment five and sees payments five and six again.",
                 "mark": ["book"], "set": {"book": book(finger=5, mark=5, new=(5, 6)), "nina": {"sleep": True},
                                          "tally": {"total": "70.00", "marks": 7}},
                 "move": [[O_N, "req", 0]]},
                {"say": "He skips them by their ids, and the account shows 100.00 EUR. That is at-least-once.",
                 "voice": "He skips them by their ids, and the account shows one hundred euros. That is at-least-once.",
                 "mark": ["tally"], "set": {"book": book(mark=10), "nina": {"sleep": True},
                                           "tally": {"total": "100", "marks": 10}},
                 "move": [[N_T, "write", 0]],
                 "notes": [["left", "at-least-once: 10 of 10 payments", "mint"]]},
                {"say": "For payments, a repeat is better than a gap. But what if a timer moves the bookmark for her?",
                 "mark": ["alarm"], "add": ["alarm"], "set": {"book": book(mark=10), "tally": {"total": "100", "marks": 10}}},
            ],
        },
        {   # chapter 4, part 4: auto-commit and work on other threads
            "part": 3,
            "title": "The timer runs ahead of the helpers",
            "chips": ["`enable.auto.commit=false`, then `commitSync(map)`", "Auto-commit each 5,000 ms",
                      "Work on other threads: the commit passes it"],
            "show": ["nina", "book", "tally", "alarm"],
            "set": {"tally": {"total": "0", "marks": 0}},
            "links": {O_N: "hide"},
            "beats": [
                {"say": "By default, a timer moves the bookmark each 5 seconds, to the line under her finger.",
                 "voice": "By default, a timer moves the bookmark each five seconds, to the line under her finger.",
                 "mark": ["alarm"], "set": {"alarm": {"ringing": True}, "book": book(finger=5, mark=5)},
                 "notes": [["right", "enable.auto.commit=true, each 5,000 ms", "plain"]]},
                {"say": "That is safe while Nina books each batch before she asks again.",
                 "mark": ["nina"], "set": {"book": book(finger=5, mark=5)}, "move": [[N_T, "write", 0]]},
                {"say": "Then she hands the lines to helpers and asks at once. The timer covers lines that no helper booked.",
                 "mark": ["help"], "add": ["help"], "set": {"alarm": {"ringing": True}, "book": book(finger=9, mark=9)},
                 "move": [[B_N, "req", 0]]},
                {"say": "If she faints now, those lines are lost. So turn the timer off, book the batch, and commit the last line plus 1.",
                 "voice": "If she faints now, those lines are lost. So turn the timer off, book the batch, and commit the last line plus one.",
                 "mark": ["book"], "set": {"book": book(finger=9, mark=5, red=(5, 6, 7, 8))},
                 "notes": [["right", "enable.auto.commit=false; commitSync(map)", "mint"]]},
                {"say": "In the lab test, 100 payments landed and 8 repeats were skipped. How did Nina spot the repeats?",
                 "voice": "In the lab test, one hundred payments landed and eight repeats were skipped. How did Nina spot the repeats?",
                 "mark": ["nina"], "set": {"book": book(mark=10), "tally": {"total": "100", "marks": 10}},
                 "notes": [["top", "lag 0, each balance correct", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: idempotency keys; back to the first scene
            "part": 4,
            "title": "The slip number makes a repeat harmless",
            "callout": ["warn", "Rule", "Save the key and the balance in one transaction, then commit the offset."],
            "chips": ["The payment id is the idempotency key", "No check: 120.00 EUR, not 100.00",
                      "The offset and a hash of the content are no key"],
            "show": ["nina", "book", "tally", "omar", "card"],
            "set": {"book": book(mark=5), "tally": {"total": "70.00", "marks": 7}, "nina": {"sleep": True}},
            "beats": [
                {"say": "Each line carries its slip number, such as `pay-05`. In the code, it is the idempotency key.",
                 "voice": "Each line carries its slip number, such as payment five. In the code, it is the idempotency key.",
                 "mark": ["card"],
                 "notes": [["left", "made one time, when the customer pays", "sand"]]},
                {"say": "The offset is no key: a resend gets a new offset. Two real payments can look the same.",
                 "mark": ["book"]},
                {"say": "Turn the check off, and Omar books `pay-05` and `pay-06` twice: 120.00 EUR, not 100.00.",
                 "voice": "Turn the check off, and Omar books payments five and six twice: one hundred twenty euros, not one hundred.",
                 "mark": ["tally"], "set": {"book": book(mark=10, red=(5, 6)), "tally": {"total": "120", "marks": 10}},
                 "move": [[O_N, "poison", 0], [N_T, "write", 700]],
                 "notes": [["left", "nodedupe: 20.00 EUR too much", "danger"]]},
                {"say": "So save the key and the balance in one transaction, then commit the offset.",
                 "mark": ["card"], "set": {"book": book(mark=10), "tally": {"total": "100", "marks": 10},
                                          "card": {"title": "booked", "rows": ["pay-05", "pay-06", "unique"]}},
                 "notes": [["left", "a unique key and the balance, together", "mint"]]},
                {"say": "At closing time again, `acct-1` shows 100.00 EUR. What does your consumer do with a repeat?",
                 "voice": "At closing time again, account one shows one hundred euros. What does your consumer do with a repeat?",
                 "mark": ["tally"], "set": {"book": book(mark=10), "tally": {"total": "100", "marks": 10}, "nina": {"sleep": False},
                                           "card": {"title": "booked", "rows": ["pay-05", "pay-06", "unique"]}},
                 "move": [[B_N, "req", 0], [N_T, "write", 700]],
                 "notes": [["top", "commit after the work, skip each repeat", "mint"]]},
            ],
        },
    ],
}
