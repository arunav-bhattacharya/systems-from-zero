"""The stage of lesson found-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the shop of your payments company at closing time. The shop must add up 1,000,000 card payments for 5,000
   merchants before morning.
2. The people: Anna and Ben, two cashiers who share one paper tally and one pen.
3. The stake: you add cashiers to finish sooner, and after 48 workers the job gets slower.
4. The search: watch the wait for the pen, and later the calls between the shops.
5. The first fix: more cashiers in one shop (the pen and the work that runs alone cap them), then more shops that phone
   each other at closing (the calls grow with each pair, and a call can drop).
6. The turn: choose what the shops share. Keep the notebook on storage machines apart from the shop, rent a shop by the
   call only for work that comes in bursts, and split the shops by team, not for speed.
7. The return: back in the first shop, Anna adds up the payments alone in 100.0 ms, and the cluster needs 16 workers
   to beat her. In your code: what does one good thread take?

The picture is the analogy of the lesson (brief/retrofit/found-05.md). It reuses pictures that the reader already
knows: Anna and Ben with one tally and one pen from JVM Workbench (shared memory and its lock; the wait for the pen
is alpha), and the notebook of this course (the write-ahead log) for "the log is the database". More shops that
phone each other are shared nothing: the calls per pair are beta, and a phone call stands for a network message.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The first shop is the scene of conc-03, closer
together: the tally at the back on the centre line, Anna and Ben as a mirror pair with links along u = -4 and v = 4,
and the pen in front on the centre line (links along v = -4 and u = 4). Shop B and shop C are a mirror pair in the
front corners, and the telephone between them is on the centre line behind the tally, with links along u = -9 and
v = 9, over the heads of Anna and Ben. The notebook lies left of Anna, with a link along v = -4.
"""

A_T, B_T, P_A, P_B, B_P, P_C, A_N = "at", "bt", "pa", "pb", "bp", "pc", "an"

SHOP = ["tally", "pen", "anna", "ben"]
TOWN = SHOP + ["shopB", "shopC", "phone"]
CALLS_OFF = {B_P: "hide", P_C: "hide"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor. A paper tally stands at the back, and one pen stands in front. Anna and Ben, two "
           "cashiers, stand left and right. Two market stalls, shop B and shop C, stand at the front corners, with a "
           "telephone between them at the back. An open notebook lies left of Anna.",
    "legend": [["the pen on its way to a cashier", "mine"], ["a phone call: a network message", "msg"],
               ["a notebook line", "write"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 388]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -122], "phone": [0, 125]},
        "right": {"wide": [218, -122], "phone": [0, 155]},
    },
    "things": {
        "tally": {"kind": "Tally", "at": [-4, 4], "phone": [-12, 12], "name": "Shared tally",
                  "opts": {"total": "", "marks": 2}},
        "anna": {"kind": "Person", "at": [-4, -4], "phone": [-12, 4], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#5a3a24"}},
        "ben": {"kind": "Person", "at": [4, 4], "phone": [-4, 12], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "pen": {"kind": "Pen", "at": [4, -4], "phone": [-4, 4], "name": "One pen"},
        "shopB": {"kind": "Stall", "at": [-9, -11], "phone": [-4, -4], "name": "Shop B", "opts": {"mat": "#5d8fc7"}},
        "shopC": {"kind": "Stall", "at": [11, 9], "phone": [4, 4], "name": "Shop C", "opts": {"mat": "#5d8fc7"}},
        "phone": {"kind": "Telephone", "at": [-9, 9], "phone": [4, -4]},
        "book": {"kind": "Ledger", "at": [-10, -4], "phone": [-8, 4], "name": "Notebook",
                 "opts": {"rows": 4}},
    },
    "links": {
        A_T: ["anna", "tally", {"heads": "both"}],
        B_T: ["ben", "tally", {"heads": "both"}],
        P_A: ["pen", "anna", {"heads": "none", "variant": "dashed"}],
        P_B: ["pen", "ben", {"heads": "none", "variant": "dashed"}],
        B_P: ["shopB", "phone", {"heads": "both"}],
        P_C: ["phone", "shopC", {"heads": "both"}],
        A_N: ["anna", "book", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one bigger shop; the pen, the work that runs alone, and the pairs
            "part": 0,
            "title": "More cashiers help up to 48, and then the job gets slower",
            "chips": ["One machine, one table of totals, one lock", "Fastest at 48 workers",
                      "Serial work and pairs cap the speed-up"],
            "show": SHOP,
            "links": {B_P: "hide", P_C: "hide", A_N: "hide"},
            "beats": [
                {"say": "The shop closes. Now it must add up 1,000,000 payments for 5,000 merchants.",
                 "voice": "The shop closes. Now it must add up one million payments for five thousand merchants.",
                 "mark": ["tally"],
                 "notes": [["top", "the settlement batch: 1,000,000 payments", "sand"]]},
                {"say": "Anna and Ben share one tally and one pen. In the code, the pen is a lock.",
                 "mark": ["pen"], "set": {"pen": {"state": "out"}, "tally": {"marks": 5}},
                 "move": [[P_A, "mine", 0]],
                 "notes": [["left", "shared memory: one tally, one pen", "sand"]]},
                {"say": "So you hire more cashiers. The job gets faster up to 48 workers, then slower.",
                 "voice": "So you hire more cashiers. The job gets faster up to forty-eight workers, then slower.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "fastest at 48 workers, slower at 128", "danger"]]},
                {"say": "Some work runs on one worker only: 20 ms to start, 5 ms to save. The pen adds a wait.",
                 "voice": "Some work runs on one worker only: twenty milliseconds to start, five to save. The pen adds a wait.",
                 "mark": ["pen"], "set": {"pen": {"state": "in"}},
                 "notes": [["left", "the wait for the pen: alpha", "plain"]]},
                {"say": "Each pair of workers also swaps totals: 4 make 12 pairs, 40 make 1,560. Is one shop enough?",
                 "voice": "Each pair of workers also swaps totals: four make twelve pairs, forty make fifteen hundred and sixty. Is one shop enough?",
                 "mark": ["tally"],
                 "notes": [["top", "4 workers: 12 pairs, 40 workers: 1,560", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: more shops, each with its own tally, that phone each other
            "part": 1,
            "title": "Each new shop keeps its own tally and phones the others",
            "chips": ["Partitions, and a shuffle between nodes", "Shared memory, shared disk or shared nothing",
                      "A lost call leaves a node in doubt"],
            "show": TOWN,
            "links": {A_T: "hide", B_T: "hide", P_A: "hide", P_B: "hide", A_N: "hide", B_P: "solid", P_C: "solid"},
            "beats": [
                {"say": "So you open more shops, each with its own tally. That is shared nothing.",
                 "mark": ["shopB", "shopC"],
                 "notes": [["top", "shared nothing: each shop, its own tally", "sand"]]},
                {"say": "At closing, each shop phones each other shop and swaps the totals of its merchants.",
                 "mark": ["phone"], "set": {"phone": {"state": "ring"}},
                 "move": [[B_P, "msg", 0], [P_C, "msg", 900], [P_C, "msg", 1800, "back"], [B_P, "msg", 2700, "back"]]},
                {"say": "In the code, a shop is a node, and a call is a network message. The calls per pair are beta.",
                 "mark": ["phone"], "set": {"phone": {"state": "up"}},
                 "notes": [["left", "a node: one shop", "plain"], ["right", "the calls per pair: beta", "plain"]]},
                {"say": "A middle way gives each shop its own cashiers and one shared store room. Oracle RAC works that way.",
                 "voice": "A middle way gives each shop its own cashiers and one shared store room. Oracle R A C works that way.",
                 "mark": ["tally"],
                 "notes": [["top", "shared disk: one store room for all", "plain"]]},
                {"say": "But a call can drop. Then a shop cannot tell if the other shop wrote the total.",
                 "mark": ["shopC"], "set": {"phone": {"state": "down"}}, "links": {P_C: "dashed"},
                 "notes": [["top", "a lost call: did the other side act?", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the cloud brings back the shared disk; the notebook is the database
            "part": 2,
            "title": "Only the notebook lines leave the shop, and six copies keep them",
            "chips": ["Storage apart from compute", "35 times the transactions of mirrored MySQL",
                      "The memory of the instance is only a cache"],
            "callout": ["insight", "Rule", "Ask where the durable copy is, and what is only a cache."],
            "show": TOWN + ["book"],
            "dim": ["shopB", "shopC", "phone"],
            "links": {A_T: "solid", B_T: "hide", P_A: "hide", P_B: "hide", B_P: "hide", P_C: "hide", A_N: "solid"},
            "beats": [
                {"say": "A rented computer loses its own disk when it stops. So keep the durable copy apart from the shop.",
                 "mark": ["anna"], "dim": ["shopB", "shopC", "phone"]},
                {"say": "Anna writes each change as a line in her notebook. Aurora sends only those lines to storage machines.",
                 "mark": ["book"], "dim": ["shopB", "shopC", "phone"], "set": {"book": {"rows": 5}},
                 "move": [[A_N, "write", 0], [A_N, "write", 700]],
                 "notes": [["left", "the notebook: the redo log", "sand"]]},
                {"say": "Storage machines build the pages. Aurora ran 35 times the transactions of mirrored MySQL.",
                 "voice": "Storage machines build the pages. Aurora ran thirty-five times the transactions of mirrored My Sequel.",
                 "mark": ["book"], "dim": ["shopB", "shopC", "phone"],
                 "notes": [["top", "the log is the database: 35 times", "mint"]]},
                {"say": "Each piece has 6 copies in 3 zones. A write needs 4, and a read needs 3.",
                 "voice": "Each piece has six copies in three zones. A write needs four, and a read needs three.",
                 "mark": ["book"], "dim": ["shopB", "shopC", "phone"],
                 "notes": [["left", "6 copies: write 4, read 3", "plain"]]},
                {"say": "So Aurora can lose a full zone and still write. Must each shop stay open all night, then?",
                 "mark": ["shopC"], "dim": ["shopB", "phone"]},
            ],
        },
        {   # chapter 4, part 4: serverless, a shop rented by the call, and the cold start
            "part": 3,
            "title": "Shop C opens only when a call comes, and the first call waits",
            "chips": ["A function that handles one request", "Cold starts in under 1% of calls",
                      "Steady work can cost more"],
            "show": TOWN,
            "links": {A_T: "hide", B_T: "hide", P_A: "hide", P_B: "hide", B_P: "solid", P_C: "solid", A_N: "hide"},
            "set": {"shopC": {"closed": True}, "phone": {"state": "down"}},
            "beats": [
                {"say": "Now shop C opens only when a call comes, and you pay for its open minutes. That is serverless.",
                 "mark": ["shopC"],
                 "notes": [["right", "rented by the call: serverless", "sand"]]},
                {"say": "The first call waits while the shop opens. That wait is a cold start.",
                 "mark": ["shopC"], "set": {"shopC": {"closed": False}, "phone": {"state": "ring"}},
                 "move": [[P_C, "msg", 0]],
                 "notes": [["right", "the first call waits: a cold start", "danger"]]},
                {"say": "Cold starts came in under 1% of calls, but since August 2025 the start costs money.",
                 "voice": "Cold starts came in under one percent of calls, but since August twenty twenty-five the start costs money.",
                 "mark": ["shopC"]},
                {"say": "A webhook 20 times an hour suits it. The nightly payout job is steady, so it does not.",
                 "voice": "A webhook twenty times an hour suits it. The nightly payout job is steady, so it does not.",
                 "mark": ["phone"], "move": [[P_C, "msg", 0]],
                 "notes": [["top", "bursty: rent it; steady: keep a machine", "plain"]]},
                {"say": "Prime Video moved one steady service off it and cut the cost by over 90%. Who runs each shop?",
                 "voice": "Prime Video moved one steady service off it and cut the cost by over ninety percent. Who runs each shop?",
                 "mark": ["shopB", "shopC"]},
            ],
        },
        {   # chapter 5, part 5: microservices, one team for each shop
            "part": 4,
            "title": "Each team owns one shop, and one payment now needs two shops",
            "chips": ["One service, one API, one database", "Teams release without waiting",
                      "No transaction covers two databases"],
            "show": TOWN,
            "links": {A_T: "hide", B_T: "hide", P_A: "hide", P_B: "hide", B_P: "solid", P_C: "solid", A_N: "hide"},
            "set": {"phone": {"state": "down"}},
            "beats": [
                {"say": "Now one team runs each shop. In the code, a shop is a service with one API and one database.",
                 "voice": "Now one team runs each shop. In the code, a shop is a service with one A P I and one database.",
                 "mark": ["shopB", "shopC"],
                 "notes": [["left", "shop B: one team", "sand"], ["right", "shop C: another team", "sand"]]},
                {"say": "A team can change its shop at any time, if its phone answers stay the same.",
                 "mark": ["phone"],
                 "notes": [["top", "the API: what a shop answers on the phone", "plain"]]},
                {"say": "But one payment debits a wallet in shop B and credits a café in shop C.",
                 "mark": ["shopB"], "set": {"phone": {"state": "ring"}},
                 "move": [[B_P, "msg", 0], [P_C, "msg", 900]]},
                {"say": "If the call drops between the two steps, no single transaction covers both tallies.",
                 "mark": ["shopC"], "set": {"phone": {"state": "down"}}, "links": {P_C: "dashed"},
                 "notes": [["top", "two databases: no single transaction", "danger"]]},
                {"say": "For twelve teams the split pays, and for three teams it mostly adds programs. Did you need more shops at all?",
                 "mark": ["phone"], "links": {P_C: "solid"}},
            ],
        },
        {   # chapter 6, part 6: COST; back to the first shop
            "part": 5,
            "title": "A cluster needs 16 workers to beat one cashier with a loop",
            "chips": ["Time one good single thread first", "100.0 ms on one thread; 16 workers to beat it",
                      "The cluster pays for each record"],
            "callout": ["next", "Rule", "Time one good program on one thread before you build a cluster."],
            "show": TOWN,
            "links": {A_T: "solid", B_T: "hide", P_A: "hide", P_B: "hide", B_P: "hide", P_C: "hide", A_N: "hide"},
            "set": {"tally": {"marks": 2}, "phone": {"state": "down"}},
            "beats": [
                {"say": "Back in the first shop, Anna adds up all the payments alone.",
                 "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"]},
                {"say": "One thread takes 100.0 ms. The cluster pays 1,000 ns for each payment in place of 100 ns.",
                 "voice": "One thread takes one hundred milliseconds. The cluster pays a thousand nanoseconds for each payment in place of a hundred.",
                 "mark": ["tally"], "dim": ["shopB", "shopC", "phone", "ben"],
                 "notes": [["top", "one thread: 100.0 ms", "mint"]]},
                {"say": "It needs 16 workers to beat the loop. Its best is 73.7 ms.",
                 "voice": "It needs sixteen workers to beat the loop. Its best is seventy-three point seven milliseconds.",
                 "mark": ["shopB", "shopC"], "dim": ["phone", "ben"],
                 "notes": [["top", "the cluster: 16 workers to beat the loop", "danger"]]},
                {"say": "A paper saw the same: Spark took 1,784 s on 128 cores. One thread took 15 s.",
                 "voice": "A paper saw the same: Spark took about eighteen hundred seconds on a hundred and twenty-eight cores. One thread took fifteen seconds.",
                 "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"]},
                {"say": "So the next evening, you time one cashier first. In your code, what does one good thread take?",
                 "mark": ["anna"], "dim": ["shopB", "shopC", "phone", "ben"],
                 "notes": [["top", "time one thread before a cluster", "mint"]]},
            ],
        },
    ],
}
