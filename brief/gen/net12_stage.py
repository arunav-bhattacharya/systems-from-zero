"""The stage of lesson net-12: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net12.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your café (the counter of the lesson "Faults, failures and the people who run
   systems"), now with two baristas behind a host who takes each order.
2. The people: Ivy, a regular customer (your payments app, the client); Omar, the host at the counter (the load
   balancer); Leo, a barista (a backend), with a second barista beside him.
3. The stake: each morning, the first order of the day fails, and nobody knows why.
4. The search: one order from near: Ivy to Omar, Omar to Leo, two hand-overs (two connections), and the clocks of
   each wait.
5. The first fix: one timeout and a reorder. A coffee that trickles in passes both 1-second clocks (10.2 s), and
   1,000 customers who reorder at the same moments leave 600 with no coffee.
6. The turn: a deadline on the whole order, random waits (jitter) and reorders at one layer within a budget, and an
   open line that Ivy closes before Omar forgets it (a 4-second pool against a 5-second balancer).
7. The return: the next morning, the first order goes through. In your code: is the idle timeout of your pool below
   the one of your balancer?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter is the course picture
for a server, its queue, a timeout and a retry (found-03), and a reorder is a retry. Omar and Leo keep their names from
that lesson; the bucket is the budget and the alarm clock is the timeout, as there. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar, the budget and the clock are on the centre line.
Leo (back left) and the second barista (back right) are a mirror pair, with links to Omar along v = 0 and u = 0. Ivy
(front right) and the crowd of customers (front left) are the second mirror pair, with links to Omar on the same lines.
"""

IO, CO, OL, O2 = "io", "co", "ol", "o2"   # Ivy-Omar, crowd-Omar, Omar-Leo, Omar-second barista

ALL = ["omar", "leo", "b2", "ivy", "crowd", "clock", "bucket"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Omar, the host, stands at a desk in the middle. Behind him, Leo and a second "
           "barista stand at two counters, on the left and on the right. In front, Ivy waits on the right and a crowd "
           "of customers on the left. A bucket stands behind Omar, and an alarm clock in front of him.",
    "legend": [["an order", "req"], ["a coffee", "back"], ["a reorder: a retry", "kill"],
               ["a coffee that trickles in", "slow"], ["a reset", "empty"]],
    "view": {"wide": [-350, -196, 700, 392], "phone": [-170, -236, 340, 496]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -216]},
        "left": {"wide": [-240, 150], "phone": [0, 186]},
        "right": {"wide": [240, 150], "phone": [0, 217]},
    },
    "things": {
        "omar": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Omar, the host",
                 "opts": {"sign": "orders", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "bucket": {"kind": "Bucket", "at": [-6, 6], "phone": [-5, 5], "name": "Retry budget", "tag": "over",
                   "opts": {"fill": 0.6}},
        "leo": {"kind": "ServiceDesk", "at": [-10, 0], "phone": [-7, 0], "name": "Leo", "tag": "over",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "b2": {"kind": "ServiceDesk", "at": [0, 10], "phone": [0, 7], "name": "Barista 2", "tag": "over",
               "opts": {"sign": "coffee", "skin": "deep", "hair": "#1f1a17", "shirt": "orange"}},
        "ivy": {"kind": "Person", "at": [10, 0], "phone": [7, 0], "name": "Ivy, your app",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "bun": True}},
        "crowd": {"kind": "Crowd", "at": [0, -10], "phone": [0, -7], "name": "Customers",
                  "opts": {"people": 3, "face": "right"}},
        "clock": {"kind": "AlarmClock", "at": [6, -6], "phone": [7, -7], "name": "Timeout"},
    },
    "links": {
        IO: ["ivy", "omar", {"heads": "both"}],
        CO: ["crowd", "omar", {"heads": "both"}],
        OL: ["omar", "leo", {"heads": "both"}],
        O2: ["omar", "b2", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: one address, two hand-overs
            "part": 0,
            "title": "Leo sees Omar, not Ivy: each order rides two hand-overs",
            "chips": ["An L4 or an L7 balancer in front", "Backends log 10.10.2.2, never 10.10.1.10",
                      "`X-Forwarded-For` can be forged"],
            "show": ALL,
            "links": {CO: "hide"},
            "beats": [
                {"say": "Each morning, Ivy's first order at your coffee shop fails, and nobody knows why.",
                 "mark": ["ivy"],
                 "notes": [["top", "Ivy: your payments app", "sand"]]},
                {"say": "Omar hands each order to one of two baristas. In the code, he is a load balancer.",
                 "mark": ["omar"], "move": [[IO, "req", 0, "back"], [OL, "req", 800]],
                 "notes": [["top", "Omar: one address for two baristas", "sand"]]},
                {"say": "So each order rides two hand-overs. Leo logs each order from 10.10.2.2, the address of Omar.",
                 "voice": "So each order rides two hand-overs. Leo logs each order from the address of Omar, never from Ivy.",
                 "mark": ["leo"], "move": [[OL, "back", 0, "back"], [IO, "back", 800]],
                 "notes": [["left", "the backend logs 10.10.2.2", "plain"]]},
                {"say": "Only an L7 balancer reads each order, so only it adds Ivy's address in `X-Forwarded-For`.",
                 "voice": "Only a layer seven balancer reads each order, so only it adds Ivy's address in a forwarded header.",
                 "mark": ["omar"],
                 "notes": [["right", "X-Forwarded-For: 10.10.1.10", "plain"]]},
                {"say": "A customer can forge that line, so trust only your own proxies. And how long does Ivy wait?",
                 "mark": ["ivy"],
                 "notes": [["right", "a forged 203.0.113.7 came first", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: one timeout is not enough
            "part": 1,
            "title": "A coffee that trickles in passes two 1 s clocks and takes 10.2 s",
            "chips": ["`connectTimeout` and `timeout`, 1 s each", "Headers, then 1 byte each 500 ms: 10.2 s",
                      "The request timeout stops at the headers"],
            "callout": ["tip", "Rule", "Give each wait its own limit, and the whole call a deadline."],
            "show": ALL,
            "links": {CO: "hide"},
            "beats": [
                {"say": "Ivy sets two clocks of 1 second: to reach the counter, and to see her cup.",
                 "voice": "Ivy sets two clocks of one second: to reach the counter, and to see her cup.",
                 "mark": ["clock"],
                 "notes": [["top", "connect and request timeouts: 1 s each", "plain"]]},
                {"say": "No answer, or a barista who waits 3 seconds: the clock stops her after 1.0 second.",
                 "voice": "No answer, or a barista who waits three seconds: the clock stops her after one second.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}},
                 "notes": [["left", "no answer: 1.0 s; a 3 s wait: 1.0 s", "plain"]]},
                {"say": "Then Leo shows the cup and pours one drop each 500 ms. No clock rings, and it takes 10.2 seconds.",
                 "voice": "Then Leo shows the cup and pours one drop each half second. No clock rings, and it takes ten seconds.",
                 "mark": ["leo"], "move": [[OL, "slow", 0, "back"], [IO, "slow", 1400]],
                 "notes": [["left", "a trickling body: 10.2 s, then 200", "danger"]]},
                {"say": "In the code, the request timeout stops at the headers. A whole-call deadline stopped it at 2.0 seconds.",
                 "voice": "In the code, the request timeout stops at the headers. A whole-call deadline stopped it at two seconds.",
                 "mark": ["clock"], "set": {"clock": {"ringing": True}},
                 "notes": [["right", "orTimeout(2, SECONDS): 2.0 s", "mint"]]},
                {"say": "So pass on the time that is left. And when a clock rings, Ivy orders again.",
                 "mark": ["ivy"]},
            ],
        },
        {   # chapter 3, part 3: retries, safe and spread out
            "part": 2,
            "title": "1,000 customers reorder together, and only 400 get coffee",
            "chips": ["Backoff with full jitter, at one layer", "No jitter: 400 of 1,000, 5,400 requests",
                      "3 layers of 3 tries make 27 requests"],
            "callout": ["next", "Rule", "Retry only a safe request, after a random wait, at one layer."],
            "show": ALL,
            "set": {"crowd": {"people": 8}},
            "beats": [
                {"say": "Ivy cannot tell if her first order was made. An idempotency key makes a second POST safe.",
                 "voice": "Ivy cannot tell if her first order was made. An idempotency key makes a second post safe.",
                 "mark": ["ivy"],
                 "notes": [["top", "retry a POST only with an idempotency key", "plain"]]},
                {"say": "Now picture 1,000 customers whose orders failed at once. Leo then serves 100 in each 10 ms.",
                 "voice": "Now picture a thousand customers whose orders failed at once. Leo then serves a hundred in each ten milliseconds.",
                 "mark": ["crowd"], "links": {CO: "solid"},
                 "notes": [["left", "1,000 clients, 100 answers each 10 ms", "plain"]]},
                {"say": "Each customer waits 100, 200, 400, then 800 ms, like all the others. Only 400 got coffee, with 5,400 orders.",
                 "voice": "Each customer waits the same doubling times as all the others. Only four hundred got coffee, with five thousand four hundred orders.",
                 "mark": ["crowd"], "move": [[CO, "kill", 0], [CO, "kill", 150], [CO, "kill", 300]],
                 "notes": [["left", "no jitter: 400 of 1,000 served", "danger"]]},
                {"say": "With random waits, all 1,000 got coffee by 1,128 ms. That is jitter.",
                 "voice": "With random waits, all thousand got coffee in about one second. That is jitter.",
                 "mark": ["crowd"], "move": [[CO, "kill", 0], [CO, "back", 900, "back"]],
                 "notes": [["left", "full jitter: 1,000 of 1,000, 4,194 orders", "mint"]]},
                {"say": "Three layers of 3 tries make 27 orders. Then, after a quiet hour, an order fails.",
                 "voice": "Three layers of three tries make twenty-seven orders. Then, after a quiet hour, an order fails.",
                 "mark": ["bucket"],
                 "notes": [["top", "a retry budget: below 10% of requests", "sand"]]},
            ],
        },
        {   # chapter 4, part 4: the idle line; back to the first scene
            "part": 3,
            "title": "Omar forgets the quiet line at 5 s, so the order at 9 s fails",
            "chips": ["The pool idle timeout and the balancer timer", "POST at 9 s: `Connection reset`",
                      "It fails after a quiet time, never under load"],
            "show": ALL,
            "links": {CO: "hide"},
            "beats": [
                {"say": "Ivy keeps her line to Omar open between orders. In the code, that is a pooled connection.",
                 "mark": ["ivy"], "move": [[IO, "req", 0, "back"], [IO, "back", 900]],
                 "notes": [["top", "the JDK pool keeps a line 30 s", "plain"]]},
                {"say": "But Omar forgets a quiet line after 5 seconds. Ivy orders at 0, 2 and 9 seconds.",
                 "voice": "But Omar forgets a quiet line after five seconds. Ivy orders at zero, two and nine seconds.",
                 "mark": ["omar"],
                 "notes": [["right", "the balancer forgets after 5 s", "plain"]]},
                {"say": "At 9 seconds, her POST meets `Connection reset`, and Leo never sees it.",
                 "voice": "At nine seconds, her post meets a connection reset, and Leo never sees it.",
                 "mark": ["ivy"], "move": [[IO, "req", 0, "back"], [IO, "empty", 700]],
                 "notes": [["left", "POST at 9 s: Connection reset", "danger"]]},
                {"say": "The JDK sends a GET again. With a 4-second pool, Ivy closes the line first, and the POST returns 200.",
                 "voice": "The J D K sends a get again. With a four-second pool, Ivy closes the line first, and the post works.",
                 "mark": ["ivy"], "move": [[IO, "req", 0, "back"], [OL, "req", 700], [OL, "back", 1400, "back"], [IO, "back", 2100]],
                 "notes": [["left", "POST with a 4 s pool: 200", "mint"]]},
                {"say": "Next morning, the first order goes through. Is the idle timeout of your pool below your balancer?",
                 "mark": ["omar"],
                 "notes": [["top", "pool < balancer < backend", "mint"]]},
            ],
        },
    ],
}
