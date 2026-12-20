"""The stage of lesson os-03: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of your coffee shop at the morning rush. Each payment waits about 120 ms for the card
   issuer, as a barista waits for the milk to steam.
2. The people: Leo, a barista who stays with one customer (a platform thread), and Mia, a barista who works the order
   rail (a carrier thread). They share one fridge and one till (the memory of the process).
3. The stake: 50 payments wait one after the other, and when you hire a barista for each waiting payment, the coffee shop
   stops at 34 new baristas, with an error that blames the fridge.
4. The search: count the badges behind the counter (the tasks), and find the busy barista by his badge number (the
   TID).
5. The first fix: one more barista for each waiting payment (platform threads). The badge limit stops it.
6. The turn: order slips. Mia pins a slip back on the rail while the milk steams, and takes the next one (a virtual
   thread unmounts): 10,000 payments wait on 37 tasks. The limits: a pinned slip keeps its barista, and slips do not
   make a busy barista faster.
7. The return: the next morning the rail is long, and the staff stays at 37. In your code: which threads only wait?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coffee counter with order slips on
a rail of found-03, the course's picture of a work queue, and the picture of the lesson text. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The fridge, the rail, the customers and the badge gauge
are on the centre line. Leo (left) and Mia (right) are a mirror pair: each has a link to the rail (u = -4, v = 4)
and a link from the customers (v = -6, u = 6).
"""

LR, MR, CL, CM = "lr", "mr", "cl", "cm"     # Leo and the rail, Mia and the rail, customers to Leo, customers to Mia

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. A fridge stands at the back, and an order rail with slips stands in front of "
           "it. Leo, a barista, has a counter on the left, and Mia, a barista, has a counter on the right. Customers "
           "wait at the front, and a gauge for the staff badges stands in front of them.",
    "legend": [["an order: a payment", "req"], ["a coffee: the result", "back"], ["a slip back on the rail", "msg"]],
    "view": {"wide": [-350, -290, 700, 560], "phone": [-170, -306, 340, 580]},
    "slots": {
        "top": {"wide": [0, -270], "phone": [0, -286]},
        "left": {"wide": [-215, -90], "phone": [0, 222]},
        "right": {"wide": [215, -90], "phone": [0, 253]},
    },
    "things": {
        "fridge": {"kind": "Fridge", "at": [-14, 14], "phone": [-15, 15], "name": "Fridge and till", "tag": "over",
                   "opts": {"food": 3}},
        "rail": {"kind": "Rail", "at": [-4, 4], "phone": [-6, 6], "name": "Order rail", "tag": "over",
                 "opts": {"orders": [], "slots": 6}},
        "leo": {"kind": "ServiceDesk", "at": [-4, -6], "phone": [-6, -1], "name": "Leo, a barista",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "mia": {"kind": "ServiceDesk", "at": [6, 4], "phone": [1, 6], "name": "Mia, a barista",
                "opts": {"sign": "coffee", "skin": "deep", "hair": "#1f1a17", "shirt": "orange", "bun": True}},
        "crowd": {"kind": "Crowd", "at": [6, -6], "phone": [1, -1], "name": "Payments that wait",
                  "opts": {"people": 3}},
        "gauge": {"kind": "Gauge", "at": [13, -13], "phone": [8, -8], "name": "Staff badges",
                  "opts": {"value": 0.45}},
    },
    "links": {
        LR: ["rail", "leo", {"heads": "both"}],
        MR: ["rail", "mia", {"heads": "both"}],
        CL: ["crowd", "leo", {"heads": "both"}],
        CM: ["crowd", "mia", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 0: a thread shares the memory of its process
            "part": 0,
            "title": "Two baristas share one fridge, and each one is a thread",
            "chips": ["`clone` with `CLONE_VM`, `CLONE_THREAD`", "Tasks that share one memory: a thread group",
                      "`fork` gives a copy: no shared cache"],
            "show": ["fridge", "rail", "leo", "mia", "crowd"],
            "links": {LR: "hide", MR: "hide"},
            "beats": [
                {"say": "It is the morning rush at your coffee shop. Each payment waits about 120 ms for the card issuer.",
                 "voice": "It is the morning rush at your coffee shop. Each payment waits about one hundred and twenty milliseconds for the card issuer.",
                 "mark": ["crowd"], "dim": ["mia"],
                 "move": [[CL, "req", 0]],
                 "notes": [["top", "about 120 ms for each payment", "plain"]]},
                {"say": "With one barista, 50 payments wait in a line. A second coffee shop has its own fridge, so it cannot share a cache.",
                 "voice": "With one barista, fifty payments wait in a line. A second coffee shop has its own fridge, so it cannot share a cache.",
                 "mark": ["fridge"], "dim": ["mia"],
                 "notes": [["top", "fork: a new shop with a copy of the fridge", "danger"]]},
                {"say": "So Leo and Mia work at one counter, with one fridge and one till. In the code, each barista is a thread.",
                 "mark": ["leo", "mia"],
                 "move": [[CL, "req", 0], [CM, "req", 300]],
                 "notes": [["left", "Leo: a thread", "sand"], ["right", "Mia: a thread", "sand"]]},
                {"say": "`clone` hires each one, and `CLONE_VM` says: share the memory. The coffee shop is one thread group.",
                 "voice": "Clone hires each one, and one flag says: share the memory. The coffee shop is one thread group.",
                 "mark": ["fridge"],
                 "notes": [["top", "CLONE_VM: one memory for all tasks", "mint"]]},
                {"say": "Then you count the staff.",
                 "mark": ["leo", "mia"]},
            ],
        },
        {   # chapter 2, part 1: count the tasks
            "part": 1,
            "title": "Your code hires 3 baristas; the shop already has about 30",
            "chips": ["`ls /proc/<pid>/task/`, then `comm`", "35, 36 and 37 tasks in three runs",
                      "Each task counts against the limits"],
            "show": ["fridge", "rail", "leo", "mia", "crowd"],
            "links": {LR: "hide", MR: "hide"},
            "beats": [
                {"say": "You count the badges in `/proc/<pid>/task/`. Your code hires 3 baristas, and Leo is one of them.",
                 "voice": "You count the badges in the task folder. Your code hires three baristas, and Leo is one of them.",
                 "mark": ["leo"],
                 "notes": [["left", "Leo: one of your 3 threads", "sand"]]},
                {"say": "Three runs give 35, 36 and 37 badges. Where do the others come from?",
                 "voice": "Three runs give thirty-five, thirty-six and thirty-seven badges. Where do the others come from?",
                 "mark": ["fridge"],
                 "notes": [["top", "35, 36 and 37 tasks", "danger"]]},
                {"say": "13 work the slips: 12 carriers, one for each CPU, and a timer. Mia is one of the carriers.",
                 "voice": "Thirteen work the slips: twelve carriers, one for each CPU, and a timer. Mia is one of the carriers.",
                 "mark": ["mia"],
                 "notes": [["right", "13 ForkJoinPool-1-: 12 carriers, a timer", "plain"]]},
                {"say": "10 run the JVM, 5 clean for the garbage collector, and 2 compile code.",
                 "voice": "Ten run the J V M, five clean for the garbage collector, and two compile code.",
                 "mark": ["fridge"],
                 "notes": [["top", "10 service, 5 G1, 2 JIT, 2 java", "plain"]]},
                {"say": "So the coffee shop has about 30 badges before your code starts. Then Leo burns a full CPU.",
                 "voice": "So the coffee shop has about thirty badges before your code starts. Then Leo burns a full CPU.",
                 "mark": ["leo"], "set": {"leo": {"sign": "busy"}}},
            ],
        },
        {   # chapter 3, part 2: join ps and jstack on the TID
            "part": 2,
            "title": "One badge number joins the list of the kernel and of the JVM",
            "chips": ["`ps -L`, then `jstack`", "TID 267: 99.7%, `nid=267`", "Names are cut at 15 characters"],
            "callout": ["insight", "Rule", "Join on the TID, never on a thread name."],
            "show": ["fridge", "rail", "leo", "mia", "crowd"],
            "links": {LR: "hide", MR: "hide"},
            "set": {"leo": {"sign": "busy"}},
            "beats": [
                {"say": "`ps -L` shows badge 267 at 99.7% of a CPU. The kernel knows the number, but not the Java name.",
                 "voice": "P S shows badge two hundred sixty-seven at almost all of one CPU. The kernel knows the number, not the Java name.",
                 "mark": ["leo"],
                 "notes": [["left", "ps -L: 267 99.7 fraud-scorer", "plain"]]},
                {"say": "`jstack` knows the Java names. Its line for `fraud-scorer` has `nid=267`: the same badge.",
                 "voice": "J stack knows the Java names. Its line for the fraud scorer has the same badge number.",
                 "mark": ["leo"],
                 "notes": [["left", "\"fraud-scorer\" #27 [267] nid=267", "mint"]]},
                {"say": "Its stack shows the method `score`. It used `cpu=5152.83ms` in `elapsed=5.16s`.",
                 "voice": "Its stack shows the score method. It used about five seconds of CPU in five seconds.",
                 "mark": ["leo"],
                 "notes": [["left", "cpu=5152.83ms elapsed=5.16s", "plain"]]},
                {"say": "The kernel keeps only 15 characters of a name. So join on the badge, never on the name.",
                 "voice": "The kernel keeps only fifteen characters of a name. So join on the badge, never on the name.",
                 "mark": ["mia"],
                 "notes": [["right", "ForkJoinPool-1-: 15 characters", "danger"]]},
                {"say": "Now the rush grows, and you hire one barista for each payment that waits.",
                 "mark": ["crowd"], "set": {"crowd": {"people": 8}}},
            ],
        },
        {   # chapter 4, part 3: the task limit
            "part": 3,
            "title": "At 34 new baristas, the coffee shop can hire no one more",
            "chips": ["`docker run --pids-limit 64`", "`clone` fails with `EAGAIN`: 63 of 64 tasks",
                      "The error blames memory"],
            "show": ["fridge", "rail", "leo", "mia", "crowd", "gauge"],
            "links": {LR: "hide", MR: "hide"},
            "set": {"crowd": {"people": 8}},
            "beats": [
                {"say": "`ThreadFlood` hires one platform barista for each payment, and each one only waits for the issuer.",
                 "voice": "The flood demo hires one platform barista for each payment, and each one only waits for the issuer.",
                 "mark": ["crowd"],
                 "move": [[CL, "req", 0], [CM, "req", 300]]},
                {"say": "Under `--pids-limit 64`, it stops after 34 baristas. The JVM holds 63 badges of the 64.",
                 "voice": "Under a limit of sixty-four tasks, it stops after thirty-four baristas. The J V M holds sixty-three badges.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.98}},
                 "notes": [["top", "failed after 34 platform threads: 63 tasks", "danger"]]},
                {"say": "The error says `OutOfMemoryError: unable to create native thread`. But the fridge is almost empty.",
                 "voice": "The error says: out of memory, unable to create native thread. But the fridge is almost empty.",
                 "mark": ["fridge"], "set": {"gauge": {"value": 0.98}, "fridge": {"food": 1}},
                 "notes": [["top", "unable to create native thread", "danger"]]},
                {"say": "The kernel refused a badge, and `pids.events` says `max 4`. So read the task limit before you add memory.",
                 "voice": "The kernel refused a badge, four times. So read the task limit before you add memory.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.98}, "fridge": {"food": 1}},
                 "notes": [["top", "pids.max and pids.events first", "mint"]]},
                {"say": "And each new barista only stands and waits for the milk. Can a wait cost no badge?",
                 "mark": ["leo"], "set": {"gauge": {"value": 0.98}, "fridge": {"food": 1}, "leo": {"sleep": True}}},
            ],
        },
        {   # chapter 5, part 4: virtual threads; back to the first scene
            "part": 4,
            "title": "A slip goes back on the rail, and 10,000 waits need 37 tasks",
            "chips": ["`Thread.ofVirtual()`, carriers of a `ForkJoinPool`", "10,000 started, on 37 OS threads",
                      "A pinned wait keeps its carrier"],
            "show": ["fridge", "rail", "leo", "mia", "crowd", "gauge"],
            "set": {"crowd": {"people": 8}, "rail": {"orders": ["21", "22", "23", "24"]}},
            "beats": [
                {"say": "So each payment becomes a slip on the rail. Mia takes one and starts the milk.",
                 "mark": ["rail"],
                 "move": [[MR, "req", 0], [CM, "back", 900, "back"]],
                 "notes": [["top", "a slip: a virtual thread", "sand"]]},
                {"say": "While the milk steams, Mia pins the slip back and takes the next. In the code, the virtual thread unmounts.",
                 "mark": ["mia"],
                 "move": [[MR, "msg", 0, "back"], [MR, "req", 900]],
                 "notes": [["right", "unmount: the stack goes to the heap", "plain"]]},
                {"say": "Under the same limit, all 10,000 payments started, on 37 tasks.",
                 "voice": "Under the same limit, all ten thousand payments started, on thirty-seven tasks.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.55}},
                 "notes": [["top", "ThreadFlood virtual 10000: 37 OS threads", "mint"]]},
                {"say": "A wait in a class initializer keeps its barista. We call that pinning, and a slip does not make busy Leo faster.",
                 "mark": ["leo"], "set": {"gauge": {"value": 0.55}, "leo": {"sign": "busy"}},
                 "notes": [["left", "not faster threads: more waits at once", "danger"]]},
                {"say": "Next morning, the rail is long, and the staff stays at 37. Which threads in your code only wait?",
                 "voice": "Next morning, the rail is long, and the staff stays at thirty-seven. Which threads in your code only wait?",
                 "mark": ["rail"], "set": {"gauge": {"value": 0.55}, "rail": {"orders": ["25", "26", "27", "28", "29"]}},
                 "move": [[CM, "req", 0], [MR, "msg", 600, "back"]],
                 "notes": [["top", "a wait: a virtual thread; busy work: a pool", "mint"]]},
            ],
        },
    ],
}
