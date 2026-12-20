"""The stage of lesson msg-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee shop at the morning rush. Leo makes the drinks in the order of the
   slips on the rail, and a bookmark marks the first slip that is not done.
2. The people: Leo, the barista (the ledger, the consumer), and Omar, the manager, who owns the spike.
3. The stake: slip 2 says 12x50. Leo stops, and each restart stops at the same slip. The bookmark stays at 0 of 6,
   and at 30 payments a second, 108,000 payments wait each hour.
4. The search: one slip, from near: what each restart does, and why the bookmark cannot pass it.
5. The first fix: skip the slip and move the bookmark. The payment is then in no place, and nobody knows.
6. The turn: a few quick tries with a growing wait, then the spike with a note, and the bookmark moves only after the
   spike holds the slip. Long waits go to a second rail with a time on each slip. The later slips of the same
   customer go on the spike behind the first one. The limit: a slip that sticks to the rail never reaches Leo's
   station, so Leo copies it onto the spike himself and steps past it.
7. The return: the next morning the rail flows, and the spike has an owner. In your code: what does your consumer do
   with an exception today?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with slips on a
rail is the course picture for a work queue and its retries, the bookmark is the course picture for a consumer
offset, and the manager's spike is the dead-letter topic (the same spike in the lesson on share groups). Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar, Leo and the bookmark are on the centre line. The
order rail (left) and the retry rail (right) are a mirror pair in front of Leo, with links along u = 0 and v = 0.
The spike (left) and the alarm clock (right) are a mirror pair behind Leo; the spike has a link to Leo along v = 0.
"""

RL, LS, LT = "rl", "ls", "lt"     # the rail to Leo, Leo to the spike, Leo to the retry rail

STOP = {"n": "", "kind": "stop"}


def rail(*xs):
    return {"orders": [STOP if x == "X" else x for x in xs], "slots": 6}


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Leo, the barista, stands in the middle. An order rail with slips is in front "
           "of him on the left, and a second rail for retries on the right. A red bookmark stands at the front. "
           "Behind Leo, a spike for slips stands on the left, Omar the manager stands at the back, and an alarm clock "
           "stands on the right.",
    "legend": [["a payment slip", "req"], ["the slip that cannot be read", "poison"],
               ["a slip to the spike or the retry rail", "write"], ["the spike or rail confirms", "back"]],
    "view": {"wide": [-350, -222, 700, 430], "phone": [-170, -214, 340, 476]},
    "slots": {
        "top": {"wide": [0, -204], "phone": [0, -196]},
        "left": {"wide": [-222, 160], "phone": [0, 206]},
        "right": {"wide": [222, 160], "phone": [0, 236]},
    },
    "things": {
        "omar": {"kind": "Waiter", "at": [-10, 10], "phone": [-9, 9], "name": "Omar, manager", "tag": "over",
                 "opts": {"manager": True, "face": "right", "skin": "medium", "hair": "#2b211c"}},
        "spike": {"kind": "SlipPin", "at": [-9, 0], "phone": [-7, 0], "name": "Manager's spike", "tag": "over",
                  "opts": {"slips": []}},
        "clock": {"kind": "AlarmClock", "at": [0, 9], "phone": [0, 7], "name": "Wait"},
        "leo": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Leo, barista",
                "opts": {"sign": "ledger", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "rail": {"kind": "Rail", "at": [0, -9], "phone": [0, -7], "name": "Order rail",
                 "opts": rail("0", "1", "X", "3", "4", "5")},
        "retry": {"kind": "Rail", "at": [9, 0], "phone": [7, 0], "name": "Retry rail",
                  "opts": {"orders": [], "slots": 4}},
        "bm": {"kind": "Bookmark", "at": [8, -8], "phone": [6, -6], "name": "Bookmark", "opts": {"text": "0"}},
    },
    "links": {
        RL: ["rail", "leo", {"heads": "end"}],
        LS: ["leo", "spike", {"heads": "both"}],
        LT: ["leo", "retry", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a poison pill stops its partition
            "part": 0,
            "title": "One bad slip holds the rail at 0",
            "chips": ["A handler that throws on `12x50`", "3 tries; committed offset 0 of 6",
                      "Each payment behind it waits, with no warning"],
            "show": ["omar", "spike", "clock", "leo", "rail", "retry", "bm"],
            "links": {LS: "hide", LT: "hide"},
            "beats": [
                {"say": "It is the morning rush at your coffee shop. Leo makes each drink in slip order.",
                 "mark": ["leo"], "move": [[RL, "req", 0], [RL, "req", 900]],
                 "notes": [["top", "Leo: the ledger; the rail: one partition", "sand"]]},
                {"say": "Slip 2 says `12x50`: a form let a letter through. In the code, the parse throws, and Leo crashes.",
                 "voice": "Slip two says twelve x fifty: a form let a letter through. In the code, the parse throws, and Leo crashes.",
                 "mark": ["rail"], "move": [[RL, "poison", 0]],
                 "notes": [["left", "12x50: a poison pill", "danger"]]},
                {"say": "Three restarts begin at the bookmark, make slips 0 and 1, and fail on slip 2.",
                 "voice": "Three restarts begin at the bookmark, make slips zero and one, and fail on slip two.",
                 "mark": ["bm"], "move": [[RL, "req", 0], [RL, "req", 600], [RL, "poison", 1200]]},
                {"say": "The bookmark is the committed offset, and it stays at 0 of 6. Nothing counts the tries.",
                 "voice": "The bookmark is the committed offset, and it stays at zero of six. Nothing counts the tries.",
                 "mark": ["bm"], "set": {"bm": {"bad": True}},
                 "notes": [["left", "committed 0 of 6: a lag of 6", "danger"]]},
                {"say": "At 30 payments a second, 108,000 payments wait each hour. Why not skip the slip?",
                 "voice": "At thirty payments a second, one hundred eight thousand payments wait each hour. Why not skip the slip?",
                 "mark": ["rail"],
                 "notes": [["top", "alert on the lag of each partition", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: retry, then dead-letter, then commit
            "part": 1,
            "title": "Retry, then the spike, then the bookmark",
            "chips": ["`send(...).get()`, then the commit", "pay-2 works on attempt 3; pay-3 goes to the DLT",
                      "A record that you log and skip is lost"],
            "callout": ["insight", "Rule", "The spike confirms the slip first. Only then does the bookmark move."],
            "show": ["omar", "spike", "clock", "leo", "rail", "retry", "bm"],
            "set": {"rail": rail("p2", "p3", "p4", "p5"), "bm": {"text": ""}},
            "links": {LT: "hide"},
            "beats": [
                {"say": "Leo skips the bad slip and moves the bookmark. Now the payment is in no place, and nobody knows.",
                 "mark": ["bm"], "set": {"bm": {"text": "", "bad": True}},
                 "notes": [["left", "log and skip: the payment is lost", "danger"]]},
                {"say": "Omar sets a rule: pay-2 waits for the bank, so it retries after 100 ms and 200 ms.",
                 "voice": "Omar sets a rule: payment two waits for the bank, so it retries after one hundred and two hundred milliseconds.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}},
                 "notes": [["right", "a wait that doubles: backoff", "plain"]]},
                {"say": "Attempt 3 works, but pay-3 says `12x50`, so it goes on the spike with a note.",
                 "voice": "Attempt three works, but payment three says twelve x fifty, so it goes on the spike with a note.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}},
                 "move": [[LS, "write", 0]],
                 "notes": [["left", "the note: topic, partition, offset, error", "sand"]]},
                {"say": "In the code, the spike is the dead-letter topic. Leo waits for its ack, then commits.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}},
                 "move": [[LS, "back", 0, "back"]],
                 "notes": [["left", "the ack of the broker, then the commit", "mint"]]},
                {"say": "The bookmark moves to 8. What if the bank is down for 3 minutes?",
                 "voice": "The bookmark moves to eight. What if the bank is down for three minutes?",
                 "mark": ["bm"], "set": {"bm": {"text": "8", "fresh": True}, "spike": {"slips": ["pay-3"]}}},
            ],
        },
        {   # chapter 3, part 3: long waits go to retry topics
            "part": 2,
            "title": "Long waits go to a second rail",
            "chips": ["`retry-10s`, `retry-1m`, then the DLT", "3 minutes down: 5,400 good payments on the spike",
                      "The payments behind it go first"],
            "show": ["omar", "spike", "clock", "leo", "rail", "retry", "bm"],
            "set": {"rail": rail("p4", "p5", "p6", "p7", "p8"), "bm": {"text": "8"}},
            "beats": [
                {"say": "The bank is down for 3 minutes, at 30 payments a second. Quick tries give up after 0.3 seconds.",
                 "voice": "The bank is down for three minutes, at thirty payments a second. Quick tries give up after zero point three seconds.",
                 "mark": ["rail"], "move": [[RL, "req", 0], [RL, "req", 500], [RL, "req", 1000]],
                 "links": {LT: "hide"}},
                {"say": "So 5,400 good payments land on the spike.",
                 "voice": "So five thousand four hundred good payments land on the spike.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["pay-4", "pay-5", "pay-6"]}},
                 "move": [[LS, "write", 0], [LS, "write", 500]], "links": {LT: "hide"},
                 "notes": [["left", "30 × 180 = 5,400 slips on the spike", "danger"],
                           ["top", "waits of 30 seconds hold the rail", "danger"]]},
                {"say": "Omar adds a second rail with a time on each slip. Leo pins the slip there, gets the ack, and goes on.",
                 "mark": ["retry"], "set": {"retry": {"orders": ["p4"], "slots": 4}},
                 "move": [[LT, "write", 0], [LT, "back", 900, "back"]],
                 "notes": [["right", "the retry rail: retry-10s", "sand"]]},
                {"say": "A second reader pauses that rail until the slip is 10 seconds old, then tries again.",
                 "voice": "A second reader pauses that rail until the slip is ten seconds old, then tries again.",
                 "mark": ["clock"], "set": {"retry": {"orders": ["p4"], "slots": 4}, "clock": {"ringing": True}},
                 "notes": [["right", "pause, then resume when it is due", "plain"]]},
                {"say": "A second failure goes to `retry-1m`, then the spike. But the slip lost its place in line.",
                 "voice": "A second failure goes to the one-minute rail, then the spike. But the slip lost its place in line.",
                 "mark": ["retry"], "set": {"retry": {"orders": ["p4"], "slots": 4}},
                 "notes": [["top", "the payments behind it go first", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: park the key to keep order
            "part": 3,
            "title": "Park the customer behind the stuck slip",
            "chips": ["A map from an account to an offset", "pay-5, pay-7: `parked behind offset 11`; commit 16",
                      "A map in memory is empty after a restart"],
            "show": ["omar", "spike", "clock", "leo", "rail", "retry", "bm"],
            "set": {"rail": rail("p1", "X", "p5", "p6", "p7"), "bm": {"text": "11"}},
            "links": {LT: "hide"},
            "beats": [
                {"say": "In acct-7, pay-1 holds 25.00, and pay-3 captures 12.50 but says `12x50`.",
                 "voice": "In account seven, payment one holds twenty-five, and payment three captures twelve point five but says twelve x fifty.",
                 "mark": ["rail"], "move": [[RL, "req", 0], [RL, "poison", 900]]},
                {"say": "The slip pay-3 goes on the spike. Then Leo makes pay-5: a refund of money that never moved.",
                 "voice": "Payment three goes on the spike. Then Leo makes payment five: a refund of money that never moved.",
                 "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}}, "move": [[LS, "write", 0]],
                 "notes": [["left", "the refund lands before its capture", "danger"]]},
                {"say": "So Omar adds a rule: once acct-7 has a slip on the spike, its later slips go behind it.",
                 "voice": "So Omar adds a rule: once account seven has a slip on the spike, its later slips go behind it.",
                 "mark": ["omar"], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}},
                 "move": [[LS, "write", 0], [LS, "write", 700]],
                 "notes": [["left", "pay-5, pay-7: parked behind offset 11", "sand"]]},
                {"say": "In the code, Omar parks the key, and the bookmark moves to 16.",
                 "voice": "In the code, Omar parks the key, and the bookmark moves to sixteen.",
                 "mark": ["bm"], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}, "bm": {"text": "16", "fresh": True}},
                 "notes": [["top", "one stuck customer, not a stuck rail", "mint"]]},
                {"say": "But the list is in memory, and a restart empties it. Then one slip sticks to the rail.",
                 "mark": ["leo"], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}, "bm": {"text": "16"}},
                 "notes": [["top", "keep parked keys in a table", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: when poll itself throws; back to the first scene
            "part": 4,
            "title": "Save the glued slip, then step past it",
            "chips": ["`poll` throws `RecordDeserializationException`", "Position stays at 2; `seek` to 3; commit 6",
                      "The skipped record is gone unless you save it"],
            "callout": ["warn", "Rule", "Save the bytes on the spike first. Then seek past the record."],
            "show": ["omar", "spike", "clock", "leo", "rail", "retry", "bm"],
            "set": {"rail": rail("0", "1", "X", "3", "4", "5"), "bm": {"text": "0"}, "spike": {"slips": []}},
            "links": {LT: "hide"},
            "beats": [
                {"say": "Leo makes slips 0 and 1. Slip 2 is glued to the rail, so it never reaches the station.",
                 "voice": "Leo makes slips zero and one. Slip two is glued to the rail, so it never reaches the station.",
                 "mark": ["rail"], "set": {"bm": {"text": "2"}}, "move": [[RL, "req", 0], [RL, "req", 600]]},
                {"say": "In the code, `poll` itself throws at offset 2, and the position stays at 2.",
                 "voice": "In the code, poll itself throws at offset two, and the position stays at two.",
                 "mark": ["rail"], "set": {"bm": {"text": "2", "bad": True}},
                 "notes": [["left", "the deserializer fails inside poll", "danger"]]},
                {"say": "The spike rule works at the station and misses this slip. So Leo copies it onto the spike first.",
                 "mark": ["spike"], "set": {"bm": {"text": "2"}, "spike": {"slips": ["off 2"]}},
                 "move": [[LS, "write", 0], [LS, "back", 900, "back"]],
                 "notes": [["left", "save the bytes from the exception", "mint"]]},
                {"say": "Then Leo steps past it with `seek`, and the bookmark moves to 6.",
                 "voice": "Then Leo steps past it with seek, and the bookmark moves to six.",
                 "mark": ["bm"], "set": {"bm": {"text": "6", "fresh": True}, "spike": {"slips": ["off 2"]}},
                 "move": [[RL, "req", 0], [RL, "req", 500], [RL, "req", 1000]],
                 "notes": [["left", "3, 4 and 5 applied; lag 0", "mint"]]},
                {"say": "The next morning, the rail flows, and the spike has an owner. What does your consumer do with an exception?",
                 "mark": ["spike"], "set": {"bm": {"text": "6"}, "spike": {"slips": ["off 2"]}},
                 "notes": [["top", "crash, skip, or a DLT with an owner?", "mint"]]},
            ],
        },
    ],
}
