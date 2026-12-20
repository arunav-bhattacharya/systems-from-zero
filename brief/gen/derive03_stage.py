"""The stage of lesson derive-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee shop at the morning rush (the counter of found-03, enc-04 and dist-01).
   Ivy sends 45.00 from her phone, from acc-01 to acc-02.
2. The people: Ivy, the customer with her phone (the client), Mia, the cashier who takes each order (the API server),
   and Leo, the barista who takes each slip off the rail and rings the till (the consumer and the ledger).
3. The stake: the answer back to Ivy is lost, she orders again, and acc-01 drops from 1000.00 to 910.00. Nobody
   reports an error.
4. The search: each hop on the way, from near: Mia's line, the rail, the till. Each one checks its own slips.
5. The first fix that fails: guards in the lower layers. TCP leaves 78 duplicates of 103, the idempotent producer
   leaves 47.
6. The turn: Ivy's phone makes one number at the tap, each hop carries it, and the till has it as a unique key in the
   same step as the money. The duplicates drop to 0. The limit: the till bins old numbers, so a late retry is new.
7. The return: next morning Ivy taps once, and the till charges once. In your code: where is the request id made?

The picture is the analogy of the lesson (brief/retrofit/derive-03.md and the key "analogy"): the coffee counter of the
course, where the slip number is the idempotency key, the same picture that found-03, enc-04, model-03 and dist-01 use
for a retry. Ivy and Leo are the customer and the barista of dist-01. The till is the place where the money moves:
the ledger. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is on the centre line at the back. Ivy (front
left) and the till (front right) are a mirror pair, and so are Mia (link along u = -6) and Leo (link along v = 6). The
order goes round from Ivy to Mia, the rail, Leo and the till. Ivy's alarm clock and the bin of old slips are a mirror
pair at the front; the clock shows in steps 1 and 5, the bin in step 5.
"""

I_M, M_R, R_L, L_T = "im", "mr", "rl", "lt"

ALL = ["ivy", "mia", "rail", "leo", "till"]


def rail(n=1, bad=None):
    o = [{"n": "tx", "kind": "late"} if i == bad else "tx" for i in range(n)]
    return {"orders": o, "slots": 6}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. A rail for order slips stands at the back in the middle. Mia, the cashier, "
           "stands on the left, and Leo, the barista, on the right. Ivy, the customer with her phone, stands "
           "at the front left, and the till stands at the front right. An alarm clock and a bin for old slips come in "
           "some steps.",
    "legend": [["an order", "req"], ["an answer", "back"], ["a lost answer", "empty"],
               ["an order with Ivy's number", "msg"], ["money moves", "write"]],
    "view": {"wide": [-350, -190, 700, 370], "phone": [-170, -214, 340, 460]},
    "slots": {
        "top": {"wide": [0, -172], "phone": [0, -196]},
        "left": {"wide": [-222, 150], "phone": [0, 186]},
        "right": {"wide": [222, 150], "phone": [0, 216]},
    },
    "things": {
        "rail": {"kind": "Rail", "at": [-6, 6], "phone": [-6, 6], "name": "Slip rail", "tag": "over",
                 "opts": rail(0)},
        "mia": {"kind": "Person", "at": [-6, -2], "phone": [-6, 0], "name": "Mia: cashier",
                "opts": {"role": "person", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "leo": {"kind": "Person", "at": [2, 6], "phone": [0, 6], "name": "Leo: barista",
                "opts": {"role": "person", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "ivy": {"kind": "Person", "at": [-6, -10], "phone": [-6, -3], "name": "Ivy",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light",
                         "hair": "#a0703c"}},
        "till": {"kind": "Till", "at": [10, 6], "phone": [3, 6], "name": "The till"},
        "clock": {"kind": "AlarmClock", "at": [-1, -10], "phone": [2, -6], "name": "Ivy's timeout"},
        "bin": {"kind": "Bin", "at": [10, 1], "phone": [6, -2], "name": "Old slips"},
    },
    "links": {
        I_M: ["ivy", "mia", {"heads": "both"}],
        M_R: ["mia", "rail", {"heads": "end"}],
        R_L: ["rail", "leo", {"heads": "end"}],
        L_T: ["leo", "till", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a retry moves the money twice
            "part": 0,
            "title": "Ivy orders again, and pays two times",
            "chips": ["A new request id for each try", "2 records, 2 ledger rows",
                      "acc-01 loses 90.00, with no error"],
            "show": ALL + ["clock"],
            "beats": [
                {"say": "At the morning rush, Ivy sends 45.00 from her phone to `acc-02`.",
                 "voice": "At the morning rush, Ivy sends forty-five from her phone to account zero two.",
                 "mark": ["ivy"],
                 "notes": [["top", "one transfer: 45.00 from acc-01 to acc-02", "sand"]]},
                {"say": "Mia takes it, the rail keeps the slip, and Leo rings the till. The answer to Ivy is lost.",
                 "mark": ["till"], "set": {"rail": rail(1)},
                 "move": [[I_M, "req", 0], [M_R, "req", 500], [R_L, "req", 1000], [L_T, "write", 1500],
                          [I_M, "empty", 2200, "back"]],
                 "notes": [["left", "the answer is lost", "danger"]]},
                {"say": "Ivy hears nothing and orders again. A second row goes in, and `acc-01` drops from 1000.00 to 910.00.",
                 "voice": "Ivy hears nothing and orders again. A second row goes in, and account zero one drops from one thousand to nine hundred ten.",
                 "mark": ["clock"], "set": {"rail": rail(2)},
                 "move": [[I_M, "req", 0], [M_R, "req", 500], [R_L, "req", 1000], [L_T, "write", 1500]],
                 "notes": [["right", "2 rows: 1000.00 to 910.00", "danger"]]},
                {"say": "In the code, TCP and PostgreSQL each did their job one time. Nobody reports an error.",
                 "mark": ["mia", "leo"],
                 "notes": [["top", "each layer is correct, the result is not", "danger"]]},
                {"say": "Only Ivy knows that she meant one transfer. Where must that knowledge go?",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 2, part 2: the end-to-end argument
            "part": 1,
            "title": "Only the two ends know what is correct",
            "chips": ["A check at the two ends", "Saltzer, Reed and Clark, 1984",
                      "A lower layer cannot see a retry"],
            "show": ALL,
            "set": {"rail": rail(1)},
            "beats": [
                {"say": "Mia drops a repeat on one line, but Ivy's retry comes on a new line.",
                 "mark": ["mia"], "move": [[I_M, "req", 0], [I_M, "req", 700]],
                 "notes": [["left", "a retry is a new order to Mia", "danger"]]},
                {"say": "In the code, TCP numbers the bytes of one connection. "
                        "The retry opens a new connection with new numbers.",
                 "mark": ["mia"],
                 "notes": [["top", "TCP: one connection, one set of numbers", "plain"]]},
                {"say": "A paper from 1984 gives the rule. "
                        "Put the check at the two ends, where the application knows what correct means.",
                 "voice": "A paper from nineteen eighty-four gives the rule. "
                          "Put the check at the two ends, where the application knows what correct means.",
                 "mark": ["ivy", "till"],
                 "notes": [["top", "the end-to-end argument", "sand"]]},
                {"say": "A lower check only makes retries rarer: a gain in speed.",
                 "mark": ["rail"],
                 "notes": [["top", "a lower check: speed, not correctness", "plain"]]},
                {"say": "So Ivy's phone keeps one number for the tap. "
                        "Which guards on the way catch which repeats?",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 3, part 3: exactly-once stops at each edge
            "part": 2,
            "title": "Each guard stops at its own edge",
            "chips": ["TCP, the idempotent producer, EOS", "103, then 78, then 47 duplicates",
                      "53,025.23 of extra money"],
            "show": ALL,
            "set": {"rail": rail(2, bad=1)},
            "beats": [
                {"say": "The shop tests 1,000 orders with a fault at each hop. "
                        "With no guard, 103 orders go through twice.",
                 "voice": "The shop tests one thousand orders with a fault at each hop. "
                          "With no guard, one hundred three orders go through twice.",
                 "mark": ["till"], "move": [[R_L, "req", 0], [L_T, "write", 500], [L_T, "write", 1000]],
                 "notes": [["top", "no guard: 103 twice, 53,025.23 extra", "danger"]]},
                {"say": "Mia's numbers leave 78, and the rail, which drops a slip that it already has, leaves 47.",
                 "voice": "Mia's numbers leave seventy-eight, and the rail, which drops a slip that it already has, leaves forty-seven.",
                 "mark": ["rail"],
                 "notes": [["left", "Mia's numbers: 78 stay", "plain"], ["right", "the rail's check: 47 stay", "plain"]]},
                {"say": "In the code, those guards are TCP and the idempotent producer of Kafka.",
                 "mark": ["mia", "rail"],
                 "notes": [["top", "each guard is correct inside its layer", "sand"]]},
                {"say": "The 47 are lost answers and crashes between the rail and the till. "
                        "No single layer sees them.",
                 "voice": "The forty-seven are lost answers and crashes between the rail and the till. "
                          "No single layer sees them.",
                 "mark": ["leo"], "move": [[R_L, "req", 0], [R_L, "req", 600]],
                 "notes": [["right", "a crash between Leo and the till", "danger"]]},
                {"say": "Then the till checks Ivy's number, and the duplicates drop to 0. "
                        "Why does a key in the till work?",
                 "voice": "Then the till checks Ivy's number, and the duplicates drop to zero. "
                          "Why does a key in the till work?",
                 "mark": ["till"], "move": [[L_T, "msg", 0]],
                 "notes": [["top", "an id checked at the ledger: 0", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: one id from the tap to a unique key
            "part": 3,
            "title": "One number goes from the tap to the till",
            "chips": ["`ON CONFLICT DO NOTHING`", "`UPDATE 2`, then `UPDATE 0`",
                      "A check in code gives 2 rows"],
            "callout": ["insight", "Rule", "Make the id at the tap, and enforce it with a unique key."],
            "show": ALL,
            "set": {"rail": rail(2)},
            "beats": [
                {"say": "Ivy's phone makes one number when she taps send, and keeps it for each try.",
                 "mark": ["ivy"], "move": [[I_M, "msg", 0], [I_M, "msg", 800]],
                 "notes": [["left", "one id for each tap", "mint"]]},
                {"say": "In the code, each hop carries it to a unique key in the ledger. "
                        "A hop that drops it opens the hole.",
                 "mark": ["rail"], "move": [[M_R, "msg", 0], [R_L, "msg", 500], [L_T, "msg", 1000]],
                 "notes": [["top", "the id in each header, then a unique key", "plain"]]},
                {"say": "The first run prints `UPDATE 2`, and the second prints `UPDATE 0`.",
                 "voice": "The first run prints update two, and the second prints update zero.",
                 "mark": ["till"], "move": [[L_T, "write", 0], [L_T, "msg", 900]],
                 "notes": [["right", "1 ledger row, acc-01 holds 95500", "mint"]]},
                {"say": "Two tries at once are safe too: the second waits 1.09 to 1.12 seconds, then moves nothing.",
                 "voice": "Two tries at once are safe too: the second waits about one point one seconds, then moves nothing.",
                 "mark": ["till"],
                 "notes": [["right", "B waits on the key, then UPDATE 0", "mint"]]},
                {"say": "A check in code, with no key, gave 2 rows in each run. "
                        "How long must the till keep the numbers?",
                 "voice": "A check in code, with no key, gave two rows in each run. "
                          "How long must the till keep the numbers?",
                 "mark": ["leo"],
                 "notes": [["top", "check-then-act: 2 rows in each run", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: what the id costs; back to the first scene
            "part": 4,
            "title": "Keep each number as long as Ivy retries",
            "chips": ["A window for old ids", "1 hour: 184 through, 7 days: 0",
                      "A late retry is a new transfer"],
            "callout": ["warn", "Rule", "Keep each id longer than the longest retry of your clients."],
            "show": ALL + ["clock", "bin"],
            "set": {"rail": rail(1)},
            "beats": [
                {"say": "The till cannot keep each slip for ever, so it bins old numbers.",
                 "mark": ["bin"],
                 "notes": [["right", "an old id is gone", "plain"]]},
                {"say": "Of 100,000 transfers, 2,891 come again later. "
                        "With 1 minute of memory, 292 go through twice.",
                 "voice": "Of one hundred thousand transfers, two thousand eight hundred ninety-one come again later. "
                          "With one minute of memory, two hundred ninety-two go through twice.",
                 "mark": ["clock"], "move": [[I_M, "msg", 0], [M_R, "msg", 500], [R_L, "msg", 1000], [L_T, "write", 1500]],
                 "notes": [["left", "1 minute: 292 twice", "danger"]]},
                {"say": "One hour lets 184 through, 24 hours lets 9, and 7 days lets 0.",
                 "voice": "One hour lets one hundred eighty-four through, twenty-four hours lets nine, and seven days lets zero.",
                 "mark": ["bin"],
                 "notes": [["left", "7 days: 0 twice", "mint"]]},
                {"say": "The memory costs space: 24 hours at 1,000 a second is 8.6 GB.",
                 "voice": "The memory costs space: twenty-four hours at one thousand a second is eight point six gigabytes.",
                 "mark": ["till"],
                 "notes": [["right", "86.4 million ids, 8.6 GB", "plain"]]},
                {"say": "Next morning, Ivy taps once, and the till charges once. "
                        "In your code, where is the request id made?",
                 "mark": ["ivy"], "move": [[I_M, "msg", 0], [I_M, "back", 900, "back"]],
                 "notes": [["top", "where does your code make the id?", "mint"]]},
            ],
        },
    ],
}
