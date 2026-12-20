"""The stage of lesson msg-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee shop notebook of the lesson on one leader, copied at two branches, with the till in front.
2. The people: Anna, the head clerk, writes each sale and numbers it (the leader, broker 2). Ben and Nina keep the
   copies at the two branches (the followers, brokers 1 and 3).
3. The stake: a sale that the till confirms must never be lost, also when a clerk falls ill.
4. The search: when does a line count, and who may lead when Anna falls ill?
5. The first fix that fails: count a line when Anna has it (acks=1); and a cluster with no floor takes a sale on the
   word of the head clerk alone.
6. The turn: a line counts when each branch on the list has it (the high watermark); the managers vote by majority
   (KRaft) and pick only a branch on the list; the floor min.insync.replicas=2 makes the till fail loudly; a branch
   silent for 9 seconds leaves the list.
7. The return: back at the cafe, Anna writes, Ben copies, and the mark moves again. In your cluster: is the floor 2,
   and does each topic have 3 copies?

The picture is the analogy of the lesson (brief/retrofit/msg-04.md and the key "analogy"): the cafe notebook copied
at branches, from repl-01. Anna is the head clerk; Ben and Nina are branch desks, each with its copy. The red rule on
Anna's notebook is the high watermark, and lines in pencil are not committed yet. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna, her notebook and the till are on the centre line.
Ben (link from the notebook along u = -4) and Nina (link along v = 4) are a mirror pair, and so are their copies.
"""

PB, PN, TP = "pb", "pn", "tp"   # the notebook to Ben, the notebook to Nina, the till to the notebook

ANNA = {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"sign": "1", "skin": "deep", "hair": "#1f1a17", "glasses": True}
NINA = {"sign": "3", "skin": "medium", "hair": "#2b211c", "bun": True}


def page(n, stop, pencil=0, new=None):
    """Anna's notebook: n lines, the last `pencil` of them not committed yet, a red rule at the high watermark."""
    out = []
    for i in range(n):
        k = "pencil" if i >= n - pencil else "ink"
        if new is not None and i >= new:
            k = "new" if k == "ink" else k
        out.append({"t": "sale", "k": k})
    return {"lines": out, "stop": stop}


def copy(rows):
    return {"rows": rows, "fresh": False}


def desk(base, **kw):
    d = dict(base)
    d.update(kw)
    return d


ALL = ["page", "anna", "ben", "nina", "lb", "ln", "till"]
AT5 = {"page": page(5, 5), "lb": copy(5), "ln": copy(5)}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop floor. Anna's open notebook stands upright in the middle, with Anna behind it. "
           "Two branch desks face it as a mirror pair, Ben on the left and Nina on the right. A copy of the notebook "
           "lies next to each desk. A till stands in front in the middle.",
    "legend": [["a sale from the till", "write"], ["a line that a branch copies", "msg"],
               ["the answer to the till", "back"], ["an error", "kill"]],
    "view": {"wide": [-350, -214, 700, 420], "phone": [-170, -250, 340, 524]},
    "slots": {
        "top": {"wide": [0, -198], "phone": [0, -234]},
        "left": {"wide": [-226, 180], "phone": [0, 228]},
        "right": {"wide": [226, 180], "phone": [0, 258]},
    },
    "things": {
        "anna": {"kind": "Person", "at": [-9, 9], "phone": [-10, 10], "name": "Anna, broker 2", "tag": "over", "opts": ANNA},
        "page": {"kind": "LogPage", "at": [-4, 4], "phone": [-6, 6], "opts": page(5, 5)},
        "ben": {"kind": "ServiceDesk", "at": [-4, -13], "phone": [1, -8], "name": "Ben, broker 1", "opts": BEN},
        "nina": {"kind": "ServiceDesk", "at": [13, 4], "phone": [8, -1], "name": "Nina, broker 3", "opts": NINA},
        "lb": {"kind": "Ledger", "at": [-8, -13], "phone": [-2, -8], "opts": copy(5)},
        "ln": {"kind": "Ledger", "at": [13, 8], "phone": [8, 2], "opts": copy(5)},
        "till": {"kind": "Till", "at": [8, -8], "phone": [6, -6], "name": "Till (producer)"},
    },
    "links": {
        PB: ["page", "ben", {"heads": "end"}],
        PN: ["page", "nina", {"heads": "end"}],
        TP: ["till", "page", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: three copies, one leader
            "part": 0,
            "title": "Three copies, one head clerk",
            "chips": ["Replication factor 3 on `NewTopic`", "Broker 2 leads partition 0",
                      "The default is 1 copy only"],
            "show": ALL,
            "set": AT5,
            "beats": [
                {"say": "Your cafe notebook now has a copy at two branches. Ben keeps one copy, and Nina keeps the other.",
                 "mark": ["ben", "nina"], "set": AT5,
                 "notes": [["top", "3 replicas of one partition", "sand"]]},
                {"say": "Only Anna, the head clerk, writes and numbers the lines. In Kafka, she is the leader, and the branches are followers.",
                 "mark": ["anna"], "set": AT5, "move": [[TP, "write", 0]],
                 "notes": [["top", "producers write to the leader only", "plain"]]},
                {"say": "Each branch copies her lines in order. The end of each copy is its log end offset.",
                 "mark": ["ben", "nina"], "set": AT5, "move": [[PB, "msg", 0], [PN, "msg", 200]],
                 "notes": [["top", "LEO: the next free line of a copy", "sand"]]},
                {"say": "Each broker leads one partition and follows two. Broker 2 leads partition 0.",
                 "voice": "Each broker leads one partition and follows two. Broker two leads partition zero.",
                 "mark": ["anna"], "set": AT5,
                 "notes": [["top", "broker 3 leads 1, and broker 1 leads 2", "plain"]]},
                {"say": "The broker default is 1 copy, so you ask for 3. When does a line count?",
                 "voice": "The broker default is one copy, so you ask for three. When does a line count?",
                 "mark": ["page"], "set": AT5,
                 "notes": [["top", "default.replication.factor: 1", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the high watermark marks committed
            "part": 1,
            "title": "A line counts when each branch has it",
            "chips": ["`acks=all`, the default", "LEOs 8, 8 and 5: the HW is 5",
                      "A line above the HW can still go"],
            "callout": ["insight", "Rule", "The HW is the smallest LEO in the ISR, not the end of the leader."],
            "show": ALL,
            "beats": [
                {"say": "All three copies end at line 5. Anna writes lines 5, 6 and 7, so her end is now 8.",
                 "voice": "All three copies end at line five. Anna writes lines five, six and seven, so her end is now eight.",
                 "mark": ["page"], "set": {"page": page(8, 5, pencil=3), "lb": copy(5), "ln": copy(5)},
                 "move": [[TP, "write", 0]]},
                {"say": "Ben copies the three lines and is at 8. Nina is slow and is still at 5.",
                 "voice": "Ben copies the three lines and is at eight. Nina is slow and is still at five.",
                 "mark": ["ben", "nina"], "set": {"page": page(8, 5, pencil=3), "lb": copy(8), "ln": copy(5)},
                 "move": [[PB, "msg", 0]],
                 "notes": [["left", "Ben: LEO 8", "plain"], ["right", "Nina: LEO 5", "danger"]]},
                {"say": "A line counts when each branch on the list has it. That red rule is the high watermark.",
                 "mark": ["page"], "set": {"page": page(8, 5, pencil=3), "lb": copy(8), "ln": copy(5)},
                 "notes": [["top", "HW: the smallest LEO in the ISR", "mint"]]},
                {"say": "Nina copies the lines, and the mark moves from 5 to 8. Lines in pencil are now in ink.",
                 "voice": "Nina copies the lines, and the mark moves from five to eight. Lines in pencil are now in ink.",
                 "mark": ["page"], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
                 "move": [[PN, "msg", 0]],
                 "notes": [["top", "HW: 8", "mint"], ["right", "Nina: LEO 8", "mint"]]},
                {"say": "Now the till gets its answer: `acks=all`. Who leads when Anna falls ill?",
                 "voice": "Now the till gets its answer: acks equals all. Who leads when Anna falls ill?",
                 "mark": ["till"], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
                 "move": [[TP, "back", 0, "back"]],
                 "notes": [["top", "acks=1: Anna answers alone", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: controllers pick the leader with KRaft
            "part": 2,
            "title": "The managers vote for a new head clerk",
            "chips": ["`__cluster_metadata`, a Raft log", "Epoch 1, then epoch 3 after a stop",
                      "Two leaders at once: split brain"],
            "show": ALL,
            "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
            "beats": [
                {"say": "Anna falls ill. The shop needs one new head clerk, and only one.",
                 "mark": ["anna"], "dim": ["anna"],
                 "notes": [["top", "two head clerks: split brain", "danger"]]},
                {"say": "In KRaft, the managers log each decision in `__cluster_metadata`. They agree by majority, as in Raft.",
                 "voice": "In K Raft, the managers log each decision in the cluster metadata topic. They agree by majority, as in Raft.",
                 "mark": ["ben", "nina"], "dim": ["anna"],
                 "notes": [["top", "LogEndOffset 120, Lag 0", "plain"]]},
                {"say": "First, node 2 leads with epoch 1. When node 2 stops, node 3 leads with epoch 3.",
                 "voice": "First, node two leads with epoch one. When node two stops, node three leads with epoch three.",
                 "mark": ["nina"], "dim": ["anna"],
                 "notes": [["top", "LeaderId 2, epoch 1, then node 3", "sand"]]},
                {"say": "In the runs, the new leader came in 1.4 to 2.9 seconds.",
                 "voice": "In the runs, the new leader came in one point four to two point nine seconds.",
                 "mark": ["nina"], "dim": ["anna"],
                 "notes": [["right", "1.4 to 2.9 s", "plain"]]},
                {"say": "Only a branch on the list can lead, so no committed line is lost. But what if too few branches are left?",
                 "mark": ["ben", "nina"], "dim": ["anna"],
                 "notes": [["top", "unclean.leader.election.enable: false", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: acks=all needs a floor
            "part": 3,
            "title": "Below the floor, the till gets an error",
            "chips": ["`min.insync.replicas=2` on the topic", "Floor 3 with 2 alive: NOT_ENOUGH_REPLICAS",
                      "`acks=1` writes with no copy"],
            "callout": ["warn", "Rule", "With acks=all, also set min.insync.replicas=2, or one copy counts as enough."],
            "show": ALL,
            "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
            "beats": [
                {"say": "The floor is the smallest list that takes a sale. Set it to 2; the default is 1.",
                 "voice": "The floor is the smallest list that takes a sale. Set it to two; the default is one.",
                 "mark": ["page"],
                 "notes": [["top", "min.insync.replicas=2", "sand"]]},
                {"say": "The demo writes `acct-17` to partition 2, offset 0. Node 3 stops, and the list is 1 and 2.",
                 "voice": "The demo writes account seventeen to partition two, offset zero. Node three stops, and the list is one and two.",
                 "mark": ["nina"], "set": {"nina": desk(NINA, bad=True)}, "move": [[TP, "write", 0]],
                 "notes": [["top", "ISR 1,2: the next write gets offset 1", "plain"]]},
                {"say": "Raise the floor to 3. The till tries 13 times in 10 seconds and gets `NOT_ENOUGH_REPLICAS`.",
                 "voice": "Raise the floor to three. The till tries thirteen times in ten seconds and gets: not enough replicas.",
                 "mark": ["till"], "set": {"nina": desk(NINA, bad=True)}, "move": [[TP, "kill", 0, "back"]],
                 "notes": [["top", "then a TimeoutException", "danger"]]},
                {"say": "With `acks=1`, Anna answers alone, at offset 2.",
                 "voice": "With acks equals one, Anna answers alone, at offset two.",
                 "mark": ["anna"], "set": {"nina": desk(NINA, bad=True)},
                 "move": [[TP, "write", 0], [TP, "back", 400, "back"]],
                 "notes": [["top", "no copy at all: it can be lost", "danger"]]},
                {"say": "With no floor, a sale counts on the word of Anna alone. How does Anna know that a branch is gone?",
                 "mark": ["nina"], "set": {"nina": desk(NINA, bad=True)}},
            ],
        },
        {   # chapter 5, part 5: a dead follower holds the HW; back to the first scene
            "part": 4,
            "title": "A silent branch holds the mark 9 seconds",
            "chips": ["`broker.session.timeout.ms` 9000", "Offset 14 until 10 s, then 17",
                      "The HW waits for a dead follower"],
            "show": ALL,
            "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
            "beats": [
                {"say": "Each branch phones the managers every 2 seconds. After 9 seconds of silence, the branch leaves the list.",
                 "voice": "Each branch phones the managers every two seconds. After nine seconds of silence, the branch leaves the list.",
                 "mark": ["ben", "nina"],
                 "notes": [["top", "heartbeat 2000 ms, session 9000 ms", "sand"]]},
                {"say": "The test kills node 3. From 3 to 10 seconds, the latest offset stays at 14.",
                 "voice": "The test kills node three. From three to ten seconds, the latest offset stays at fourteen.",
                 "mark": ["page"], "set": {"nina": desk(NINA, bad=True), "page": page(8, 5, pencil=3)},
                 "move": [[TP, "write", 0]],
                 "notes": [["top", "ISR 1,2,3: the HW waits", "danger"]]},
                {"say": "At 11 seconds, Nina is off the list, and the offset jumps to 17.",
                 "voice": "At eleven seconds, Nina is off the list, and the offset jumps to seventeen.",
                 "mark": ["page"], "set": {"nina": desk(NINA, bad=True), "page": page(8, 8)},
                 "notes": [["top", "ISR 1,2: the HW moves again", "mint"]]},
                {"say": "In three runs, the change came between 9 and 12 seconds. A slow branch gets 30000 ms.",
                 "voice": "In three runs, the change came between nine and twelve seconds. A slow branch gets thirty thousand milliseconds.",
                 "mark": ["nina"], "set": {"nina": desk(NINA, bad=True), "page": page(8, 8)},
                 "notes": [["top", "replica.lag.time.max.ms 30000", "plain"]]},
                {"say": "Back at the cafe, Anna writes, Ben copies, and the mark moves. In your cluster, is the floor 2, with 3 copies?",
                 "voice": "Back at the cafe, Anna writes, Ben copies, and the mark moves. In your cluster, is the floor two, with three copies?",
                 "mark": ["ben"], "set": {"nina": desk(NINA, bad=True), "page": page(8, 8)},
                 "move": [[TP, "write", 0], [PB, "msg", 300]],
                 "notes": [["top", "min.insync.replicas=2, RF 3", "mint"]]},
            ],
        },
    ],
}
