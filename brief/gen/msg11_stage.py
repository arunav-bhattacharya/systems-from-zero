"""The stage of lesson msg-11: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg11.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop on a sale day. Each slip on the rail is one receipt text to send.
2. The people: Ivy, Leo and Anna, three baristas (the members of a group).
3. The stake: each rail has one owner. Six rails give 30 texts a second, the sale brings 300 a second, and the pile
   grows by 270 each second while Leo and Anna wait.
4. The search: one rail, from near: Ivy owns it and gets all 12 slips, and the others get none.
5. The first fix: more rails. Keys move to other rails, and the extra rails stay empty most of the year.
6. The turn: any free barista takes the next slip, clips a timer to it and makes a tally mark (a share group, a lock,
   the delivery count). A timer that rings frees the slip, five marks put it on the manager's spike, and an accepted
   slip stays in the notebook. The limit: the slips finish in any order.
7. The return: the next sale day, three baristas share one rail, 4 slips each, and Leo only fetches slips. In your
   code: which thread calls poll?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with slips on a rail
is the course picture for a queue of work, the alarm clock is a timeout, the manager's spike is the dead-letter topic
(the same spike as in the lesson on dead letters), the notebook is the course picture for the log, and the bell is a
signal to a thread that waits. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook and the rail are on the centre line. Ivy
(left) and Anna (right) are a mirror pair in front of the rail, and Leo (left) and the spike (right) are a mirror
pair behind it; each has a link to the rail. The alarm clock and the tally are a mirror pair in front. The bell, at
the front, has a link from Ivy.
"""

RI, RA, RL, RS, IB = "ri", "ra", "rl", "rs", "ib"

ALL = ["book", "leo", "spike", "rail", "ivy", "anna", "clock", "tally"]


def rail(*xs):
    return {"orders": list(xs), "slots": 6}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. A rail with order slips stands in the middle, and the notebook lies behind it. "
           "Ivy stands at a desk in front on the left and Anna in front on the right. Leo stands at a desk behind on "
           "the left, and the manager's spike stands behind on the right. An alarm clock and a tally stand at the "
           "front.",
    "legend": [["a slip that a barista takes", "req"], ["a slip that goes back", "back"],
               ["a slip to the spike", "write"], ["the bell: wakeup()", "kill"]],
    "view": {"wide": [-350, -214, 700, 450], "phone": [-170, -240, 340, 524]},
    "slots": {
        "top": {"wide": [0, -196], "phone": [0, -222]},
        "left": {"wide": [-200, 212], "phone": [0, 236]},
        "right": {"wide": [200, 212], "phone": [0, 264]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-9, 9], "phone": [-10, 10], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 9, "fresh": False}},
        "leo": {"kind": "ServiceDesk", "at": [-12, 0], "phone": [-8, 0], "name": "Leo", "tag": "over",
                "opts": {"sign": "texts", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "spike": {"kind": "SlipPin", "at": [0, 12], "phone": [0, 8], "name": "Manager's spike", "tag": "over",
                  "opts": {"slips": []}},
        "rail": {"kind": "Rail", "at": [0, 0], "phone": [0, 0], "name": "Rail: one partition", "tag": "over",
                 "opts": rail("0", "1", "2", "3", "4", "5")},
        "ivy": {"kind": "ServiceDesk", "at": [0, -12], "phone": [0, -8], "name": "Ivy",
                "opts": {"sign": "texts", "skin": "deep", "hair": "#1f1a17", "bun": True, "shirt": "orange"}},
        "anna": {"kind": "ServiceDesk", "at": [12, 0], "phone": [8, 0], "name": "Anna",
                 "opts": {"sign": "texts", "skin": "medium", "hair": "#2b211c", "glasses": True}},
        "clock": {"kind": "AlarmClock", "at": [10, -6], "phone": [9, -6], "name": "Timer: the lock"},
        "tally": {"kind": "Tally", "at": [6, -10], "phone": [6, -9], "name": "Tally marks",
                  "opts": {"total": "1", "marks": 1}},
        "bell": {"kind": "Bell", "at": [8, -12], "phone": [10, -8], "name": "Bell"},
    },
    "links": {
        RI: ["rail", "ivy", {"heads": "end"}],
        RA: ["rail", "anna", {"heads": "end"}],
        RL: ["rail", "leo", {"heads": "end"}],
        RS: ["rail", "spike", {"heads": "end"}],
        IB: ["ivy", "bell", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: where a consumer group stops
            "part": 0,
            "title": "One barista per rail, so the rest wait",
            "chips": ["A consumer group: one member for each partition", "6 partitions: at most 30 texts a second",
                      "Extra members wait with no work"],
            "show": ALL,
            "links": {RA: "hide", RL: "hide", RS: "hide"},
            "beats": [
                {"say": "It is a sale day at your coffee shop, and each slip is one receipt text.",
                 "mark": ["rail"], "move": [[RI, "req", 0], [RI, "req", 800]],
                 "notes": [["top", "a slip: one text; the rail: a partition", "sand"]]},
                {"say": "Each rail has one owner, and a text takes 200 ms: 30 texts a second for six rails.",
                 "voice": "Each rail has one owner, and a text takes two hundred milliseconds: thirty texts a second for six rails.",
                 "mark": ["ivy"], "move": [[RI, "req", 0]]},
                {"say": "The sale brings 300 a second, and the pile grows by 270 each second. More rails stay empty most of the year.",
                 "voice": "The sale brings three hundred a second, and the pile grows by two hundred seventy each second. More rails stay empty most of the year.",
                 "mark": ["rail"], "set": {"rail": rail("0", "1", "2", "3", "4", "5")},
                 "notes": [["left", "the pile grows by 270 each second", "danger"]]},
                {"say": "Leo and Anna come to help, but Ivy owns the rail and gets all 12 slips.",
                 "voice": "Leo and Anna come to help, but Ivy owns the rail and gets all twelve slips.",
                 "mark": ["leo", "anna"], "set": {"leo": {"sleep": True}, "anna": {"sleep": True}},
                 "notes": [["right", "the other two members get none", "danger"]]},
                {"say": "In the code, a share group lets any free barista take the next slip.",
                 "mark": ["rail"], "links": {RA: "solid", RL: "solid"},
                 "move": [[RI, "req", 0], [RL, "req", 300], [RA, "req", 600]],
                 "notes": [["top", "a share group: 4 records each", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: a lock on each record
            "part": 1,
            "title": "A timer on each slip frees it again",
            "chips": ["`share.record.lock.duration.ms`: 30000", "c2 gets 0 and 1 again at 21.1 s",
                      "A slow member looks like a dead one"],
            "show": ALL,
            "links": {RS: "hide"},
            "beats": [
                {"say": "In the code, a barista clips a timer to each slip: a lock of 30 seconds.",
                 "voice": "In the code, a barista clips a timer to each slip: a lock of thirty seconds.",
                 "mark": ["clock"],
                 "notes": [["top", "the lock: 30 seconds by default", "sand"]]},
                {"say": "In the demo the timer is 15 seconds. Ivy takes slips 0 and 1, and then freezes.",
                 "voice": "In the demo the timer is fifteen seconds. Ivy takes slips zero and one, and then freezes.",
                 "mark": ["ivy"], "set": {"rail": rail("", "", "2", "3", "4", "5")}, "move": [[RI, "req", 0]]},
                {"say": "At 11.6 seconds, Leo gets slips 2 to 5, but not 0 and 1.",
                 "voice": "At eleven point six seconds, Leo gets slips two to five, but not zero and one.",
                 "mark": ["leo"], "set": {"ivy": {"sleep": True}, "rail": rail("", "", "", "", "", "")},
                 "move": [[RL, "req", 0], [RL, "req", 400]]},
                {"say": "At 21.1 seconds, the timer rings, and Leo gets 0 and 1 with a second tally mark.",
                 "voice": "At twenty-one point one seconds, the timer rings, and Leo gets zero and one with a second tally mark.",
                 "mark": ["clock"], "set": {"ivy": {"sleep": True}, "clock": {"ringing": True},
                                            "tally": {"total": "2", "marks": 2}, "rail": rail("", "", "", "", "", "")},
                 "move": [[RI, "back", 0, "back"], [RL, "req", 800]],
                 "notes": [["left", "15.0 seconds after the freeze", "plain"]]},
                {"say": "Ivy never left the group, so slow and dead look the same. How does a barista answer a slip?",
                 "mark": ["ivy"], "set": {"ivy": {"sleep": True}, "tally": {"total": "2", "marks": 2},
                                          "rail": rail("", "", "", "", "", "")},
                 "notes": [["top", "set the lock above the slowest record", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: release, reject, and the limit
            "part": 2,
            "title": "Five tally marks put a slip on the spike",
            "chips": ["ACCEPT, RELEASE, REJECT or RENEW", "Offset 0: 5 deliveries, then archived",
                      "A DLQ record has headers and a null value"],
            "callout": ["insight", "Rule", "Release a failure that can pass. Reject a failure that cannot."],
            "show": ALL,
            "set": {"rail": rail("0", "1", "2", "3", "4", "5")},
            "links": {RI: "hide", RL: "hide"},
            "beats": [
                {"say": "A barista answers each slip: accept when done, release to give it back, or reject.",
                 "mark": ["anna"], "move": [[RA, "req", 0]],
                 "notes": [["top", "ACCEPT, RELEASE, REJECT, RENEW", "sand"]]},
                {"say": "Slip 3 has a bad phone number, so Anna rejects it onto the manager's spike.",
                 "voice": "Slip three has a bad phone number, so Anna rejects it onto the manager's spike.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["off 3"]}, "rail": rail("0", "1", "2", "", "4", "5")},
                 "move": [[RS, "write", 0]],
                 "notes": [["right", "offset 3: rejected by client", "plain"]]},
                {"say": "Anna releases slip 0 each time, so it comes back with one more tally mark.",
                 "voice": "Anna releases slip zero each time, so it comes back with one more tally mark.",
                 "mark": ["tally"], "set": {"spike": {"slips": ["off 3"]}, "tally": {"total": "4", "marks": 4},
                                            "rail": rail("0", "", "", "", "", "")},
                 "move": [[RA, "req", 0], [RA, "back", 800, "back"], [RA, "req", 1600]]},
                {"say": "On the fifth mark, the release archives it. Slip 0 goes on the spike too.",
                 "voice": "On the fifth mark, the release archives it. Slip zero goes on the spike too.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["off 3", "off 0"]}, "tally": {"total": "5", "marks": 5},
                                            "rail": rail("", "", "", "", "", "")},
                 "move": [[RS, "write", 0]],
                 "notes": [["right", "offset 0: delivery count 5", "danger"]]},
                {"say": "In the code, the spike is a `dlq.` topic, with headers and no value. Where does an accepted slip go?",
                 "voice": "In the code, the spike is a D L Q topic, with headers and no value. Where does an accepted slip go?",
                 "mark": ["spike"], "set": {"spike": {"slips": ["off 3", "off 0"]}, "tally": {"total": "5", "marks": 5},
                                            "rail": rail("", "", "", "", "", "")}},
            ],
        },
        {   # chapter 4, part 4: a queue built on a log
            "part": 3,
            "title": "An accepted slip stays in the notebook",
            "chips": ["A queue built on a log", "`log.retention.hours` 168: 7 days",
                      "No order for a key or a partition"],
            "show": ALL,
            "set": {"rail": rail("", "", "", "", "", ""), "spike": {"slips": ["off 3", "off 0"]},
                    "tally": {"total": "1", "marks": 1}},
            "links": {RS: "hide"},
            "beats": [
                {"say": "At a coffee shop, a finished slip goes in the bin. In the code, an accept changes only a state.",
                 "mark": ["rail"],
                 "notes": [["top", "ACCEPT changes only the state of the group", "sand"]]},
                {"say": "The record stays in the notebook until retention deletes it: 168 hours, or 7 days.",
                 "voice": "The record stays in the notebook until retention deletes it: one hundred sixty-eight hours, or seven days.",
                 "mark": ["book"], "set": {"book": {"rows": 9, "fresh": True}},
                 "notes": [["top", "the record stays in the log", "mint"]]},
                {"say": "So a second group, or a replay next month, can still read it.",
                 "mark": ["book"]},
                {"say": "The price is order. Slip 0 was done after slips 1 to 5, so a refund can pass its payment.",
                 "voice": "The price is order. Slip zero was done after slips one to five, so a refund can pass its payment.",
                 "mark": ["rail"],
                 "notes": [["left", "no order for a key", "danger"]]},
                {"say": "So a ledger keeps a rail with one owner. How many rails does a ledger need?",
                 "mark": ["ivy"],
                 "notes": [["right", "texts: share group; ledger: consumer group", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: partition count and lag
            "part": 4,
            "title": "Watch the pile on each rail, not the sum",
            "chips": ["Lag: log end minus the committed offset", "Lags 0, 1000 and 1000: a sum of 2000",
                      "A total hides two stuck partitions"],
            "show": ALL,
            "set": {"rail": rail("0", "1", "2", "3", "4", "5"), "tally": {"total": "1", "marks": 1}},
            "links": {RS: "hide"},
            "beats": [
                {"say": "With assumed rates, a ledger reader handles 400 of 6,000 a second. So take 16 rails.",
                 "voice": "With assumed rates, a ledger reader handles four hundred of six thousand a second. So take sixteen rails.",
                 "mark": ["rail"],
                 "notes": [["top", "assumed rates, not measured", "plain"]]},
                {"say": "Then watch the slips that wait on each rail. In the demo, the lags are 0, 1,000 and 1,000.",
                 "voice": "Then watch the slips that wait on each rail. In the demo, the lags are zero, one thousand and one thousand.",
                 "mark": ["rail"],
                 "notes": [["left", "partition 0: lag 0", "mint"], ["right", "partitions 1 and 2: lag 1000 each", "danger"]]},
                {"say": "2000 says little: 5 seconds at 400 a second, over an hour at 0.5.",
                 "voice": "Two thousand says little: five seconds at four hundred a second, over an hour at zero point five.",
                 "mark": ["rail"],
                 "notes": [["top", "a total of 2000 says little", "danger"]]},
                {"say": "Alert on a pile that grows. Two stuck rails beside a healthy one point to a poison pill.",
                 "mark": ["rail"],
                 "notes": [["top", "alert on lag that grows", "mint"]]},
                {"say": "Back at the counter, Leo now only fetches slips. Why?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 6, part 6: wrap the poll loop; back to the first scene
            "part": 5,
            "title": "One fetches, and a bell stops the fetch",
            "chips": ["Poll on its own thread; `wakeup()` to stop", "It ended in 504 to 526 ms",
                      "A consumer is not thread-safe"],
            "callout": ["warn", "Rule", "Only the poll thread touches the consumer. Others call wakeup()."],
            "show": ["book", "leo", "spike", "rail", "ivy", "anna", "bell"],
            "set": {"rail": rail("0", "1", "2", "3", "4", "")},
            "links": {RS: "hide", RA: "hide"},
            "beats": [
                {"say": "Only one thread may touch a consumer. So Leo fetches each slip and hands it to Ivy.",
                 "mark": ["leo"], "move": [[RL, "req", 0], [RI, "req", 900]], "links": {IB: "hide"}},
                {"say": "In the code, Leo is the poll thread, and Ivy is the worker.",
                 "mark": ["leo", "ivy"], "links": {IB: "hide"},
                 "notes": [["left", "poll on kafka-poll; the worker on main", "plain"]]},
                {"say": "When the work is done, Ivy rings the bell: `wakeup()`. Leo stops waiting at once and closes.",
                 "voice": "When the work is done, Ivy rings the bell: wake up. Leo stops waiting at once and closes.",
                 "mark": ["bell"], "set": {"bell": {"ringing": True}}, "links": {IB: "solid"},
                 "move": [[IB, "kill", 0]],
                 "notes": [["left", "WakeupException, then close", "mint"]]},
                {"say": "The demo ended in 504 to 526 ms. Without the bell, the poll waits 10 seconds.",
                 "voice": "The demo ended in five hundred four to five hundred twenty-six milliseconds. Without the bell, the poll waits ten seconds.",
                 "mark": ["leo"], "set": {"leo": {"sleep": True}}, "links": {IB: "hide"},
                 "notes": [["right", "without wakeup(): the full 10 s", "danger"]]},
                {"say": "The next sale day, three baristas share one rail, 4 slips each. In your code, which thread calls poll?",
                 "voice": "The next sale day, three baristas share one rail, four slips each. In your code, which thread calls poll?",
                 "mark": ["rail"], "links": {RA: "solid", IB: "hide"},
                 "move": [[RI, "req", 0], [RL, "req", 300], [RA, "req", 600]],
                 "notes": [["top", "which thread calls poll?", "mint"]]},
            ],
        },
    ],
}
