#!/usr/bin/env python3
"""The story video of batch-07, "The shuffle, partitioning and joins": writes content/story/batch-07.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch07_stage.py): the same shop, the same
people and the same objects, and it plays alone.

The plan:
- The place: your shop at closing time, with four tills. Each receipt is one payment, 1,000,000 in all, and the receipts of each merchant must come together; later each receipt needs the merchant name from the one-page price list.
- The people: Mia and Ben, two cashiers at their tills (map tasks), and Leo, the accountant (a reduce task). The labelled trays are the blocks of the shuffle, the photocopier with the price list is the broadcast.
- The stake: almost each receipt must move, and each night the receipts are written, sorted, carried and read again. The move costs more than all the other work of the job.
- Steps 1 to 5 (part 1): why Mia writes first (Leo is not there yet, and a dead Leo needs the receipts again); hash mod 4, one data file and one index of offsets; a sequence diagram of write, wait and fetch by offsets; the real files of ShuffleFilesDemo (3.4 MB, 40 bytes, 911,018 bytes, 13,680,787 bytes); the cost of M times R blocks, and why a failed reduce task only fetches again.
- Steps 6 to 8 (part 2): more accountants make thin trays (150 GB from 1,000 map tasks, blocks of 1,000, 100 and 10 KB, four hours on a hard disk, numbers of the Magnet paper); push-based shuffle in a sequence diagram (a little more than five minutes, nearly 30% faster, off by default, YARN only); a shuffle service keeps the files, Kubernetes lists it as future work, Celeborn.
- Steps 9 to 11 (part 3): the partitioner: hash (250,101 to 265,871 rows, skew), range (a sample job, 2 jobs, 100 to 67,180), round robin (250,000 each), coalesce(2) with no Exchange and the coalesce(1) trap; Layout of the lab.
- Steps 12 to 14 (part 4): partial sums move 2,000 rows; the first fix that fails: 2,000 accountants take 673 to 839 ms against 53 to 67 ms for 4; why (a start and 8,000 fetches, 20,633 against 116,064 bytes); too few partitions on 500 GB; the turn: start high and let AQE merge (49 to 53 ms, 1 reduce task, 64 MiB target).
- Steps 15 to 17 (part 5): the sort-merge join moves both sides (1,001,000 records, 167 to 233 ms); the photocopy: a broadcast hash join (2,000 records, 59 to 62 ms; shuffled hash 120 to 137 ms); a misjudged size after a filter, the 10 MB threshold, broadcast() in Joins.enrich, the limit of 2 GB to 100 executors.
- Step 18: how to do it: the lab command, 8 failed tests, the three files, 8 passed tests, JoinDemo. Step 19: the return.
- The first fix that fails: more accountants. Each tray gets thinner, each accountant costs a start and a fetch from each till, and 2,000 accountants take 16 times as long as 4.
- The turn: start with many trays and let AQE merge the small ones; for the price list, give each till a photocopy (a broadcast join), so no receipt moves.
- The real thing: the output of ShuffleFilesDemo, PartitioningDemo, ShufflePartitionsDemo and JoinDemo, the solutions Layout.kt and Joins.kt, and the test results of the lab, in code panels.
- The cost or the limit: each shuffle writes, compresses, reads and sends each row; push-based shuffle needs YARN and a shuffle service; hash sizes follow the keys (skew); a broadcast of 2 GB to 100 executors is 200 GB of copies.
- The return: the next night only partial sums move, and each till has a photocopy. In your code, look for an Exchange under the big table of each slow join, and for 200 small files in each folder.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch07_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/batch-07"
LESSON = json.loads((ROOT / "content/lessons/batch-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "layout": (LAB / "solution/kotlin/sfz/batch/l07/Layout.kt").read_text(),
    "joins": (LAB / "solution/kotlin/sfz/batch/l07/Joins.kt").read_text(),
    "meter": (LAB / "solution/kotlin/sfz/batch/l07/ShuffleMeter.kt").read_text(),
    "files": (LAB / "demo/kotlin/sfz/batch/l07/demo/ShuffleFilesDemo.kt").read_text(),
    "joindemo": (LAB / "demo/kotlin/sfz/batch/l07/demo/JoinDemo.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) + "\n"
                       + (s.get("figure") or {}).get("title", "") for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "lab": LESSON["lab"]["run"] + "\n" + "\n".join(LESSON["lab"]["files"]),
    "tries": "\n".join((s.get("try", {}).get("code") or {}).get("run", "") for s in LESSON["sections"]),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem.replace(".", "_")] = f.read_text()
for f in (RUN / "sol-xml").glob("*.xml"):
    SRC["run_solxml"] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


CM, CB, MT, BT, TL, TR = "cm", "cb", "mt", "bt", "tl", "tr"
ALL = ["copier", "mia", "ben", "traym", "trayb", "leo", "watch"]
NOCOPY = {CM: "hide", CB: "hide"}
FULL = {"traym": {"receipts": 3}, "trayb": {"receipts": 3}}
EMPTY = {"traym": {"receipts": 0}, "trayb": {"receipts": 0}}
THIN = {"traym": {"receipts": 1}, "trayb": {"receipts": 1}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_WRITE = seq(["Mia: map 0", "Ben: map 1", "Leo: reduce 1", "Local disks"], [
    {"from": "Mia: map 0", "to": "Local disks", "label": ".data: 4 blocks"},
    {"from": "Mia: map 0", "to": "Local disks", "label": ".index: offsets"},
    {"from": "Ben: map 1", "to": "Local disks", "label": ".data, .index"},
    {"from": "Leo: reduce 1", "to": "Leo: reduce 1", "label": "wait: maps done"},
    {"from": "Leo: reduce 1", "to": "Local disks", "label": "fetch 856322..1767340"},
    {"from": "Local disks", "to": "Leo: reduce 1", "label": "911,018 bytes", "kind": "reply"},
    {"from": "Leo: reduce 1", "to": "Local disks", "label": "fetch block of map 1"},
], label="A shuffle: each map task writes a data file and an index, then the reduce task fetches its block by offsets")

SEQ_PUSH = seq(["Mia: map 0", "Ben: map 1", "Shuffle service", "Leo: reduce 1"], [
    {"from": "Mia: map 0", "to": "Shuffle service", "label": "push block for Leo", "kind": "async"},
    {"from": "Ben: map 1", "to": "Shuffle service", "label": "push block for Leo", "kind": "async"},
    {"from": "Shuffle service", "to": "Shuffle service", "label": "append to Leo's file"},
    {"from": "Leo: reduce 1", "to": "Shuffle service", "label": "read one large file"},
    {"from": "Shuffle service", "to": "Leo: reduce 1", "label": "few large reads", "kind": "reply"},
], label="Push-based shuffle: map tasks push blocks, the service appends the blocks of one reduce task into one file")

STORY = {
    "slug": "batch-07", "lesson": "batch-07", "section": 0,
    "title": "Trays, offsets and a photocopy: the shuffle and joins",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: what a shuffle writes and fetches
        {"part": 0, "title": "Leo needs one tray from each till",
         "chips": ["`repartition(4, col(\"merchant_id\"))`", "1,000,000 payments, 4 partitions", "Almost each receipt moves"],
         "show": ALL, "set": EMPTY, "links": NOCOPY,
         "beats": [
             {"say": "It is the end of the day at your shop with four tills. Mia and Ben are two of the cashiers.",
              "mark": ["mia", "ben"], "notes": [["top", "a shop with 4 tills", "sand"]]},
             {"say": "Leo, the accountant, wants the receipts of each merchant together: 1,000,000 receipts in all.",
              "voice": "Leo, the accountant, wants the receipts of each merchant together: one million receipts in all.",
              "mark": ["leo"], "notes": [["top", "1,000,000 receipts", "sand"]]},
             {"say": "Each till holds receipts of almost each merchant. So almost each receipt must move.",
              "mark": ["mia"]},
             {"say": "In the code, a receipt is a payment row, and a till is one partition of a DataFrame.",
              "mark": ["mia", "ben"], "notes": [["top", "a till is a partition", "sand"]]},
             {"say": "Each night, the receipts are written, sorted, carried and read again. How does a receipt get to Leo?",
              "mark": ["leo"], "notes": [["top", "the move costs the most", "danger"]]},
         ]},
        {"part": 0, "title": "Mia writes first, and Leo fetches later",
         "chips": ["Hash of the key mod 4", "One data file, one index file", "Leo waits for each till"],
         "show": ALL, "set": EMPTY, "links": NOCOPY,
         "code": {"title": "ShuffleFilesDemo.kt", "lines": cut("files",
             "val byMerchant = payments(spark)",
             "  .repartition(4, col(\"merchant_id\"))",
             "log.run { byMerchant.foreachPartition {",
             "  rows: Iterator<Row> -> rows.forEach...")},
         "beats": [
             {"say": "Why not hand each receipt straight to Leo? Leo works in the next stage, so he is not there yet.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "And if Leo faints with a pile of receipts, each cashier must send them again. So Mia writes first.",
              "mark": ["mia"]},
             {"say": "Mia sorts her receipts into one tray for each accountant. A hash of the merchant, mod four, picks the tray.",
              "mark": ["traym"], "set": FULL, "move": [[MT, "write", 0], [BT, "write", 300]],
              "notes": [["left", "hash(merchant_id) mod 4", "plain"]]},
             {"say": "She writes the trays end to end in one data file. A small index file notes where each tray starts.",
              "mark": ["traym"], "notes": [["left", "one .data, one .index", "plain"]]},
             {"say": "In the code, a till is a map task, a tray is a block, and Leo is a reduce task.",
              "mark": ["leo"], "move": [[TL, "back", 0, "back"], [TR, "back", 300, "back"]], "line": [2, 3],
              "notes": [["top", "a tray is a block", "sand"]]},
         ]},
        {"part": 0, "title": "No fetch starts before each map task ends",
         "chips": ["Write, wait, fetch", "Leo reads by offsets", "One slow till delays Leo"],
         "flat": {"svg": SEQ_WRITE},
         "beats": [
             {"say": "Here is the order, from top to bottom. Mia writes her data file with four blocks, then the index of offsets.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben does the same on his own disk.",
              "n": 3, "hi": ["m2"]},
             {"say": "Leo waits until each map task is done.",
              "n": 4, "hi": ["m3"]},
             {"say": "Then he reads the index of Mia, and fetches only the bytes of his own block.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "He does the same at each till. So one reduce task makes one fetch from each map task.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 0, "title": "The offsets show each block, byte for byte",
         "chips": ["`ShuffleFilesDemo`", "4 data files, 4 index files", "Each byte written is read again"],
         "show": ALL, "set": FULL, "links": NOCOPY,
         "code": {"title": "Output of ShuffleFilesDemo", "lines": cut("box0 run_ShuffleFilesDemo_1",
             "stage 0: 4 tasks, shuffle write 1,000,000",
             "  records / 13,680,787 bytes",
             "stage 1: 4 tasks, shuffle write 0 records",
             "  ...shuffle read 13,680,787 bytes",
             "  shuffle_0_0_0.data        3,421,874 bytes",
             "  shuffle_0_0_0.index              40 bytes",
             "shuffle_0_0_0.index: offsets",
             "  [0, 856322, 1767340, 2547897, 3421874]")},
         "beats": [
             {"say": "Here is the real thing on the test Mac. The four map tasks left four data files of about 3.4 MB.",
              "voice": "Here is the real thing on the test Mac. The four map tasks left four data files of about three point four megabytes.",
              "mark": ["traym"], "line": [4]},
             {"say": "They also left four index files of 40 bytes: five numbers of 8 bytes each.",
              "voice": "They also left four index files of forty bytes: five numbers of eight bytes each.",
              "mark": ["traym"], "line": [5, 6, 7]},
             {"say": "Make a guess: how many bytes does reduce task 1 fetch from map task 0?",
              "voice": "Make a guess: how many bytes does reduce task one fetch from map task zero?",
              "mark": ["leo"], "line": [7]},
             {"say": "It starts at byte 856,322. It stops at byte 1,767,340.",
              "voice": "It starts at byte eight hundred fifty-six thousand three hundred twenty-two. It stops at byte one million seven hundred sixty-seven thousand three hundred forty.",
              "mark": ["leo"], "line": [7], "move": [[TL, "back", 0, "back"]]},
             {"say": "That is 911,018 bytes, from one file of one map task.",
              "voice": "That is nine hundred eleven thousand eighteen bytes, from one file of one map task.",
              "mark": ["leo"], "line": [7], "notes": [["right", "reduce 1: 911,018 bytes", "plain"]]},
             {"say": "Stage 0 wrote 13,680,787 bytes. Stage 1 read the same 13,680,787 bytes.",
              "voice": "Stage zero wrote thirteen million six hundred eighty thousand seven hundred eighty-seven bytes. Stage one read the same number of bytes.",
              "mark": ["leo"], "line": [0, 1, 3], "notes": [["top", "13,680,787 bytes out and in", "plain"]]},
         ]},
        {"part": 0, "title": "Each receipt costs a write, a read, a send",
         "chips": ["M map tasks, R reduce tasks", "M times R blocks to fetch", "Disk, serialization, network"],
         "show": ALL, "set": FULL, "links": NOCOPY,
         "beats": [
             {"say": "Count the cost. With M tills and R accountants, Spark writes M data files, and the accountants fetch M times R trays.",
              "voice": "Count the cost. With M tills and R accountants, Spark writes M data files, and the accountants fetch M times R trays.",
              "mark": ["traym", "trayb"], "notes": [["top", "M times R blocks", "plain"]]},
             {"say": "Each receipt is turned into bytes, compressed, written, read back, sent, and turned back into a row.",
              "mark": ["mia"], "move": [[MT, "write", 0], [TL, "back", 900, "back"]]},
             {"say": "The Spark guide names the three costs of a shuffle: disk input and output, serialization, and the network.",
              "mark": ["traym"], "notes": [["top", "disk, serialization, network", "danger"]]},
             {"say": "The files stay on disk until Spark cleans up. So if Leo fails, he fetches again, and no till works again.",
              "mark": ["leo"], "notes": [["right", "a failed reduce fetches again", "mint"]]},
             {"say": "Then why not call more accountants, so that each one has less to read?",
              "mark": ["leo"]},
         ]},
        # ================= part 2: small blocks, and two fixes
        {"part": 1, "title": "More accountants make each tray thin",
         "chips": ["A block is map output divided by R", "R = 15,000: blocks of 10 KB", "Small reads from a hard disk are slow"],
         "show": ALL, "set": FULL, "links": NOCOPY,
         "code": {"title": "Answer of the try box", "lines": cut("box1",
             "One map task writes 150 MB.",
             "A block is 150 MB divided by R:",
             "about 1,000 KB, 100 KB and 10 KB.",
             "With R = 15,000, the reduce side fetches",
             "1,000 times 15,000 blocks: 15,000,000.")},
         "beats": [
             {"say": "Picture a big night: 150 GB of receipts from 1,000 tills. So each till writes 150 MB.",
              "voice": "Picture a big night: one hundred fifty gigabytes of receipts from one thousand tills. So each till writes one hundred fifty megabytes.",
              "mark": ["mia", "ben"], "line": [0], "notes": [["top", "150 GB, 1,000 map tasks", "plain"]]},
             {"say": "With 150 accountants, each tray holds about 1,000 KB. With 15,000 accountants, each tray holds 10 KB.",
              "voice": "With one hundred fifty accountants, each tray holds about one thousand kilobytes. With fifteen thousand accountants, each tray holds ten kilobytes.",
              "mark": ["traym", "trayb"], "line": [1, 2], "set": THIN,
              "notes": [["left", "R = 150: 1,000 KB", "plain"], ["right", "R = 15,000: 10 KB", "danger"]]},
             {"say": "Then the accountants fetch 15,000,000 small trays.",
              "voice": "Then the accountants fetch fifteen million small trays.",
              "mark": ["leo"], "line": [3, 4], "move": [[TL, "back", 0, "back"], [TR, "back", 300, "back"]]},
             {"say": "These numbers come from the Magnet paper of LinkedIn, not from the test Mac. There, the average block was tens of kilobytes.",
              "mark": ["traym"], "notes": [["top", "source: the Magnet paper", "plain"]]},
             {"say": "A hard disk moves its arm for each small read. One shuffle service took four hours for 150 GB of 10 KB blocks.",
              "voice": "A hard disk moves its arm for each small read. One shuffle service took four hours for one hundred fifty gigabytes of ten kilobyte blocks.",
              "mark": ["watch"], "set": {"watch": {"value": .95}}, "notes": [["top", "10 KB blocks: four hours", "danger"]]},
             {"say": "On the clusters of LinkedIn, about 15% of the computation resources went to the wait for shuffle data.",
              "voice": "On the clusters of LinkedIn, about fifteen percent of the computation resources went to the wait for shuffle data.",
              "mark": ["leo"]},
         ]},
        {"part": 1, "title": "Push-based shuffle merges the thin trays first",
         "chips": ["`spark.shuffle.push.enabled`", "One large read in place of many", "Off by default, YARN only"],
         "flat": {"svg": SEQ_PUSH},
         "beats": [
             {"say": "Magnet merges the trays before Leo reads them. Each till pushes its trays to shuffle services on other machines.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Each service appends the trays of one accountant into one file.",
              "n": 3, "hi": ["m2"]},
             {"say": "Leo then reads a few large files from start to end. The same 150 GB took a little more than five minutes.",
              "voice": "Leo then reads a few large files from start to end. The same one hundred fifty gigabytes took a little more than five minutes.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The paper reports Spark jobs nearly 30% faster. Spark ships this as push-based shuffle since version 3.2.0.",
              "voice": "The paper reports Spark jobs nearly thirty percent faster. Spark ships this as push-based shuffle since version three point two point zero.",
              "n": 5, "hi": ["p:Shuffle service"]},
             {"say": "But `spark.shuffle.push.enabled` is false by default. The feature works only on YARN with the external shuffle service.",
              "voice": "But spark dot shuffle dot push dot enabled is false by default. The feature works only on YARN with the external shuffle service.",
              "n": 5, "hi": ["p:Shuffle service"]},
         ]},
        {"part": 1, "title": "A shuffle service keeps the trays safe",
         "chips": ["External or remote shuffle service", "Files outside the executor", "Kubernetes: future work"],
         "show": ALL, "set": FULL, "links": NOCOPY,
         "beats": [
             {"say": "A shuffle service also keeps the trays when a cashier goes home. In the code, that cashier is a lost executor.",
              "mark": ["ben"], "notes": [["right", "a lost executor", "sand"]]},
             {"say": "Without a service, the lost files send a stage back to work.",
              "mark": ["trayb"], "set": {"trayb": {"receipts": 0}}, "notes": [["right", "lost files: the stage again", "danger"]]},
             {"say": "On Kubernetes, the Spark docs list the external shuffle service under future work.",
              "voice": "On Kubernetes, the Spark docs list the external shuffle service under future work.",
              "mark": ["trayb"]},
             {"say": "A remote shuffle service, such as Apache Celeborn, keeps the shuffle data on servers of its own.",
              "mark": ["traym", "trayb"], "set": FULL, "notes": [["top", "Celeborn: servers of its own", "plain"]]},
             {"say": "So thick trays need extra machines. But who decides which receipt goes into which tray?",
              "mark": ["mia"]},
         ]},
        # ================= part 3: hash, range or round robin
        {"part": 2, "title": "By merchant, the tray sizes follow the merchants",
         "chips": ["`repartition(4, col(\"merchant_id\"))`", "Hash partitioning", "One big merchant: skew"],
         "show": ALL, "set": {"traym": {"receipts": 3}, "trayb": {"receipts": 2}}, "links": NOCOPY,
         "code": {"title": "Output of PartitioningDemo", "lines": cut("box2 run_PartitioningDemo_1",
             "repartition(4, merchant_id)",
             "  Exchange hashpartitioning(merchant_id, 4)",
             "  rows per partition: [250,101, 265,871,",
             "    228,299, 255,729]")},
         "beats": [
             {"say": "Each shuffle has a rule that gives a receipt its tray. In the code, that rule is the partitioner.",
              "mark": ["mia"], "notes": [["top", "the rule is the partitioner", "sand"]]},
             {"say": "By merchant, Mia puts all receipts of one merchant in one tray. That is hash partitioning, the rule of a `groupBy` and a join.",
              "voice": "By merchant, Mia puts all receipts of one merchant in one tray. That is hash partitioning, the rule of a group by and a join.",
              "mark": ["traym"], "move": [[MT, "write", 0]], "line": [0, 1]},
             {"say": "The plan names the rule in the `Exchange` line: hash partitioning by merchant I D, into four partitions.",
              "voice": "The plan names the rule in the exchange line: hash partitioning by merchant I D, into four partitions.",
              "mark": ["traym"], "line": [1]},
             {"say": "The smallest tray held 228,299 receipts. The biggest held 265,871.",
              "voice": "The smallest tray held two hundred twenty-eight thousand two hundred ninety-nine receipts. The biggest held two hundred sixty-five thousand eight hundred seventy-one.",
              "mark": ["traym", "trayb"], "line": [2, 3]},
             {"say": "The sizes follow the merchants. One merchant with a third of the receipts makes one huge tray: skew.",
              "mark": ["traym"], "notes": [["left", "one huge tray: skew", "danger"]]},
         ]},
        {"part": 2, "title": "By amount or like cards, two more rules",
         "chips": ["`orderBy` and `repartition(4)`", "Range and round robin", "Round robin breaks a groupBy"],
         "show": ALL, "set": {"traym": {"receipts": 2}, "trayb": {"receipts": 2}}, "links": NOCOPY,
         "code": {"title": "Output of PartitioningDemo", "lines": cut("box2 run_PartitioningDemo_1",
             "orderBy(amount_cents)",
             "  ran:   2 job(s), tasks per stage [4, 4, 4]",
             "  amounts per partition: [100..67180,",
             "repartition(4)",
             "  Exchange RoundRobinPartitioning(4)",
             "  rows per partition: [250,000, 250,000,")},
         "beats": [
             {"say": "By amount, each tray gets one stretch of amounts. Partition 0 held the amounts 100 to 67,180.",
              "voice": "By amount, each tray gets one stretch of amounts. Partition zero held the amounts one hundred to sixty-seven thousand one hundred eighty.",
              "mark": ["trayb"], "move": [[BT, "write", 0]], "line": [0, 2], "notes": [["right", "range partitioning", "plain"]]},
             {"say": "Sort each tray, read the trays in order, and the full table is sorted.",
              "mark": ["trayb"]},
             {"say": "But Spark does not know where to cut, so it samples the data first. That is why `orderBy` ran 2 jobs.",
              "voice": "But Spark does not know where to cut, so it samples the data first. That is why order by ran two jobs.",
              "mark": ["watch"], "line": [1]},
             {"say": "Round robin deals the receipts like cards: exactly 250,000 in each tray.",
              "voice": "Round robin deals the receipts like cards: exactly two hundred fifty thousand in each tray.",
              "mark": ["traym", "trayb"], "line": [3, 4, 5], "notes": [["top", "round robin: 250,000 each", "plain"]]},
             {"say": "It evens out lopsided trays. But it cannot help a `groupBy`, because a merchant can land in any tray.",
              "voice": "It evens out lopsided trays. But it cannot help a group by, because a merchant can land in any tray.",
              "mark": ["traym"], "notes": [["top", "no help for a groupBy", "danger"]]},
         ]},
        {"part": 2, "title": "coalesce stacks neighbour trays and moves nothing",
         "chips": ["`coalesce(2)`: no `Exchange`", "It runs in the stage before it", "`coalesce(1)` makes one slow task"],
         "show": ALL, "set": FULL, "links": dict(NOCOPY, **{TL: "hide", TR: "hide"}),
         "code": {"title": "Layout.kt and PartitioningDemo", "lines": cut("layout box2",
             "return df.coalesce(n)",
             "return df.repartition(n)",
             "return df.repartition(n, col(key))",
             "coalesce(2)",
             "  plan:  Coalesce 2",
             "  ran:   1 job(s), tasks per stage [2]",
             "  rows per partition: [500,000, 500,000]")},
         "beats": [
             {"say": "Mia can also stack neighbour trays in place, with `coalesce(2)`. No receipt goes into a shuffle file.",
              "voice": "Mia can also stack neighbour trays in place, with coalesce of two. No receipt goes into a shuffle file.",
              "mark": ["mia"], "line": [3, 4, 6], "notes": [["top", "coalesce(2): 500,000 each", "mint"]]},
             {"say": "It is a narrow step, so it runs inside the stage before it. That stage ran 2 tasks in place of 4.",
              "voice": "It is a narrow step, so it runs inside the stage before it. That stage ran two tasks in place of four.",
              "mark": ["mia", "ben"], "line": [5]},
             {"say": "So a heavy job with `coalesce(1)` before its write runs all the heavy work in one task.",
              "voice": "So a heavy job with coalesce of one before its write runs all the heavy work in one task.",
              "mark": ["mia"], "notes": [["top", "coalesce(1): one slow task", "danger"]]},
             {"say": "`repartition(1)` keeps the heavy stage wide, and runs only the last step alone.",
              "voice": "Repartition of one keeps the heavy stage wide, and runs only the last step alone.",
              "mark": ["traym"]},
             {"say": "In the lab, `Layout` has three functions, one for each rule: fewer, even and by key. But how many trays must Mia use?",
              "voice": "In the lab, layout has three functions, one for each rule: fewer, even and by key. But how many trays must Mia use?",
              "mark": ["mia"], "line": [0, 1, 2]},
         ]},
        # ================= part 4: how many shuffle partitions
        {"part": 3, "title": "2,000 accountants take 16 times as long as 4",
         "chips": ["`spark.sql.shuffle.partitions`", "4: 53 to 67 ms; 2,000: 673 to 839 ms", "The default is 200 for any data"],
         "show": ALL, "set": THIN, "links": NOCOPY,
         "code": {"title": "Output of ShufflePartitionsDemo", "lines": cut("box3 run_ShufflePartitionsDemo_1 run_ShufflePartitionsDemo_3",
             "shuffle.partitions=4     AQE off",
             "  -> tasks per stage [4, 4]",
             "  best of 3:   53 ms",
             "shuffle.partitions=2000  AQE off",
             "  -> tasks per stage [4, 2000]",
             "  best of 3:  839 ms")},
         "beats": [
             {"say": "First, Mia adds up her receipts for each merchant. So only 2,000 partial sums move: 500 merchants from each of 4 tills.",
              "voice": "First, Mia adds up her receipts for each merchant. So only two thousand partial sums move: five hundred merchants from each of four tills.",
              "mark": ["mia"], "move": [[MT, "write", 0], [BT, "write", 300]], "notes": [["top", "2,000 partial sums move", "plain"]]},
             {"say": "Now you try a first fix: more accountants. Make a guess: are 2,000 accountants faster than 4?",
              "voice": "Now you try a first fix: more accountants. Make a guess: are two thousand accountants faster than four?",
              "mark": ["leo"], "notes": [["top", "first fix: more accountants", "danger"]]},
             {"say": "With 4 accountants, the count took 53 to 67 ms. With 200, the default, it took 207 to 246 ms.",
              "voice": "With four accountants, the count took fifty-three to sixty-seven milliseconds. With two hundred, the default, it took two hundred seven to two hundred forty-six milliseconds.",
              "mark": ["watch"], "line": [0, 1, 2], "set": {"watch": {"value": .3}}},
             {"say": "With 2,000 accountants, it took 673 to 839 ms. The same data took 16 times as long.",
              "voice": "With two thousand accountants, it took six hundred seventy-three to eight hundred thirty-nine milliseconds. The same data took sixteen times as long.",
              "mark": ["watch"], "line": [3, 4, 5], "set": {"watch": {"value": .9}},
              "notes": [["top", "2,000 partitions: 673-839 ms", "danger"]]},
         ]},
        {"part": 3, "title": "Each accountant costs a start and many fetches",
         "chips": ["8,000 fetches for 2,000 rows", "Each block compressed alone", "Too few: 2.5 GB in one task"],
         "show": ALL, "set": THIN, "links": NOCOPY,
         "code": {"title": "Output of ShufflePartitionsDemo", "lines": cut("box3",
             "shuffle.partitions=4",
             "  shuffled 2,000 rows (20,633 bytes)",
             "shuffle.partitions=2000",
             "  shuffled 2,000 rows (116,064 bytes)")},
         "beats": [
             {"say": "Each accountant costs a start. He fetches one tray from each till, also a tray with one receipt.",
              "mark": ["leo"], "move": [[TL, "back", 0, "back"], [TR, "back", 200, "back"]]},
             {"say": "So 2,000 reduce tasks and 4 map tasks make 8,000 fetches for 2,000 rows.",
              "voice": "So two thousand reduce tasks and four map tasks make eight thousand fetches for two thousand rows.",
              "mark": ["leo"], "notes": [["right", "8,000 fetches", "danger"]]},
             {"say": "The bytes grow, because Spark compresses each block alone.",
              "mark": ["traym", "trayb"], "line": [0, 1, 2, 3]},
             {"say": "Four partitions made 20,633 bytes. 2,000 partitions made 116,064 bytes.",
              "voice": "Four partitions made twenty thousand six hundred thirty-three bytes. Two thousand partitions made one hundred sixteen thousand sixty-four bytes.",
              "mark": ["traym", "trayb"], "line": [1, 3]},
             {"say": "Too few trays fail too. 500 GB in 200 trays gives each accountant 2.5 GB to sort or add up.",
              "voice": "Too few trays fail too. Five hundred gigabytes in two hundred trays gives each accountant two point five gigabytes to sort or add up.",
              "mark": ["traym", "trayb"], "set": FULL, "notes": [["top", "2.5 GB for each task", "danger"]]},
             {"say": "A task that does not fit in its memory spills to disk, or fails. In partitions of 64 MiB, 500 GB needs about 7,800.",
              "voice": "A task that does not fit in its memory spills to disk, or fails. In partitions of sixty-four mebibytes, five hundred gigabytes needs about seven thousand eight hundred.",
              "mark": ["leo"]},
         ]},
        {"part": 3, "title": "Start with many trays, and AQE merges them",
         "chips": ["`spark.sql.adaptive.enabled`", "2,000 partitions became 1 reduce task", "AQE splits only a skewed join"],
         "callout": ["insight", "Rule", "Start with enough partitions, and let AQE merge the small ones."],
         "show": ALL, "set": THIN, "links": NOCOPY,
         "code": {"title": "Output of ShufflePartitionsDemo", "lines": cut("box3 run_ShufflePartitionsDemo_3",
             "shuffle.partitions=2000  AQE on",
             "  -> tasks per stage [4, 1]",
             "  best of 3:   49 ms")},
         "beats": [
             {"say": "So you turn it around. Start with many trays, and merge the small ones after each till is done.",
              "mark": ["traym", "trayb"], "set": FULL, "notes": [["top", "start high, then merge", "mint"]]},
             {"say": "In Spark, adaptive query execution, AQE, does the merge. It reads the real size of each shuffle partition and merges small neighbours.",
              "voice": "In Spark, adaptive query execution, A Q E, does the merge. It reads the real size of each shuffle partition and merges small neighbours.",
              "mark": ["leo"], "line": [0]},
             {"say": "With AQE on, the 2,000 partitions became 1 reduce task. The count took 49 to 53 ms.",
              "voice": "With A Q E on, the two thousand partitions became one reduce task. The count took forty-nine to fifty-three milliseconds.",
              "mark": ["watch"], "line": [1, 2], "set": {"watch": {"value": .1}},
              "notes": [["top", "AQE on: 49-53 ms", "mint"]]},
             {"say": "Its target size on the test Mac was 64 MiB, 67108864 bytes. AQE splits a partition only for a skewed join.",
              "voice": "Its target size on the test Mac was sixty-four mebibytes. A Q E splits a partition only for a skewed join.",
              "mark": ["traym"], "notes": [["left", "target: 64 MiB", "plain"]]},
             {"say": "Now the count moves little. But each receipt still needs its merchant name from the price list.",
              "mark": ["copier"]},
         ]},
        # ================= part 5: move both sides, or copy the small one
        {"part": 4, "title": "A sort-merge join moves every receipt again",
         "chips": ["`payments.join(merchants, \"merchant_id\")`", "Both sides go through an `Exchange`", "1,001,000 records move"],
         "show": ALL, "set": EMPTY, "links": NOCOPY,
         "code": {"title": "Output of JoinDemo", "lines": cut("box4",
             "sort-merge (broadcasting turned off)",
             "  *(5) SortMergeJoin [merchant_id], ...",
             "  Exchange hashpartitioning(merchant_id, 4)",
             "  Exchange hashpartitioning(merchant_id, 4)",
             "  ...shuffle wrote 1,001,000 records",
             "  (9,420,702 bytes)")},
         "beats": [
             {"say": "Each receipt needs its merchant name from the price list. In the code, that is a join on merchant I D.",
              "mark": ["copier"], "notes": [["top", "a join on merchant_id", "sand"]]},
             {"say": "Merchant 42 has receipts at each till, and one line on the price list. One accountant must hold both.",
              "voice": "Merchant forty-two has receipts at each till, and one line on the price list. One accountant must hold both.",
              "mark": ["leo"]},
             {"say": "The first way sorts the price list into the trays too. Then each receipt moves again.",
              "mark": ["traym", "trayb"], "set": FULL,
              "move": [[MT, "write", 0], [BT, "write", 300], [TL, "back", 900, "back"], [TR, "back", 1200, "back"]]},
             {"say": "In the code, this is the sort-merge join, with an `Exchange` under each side. Each reduce task sorts both sides and walks them together.",
              "voice": "In the code, this is the sort-merge join, with an exchange under each side. Each reduce task sorts both sides and walks them together.",
              "mark": ["leo"], "line": [1, 2, 3]},
             {"say": "It shuffled 1,001,000 records, 9,420,702 bytes, in 167 to 233 ms. It works at any size, because a sort can spill to disk.",
              "voice": "It shuffled one million one thousand records in one hundred sixty-seven to two hundred thirty-three milliseconds. It works at any size, because a sort can spill to disk.",
              "mark": ["watch"], "line": [4, 5], "set": {"watch": {"value": .8}},
              "notes": [["top", "sort-merge: 1,001,000 records", "danger"]]},
         ]},
        {"part": 4, "title": "A photocopy moves 500 merchants, and no receipt",
         "chips": ["`broadcast(merchants)`", "`BroadcastHashJoin`, no `Exchange` on payments", "Only partial sums move"],
         "show": ALL, "set": dict(EMPTY, copier={"sheets": 0}),
         "code": {"title": "Output of JoinDemo", "lines": cut("box4",
             "broadcast hint, threshold still off",
             "  *(2) BroadcastHashJoin [merchant_id], ...",
             "  BroadcastExchange HashedRelation...",
             "  ...shuffle wrote 2,000 records",
             "  (26,701 bytes), best of 3: 62 ms")},
         "beats": [
             {"say": "The other way gives each till a photocopy of the one-page price list. No receipt moves.",
              "mark": ["copier"], "set": {"copier": {"sheets": 3}, "watch": {"value": .2}},
              "move": [[CM, "msg", 0], [CB, "msg", 300]], "notes": [["top", "a photocopy for each till", "sand"]]},
             {"say": "In the code, this is a broadcast hash join. The driver collects the 500 merchants and sends a copy to each executor.",
              "voice": "In the code, this is a broadcast hash join. The driver collects the five hundred merchants and sends a copy to each executor.",
              "mark": ["copier"], "line": [1, 2]},
             {"say": "Each task builds a hash table from its copy, and sends its own receipts through it.",
              "mark": ["mia", "ben"]},
             {"say": "It shuffled only 2,000 records, the partial sums after the join. It took 59 to 62 ms.",
              "voice": "It shuffled only two thousand records, the partial sums after the join. It took fifty-nine to sixty-two milliseconds.",
              "mark": ["watch"], "line": [3, 4], "notes": [["top", "broadcast: 59 to 62 ms", "mint"]]},
             {"say": "A shuffled hash join moves both sides, but skips the sort. It took 120 to 137 ms.",
              "voice": "A shuffled hash join moves both sides, but skips the sort. It took one hundred twenty to one hundred thirty-seven milliseconds.",
              "mark": ["traym", "trayb"]},
         ]},
        {"part": 4, "title": "Say broadcast when Spark misjudges a small list",
         "chips": ["`autoBroadcastJoinThreshold`: 10 MB", "A filter hides a small side", "2 GB to 100 executors: 200 GB"],
         "show": ALL, "set": dict(EMPTY, copier={"sheets": 3}),
         "code": {"title": "Joins.kt, the solution", "lines": cut("joins",
             "fun enrich(payments: Dataset<Row>,",
             "    merchants: Dataset<Row>): Dataset<Row> =",
             "  payments.join(broadcast(merchants),",
             "    \"merchant_id\")")},
         "beats": [
             {"say": "Spark copies a side on its own when its size estimate is below 10 MB.",
              "voice": "Spark copies a side on its own when its size estimate is below ten megabytes.",
              "mark": ["copier"], "notes": [["top", "threshold: 10485760 bytes", "plain"]]},
             {"say": "But after a filter, Spark frequently keeps the estimate of the full table. Then it sorts a small side into trays.",
              "mark": ["traym", "trayb"], "set": FULL, "notes": [["top", "a misjudged small side", "danger"]]},
             {"say": "If you know that a side is small, say so with `broadcast()`. In the lab, `Joins.enrich` does this.",
              "voice": "If you know that a side is small, say so with broadcast. In the lab, joins dot enrich does this.",
              "mark": ["copier"], "line": [2, 3], "set": EMPTY, "move": [[CM, "msg", 0], [CB, "msg", 300]]},
             {"say": "The limit: a full copy goes through the driver to each executor. A table of 2 GB to 100 executors is 200 GB of copies.",
              "voice": "The limit: a full copy goes through the driver to each executor. A table of two gigabytes to one hundred executors is two hundred gigabytes of copies.",
              "mark": ["copier"], "notes": [["top", "200 GB of copies", "danger"]]},
             {"say": "So keep a broadcast to tens of megabytes. A photocopy of a phone book for each cashier costs more than the trays.",
              "mark": ["mia", "ben"], "notes": [["top", "keep it small", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "8 tests fail, then pass", "The tests turn AQE off"],
         "flat": {"code": {"title": "Terminal", "lines": cut("lab run_stubtest run_solxml tries box4",
             "./gradlew :bigdata:test --tests 'sfz.batch.l07.*'",
             "8 tests completed, 8 failed",
             "bigdata/src/main/kotlin/sfz/batch/l07/ShuffleMeter.kt",
             "bigdata/src/main/kotlin/sfz/batch/l07/Joins.kt",
             "bigdata/src/main/kotlin/sfz/batch/l07/Layout.kt",
             "./gradlew :bigdata:test --tests 'sfz.batch.l07.*'",
             "tests=\"8\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "./gradlew :bigdata:demo -Pmain=sfz.batch.l07.demo.JoinDemoKt",
             "...shuffle wrote 2,000 records (26,701 bytes)...")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0]},
             {"say": "On the test Mac, all 8 tests failed at first. The tests turn AQE and automatic broadcasts off.",
              "voice": "On the test Mac, all eight tests failed at first. The tests turn A Q E and automatic broadcasts off.",
              "line": [1]},
             {"say": "Write the shuffle meter, fix `Joins.enrich` with a broadcast, and write the three functions of `Layout`.",
              "voice": "Write the shuffle meter, fix joins dot enrich with a broadcast, and write the three functions of layout.",
              "line": [2, 3, 4]},
             {"say": "Run the tests again. With the reference answer, all 8 tests passed, with no failure.",
              "voice": "Run the tests again. With the reference answer, all eight tests passed, with no failure.",
              "line": [5, 6]},
             {"say": "Last, run `JoinDemo`, and count the `Exchange` lines of each case before you read the shuffle numbers.",
              "voice": "Last, run join demo, and count the exchange lines of each case before you read the shuffle numbers.",
              "line": [7, 8]},
         ]},
        {"part": 4, "title": "Back at the shop, the receipts stay put",
         "chips": ["Partial sums and a photocopy", "Count the `Exchange` lines", "200 small files in a folder"],
         "show": ALL, "set": dict(THIN, copier={"sheets": 3}, watch={"value": .1}),
         "code": {"title": "JoinDemo.kt", "lines": cut("joindemo",
             "query(payments.join(broadcast(merchants),",
             "  \"merchant_id\"))")},
         "beats": [
             {"say": "The next night, Mia and Ben add up their receipts first. Each till has a photocopy of the price list.",
              "mark": ["mia", "ben"], "move": [[CM, "msg", 0], [CB, "msg", 300]], "line": [0, 1]},
             {"say": "Only partial sums go into the trays, and Leo is done fast.",
              "mark": ["leo"], "move": [[TL, "back", 0, "back"], [TR, "back", 300, "back"]],
              "notes": [["top", "only partial sums move", "mint"]]},
             {"say": "In your code, look for the join operators in the SQL tab of the Spark UI. An `Exchange` under the big table moves all of it.",
              "voice": "In your code, look for the join operators in the SQL tab of the Spark UI. An exchange under the big table moves all of it.",
              "mark": ["traym", "trayb"], "notes": [["top", "Exchange under the big side?", "sand"]]},
             {"say": "Look also for 200 small files in each folder. They come from the default of 200 shuffle partitions.",
              "voice": "Look also for two hundred small files in each folder. They come from the default of two hundred shuffle partitions.",
              "mark": ["traym"]},
             {"say": "If one side of a slow join is small, count its rows, and add `broadcast()` to it.",
              "voice": "If one side of a slow join is small, count its rows, and add broadcast to it.",
              "mark": ["copier"], "line": [0], "notes": [["top", "small side? add broadcast()", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{5,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of five capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "spring", "partitioning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if re.search(r"[À-ÿ]", t):
                bad.append(f"step {s + 1} beat {b + 1}: an accented letter")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
                elif len(sent.split()) > 20:
                    print(f"NOTE step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
