#!/usr/bin/env python3
"""The story video of msg-03, "Partitions and segments on disk: retention and compaction": writes
content/story/msg-03.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg03_stage.py):
the same coffee shop, the same notebooks, shelf, store and bin, the same people, and it plays alone.

The plan:
- The place: the notebook by the till of your coffee shop, now on a busy day, with three notebooks on the counter and a shelf behind them.
- The people: Anna, the owner, writes each sale and keeps the shelf (the producer, and the cleanup of the broker). Ben and Nina read the notebooks (two consumers of one group).
- The stake: one notebook gives a group one reader at a time, and a capture must never come before its auth. Later the shelf fills up, a slow reader finds its line gone, and the card list loses quiet cards.
- Steps 1 to 3 (part 1): one log has one reader of a group and one broker; three notebooks are three partitions, each with offsets from 0; sales dealt in turn break the order of a card, so the hash of the key picks the partition; the box put card-1 in partition 2, cards 2 and 3 in partition 1, and nothing in partition 0.
- Steps 4 to 6 (part 2): a file is cut cheaply only at its end, so a partition is a chain of segments; the broker rolls the active segment (SegmentedLog.append); 400 records of 10,000 bytes in 1 MiB segments gave files 0, 104, 208 and the active 312; segment.bytes and segment.ms; the base offset and the sparse index (4,096 bytes).
- Steps 7 to 10 (part 3): retention deletes whole segments: a cap of 2,500,000 bytes made the earliest offset 104 and renamed 000.log to .deleted; retention.ms=1000 left earliest = latest = 400; a segment goes only when its newest record is too old (deleteExpired), so a quiet record can stay about 14 days; a reader behind the earliest offset gets OffsetOutOfRangeException (a sequence diagram, and the lab test).
- Steps 11 to 13 (part 4): card-status holds a state; age and keep-all both fail; cleanup.policy=compact and the log cleaner; six updates with a tombstone kept offsets 3, 4, 5 (and 6), with gaps, valueSize -1 and deleteHorizonMs; Compaction.compact of the lab in two passes; delete.retention.ms one day.
- Step 14 (part 5): closed segments copy to the remote tier (tiered storage): the settings, no plugin in Kafka, local retention -2, no compacted topics; KIP-1150 diskless topics. Not measured.
- Step 15: how to do it on your own computer. Step 16: the return.
- The first fix that fails: deal the sales to the notebooks in turn (the order of a card breaks), and throw out old lines by age (a quiet card drops out of the card list).
- The turn: the card number picks the notebook; a full notebook is closed and goes on the shelf; old lines leave one whole notebook at a time; the card list keeps a copy with the newest line of each card; closed notebooks can move to a store in another town.
- The real thing: the kafka-topics, console and perf-test boxes and their output, the segment file names, kafka-get-offsets, kafka-dump-log, SegmentedLog.append and deleteExpired, Compaction.compact, the tombstone in Java, the RetentionOnBrokerTest, in code panels.
- The cost or the limit: no order between two partitions; a record can outlive retention.ms by about a segment; the earliest offset jumps by a whole segment; compaction keeps gaps and leaves the active segment; tiered storage needs a plugin and still writes each record to the broker disks.
- The return: the next Monday the shop holds only recent notebooks. In your code, look at retention.ms, segment.ms and cleanup.policy of each topic that you own, and at auto.offset.reset.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg03_stage import STAGE, shelf, FULL, BASE, ALL, A0, A1, A2, B0, N2, SS, SB   # noqa: E402
from flat import seq                                                               # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-03"   # the lab tests, and the boxes of the retrofit run, on the test Mac
LESSON = json.loads((ROOT / "content/lessons/msg-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "log": (LAB / "solution/kotlin/sfz/msg/l03/SegmentedLog.kt").read_text(),
    "compact": (LAB / "solution/java/sfz/msg/l03/Compaction.java").read_text(),
    "broker": (LAB / "test/kotlin/sfz/msg/l03/RetentionOnBrokerTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    # the commands of the lab, as the lesson gives them (the lesson says "from the labs folder")
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + "\n".join(LESSON["sections"][0]["try"]["steps"]),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def _flat(s):
    return re.sub(r"\s+", " ", s.replace("|", " "))   # a table row of the lesson may lose its bars


def cut(where, *lines):
    """A panel: each line is cut from one of the sources `where`. Runs of spaces count as one space (the column
    padding of an output), and " ... " in a line joins two pieces of the same source line."""
    keys = where.split()
    srclines = [_flat(l) for k in keys for l in SRC.get(k, "").splitlines()]
    for l in lines:
        core = l.strip()
        core = core[2:] if core.startswith("# ") else core
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        parts = [_flat(p.strip()) for p in core.split(" ... ") if p.strip()]
        if parts and not any(all(p in sl for p in parts) for sl in srclines):
            if not (len(parts) == 1 and any(parts[0] in _flat(SRC.get(k, "")) for k in keys)):
                raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


EMPTY = {"shelf": shelf(), "p0": {"rows": 0}, "p1": {"rows": 0}, "p2": {"rows": 0}}
BUSY = {"shelf": FULL, "p0": {"rows": 0}, "p1": {"rows": 7}, "p2": {"rows": 3}}
GONE0 = shelf("-0", "104", "208", "+312")
NO_BACK = {SS: "hide", SB: "hide"}

SEQ_BEHIND = seq(["Ben", "Partition", "Anna (broker)"], [
    {"from": "Ben", "to": "Partition", "label": "fetch, in segment 0"},
    {"from": "Partition", "to": "Ben", "label": "records", "kind": "reply"},
    {"from": "Ben", "to": "Ben", "label": "away"},
    {"from": "Anna (broker)", "to": "Partition", "label": "delete segment 0"},
    {"from": "Ben", "to": "Partition", "label": "fetch, in segment 0"},
    {"from": "Partition", "to": "Ben", "label": "out of range", "kind": "reply"},
    {"from": "Ben", "to": "Ben", "label": "auto.offset.reset"},
], label="A reader behind retention: its next fetch points into a deleted segment, and it gets an out-of-range error")

STORY = {
    "slug": "msg-03", "lesson": "msg-03", "section": 0,
    "title": "Notebooks on a shelf: partitions, segments, retention and compaction",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: partitions
        {"part": 0, "title": "One notebook is too slow for a busy shop",
         "chips": ["One log for a full topic", "One reader of a group at a time", "One broker takes each write"],
         "show": BASE, "set": {**EMPTY, "p1": {"rows": 6}}, "links": NO_BACK,
         "code": {"title": "Two limits of one log", "lines": cut("text",
             "Inside a consumer group,",
             "one log has one reader at a time.",
             "Two members cannot share one position.",
             "One log is one set of files on one broker,",
             "so one broker takes each write of the topic.")},
         "beats": [
             {"say": "It is a busy day at your coffee shop. Anna writes each card sale in the notebook by the till.",
              "mark": ["anna"], "move": [[A1, "write", 0]], "notes": [["top", "the notebook: a log", "sand"]]},
             {"say": "Ben and Nina read the notebook for the ledger. In the code, they are two consumers of one group.",
              "mark": ["ben", "nina"]},
             {"say": "But in one group, one log has one reader at a time. Ben and Nina cannot share one bookmark.",
              "mark": ["ben", "nina"], "line": [0, 1, 2], "notes": [["top", "one reader at a time", "danger"]]},
             {"say": "And one log is one set of files on one broker. So one broker takes each write of the topic.",
              "mark": ["p1"], "line": [3, 4]},
             {"say": "Make a guess: how can Anna let two readers work at the same time?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "The card number picks the notebook",
         "chips": ["`--partitions 3`, and a key", "The hash of the key picks the partition", "No order between two partitions"],
         "show": BASE, "set": EMPTY, "links": NO_BACK,
         "code": {"title": "inside the kafka container", "lines": cut("box1",
             "./kafka-topics.sh --bootstrap-server $B ...",
             "  ... --topic card-auths --partitions 3",
             "printf 'card-1:auth 10.00\\n ...",
             "  | ./kafka-console-producer.sh ...",
             "  --reader-property parse.key=true ...")},
         "beats": [
             {"say": "Anna keeps three notebooks, and each reader takes one. In Kafka, each notebook is a partition of the topic.",
              "mark": ["p0", "p1", "p2"], "move": [[A0, "write", 0], [A1, "write", 300], [A2, "write", 600]],
              "notes": [["top", "a notebook: one partition", "sand"]]},
             {"say": "Each partition is a full log of its own. Its offsets start at zero, and each group keeps its own position in it.",
              "mark": ["p1"], "line": [0, 1]},
             {"say": "First, Anna deals the sales in turn. Then the capture of a card can land in another notebook than its auth.",
              "mark": ["p0", "p2"], "set": {"p0": {"rows": 1}, "p2": {"rows": 1}}, "move": [[A0, "write", 0], [A2, "write", 500]]},
             {"say": "Offset ten of one partition and offset ten of another have no order between them. A capture can come first.",
              "mark": ["nina"], "set": {"p0": {"rows": 1}, "p2": {"rows": 1}}, "notes": [["right", "capture before auth", "danger"]]},
             {"say": "So the card number picks the notebook. The producer hashes the key, and the hash picks the partition.",
              "mark": ["anna"], "line": [2, 3, 4], "move": [[A2, "write", 0]], "notes": [["top", "the key picks the partition", "mint"]]},
             {"say": "The same key always gives the same hash. So each line of one card goes to one notebook, in order.",
              "mark": ["p2"], "set": {"p2": {"rows": 2}}, "move": [[A2, "write", 0]],
              "notes": [["right", "one card, one notebook", "mint"]]},
         ]},
        {"part": 0, "title": "Card one lands in notebook two, in order",
         "chips": ["`kafka-console-consumer.sh`", "`card-1`: partition 2, offsets 0 to 2", "Partition 0 got nothing"],
         "show": BASE, "set": {**EMPTY, "p1": {"rows": 3}, "p2": {"rows": 3}}, "links": NO_BACK,
         "code": {"title": "Output of the box", "lines": cut("box1",
             "Partition:2  Offset:0  card-1  auth 10.00",
             "Partition:2  Offset:1  card-1  auth 3.20",
             "Partition:2  Offset:2  card-1  auth 1.00",
             "Partition:1  Offset:0  card-2  auth 25.00",
             "Partition:1  Offset:1  card-3  auth 7.50",
             "Partition:1  Offset:2  card-2  auth 99.00")},
         "beats": [
             {"say": "The box writes six auths for three cards to a topic with three partitions. Make a guess: where does each card go?",
              "mark": ["anna"], "move": [[A2, "write", 0], [A1, "write", 300]]},
             {"say": "On the test Mac, the three lines of `card-1` went to partition 2, in their order.",
              "voice": "On the test Mac, the three lines of card one went to partition two, in their order.",
              "mark": ["p2"], "line": [0, 1, 2], "notes": [["right", "card-1: partition 2", "plain"]]},
             {"say": "`card-2` and `card-3` both went to partition 1. Each partition counted its offsets from 0.",
              "voice": "Card two and card three both went to partition one. Each partition counted its offsets from zero.",
              "mark": ["p1"], "line": [3, 4, 5]},
             {"say": "Partition 0 got nothing. The keys are hashed, not dealt in turn.",
              "voice": "Partition zero got nothing. The keys are hashed, not dealt in turn.",
              "mark": ["p0"], "notes": [["left", "partition 0: nothing", "plain"]]},
             {"say": "The notebooks fill up all day. What does Anna do with a full notebook?",
              "mark": ["p1"], "set": {"p1": {"rows": 7}}, "move": [[A1, "write", 0]]},
         ]},
        # ================= part 2: segments
        {"part": 1, "title": "A full notebook goes on the shelf",
         "chips": ["`SegmentedLog.append` rolls", "Only the active segment grows", "A file is cut cheaply only at its end"],
         "show": BASE, "set": {**BUSY, "shelf": shelf()}, "links": NO_BACK,
         "code": {"title": "SegmentedLog.kt, append", "lines": cut("log",
             "fun append(key: String?, value: String?, ...",
             "  val rec = Rec(endOffset, key, value, ...",
             "  if (activeSegment.records.isNotEmpty()",
             "      && activeSegment.sizeBytes",
             "      + rec.sizeBytes > segmentBytes) {",
             "    segs += Segment(baseOffset = rec.offset)",
             "  activeSegment.records += rec",
             "  endOffset++")},
         "beats": [
             {"say": "Old lines must leave one day. But a file system cuts a file cheaply at its end, not at its start.",
              "mark": ["p1"]},
             {"say": "So one big file for each partition makes the delete of old lines a copy of the rest.",
              "mark": ["p1"], "notes": [["top", "one big file: a copy", "danger"]]},
             {"say": "Anna does it another way. When a notebook is full, Anna closes it, puts it on the shelf, and opens a new one.",
              "mark": ["shelf"], "set": {"shelf": shelf("0", "+104")}},
             {"say": "In Kafka, each notebook is a segment file. The broker closes the full one and opens a new one: it rolls the segment.",
              "mark": ["shelf"], "line": [2, 3, 4, 5], "set": {"shelf": shelf("0", "+104")},
              "notes": [["top", "the broker rolls the segment", "sand"]]},
             {"say": "Only the newest one, the active segment, takes new records. A closed segment never changes again.",
              "mark": ["shelf"], "line": [6, 7], "set": {"shelf": shelf("0", "+104")}},
         ]},
        {"part": 1, "title": "Four hundred sales make three closed notebooks",
         "chips": ["`segment.bytes=1048576`, the smallest", "Files 0, 104, 208, and 312 active", "A value of 1000 fails"],
         "show": BASE, "set": {**BUSY, "shelf": shelf()}, "links": NO_BACK,
         "code": {"title": "Output of the box (trimmed)", "lines": cut("box2 run_m3-configs",
             "400 records sent, ...",
             "1047488 ... 00000000000000000000.log",
             "1047488 ... 00000000000000000104.log",
             "1047488 ... 00000000000000000208.log",
             " 886336 ... 00000000000000000312.log",
             "ledger:0:400",
             "segment.bytes=1073741824",
             "segment.ms=604800000")},
         "beats": [
             {"say": "The box writes 400 records of 10,000 bytes to a topic with segments of 1 MiB. How many files do you expect?",
              "voice": "The box writes four hundred records of ten thousand bytes to a topic with segments of one mebibyte. How many files do you expect?",
              "mark": ["anna"], "line": [0], "move": [[A1, "write", 0], [A1, "write", 400]]},
             {"say": "On the test Mac, the partition had four files. Three closed files held 1,047,488 bytes each.",
              "voice": "On the test Mac, the partition had four files. Three closed files held about one mebibyte each.",
              "mark": ["shelf"], "line": [1, 2, 3], "set": {"shelf": shelf("0", "104", "208")}},
             {"say": "The active file `312` held the last 88 records. So 104 records fit in a closed segment, and the 105th rolled it.",
              "voice": "The active file, three hundred twelve, held the last eighty-eight records. So one hundred four records fit in a closed segment, and the one hundred fifth rolled it.",
              "mark": ["shelf"], "line": [4], "set": {"shelf": FULL}, "notes": [["top", "104 records a segment", "plain"]]},
             {"say": "Two settings roll a segment. `segment.bytes` defaults to 1 GiB, and `segment.ms` to 7 days.",
              "voice": "Two settings roll a segment. Segment bytes defaults to one gibibyte, and segment M S to seven days.",
              "mark": ["shelf"], "line": [6, 7], "set": {"shelf": FULL}, "notes": [["top", "1 GiB or 7 days", "plain"]]},
             {"say": "The smallest segment size that Kafka 4.4.0 accepts is 1 MiB. A value of 1000 failed.",
              "voice": "The smallest segment size that Kafka four point four accepts is one mebibyte. A value of one thousand failed.",
              "mark": ["shelf"], "set": {"shelf": FULL}},
         ]},
        {"part": 1, "title": "The number on each notebook finds a line",
         "chips": ["The base offset, 20 digits", "A sparse `.index`: one entry each 4,096 bytes", "The index points near, then a scan"],
         "show": BASE, "set": BUSY, "links": NO_BACK,
         "code": {"title": "A segment file and the index setting", "lines": cut("box2 run_m3-configs",
             "00000000000000000208.log",
             "index.interval.bytes=4096")},
         "beats": [
             {"say": "Each notebook has the number of its first line on the spine. In Kafka, that is the base offset, with zeros to twenty digits.",
              "mark": ["shelf"], "line": [0], "notes": [["top", "the base offset", "sand"]]},
             {"say": "Ben wants line 230. Anna takes the notebook with the largest number at or below 230: notebook `208`.",
              "voice": "Ben wants line two hundred thirty. Anna takes the notebook with the largest number at or below it: notebook two hundred eight.",
              "mark": ["shelf"], "move": [[B0, "req", 0]], "line": [0]},
             {"say": "Next to each log file is an index file. It maps offsets to byte positions in the log file.",
              "mark": ["shelf"]},
             {"say": "The index is sparse: one entry for each 4,096 bytes of data. So the broker finds the nearest entry and reads forward a short way.",
              "voice": "The index is sparse: one entry for each four thousand ninety-six bytes of data. So the broker finds the nearest entry and reads forward a short way.",
              "mark": ["shelf"], "line": [1], "notes": [["top", "a sparse index", "plain"]]},
             {"say": "A time index maps times to offsets in the same way. Now the shelf is full, so how do old lines leave?",
              "mark": ["shelf"]},
         ]},
        # ================= part 3: retention
        {"part": 2, "title": "Old lines leave one notebook at a time",
         "chips": ["`retention.bytes=2500000`", "Segment 0 goes; earliest jumps to 104", "A lazy delete: `.log.deleted`"],
         "show": ALL, "set": BUSY, "links": {SS: "hide"},
         "code": {"title": "inside the kafka container", "lines": cut("box3",
             "./kafka-configs.sh ... --alter ...",
             "  --add-config retention.bytes=2500000",
             "./kafka-get-offsets.sh ... --time earliest",
             "ledger:0:104",
             "00000000000000000000.log.deleted",
             "00000000000000000104.log",
             "00000000000000000208.log",
             "00000000000000000312.log")},
         "beats": [
             {"say": "Each Monday, Anna throws out whole notebooks, never single lines. In Kafka, that is retention.",
              "mark": ["anna"], "notes": [["top", "deletes files, not records", "sand"]]},
             {"say": "A topic with the default cleanup policy has two limits. `retention.ms` caps the age, and `retention.bytes` caps the size.",
              "voice": "A topic with the default cleanup policy has two limits. Retention M S caps the age, and retention bytes caps the size.",
              "mark": ["shelf"]},
             {"say": "The box caps the partition at 2,500,000 bytes. Make a guess: what is the earliest offset after the next check?",
              "voice": "The box caps the partition at two million five hundred thousand bytes. Make a guess: what is the earliest offset after the next check?",
              "mark": ["shelf"], "line": [0, 1]},
             {"say": "It was 104. The broker deleted the whole first segment, and the earliest offset jumped by 104 records.",
              "voice": "It was one hundred four. The broker deleted the whole first segment, and the earliest offset jumped by one hundred four records.",
              "mark": ["bin"], "line": [2, 3], "set": {"shelf": GONE0}, "move": [[SB, "empty", 0]],
              "notes": [["right", "earliest offset: 104", "danger"]]},
             {"say": "The file first gets the end `.deleted`. The broker removes it after `file.delete.delay.ms`, sixty seconds by default.",
              "voice": "The file first gets the end dot deleted. The broker removes it after the file delete delay, sixty seconds by default.",
              "mark": ["shelf"], "line": [4], "set": {"shelf": GONE0}, "notes": [["top", "a lazy delete", "plain"]]},
             {"say": "A second delete leaves less than the cap, so the broker stopped there. Three notebooks stay.",
              "mark": ["shelf"], "line": [5, 6, 7], "set": {"shelf": GONE0}},
         ]},
        {"part": 2, "title": "Everything expires, and the next offset is still 400",
         "chips": ["`retention.ms=1000`", "A new, empty `...400.log`", "Earliest and latest: both 400"],
         "show": ALL, "set": {**BUSY, "shelf": GONE0}, "links": {SS: "hide"},
         "code": {"title": "Output of the second block", "lines": cut("box3",
             "  --add-config retention.ms=1000",
             "ledger:0:400",
             "ledger:0:400",
             "00000000000000000104.log.deleted",
             "00000000000000000208.log.deleted",
             "00000000000000000312.log.deleted",
             "00000000000000000400.log")},
         "beats": [
             {"say": "Then the box sets `retention.ms` to 1000. Now each record is older than one second.",
              "voice": "Then the box sets retention M S to one thousand. Now each record is older than one second.",
              "mark": ["anna"], "line": [0]},
             {"say": "The broker rolled a new, empty file `...400.log`, and it deleted the rest.",
              "voice": "The broker rolled a new, empty file, four hundred dot log, and it deleted the rest.",
              "mark": ["bin"], "line": [3, 4, 5, 6], "set": {"shelf": shelf("-104", "-208", "-312", "+400")},
              "move": [[SB, "empty", 0], [SB, "empty", 500]]},
             {"say": "The earliest and the latest offsets were both 400. The partition is empty, and the next record still gets offset 400.",
              "voice": "The earliest and the latest offsets were both four hundred. The partition is empty, and the next record still gets offset four hundred.",
              "mark": ["shelf"], "line": [1, 2], "set": {"shelf": shelf("-104", "-208", "-312", "+400")},
              "notes": [["top", "offsets keep counting", "plain"]]},
             {"say": "The broker log gave the reason: a breach based on the largest record timestamp. Why the largest?",
              "mark": ["shelf"], "set": {"shelf": shelf("-104", "-208", "-312", "+400")}},
         ]},
        {"part": 2, "title": "A quiet line can stay about fourteen days",
         "chips": ["`deleteExpired`: the newest record decides", "`segment.ms` 7 days, then 7 more", "Retention is not exact"],
         "show": ALL, "set": BUSY, "links": {SS: "hide"},
         "callout": ["warn", "Rule", "Retention deletes whole files, so a record can outlive retention.ms."],
         "code": {"title": "SegmentedLog.kt, deleteExpired", "lines": cut("log",
             "while (deleted < segs.size) {",
             "  val seg = segs[deleted]",
             "  val expired = seg.records.isNotEmpty()",
             "    && nowMs - seg.maxTimestampMs",
             "    > retentionMs",
             "  if (!expired) break",
             "  deleted++",
             "repeat(deleted) { segs.removeAt(0) }")},
         "beats": [
             {"say": "A segment goes only when each record in it can go. That means its newest record must be too old.",
              "mark": ["shelf"], "line": [2, 3, 4]},
             {"say": "In the lab, the sweep starts at the oldest segment. It stops at the first one that has not expired.",
              "mark": ["shelf"], "line": [0, 1, 5, 6]},
             {"say": "Then whole segments go. Old records that share a file with a new record stay, and a reader can still get them.",
              "mark": ["shelf"], "line": [7], "set": {"shelf": GONE0}, "move": [[SB, "empty", 0]]},
             {"say": "Now make a guess: with the defaults, how long can a record stay on a quiet topic?",
              "mark": ["shelf"], "set": {"shelf": GONE0}},
             {"say": "The segment rolls only after `segment.ms`, 7 days. Then it waits 7 more days, so a record can stay about 14 days.",
              "voice": "The segment rolls only after segment M S, seven days. Then it waits seven more days, so a record can stay about fourteen days.",
              "mark": ["shelf"], "set": {"shelf": GONE0}, "notes": [["top", "about 14 days", "danger"]]},
             {"say": "If the limit must hold closely, for example for privacy, set `segment.ms` lower, for example 6 hours.",
              "voice": "If the limit must hold closely, for example for privacy, set segment M S lower, for example six hours.",
              "mark": ["anna"], "set": {"shelf": GONE0}, "notes": [["top", "lower segment.ms", "mint"]]},
         ]},
        {"part": 2, "title": "A slow reader finds its notebook in the bin",
         "chips": ["`auto.offset.reset=none`", "`OffsetOutOfRangeException`", "The reader decides where to restart"],
         "flat": {"svg": SEQ_BEHIND},
         "beats": [
             {"say": "Ben reads a line in the first notebook. Then Ben goes away for a while.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "While Ben is away, retention deletes the first segment.",
              "n": 4, "hi": ["m3"]},
             {"say": "Ben comes back and asks for the next line. That offset is now below the earliest offset of the partition.",
              "n": 5, "hi": ["m4"]},
             {"say": "The broker answers with an out-of-range error. In the lab test, a consumer with no reset policy got that exception.",
              "n": 6, "hi": ["m5"]},
             {"say": "The setting `auto.offset.reset` decides the next step. Either way, the deleted lines are gone for Ben.",
              "voice": "The setting auto offset reset decides the next step. Either way, the deleted lines are gone for Ben.",
              "n": 7, "hi": ["m6"]},
         ]},
        # ================= part 4: compaction
        {"part": 3, "title": "Age is wrong for the list of cards",
         "chips": ["`cleanup.policy=compact`", "The log cleaner copies closed segments", "Keep all: years of history"],
         "show": ALL, "set": {**BUSY, "shelf": shelf("0", "+")}, "links": {SS: "hide"},
         "code": {"title": "inside the kafka container", "lines": cut("box4",
             "./kafka-topics.sh ... --topic card-status \\",
             "  --config cleanup.policy=compact ...",
             "  --config segment.ms=5000 ...",
             "printf 'card-1:active\\ncard-2:active ...",
             "  ... --reader-property null.marker=NULL")},
         "beats": [
             {"say": "Nina keeps a second list: the status of each card, active, frozen or closed. In Kafka, it is the topic `card-status`.",
              "voice": "Nina keeps a second list: the status of each card, active, frozen or closed. In Kafka, it is the topic card status.",
              "mark": ["nina"], "notes": [["top", "card-status: a state", "sand"]]},
             {"say": "Programs read it from the start to build a map from card to status.",
              "mark": ["nina"], "move": [[N2, "req", 0]]},
             {"say": "Retention by age is wrong here. A card with no change for three weeks drops out after 7 days.",
              "voice": "Retention by age is wrong here. A card with no change for three weeks drops out after seven days.",
              "mark": ["bin"], "notes": [["right", "a quiet card is lost", "danger"]]},
             {"say": "To keep everything is wrong too. A rebuild then reads years of history to keep one line for each card.",
              "mark": ["shelf"]},
             {"say": "So Anna copies a closed notebook with only the newest line of each card. In Kafka, that is compaction.",
              "mark": ["shelf"], "line": [0, 1], "set": {"shelf": shelf("~0", "+")}, "notes": [["top", "compaction", "sand"]]},
             {"say": "The log cleaner, a background job of the broker, does the copy. It starts when half of the partition is uncleaned data.",
              "mark": ["shelf"], "set": {"shelf": shelf("~0", "+")}},
         ]},
        {"part": 3, "title": "The copy keeps each card's newest line",
         "chips": ["`kafka-dump-log.sh`", "Offsets 3, 4, 5 stay with their numbers", "The active segment is never cleaned"],
         "show": ALL, "set": {**BUSY, "shelf": shelf("~0", "+")}, "links": {SS: "hide"},
         "code": {"title": "Output of the box", "lines": cut("box4",
             "Offset:3  card-3  active",
             "Offset:4  card-1  active",
             "Offset:5  card-2  null",
             "Offset:6  card-4  active",
             "baseOffset: 0 lastOffset: 5 count: 3 ...",
             "deleteHorizonMs: OptionalLong[1797874216009]",
             "offset: 5 ... valueSize: -1 ... card-2")},
         "beats": [
             {"say": "The box writes six updates for three cards. The last one has a null value for `card-2`: a tombstone.",
              "voice": "The box writes six updates for three cards. The last one has a null value for card two: a tombstone.",
              "mark": ["anna"], "move": [[A1, "write", 0]]},
             {"say": "A tombstone deletes a key. Make a guess: which offsets stay after the cleaner?",
              "mark": ["shelf"]},
             {"say": "Offsets 0, 1 and 2 were gone. A later record of the same card replaced each one.",
              "voice": "Offsets zero, one and two were gone. A later record of the same card replaced each one.",
              "mark": ["shelf"], "line": [0, 1, 2]},
             {"say": "Offsets 3, 4 and 5 stayed, with their old numbers. So a compacted partition has gaps, and the order does not change.",
              "voice": "Offsets three, four and five stayed, with their old numbers. So a compacted partition has gaps, and the order does not change.",
              "mark": ["shelf"], "line": [0, 1, 2], "notes": [["top", "kept: 3, 4, 5", "mint"]]},
             {"say": "Offset 6 is in the active segment. The cleaner never touches the active segment.",
              "voice": "Offset six is in the active segment. The cleaner never touches the active segment.",
              "mark": ["shelf"], "line": [3]},
             {"say": "In the dump, the tombstone has a value size of minus one. Its batch has a delete horizon one day later.",
              "mark": ["shelf"], "line": [4, 5, 6], "notes": [["top", "valueSize: -1", "plain"]]},
         ]},
        {"part": 3, "title": "Two passes find the last line of each card",
         "chips": ["`Compaction.compact`", "A tombstone stays one day", "Then the key is gone for good"],
         "show": ALL, "set": {**BUSY, "shelf": shelf("~0", "+")}, "links": {SS: "hide"},
         "callout": ["insight", "Rule", "Compact a topic that holds a state, and delete a key with a tombstone."],
         "code": {"title": "Compaction.java", "lines": cut("compact",
             "for (Rec r : closed) {",
             "  lastOffset.put(r.getKey(), r.getOffset());",
             "for (Rec r : closed) {",
             "  if (r.getOffset() != ... ) continue;",
             "  boolean tombstone = r.getValue() == null;",
             "  if (tombstone && nowMs",
             "      - r.getTimestampMs()",
             "      > deleteRetentionMs) continue;")},
         "beats": [
             {"say": "In the lab, the cleaner is two passes. The first pass keeps the last offset of each key in a map.",
              "mark": ["shelf"], "line": [0, 1]},
             {"say": "The second pass copies only those records, in their old order, and never changes an offset.",
              "mark": ["shelf"]},
             {"say": "The producer writes a tombstone: `new ProducerRecord<>(\"card-status\", \"card-2\", null)`.",
              "voice": "The producer writes a tombstone: a record for card status, with the key card two and a null value.",
              "mark": ["anna"], "line": [4]},
             {"say": "The cleaner keeps a tombstone for `delete.retention.ms`, one day by default. A reader in that time sees the delete.",
              "voice": "The cleaner keeps a tombstone for the delete retention, one day by default. A reader in that time sees the delete.",
              "mark": ["nina"], "line": [5, 6, 7], "notes": [["top", "a tombstone: one day", "plain"]]},
             {"say": "After that day, the key is gone for good. A closed notebook never changes, so where else can it go?",
              "mark": ["shelf"], "set": {"shelf": FULL}},
         ]},
        # ================= part 5: tiered storage
        {"part": 4, "title": "Closed notebooks move to a store in another town",
         "chips": ["`remote.storage.enable`, and a plugin", "Closed segments copy; the active one stays", "Not measured: no plugin in the lab"],
         "show": ALL, "set": BUSY, "links": {SB: "hide"},
         "code": {"title": "The defaults on the test Mac", "lines": cut("run_m3-configs",
             "remote.storage.enable=false",
             "local.retention.ms=-2",
             "local.retention.bytes=-2",
             "retention.ms=604800000")},
         "beats": [
             {"say": "A closed notebook never changes, so a copy can go to a store in another town. In Kafka, that is tiered storage.",
              "mark": ["store"], "set": {"shelf": shelf(">0", ">104", "208", "+312"), "store": {"rolls": 2}},
              "move": [[SS, "msg", 0], [SS, "msg", 500]], "notes": [["top", "the remote tier: S3", "sand"]]},
             {"say": "This part comes from the Kafka docs, not from a run. Kafka gives no plugin for a store, and the lab has none.",
              "mark": ["store"], "set": {"shelf": shelf(">0", ">104", "208", "+312"), "store": {"rolls": 2}},
              "notes": [["top", "not measured", "danger"]]},
             {"say": "The broker turns it on, and so does each topic. On the test Mac, `remote.storage.enable` was false.",
              "voice": "The broker turns it on, and so does each topic. On the test Mac, remote storage enable was false.",
              "mark": ["store"], "line": [0], "set": {"shelf": shelf(">0", ">104", "208", "+312"), "store": {"rolls": 2}}},
             {"say": "Local retention says how much stays on the broker disk. `retention.ms` still decides when a record is gone from both.",
              "voice": "Local retention says how much stays on the broker disk. Retention M S still decides when a record is gone from both.",
              "mark": ["shelf"], "line": [1, 2, 3], "set": {"shelf": shelf("<0", ">104", "208", "+312"), "store": {"rolls": 2}}},
             {"say": "An old offset comes back from the store. The active segment stays home, and compacted topics cannot use the store.",
              "mark": ["ben"], "set": {"shelf": shelf("<0", ">104", "208", "+312"), "store": {"rolls": 2}},
              "move": [[SS, "msg", 0, "back"]]},
             {"say": "Each write still goes to the broker disks. A diskless topic, accepted as KIP-1150, keeps even new data in the store.",
              "voice": "Each write still goes to the broker disks. A diskless topic, accepted as K I P one thousand one hundred fifty, keeps even new data in the store.",
              "mark": ["store"], "set": {"shelf": shelf("<0", "<104", ">208", "+312"), "store": {"rolls": 3}},
              "notes": [["top", "KIP-1150: no release named", "plain"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and Docker", "14 of 16 fail, then 16 pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub run_solution",
             "cd labs",
             "docker compose -f env/kafka.yml up -d --wait",
             "docker compose -f env/kafka.yml exec kafka bash",
             "./gradlew :kafka:test --tests 'sfz.msg.l03.*'",
             "16 tests completed, 14 failed",
             "... retention deletes whole 1 MiB segments, ... PASSED",
             "kafka/src/main/kotlin/sfz/msg/l03/SegmentedLog.kt",
             "kafka/src/main/java/sfz/msg/l03/Compaction.java",
             "SegmentedLogTest > a segment rolls only ... PASSED",
             "CompactionTest > a young tombstone stays ... PASSED",
             "BUILD SUCCESSFUL in 5s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the Kafka broker with Docker, and open a shell for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start the Kafka broker with Docker, and open a shell for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, 14 of the 16 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, fourteen of the sixteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Two tests passed with no code from you. They show a real broker that deletes whole segments.",
              "line": [5]},
             {"say": "Write `append` and `deleteExpired` in `SegmentedLog.kt`. Then write `compact` in `Compaction.java`.",
              "voice": "Write append and delete expired in segmented log dot K T. Then write compact in compaction dot java.",
              "line": [6, 7]},
             {"say": "With the reference answer, all 16 tests passed in 5 seconds.",
              "voice": "With the reference answer, all sixteen tests passed in five seconds.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "Back at the shop, only recent notebooks stay",
         "chips": ["Partitions, segments, a cleanup policy", "Delete by age, or compact by key", "A reader behind retention loses data"],
         "show": ALL, "set": {**BUSY, "p0": {"rows": 2}, "shelf": shelf("<0", ">104", "208", "+312"), "store": {"rolls": 2}},
         "code": {"title": "What to check on your topics", "lines": cut("text",
             "retention.ms",
             "segment.ms",
             "cleanup.policy",
             "auto.offset.reset")},
         "beats": [
             {"say": "The next Monday, the lines of each card go to one notebook, and Ben and Nina read side by side.",
              "mark": ["ben", "nina"], "move": [[A0, "write", 0], [A2, "write", 300], [B0, "req", 900], [N2, "req", 1100]]},
             {"say": "Full notebooks wait on the shelf, and old ones leave whole. The card list keeps the newest line of each card.",
              "mark": ["shelf"], "notes": [["top", "only recent notebooks", "mint"]]},
             {"say": "In your code, check three settings of each topic: `retention.ms`, `segment.ms` and `cleanup.policy`.",
              "voice": "In your code, check three settings of each topic: retention M S, segment M S and the cleanup policy.",
              "mark": ["shelf"], "line": [0, 1, 2]},
             {"say": "A topic that holds a state needs compaction. Which of your topics holds a state?",
              "mark": ["nina"], "line": [2], "notes": [["top", "delete by age, or compact?", "sand"]]},
             {"say": "And a consumer that falls behind retention loses data. Check its `auto.offset.reset`.",
              "voice": "And a consumer that falls behind retention loses data. Check its auto offset reset.",
              "mark": ["ben"], "line": [3]},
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
                if w.lower() not in {"morning", "nothing", "thing", "setting", "everything"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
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
    out = ROOT / "content/story/msg-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
