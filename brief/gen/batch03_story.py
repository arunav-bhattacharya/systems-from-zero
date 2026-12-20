#!/usr/bin/env python3
"""The story video of batch-03, "HDFS and MapReduce: the ideas that survived": writes content/story/batch-03.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch03_stage.py): the same shop with three
branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your shop with three branches. A month of receipts is too big for one desk, and you want a count of each status stamp: approved, declined, refunded.
- The people: Anna, Ben and Nina run branches 0, 1 and 2. Each branch keeps stacks of receipts, and Ben owns the tray of approved.
- The stake: a branch can burn down (a machine dies), and the counts of one stamp must still meet in one place, with no receipt lost and no receipt counted twice.
- Steps 1 to 3 (part 1, HDFS): the shop and the stake; cut the 300 MB log into stacks of 128 MB at most (SplitsDemo: 3 and 9 partitions); three copies of each stack and the card at the back (NameNode, DataNodes, placement); a sequence diagram of a read, and the cost of small files.
- Steps 4 to 7 (part 2, map, shuffle, reduce): each stamp becomes a pair (WordCount.map); the hash of the key modulo 3 picks the owner (HashPartitioner, polygenelubricants); a sequence diagram of the shuffle into Ben, and the trace (9 records, approved=5); a lost branch runs its map tasks again (200 of 1,746 workers, 933 s, 5%).
- Steps 8 to 11 (part 3, the combiner): a note in place of receipts (7 records, 84 bytes); unique payment ids gain nothing (1,000,000 against 100); the average of averages (6,000 against 4,667), and a combiner that runs zero, one or many times; carry the sum and the count (SumCount, partial_avg).
- Steps 12 and 13 (part 4, Spark): MapReduce writes each job to three copies; Spark keeps the trays on the table and counts a lost tray again from its lineage; the physical plan of SparkWordCountDemo, read from the bottom up.
- Steps 14 and 15 (part 5, object storage): the stacks move to an object store (keys, no folders, 1,000 keys a list, no NameNode); a sequence diagram of a commit by rename on S3, and what changed in 2020 and 2025.
- Step 16: how to do it on your computer (the lab tests, the files, the demos). Step 17: the return.
- The first fix that fails: a combiner that averages its own task. The numbers come out wrong, by an amount that depends on the split, and nothing reports it.
- The turn: carry the parts of the result, the sum and the count, and divide one time at the end; Spark does it alone with partial_avg, and keeps the data in memory between steps.
- The real thing: WordCount.map, HashPartitioner.partition and the test of polygenelubricants, the output of SplitsDemo and MapReduceTraceDemo, the SumCount of the worked example, and the physical plan of SparkWordCountDemo, in code panels and three sequence diagrams.
- The cost or the limit: the shuffle moves each record over the network; a combiner gains nothing on unique keys and breaks an average; Spark still writes shuffle files to the local disk; on S3 a directory rename copies each object and is not atomic.
- The return: next month the branches count again, and no receipt is lost. In your code, look for Exchange in explain(), for the partial_ step below it, for a combiner that averages, and for jobs that commit output by a rename.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch03_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = Path(__file__).parent / "runs" / "batch-03"   # the output of the demos on the test Mac
LESSON = json.loads((ROOT / "content/lessons/batch-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "mr": (LAB / "solution/kotlin/sfz/batch/l03/MapReduce.kt").read_text(),
    "spark": (LAB / "solution/kotlin/sfz/batch/l03/SparkWordCount.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/batch/l03/MapReduceTest.kt").read_text(),
    "splits": (LAB / "demo/kotlin/sfz/batch/l03/demo/SplitsDemo.kt").read_text(),
    "wcdemo": (LAB / "demo/kotlin/sfz/batch/l03/demo/SparkWordCountDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "worked": "\n".join(s.get("code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):   # the raw measured output, kept next to the generator
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


LA, LN, AB, NB, BT, BS = "la", "ln", "ab", "nb", "bt", "bs"
BASE = ["card", "anna", "nina", "ben", "tray"]
ALL = BASE + ["store"]
NO_STORE = {BS: "hide"}
EMPTY = {"tray": {"receipts": 0, "total": "", "bad": False}, "anna": {"bad": False}, "nina": {"bad": False},
         "ben": {"bad": False}}
FIVE = dict(EMPTY, tray={"receipts": 3, "total": "5", "bad": False})

things = json.loads(json.dumps(STAGE["things"]))
# the object store stands further to the front than on the page, so that it does not cover the name of Ben
things["store"]["at"] = [16, -2]

SEQ_READ = seq(["Client", "NameNode", "DataNode A", "DataNode B"], [
    {"from": "DataNode A", "to": "NameNode", "label": "block report"},
    {"from": "DataNode B", "to": "NameNode", "label": "block report"},
    {"from": "Client", "to": "NameNode", "label": "where is log?"},
    {"from": "NameNode", "to": "Client", "label": "blk 1: A, B", "kind": "reply"},
    {"from": "Client", "to": "DataNode A", "label": "read blk 1"},
    {"from": "DataNode A", "to": "Client", "label": "128 MB of bytes", "kind": "reply"},
], label="An HDFS read: the DataNodes report their blocks, the client asks the NameNode, then reads from a DataNode")

SEQ_SHUFFLE = seq(["Ben", "Map A", "Map B", "Map C"], [
    {"from": "Ben", "to": "Map A", "label": "fetch part 1"},
    {"from": "Map A", "to": "Ben", "label": "(approved,1) x2", "kind": "reply"},
    {"from": "Ben", "to": "Map B", "label": "fetch part 1"},
    {"from": "Map B", "to": "Ben", "label": "(approved,1) x2", "kind": "reply"},
    {"from": "Ben", "to": "Map C", "label": "fetch part 1"},
    {"from": "Map C", "to": "Ben", "label": "(approved,1)", "kind": "reply"},
    {"from": "Ben", "to": "Ben", "label": "sort, reduce"},
], label="The shuffle into reducer 1: Ben fetches part 1 from each map task, sorts by key, then reduces")

SEQ_RENAME = seq(["Job", "S3", "Reader"], [
    {"from": "Job", "to": "S3", "label": "PUT _temporary/part-0"},
    {"from": "Job", "to": "S3", "label": "PUT _temporary/part-1"},
    {"from": "Job", "to": "S3", "label": "COPY part-0 to out/"},
    {"from": "Reader", "to": "S3", "label": "LIST out/"},
    {"from": "S3", "to": "Reader", "label": "part-0 only", "kind": "reply"},
    {"from": "Job", "to": "S3", "label": "COPY part-1 to out/"},
], label="A commit by rename on S3: the connector copies each object, and a reader in between sees part of the output")

STORY = {
    "slug": "batch-03", "lesson": "batch-03", "section": 0,
    "title": "Three branches, one tray for each stamp: HDFS and MapReduce",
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
        # ================= part 1: HDFS, big blocks, three copies each
        {"part": 0, "title": "One month of receipts outgrows one desk",
         "chips": ["One log of 300 MB", "Cut into stacks of 128 MB", "One desk is not enough"],
         "show": BASE, "set": EMPTY, "links": NO_STORE,
         "code": {"title": "Output of SplitsDemo", "lines": cut("box1 run_demo",
             "file: auth-log.txt, 300 MB",
             "maxPartitionBytes=128m",
             "  -> 3 partitions, so 3 map tasks",
             "maxPartitionBytes=32m",
             "  -> 9 partitions, so 9 map tasks")},
         "beats": [
             {"say": "Your shop has three branches, and Anna, Ben and Nina run them. Each receipt has a stamp: approved, declined or refunded.",
              "mark": ["anna", "nina"], "notes": [["top", "a count of each stamp", "sand"]]},
             {"say": "You want a count of each stamp for one month. But a month of receipts is too big for one desk.",
              "mark": ["ben"]},
             {"say": "So you cut the log of 300 MB into stacks of 128 MB at most. That gives three stacks.",
              "voice": "So you cut the log of three hundred megabytes into stacks of one hundred twenty-eight megabytes at most. That gives three stacks.",
              "mark": ["card"], "line": [0, 1, 2], "notes": [["top", "300 MB: 3 stacks", "plain"]]},
             {"say": "In the code, a stack is a block. Spark runs one task for each block, here three tasks.",
              "voice": "In the code, a stack is a block. Spark runs one task for each block, here three tasks.",
              "mark": ["card"], "line": [2], "notes": [["top", "a stack is a block", "sand"]]},
             {"say": "Make a guess: how many tasks with pieces of 32 MB? The demo printed 9.",
              "voice": "Make a guess: how many tasks with pieces of thirty-two megabytes? The demo printed nine.",
              "mark": ["card"], "line": [3, 4]},
         ]},
        {"part": 0, "title": "Three copies of each stack keep receipts safe",
         "chips": ["HDFS: 3 copies of each block", "One card lists the blocks", "A branch can burn down"],
         "show": BASE, "set": EMPTY, "links": NO_STORE,
         "beats": [
             {"say": "A branch can burn down. With hundreds of machines, a dead disk is a normal day.",
              "mark": ["anna"], "set": {"anna": {"bad": True}}, "notes": [["left", "a branch burns down", "danger"]]},
             {"say": "So each stack has three copies, at different branches. The loss of one branch loses no receipt.",
              "mark": ["nina"], "move": [[AB, "write", 0], [NB, "write", 300], [AB, "write", 700, "back"]],
              "notes": [["top", "3 copies of each block", "mint"]]},
             {"say": "One copy stays at the branch that writes. The two others go to two machines in one other rack.",
              "mark": ["ben"], "move": [[NB, "write", 0], [AB, "write", 400, "back"]]},
             {"say": "A card at the back lists each stack and the branches that keep a copy.",
              "mark": ["card"], "move": [[LA, "msg", 0], [LN, "msg", 300]], "notes": [["top", "the card: blocks and branches", "sand"]]},
             {"say": "This system is HDFS, the Hadoop Distributed File System. In the code, the card is the NameNode.",
              "voice": "This system is H D F S, the Hadoop distributed file system. In the code, the card is the name node.",
              "mark": ["card"], "notes": [["top", "the card is the NameNode", "sand"]]},
         ]},
        {"part": 0, "title": "The NameNode gives places, the DataNodes give bytes",
         "chips": ["Block report, then a read", "No data through the NameNode", "Many small files fill its memory"],
         "flat": {"svg": SEQ_READ},
         "code": {"title": "SplitsDemo.kt", "lines": cut("splits",
             "for (split in listOf(\"128m\", \"32m\")) {",
             "  spark.conf().set(",
             "    \"spark.sql.files.maxPartitionBytes\",",
             "    split)",
             "  val partitions = spark.read()",
             "    .text(file.absolutePath).javaRDD()",
             "    .getNumPartitions()")},
         "beats": [
             {"say": "Each branch is a DataNode. It keeps its blocks as plain files, and it sends the NameNode a block report.",
              "voice": "Each branch is a data node. It keeps its blocks as plain files, and it sends the name node a block report.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "A client asks the NameNode where the blocks of a file are. The answer is a list of DataNodes.",
              "voice": "A client asks the name node where the blocks of a file are. The answer is a list of data nodes.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then the client reads the bytes from a DataNode. User data never goes through the NameNode.",
              "voice": "Then the client reads the bytes from a data node. User data never goes through the name node.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Big blocks keep the card short: a file of 300 MB is three lines. But each file costs memory on the NameNode, so millions of small files hurt.",
              "voice": "Big blocks keep the card short: a file of three hundred megabytes is three lines. But each file costs memory on the name node, so millions of small files hurt.",
              "n": 6, "hi": ["p:NameNode"]},
             {"say": "Spark still reads files this way. Its option `maxPartitionBytes` caps the bytes of one task at 128 MB.",
              "voice": "Spark still reads files this way. Its option max partition bytes caps the bytes of one task at one hundred twenty-eight megabytes.",
              "n": 6, "line": [0, 1, 2, 3, 4, 5, 6]},
         ]},
        # ================= part 2: map, shuffle, reduce
        {"part": 1, "title": "Each stamp becomes a pair: the map",
         "chips": ["`WordCount.map`", "`(approved,1)` for each stamp", "Map must be deterministic"],
         "show": BASE, "set": EMPTY, "links": NO_STORE,
         "code": {"title": "MapReduce.kt", "lines": cut("mr",
             "fun map(line: String): List<KV> =",
             "  line.lowercase().split(NOT_A_LETTER)",
             "    .filter { it.isNotEmpty() }",
             "    .map { KV(it, 1) }",
             "fun reduce(key: String, values: List<Int>)",
             "  : KV = KV(key, values.sum())")},
         "beats": [
             {"say": "Now who counts each stamp? For a test, each branch takes one line of stamps, one line for each block.",
              "mark": ["anna", "nina"]},
             {"say": "Anna reads approved, declined, approved. She writes one pair for each stamp: approved and 1, declined and 1, approved and 1.",
              "voice": "Anna reads approved, declined, approved. She writes one pair for each stamp: approved and one, declined and one, approved and one.",
              "mark": ["anna"], "notes": [["left", "(approved,1) (declined,1)", "plain"]]},
             {"say": "In the code, that step is the map. Map takes one record and gives pairs of a key and a value.",
              "mark": ["anna"], "line": [0, 1, 2, 3]},
             {"say": "Later, reduce takes one key with all its values. Approved with five 1s gives approved equals 5.",
              "voice": "Later, reduce takes one key with all its values. Approved with five ones gives approved equals five.",
              "mark": ["tray"], "line": [4, 5]},
             {"say": "Jeff Dean and Sanjay Ghemawat of Google published this model, MapReduce, in 2004. You write only the two functions.",
              "voice": "Jeff Dean and Sanjay Ghemawat of Google published this model, MapReduce, in two thousand four. You write only the two functions.",
              "mark": ["ben"], "notes": [["top", "MapReduce: map, then reduce", "sand"]]},
         ]},
        {"part": 1, "title": "The hash of the key picks the owner",
         "chips": ["`HashPartitioner.partition`", "hash modulo 3", "A hash code can be negative"],
         "show": BASE, "set": EMPTY, "links": NO_STORE,
         "code": {"title": "MapReduce.kt and its test", "lines": cut("mr test",
             "fun partition(key: String): Int =",
             "  (key.hashCode() and Int.MAX_VALUE)",
             "    % reducers",
             "assertThat(\"polygenelubricants\"",
             "  .hashCode()).isEqualTo(Int.MIN_VALUE)",
             "assertThat(p.partition(",
             "  \"polygenelubricants\")).isBetween(0, 2)")},
         "beats": [
             {"say": "But all the approved pairs must meet in one place. Which branch counts approved?",
              "mark": ["tray"]},
             {"say": "Each branch takes the hash code of the key, modulo 3. Each branch gets the same owner alone, and nobody asks.",
              "voice": "Each branch takes the hash code of the key, modulo three. Each branch gets the same owner alone, and nobody asks.",
              "mark": ["anna", "nina"], "line": [0, 1, 2], "notes": [["top", "hash(key) mod 3: the owner", "plain"]]},
             {"say": "For approved, the answer is 1. So Ben, reducer 1, owns the tray of approved.",
              "voice": "For approved, the answer is one. So Ben, reducer one, owns the tray of approved.",
              "mark": ["ben"], "notes": [["right", "approved: reducer 1", "mint"]]},
             {"say": "The `and` with the largest integer clears the sign bit, because a hash code can be negative.",
              "voice": "The and with the largest integer clears the sign bit, because a hash code can be negative.",
              "mark": ["ben"], "line": [1]},
             {"say": "The lab test uses the word polygenelubricants. Its hash code is the most negative integer, and the owner must still be 0, 1 or 2.",
              "voice": "The lab test uses the word polygene lubricants. Its hash code is the most negative integer, and the owner must still be zero, one or two.",
              "mark": ["ben"], "line": [3, 4, 5, 6]},
         ]},
        {"part": 1, "title": "Ben fetches his part from each branch: the shuffle",
         "chips": ["Map output on the local disk", "Ben fetches part 1", "Each pair crosses the network"],
         "flat": {"svg": SEQ_SHUFFLE},
         "beats": [
             {"say": "Each map task splits its pairs into three parts, one for each owner, and writes them to its own disk.",
              "n": 0},
             {"say": "Then Ben fetches part 1 from Anna. It holds two approved pairs.",
              "voice": "Then Ben fetches part one from Anna. It holds two approved pairs.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "He fetches part 1 from the map tasks B and C too, over the network.",
              "voice": "He fetches part one from the map tasks B and C too, over the network.",
              "n": 6, "hi": ["m2", "m3", "m4", "m5"]},
             {"say": "Ben sorts his pairs by key. Then he calls reduce one time for each key, and he writes one output file.",
              "n": 7, "hi": ["m6"]},
             {"say": "This move of pairs between the branches is the shuffle. It is the step between map and reduce.",
              "n": 7, "hi": ["m1", "m3", "m5"]},
         ]},
        {"part": 1, "title": "Each approved goes to Ben: nine records move",
         "chips": ["`MapReduceTraceDemo`", "`approved=5` at reducer 1", "9 records, 108 bytes moved"],
         "show": BASE, "set": EMPTY, "links": NO_STORE,
         "code": {"title": "Output of MapReduceTraceDemo", "lines": cut("box2 run_demo",
             "map A: (approved,1)->r1 (declined,1)->r0",
             "map B: (approved,1)->r1 (refunded,1)->r2",
             "reduce 1 gets: (approved,1) (approved,1)",
             "  (approved,1) (approved,1) (approved,1)",
             "shuffled: 9 records, 108 bytes",
             "output: declined=2, approved=5,",
             "  refunded=2")},
         "beats": [
             {"say": "The demo of the lab runs this word count on three lines and three reducers.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "Each approved from the map tasks A, B and C goes to reducer 1.",
              "voice": "Each approved from the map tasks A, B and C goes to reducer one.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "set": {"tray": {"receipts": 3, "total": ""}},
              "move": [[AB, "req", 0], [NB, "req", 200], [AB, "req", 600], [NB, "req", 800]]},
             {"say": "Ben alone writes approved equals 5. Anna writes declined, and Nina writes refunded.",
              "voice": "Ben alone writes approved equals five. Anna writes declined, and Nina writes refunded.",
              "mark": ["tray"], "line": [5, 6], "set": {"tray": {"receipts": 3, "total": "5"}},
              "move": [[BT, "req", 0]], "notes": [["right", "approved=5", "mint"]]},
             {"say": "The shuffle moved 9 records, 108 bytes. On real data, each record crosses the network.",
              "voice": "The shuffle moved nine records, one hundred eight bytes. On real data, each record crosses the network.",
              "mark": ["tray"], "line": [4], "set": {"tray": FIVE["tray"]},
              "notes": [["top", "the shuffle: 9 records", "plain"]]},
         ]},
        {"part": 1, "title": "A lost branch runs its map tasks again",
         "chips": ["Deterministic map and reduce", "Run the task again from a copy", "200 of 1,746 workers killed"],
         "show": BASE, "set": FIVE, "links": NO_STORE,
         "beats": [
             {"say": "Now Anna's branch burns down in the middle of the job. Her map output was on her own disk, so it is gone.",
              "mark": ["anna"], "set": {"anna": {"bad": True}}, "notes": [["left", "map output lost", "danger"]]},
             {"say": "A master watches the tasks. It runs the map task of Anna again, at a branch with a copy of her block.",
              "mark": ["nina"], "set": {"anna": {"bad": True}}, "move": [[LN, "msg", 0]],
              "notes": [["right", "the task runs again", "mint"]]},
             {"say": "That works because map and reduce are deterministic: the same input gives the same pairs.",
              "mark": ["nina"], "set": {"anna": {"bad": True}}},
             {"say": "In the paper, Google killed 200 of 1,746 workers in a sort of one terabyte.",
              "voice": "In the paper, Google killed two hundred of one thousand seven hundred forty-six workers in a sort of one terabyte.",
              "mark": ["anna"], "set": {"anna": {"bad": True}}, "notes": [["top", "200 of 1,746 workers killed", "danger"]]},
             {"say": "The job ended in 933 seconds, only 5% over the normal run. But must each receipt travel?",
              "voice": "The job ended in nine hundred thirty-three seconds, only five percent over the normal run. But must each receipt travel?",
              "mark": ["tray"], "notes": [["top", "933 s: 5% over normal", "mint"]]},
         ]},
        # ================= part 3: the combiner, and when it is wrong
        {"part": 2, "title": "A note in place of receipts: the combiner",
         "chips": ["`WordCount.combine`", "7 records in place of 9", "The same output"],
         "show": BASE, "set": dict(EMPTY, tray={"receipts": 1, "total": "", "bad": False}), "links": NO_STORE,
         "code": {"title": "Output with -Pargs=combine", "lines": cut("box3 run_demo",
             "map A: (approved,2)->r1 (declined,1)->r0",
             "map B: (approved,2)->r1 (refunded,1)->r2",
             "reduce 1 gets: (approved,2) (approved,2)",
             "  (approved,1)",
             "shuffled: 7 records, 84 bytes",
             "output: declined=2, approved=5,",
             "  refunded=2")},
         "beats": [
             {"say": "Anna has two approved receipts for Ben. She counts them first, and sends one note: approved and 2.",
              "voice": "Anna has two approved receipts for Ben. She counts them first, and sends one note: approved and two.",
              "mark": ["anna"], "line": [0], "move": [[AB, "msg", 0]], "notes": [["left", "a note: (approved,2)", "sand"]]},
             {"say": "In the code, that is a combiner: the reduce logic on the output of one map task, before the shuffle.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "Ben still adds the values. He gets fewer, larger numbers: 2, 2 and 1.",
              "voice": "Ben still adds the values. He gets fewer, larger numbers: two, two and one.",
              "mark": ["ben"], "line": [2, 3], "move": [[AB, "msg", 0], [NB, "msg", 300]]},
             {"say": "Make a guess: how many records move now? The shuffle moved 7 records in place of 9, and the output is the same.",
              "voice": "Make a guess: how many records move now? The shuffle moved seven records in place of nine, and the output is the same.",
              "mark": ["tray"], "line": [4, 5, 6], "set": {"tray": {"receipts": 1, "total": "5"}},
              "notes": [["top", "7 records, not 9", "mint"]]},
         ]},
        {"part": 2, "title": "Unique payment ids gain nothing from a note",
         "chips": ["20 map tasks of 50,000 events", "Status: 1,000,000 to 100", "Payment id: no gain"],
         "show": BASE, "set": dict(EMPTY, tray={"receipts": 1, "total": "5", "bad": False}), "links": NO_STORE,
         "code": {"title": "Output with -Pargs=combine", "lines": cut("box3 run_demo",
             "count by status",
             "  without combiner: 1,000,000 records",
             "  with:       100 records",
             "count by payment id",
             "  without combiner: 1,000,000 records",
             "  with: 1,000,000 records")},
         "beats": [
             {"say": "The gain grows with repeated keys. The demo also counts 20 map tasks of 50,000 events each.",
              "voice": "The gain grows with repeated keys. The demo also counts twenty map tasks of fifty thousand events each.",
              "mark": ["anna", "nina"]},
             {"say": "By status, five values, the notes cut 1,000,000 records to 100.",
              "voice": "By status, five values, the notes cut one million records to one hundred.",
              "mark": ["tray"], "line": [0, 1, 2], "notes": [["top", "status: 1,000,000 to 100", "mint"]]},
             {"say": "By payment id, each key occurs one time. Each note is still one record, so 1,000,000 records stay 1,000,000.",
              "voice": "By payment id, each key occurs one time. Each note is still one record, so one million records stay one million.",
              "mark": ["nina"], "line": [3, 4, 5], "notes": [["right", "unique ids: no gain", "danger"]]},
             {"say": "So a combiner helps only when a key repeats inside one task. Is it always correct?",
              "mark": ["ben"]},
         ]},
        {"part": 2, "title": "An average of averages gives the wrong answer",
         "chips": ["A combiner that averages", "6,000 in place of 4,667", "No error, wrong numbers"],
         "show": BASE, "set": dict(EMPTY, tray={"receipts": 1, "total": "", "bad": False}), "links": NO_STORE,
         "code": {"title": "The worked example", "lines": cut("worked",
             "fun badCombine(amounts: List<Long>)",
             "  : Double = amounts.average()",
             "// task 1 saw shop m-17 two times:",
             "     1,000 and 3,000 cents -> 2,000.0",
             "// task 2 saw it one time:",
             "     10,000 cents -> 10,000.0",
             "// reducer: (2,000 + 10,000) / 2 = 6,000,",
             "     but the true average is 14,000 / 3")},
         "beats": [
             {"say": "Now the accountants want the average payment of one shop. Anna tries a first fix: a note with her own average.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "Anna sees two payments, 1,000 and 3,000 cents, and sends 2,000. Nina sees one payment of 10,000.",
              "voice": "Anna sees two payments, one thousand and three thousand cents, and sends two thousand. Nina sees one payment of ten thousand.",
              "mark": ["anna", "nina"], "line": [2, 3, 4, 5], "move": [[AB, "msg", 0], [NB, "msg", 300]],
              "notes": [["left", "Anna: 2,000", "plain"], ["right", "Nina: 10,000", "plain"]]},
             {"say": "Make a guess: what does Ben get? The average of the two notes is 6,000.",
              "voice": "Make a guess: what does Ben get? The average of the two notes is six thousand.",
              "mark": ["tray"], "line": [6], "set": {"tray": {"receipts": 1, "total": "6,000", "bad": True}}},
             {"say": "But the true average is 4,667. The job runs, and nothing reports the error.",
              "voice": "But the true average is four thousand six hundred sixty-seven. The job runs, and nothing reports the error.",
              "mark": ["tray"], "line": [6, 7], "set": {"tray": {"receipts": 1, "total": "6,000", "bad": True}},
              "notes": [["top", "6,000, not 4,667", "danger"]]},
             {"say": "Hadoop can also run a combiner zero, one or many times. So the result must not depend on the groups, the order or the count of runs.",
              "mark": ["ben"], "set": {"tray": {"receipts": 1, "total": "6,000", "bad": True}}},
         ]},
        {"part": 2, "title": "Carry the sum and the count, divide once",
         "chips": ["`SumCount(sum, count)`", "Divide one time at the end", "Spark: `partial_avg`"],
         "show": BASE, "set": dict(EMPTY, tray={"receipts": 1, "total": "", "bad": False}), "links": NO_STORE,
         "code": {"title": "The worked example", "lines": cut("worked",
             "data class SumCount(val sum: Long,",
             "    val count: Long) {",
             "  operator fun plus(other: SumCount) =",
             "    SumCount(sum + other.sum,",
             "      count + other.count)",
             "}",
             "reduce(listOf(SumCount(4_000, 2),",
             "  SumCount(10_000, 1))) // 14,000 / 3")},
         "beats": [
             {"say": "Sum, count, minimum and maximum pass this test. Average fails.",
              "mark": ["ben"], "notes": [["top", "sum, count, min, max: safe", "mint"]]},
             {"say": "So each note carries the parts of the result: a sum and a count. Two parts add to another part, in any order.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Anna sends 4,000 and 2. Nina sends 10,000 and 1.",
              "voice": "Anna sends four thousand and two. Nina sends ten thousand and one.",
              "mark": ["anna", "nina"], "line": [6, 7], "move": [[AB, "msg", 0], [NB, "msg", 300]],
              "notes": [["left", "(4,000, 2)", "plain"], ["right", "(10,000, 1)", "plain"]]},
             {"say": "Ben adds them to 14,000 and 3. He divides one time at the end: 4,667.",
              "voice": "Ben adds them to fourteen thousand and three. He divides one time at the end: four thousand six hundred sixty-seven.",
              "mark": ["tray"], "line": [6, 7], "set": {"tray": {"receipts": 1, "total": "4,667"}},
              "notes": [["top", "sum and count: 4,667", "mint"]]},
             {"say": "Spark does this alone. Its plan has a step named partial average before the shuffle.",
              "mark": ["tray"], "set": {"tray": {"receipts": 1, "total": "4,667"}}},
         ]},
        # ================= part 4: why MapReduce lost, and what stayed
        {"part": 3, "title": "Spark keeps the trays on the table",
         "chips": ["MapReduce: each job to HDFS", "Spark: memory between steps", "Each job writes 3 copies to disk"],
         "show": BASE, "set": FIVE, "links": NO_STORE,
         "beats": [
             {"say": "MapReduce has a cost. Each job writes its result to HDFS, in three copies.",
              "voice": "MapReduce has a cost. Each job writes its result to H D F S, in three copies.",
              "mark": ["ben"], "move": [[AB, "write", 0, "back"], [NB, "write", 0, "back"]],
              "notes": [["top", "each job: 3 copies", "danger"]]},
             {"say": "A report of five chained jobs writes its data five times, and reads it back five times. An algorithm with 20 passes runs as 20 jobs.",
              "voice": "A report of five chained jobs writes its data five times, and reads it back five times. An algorithm with twenty passes runs as twenty jobs.",
              "mark": ["card"]},
             {"say": "Spark keeps the trays on the table between steps. In the code, the table is memory.",
              "mark": ["tray"], "notes": [["right", "data in memory", "mint"]]},
             {"say": "If a table burns, Ben counts the lost tray again from the copies of the stacks. That chain of steps is the lineage.",
              "mark": ["ben"], "set": {"tray": {"receipts": 0, "total": ""}}, "move": [[AB, "req", 0], [NB, "req", 300]],
              "notes": [["top", "lost data: rebuilt from lineage", "mint"]]},
             {"say": "The RDD paper of Spark, from twenty twelve, gives this design. So where did map, shuffle and reduce go?",
              "voice": "The R D D paper of Spark, from twenty twelve, gives this design. So where did map, shuffle and reduce go?",
              "mark": ["tray"], "set": {"tray": {"receipts": 3, "total": "5"}}},
         ]},
        {"part": 3, "title": "A Spark plan shows map, note, shuffle and reduce",
         "chips": ["`explain()` from the bottom up", "`Exchange hashpartitioning(word#6, 4)`", "Shuffle files on the local disk"],
         "show": BASE, "set": FIVE, "links": NO_STORE,
         "code": {"title": "Plan of SparkWordCountDemo", "lines": cut("box4 run_demo",
             "+- HashAggregate(keys=[word#6],",
             "     functions=[count(1)])",
             "+- Exchange hashpartitioning(word#6, 4)",
             "+- HashAggregate(keys=[word#6],",
             "     functions=[partial_count(1)])",
             "+- Generate explode(split(value#1,",
             "+- LocalTableScan [value#1]")},
         "beats": [
             {"say": "The demo counts the same three lines with the DataFrame API of Spark. Then `explain` prints the physical plan.",
              "voice": "The demo counts the same three lines with the data frame A P I of Spark. Then explain prints the physical plan.",
              "mark": ["ben"], "line": [6]},
             {"say": "Read it from the bottom up. Generate explode is the map: one row for each word.",
              "mark": ["anna", "nina"], "line": [5]},
             {"say": "Partial count is the note of each branch, the combiner. It runs on each partition.",
              "mark": ["anna"], "line": [3, 4], "move": [[AB, "msg", 0], [NB, "msg", 300]]},
             {"say": "Exchange hash partitioning is the shuffle, with four reducers. The top hash aggregate with count is the reduce.",
              "mark": ["tray"], "line": [2, 0, 1], "move": [[BT, "req", 0]]},
             {"say": "The map output also stays on the local disk. The Spark guide says that a shuffle writes many intermediate files on disk.",
              "mark": ["ben"], "notes": [["top", "shuffle files: local disk", "plain"]]},
         ]},
        # ================= part 5: object storage took the place of HDFS
        {"part": 4, "title": "The stacks move to a rented object store",
         "chips": ["S3, ADLS and GCS from 2015", "Keys, not folders", "No NameNode, no data locality"],
         "show": ALL, "set": FIVE,
         "code": {"title": "One key in the object store", "lines": cut("text",
             "payments/dt=2026-11-07/part-00000.parquet")},
         "beats": [
             {"say": "From 2015, object stores such as S3 replaced HDFS, for durability and low cost.",
              "voice": "From twenty fifteen, object stores such as S three replaced H D F S, for durability and low cost.",
              "mark": ["store"], "move": [[BS, "write", 0], [BS, "write", 400]],
              "notes": [["left", "an object store: S3", "sand"]]},
             {"say": "An object is a blob of bytes that does not change after the write. It sits under a key.",
              "mark": ["store"], "line": [0]},
             {"say": "You pay for the bytes, and you rent machines by the hour. Nobody keeps the card at the back, and data locality is gone.",
              "mark": ["store"], "dim": ["card"], "notes": [["top", "no card, no locality", "plain"]]},
             {"say": "The store has keys, not folders. One list request returns at most 1,000 keys.",
              "voice": "The store has keys, not folders. One list request returns at most one thousand keys.",
              "mark": ["store"], "dim": ["card"], "notes": [["left", "one list: 1,000 keys", "plain"]]},
             {"say": "So what happens to the old commit of Hadoop, a rename of a folder?",
              "mark": ["store"], "dim": ["card"]},
         ]},
        {"part": 4, "title": "On S3, a rename copies each object",
         "chips": ["S3A copies each object", "Not atomic, can fail partway", "Table formats: one atomic write"],
         "flat": {"svg": SEQ_RENAME},
         "beats": [
             {"say": "A Hadoop job writes its files to the folder underscore temporary.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then it renames that folder to out. The S3A connector fakes the rename: it copies each object to a new key.",
              "voice": "Then it renames that folder to out. The S three A connector fakes the rename: it copies each object to a new key.",
              "n": 3, "hi": ["m2"]},
             {"say": "A reader lists out in between, and it sees some files and not others.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The rename is not atomic, it can fail partway, and its time grows with the number of files. So a commit by rename is not safe.",
              "n": 6, "hi": ["m5"]},
             {"say": "Some gaps closed. Since December twenty twenty, S3 is strongly consistent: each read and each list sees a write.",
              "voice": "Some gaps closed. Since December twenty twenty, S three is strongly consistent: each read and each list sees a write.",
              "n": 6, "hi": ["p:S3"]},
             {"say": "In June twenty twenty-five, S3 Express One Zone got an atomic rename of one object. S3 Standard still has no atomic folder rename.",
              "voice": "In June twenty twenty-five, S three Express One Zone got an atomic rename of one object. S three Standard still has no atomic folder rename.",
              "n": 6, "hi": ["m2", "m5"]},
             {"say": "Table formats keep their own list of files, and they publish a change with one atomic write.",
              "n": 6, "hi": ["p:Job"]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "11 tests fail, then pass", "A negative hash fails one test"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box3",
             "cd labs",
             "./gradlew :bigdata:test --tests 'sfz.batch.l03.*'",
             "On the test Mac, all 11 tests failed.",
             "labs/bigdata/src/main/kotlin/sfz/batch/l03/MapReduce.kt",
             "labs/bigdata/src/main/kotlin/sfz/batch/l03/SparkWordCount.kt",
             "./gradlew :bigdata:test --tests 'sfz.batch.l03.*'",
             "All 11 tests in MapReduceTest and SparkWordCountTest pass.",
             "./gradlew :bigdata:demo ...",
             "  -Pmain=sfz.batch.l03.demo.MapReduceTraceDemoKt",
             "  -Pargs=combine",
             "shuffled: 7 records, 84 bytes")}},
         "beats": [
             {"say": "From the `labs` folder, run the lab tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "From the labs folder, run the lab tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [0, 1, 2]},
             {"say": "In `MapReduce.kt`, write map, combine, reduce, the partitioner and the shuffle.",
              "voice": "In map reduce dot K T, write map, combine, reduce, the partitioner and the shuffle.",
              "line": [3]},
             {"say": "In `SparkWordCount.kt`, write the same count with the DataFrame API.",
              "voice": "In spark word count dot K T, write the same count with the data frame A P I.",
              "line": [4]},
             {"say": "Run the tests again until all 11 pass. With the reference answer, they all passed on the test Mac.",
              "voice": "Run the tests again until all eleven pass. With the reference answer, they all passed on the test Mac.",
              "line": [5, 6]},
             {"say": "Last, run the trace demo with a combiner, and read the shuffled line: 7 records, 84 bytes.",
              "voice": "Last, run the trace demo with a combiner, and read the shuffled line: seven records, eighty-four bytes.",
              "line": [7, 8, 9, 10]},
         ]},
        {"part": 4, "title": "Next month, no receipt is lost",
         "chips": ["`Exchange` in `explain()`", "Carry the parts of a result", "No commit by rename on S3"],
         "show": ALL, "set": FIVE,
         "code": {"title": "SparkWordCountDemo.kt", "lines": cut("wcdemo box4",
             "val counts = lines",
             "  .select(explode(split(col(\"value\"),",
             "    \" \")).alias(\"word\"))",
             "  .groupBy(\"word\")",
             "  .count()",
             "counts.explain()",
             "+- Exchange hashpartitioning(word#6, 4)",
             "     functions=[partial_count(1)])")},
         "beats": [
             {"say": "Next month, a branch burns down again. Its task runs again from a copy, and no receipt is lost.",
              "mark": ["ben"], "set": {"anna": {"bad": True}}, "move": [[AB, "req", 0], [NB, "req", 300], [BT, "req", 800]],
              "notes": [["top", "no receipt lost", "mint"]]},
             {"say": "Each Spark job with a group by, a join or a distinct has a shuffle.",
              "mark": ["tray"], "line": [3, 4]},
             {"say": "In your code, call `explain` and look for `Exchange`. The partial step below it is the combiner.",
              "voice": "In your code, call explain and look for exchange. The partial step below it is the combiner.",
              "mark": ["tray"], "line": [5, 6, 7], "notes": [["top", "find Exchange in the plan", "sand"]]},
             {"say": "Look for a combiner that averages. Carry the sum and the count, and divide one time at the end.",
              "mark": ["anna", "nina"], "notes": [["left", "sum and count", "mint"]]},
             {"say": "Last, look for jobs that write to S3 and commit by a rename. Give them a committer for object stores, or a table format.",
              "voice": "Last, look for jobs that write to S three and commit by a rename. Give them a committer for object stores, or a table format.",
              "mark": ["store"], "notes": [["top", "no rename on S3", "danger"]]},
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
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "partitioning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
