"""The stage of lesson batch-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop at closing time, with four tills. You want the receipts of each merchant together, from
   1,000,000 payments, and later each receipt needs the name of its merchant from the price list.
2. The people: Mia and Ben, two cashiers at their tills (map tasks), and Leo, an accountant (a reduce task).
3. The stake: almost each receipt must move. Each night the receipts are written, sorted, carried and read again.
4. The search: one tray, from near: Mia writes her trays and the place where each starts, and Leo fetches his tray
   from each till by those offsets.
5. The first fix: more accountants. Each tray gets thinner, small trays are slow to fetch, and 2,000 accountants take
   16 times as long as 4.
6. The turn: start with many trays and let AQE merge the small ones; and for the price list, give each till a
   photocopy of the one-page list (a broadcast join), so no receipt moves. The limit: a list of 2 GB to 100
   executors is 200 GB of copies.
7. The return: the next night the count moves only partial sums. In your code: count the Exchange lines under each
   slow join.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): receipts sorted into labelled trays are
the picture of the lesson on GROUP BY for a group (here rows grouped by key), and the photocopied price list is the
picture of the lesson for a broadcast join. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The copier (back), Leo and the stopwatch (front) are on
the centre line. Mia and Ben are a mirror pair, each with a link from the copier (u = -12, v = 12) and a link to the
tray of the till (v = -4, u = 4). The two trays are a mirror pair, each with a link to Leo.
"""

CM, CB, MT, BT, TL, TR = "cm", "cb", "mt", "bt", "tl", "tr"

ALL = ["copier", "mia", "ben", "traym", "trayb", "leo", "watch"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor at closing time. A photocopier with the price list stands at the back. Mia and Ben, "
           "two cashiers at their tills, face each other as a mirror pair. In front of each till is a labelled tray for "
           "Leo, the accountant, who stands at the front with a stopwatch before him.",
    "legend": [["receipts into a tray", "write"], ["a tray that Leo fetches", "back"], ["a photocopy of the price list", "msg"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "copier": {"kind": "CopyMachine", "at": [-11, 11], "phone": [-7, 7], "name": "Copier, price list", "tag": "over",
                   "opts": {"sheets": 0}},
        "mia": {"kind": "Person", "at": [-11, -3], "phone": [-7, -1], "name": "Mia, till 1",
                "opts": {"role": "person", "face": "right", "hold": "none", "skin": "light", "hair": "#a0703c", "bun": True, "shirt": "orange"}},
        "ben": {"kind": "Person", "at": [3, 11], "phone": [1, 7], "name": "Ben, till 2",
                "opts": {"role": "person", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "orange"}},
        "traym": {"kind": "LabelTray", "at": [-5, -3], "phone": [-3, -1], "name": "Leo's tray",
                  "opts": {"total": "Leo", "receipts": 0}},
        "trayb": {"kind": "LabelTray", "at": [3, 5], "phone": [1, 3], "name": "Leo's tray",
                  "opts": {"total": "Leo", "receipts": 0}},
        "leo": {"kind": "Person", "at": [3, -3], "phone": [1, -1], "name": "Leo, accountant",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "watch": {"kind": "Stopwatch", "at": [10, -10], "phone": [5, -5], "name": "Time", "opts": {"value": .3}},
    },
    "links": {
        CM: ["copier", "mia", {"heads": "end"}],
        CB: ["copier", "ben", {"heads": "end"}],
        MT: ["mia", "traym", {"heads": "end"}],
        BT: ["ben", "trayb", {"heads": "end"}],
        TL: ["traym", "leo", {"heads": "end"}],
        TR: ["trayb", "leo", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: what a shuffle writes and fetches
            "part": 0,
            "title": "Leo fetches his tray by its offsets",
            "chips": ["`repartition(4, col(\"merchant_id\"))`", "Write a data file and an index, then fetch",
                      "Almost each row moves"],
            "show": ALL,
            "links": {CM: "hide", CB: "hide"},
            "beats": [
                {"say": "Closing time comes at your shop with four tills. You want the receipts of each merchant together: 1,000,000.",
                 "voice": "Closing time comes at your shop with four tills. You want the receipts of each merchant together: one million.",
                 "mark": ["mia", "ben"],
                 "notes": [["top", "1,000,000 payments, 4 partitions", "sand"]]},
                {"say": "Each till holds almost each merchant, so almost each receipt must move.",
                 "mark": ["mia"]},
                {"say": "Mia sorts her receipts into labelled trays, one for each accountant. She notes where each tray starts.",
                 "mark": ["traym"], "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 3}},
                 "move": [[MT, "write", 0], [BT, "write", 300]],
                 "notes": [["left", "one .data file, one .index of offsets", "plain"]]},
                {"say": "In the code, a till is a map task, a tray is a block, and Leo is a reduce task. Leo fetches his tray from each till.",
                 "mark": ["leo"],
                 "move": [[TL, "back", 0, "back"], [TR, "back", 300, "back"]],
                 "notes": [["top", "a tray is a block of the shuffle", "sand"]]},
                {"say": "The writes and the reads match, byte for byte. So why not call more accountants?",
                 "mark": ["leo"],
                 "notes": [["top", "13,680,787 bytes written and read", "plain"]]},
            ],
        },
        {   # chapter 2, part 1: small blocks, and two fixes
            "part": 1,
            "title": "More accountants make each tray thin",
            "chips": ["R reduce tasks: blocks of output / R", "15,000 accountants: trays of 10 KB",
                      "Small reads from a hard disk are slow"],
            "show": ALL,
            "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 3}},
            "links": {CM: "hide", CB: "hide"},
            "beats": [
                {"say": "Picture a big night: 150 GB of receipts from 1,000 tills.",
                 "voice": "Picture a big night: one hundred fifty gigabytes of receipts from one thousand tills.",
                 "mark": ["mia", "ben"],
                 "notes": [["top", "150 GB from 1,000 map tasks", "plain"]]},
                {"say": "With 150 accountants, each tray holds about 1,000 KB. With 15,000 accountants, it holds 10 KB.",
                 "voice": "With one hundred fifty accountants, each tray holds about one thousand kilobytes. With fifteen thousand accountants, it holds ten kilobytes.",
                 "mark": ["traym", "trayb"], "set": {"traym": {"receipts": 1}, "trayb": {"receipts": 1}},
                 "notes": [["left", "R = 150: 1,000 KB", "plain"], ["right", "R = 15,000: 10 KB", "danger"]]},
                {"say": "A hard disk moves its arm for each small tray. One shuffle service took four hours for those blocks.",
                 "mark": ["leo"], "set": {"watch": {"value": .95}},
                 "move": [[TL, "back", 0, "back"], [TR, "back", 300, "back"]],
                 "notes": [["top", "10 KB blocks: four hours", "danger"]]},
                {"say": "Magnet merges the trays of each accountant into one file. The same data took a little more than five minutes.",
                 "mark": ["traym", "trayb"], "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 3}, "watch": {"value": .1}},
                 "notes": [["top", "push-based shuffle: about five minutes", "mint"]]},
                {"say": "But Spark ships it off by default. So how does Mia pick a tray?",
                 "mark": ["mia"],
                 "notes": [["top", "spark.shuffle.push.enabled: false", "plain"]]},
            ],
        },
        {   # chapter 3, part 2: hash, range or round robin
            "part": 2,
            "title": "Mia picks each tray by a rule",
            "chips": ["`repartition`, `orderBy`, `coalesce`", "Hash, range or round robin",
                      "Hash sizes follow the keys: skew"],
            "show": ALL,
            "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 2}},
            "links": {CM: "hide", CB: "hide"},
            "beats": [
                {"say": "By merchant, Mia puts each merchant in one tray: a hash.",
                 "mark": ["traym"], "move": [[MT, "write", 0]],
                 "notes": [["left", "hash: 250,101 / 265,871 / 228,299 / 255,729", "plain"]]},
                {"say": "By amount, each tray gets one stretch of amounts. Spark samples first, so `orderBy` runs 2 jobs.",
                 "voice": "By amount, each tray gets one stretch of amounts. Spark samples first, so order by runs two jobs.",
                 "mark": ["trayb"], "move": [[BT, "write", 0]],
                 "notes": [["right", "range: partition 0 holds 100 to 67,180", "plain"]]},
                {"say": "Round robin deals the receipts like cards: exactly 250,000 in each tray. But a merchant can land in any tray.",
                 "voice": "Round robin deals the receipts like cards: exactly two hundred fifty thousand in each tray. But a merchant can land in any tray.",
                 "mark": ["traym", "trayb"], "set": {"traym": {"receipts": 2}, "trayb": {"receipts": 2}},
                 "notes": [["top", "round robin: 250,000 each", "plain"]]},
                {"say": "In the code, the rule is the partitioner, named in the `Exchange` line.",
                 "voice": "In the code, the rule is the partitioner, named in the exchange line.",
                 "mark": ["mia"],
                 "notes": [["top", "hashpartitioning(merchant_id, 4)", "sand"]]},
                {"say": "`coalesce(2)` moves no receipt: it stacks neighbour trays, 500,000 each. But how many trays must Mia use?",
                 "voice": "Coalesce to two moves no receipt: it stacks neighbour trays, five hundred thousand each. But how many trays must Mia use?",
                 "mark": ["mia"], "links": {TL: "hide", TR: "hide"},
                 "notes": [["top", "coalesce(2): no Exchange, 2 tasks", "mint"]]},
            ],
        },
        {   # chapter 4, part 3: how many shuffle partitions
            "part": 3,
            "title": "2,000 trays take 16 times as long as 4",
            "chips": ["`spark.sql.shuffle.partitions`", "4: 53 to 67 ms; 2,000: 673 to 839 ms",
                      "Too few partitions spill or fail on big data"],
            "callout": ["insight", "Rule", "Start with enough partitions, and let AQE merge the small ones."],
            "show": ALL,
            "set": {"traym": {"receipts": 1}, "trayb": {"receipts": 1}},
            "links": {CM: "hide", CB: "hide"},
            "beats": [
                {"say": "Mia first sums her receipts for each merchant, so only 2,000 partial sums move.",
                 "voice": "Mia first sums her receipts for each merchant, so only two thousand partial sums move.",
                 "mark": ["mia"], "move": [[MT, "write", 0], [BT, "write", 300]],
                 "notes": [["top", "500 merchants from each of 4 tills", "plain"]]},
                {"say": "With 4 accountants, the count takes 53 to 67 ms. With 2,000, it takes 673 to 839 ms.",
                 "voice": "With four accountants, the count takes fifty-three to sixty-seven milliseconds. With two thousand, it takes six hundred seventy-three to eight hundred thirty-nine milliseconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .9}},
                 "notes": [["top", "2,000 partitions: 673 to 839 ms", "danger"]]},
                {"say": "Each accountant costs a start and a fetch from each till.",
                 "mark": ["leo"], "move": [[TL, "back", 0, "back"], [TR, "back", 200, "back"]]},
                {"say": "Too few trays fail: 500 GB in 200 trays is 2.5 GB each.",
                 "voice": "Too few trays fail: five hundred gigabytes in two hundred trays is two point five gigabytes each.",
                 "mark": ["traym", "trayb"], "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 3}},
                 "notes": [["top", "500 GB in 200 partitions: 2.5 GB each", "danger"]]},
                {"say": "So start with many trays, and let AQE merge them: 49 to 53 ms. But each receipt still needs a merchant name.",
                 "voice": "So start with many trays, and let A Q E merge them: forty-nine to fifty-three milliseconds. But each receipt still needs a merchant name.",
                 "mark": ["watch"], "set": {"watch": {"value": .1}},
                 "notes": [["top", "AQE on: 49 to 53 ms, 1 reduce task", "mint"]]},
            ],
        },
        {   # chapter 5, part 4: move both sides, or copy the small one; back to the first scene
            "part": 4,
            "title": "A photocopy moves 500 rows, no payment",
            "chips": ["`payments.join(broadcast(merchants), ...)`", "Sort-merge moves both sides; broadcast moves the copy",
                      "A big broadcast fills each executor"],
            "show": ALL,
            "set": {"traym": {"receipts": 0}, "trayb": {"receipts": 0}},
            "beats": [
                {"say": "Each receipt needs its merchant name from the price list. One way sorts the list into trays.",
                 "mark": ["copier"], "links": {CM: "hide", CB: "hide"}},
                {"say": "Then each receipt moves again: 1,001,000 records, in 167 to 233 ms.",
                 "voice": "Then each receipt moves again: one million one thousand records, in one hundred sixty-seven to two hundred thirty-three milliseconds.",
                 "mark": ["traym", "trayb"], "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 3}, "watch": {"value": .8}},
                 "move": [[MT, "write", 0], [BT, "write", 300], [TL, "back", 900, "back"], [TR, "back", 1200, "back"]],
                 "notes": [["top", "sort-merge: 1,001,000 records move", "danger"]]},
                {"say": "The other way gives each till a photocopy of the one-page list: a broadcast join.",
                 "mark": ["copier"], "set": {"traym": {"receipts": 0}, "trayb": {"receipts": 0}, "copier": {"sheets": 3}, "watch": {"value": .2}},
                 "links": {CM: "solid", CB: "solid"},
                 "move": [[CM, "msg", 0], [CB, "msg", 300]],
                 "notes": [["top", "broadcast: 59 to 62 ms, no payment moves", "mint"]]},
                {"say": "When Spark misjudges a small list, call `broadcast()` yourself. But 2 GB to 100 executors is 200 GB of copies.",
                 "voice": "When Spark misjudges a small list, call broadcast yourself. But two gigabytes to one hundred executors is two hundred gigabytes of copies.",
                 "mark": ["copier"],
                 "notes": [["top", "keep a broadcast to tens of megabytes", "danger"]]},
                {"say": "Next night, the receipts stay put. In your code, count the `Exchange` lines of each slow join.",
                 "voice": "Next night, the receipts stay put. In your code, count the exchange lines of each slow join.",
                 "mark": ["mia", "ben"],
                 "notes": [["top", "count the Exchange lines of each join", "mint"]]},
            ],
        },
    ],
}
