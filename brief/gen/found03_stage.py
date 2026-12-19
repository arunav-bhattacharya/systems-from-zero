"""The stage of lesson found-03: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your café at the morning rush. Order slips go on a rail, and two coffee machines
   stand behind the barista.
2. The people: Leo, the barista (the server), Ivy, a customer (a client), and Omar, the manager, who makes changes.
3. The stake: a machine breaks, and with no spare nobody gets coffee. Then one slow morning, the café keeps making
   drinks for people who left, and it does not recover when the machine is fast again.
4. The search: one customer, from near. Ivy waits 3 minutes, orders again, and her first slip stays on the rail.
5. The first fix: spares (a second machine, more copies). They help with a broken part, but a bad recipe card reaches
   both machines, and backoff still leaves the rail full.
6. The turn: a budget for reorders (10%), and slips older than 3 minutes go in the bin with no work (the service is
   back at t = 15 s). Changes go out in stages, a post-mortem has no blame, and recovery code runs on purpose.
7. The return: the next morning the rail is short, and old slips go in the bin. In your code: does your server drop a
   request whose client gave up?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter is the picture of
the lesson and of its video. The barista with the order rail is a server and its request queue, a reorder is a retry,
the bin is work that the server drops, and the bucket is a budget (the same picture as the error budget of the lesson
on latency). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar, Leo and Ivy are on the centre line. The two coffee
machines are a mirror pair behind Leo, each with a link to Leo and to Omar. The rail (left, u = -4) and the bin (right,
v = 4) are a mirror pair with links to Leo; Ivy has a link to the rail (v = -7). The bucket and the alarm clock are a
mirror pair beside Ivy.
"""

L1, L2, O1, O2, LR, LB, IR = "l1", "l2", "o1", "o2", "lr", "lb", "ir"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Leo, the barista, stands behind the counter in the middle, with two coffee "
           "machines behind him and Omar, the manager, at the back. An order rail with slips is on the left, and a "
           "bin on the right. Ivy, a customer, stands at the front, between a bucket of tokens and an alarm clock.",
    "legend": [["an order", "req"], ["a drink", "back"], ["a reorder: a retry", "kill"],
               ["a bad recipe card", "poison"], ["a command", "msg"], ["a slip in the bin", "empty"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "omar": {"kind": "Person", "at": [-11, 11], "phone": [-13, 13], "name": "Omar", "tag": "over",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#2b211c"}},
        "m1": {"kind": "CoffeeMachine", "at": [-11, 4], "phone": [-13, 7], "name": "Machine 1", "tag": "over",
               "opts": {"on": True, "cups": 1}},
        "m2": {"kind": "CoffeeMachine", "at": [-4, 11], "phone": [-7, 13], "name": "Machine 2", "tag": "over",
               "opts": {"on": True, "cups": 1}},
        "leo": {"kind": "ServiceDesk", "at": [-4, 4], "phone": [-7, 7], "name": "Leo, the barista",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "rail": {"kind": "Rail", "at": [-4, -7], "phone": [-7, -1], "name": "Order rail",
                 "opts": {"orders": ["12", "13"], "slots": 6}},
        "bin": {"kind": "Bin", "at": [7, 4], "phone": [1, 7], "name": "Bin"},
        "ivy": {"kind": "Person", "at": [7, -7], "phone": [1, -1], "name": "Ivy",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "bucket": {"kind": "Bucket", "at": [4, -11], "phone": [0, -6], "name": "Budget",
                   "opts": {"fill": 0.6}},
        "clock": {"kind": "AlarmClock", "at": [11, -4], "phone": [6, 0], "name": "Timeout"},
    },
    "links": {
        L1: ["leo", "m1", {"heads": "both"}],
        L2: ["leo", "m2", {"heads": "both"}],
        O1: ["omar", "m1", {"heads": "end"}],
        O2: ["omar", "m2", {"heads": "end"}],
        LR: ["rail", "leo", {"heads": "both"}],
        LB: ["leo", "bin", {"heads": "end"}],
        IR: ["ivy", "rail", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a fault and a failure
            "part": 0,
            "title": "One machine breaks, and the spare keeps it a fault",
            "chips": ["A fault: one part; a failure: the service", "A second copy takes over in seconds",
                      "A single point of failure turns a fault into a failure"],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "links": {O1: "hide", O2: "hide"},
            "beats": [
                {"say": "It is the morning rush at your café. Ivy orders, and Leo makes her coffee.",
                 "mark": ["leo"],
                 "move": [[IR, "req", 0], [LR, "req", 700], [LR, "back", 1600, "back"], [IR, "back", 2300, "back"]],
                 "notes": [["top", "Leo: the server; the rail: its queue", "sand"]]},
                {"say": "Then one coffee machine breaks. Leo turns to the second machine, and Ivy notices nothing.",
                 "mark": ["m2"], "dim": ["m1"], "set": {"m1": {"on": False, "cups": 0}},
                 "move": [[L2, "req", 0], [L2, "back", 900, "back"]],
                 "notes": [["left", "a fault: one part stops", "plain"]]},
                {"say": "With one machine only, nobody gets coffee. One broken part is now a failure of the whole café.",
                 "mark": ["m1"], "set": {"m1": {"on": False, "cups": 0}},
                 "notes": [["left", "a failure: the service misses its promise", "danger"]]},
                {"say": "In the code, a machine is a disk, and the spare is a second computer with a copy.",
                 "mark": ["m1", "m2"]},
                {"say": "A part with no spare is a single point of failure. So how often does a machine break?",
                 "mark": ["m1"],
                 "notes": [["left", "no spare: a single point of failure", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: hardware faults, counted
            "part": 1,
            "title": "At 1.36% a year, 10,000 disks lose about 136 a year",
            "chips": ["AFR × the size of the fleet", "12 disks: 15.2% a year; 2 copies: 1.03e-06",
                      "Copies that share a batch or a rack fail together"],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "links": {O1: "hide", O2: "hide"},
            "beats": [
                {"say": "One machine breaks rarely. Backblaze counts its drives: 1.36% fail each year.",
                 "voice": "One machine breaks rarely. Backblaze counts its drives: one point three six percent fail each year.",
                 "mark": ["m1"],
                 "notes": [["top", "AFR: 1.36% of the drives each year", "plain"]]},
                {"say": "In the code, a server with 12 disks has a 15.2% chance to lose one.",
                 "voice": "In the code, a server with twelve disks has a fifteen point two percent chance to lose one.",
                 "mark": ["m2"]},
                {"say": "A fleet of 10,000 disks loses about 136 a year: routine work.",
                 "voice": "A fleet of ten thousand disks loses about one hundred thirty-six a year: routine work.",
                 "mark": ["m1"],
                 "notes": [["left", "10,000 disks: about 136 dead a year", "danger"]]},
                {"say": "So keep copies. With 2 copies and a 24-hour repair, a loss is about 1 in a million a year.",
                 "voice": "So keep copies. With two copies and a twenty-four hour repair, a loss is about one in a million a year.",
                 "mark": ["m1", "m2"], "move": [[L1, "back", 0, "back"], [L2, "back", 300, "back"]],
                 "notes": [["left", "2 copies: about 1 in a million a year", "mint"]]},
                {"say": "But disks of one batch or one rack fail together. And what if both machines get one bad recipe?",
                 "mark": ["m1", "m2"]},
            ],
        },
        {   # chapter 3, part 3: software faults reach each copy
            "part": 2,
            "title": "A bad recipe card reaches both machines, so the spare fails too",
            "chips": ["A change reaches every copy at once", "92% of bad failures: a wrong error handler",
                      "A health check that sees health where users see none"],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "beats": [
                {"say": "Omar sends a new recipe card to both machines at once, and one field is blank.",
                 "mark": ["omar"], "move": [[O1, "poison", 0], [O2, "poison", 0]],
                 "notes": [["top", "one change, every copy at once", "plain"]]},
                {"say": "Both machines stop together. The spare copies the damage.",
                 "mark": ["m1", "m2"], "set": {"m1": {"on": False, "cups": 0}, "m2": {"on": False, "cups": 0}},
                 "notes": [["top", "one bad input stops each copy", "danger"]]},
                {"say": "In the code, the card is a change of settings. In 2025, such changes stopped Google Cloud and Cloudflare.",
                 "voice": "In the code, the card is a change of settings. In twenty twenty-five, such changes stopped Google Cloud and Cloudflare.",
                 "mark": ["omar"], "set": {"m1": {"on": False, "cups": 0}, "m2": {"on": False, "cups": 0}}},
                {"say": "Error handlers hide many of these bugs. In 92% of the bad failures, a known error had wrong handling.",
                 "voice": "Error handlers hide many of these bugs. In ninety-two percent of the bad failures, a known error had wrong handling.",
                 "mark": ["leo"],
                 "notes": [["left", "92%: wrong handling of a known error", "danger"]]},
                {"say": "Worse, a machine can show a green lamp and still make no coffee. Then, one morning, a machine is only slow.",
                 "mark": ["m1"], "set": {"m1": {"on": True, "cups": 0}},
                 "notes": [["left", "check health from where the users are", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the retry storm
            "part": 3,
            "title": "Customers reorder, and Leo makes drinks for people who left",
            "chips": ["Timeout 200 ms, up to 4 attempts", "3,200 attempts a second; goodput 0 at t = 59 s",
                      "Retries keep the outage after the trigger ends"],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "links": {O1: "hide", O2: "hide"},
            "beats": [
                {"say": "One morning, a machine is slow for 5 minutes, and the slips pile up on the rail.",
                 "voice": "One morning, a machine is slow for five minutes, and the slips pile up on the rail.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["12", "13", "14", "15", "16", "17"]}},
                 "move": [[IR, "req", 0], [IR, "req", 500], [IR, "req", 1000]]},
                {"say": "Ivy waits 3 minutes, gives up and orders again. Her first slip stays on the rail.",
                 "voice": "Ivy waits three minutes, gives up and orders again. Her first slip stays on the rail.",
                 "mark": ["ivy"], "set": {"rail": {"orders": ["12", "13", "14", "15", "16", "17"]}, "clock": {"ringing": True}},
                 "move": [[IR, "kill", 0], [IR, "kill", 700]],
                 "notes": [["right", "a timeout, then a reorder", "danger"]]},
                {"say": "Leo works oldest first, so each drink goes to a customer who already left.",
                 "mark": ["leo"], "set": {"rail": {"orders": [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, "14", "15", "16", "17"]}},
                 "move": [[LR, "req", 0], [LR, "back", 900, "back"]],
                 "notes": [["left", "goodput: 0 useful answers", "danger"]]},
                {"say": "In the code, each new request becomes 4 attempts. That is 3,200 a second, against a capacity of 1,000.",
                 "voice": "In the code, each new request becomes four attempts. That is thirty-two hundred a second, against a capacity of one thousand.",
                 "mark": ["rail"], "set": {"rail": {"orders": [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, "14", "15", "16", "17"]}},
                 "move": [[IR, "kill", 0], [IR, "kill", 400], [IR, "kill", 800]],
                 "notes": [["left", "3,200 attempts a second against 1,000", "danger"]]},
                {"say": "The slow part recovers at t = 15 s, but at t = 59 s, goodput is still 0. How does Leo get out?",
                 "voice": "The slow part recovers after fifteen seconds, but at fifty-nine seconds, goodput is still zero. How does Leo get out?",
                 "mark": ["rail"], "set": {"rail": {"orders": [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, {"n": "14", "kind": "late"}, "15", "16", "17"]}},
                 "notes": [["left", "t = 59 s: 111,557 attempts wait", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: the retry budget and dropping expired work
            "part": 4,
            "title": "A retry budget caps the load, and old slips go in the bin",
            "chips": ["A 10% retry budget; a deadline on each attempt", "Budget: back at t = 34 s; drop expired: t = 15 s",
                      "Backoff alone still sends 3,207 attempts a second"],
            "callout": ["insight", "Rule", "Give retries a budget, and drop each request whose client gave up."],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "links": {O1: "hide", O2: "hide"},
            "set": {"rail": {"orders": [{"n": "12", "kind": "late"}, {"n": "13", "kind": "late"}, "14", "15", "16", "17"]}},
            "beats": [
                {"say": "Longer waits before each reorder do not help: each slip still times out.",
                 "mark": ["rail"], "move": [[IR, "kill", 0], [IR, "kill", 1200]],
                 "notes": [["left", "backoff: 3,207 attempts in a second", "danger"]]},
                {"say": "So reorders get a budget: each order adds 0.1 of a token, and each reorder spends one.",
                 "voice": "So reorders get a budget: each order adds a tenth of a token, and each reorder spends one.",
                 "mark": ["bucket"], "set": {"bucket": {"fill": 0.3}},
                 "notes": [["left", "a retry budget: 10% more load at most", "plain"]]},
                {"say": "Retries now add at most 10%, and the café is back at t = 34 s, slowly.",
                 "voice": "Retries now add at most ten percent, and the coffee shop is back at thirty-four seconds, slowly.",
                 "mark": ["rail"], "set": {"bucket": {"fill": 0.3}},
                 "notes": [["left", "a 10% budget: back at t = 34 s", "plain"]]},
                {"say": "Then Leo puts each slip older than 3 minutes in the bin, with no work on it.",
                 "voice": "Then Leo puts each slip older than three minutes in the bin, with no work on it.",
                 "mark": ["bin"], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}, "bucket": {"fill": 0.3}},
                 "move": [[LB, "empty", 0], [LB, "empty", 600]]},
                {"say": "In the code, the server drops expired work. It is back at t = 15 s, with 880 good answers the next second.",
                 "voice": "In the code, the server drops expired work. It is back at fifteen seconds, with eight hundred eighty good answers the next second.",
                 "mark": ["bin"], "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}, "bucket": {"fill": 0.3}},
                 "move": [[LR, "req", 0], [LR, "back", 800, "back"], [IR, "back", 1500, "back"]],
                 "notes": [["left", "drop expired work: back at t = 15 s", "mint"]]},
            ],
        },
        {   # chapter 6, part 6: changes and people; back to the morning rush
            "part": 5,
            "title": "One wrong input on a checklist switches off many machines",
            "chips": ["Staged rollouts, post-mortems, chaos tests", "S3, 2017: down from 9:37 AM to 1:54 PM PST",
                      "Recovery code that never ran is slow or broken"],
            "show": ["omar", "m1", "m2", "leo", "rail", "bin", "ivy", "bucket", "clock"],
            "set": {"bin": {"ticket": "12"}, "rail": {"orders": ["14", "15"]}},
            "beats": [
                {"say": "Roughly 70% of outages start with a change. Omar runs a checklist to remove a few machines.",
                 "voice": "Roughly seventy percent of outages start with a change. Omar runs a checklist to remove a few machines.",
                 "mark": ["omar"], "move": [[O1, "msg", 0], [O2, "msg", 0]],
                 "notes": [["top", "most outages start with a change", "plain"]]},
                {"say": "One input is wrong, and many machines go off. In the code, this is Amazon S3 in 2017.",
                 "voice": "One input is wrong, and many machines go off. In the code, this is Amazon S three in twenty seventeen.",
                 "mark": ["m1", "m2"], "set": {"m1": {"on": False, "cups": 0}, "m2": {"on": False, "cups": 0}},
                 "notes": [["top", "one wrong input removed many servers", "danger"]]},
                {"say": "Nobody ran the full restart for years. S3 was down from 9:37 AM to 1:54 PM.",
                 "voice": "Nobody ran the full restart for years. S three was down from nine thirty-seven to one fifty-four.",
                 "mark": ["m1", "m2"], "set": {"m1": {"on": False, "cups": 0}, "m2": {"on": False, "cups": 0}},
                 "notes": [["top", "the restart that nobody ran was slow", "danger"]]},
                {"say": "Omar writes down what happened, with no blame. Later, he stops one machine on purpose.",
                 "mark": ["omar"], "set": {"m1": {"on": False, "cups": 0}},
                 "notes": [["top", "a blameless post-mortem, then a chaos test", "mint"]]},
                {"say": "Next morning, the rail is short. Does your server drop the requests that nobody waits for?",
                 "mark": ["rail"], "move": [[IR, "req", 0], [LR, "req", 700], [LR, "back", 1600, "back"], [IR, "back", 2300, "back"]],
                 "notes": [["top", "does your server drop expired requests?", "mint"]]},
            ],
        },
    ],
}
