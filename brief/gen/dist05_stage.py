"""The stage of lesson dist-05: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop at night. The payout file of batch-118 must be written one time, and only the person with
   the pen may write it. The pen is in the office, and the manager lends it for 10 minutes (a lease).
2. The people: Anna, Ben and Nina, three cashiers (the servers pod-a, pod-b and pod-c). The manager is Redis.
3. The stake: two cashiers write the payout file, so the shops can get paid two times, and nobody sees an error.
4. The search: one loan, from near. Anna is on a long phone call (a pause), the lease ends, Ben gets the pen, and
   Anna's late return takes back Ben's pen, so Nina gets it too.
5. The first fix: a random name on each pen and a return in one move (the token and the script), then an alarm that
   renews the loan (the watchdog). Nina stays out, but Anna and Ben still both write, and the alarm stops during the call.
6. The turn: each pen gets a number (33, 34), and the file refuses a line with a lower number than the last one
   (the fencing token). The limit: the numbers come from one office, and Redlock with five offices gives no number.
7. The return: the night of batch-118 again, and the file keeps only Ben's 4,210 payouts. In your code: does the
   store check a fencing token?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the course picture of a lock, two
cashiers with one paper tally and one pen (JVM Workbench), as the `analogy` of the lesson names it. Each number of the
stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The manager's desk stands on the centre line at the back,
the payout file (a tally) on the centre line at the front, and the pen between them. Anna and Ben are a mirror pair, with
links to the desk (u = -5, v = 5) and to the file (v = -6, u = 6). Nina stands behind the desk on the left (v = 5), and
the deputy desk (the replica) is her mirror on the right (u = -5). The alarm (the watchdog) stands in front of Anna.
"""

AM, BM, NM, AT, BT, MD = "am", "bm", "nm", "at", "bt", "md"   # Anna, Ben, Nina to the manager; Anna, Ben to the file; manager to deputy

ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
ALL = ["mgr", "pen", "file", "anna", "ben", "nina", "deputy"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor at night. The manager sits at a desk at the back, and one pen in a holder stands in "
           "front of the desk. The payout file, a paper tally, stands at the front. Anna stands at the left and Ben at "
           "the right. Nina waits behind the desk on the left, and a deputy desk stands on the right.",
    "legend": [["a cashier asks for or returns the pen", "req"], ["the pen on its way to a cashier", "mine"],
               ["a line written to the file", "write"], ["a renewal of the loan", "ping"], ["a copy to the deputy", "msg"]],
    "view": {"wide": [-350, -190, 700, 380], "phone": [-170, -240, 340, 460]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -218]},
        "left": {"wide": [-228, -60], "phone": [0, 162]},
        "right": {"wide": [228, -60], "phone": [0, 192]},
    },
    "things": {
        "mgr": {"kind": "ServiceDesk", "at": [-5, 5], "phone": [-6, 6], "name": "Manager",
                "opts": {"sign": "Redis", "skin": "medium", "hair": "#2b211c", "glasses": True}},
        "pen": {"kind": "Pen", "at": [1, -1], "phone": None, "name": "The pen"},
        "file": {"kind": "Tally", "at": [6, -6], "phone": [3, -3], "name": "batch-118", "opts": {"marks": 4}},
        "anna": {"kind": "Person", "at": [-5, -6], "phone": [-6, -3], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Person", "at": [6, 5], "phone": [3, 6], "name": "Ben", "opts": BEN},
        "nina": {"kind": "Person", "at": [-12, 5], "phone": [-12, 6], "name": "Nina",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#3b2a20"}},
        "alarm": {"kind": "AlarmClock", "at": [1, -12], "phone": [1, -9], "name": "Alarm"},
        "deputy": {"kind": "ServiceDesk", "at": [-5, 12], "phone": [-6, 12], "name": "Deputy",
                   "opts": {"sign": "deputy", "skin": "light", "hair": "#a0703c"}},
    },
    "links": {
        AM: ["anna", "mgr", {"heads": "both"}],
        BM: ["ben", "mgr", {"heads": "both"}],
        NM: ["nina", "mgr", {"heads": "both"}],
        AT: ["anna", "file", {"heads": "end"}],
        BT: ["ben", "file", {"heads": "end"}],
        MD: ["mgr", "deputy", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a lease, a pause, and a late DEL that frees the lock of B
            "part": 0,
            "title": "A late return frees Ben's pen for Nina",
            "chips": ["`SET lock:settle pod-a NX PX 10000`", "A pauses, B takes it, A's `DEL` frees it",
                      "C runs while B still works"],
            "show": ALL,
            "links": {MD: "hide"},
            "beats": [
                {"say": "At night, your shop must write the payout file of `batch-118` one time.",
                 "voice": "At night, your shop must write the payout file of batch one hundred eighteen one time.",
                 "mark": ["file"],
                 "notes": [["top", "one payout file, written one time", "sand"]]},
                {"say": "The manager lends the pen for 10 minutes. In the code, the pen is a Redis key with a deadline: a lease.",
                 "voice": "The manager lends the pen for ten minutes. In the code, the pen is a Redis key with a deadline: a lease.",
                 "mark": ["mgr"], "set": {"pen": {"state": "out"}},
                 "move": [[AM, "req", 0], [AM, "mine", 900, "back"]],
                 "notes": [["left", "Anna: SET NX PX 10000 gives OK", "plain"]]},
                {"say": "Then a long phone call stops Anna, and her loan ends. The manager lends the pen to Ben.",
                 "mark": ["anna"], "set": {"anna": {"hold": "phone"}},
                 "move": [[BM, "req", 0], [BM, "mine", 900, "back"]],
                 "notes": [["left", "PTTL -2: the lease is gone", "danger"]]},
                {"say": "Anna hangs up and returns the pen. The manager takes back Ben's pen, and Nina gets it.",
                 "mark": ["nina"], "set": {"anna": {"hold": "none"}},
                 "move": [[AM, "req", 0], [NM, "mine", 900, "back"]],
                 "notes": [["left", "DEL of Anna returns 1: Ben's lock", "danger"]]},
                {"say": "Now Ben and Nina both work, with no error. Whose pen came back?",
                 "mark": ["ben", "nina"],
                 "notes": [["top", "two holders, and no error", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: a random token and a release in one script
            "part": 1,
            "title": "A name on the pen stops the wrong return",
            "chips": ["A token in the key, one release script", "A's late release returns `0`",
                      "A and B still both ran the job"],
            "show": ALL,
            "set": {"pen": {"state": "out"}},
            "links": {MD: "hide"},
            "beats": [
                {"say": "So the manager writes a random name on each pen. Ben's pen says `tok-b-6f1e`.",
                 "voice": "So the manager writes a random name on each pen. Ben's pen says tok B six F one E.",
                 "mark": ["mgr"],
                 "notes": [["right", "Ben: tok-b-6f1e", "plain"]]},
                {"say": "Why not look at the name, then take the pen? Between the two moves, Ben's loan can start.",
                 "mark": ["mgr"],
                 "notes": [["top", "GET, compare, DEL: a gap", "danger"]]},
                {"say": "So the return is one move: the manager takes the pen only if the name matches. In the code, that is one Lua script.",
                 "mark": ["mgr"],
                 "notes": [["top", "one script: GET, compare, DEL", "mint"]]},
                {"say": "Anna's late return now gets 0, and Nina stays out.",
                 "voice": "Anna's late return now gets zero, and Nina stays out.",
                 "mark": ["anna"], "move": [[AM, "req", 0], [AM, "back", 900, "back"]],
                 "notes": [["left", "the script returns 0", "mint"]]},
                {"say": "But Anna and Ben both wrote the file. Can Anna keep the pen while she works?",
                 "mark": ["file"], "move": [[AT, "write", 0], [BT, "write", 300]],
                 "notes": [["top", "both ran the job", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the watchdog renews the lease, and a pause stops it
            "part": 2,
            "title": "The renewal alarm stops during the call",
            "chips": ["Redisson `lock()` and its watchdog", "`PTTL` never fell below 1,981 ms",
                      "A pause stops the watchdog too"],
            "show": ALL + ["alarm"],
            "set": {"pen": {"state": "out"}},
            "links": {MD: "hide"},
            "beats": [
                {"say": "A long loan? If Anna faints one second in, the shop waits 9 minutes and 59 seconds.",
                 "voice": "A long loan? If Anna faints one second in, the shop waits nine minutes and fifty-nine seconds.",
                 "mark": ["anna"],
                 "notes": [["top", "a long lease blocks the payouts", "danger"]]},
                {"say": "So Anna takes a short loan and sets an alarm. At each ring, she renews the loan.",
                 "mark": ["alarm"], "set": {"alarm": {"ringing": True}},
                 "move": [[AM, "ping", 0], [AM, "ping", 1400]],
                 "notes": [["left", "renew about once a second", "plain"]]},
                {"say": "In the code, the alarm is the Redisson watchdog. With a 3 second lease, `PTTL` never fell below 1,981 ms.",
                 "voice": "In the code, the alarm is the Redisson watchdog. With a three second lease, the time left never fell below one thousand nine hundred eighty-one milliseconds.",
                 "mark": ["alarm"],
                 "notes": [["left", "PTTL: 1,981 to 2,998 ms", "mint"]]},
                {"say": "But during her long call, Anna does not hear the alarm. The loan ends.",
                 "mark": ["anna"], "set": {"anna": {"hold": "phone"}, "alarm": {"ringing": False}},
                 "notes": [["left", "a GC pause stops the watchdog too", "danger"]]},
                {"say": "Who sees each line that Anna writes? Only the file, so the file decides.",
                 "mark": ["file"]},
            ],
        },
        {   # chapter 4, part 4: fencing tokens, the store refuses 33 after 34
            "part": 3,
            "title": "The file refuses pen 33 after pen 34",
            "chips": ["`INCR fence:{settle}` in the acquire script", "B writes with 34, then A with 33",
                      "The counter is as safe as one Redis"],
            "callout": ["insight", "Rule", "The holder cannot know that its lease ended, so the store decides."],
            "show": ALL,
            "set": {"pen": {"state": "out"}},
            "links": {MD: "hide"},
            "beats": [
                {"say": "So the manager puts a number on each pen. Anna gets pen 33, and Ben gets pen 34.",
                 "voice": "So the manager puts a number on each pen. Anna gets pen thirty-three, and Ben gets pen thirty-four.",
                 "mark": ["mgr"], "move": [[AM, "mine", 0, "back"], [BM, "mine", 600, "back"]],
                 "notes": [["left", "Anna: 33", "plain"], ["right", "Ben: 34", "plain"]]},
                {"say": "Each line carries its pen number. The file keeps the highest number that it accepted.",
                 "mark": ["file"],
                 "notes": [["top", "the file keeps the highest token", "plain"]]},
                {"say": "Ben writes with pen 34. Then Anna hangs up, writes with pen 33, and the file refuses her line.",
                 "voice": "Ben writes with pen thirty-four. Then Anna hangs up, writes with pen thirty-three, and the file refuses her line.",
                 "mark": ["anna"], "set": {"file": {"total": "34"}},
                 "move": [[BT, "write", 0], [AT, "write", 1200]],
                 "notes": [["left", "write of A returns 0", "danger"], ["right", "write of B returns 1", "mint"]]},
                {"say": "In the code, the pen number is a fencing token. The file keeps 34 with the 4,210 payouts of Ben.",
                 "voice": "In the code, the pen number is a fencing token. The file keeps thirty-four with the four thousand two hundred ten payouts of Ben.",
                 "mark": ["file"], "set": {"file": {"total": "34"}},
                 "notes": [["top", "fence 34: the 4,210 payouts of B", "mint"]]},
                {"say": "But each number comes from one office. What if that office fails?",
                 "mark": ["mgr"], "set": {"file": {"total": "34"}}},
            ],
        },
        {   # chapter 5, part 5: a failover, Redlock, and the return to the first night
            "part": 4,
            "title": "Five offices still give no pen number",
            "chips": ["Redlock: `SET NX PX` on 5 primaries", "Locked with 3 of 5 yes",
                      "No fencing token, and it depends on timing"],
            "callout": ["warn", "Rule", "For efficiency, one Redis is sufficient. For correctness, let the resource decide."],
            "show": ALL,
            "set": {"pen": {"state": "out"}, "file": {"total": "34"}},
            "beats": [
                {"say": "A deputy copies each loan. The manager lends Anna the pen, then faints before the copy.",
                 "mark": ["deputy"], "dim": ["mgr"], "move": [[AM, "mine", 0, "back"], [MD, "msg", 900]],
                 "notes": [["right", "the copy never arrives", "danger"]]},
                {"say": "The deputy takes over and lends the same pen to Ben. In the code, that is a Redis failover.",
                 "mark": ["deputy"], "dim": ["mgr"],
                 "notes": [["right", "a failover: two holders", "danger"]]},
                {"say": "Redlock asks 5 separate offices for 3 yes votes. It depends on timing, and its random names have no order.",
                 "voice": "Redlock asks five separate offices for three yes votes. It depends on timing, and its random names have no order.",
                 "mark": ["mgr", "deputy"],
                 "notes": [["top", "Redlock: no fencing token", "danger"]]},
                {"say": "Back at the night of `batch-118`, the file refuses each late line.",
                 "voice": "Back at the night of batch one hundred eighteen, the file refuses each late line.",
                 "mark": ["file"],
                 "notes": [["top", "the file decides", "mint"]]},
                {"say": "In your code, find each lock that guards a payment. Does the store check a fencing token?",
                 "mark": ["file"]},
            ],
        },
    ],
}
