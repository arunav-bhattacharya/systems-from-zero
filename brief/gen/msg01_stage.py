"""The stage of lesson msg-01: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee shop at the morning rush. Each card payment, such as
   `auth acct-17 40.00 EUR`, goes on a slip, and two stations need each slip: the ledger and the fraud check.
2. The people: Omar at the till (the producer), and Anna and Ben, the two baristas of the ledger station (two
   consumers on one queue).
3. The stake: the fraud barista steps out for an update, and Omar can only drop the slip, keep it in his pocket, or
   wait. Later a walk-out books a payment twice, and the bookings of acct-17 come out of order.
4. The search: one slip, from near: when may it leave the rail?
5. The first fix that fails: take the slip off the rail at once (auto-ack), or let each barista hold a big handful
   (prefetch 100). Auto-ack lost 459 of 1,000 payments, and prefetch 100 with crashes put 357 out of order.
6. The turn: the slip stays above the station until the work is done (the ack comes last), one slip in hand keeps the
   order, and a slip that fails past the limit goes on the manager's spike (the DLQ).
7. The return: the next morning the rails flow, and the spike holds one slip for a person. But an acked slip is gone.
   In your code: does the ack come after the work, and where do yesterday's payments live?

The picture is the analogy of the lesson (brief/retrofit/msg-01.md and the key "analogy"): the coffee counter with
slips on a rail, the course picture for a work queue and its retries (found-03, dist-01, sql-09). The till prints one
slip for each rail that is bound to it: the fanout exchange. The manager's spike is the dead-letter queue, the same
spike as in the lesson on poison messages. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar and his till are on the centre line at the front,
and the spike is on the centre line at the back. The ledger rail (left) and the fraud rail (right) are a mirror pair
with links from the till along v = -6 and u = 6. Anna stands behind the ledger rail (link along u = -4), and the spike is on the centre line behind
her. Ben (at the left end of the ledger rail, v = -6) and the fraud barista (behind the fraud rail, u = 6) are a
mirror pair.
"""

TL, TR, LA, LB, RF = "tl", "tr", "la", "lb", "rf"   # the till to the rails, the ledger rail to Anna and Ben,
                                                     # the fraud rail to the fraud barista

STOP = {"n": "", "kind": "stop"}


def rail(*xs):
    return {"orders": [STOP if x == "X" else x for x in xs], "slots": 5}


OMAR = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "medium", "hair": "#2b211c"}
ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
FRAUD = {"role": "person", "shirt": "purple", "face": "left", "hold": "none", "skin": "mid", "hair": "#3b2a20"}
BEN = {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17",
       "glasses": True}

ALL = ["omar", "till", "railL", "railR", "anna", "ben", "fraud", "spike"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Omar stands at the front by the till. Two rails with order slips stand in "
           "the middle: the ledger rail on the left and the fraud rail on the right. Anna and Ben, "
           "the two ledger baristas, stand at the ledger rail. The fraud barista stands behind the fraud rail, and the "
           "manager's spike stands at the back.",
    "legend": [["a payment slip", "req"], ["the ack: done", "back"], ["a slip that comes back", "kill"],
               ["the slip that always fails", "poison"]],
    "view": {"wide": [-350, -170, 700, 380], "phone": [-170, -200, 340, 480]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -184]},
        "left": {"wide": [-226, 176], "phone": [0, 226]},
        "right": {"wide": [226, 176], "phone": [0, 256]},
    },
    "things": {
        "spike": {"kind": "SlipPin", "at": [-5, 5], "phone": [-4, 4], "name": "Manager's spike", "tag": "over",
                  "opts": {"slips": []}},
        "anna": {"kind": "Person", "at": [-4, 0], "phone": [0, 1], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Person", "at": [-9, -6], "phone": [-4, -6], "name": "Ben", "opts": BEN},
        "railL": {"kind": "Rail", "at": [-4, -6], "phone": [0, -6], "name": "Ledger rail",
                  "opts": rail("m1", "m2", "m3", "m4", "m5")},
        "railR": {"kind": "Rail", "at": [6, 4], "phone": [6, 0], "name": "Fraud rail",
                  "opts": rail("m1", "m2", "m3", "m4", "m5")},
        "fraud": {"kind": "Person", "at": [6, 9], "phone": [6, 4], "name": "Fraud", "opts": FRAUD},
        "till": {"kind": "Till", "at": [6, -6], "phone": [6, -6], "name": "Till (exchange)"},
        "omar": {"kind": "Person", "at": [9, -9], "phone": [9, -9], "name": "Omar", "opts": OMAR},
    },
    "links": {
        TL: ["till", "railL", {"heads": "end"}],
        TR: ["till", "railR", {"heads": "end"}],
        LA: ["railL", "anna", {"heads": "both"}],
        LB: ["railL", "ben", {"heads": "both"}],
        RF: ["railR", "fraud", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a broker holds what a reader misses
            "part": 0,
            "title": "The rail waits when a barista steps out",
            "chips": ["A webhook: one HTTP call for each consumer", "Drop, keep in memory, or wait",
                      "A restart of the producer loses its memory"],
            "show": ALL,
            "set": {"railL": rail(), "railR": rail()},
            "links": {TL: "dashed", TR: "dashed"},
            "beats": [
                {"say": "It is the morning rush. Omar takes a card payment, `auth acct-17 40.00 EUR`.",
                 "voice": "It is the morning rush. Omar takes a card payment: auth, account seventeen, forty euros.",
                 "mark": ["omar"],
                 "notes": [["top", "one payment: auth acct-17 40.00 EUR", "sand"]]},
                {"say": "The ledger and the fraud check need it, so Omar walks a slip to each station.",
                 "mark": ["anna", "fraud"], "move": [[TL, "req", 0], [TR, "req", 300]]},
                {"say": "Then the fraud barista steps out for an update. Omar can drop the slip, keep it in his pocket, or wait.",
                 "mark": ["fraud"], "dim": ["fraud"],
                 "notes": [["right", "the fraud check restarts", "danger"]]},
                {"say": "A dropped slip never reaches fraud, and a restart empties his pocket. A wait holds up each customer.",
                 "mark": ["omar"], "dim": ["fraud"],
                 "notes": [["top", "drop, keep in memory, or wait: all bad", "danger"]]},
                {"say": "So Omar clips each slip to a rail. In the code, the rail is a queue in a broker.",
                 "mark": ["railR"], "dim": ["fraud"], "set": {"railR": rail("m1"), "railL": rail("m1")},
                 "links": {TL: "solid", TR: "solid"},
                 "notes": [["top", "a broker holds the slip until fraud is back", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: an exchange copies, a queue holds
            "part": 1,
            "title": "The till prints one slip for each rail",
            "chips": ["A fanout exchange and three bound queues", "One publish, one copy in each queue",
                      "A second get on `ledger` finds nothing"],
            "show": ALL,
            "set": {"railL": rail(), "railR": rail()},
            "beats": [
                {"say": "Omar rings the payment one time. The till prints one slip for each bound rail.",
                 "mark": ["till"], "set": {"railL": rail("m1"), "railR": rail("m1")},
                 "move": [[TL, "req", 0], [TR, "req", 0]]},
                {"say": "In the code, the till is a fanout exchange. It stores nothing, and each queue holds.",
                 "mark": ["railL", "railR"], "set": {"railL": rail("m1"), "railR": rail("m1")},
                 "notes": [["left", "the queue ledger", "sand"], ["right", "the queue fraud-check", "sand"]]},
                {"say": "The box binds three queues: `ledger`, `fraud-check` and `notify`. One publish gave one copy in each.",
                 "voice": "The box binds three queues: ledger, fraud check and notify. One publish gave one copy in each.",
                 "mark": ["till"], "set": {"railL": rail("m1"), "railR": rail("m1")},
                 "notes": [["top", "fan-out: one queue for each program", "plain"]]},
                {"say": "Anna takes the ledger slip, and a second look finds nothing. The notify copy still waits.",
                 "mark": ["anna"], "move": [[LA, "req", 0]],
                 "set": {"railL": rail(), "railR": rail("m1")},
                 "notes": [["left", "second get on ledger: nothing", "plain"]]},
                {"say": "Anna and Ben share one rail, so each slip goes to one of them. When may the rail forget a slip?",
                 "mark": ["anna", "ben"], "set": {"railL": rail("m2"), "railR": rail("m1")},
                 "move": [[LB, "req", 0]],
                 "notes": [["left", "competing consumers on one queue", "sand"]]},
            ],
        },
        {   # chapter 3, part 3: ack after the work, or lose it
            "part": 2,
            "title": "The slip stays up until the work is done",
            "chips": ["`basicAck` after `book()`, manual acks", "A crash before the ack: redeliver, booked twice",
                      "Auto-ack loses each slip in hand"],
            "show": ALL,
            "set": {"railL": rail("m2", "m3", "m4", "m5")},
            "beats": [
                {"say": "Anna books slip `m2`, and the slip stays above her station. In the code, the ack comes last.",
                 "voice": "Anna books slip M two, and the slip stays above her station. In the code, the ack comes last.",
                 "mark": ["anna"], "move": [[LA, "req", 0]],
                 "notes": [["left", "unacked: set aside for Anna", "plain"]]},
                {"say": "Then Anna walks out before her ack leaves. The broker cannot tell this from a crash before the work.",
                 "mark": ["anna"], "dim": ["anna"],
                 "notes": [["left", "booked, and no ack", "danger"]]},
                {"say": "So `m2` goes back, with `redeliver` set. Ben books it a second time.",
                 "voice": "So M two goes back, with the flag redeliver set. Ben books it a second time.",
                 "mark": ["ben"], "dim": ["anna"], "move": [[LA, "kill", 0, "back"], [LB, "req", 900]],
                 "notes": [["left", "at-least-once: none lost, some twice", "danger"]]},
                {"say": "The box shows it: `m1` comes back with `redelivered` true and `x-delivery-count` 1.",
                 "voice": "The box shows it: M one comes back with redelivered true, and a delivery count of one.",
                 "mark": ["railL"],
                 "notes": [["top", "find the repeat by the message id", "mint"]]},
                {"say": "Auto-ack takes the slip off at once, and a crash loses it. So who books first, Anna or Ben?",
                 "mark": ["railL"],
                 "notes": [["top", "auto-ack: at-most-once, unsafe", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: two consumers finish out of order
            "part": 3,
            "title": "A crash puts a capture before its auth",
            "chips": ["Two consumers, prefetch 1, one queue", "Ledger order `m1 m2 m4 m3 m5`",
                      "A FIFO queue orders only the hand-out"],
            "show": ALL,
            "set": {"railL": rail("m1", "m2", "m3", "m4", "m5")},
            "beats": [
                {"say": "Five slips of `acct-17` wait in order, and Anna and Ben take one at a time.",
                 "voice": "Five slips of account seventeen wait in order, and Anna and Ben take one at a time.",
                 "mark": ["railL"]},
                {"say": "Ben takes `m3`, an auth of 25.00, and Anna takes `m4`, its capture.",
                 "voice": "Ben takes M three, the auth of twenty-five euros, and Anna takes M four, its capture.",
                 "mark": ["anna", "ben"], "set": {"railL": rail("m5")},
                 "move": [[LB, "req", 0], [LA, "req", 300]],
                 "notes": [["left", "m1, m2 booked and acked", "plain"]]},
                {"say": "Ben crashes before his ack, so `m3` goes back to the head. Anna books the capture first.",
                 "voice": "Ben crashes before his ack, so M three goes back to the head. Anna books the capture first.",
                 "mark": ["ben"], "dim": ["ben"], "set": {"railL": rail("m3", "m5")},
                 "move": [[LB, "kill", 0, "back"]],
                 "notes": [["left", "m4 booked: a capture with no auth", "danger"]]},
                {"say": "Then Anna books `m3`, the auth, after its capture. The ledger order is `m1 m2 m4 m3 m5`.",
                 "voice": "Then Anna books M three, the auth, after its capture. The ledger order is M one, two, four, three, five.",
                 "mark": ["anna"], "dim": ["ben"], "set": {"railL": rail("m5")}, "move": [[LA, "req", 0]],
                 "notes": [["left", "m1 m2 m4 m3 m5", "danger"]]},
                {"say": "The rail kept its order, and the work did not. So how many slips may one barista hold?",
                 "mark": ["railL"], "set": {"railL": rail("m5")},
                 "notes": [["top", "fix: single active consumer", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: prefetch
            "part": 4,
            "title": "A bigger handful reorders more payments",
            "chips": ["`basicQos(100)`, the prefetch", "Prefetch 100 with crashes: 357 out of order",
                      "Auto-ack lost 459 of 1,000"],
            "callout": ["insight", "Rule", "Ack after the work, and keep the prefetch small where the order counts."],
            "show": ALL,
            "set": {"railL": rail("m1", "m2", "m3", "m4", "m5")},
            "beats": [
                {"say": "One walk for each slip is slow, so a barista takes a few. In the code, that cap is the prefetch.",
                 "mark": ["anna", "ben"], "set": {"railL": rail("m5")},
                 "move": [[LA, "req", 0], [LA, "req", 300], [LB, "req", 150], [LB, "req", 450]],
                 "notes": [["top", "prefetch: unacked slips in one hand", "sand"]]},
                {"say": "A demo sends 1,000 payments for 10 accounts through a model queue. Prefetch 1 put 0 out of order.",
                 "voice": "A demo sends one thousand payments for ten accounts through a model queue. Prefetch one put zero out of order.",
                 "mark": ["railL"],
                 "notes": [["left", "prefetch 1, crashes: 0", "mint"]]},
                {"say": "Prefetch 10 put 35 out of order, and 131 with crashes.",
                 "voice": "Prefetch ten put thirty-five out of order, and one hundred thirty-one with crashes.",
                 "mark": ["ben"], "move": [[LB, "kill", 0, "back"]],
                 "notes": [["left", "prefetch 10: 35, then 131", "danger"]]},
                {"say": "Prefetch 100 with crashes put 357 out of order. Auto-ack lost 459 of the 1,000.",
                 "voice": "Prefetch one hundred with crashes put three hundred fifty-seven out of order. Auto-ack lost four hundred fifty-nine of the one thousand.",
                 "mark": ["railL"], "move": [[LA, "kill", 0, "back"], [LB, "kill", 200, "back"]],
                 "notes": [["left", "prefetch 100: 357, and 3,808 again", "danger"],
                           ["right", "auto-ack: 459 lost", "danger"]]},
                {"say": "That night, one slip arrives that no barista can make.",
                 "mark": ["railL"], "set": {"railL": rail("X")}},
            ],
        },
        {   # chapter 6, part 6: poison messages and the DLQ; back to the first scene
            "part": 5,
            "title": "After 4 tries, the spike takes the slip",
            "chips": ["`x-delivery-limit` 3 and a dead-letter queue", "4 deliveries, then the DLQ",
                      "After the ack, the queue keeps nothing"],
            "callout": ["warn", "Rule", "Each slip on the spike is a job for a person."],
            "show": ALL,
            "set": {"railL": rail("X")},
            "beats": [
                {"say": "A settlement slip for `m-881` says `\"amount\": \"forty\"`. Anna crashes on it, then Ben.",
                 "voice": "A settlement slip for shop M eight eight one says the amount in words. Anna crashes on it, then Ben.",
                 "mark": ["railL"], "move": [[LA, "poison", 0], [LB, "poison", 900]],
                      "notes": [["left", "a poison message", "danger"]]},
                {"say": "With no settings, the queue gave it out 21 times, then dropped it. Omar sets a limit of 3.",
                 "voice": "With no settings, the queue gave it out twenty-one times, then dropped it. Omar sets a limit of three.",
                 "mark": ["omar"],
                 "notes": [["left", "no settings: 21 deliveries, then gone", "danger"]]},
                {"say": "After four deliveries, the slip goes on the manager's spike. In the code, the spike is a dead-letter queue.",
                 "voice": "After four deliveries, the slip goes on the manager's spike. In the code, the spike is a dead-letter queue.",
                 "mark": ["spike"], "set": {"railL": rail(), "spike": {"slips": ["m-881"]}},
                 "notes": [["top", "settlements.dlq: delivery_limit", "mint"]]},
                {"say": "Next morning, the rails flow, and one slip waits on the spike.",
                 "mark": ["spike"], "set": {"railL": rail("m1", "m2"), "railR": rail("m1"), "spike": {"slips": ["m-881"]}},
                 "move": [[TL, "req", 0], [TR, "req", 0]]},
                {"say": "But each acked slip is gone. In your code, does the ack come last, and where do old payments live?",
                 "mark": ["railL"], "set": {"railL": rail("m2"), "railR": rail(), "spike": {"slips": ["m-881"]}},
                 "move": [[LA, "back", 0, "back"]],
                 "notes": [["top", "a queue forgets each acked message", "danger"]]},
            ],
        },
    ],
}
