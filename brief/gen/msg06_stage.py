"""The stage of lesson msg-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee-shop app at the morning rush. Each payment event is a slip.
2. The people: Mia, the cashier (your thread that calls `send()`), Ben, the runner (the sender thread of the
   producer), and Leo, the barista (the partition leader), who writes each slip in the café notebook (the log
   `ledger-events`).
3. The stake: a customer leaves before the payment is in the notebook. Later, slips that "failed" are in the notebook
   anyway, and a frozen counter gives 32 lines for 30 payments.
4. The search: one slip, from Mia's hand to the notebook: when does Mia know the outcome?
5. The first fix: Ben brings a bundle again each time that no answer comes (plain retries). A lost answer gives a
   second line, and `pay-14` lands before `pay-13`.
6. The turn: each slip carries a producer id and a sequence number, and Leo remembers the last 5 bundles of each
   runner, so he drops a repeat. The limits: a new slip after a timeout has a new number, and `acks=1` turns the
   numbers off with no warning.
7. The return: the next morning, 30 payments make 30 lines, in order. In your code: does each producer name `acks`
   and `enable.idempotence`?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with slips on a rail
is the course picture for a work queue, the slip number is the course picture for an idempotency key, and the café
notebook is the course picture for a log. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ben is in the middle. The chain of the slip runs from
Mia (front left) to the rail along u = 0, to Ben, then along v = 0 to Leo and to the notebook (front right): Mia and
the notebook, and the rail and Leo, are mirror pairs. The stopwatch is behind Ben on the centre line; the alarm clock
(back left) and the card of Leo (back right) are a mirror pair.
"""

M_R, R_B, B_L, L_N = "mr", "rb", "bl", "ln"     # Mia to the rail, the rail to Ben, Ben to Leo, Leo to the notebook


def book(*xs, start=8001, nums=True):
    out = []
    for x in xs:
        if x.endswith("!"):
            out.append({"t": x[:-1], "k": "red"})
        elif x.endswith("+"):
            out.append({"t": x[:-1], "k": "new"})
        else:
            out.append(x)
    return {"lines": out, "from": start, "nums": nums}


MORNING = book("p05", "p06", "p07", "p08", "p09", "p10", start=8005)

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Mia, the cashier, stands at the front, next to a rail with slips on the left. "
           "Ben, the runner, stands between the rail and Leo, the barista, who stands behind a counter in the middle. "
           "An open notebook stands on the right. A stopwatch stands behind Ben, an alarm clock at the back on the left, and a card at the "
           "back on the right.",
    "legend": [["a slip", "req"], ["a bundle of slips", "heavy"], ["got it", "back"], ["a line in the notebook", "write"]],
    "view": {"wide": [-350, -170, 700, 420], "phone": [-170, -226, 340, 470]},
    "slots": {
        "top": {"wide": [0, -152], "phone": [0, -208]},
        "left": {"wide": [-200, -96], "phone": [0, 196]},
        "right": {"wide": [200, -96], "phone": [0, 226]},
    },
    "things": {
        "mia": {"kind": "Person", "at": [5, -12], "phone": [6, -8], "name": "Mia, cashier",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#a0703c"}},
        "rail": {"kind": "Rail", "at": [0, -12], "phone": [0, -9], "name": "Slip rail",
                 "opts": {"orders": ["11", "12"], "slots": 6}},
        "ben": {"kind": "Person", "at": [0, -6], "phone": [0, -5], "name": "Ben, runner", "tag": "over",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "leo": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Leo, barista",
                "opts": {"sign": "leader", "skin": "medium", "hair": "#2b211c", "shirt": "orange"}},
        "book": {"kind": "ReadPage", "at": [12, 0], "phone": [7, 0], "name": "Leo's notebook", "tag": "over", "opts": MORNING},
        "watch": {"kind": "Stopwatch", "at": [-7, 7], "phone": [-5, 5], "name": "linger.ms", "opts": {"value": 0.2}},
        "alarm": {"kind": "AlarmClock", "at": [-10, 0], "phone": [-8, 0], "name": "Deadline"},
        "card": {"kind": "NoteCard", "at": [0, 10], "phone": [0, 8], "name": "Leo's memory", "tag": "over",
                 "opts": {"title": "Leo keeps", "rows": ["last 5", "bundles", "per runner"]}},
    },
    "links": {
        M_R: ["mia", "rail", {"heads": "end"}],
        R_B: ["rail", "ben", {"heads": "end"}],
        B_L: ["ben", "leo", {"heads": "both"}],
        L_N: ["leo", "book", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: send() queues the record and returns
            "part": 0,
            "title": "Mia pins the slip and serves the next",
            "chips": ["`send()` returns a `Future`", "The record waits in a batch in memory",
                      "The return means queued, not written"],
            "show": ["mia", "rail", "ben", "leo", "book"],
            "beats": [
                {"say": "At the morning rush, Mia, the cashier, writes each payment on a slip and pins it on the rail.",
                 "mark": ["mia"], "move": [[M_R, "req", 0]],
                 "notes": [["top", "a slip: one payment event", "sand"]]},
                {"say": "Then she serves the next customer. In the code, `send()` returns when the slip is on the rail.",
                 "voice": "Then she serves the next customer. In the code, send returns when the slip is on the rail.",
                 "mark": ["rail"], "move": [[M_R, "req", 0]],
                 "notes": [["top", "send(): queued, not written", "danger"]]},
                {"say": "Ben, the runner, takes the slips to Leo later. Mia learns the outcome only from a callback.",
                 "mark": ["ben"], "set": {"rail": {"orders": []}},
                 "move": [[R_B, "heavy", 0], [B_L, "heavy", 700], [L_N, "write", 1400]],
                 "notes": [["left", "Ben: the sender thread", "sand"]]},
                {"say": "The first slip of the morning took 24 or 25 ms. Ben had to find Leo first.",
                 "voice": "The first slip of the morning took twenty-four or twenty-five milliseconds. Ben had to find Leo first.",
                 "mark": ["leo"], "set": {"rail": {"orders": []}}, "move": [[B_L, "back", 0, "back"]],
                 "notes": [["right", "the next slips: 7 to 15 ms", "plain"]]},
                {"say": "So a customer leaves before the payment is in the notebook. When does Ben set off?",
                 "mark": ["book"], "set": {"rail": {"orders": []}}},
            ],
        },
        {   # chapter 2, part 2: a batch leaves when it is full, or after linger.ms
            "part": 1,
            "title": "Ben leaves when full, or after 5 ms",
            "chips": ["`batch.size` 16,384 bytes, `linger.ms` 5", "About 4 records in a request at 5 ms",
                      "Each record waits about `linger.ms`"],
            "show": ["mia", "rail", "ben", "leo", "book", "watch"],
            "set": {"rail": {"orders": ["11", "12", "13", "14"]}},
            "beats": [
                {"say": "Ben does not run for each slip. He takes a bundle when it is full or 5 ms old, whichever comes first.",
                 "voice": "Ben does not run for each slip. He takes a bundle when it is full or five milliseconds old, whichever comes first.",
                 "mark": ["ben"], "move": [[R_B, "heavy", 0]]},
                {"say": "In the code, these are `batch.size`, 16,384 bytes, and `linger.ms`, 5 by default.",
                 "voice": "In the code, these are the batch size, sixteen thousand three hundred eighty-four bytes, and linger, five by default.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.5}},
                 "notes": [["left", "Kafka 4.0 changed linger.ms from 0 to 5", "plain"]]},
                {"say": "With `linger.ms` at 0, a trip carried about 1 slip. At 5 it carried about 4, and at 50 about 25.",
                 "voice": "With linger at zero, a trip carried about one slip. At five, it carried about four, and at fifty, about twenty-five.",
                 "mark": ["ben"], "set": {"rail": {"orders": []}},
                 "move": [[R_B, "heavy", 0], [B_L, "heavy", 700], [L_N, "write", 1400]],
                 "notes": [["right", "lz4: a batch shrinks to 0.30 of its size", "mint"]]},
                {"say": "The price is the wait: each slip waits about `linger.ms`.",
                 "voice": "The price is the wait: each slip waits about the linger time.",
                 "mark": ["watch"], "set": {"rail": {"orders": []}, "watch": {"value": 0.5}}},
                {"say": "Then one morning, Leo freezes and answers nothing.",
                 "mark": ["leo"], "set": {"rail": {"orders": []}, "leo": {"sleep": True}}},
            ],
        },
        {   # chapter 3, part 3: retries end at the delivery deadline
            "part": 2,
            "title": "A failed send means unknown, not lost",
            "chips": ["`delivery.timeout.ms`, 120,000 ms by default", "`pay-11` failed, and is at offset 8011",
                      "A new send of a failed payment is a copy"],
            "show": ["mia", "rail", "ben", "leo", "book", "alarm"],
            "set": {"leo": {"sleep": True}, "rail": {"orders": ["11", "12", "13", "14", "15"]},
                    "book": book("p07", "p08", "p09", "p10", start=8007)},
            "beats": [
                {"say": "Leo freezes at the counter, and Ben tries again and again. In the code, the producer retries by itself.",
                 "mark": ["ben"], "move": [[B_L, "heavy", 0], [B_L, "heavy", 900]]},
                {"say": "Retries end at `delivery.timeout.ms`, 120,000 ms by default. The demo sets 5,000 ms.",
                 "voice": "Retries end at the delivery timeout, one hundred twenty thousand milliseconds by default. The demo sets five thousand.",
                 "mark": ["alarm"], "set": {"alarm": {"ringing": True}},
                 "notes": [["left", "the clock starts when send() returns", "plain"]]},
                {"say": "Slips `pay-11` to `pay-15` fail after 5,000 ms with a `TimeoutException`.",
                 "voice": "Payments eleven to fifteen fail after five thousand milliseconds with a timeout exception.",
                 "mark": ["mia"], "set": {"alarm": {"ringing": True}},
                 "notes": [["left", "pay-11 to pay-15: TimeoutException", "danger"]]},
                {"say": "Then Leo wakes and writes `pay-11` and `pay-12` anyway. The notebook gets 27 lines for 30 payments.",
                 "voice": "Then Leo wakes and writes payments eleven and twelve anyway. The notebook gets twenty-seven lines for thirty payments.",
                 "mark": ["book"], "set": {"leo": {"sleep": False}, "rail": {"orders": ["13", "14", "15"]},
                                          "book": book("p07", "p08", "p09", "p10", "p11+", "p12+", start=8007)},
                 "move": [[L_N, "write", 0]],
                 "notes": [["right", "pay-11 at 8011, pay-12 at 8012", "danger"]]},
                {"say": "So a failed send means unknown. Are the retries of Ben safe?",
                 "mark": ["ben"], "set": {"leo": {"sleep": False}, "rail": {"orders": ["13", "14", "15"]},
                                         "book": book("p07", "p08", "p09", "p10", "p11", "p12", start=8007)}},
            ],
        },
        {   # chapter 4, part 4: the idempotent producer drops retries
            "part": 3,
            "title": "Numbered slips stop the second latte",
            "chips": ["A producer id and a sequence number", "Plain: 32 records for 30; idempotent: 30, in order",
                      "A new `send()` after a timeout is a new record"],
            "show": ["mia", "rail", "ben", "leo", "book", "card"],
            "set": {"rail": {"orders": []}},
            "beats": [
                {"say": "Without numbers, a retry is a new slip. Leo writes a bundle, his answer gets lost, and Ben brings it again.",
                 "mark": ["ben"], "set": {"book": book("p11", "p12", start=8092)},
                 "move": [[B_L, "heavy", 0], [B_L, "heavy", 1000]]},
                {"say": "In the plain run, 30 payments made 32 lines, with `pay-12` twice and `pay-14` before `pay-13`.",
                 "voice": "In the plain run, thirty payments made thirty-two lines, with payment twelve twice and fourteen before thirteen.",
                 "mark": ["book"], "set": {"book": book("p11", "p12", "p14!", "p13!", "p12!", "p11!", start=8092)},
                 "notes": [["right", "offsets 8092 to 8097", "danger"]]},
                {"say": "Each slip carries a producer id and a sequence number. Leo remembers the last 5 bundles of each runner.",
                 "voice": "Each slip carries a producer id and a sequence number. Leo remembers the last five bundles of each runner.",
                 "mark": ["card"], "set": {"book": book("p11", "p12", "p14!", "p13!", "p12!", "p11!", start=8092)},
                 "notes": [["left", "the idempotent producer, on by default", "sand"]]},
                {"say": "Leo drops a repeat and answers again. Now 30 payments make 30 lines, in order.",
                 "voice": "Leo drops a repeat and answers again. Now thirty payments make thirty lines, in order.",
                 "mark": ["book"], "set": {"book": book("p11+", "p12+", "p13+", "p14+", "p15+", nums=False)},
                 "move": [[B_L, "heavy", 0], [B_L, "back", 800, "back"]]},
                {"say": "But a new slip after a timeout gets a new number. Who can turn the numbers off?",
                 "mark": ["mia"], "set": {"book": book("p11", "p12", "p13", "p14", "p15", nums=False)},
                 "notes": [["left", "a new send: a new sequence number", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: acks=all, or idempotence turns off; back to the first scene
            "part": 4,
            "title": "A faster ack turns the numbers off",
            "chips": ["`acks=all` with `enable.idempotence=true`", "`acks=1` turns idempotence off",
                      "No warning, unless you name both"],
            "callout": ["warn", "Rule", "Set enable.idempotence=true and acks=all by name in each producer of payments."],
            "show": ["mia", "rail", "ben", "leo", "book", "card"],
            "set": {"rail": {"orders": []}, "card": {"title": "acks", "rows": ["all: ISR", "1: leader", "0: no wait"]},
                    "book": book("p11", "p12", "p13", "p14", "p15", nums=False)},
            "beats": [
                {"say": "Leo can answer Ben at three moments. With `acks=all`, the default, he waits for each in-sync copy.",
                 "voice": "Leo can answer Ben at three moments. With acks all, the default, he waits for each in sync copy.",
                 "mark": ["leo"], "move": [[B_L, "heavy", 0], [B_L, "back", 900, "back"]]},
                {"say": "With `acks=1`, he answers after his own write. With `acks=0`, nobody answers.",
                 "voice": "With acks one, he answers after his own write. With acks zero, nobody answers.",
                 "mark": ["card"]},
                {"say": "A colleague sets `acks=1` for speed. The numbers need `acks=all`, so the producer turns them off with no warning.",
                 "voice": "A colleague sets acks one for speed. The numbers need acks all, so the producer turns them off with no warning.",
                 "mark": ["card"], "set": {"card": {"title": "acks", "rows": ["all: ISR", "1: leader", "0: no wait"], "mark": "bad"}},
                 "notes": [["left", "idempotence off, with no warning", "danger"]]},
                {"say": "Set `enable.idempotence=true` and `acks=all` by name. Then the same change fails at start-up.",
                 "voice": "Set enable idempotence to true, and acks all, by name. Then the same change fails at start-up.",
                 "mark": ["card"], "set": {"card": {"title": "acks", "rows": ["all: ISR", "1: leader", "0: no wait"], "mark": "ok"}},
                 "notes": [["left", "a ConfigException at start-up", "mint"]]},
                {"say": "The next morning, 30 payments make 30 lines. Does each producer of yours name its `acks`?",
                 "voice": "The next morning, thirty payments make thirty lines. Does each producer of yours name its acks?",
                 "mark": ["book"], "set": {"card": {"title": "acks", "rows": ["all: ISR", "1: leader", "0: no wait"], "mark": "ok"}},
                 "move": [[M_R, "req", 0], [L_N, "write", 600]],
                 "notes": [["top", "acks=all and idempotence, by name", "mint"]]},
            ],
        },
    ],
}
