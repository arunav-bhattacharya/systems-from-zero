"""The stage of lesson found-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your payments service, told as a post office with one clerk. Customers come in at random.
2. The people: Rosa, the one clerk (one worker), Ben, who tests her speed, and Mia, whose café app screen waits.
3. The stake: the work stays 10 ms for each customer, but at 99% busy the mean time is 903 ms.
4. The search: the waits of ten customers, from near. The mean, 107.8 ms, is near nobody.
5. The first fix: report the average of the p99s of ten pods (113 ms), and test with a tester that waits for each
   answer. Both hide the slow end: the true p99 is 900 ms, and a freeze of 1.4 s shows as 9.02 ms.
6. The turn: add histograms and read the percentile; time each request from its planned send (1.28 s); for fan-out,
   send a hedge (p99 30 ms). Then write the target as a promise with an error budget (43.2 minutes in 30 days).
7. The return: the rush comes again, Rosa still serves one customer at a time, and now the slow ones show. In your
   code: where do you measure the wait of a request?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the post office clerk is the picture
that the course uses for one worker that serves one request at a time (Rosa, the one thread of Redis). The waiting
room is the queue, a sorting rack with cubbies is the histogram, a row of clerks is the leaves of a fan-out, and the
bucket is a budget (the same picture as the retry budget). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The promise card, Rosa and the waiting room are on the
centre line. Ben (left, u = -3) and Mia (right, v = 3) are a mirror pair; Ben has a link to Rosa, Mia a link to the
row of clerks (u = 7). The gauge and the bucket are a mirror pair beside Rosa, and the rack and the row of clerks are
a mirror pair at the two sides.
"""

B, M = "b", "m"     # Ben to Rosa; Mia's screen to the row of clerks

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office. Rosa, the one clerk, stands behind her counter in the middle, with a promise "
           "card on the wall behind her. A waiting room with chairs is in front of the counter. A gauge and a bucket "
           "stand beside Rosa. Ben, the tester, is on the left, next to a sorting rack. Mia with her phone is on the "
           "right, next to a row of clerks.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a hedge: a second copy", "ping"]],
    "view": {"wide": [-350, -266, 700, 454], "phone": [-170, -286, 340, 450]},
    "slots": {
        "top": {"wide": [0, -246], "phone": [0, -266]},
        "left": {"wide": [-215, 166], "phone": [0, 116]},
        "right": {"wide": [215, 166], "phone": [0, 144]},
    },
    "things": {
        "promise": {"kind": "NoteCard", "at": [-13, 13], "phone": [-14, 14], "name": "Promise", "tag": "over",
                    "opts": {"title": "promise", "rows": ["99.9%", "300 ms", "30 days"]}},
        "rosa": {"kind": "PostCounter", "at": [-3, 3], "phone": [-6, 6], "name": "Rosa, the clerk",
                 "opts": {"parcel": False, "skin": "medium", "hair": "#2b211c", "bun": True}},
        "room": {"kind": "ChairRoom", "at": [4, -4], "phone": [2, -2], "name": "Waiting room",
                 "opts": {"n": 2}},
        "gauge": {"kind": "Gauge", "at": [-7, 0], "phone": [-10, 3], "name": "Busy", "tag": "over",
                  "opts": {"value": 0.5}},
        "budget": {"kind": "Bucket", "at": [0, 7], "phone": [-3, 10], "name": "Error budget", "tag": "over",
                   "opts": {"fill": 1}},
        "ben": {"kind": "Person", "at": [-3, -7], "phone": [-6, -1], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "laptop", "skin": "light",
                         "hair": "#a0703c"}},
        "mia": {"kind": "Person", "at": [7, 3], "phone": [1, 5], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17"}},
        "trays": {"kind": "Trays", "at": [-10, -7], "phone": [-8, -1], "name": "Cubbies",
                  "opts": {"bins": [{"n": 4}, {"n": 3}, {"n": 2}, {"n": 1}, {"n": 0}, {"n": 1, "hit": True}]}},
        "clerks": {"kind": "ClerkRow", "at": [7, 9], "phone": [1, 7], "name": "Clerks",
                   "opts": {"n": 8}},
    },
    "links": {
        B: ["ben", "rosa", {"heads": "both"}],
        M: ["mia", "clerks", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: work, waiting and a busy worker
            "part": 0,
            "title": "The work stays 10 ms, and the mean time grows to 903 ms",
            "chips": ["Response time = work + waiting", "Mean 20 ms at 50% busy, 903 ms at 99%",
                      "Queues that nobody sees: threads, connections, disk"],
            "show": ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"],
            "set": {"promise": {"rows": [], "blank": True}, "budget": {"fill": 1}},
            "links": {B: "hide", M: "hide"},
            "beats": [
                {"say": "Your payments service is a post office with one clerk, Rosa. Customers come in at random.",
                 "mark": ["rosa"],
                 "notes": [["top", "Rosa: one worker, one request at a time", "sand"]]},
                {"say": "Rosa needs 10 ms for each customer. At 50% busy, a customer spends 20 ms in all.",
                 "voice": "Rosa needs ten milliseconds for each customer. At fifty percent busy, a customer spends twenty milliseconds in all.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.5}, "room": {"n": 2}},
                 "notes": [["left", "50% busy: a mean of 20 ms", "plain"]]},
                {"say": "At 90% busy, the mean is 99 ms. At 99% busy, it is 903 ms.",
                 "voice": "At ninety percent busy, the mean is ninety-nine milliseconds. At ninety-nine percent busy, it is about nine hundred.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.97}, "room": {"n": 14}},
                 "notes": [["left", "99% busy: a mean of 903 ms", "danger"]]},
                {"say": "The work stays the same, and only the queue grows. In the code, requests wait for a thread, a connection or the disk.",
                 "mark": ["room"], "set": {"gauge": {"value": 0.97}, "room": {"n": 14}},
                 "notes": [["top", "the waiting room is the queue", "sand"]]},
                {"say": "The mean is one number for many customers. What does the slowest customer see?",
                 "mark": ["rosa"], "set": {"gauge": {"value": 0.97}, "room": {"n": 14}}},
            ],
        },
        {   # chapter 2, part 2: percentiles and histograms
            "part": 1,
            "title": "Ten p99s average 113 ms, and the true p99 is 900 ms",
            "chips": ["p50, p99, and a histogram that adds", "Average of ten p99s 113 ms; true p99 900 ms",
                      "An average of percentiles hides the slow pod"],
            "show": ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"],
            "set": {"gauge": {"value": 0.97}, "room": {"n": 10}, "promise": {"rows": [], "blank": True}, "budget": {"fill": 1}},
            "links": {B: "hide", M: "hide"},
            "beats": [
                {"say": "Nine customers wait 12 to 22 ms, and the tenth waits 940 ms. The mean, 107.8 ms, is near nobody.",
                 "voice": "Nine customers wait twelve to twenty-two milliseconds, and the tenth waits nine hundred forty. The mean, about one hundred eight, is near nobody.",
                 "mark": ["room"],
                 "notes": [["top", "ten waits: the mean is 107.8 ms", "danger"]]},
                {"say": "The p50 is 15 ms. A p99 leaves out only the slowest 1%.",
                 "voice": "The p fifty is fifteen milliseconds. A p ninety-nine leaves out only the slowest one percent.",
                 "mark": ["trays"],
                 "notes": [["top", "p50: 15 ms", "plain"]]},
                {"say": "In the code, ten pods share the requests, and pod 9 has a noisy neighbour.",
                 "voice": "In the code, ten pods share the requests, and pod nine has a noisy neighbour.",
                 "mark": ["rosa"]},
                {"say": "The ten p99s average 113 ms. The true p99 is 900 ms.",
                 "voice": "The ten p ninety-nines average one hundred thirteen milliseconds. The true p ninety-nine is nine hundred.",
                 "mark": ["trays"],
                 "notes": [["left", "average of p99s 113 ms; true p99 900 ms", "danger"]]},
                {"say": "So Rosa counts the waits in cubbies, and the counts add up. Then Ben tests her.",
                 "mark": ["trays"],
                 "notes": [["left", "a histogram: counts add, percentiles do not", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: coordinated omission
            "part": 2,
            "title": "Ben's tester waits for answers, so a 1.4 s freeze hides",
            "chips": ["A closed tester: 10 connections, 1,000 a second", "p99 9.02 ms; only the max, 1.40 s, shows it",
                      "A load test that hides a pause of the server"],
            "callout": ["warn", "Rule", "Time each request from its planned send, and read the max next to the p99."],
            "show": ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"],
            "set": {"gauge": {"value": 0.5}, "room": {"n": 2}, "promise": {"rows": [], "blank": True}, "budget": {"fill": 1}},
            "links": {M: "hide"},
            "beats": [
                {"say": "Ben tests Rosa with 10 customers of his own, and each waits for its answer.",
                 "voice": "Ben tests Rosa with ten customers of his own, and each waits for its answer.",
                 "mark": ["ben"], "move": [[B, "req", 0], [B, "back", 1000, "back"]],
                 "notes": [["top", "a closed tester: 1,000 requests a second", "plain"]]},
                {"say": "On a quiet day, his p99 is 6.23 ms. Then Rosa freezes for 1.4 s, and it says 9.02 ms.",
                 "voice": "On a quiet day, his p ninety-nine is about six milliseconds. Then Rosa freezes for one point four seconds, and it says about nine.",
                 "mark": ["rosa"], "move": [[B, "req", 0]],
                 "notes": [["left", "the p99 of the tester: 9.02 ms", "danger"]]},
                {"say": "Only the max, 1.40 s, shows it. Real customers keep coming: 1,400 during the freeze.",
                 "voice": "Only the max shows it. Real customers keep coming: one thousand four hundred during the freeze.",
                 "mark": ["room"], "dim": ["rosa"], "set": {"room": {"n": 20}},
                 "notes": [["left", "1,400 customers come in", "danger"]]},
                {"say": "In the code, this is coordinated omission. Timed from the planned send, the p99 is 1.28 s.",
                 "voice": "In the code, this is coordinated omission. Timed from the planned send, the p ninety-nine is one point two eight seconds.",
                 "mark": ["ben"], "set": {"room": {"n": 2}},
                 "notes": [["left", "from the planned send: p99 1.28 s", "mint"]]},
                {"say": "Ben's test is honest now, but Mia's screen needs 100 answers.",
                 "voice": "Ben's test is honest now, but Mia's screen needs a hundred answers.",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 4, part 4: fan-out and hedged requests
            "part": 3,
            "title": "Mia's screen waits for 100 clerks, and 63% of screens are slow",
            "chips": ["Fan-out: one screen, 100 leaves", "1 slow in 100: 63.2% of screens are slow",
                      "A hedge fails when the replicas share a cause"],
            "show": ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"],
            "set": {"gauge": {"value": 0.5}, "room": {"n": 2}, "promise": {"rows": [], "blank": True}, "budget": {"fill": 1}},
            "beats": [
                {"say": "Mia's café app asks 100 clerks at once and waits for the last.",
                 "voice": "Mia's coffee shop app asks a hundred clerks at once and waits for the last.",
                 "mark": ["mia"], "move": [[M, "req", 0], [M, "back", 1100, "back"]],
                 "notes": [["right", "fan-out: one screen, 100 leaves", "plain"]]},
                {"say": "Each clerk takes 5 to 15 ms, but 1 time in 100, a full second.",
                 "voice": "Each clerk takes five to fifteen milliseconds, but one time in a hundred, a full second.",
                 "mark": ["clerks"]},
                {"say": "One of 100 clerks is often slow, so 63.2% of screens wait a second.",
                 "voice": "One of a hundred clerks is often slow, so about sixty-three percent of screens wait a second.",
                 "mark": ["mia"], "move": [[M, "req", 0], [M, "back", 2200, "back"]],
                 "notes": [["right", "63.2% of screens are slow", "danger"]]},
                {"say": "After 15 ms, the screen sends a copy to a second clerk. The p99 drops to 30 ms.",
                 "voice": "After fifteen milliseconds, the screen sends a copy to a second clerk. The p ninety-nine drops to thirty.",
                 "mark": ["clerks"], "move": [[M, "req", 0], [M, "ping", 700], [M, "back", 1300, "back"]],
                 "notes": [["right", "a hedge: p99 30 ms, 1.0% more requests", "mint"]]},
                {"say": "In the code, that is a hedged request, safe only if it can run twice. How slow is too slow?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 5, part 5: the promise and the error budget; back to the first scene
            "part": 4,
            "title": "Rosa's promise allows 43.2 minutes of outage in 30 days",
            "chips": ["SLI, SLO, SLA and an error budget", "99.9% over 30 days: 43.2 minutes",
                      "An alert on each bad 10 minutes fires 144 times a day"],
            "callout": ["insight", "Rule", "Write the target as a promise: a measurement, a target over a window, and a budget."],
            "show": ["promise", "rosa", "room", "gauge", "budget", "trays", "ben", "mia", "clerks"],
            "set": {"gauge": {"value": 0.5}, "room": {"n": 2}},
            "beats": [
                {"say": "The manager writes a promise. 99.9% of payments get a good answer within 300 ms, over 30 days.",
                 "voice": "The manager writes a promise. Ninety-nine point nine percent of payments get a good answer within three hundred milliseconds, over thirty days.",
                 "mark": ["promise"],
                 "notes": [["top", "the promise: a target over a window", "sand"]]},
                {"say": "In the code, that is an SLO. The 0.1% left is its error budget, 43.2 minutes.",
                 "voice": "In the code, that is an S L O. The zero point one percent left is its error budget, forty-three point two minutes.",
                 "mark": ["budget"],
                 "notes": [["right", "error budget: 43.2 minutes in 30 days", "plain"]]},
                {"say": "A page wakes a person when the budget burns 14.4 times too fast.",
                 "voice": "A page wakes a person when the budget burns fourteen point four times too fast.",
                 "mark": ["budget"], "set": {"budget": {"fill": 0.4}},
                 "notes": [["right", "page at a burn rate of 14.4", "danger"]]},
                {"say": "The rush comes again, Rosa still serves one at a time, and now the slow ones show.",
                 "mark": ["rosa"], "set": {"budget": {"fill": 0.8}},
                 "move": [[B, "req", 0], [B, "back", 1000, "back"]]},
                {"say": "Where does your code measure the wait of a request?",
                 "mark": ["room"], "set": {"budget": {"fill": 0.8}},
                 "notes": [["top", "where do you measure the wait?", "mint"]]},
            ],
        },
    ],
}
