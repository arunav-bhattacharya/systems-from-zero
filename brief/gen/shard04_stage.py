"""The stage of lesson shard-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the cookbook of the lesson on indexes, now in 8 volumes on one table. A recipe goes into a volume by its
   number, and each volume has its own index at the back.
2. The people: Rosa, who runs the fraud check (the reader who looks up "lemon", one card), and Tom, the publisher
   (the payment code that writes each new recipe).
3. The stake: each card payment waits for Rosa's check, 2,000 times a second.
4. The search: where do the index entries of one card live, and how many volumes must Rosa open?
5. The first fix: the local index. Rosa opens all 8 indexes for card-242, also volume 2 with none of its dishes, and
   the slowest volume sets her time (63.0% wait at 100 volumes). Then the global index: one look, but Tom updates it
   late, and a check at 50 ms misses 7,694 of 10,000 payments.
6. The turn: choose the index for each query. For the check, Tom updates a tally card for each card in the same
   request (a velocity counter, sharded by card), and Rosa reads one card.
7. The return: Rosa checks card-242 again, with one look. In your code: which query opens every volume?

The picture is the analogy of the lesson (brief/retrofit/shard-04.md): the cookbook index of store-07, in 8 volumes
(local indexes), with one extra volume sorted by ingredient (the global index) that the publisher updates after each
new recipe. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The 8 volumes stand in a zigzag across the table, in
mirror pairs: v0 and v7, v1 and v6, v2 and v5, v3 and v4. The index volume stands in the front gap of the zigzag, on
the centre line. Rosa sits on the centre line in front; Tom (front left) and the stopwatch, later Rosa's tally (front
right), are a mirror pair. Rosa has one link, to the tally. No link goes to the index: a link from the front to the
index crosses the name of volume 2 or 5, so the index shows its read with a yellow row. The phone drawing puts the
volumes in two rows of four, with the index in front of them.
"""

RT = "rt"

LEMON = [1, 2, 0, 1, 3, 1, 0, 2]          # card-242 on shards [0,1,1,3,4,4,4,5,7,7]: 10 payments, 6 of 8 shards
COVERS = ["#c4564c", "#4f7fbf", "#c4564c", "#4f7fbf", "#4f7fbf", "#c4564c", "#4f7fbf", "#c4564c"]
WIDE = [[-9, -7], [-11, -1], [-5, -3], [-7, 3], [-3, 7], [3, 5], [1, 11], [7, 9]]
PHONE = [[-6, -3], [-12, 3], [-3, 0], [-9, 6], [-6, 9], [0, 3], [-3, 12], [3, 6]]
VOLS = ["v%d" % k for k in range(8)]


def vol(k, slips=0, hot=False, **kw):
    """The opts of volume k: its cover colour, the slips of the lemon dishes, and a ring when Rosa opens it."""
    o = {"mat": COVERS[k], "slips": LEMON[k] if slips else 0}
    if hot:
        o["highlight"] = True
    o.update(kw)
    return o


def all_vols(**kw):
    return {v: vol(k, **kw) for k, v in enumerate(VOLS)}


ROWS_OK = ["lemon", ">v0 v1", ">v3 v4"]
ROWS_LATE = ["lemon", ">v0 v1", ">v3"]

THINGS = {
    v: {"kind": "Cookbook", "at": WIDE[k], "phone": PHONE[k], "name": "Volume %d" % k,
        "tag": "over" if k in (1, 3, 4, 6) else None, "opts": vol(k)}
    for k, v in enumerate(VOLS)
}
for v in VOLS:
    if THINGS[v]["tag"] is None:
        del THINGS[v]["tag"]
THINGS.update({
    "index": {"kind": "IndexBook", "at": [-2, 2], "phone": [6, -6], "name": "Index volume",
              "opts": {"rows": ROWS_OK}},
    "rosa": {"kind": "ServiceDesk", "at": [11, -11], "phone": [16, -16], "name": "Rosa, fraud check",
             "opts": {"sign": "check", "skin": "medium", "hair": "#2b211c", "bun": True, "shirt": "purple"}},
    "tom": {"kind": "Person", "at": [-2, -14], "phone": [9, -17], "name": "Tom, publisher",
            "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                     "hair": "#a0703c"}},
    "watch": {"kind": "Stopwatch", "at": [14, 2], "phone": [17, -9], "name": "Rosa's wait", "opts": {"value": 0.06}},
    "tally": {"kind": "NoteCard", "at": [14, 2], "phone": [17, -9], "name": "Rosa's tally",
              "opts": {"title": "card-242", "rows": ["payments", "last min:", "10"]}},
})

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric table with eight cookbook volumes in a zigzag, red and blue. An open index volume stands in "
           "the front gap of the zigzag in some steps. Rosa sits at a desk in front, on the centre line. Tom, the "
           "publisher, stands at the front left, and a stopwatch, later a tally card, stands at the front right.",
    "legend": [["a look at the tally", "req"], ["the count that comes back", "back"]],
    "view": {"wide": [-350, -186, 700, 470], "phone": [-170, -214, 340, 622]},
    "slots": {
        "top": {"wide": [0, -164], "phone": [0, -192]},
        "left": {"wide": [-225, 262], "phone": [0, 362]},
        "right": {"wide": [225, 262], "phone": [0, 390]},
    },
    "things": THINGS,
    "links": {
        RT: ["rosa", "tally", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a local index asks every shard
            "part": 0,
            "title": "A local index opens all eight volumes",
            "chips": ["An index on each shard, for its rows", "card-242: on 6 of 8 shards, and 8 are asked",
                      "16,000 shard requests a second"],
            "show": VOLS + ["rosa", "tom"],
            "links": {RT: "hide"},
            "beats": [
                {"say": "Rosa runs the fraud check: how many payments did this card make in a minute?",
                 "mark": ["rosa"],
                 "notes": [["top", "a payment: a recipe; a shard: a volume", "sand"]]},
                {"say": "The cookbook is now 8 volumes, and a recipe goes into a volume by its number.",
                 "voice": "The cookbook is now eight volumes, and a recipe goes into a volume by its number.",
                 "mark": ["v3", "v4"]},
                {"say": "Tom writes each recipe and its index line in one volume, so that index is never behind.",
                 "mark": ["tom", "v5"], "set": {"v5": vol(5, slips=True)},
                 "notes": [["top", "local index: each shard indexes its rows", "plain"]]},
                {"say": "Rosa looks up lemon for card-242: 10 dishes in 6 of 8 volumes. She opens all 8, also volume 2.",
                 "voice": "Rosa looks up lemon for card two hundred forty-two: ten dishes in six of eight volumes. She opens all eight, also volume two.",
                 "mark": ["v2"], "set": all_vols(slips=True, hot=True),
                 "notes": [["top", "card-242: on 6 of 8 shards, 8 asked", "danger"]]},
                {"say": "At 2,000 checks a second, that is 16,000 reads. On 32 volumes, 64,000.",
                 "voice": "At two thousand checks a second, that is sixteen thousand reads. On thirty-two volumes, sixty-four thousand.",
                 "mark": ["rosa"], "set": all_vols(slips=True, hot=True),
                 "notes": [["left", "2,000 checks: 16,000 requests", "danger"],
                           ["right", "32 shards: 64,000", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the slowest shard sets the time
            "part": 1,
            "title": "The slowest volume sets the time",
            "chips": ["A scatter-gather waits for its slowest shard", "10 shards: 9.7% of queries wait",
                      "100 shards: the p50 is 50.0 ms"],
            "callout": ["tip", "Rule", "Ask fewer shards: put the partition key in the query."],
            "show": VOLS + ["rosa", "tom", "watch"],
            "set": all_vols(slips=True),
            "links": {RT: "hide"},
            "beats": [
                {"say": "A volume answers in 2 to 3 ms, but 1 time in 100 it takes 50 ms.",
                 "voice": "A volume answers in two to three milliseconds, but one time in one hundred it takes fifty.",
                 "mark": ["watch"],
                 "notes": [["top", "a model: made-up delays, a fixed seed", "sand"]]},
                {"say": "Rosa waits for her slowest volume. With 1 volume, the p99 was 3.0 ms.",
                 "voice": "Rosa waits for her slowest volume. With one volume, the p ninety-nine was three point zero milliseconds.",
                 "mark": ["rosa", "watch"]},
                {"say": "With 10 volumes, all are fast only 0.904 of the time. The demo counted 9.7% that wait.",
                 "voice": "With ten volumes, all are fast only zero point nine zero four of the time. The demo counted nine point seven percent that wait.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.3}},
                 "notes": [["top", "0.99^10 = 0.904: 9.6% wait, 9.7% counted", "plain"]]},
                {"say": "With 100 volumes, 63.0% wait, and even the p50 is 50.0 ms.",
                 "voice": "With one hundred volumes, sixty-three point zero percent wait, and even the p fifty is fifty point zero milliseconds.",
                 "mark": ["watch"], "set": dict(all_vols(slips=True, hot=True), watch={"value": 0.95}),
                 "notes": [["top", "100 shards: 63.0% wait, p50 50.0 ms", "danger"]]},
                {"say": "So open fewer volumes: name the partition key, or send a hedged request.",
                 "mark": ["rosa"], "set": {"watch": {"value": 0.06}},
                 "notes": [["top", "fewer shards asked: a shorter tail", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: a global index, one shard, maybe late
            "part": 2,
            "title": "A global index: one look, maybe late",
            "chips": ["Index shards, split by the indexed value", "card-242: 1 index shard and 6 row shards",
                      "At 50 ms, 7,694 of 10,000 checks miss"],
            "show": VOLS + ["rosa", "tom", "index"],
            "set": all_vols(slips=True),
            "links": {RT: "hide"},
            "beats": [
                {"say": "Tom adds one extra volume, sorted by ingredient. It lists each dish and its volume.",
                 "mark": ["tom", "index"], "add": ["index"],
                 "notes": [["top", "global index: split by the indexed value", "plain"]]},
                {"say": "Lemon is one look. For card-242: 1 index, then 6 volumes.",
                 "voice": "Lemon is one look. For card two hundred forty-two: one index, then six volumes.",
                 "mark": ["index"], "set": {"index": {"rows": ROWS_OK, "hot": 0}},
                 "notes": [["top", "1 index shard, then 6 row shards", "mint"]]},
                {"say": "Now each new recipe goes to 2 volumes: its own, and the index.",
                 "voice": "Now each new recipe goes to two volumes: its own, and the index.",
                 "mark": ["tom", "index"]},
                {"say": "Tom updates the index later. In the model, that is 30 to 120 ms, and 1 time in 50, 600 ms.",
                 "voice": "Tom updates the index later. In the model, that is thirty to one hundred twenty milliseconds, and one time in fifty, six hundred.",
                 "mark": ["index"], "set": {"index": {"rows": ROWS_LATE}},
                 "notes": [["top", "lag: 30 to 120 ms; 1 in 50: 600 ms", "sand"]]},
                {"say": "Rosa checks 50 ms after each payment and misses 7,694 of 10,000. At 1,000 ms, none.",
                 "voice": "Rosa checks fifty milliseconds after each payment and misses seven thousand six hundred ninety-four of ten thousand. At one thousand milliseconds, none.",
                 "mark": ["rosa", "index"], "set": {"index": {"rows": ROWS_LATE, "bad": 2}},
                 "notes": [["top", "check at 50 ms: 7,694 of 10,000 missed", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: choose an index for each query
            "part": 3,
            "title": "A tally card that each payment updates",
            "chips": ["A velocity counter, sharded by card", "64 shards: 47% wait; global: 76.9% missed",
                      "Drift: the payment saved, the counter not"],
            "callout": ["warn", "Rule", "Save the payment and its counter in one transaction, or rebuild it."],
            "show": VOLS + ["rosa", "tom", "index"],
            "set": all_vols(slips=True),
            "links": {RT: "hide"},
            "beats": [
                {"say": "Choose the index per query. An analyst screen runs a few times a minute, and both fit.",
                 "mark": ["index"],
                 "notes": [["top", "choose the index per query, not per table", "plain"]]},
                {"say": "Rosa's check runs 2,000 times a second. It must count the payment of 50 ms ago.",
                 "voice": "Rosa's check runs two thousand times a second. It must count the payment of fifty milliseconds ago.",
                 "mark": ["rosa"]},
                {"say": "On 64 volumes, 47% of local checks wait. The global index missed 76.9%.",
                 "voice": "On sixty-four volumes, forty-seven percent of local checks wait. The global index missed seventy-six point nine percent.",
                 "mark": ["index"], "set": dict(all_vols(slips=True, hot=True), index={"rows": ROWS_LATE, "bad": 2}),
                 "notes": [["left", "local, 64 shards: 47% wait", "danger"],
                           ["right", "global at 50 ms: 76.9% missed", "danger"]]},
                {"say": "So Tom updates a tally for each card in the same request. Rosa reads one card, never late.",
                 "mark": ["tally", "tom"], "add": ["tally"], "remove": ["index"],
                 "links": {RT: "solid"},
                 "move": [[RT, "req", 0], [RT, "back", 600, "back"]],
                 "notes": [["top", "a velocity counter, sharded by card", "mint"]]},
                {"say": "Rosa checks card-242 again: one look, 10 payments. Which query in your code opens every volume?",
                 "voice": "Rosa checks card two hundred forty-two again: one look, ten payments. Which query in your code opens every volume?",
                 "mark": ["rosa", "tally"], "remove": ["index"], "add": ["tally"],
                 "links": {RT: "solid"}, "move": [[RT, "req", 0], [RT, "back", 500, "back"]]},
            ],
        },
    ],
}
