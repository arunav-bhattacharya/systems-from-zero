"""Lesson store-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store01.py

The running example: a small store of card payments, keys such as `auth:1` and `auth:9001` with the statuses
PENDING, AUTHORIZED and CAPTURED, the data of the lab (labs/internals/src/test/kotlin/sfz/store/l01/LogStoreTest.kt).
Each number and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the
text names. The runs are listed in brief/retrofit/store-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :internals:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def code(lang, title, src):
    """The commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


FSYNC_DEMO = f"{lab}/demo/kotlin/sfz/store/l01/demo/FsyncDemo.kt"
PG = "https://www.postgresql.org/docs/18/"
BITCASK = "https://riak.com/assets/bitcask-intro.pdf"
JDK_MAC = "https://github.com/openjdk/jdk/blob/master/src/java.base/macosx/native/libnio/ch/FileDispatcherImpl.c"
JDK_UNIX = "https://github.com/openjdk/jdk/blob/master/src/java.base/unix/native/libnio/ch/UnixFileDispatcherImpl.c"

# ------------------------------------------------------------------ part 1
S0 = """Call `force` after `write` and before you reply OK. `write` returns when the bytes are in memory. Only `force` waits for the drive.

The example of this lesson is a small store for card payments. Each payment has a key, such as `auth:9001`, and a status, such as `AUTHORIZED` or `CAPTURED`. The store appends one record for each change to the end of one file. Then it replies OK to the card reader.

`FileChannel.write` copies the bytes into the page cache, the copy of file data that the kernel keeps in RAM. The kernel writes that page to the drive later. If the power fails first, the payment is gone, and the card reader already showed Approved.

`FileChannel.force` returns when the drive reports the bytes stored. The OpenJDK source shows the system call under it:

- On Linux, `force(false)` calls `fdatasync`, and `force(true)` calls `fsync`.
- On macOS, `force` calls `fcntl(F_FULLFSYNC)`, which also empties the write cache inside the drive.

A write is durable when `force` returns: a power cut can no longer lose it. The price is time. `FsyncDemo` appends 1,000 records of 100 bytes. On the test Mac, an Apple M2 Max with JDK 25, three runs gave:

1. Write only: 6.0 to 6.5 ms for the 1,000 records.
2. A force after each record: 4,075 to 5,237 ms, so one force took about 4 ms.
3. A force after each 50 records: 81 to 113 ms.

So one thread that forces each record makes about 200 to 250 records durable in a second.

Group commit shares one force. Several requests write, one force makes each byte before it durable, and then each request gets its reply. A batch of 50 needs 20 forces in place of 1,000. PostgreSQL does the same with its log.

Next action: run `FsyncDemo`, and write the time that you expect for line 2 before you read it."""

FORCE_ROWS = [("write only", 6.4, "6.4 ms", "stone"),
              ("force every 200", 25.2, "25 ms", "lilac"),
              ("force every 50", 85.4, "85 ms", "lilac"),
              ("force every 10", 419.0, "419 ms", "lilac"),
              ("force each record", 4255.3, "4,255 ms", "lilac")]
FIG0 = figure(
    "The time follows the number of forces",
    "Time to append 1,000 records of 100 bytes, the middle run of three for each way.",
    bars(FORCE_ROWS, 4300, "Bar chart: time to append 1,000 records. Write only 6.4 ms, a force every 200 records 25 ms, "
         "every 50 records 85 ms, every 10 records 419 ms, a force after each record 4,255 ms.", 4),
    bars(FORCE_ROWS, 4300, "Bar chart: write only 6.4 ms, a force every 200 records 25 ms, every 50 records 85 ms, "
         "every 10 records 419 ms, a force after each record 4,255 ms.", 4, wide=False),
    "`FsyncDemo` on the test Mac (Apple M2 Max, macOS, JDK 25), with `val batch` set to 10, 50 and 200. "
    "The times change with the drive and with the load of the computer.")

# ------------------------------------------------------------------ part 2 (the video "log-store" sits here)
S1 = """Append each change to the end of the file, and keep a hash map in memory from each key to its newest value. Then a read is one map lookup and one read of the drive.

Why not something simpler? A scan reads the file from the start and keeps the last value of the key. With a million records of about 40 bytes, each lookup reads 40 MB, and the file grows with each payment. An update in place gives each key a fixed spot. That fails when `CAPTURED` (8 bytes) replaces `PENDING` (7 bytes), and a crash in the middle of an overwrite leaves half of each value.

Bitcask, the storage engine that Basho wrote for the Riak database, appends. The paper by Sheehy and Smith (2010) gives the design:

1. One file takes all writes, and only at its end: an append-only log.
2. A `put` appends a record with a header, the key and the value.
3. The keydir, a hash table in memory, maps each key to the file, the offset and the size of its newest record.
4. A delete appends a tombstone, a record that marks the key as gone.

The paper says that a read never needs more than one disk seek. Look the key up in the keydir, and read the bytes at that offset.

The figure shows the file of the lab after three puts. `auth:1` has two records, and the keydir points at the newer one, at byte 92. The record at byte 0 stays in the file, and nothing points at it. Those are dead bytes. A key that is not in the keydir costs no read at all. The lab test `get does exactly one read, and a missing key does none` counts the reads.

The keydir lives in RAM, so a restart loses it. The store rebuilds it from the file, which is the truth.

PostgreSQL also appends first. Each change goes to its write-ahead log (WAL) before the table pages, and a position in the WAL is a byte offset, the LSN.

Next action: run the box, and read the two records that one INSERT appends to the WAL."""


def log_wide():
    s = Svg(700, 196, "The file data.log with three records: auth:1 PENDING at offset 0, dead; auth:2 PENDING at offset 33; "
                      "auth:1 CAPTURED at offset 66, the newest. The keydir in RAM points auth:2 at byte 59, 7 bytes, "
                      "and auth:1 at byte 92, 8 bytes.")
    s.text(350, 18, "data.log on the drive, 100 bytes", "cap mute")
    for x, (t, sub, hue) in zip((45, 255, 465), [("auth:1 = PENDING", "offset 0, dead", "stone"),
                                                 ("auth:2 = PENDING", "offset 33", "lilac"),
                                                 ("auth:1 = CAPTURED", "offset 66, newest", "acc")]):
        s.card(x, 30, 190, 52, t, hue, sub=sub)
    s.text(140, 160, "keydir in RAM", "lbl")
    for x, (t, sub) in zip((255, 465), [("auth:2", "byte 59, 7 bytes"), ("auth:1", "byte 92, 8 bytes")]):
        s.card(x, 132, 190, 52, t, "butter", sub=sub)
        s.line(x + 95, 128, x + 95, 90, "ln", True)
    return s.svg()


def log_phone():
    s = Svg(340, 212, "The file data.log with three records: auth:1 PENDING at offset 0, dead; auth:2 PENDING at offset 33; "
                      "auth:1 CAPTURED at offset 66. The keydir points auth:2 at byte 59 and auth:1 at byte 92.")
    s.text(85, 18, "data.log", "cap mute")
    s.text(265, 18, "keydir in RAM", "cap mute")
    for i, (t, sub, hue) in enumerate([("PENDING", "auth:1 at 0, dead", "stone"),
                                       ("PENDING", "auth:2 at 33", "lilac"),
                                       ("CAPTURED", "auth:1 at 66", "acc")]):
        s.card(10, 30 + i * 60, 160, 50, t, hue, sub=sub)
    for i, (t, sub) in [(1, ("byte 59", "auth:2, 7 bytes")), (2, ("byte 92", "auth:1, 8 bytes"))]:
        y = 30 + i * 60
        s.card(200, y, 130, 50, t, "butter", sub=sub)
        s.line(196, y + 25, 178, y + 25, "ln", True)
    return s.svg()


FIG1 = figure(
    "The keydir points at the newest record only",
    "The file of the lab after three puts, with the byte offset of each record, and the keydir in memory.",
    log_wide(), log_phone(),
    "Offsets from the record layout of `LogFormat.kt`: a 20-byte header, then the key, then the value. "
    "`get(\"auth:1\")` reads the 8 bytes at byte 92 and nothing else.")

TRY1 = code("postgresql", "psql", r"""
CREATE TABLE auth_log (id bigint, card text, status text);
INSERT INTO auth_log VALUES (1, 'card-4242', 'AUTHORIZED');

SELECT pg_current_wal_lsn() AS before \gset
INSERT INTO auth_log VALUES (2, 'card-4242', 'CAPTURED');
SELECT pg_current_wal_lsn() AS after \gset
SELECT :'before' AS before, :'after' AS after, pg_wal_lsn_diff(:'after', :'before') AS bytes;
\setenv B :before
\setenv E :after
\! pg_waldump -p /var/lib/postgresql/18/docker/pg_wal -s $B -e $E
""")

# ------------------------------------------------------------------ part 3
S2 = """After a crash, read the file from byte 0, check each record, and cut the file off at the first record that fails. A crash can tear only the last record, because each earlier `put` forced its record before it returned.

A torn tail is that last record, cut short by the crash. The scan finds it with three checks:

1. Fewer than 20 bytes are left. The header is torn: stop.
2. A size in the header is negative, or longer than the rest of the file. Stop.
3. The CRC-32C of the record does not match the stored one. Stop.

Why the second and third checks? A torn header can hold any bytes. A key size of 2,147,483,647 makes a scan with no checks try to read 2 GB. Bytes can also be present and wrong: a value with one changed byte has sizes that fit. The CRC-32C is a 32-bit checksum of each byte after the CRC field. The lab stores it in the first 4 bytes of each record.

At the first failed check, the store truncates the file to the end of the last good record. Do not skip this step. Without it, the next `put` lands after the garbage, and the next restart stops at the garbage again and loses that `put`. The lab test `recovery truncates the torn tail so the next put survives the next restart` checks it.

Is the dropped record a loss? No. Its `put` never returned, so the card reader got no OK. The reader gets a timeout and sends the payment again with the same idempotency key, the slip number of the coffee counter. A crash can lose a payment that the reader saw fail, never one that it saw succeed.

PostgreSQL finds the end of its WAL in the same way. The PostgreSQL 18 docs say that each WAL record has a CRC-32C, checked in crash recovery. On the test Mac, after `SIGKILL`, recovery stopped at a record of length 0, and each committed row was still there.

Next action: insert 1,000 rows with the box, kill the server, and count the rows again."""

FIG2 = figure(
    "Three checks decide where the log ends",
    "One record of the scan, from left to right. The first check that fails ends the log there.",
    flow("Flow in four stages: is a whole header of 20 bytes left; do the sizes fit the file; does the CRC-32C match; "
         "then apply the record to the keydir. A no at any check stops the scan and truncates the file there.",
         [("header whole?", "no: truncate here", "lilac"), ("sizes fit?", "no: truncate here", "lilac"),
          ("CRC matches?", "no: truncate here", "acc"), ("apply record", "then the next one", "mint")]),
    flow("Flow: header whole, sizes fit, CRC matches, then apply the record. A no at any check truncates the file there.",
         [("header whole?", "no: truncate here", "lilac"), ("sizes fit?", "no: truncate here", "lilac"),
          ("CRC matches?", "no: truncate here", "acc"), ("apply record", "then the next one", "mint")], wide=False),
    "The checks of `recover` in the lab. The test `recovery drops a torn last record wherever the crash cut it` "
    "cuts the last record at each byte.")

TRY2 = code("bash", "terminal, in labs/", """
docker compose -f env/postgres.yml exec db psql -U sfz -c "INSERT INTO auth_log SELECT g, 'card-' || g, 'AUTHORIZED' FROM generate_series(3, 1002) g;" -c "SELECT count(*) FROM auth_log;"
docker compose -f env/postgres.yml kill -s SIGKILL db
docker compose -f env/postgres.yml up -d --wait
docker compose -f env/postgres.yml logs db | grep -E 'not properly|redo (starts|done)|invalid'
docker compose -f env/postgres.yml exec db psql -U sfz -c "SELECT count(*) FROM auth_log;"
""")

# ------------------------------------------------------------------ part 4
S3 = """Merge the file when dead records fill it. Write one record for each live key to a new file, force it, and rename it over the old file.

The lab test of the merge updates 10 card balances 100 times each. That gives 1,000 records and a file of 35,920 bytes, for 370 bytes of live data. File size divided by live data is the space amplification: here about 97. The numbers come from the record layout of the lab, and the test asserts the 370 bytes after the merge.

Why not move the live records down over the dead ones, inside the same file? A crash in the middle destroys records that are not moved yet. The merge never changes the old file until the new file is complete:

1. Read the keydir, and write the newest value of each key to `data.log.merge`.
2. Force the new file.
3. Rename it over `data.log` with `ATOMIC_MOVE`. After a crash, you find the old file or the new file, never half of each.
4. Open the new file, and set the keydir to the new offsets.

A tombstone goes away in the merge too, because no older record of its key is left.

Real Bitcask does more, the paper says. It closes the active file at a size limit and starts a new one, so a closed file never changes again. The merge reads only closed files, and it writes a hint file next to each new data file. A hint file holds each key with the position and size of its value. So a restart builds the keydir without a read of each value.

A merge writes each live value again. Bytes that the drive writes, divided by bytes that the program asked to write, is the write amplification. Merge often, and the file stays small and the drive writes more. Merge seldom, and you get the opposite.

This design keeps each key in RAM, and a hash map has no order. So "each payment of card 4242 between 9:00 and 10:00" reads each key. The B+tree and the LSM tree keep their keys in order.

Next action: open the merge test in `LogStoreTest.kt`, and find the line that checks the 370 bytes."""


def merge_panel(after):
    def draw(s, x, y):
        for k, (t, sub) in enumerate([("round 1", "dead"), ("98 more", "dead"), ("round 100", "live")]):
            cx = x + 10 + k * 104
            if after and k < 2:
                s.text(cx + 48, y + 30, "gone", "cap mute")
            else:
                s.card(cx, y + 6, 96, 46, t, "lilac" if k == 2 else "stone", sub=sub)
        s.card(x + 60, y + 78, 200, 40, "370 bytes" if after else "35,920 bytes", "acc" if after else "stone")
    return draw


L3 = ("Two versions of the lab file. Before the merge, each of the 10 keys has 100 records: round 1, 98 more, and round 100, "
      "the only live one, and the file is 35,920 bytes. After the merge, only the round 100 record of each key is left, and "
      "the file is 370 bytes.")
V3 = [("Before the merge", merge_panel(False)), ("After the merge", merge_panel(True))]
FIG3 = figure(
    "A merge keeps one record for each live key",
    "The records of one key in the lab file, and the size of the full file of 10 keys.",
    compare(L3, 126, *V3), compare(L3, 126, *V3, wide=False),
    "Sizes from the record layout of `LogFormat.kt`. The merge test of the lab asserts the 370 bytes after the merge.")

# ------------------------------------------------------------------ the record
L = {
 "id": "store-01",
 "format": 2,
 "title": "Bytes, pages and durability: a log-structured store",
 "minutes": 55,
 "goal": "By the end, you can say when a saved write is on the drive. You can build a store that appends to one file, finds each key through a map in memory, and survives a torn last record.",
 "before": [
  {"id": "found-01", "idea": "The log of payments is the truth, and an index or a cache is derived data that you can build again from it."},
  {"id": "os-09", "idea": "`write` puts the bytes in the page cache, and only `fsync` waits until the drive stores them."}
 ],
 "warmup": {
  "q": "`FsyncDemo` appends 1,000 records of 100 bytes and calls `force` after each record. On an Apple M2 Max, how long does that take?",
  "options": ["About 6 ms, the same as with no force",
              "About 4 seconds",
              "About 85 ms",
              "About 40 seconds"],
  "answer": 1,
  "why": "On the test Mac, three runs took 4,075 to 5,237 ms: about 4 ms for each force. Write only took 6.0 to 6.5 ms, and a force after each 50 records took 81 to 113 ms. The time follows the number of forces, not the number of bytes."
 },
 "sections": [
  {"h": "Force before you reply", "body": S0, "figure": FIG0,
   "refs": [{"title": "OpenJDK source: FileDispatcherImpl.c for macOS (F_FULLFSYNC)", "url": JDK_MAC, "kind": "read"},
            {"title": "OpenJDK source: UnixFileDispatcherImpl.c (fdatasync and fsync)", "url": JDK_UNIX, "kind": "read"}],
   "try": {"title": "Time write against force", "minutes": 4,
    "steps": ["Write the time that you expect for 1,000 forced records, if one force takes 4 ms.",
              "From the `labs` folder, run the demo with the command of the box.",
              "Set `val batch = 10`, run it again, and then try `200`. Read the third line."],
    "code": kt(FSYNC_DEMO, "sfz.store.l01.demo.FsyncDemoKt"),
    "expect": "On the test Mac, one run printed:\n\n```text\nwrite only              1,000 records in      6.4 ms  =    156,294 records/s\nforce every record      1,000 records in   4074.8 ms  =        245 records/s\nforce every 50          1,000 records in     81.1 ms  =     12,328 records/s\n```\n\nThree runs of `force every 10` took 410 to 480 ms, and three runs of `force every 200` took 25 to 32 ms. The cost follows the number of forces. Your times depend on the drive and on the load of the computer."}},
  {"h": "Append to a log, keep a map", "body": S1, "figure": FIG1,
   "refs": [{"title": "Sheehy and Smith: Bitcask, a Log-Structured Hash Table for Fast Key/Value Data (Basho, 2010)", "url": BITCASK, "kind": "read"},
            {"title": "PostgreSQL 18: pg_waldump", "url": PG + "pgwaldump.html", "kind": "docs"}],
   "try": {"title": "Watch PostgreSQL append to its WAL", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. Then run the block from `SELECT pg_current_wal_lsn()` again, until `bytes` reads 128."],
    "code": TRY1,
    "expect": "On the test Mac (PostgreSQL 18.7), the first two runs also showed records of the server itself, 8352 and 5320 bytes. The third run showed only the two records of the INSERT:\n\n```text\n  before   |   after   | bytes\n-----------+-----------+-------\n 0/236B4C8 | 0/236B548 |   128\n\nrmgr: Heap        len (rec/tot):     82/    82, tx:        881, lsn: 0/0236B4C8, ... desc: INSERT off: 4, ...\nrmgr: Transaction len (rec/tot):     34/    34, tx:        881, lsn: 0/0236B520, ... desc: COMMIT 2026-12-20 13:55:32.502676 UTC\n```\n\n`Heap` is the table, and `Transaction` holds the commit. The 82 and 34 bytes are padded to 88 and 40, which is 128. The new `before` of each run equals the old `after`: the log only grows. Your LSNs and `tx` numbers are different."}},
  {"h": "A torn tail and the checksum", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Reliability (WAL CRCs)", "url": PG + "wal-reliability.html", "kind": "docs"}],
   "try": {"title": "Pull the plug on PostgreSQL", "minutes": 4,
    "steps": ["Keep PostgreSQL and the table `auth_log` of the box above.",
              "Run the first command: it adds 1,000 rows and counts them.",
              "Run the other commands: kill the server, start it, read the recovery lines, and count again.",
              "When you finish the lesson, run `docker compose -f env/postgres.yml down -v`."],
    "code": TRY2,
    "expect": "On the test Mac, the count was 1004 before the kill and 1004 after it. That is 1,000 rows, the first row, and three runs of the WAL block. The log showed:\n\n```text\nLOG:  database system was not properly shut down; automatic recovery in progress\nLOG:  redo starts at 0/221DD20\nLOG:  invalid record length at 0/2382E50: expected at least 24, got 0\nLOG:  redo done at 0/2382E28 ...\n```\n\nRedo is the replay of the log. The `invalid record length` line is not an error. The scan reached bytes that are not a whole record, as the scan of the lab does. Your positions are different."}},
  {"h": "Merge away the dead records", "body": S3, "figure": FIG3,
   "refs": [{"title": "Sheehy and Smith: Bitcask (merge and hint files)", "url": BITCASK, "kind": "read"}]}
 ],
 "analogy": "Picture the café notebook again. Each sale goes on the next empty line in pen, and nobody rubs a line out: that is the append-only log. The index at the back says on which line the newest entry of each card is: that is the keydir.\n\nThe lights go out while the owner writes, and a half line stays. She crosses it out before she writes again: the torn tail. When the notebook is full, she copies the newest line of each card into a new notebook: the merge.\n\nThe picture breaks at the index. Paper survives the night, and the keydir in RAM does not, so the store builds it again from the file.",
 "in_your_world": "You meet this each time code writes a file and then says OK: an outbox, a local queue, an audit log. Look for the `force` (or `fsync`) between the write and the reply. In PostgreSQL, `synchronous_commit = off` replies before the WAL is forced, on purpose. Bitcask itself is a storage engine of Riak, and the same append-then-index idea is in the WAL of each database in this course.",
 "mistake": "The usual mistake is to reply OK after `write` returns. Each test passes, because no test pulls the plug, and a power cut later loses payments that the card readers showed as approved. The fix is one line: call `force` before the reply. If 4 ms for each request is too slow, let several requests write, force one time, and then reply to all of them.",
 "compare": {
  "title": "A reply before force and a reply after force",
  "a": {"label": "Reply too early", "lang": "kotlin", "title": "loses approved payments",
        "src": "fun capture(req: CaptureRequest): Response {\n    channel.write(Record.encode(req.key, req.body))\n    return Response.ok()            // in RAM only: a power cut loses it\n}"},
  "b": {"label": "Reply after force", "lang": "kotlin", "title": "durable before the reply",
        "src": "fun capture(req: CaptureRequest): Response {\n    channel.write(Record.encode(req.key, req.body))\n    channel.force(false)            // fdatasync on Linux: wait for the drive\n    return Response.ok()            // now a crash cannot lose it\n}"},
  "note": "The two functions differ by one line, and by about 4 ms on the test Mac. The first one passes each test, and loses payments that it already approved when the computer loses power."
 },
 "worked": {
  "title": "Walk a recovery scan over a torn file",
  "steps": [
   {"say": "After a crash, `data.log` is 113 bytes long, and the keydir is empty. Start at offset 0. Keep `pos`, where the next record starts, and `size`, the length of the file.", "lang": "text",
    "code": "size = 113, pos = 0\nrecord length = 20 (header) + ksz + max(vsz, 0)"},
   {"say": "At 0, 113 bytes are left, so read the header: `ksz = 6`, `vsz = 7`. The record is 33 bytes, and it fits. Compute the CRC-32C over bytes 4 to 32. It matches, so apply the record.", "lang": "kotlin",
    "code": "// 1. enough bytes for a header?\nif (size - pos < Record.HEADER_SIZE) stop()\n// 2. sizes possible and inside the file?\nif (ksz < 0 || vsz < Record.TOMBSTONE || pos + Record.length(ksz, vsz) > size) stop()\n// 3. CRC over each byte after the crc field\nif (Record.crc(bytes, Record.TSTAMP_AT, len - Record.TSTAMP_AT) != storedCrc) stop()"},
   {"say": "Do the same at 33 (`auth:2`, 33 bytes) and at 66 (`auth:1` again, 34 bytes). The second `auth:1` record replaces the first in the keydir, because the scan applies records in file order.", "lang": "text",
    "code": "pos = 0    auth:1 -> value at 26, 7 bytes\npos = 33   auth:2 -> value at 59, 7 bytes\npos = 66   auth:1 -> value at 92, 8 bytes   (replaces the entry above)\npos = 100"},
   {"say": "At 100, only 13 bytes are left. Check 1 fails, so the scan stops. Truncate the file to 100 bytes, and set `end = 100`.", "lang": "kotlin",
    "code": "channel.truncate(100)\nchannel.force(true)\nend = 100"}
  ]
 },
 "lab": {
  "title": "Build a store that appends, and survives a torn tail",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l01/LogStore.kt", f"{lab}/main/kotlin/sfz/store/l01/LogFormat.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 failed, because `open` calls `recover`, which is a `TODO`.",
   "Read `LogFormat.kt`. It is complete: `Record.encode`, `Record.crc` and the `*_AT` offsets of the header.",
   "Write `put`, `delete` and `get` from their KDoc: append, force, then update the keydir.",
   "Write `recover` with the three checks of the worked example, and truncate at the first bad record.",
   "Write `merge`. Run the tests until all 12 pass."
  ],
  "hints": [
   "If `get does exactly one read` fails, you read the header before the value. The keydir already knows where the value starts and its size.",
   "If `put and delete force the file` fails, the last call on the channel in `put` must be `force`. Update the keydir after the force.",
   "In `merge`, read each live value from the old channel before you close it. Then call `Files.move(tmp, path, ATOMIC_MOVE, REPLACE_EXISTING)` and reopen with `channels.open(path)`."
  ],
  "done_when": "All 12 tests in `LogStoreTest` pass."
 },
 "drill": {
  "title": "Write a safe append from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `fun append(ch: FileChannel, rec: ByteBuffer, at: Long): Long`. It writes the full record at offset `at`, makes it durable, and returns the offset of the next record. Then write, as comments, the three checks of recovery.",
  "answer": {"lang": "kotlin",
             "src": "fun append(ch: FileChannel, rec: ByteBuffer, at: Long): Long {\n    var pos = at\n    while (rec.hasRemaining()) pos += ch.write(rec, pos)   // positional writes until all bytes are out\n    ch.force(false)                                       // only now can the caller reply OK\n    return pos\n}\n\n// recovery, for each record at pos:\n// 1. at least HEADER_SIZE bytes left, or the header is torn\n// 2. ksz >= 0, vsz >= -1, and pos + record length <= file size\n// 3. the CRC-32C of the bytes after the crc field equals the stored crc\n// the first record that fails ends the log: truncate the file there\n"}
 },
 "recap": [
  "`write` puts the bytes in the page cache, and only `force` waits for the drive (about 4 ms), so force before you reply.",
  "Bitcask appends each put and delete to one file, and its keydir in RAM makes a read one lookup and one drive read.",
  "A crash tears only the last record, and recovery stops at the first failed check of size or CRC-32C and truncates the file there.",
  "A merge copies the newest record of each live key to a new file and renames it into place, at the price of more writes."
 ],
 "quiz": [
  {"q": "A service appends each payment with `write`, replies OK at once, and a second thread calls `force` every 100 ms. The power fails. What is lost?",
   "options": ["Nothing, because the second thread forces the file soon after",
               "Up to about 100 ms of payments that already got an OK",
               "Only the one payment that was in the middle of its write",
               "The full log, because the file is now torn"],
   "answer": 1,
   "why": "Each record written after the last force can still be only in the page cache, and the service already replied OK to each of them. Only the payment in the middle of its write is lost in the safe design, where the reply waits for the force. The log is still readable: recovery keeps each record up to the torn tail.",
   "from": "os-09"},
  {"q": "Each force takes 4 ms, and one thread writes the log. How many durable payments a second does it give with a force for each payment, and with a force for each batch of 20?",
   "options": ["About 250, and about 5,000", "About 250 in each case", "About 4,000, and about 80,000", "About 5,000 in each case"],
   "answer": 0,
   "why": "One second divided by 4 ms is 250 forces. If each force covers 20 payments, the same 250 forces make 5,000 payments durable. The drive limits the forces, not the payments. The price is that each payment of a batch waits until the batch is forced."},
  {"q": "On restart, the last record of the file has sizes that fit, and a CRC that does not match. What does recovery do?",
   "options": ["Keep it, because the sizes show that the record is whole",
               "Repair the bytes with the CRC, then apply the record",
               "Truncate the file at the start of that record",
               "Skip the record and scan on after it"],
   "answer": 2,
   "why": "A wrong CRC means that the bytes are not the bytes that were written, so the record cannot be trusted. Its `put` never returned, so nothing that was promised is lost. A CRC finds damage, and it cannot repair it. Skipping is the trap: the sizes of a damaged record cannot say where the next record starts."},
  {"q": "You plan a Bitcask-style store for 200 million payment keys of about 40 bytes each, with values of 300 bytes. What runs out first?",
   "options": ["Drive space, because the values are large", "RAM, because the keydir holds each key in memory",
               "CPU, because each get computes a CRC", "Files, because each key needs a file"],
   "answer": 1,
   "why": "200 million keys of 40 bytes is 8 GB of key bytes alone, before the cost of each map entry. The keydir holds all of it in RAM. The 60 GB of values sit on the drive. Bitcask keeps a few large files, not one file for each key."},
  {"q": "The keys are `card:4242:2026-11-07T09:15:03`. A shop wants each payment of card 4242 between 09:00 and 10:00. What does the Bitcask store do?",
   "options": ["One read at a known offset, from the keydir", "Read only the newest part of the file",
               "Check each key of the keydir", "Read the hint file, which keeps the keys in order"],
   "answer": 2,
   "why": "A hash map answers \"where is exactly this key\" and nothing else, so a range reads each key. The file is in the order of the writes, and other cards and dead values sit between the payments of card 4242. A hint file holds keys and positions, not a sorted range."}
 ],
 "terms": [
  {"term": "Page cache", "plain": "The copy of file data that the kernel keeps in RAM. `write` changes this copy first."},
  {"term": "force (fsync, fdatasync)", "plain": "The call that returns when the drive reports the written data stored."},
  {"term": "Group commit", "plain": "One force that makes the writes of many requests durable."},
  {"term": "Append-only log", "plain": "A file that takes new records only at its end, and never changes an old byte."},
  {"term": "Keydir", "plain": "The hash map of Bitcask in memory, from each key to the offset and size of its newest value."},
  {"term": "Tombstone", "plain": "A record that marks a key as deleted, because an append-only file cannot erase."},
  {"term": "Torn tail", "plain": "A last record that a crash cut short."},
  {"term": "Merge (compaction)", "plain": "Copy the newest record of each live key to a new file, and replace the old file."}
 ],
 "explain_back": {
  "prompt": "A teammate writes events to a local file and says: \"`write` returns success, so after a crash we cannot lose an event that we confirmed.\" Explain what can still go wrong, and what the code must do when it writes and when it restarts.",
  "answer": "When `write` returns, the bytes are in the page cache in RAM. A power cut before the kernel writes them loses events that we already confirmed. So the code must call `force` (fsync) before it confirms, and it can share one force among several events to keep the cost low. A crash can also leave the last record half written. On restart, the code reads the file from the start, checks the sizes and the checksum of each record, and stops at the first record that fails. It must truncate the file there, or new records land behind the garbage and the next restart loses them. The dropped record is safe to lose, because nobody got a confirmation for it."
 },
 "deeper": {
  "minutes": 10,
  "body": "A rename needs a force of the folder too. The merge renames a file, and the new name lives in the directory, which the file system keeps separately. On Linux, open the directory and fsync it, or a crash right after the rename can bring back the old name. The lab skips this step.\n\nDamage in the middle of a file is a different failure. At the tail, stopping at the first bad record is correct. A bad record in the middle of a forced file means that the drive damaged data later. A stop there throws away good records behind it. The PostgreSQL 18 docs say that data pages have checksums by default, so a damaged table page gives an error.\n\nA database that writes over 8 KB pages in place can get a page that is half old and half new. The PostgreSQL docs explain how it writes full page images to the WAL to repair such a torn page. The lesson on write-ahead logging and crash recovery opens this.\n\nPostgreSQL can also reply early on purpose. With `synchronous_commit = off`, COMMIT returns before its WAL record is forced. The docs on asynchronous commit say that a crash then loses up to three times `wal_writer_delay` of commits. It does not corrupt the database. On the test Mac, `SHOW wal_writer_delay` printed 200ms."
 },
 "sources": [
  {"title": "Sheehy and Smith: Bitcask, a Log-Structured Hash Table for Fast Key/Value Data (Basho, 2010)", "url": BITCASK},
  {"title": "PostgreSQL 18: Reliability", "url": PG + "wal-reliability.html"},
  {"title": "OpenJDK source: FileDispatcherImpl.c for macOS", "url": JDK_MAC},
  {"title": "OpenJDK source: UnixFileDispatcherImpl.c", "url": JDK_UNIX},
  {"title": "PostgreSQL 18: Asynchronous Commit", "url": PG + "wal-async-commit.html"}
 ]
}

for s in L["sections"]:
    assert len(s["h"]) <= 40, s["h"]
    assert len(s["figure"]["title"]) <= 48, s["figure"]["title"]
    if "try" in s:
        assert len(s["try"]["title"]) <= 40, s["try"]["title"]
words = sum(len(s["body"].split()) for s in L["sections"])
print("words", words, [len(s["body"].split()) for s in L["sections"]])
# the stage: the lesson in steps, at the top of the page (brief/gen/store01_stage.py)
from store01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
