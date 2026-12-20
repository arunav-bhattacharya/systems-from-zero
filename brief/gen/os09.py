"""Lesson os-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os09.py

The running example: the payments program of the cafe. It appends 4 KB records to its log `auth.log`, and it replaces
its settings file `routing.json`. Each number and each output in the text comes from a run in the lab box (Linux 6.12 in
the Docker VM on the test Mac, an Apple M2 Max) or from a source that the text names. The runs are listed in
brief/retrofit/os-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
BOX = "docker compose -f env/labbox.yml run --rm box"


def box(src, file=None):
    """The shell lines of a try box. The learner types them in the lab box, from /labs."""
    c = {"lang": "bash", "title": "in the lab box", "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


FORCE = "labs/os/src/demo/java/sfz/os/l09/demo/ForceCost.java"
SAFE = "labs/os/src/demo/java/sfz/os/l09/demo/SafeWrite.java"
KDOC = "https://docs.kernel.org/"
MAN = "https://man7.org/linux/man-pages/man2/"
PG = "https://www.postgresql.org/docs/18/"

# ------------------------------------------------------------------ part 1
S0 = """Read a file two times, and the second read is faster: the kernel keeps file pages in RAM, in the page cache. The box below shows it with a 512 MB file.

The kernel handles memory in pages of 4 KB. Each `read()` of a file goes through the page cache:

1. On a miss, the page is not in RAM. The kernel reads it from the disk into a free page of RAM, keeps it there, and copies the bytes to the program.
2. On a hit, the kernel only copies.

One cache serves the full machine. Ten programs that read one file share one copy, and the copy outlives each program. `mmap` of a file maps the same pages, as the lesson on copy-on-write and mmap shows.

The box drops the file from the cache, and reads it two times with `cat`. In the lab box, the cold read took 0.10 to 0.13 s, and the warm read 0.023 to 0.027 s (three runs each). The disk of the Docker VM is a file on the Mac, and macOS caches it too. So a cold read here is faster than on a real server disk, and the gap is smaller.

The page cache uses RAM that no program uses. After the runs, `free -m` showed 5014 MB `free`, 2371 MB `buff/cache` and 7194 MB `available`. Read `available`: it is the free memory plus the clean cache that the kernel can drop. A clean page is the same as its copy on the disk, so the kernel can drop it at once when a program needs memory.

A container sees the same thing. Its cgroup counts the page cache that its programs bring in. In the lab box, `dd` wrote the 512 MB file, and the `file` line of `memory.stat` grew from 20480 to 536891392 bytes. The `anon` line, the memory of the programs, did not change. So a program that reads or writes big files can look near its memory limit, and still own little memory.

Next action: run the box, and write the two `real` times before you read them."""


def read_path(cold):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 150, 34, "Program", "sky")
        s.card(x + 40, y + 62, 150, 34, "Page cache", "butter" if cold else "acc")
        s.card(x + 40, y + 120, 150, 34, "Disk", "lilac" if cold else "stone")
        s.line(x + 115, y + 40, x + 115, y + 58, "ln", True)
        s.text(x + 206, y + 54, "read()", "cap", "start")
        if cold:
            s.line(x + 115, y + 98, x + 115, y + 116, "ln", True)
            s.text(x + 206, y + 84, "miss", "cap", "start")
            s.text(x + 206, y + 141, "page comes in", "cap", "start")
            s.text(x + 160, y + 178, "cat: 0.10 to 0.13 s", "cap mute")
        else:
            s.text(x + 206, y + 84, "hit, copy", "cap", "start")
            s.text(x + 206, y + 141, "not read", "cap mute", "start")
            s.text(x + 160, y + 178, "cat: 0.023 to 0.027 s", "cap mute")
    return draw


L0 = ("Two reads of one file. The first read misses the page cache, so the kernel reads the pages from the disk. "
      "The second read hits the page cache, and the disk is not read.")
V0 = [("First read, cold", read_path(True)), ("Second read, warm", read_path(False))]
FIG0 = figure(
    "The second read stops at the page cache, and the disk does no work",
    "The path of one `read()` of the 512 MB file, cold and warm. The times are `real` times of `cat`.",
    compare(L0, 186, *V0), compare(L0, 186, *V0, wide=False),
    "Three runs of the box in the lab box on the test Mac. The Docker VM disk is a file that macOS also caches.")

TRY0 = box("""
gcc -O2 -o /tmp/pcache os/c/l09/pcache.c
grep -E '^(anon|file) ' /sys/fs/cgroup/memory.stat
dd if=/dev/zero of=/tmp/segment.log bs=1M count=512 status=none
grep -E '^(anon|file) ' /sys/fs/cgroup/memory.stat
/tmp/pcache /tmp/segment.log evict
time cat /tmp/segment.log > /dev/null
/tmp/pcache /tmp/segment.log
time cat /tmp/segment.log > /dev/null
free -m
rm /tmp/segment.log
""")

# ------------------------------------------------------------------ part 2 (the video "page-cache-fsync" sits here)
S1 = """`write()` returns as soon as the bytes are in the page cache. The disk gets them later, from the flusher threads of the kernel. Until then, a power cut loses them.

`write()` copies the bytes into pages of the cache, marks each page dirty, and returns. A dirty page is newer than its copy on the disk. The call does not wait for the disk, so a small write costs about a microsecond. A page that changes 100 times in one second goes to the disk one time.

Writeback is the work that writes dirty pages to the disk. The kernel docs and the Linux source give four triggers. The times count in centiseconds:

1. Age. The flusher wakes every `dirty_writeback_centisecs`. It writes each page that is older than `dirty_expire_centisecs`. The source gives 500 and 3000, so 5 s and 30 s. The lab box read 1500 and 3000.
2. Amount. Past `dirty_background_ratio`, 10 percent of the free and reclaimable memory, the flusher starts at once.
3. Pressure. Past `dirty_ratio`, 20 percent, a program that writes must help with the writeback. Then `write()` is slow.
4. A request. The program calls `fsync` for one file, or `sync` for all files.

In the lab box, `dd` wrote 64 MB, and `memory.stat` showed `file_dirty 67108864`. In three runs, the count fell to 0 after 5, 10 and 20 seconds, before the 30 s age. The Docker VM is shared with the other containers of the Mac, and their writes also start writeback. On a quiet Linux machine, the age rule decides.

A program crash does not lose the data. After `kill -9`, the dirty pages still belong to the kernel, and the flusher still writes them. A power cut or a crash of the kernel loses each dirty page, although each `write()` returned success.

Next action: run the box, and write the second at which you expect `file_dirty` to reach 0."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the program calls write, the page cache marks the pages dirty, only in RAM, and "
        "write returns at once. Later the flusher wakes, takes the pages that are 30 s old, and writes them to the disk.",
        [("Program", "sky"), (("Page cache", "Cache"), "butter"), ("Flusher", "mint"), ("Disk", "lilac")],
        [("call", 0, 1, "write(), 64 MB"), ("note", 1, "dirty pages", "acc", "only in RAM"),
         ("reply", 1, 0, ("returns at once", "returns")), ("note", 2, "wakes up", "stone", ("every 15 s here", "every 15 s")),
         ("call", 2, 1, ("take pages 30 s old", "30 s old")), ("call", 2, 3, "write back"),
         ("note", 3, "on the disk", "lilac")], wide=wide)


FIG1 = figure(
    "write() returns when the pages are dirty in RAM, and the flusher writes them later",
    "The order of one write and its writeback, from the top to the bottom.",
    fig1(True), fig1(False),
    "The rules of `dirty_expire_centisecs` and `dirty_writeback_centisecs`. In the shared Docker VM, other writes started writeback early.")

TRY1 = box("""
cat /proc/sys/vm/dirty_expire_centisecs /proc/sys/vm/dirty_writeback_centisecs
cat /proc/sys/vm/dirty_background_ratio /proc/sys/vm/dirty_ratio
dd if=/dev/zero of=/tmp/batch.csv bs=1M count=64 status=none
for s in $(seq 0 5 45); do
  echo "$s s: $(grep -E '^file_dirty ' /sys/fs/cgroup/memory.stat)"
  sleep 5
done
rm /tmp/batch.csv
""")

# ------------------------------------------------------------------ part 3
S2 = """Call `fsync` on the file before you tell a caller that a record is saved. `fsync` returns only when the device reports that the data is stored, and that wait is the cost.

`fsync(fd)` writes the dirty pages of one file and its metadata: the size, the place of the blocks, the times. The man page says that it also flushes the write cache of the disk. `fdatasync` skips the metadata that a later read does not need, such as the time of the last change. In Java, `FileChannel.force(false)` is `fdatasync` on Linux, and `force(true)` is `fsync`.

`ForceCost` appends 4 KB records to `auth.log` in three modes. In the lab box, three runs gave these costs for each record:

1. Write only: 0.9 to 1.0 µs.
2. `force(false)` after each 100 records: 12.4 to 20.3 µs.
3. `force(false)` after each record: 233 to 341 µs.

So one force after each record costs about 300 times a plain write. `strace -c` counted 1200 `fdatasync` calls and no `fsync`: 1000 for the second mode and 200 for the third.

The force goes to the disk of the Docker VM, and that disk is a file on the Mac. A server disk can be slower or faster. Measure the force on your own servers before you plan a rate.

`fsync` can fail, for example on a disk error. The PostgreSQL docs say that after a failed writeback, the kernel can forget the data. A second `fsync` can then report success, and the data is lost. So PostgreSQL stops with a PANIC by default, and recovers from its write-ahead log. Treat a failed `fsync` as lost data, not as a call to try again.

`close()` does not do the work of `fsync`. Only the force makes the record survive a power cut.

Next action: run the box, and write the cost for each record that you expect for each mode."""

FIG2 = figure(
    "A force after each record costs about 300 times a plain write",
    "The cost of one 4 KB record in microseconds, the middle run of three. One bar is one mode of `ForceCost`.",
    bars([("write only", 1.0, "1.0 µs", "sky"), ("force each 100", 14.2, "14.2 µs", "butter"),
          ("force each record", 330.6, "330.6 µs", "lilac")], 340,
         "Bar chart: write only costs 1.0 microseconds a record, a force after each 100 records costs 14.2, and a force "
         "after each record costs 330.6.", 2),
    bars([("write only", 1.0, "1.0 µs", "sky"), ("force each 100", 14.2, "14.2 µs", "butter"),
          ("force each record", 330.6, "330.6 µs", "lilac")], 340,
         "Bar chart: write only 1.0 microseconds, a force each 100 records 14.2, a force each record 330.6.", 2, wide=False),
    "Lab box on the test Mac, three runs: 0.9 to 1.0, 12.4 to 20.3 and 233 to 341 µs. The times change with the load of the Mac.")

TRY2 = box("""
javac -d /tmp/out os/src/demo/java/sfz/os/l09/demo/ForceCost.java
java -cp /tmp/out sfz.os.l09.demo.ForceCost
strace -f -c -e trace=fdatasync,fsync java -cp /tmp/out sfz.os.l09.demo.ForceCost > /dev/null
""", FORCE)

# ------------------------------------------------------------------ part 4
S3 = """Collect the records that arrive during one `fsync`, write them all, force one time, and then answer each caller. That is group commit.

A force after each record limits one log to one record for each force. In the lab box, a force took about 0.3 ms, so the limit is about 3000 records a second. A disk that needs 2 ms for a force gives 500 a second.

With group commit, the records of 10 callers share one force. Each caller waits a little longer: for the force that runs now, and then for the force of its own group. The rate grows with the size of the group. `ForceCost` shows the effect: a force for each 100 records cut the cost of a record from about 330 µs to about 14 µs.

PostgreSQL does this with its write-ahead log. Its docs describe a group commit leader: the first session that must flush its commit record. The other sessions queue up behind it, and the one flush of the leader writes all of their commit records. With the default `commit_delay` of 0, a group holds the sessions that arrive while the flush before it runs. The setting `commit_delay` makes the leader wait a little, to collect more commits.

Kafka chose a different promise. Its design doc says that each message goes to the log on the file system "without necessarily flushing to disk", so into the page cache. A message survives because several brokers hold it. Read that as a choice: the risk is a power cut that hits each of those brokers before the writeback.

Which one is right for your service? Count the callers that wait at the same moment. One caller at a time gets no benefit from a group. Many callers get a high rate for a small extra wait.

Next action: read the figure, and count the forces that two callers need without a group."""


def fig3(wide):
    return sequence(
        "Sequence with four parties: caller A and caller B each append one record to the log writer. The log writer "
        "calls fdatasync one time, the disk reports stored, and the log writer answers ok to A and to B.",
        [(("Caller A", "A"), "sky"), (("Caller B", "B"), "sky"), (("Log writer", "Writer"), "mint"), ("Disk", "lilac")],
        [("call", 0, 2, "append rec 1"), ("call", 1, 2, "append rec 2"), ("call*", 2, 3, ("one fdatasync", "fdatasync")),
         ("reply", 3, 2, "stored"), ("reply", 2, 0, "ok"), ("reply", 2, 1, "ok")], wide=wide)


FIG3 = figure(
    "One force answers each caller that arrived while the disk worked",
    "The order of two records in one group, from the top to the bottom.",
    fig3(True), fig3(False),
    "The pattern of the PostgreSQL docs on `commit_delay` and the group commit leader. Without a group, each record needs its own force.")

# ------------------------------------------------------------------ part 5
S4 = """To replace `routing.json`, write a new copy under a temporary name, `fsync` it, rename it over the old name, and `fsync` the folder. A crash then leaves the old file or the new file.

The tempting way is to open the file with `O_TRUNC`, which empties it, write the new content, and close it. A power cut after the truncate and before the writeback leaves an empty file. The old content is gone too. The ext4 docs call this the "zero-length" problem. ext4 even detects this pattern and the rename pattern with the option `auto_da_alloc`, because many programs do not call `fsync`. Do not depend on it: other file systems give no such help.

Each call of the safe way closes one gap:

1. The new copy goes to `routing.json.tmp`. The old file stays as it is.
2. `fsync` of the copy puts its bytes on the disk before any name points at them.
3. `rename()` swaps the name. The man page says that no other process ever finds the name missing.
4. `fsync` of the folder puts the new name on the disk. The `fsync` man page says that a file `fsync` does not do this.

What goes wrong without step 2? ext4 commits its journal of names and sizes every 5 s by default, and the data can wait 30 s. So the rename can reach the disk before the data. The lab test of that case finds a file of the correct length that holds only zeros.

The temporary file must be in the same folder. `rename()` fails with `EXDEV` across two file systems, so `/tmp` is the wrong place.

In the lab box, `strace` showed `SafeWrite` in this order: `openat` of the temporary file, `write`, `fsync`, `renameat`, `openat` of the folder, and `fsync`. In Java, `Files.move` with `ATOMIC_MOVE` is the one `renameat`.

Next action: write the system calls that you expect, in order, and then run the box."""


def replace_panel(safe):
    steps = (["write routing.json.tmp", "fsync the copy", "rename over the name", "fsync the folder"] if safe
             else ["open with O_TRUNC", "write the new bytes", "fsync the file"])

    def draw(s, x, y):
        for i, t in enumerate(steps):
            s.card(x + 4, y + 4 + i * 36, 196, 28, t, "sky", "cap")
        s.text(x + 262, y + 50, "after a crash:", "cap mute")
        if safe:
            s.card(x + 210, y + 62, 106, 44, "old or new", "mint", sub="never empty")
        else:
            s.card(x + 210, y + 62, 106, 44, "empty file", "acc", sub="old one gone")
    return draw


L4 = ("Two ways to replace routing.json. Overwrite in place: open with O_TRUNC, write, fsync; a crash before the fsync "
      "can leave an empty file. Replace by rename: write a temporary copy, fsync it, rename it, fsync the folder; a "
      "crash leaves the old file or the new one.")
V4 = [("Overwrite in place", replace_panel(False)), ("Replace by rename", replace_panel(True))]
FIG4 = figure(
    "A crash during an overwrite can leave an empty file, and a rename never does",
    "The calls of each way from the top, and what the disk can hold after a power cut.",
    compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
    "The two crash tests of the lab cut the power after each call. The empty file comes from the ext4 docs and the lab model.")

TRY4 = box("""
javac -d /tmp/out os/src/demo/java/sfz/os/l09/demo/SafeWrite.java
strace -f -o /tmp/sw.txt -e trace=openat,write,fsync,renameat java -cp /tmp/out sfz.os.l09.demo.SafeWrite
grep -E '"/tmp/cfg|fsync|renameat|write\\(4, "\\{' /tmp/sw.txt
""", SAFE)

# ------------------------------------------------------------------ the record
L = {
 "id": "os-09",
 "format": 2,
 "title": "The page cache, writeback and fsync",
 "minutes": 55,
 "goal": "By the end, you can say where a read and a write go in the kernel. You can say why a write that returned can still be lost. You can price `fsync`, share it with group commit, and replace a file so that a crash cannot break it.",
 "before": [
  {"id": "os-07", "idea": "`mmap` of a file maps the pages that the kernel already holds for that file into the memory of the program."}
 ],
 "warmup": {
  "q": "In the lab box, `dd` writes 64 MB to a file with no `fsync`. The container's `memory.stat` shows `file_dirty` every 5 seconds. When does it reach 0?",
  "options": ["At once, because `dd` waits for the disk",
              "After 5 to 20 seconds in three runs",
              "Never, until a program calls `fsync`",
              "After exactly 30 seconds in each run"],
  "answer": 1,
  "why": "The three runs on the test Mac reached 0 after 5, 10 and 20 seconds. `dd` returns when the pages are dirty in RAM. The age rule says 30 seconds, but the Docker VM is shared, and the writes of other containers start writeback early. So the data waited in RAM for a time that nobody chose."
 },
 "sections": [
  {"h": "The page cache: why the second read of a file is fast", "body": S0, "figure": FIG0,
   "refs": [{"title": "Linux kernel docs: memory cgroup v2 (memory.stat)", "url": KDOC + "admin-guide/cgroup-v2.html", "kind": "docs"}],
   "try": {"title": "Read a file cold, then warm", "minutes": 4,
    "steps": ["From the `labs` folder, start the lab box: `" + BOX + "`.",
              "Read the box. `pcache.c` counts the cached pages of one file with `mincore`, and `evict` drops them.",
              "Write the two `real` times and the change of `file` that you expect.",
              "Run the box. It deletes the file at the end."],
    "code": TRY0,
    "expect": "One run on the test Mac (the times change with the load of the Mac):\n\n```text\nanon 401408\nfile 20480\nanon 405504\nfile 536891392\n/tmp/segment.log: 0 of 131072 pages cached (0 MB of 512 MB)\n\nreal\t0m0.125s\nuser\t0m0.000s\nsys\t0m0.055s\n/tmp/segment.log: 131072 of 131072 pages cached (512 MB of 512 MB)\n\nreal\t0m0.023s\nuser\t0m0.000s\nsys\t0m0.023s\n               total        used        free      shared  buff/cache   available\nMem:            7935         740        5014           0        2371        7194\nSwap:           1023           0        1023\n```\n\nThe write added 512 MB to `file` and nothing to `anon`. After `evict`, no page was cached, and the first `cat` read the disk. That read put all 131072 pages back, so the second `cat` only copied from RAM. Two more runs gave 0.103 and 0.102 s cold, 0.023 and 0.027 s warm."}},
  {"h": "Writeback: a write lands in RAM, and the disk gets it later", "body": S1, "figure": FIG1,
   "refs": [{"title": "Linux kernel docs: /proc/sys/vm", "url": KDOC + "admin-guide/sysctl/vm.html", "kind": "docs"},
            {"title": "Linux source: mm/page-writeback.c (the defaults)", "url": "https://github.com/torvalds/linux/blob/master/mm/page-writeback.c", "kind": "read"}],
   "try": {"title": "Watch 64 MB of dirty pages wait", "minutes": 2,
    "steps": ["Read the box. It prints the four writeback settings, writes 64 MB, and prints `file_dirty` each 5 seconds.",
              "Write the second at which you expect `file_dirty` to reach 0.",
              "Run it in the lab box. It takes about 50 seconds."],
    "code": TRY1,
    "expect": "One run on the test Mac:\n\n```text\n3000\n1500\n10\n20\n0 s: file_dirty 67108864\n5 s: file_dirty 67108864\n10 s: file_dirty 0\n15 s: file_dirty 0\n...\n45 s: file_dirty 0\n```\n\nThe first lines are the rules of the lab box. A page expires after 3000 centiseconds (30 s), and the flusher wakes each 1500 (15 s). The two ratios are 10 and 20 percent. In three runs, the count reached 0 after 5, 10 and 20 seconds, because other containers started writeback. Until the count is 0, a power cut loses the rest."}},
  {"h": "fsync: wait until the disk has the data, and pay for the wait", "body": S2, "figure": FIG2,
   "refs": [{"title": "fsync(2), Linux manual page", "url": MAN + "fsync.2.html", "kind": "docs"},
            {"title": "PostgreSQL 18: data_sync_retry", "url": PG + "runtime-config-error-handling.html", "kind": "docs"}],
   "try": {"title": "Price a force for each record against a force for each batch", "minutes": 3,
    "steps": ["Read `ForceCost.java`. It writes 20000 records with no force, 1000 with a force after each, and 20000 with a force after each 100.",
              "Write the cost for each record that you expect, and the system call of `force(false)`.",
              "Run the box in the lab box."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\nmode                 records   total ms   us per record\nwrite only             20000         20             1.0\nforce every record      1000        341           340.8\nforce every 100        20000        284            14.2\n...\n% time     seconds  usecs/call     calls    errors syscall\n------ ----------- ----------- --------- --------- ----------------\n100.00    0.022297          18      1200           fdatasync\n```\n\n`strace` counts 1200 `fdatasync` calls (1000 plus 20000 / 100) and no `fsync`, so `force(false)` is `fdatasync`. The `usecs/call` column is the CPU time in the kernel, not the wait for the device. Your times can be different."}},
  {"h": "Group commit: one fsync for many records", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: WAL configuration (commit_delay)", "url": PG + "wal-configuration.html", "kind": "docs"},
            {"title": "Apache Kafka: design, persistence", "url": "https://kafka.apache.org/42/design/design/", "kind": "docs"}]},
  {"h": "Replacing a file safely: write a copy, fsync it, rename it, fsync the folder", "body": S4, "figure": FIG4,
   "refs": [{"title": "rename(2), Linux manual page", "url": MAN + "rename.2.html", "kind": "docs"},
            {"title": "Linux kernel docs: ext4 (auto_da_alloc, commit)", "url": KDOC + "admin-guide/ext4.html", "kind": "docs"}],
   "try": {"title": "Trace a safe replace", "minutes": 3,
    "steps": ["Read `SafeWrite.java`. It replaces `/tmp/cfg/routing.json` with the four calls of this part.",
              "Write the system calls that you expect, in order.",
              "Run the box in the lab box. The `grep` keeps the lines of the folder, the forces and the rename."],
    "code": TRY4,
    "expect": "On the test Mac (the thread id at the start of each line changes):\n\n```text\n{\"issuer\": \"acme-bank\", \"timeoutMs\": 120}\n178   openat(AT_FDCWD, \"/tmp/cfg/routing.json.tmp\", O_WRONLY|O_CREAT|O_TRUNC, 0666) = 4\n178   write(4, \"{\\\"issuer\\\": \\\"acme-bank\\\", \\\"timeout\"..., 42) = 42\n178   fsync(4)                          = 0\n178   renameat(AT_FDCWD, \"/tmp/cfg/routing.json.tmp\", AT_FDCWD, \"/tmp/cfg/routing.json\") = 0\n178   openat(AT_FDCWD, \"/tmp/cfg\", O_RDONLY) = 4\n178   fsync(4)                          = 0\n178   openat(AT_FDCWD, \"/tmp/cfg/routing.json\", O_RDONLY) = 4\n```\n\nThe copy is written and forced, `renameat` swaps the name, and then the folder is opened and forced. The last `openat` is the program that reads the file back to print it."}}
 ],
 "analogy": "A Kafka producer: `send()` puts the record in a buffer in memory and returns at once. `future.get()` waits until the broker stores it, and `linger.ms` lets many records share one request. In the kernel, `write()` is `send()`, the page cache is the buffer, `fsync` is `get()`, and group commit is the batch. The picture breaks at a crash of the program. The producer buffer dies with the program, but dirty pages belong to the kernel and still reach the disk. Only a power cut or a kernel crash loses them.",
 "in_your_world": "You meet the page cache each time a pod looks near its memory limit with little heap: run `grep -E '^(anon|file) ' /sys/fs/cgroup/memory.stat` in the container. You meet `fsync` in each database setting that trades speed for safety, such as `synchronous_commit` in PostgreSQL and `flush.messages` in Kafka. You meet the safe replace in each tool that writes a settings file, a lock file or an export for a bank.",
 "mistake": "The usual mistake is to tell a caller \"saved\" after `write()` and `close()` return. Each test passes, because a test kills the program and not the power. Force the file before the answer, and force the folder after a rename. For a stream of records, use group commit, so that the force does not limit the rate.",
 "compare": {
  "title": "Overwriting in place against replacing by rename",
  "a": {"label": "Overwrite in place", "lang": "c", "title": "a crash before fsync returns can leave neither version",
        "src": "int fd = open(\"routing.json\", O_WRONLY | O_TRUNC);   // the old content is gone from here\nwrite(fd, buf, len);                                    // the new content is only in the page cache\nfsync(fd);                                              // until this returns: empty, zeros or old bytes\nclose(fd);"},
  "b": {"label": "Replace by rename", "lang": "c", "title": "a crash leaves the old file or the new one",
        "src": "int fd = open(\"routing.json.tmp\", O_WRONLY | O_CREAT | O_TRUNC, 0644);\nwrite(fd, buf, len);\nfsync(fd);                                  // the new bytes are on the disk\nclose(fd);\nrename(\"routing.json.tmp\", \"routing.json\"); // one directory entry changes\nint dir = open(\".\", O_RDONLY);\nfsync(dir);                                 // the new name is on the disk too\nclose(dir);"},
  "note": "The two versions write the same bytes and call `fsync`. The difference is what the disk holds between the calls. On the left, the first line destroys the old file. On the right, the old file stays until one rename swaps the name, and the new bytes are already on the disk. The price is one more `fsync` and one temporary name."
 },
 "worked": {
  "title": "Find what the disk holds after a crash at each call of replace",
  "steps": [
   {"say": "Write the calls of the safe replace, and number the gaps between them. The lab test cuts the power in each gap.", "lang": "text",
    "code": "gap 0  create routing.json.tmp\ngap 1  write the new bytes\ngap 2  fsync the copy\ngap 3  rename over routing.json\ngap 4  fsync the folder\ngap 5  (replace returned)"},
   {"say": "For each gap, ask which name the disk holds and which bytes that name points at. The kernel can write a journal commit or a writeback just before the power cut, so check the two cases.", "lang": "text",
    "code": "gap 0, 1, 2   the disk name routing.json points at the old bytes      -> old file\ngap 3         the rename can be in the journal or not; the copy is on the disk\n              either name points at bytes that are on the disk        -> old or new\ngap 4, 5      the folder is forced                                    -> new file"},
   {"say": "Now remove the fsync of the copy, and check gap 3 again. The journal can commit the rename and the size before the data. That is the zeros case of the lab test.", "lang": "text",
    "code": "no fsync of the copy, gap 3:\n  journal: routing.json -> new inode, size 56\n  data:    never written back\n  result:  56 bytes of zeros under the real name"}
  ]
 },
 "lab": {
  "title": "Build a page cache that can lose your data, then make it safe",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": ["labs/os/src/main/kotlin/sfz/os/l09/PageCache.kt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 tests failed.",
   "Read `PageCache.kt`. `Disk` survives a crash. `Kernel` holds the cache, a clock, a journal and `crash()`.",
   "Write `write`: copy the bytes into cached pages, mark them dirty with the time, and grow the size.",
   "Write `fsync` for one file, then `tick`: journal commits each `commitMs`, writeback each `wakeMs` for pages older than `expireMs`.",
   "Write `Config.replace` in five calls. The two crash tests cut the power after each call."
  ],
  "hints": [
   "A write can cross a page: walk it with `index = at / Disk.PAGE` and `inPage = at % Disk.PAGE`, and copy `minOf(Disk.PAGE - inPage, remaining)` bytes each time.",
   "Set `dirtiedAt` only when a clean page becomes dirty. If not, a page that changes each second never gets old enough for writeback.",
   "In `tick`, jump the clock to the next multiple of `commitMs` or `wakeMs` with `(now / step + 1) * step`."
  ],
  "done_when": "All 11 tests in `PageCacheTest` pass."
 },
 "drill": {
  "title": "Size a group commit",
  "minutes": 4,
  "prompt": "A balance log must force each record before the caller gets an answer. One force takes 2 ms, and a write into the page cache costs almost nothing. Callers send 5000 records a second. Write Kotlin that prints the rate with one force for each record, the smallest group that keeps up, and the longest wait of a caller.",
  "answer": {"lang": "kotlin", "src": "val forceMs = 2.0\nval arrivalsPerSec = 5_000\n\nval forcesPerSec = 1_000 / forceMs                              // 500 forces a second at most\nval perRecord = forcesPerSec                                     // 500 records a second with one force each\nval group = Math.ceil(arrivalsPerSec / forcesPerSec).toInt()     // 10 records for each force\n\n// worst case: a record arrives as a force starts, waits for it, then for the force of its own group\nval worstWaitMs = 2 * forceMs                                    // 4 ms\nprintln(\"$perRecord records/s with one force each, group of $group, worst wait $worstWaitMs ms\")"}
 },
 "recap": [
  "Each read of a file goes through the page cache, so a warm read only copies from RAM.",
  "`write()` returns when the pages are dirty in RAM, and a power cut before the writeback loses them.",
  "`fsync` waits for the device, and in the lab box a force after each record cost about 300 times a plain write.",
  "Group commit lets many records share one force, so the rate grows and each caller waits a little longer.",
  "Write a copy, force it, rename it and force the folder, and a crash leaves the old file or the new file."
 ],
 "quiz": [
  {"q": "A program maps a file with `MapMode.READ_WRITE`, puts a record into the mapping, and the machine loses power one second later. Is the record in the file after the restart?",
   "options": ["Yes, because a shared mapping writes straight to the disk",
               "Probably not: the page is dirty until writeback or `force()`",
               "Yes, because the kernel never caches a mapped file",
               "No, because the kernel discards each change to a mapping"],
   "answer": 1, "from": "os-07",
   "why": "A shared mapping points the program at the frames of the page cache, so the write makes a cached page dirty, as `write()` does. Writeback or `MappedByteBuffer.force()` puts it on the disk. A power cut before that loses it."},
  {"q": "A program is killed with `kill -9` one moment after `write()` returned for a record. The machine stays up. Is the record in the file?",
   "options": ["No, because nobody forced it to the disk",
               "Only if a shutdown hook of the JVM ran",
               "Yes: the dirty page belongs to the kernel, which writes it back",
               "Only if the program opened the file with `O_SYNC`"],
   "answer": 2,
   "why": "After `write()` returns, the bytes are in the page cache of the kernel, not in the program. The death of the program does not touch the cache, and writeback still occurs. `fsync` protects against a lost machine, not a lost program."},
  {"q": "A container uses 3.5 GB of its 4 GB limit. `memory.stat` shows `anon` 900 MB and `file` 2.5 GB, and most of the file pages are clean. What occurs when the program needs 300 MB more?",
   "options": ["The OOM killer stops the program at once",
               "The kernel drops clean file pages, and the program gets the memory",
               "The kernel moves the page cache into swap first",
               "The allocation fails until a person drops the caches"],
   "answer": 1,
   "why": "The cgroup counts the page cache, but a clean page is the same as its copy on the disk. So the kernel drops clean file pages before it calls the OOM killer. In a 1 GB container on the test Mac, a program got 600 MB next to 800 MB of clean cache. `file` fell to about 405 MB, and `oom_kill` stayed 0."},
  {"q": "A log needs a force before each answer, and one force takes 2 ms. One thread forces after each record. What is the most records a second?",
   "options": ["About 500", "About 2000", "About 50", "About 5000"],
   "answer": 0,
   "why": "Each record waits for its own force of 2 ms, so the thread does at most 1000 / 2 = 500 forces a second. Group commit raises the rate: with 10 records for each force, the same disk takes 5000 records a second."},
  {"q": "A tool writes `routing.json.tmp`, forces it, and renames it over `routing.json`. It does not force the folder. The power goes out one second after the tool reports success. What can the restart show?",
   "options": ["An empty `routing.json`, because the data was not forced",
               "A `routing.json` of the right length full of zeros",
               "The old `routing.json`, complete but out of date",
               "No `routing.json` at all, because the rename was half done"],
   "answer": 2,
   "why": "The data of the copy is on the disk, so a name can only point at good bytes. The new name was only in the cached folder. The `fsync` man page says that a file `fsync` does not put the folder entry on the disk. So the restart can show the old file, after the tool said that the new file was saved."}
 ],
 "terms": [
  {"term": "Page cache", "plain": "The copy of file pages that the kernel keeps in RAM for all programs. Each read and write goes through it."},
  {"term": "Dirty page", "plain": "A cached page that is newer than its copy on the disk."},
  {"term": "Writeback", "plain": "The work of the flusher threads: they write dirty pages to the disk by age or by amount."},
  {"term": "fsync", "plain": "The system call that writes the data and metadata of one file, and waits until the device stores them."},
  {"term": "fdatasync", "plain": "An fsync that skips the metadata that a later read does not need, such as the change time."},
  {"term": "Group commit", "plain": "One force for the records of many callers, with an answer to each caller after it."},
  {"term": "Atomic rename", "plain": "A rename that swaps a name in one step, so no process finds the name missing."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our job writes the payouts file with write() and close(). ext4 has a journal, so the file is safe.\" Explain what can go wrong, and what the method must do.",
  "answer": "When `write()` returns, the bytes are dirty pages in the page cache, and `close()` does not change that. The flusher writes them later, by default when they are 30 seconds old. A crash of the job loses nothing, so the tests pass, but a power cut in that time loses the file. The ext4 journal keeps names and sizes in order. It can commit the new size before the data, so a restart can show a file of zeros. The method must write the file under a temporary name in the same folder, force it, move it over the real name with `ATOMIC_MOVE`, and force the folder. Then a crash leaves the old file or the new one, and after the method returns, the new one."
 },
 "deeper": {
  "minutes": 10,
  "body": "On a Linux machine of your own, `fincore FILE` from util-linux prints how much of a file is cached. `grep -E 'Dirty|Writeback' /proc/meminfo` shows the dirty pages of the full machine. The lab box uses `pcache.c` instead, so that it touches only one file in the shared Docker VM.\n\nSome databases skip the page cache. A file opened with `O_DIRECT` moves data between the buffer of the program and the device. A database that keeps its own cache of pages uses it, so that the pages are not cached two times. The device still has a write cache, so the database still forces at commit.\n\nThe LWN article \"PostgreSQL's fsync() surprise\" (April 2018) tells how the developers found that a writeback error can reach no `fsync` caller. The PostgreSQL docs of `data_sync_retry` give the result: a PANIC by default, and recovery from the write-ahead log."
 },
 "sources": [
  {"title": "Linux kernel docs: /proc/sys/vm", "url": KDOC + "admin-guide/sysctl/vm.html"},
  {"title": "fsync(2), Linux manual page", "url": MAN + "fsync.2.html"},
  {"title": "Linux kernel docs: ext4 General Information", "url": KDOC + "admin-guide/ext4.html"},
  {"title": "PostgreSQL 18: WAL configuration", "url": PG + "wal-configuration.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/os09_stage.py)
from os09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
