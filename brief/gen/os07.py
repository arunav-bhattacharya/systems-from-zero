"""Lesson os-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os07.py

The running example: a 512 MB process that forks (cow.c), a 256 MB file mapped by MapFile.java, a 100 GB promise
(promise.c) and a 256 MB container that kills promise.c and Hog.java. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max; Linux runs in the lab box, Linux 6.12 on this Mac) or from a source that the
text names. The runs are listed in brief/retrofit/os-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/os/src"


def box(title, src, file=None):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


OVERCOMMIT = "https://docs.kernel.org/mm/overcommit-accounting.html"
OOMADJ = "https://man7.org/linux/man-pages/man5/proc_pid_oom_score_adj.5.html"
CGROUP2 = "https://docs.kernel.org/admin-guide/cgroup-v2.html"

# ------------------------------------------------------------------ part 1 (the video "cow-oom" sits here)
S0 = """`fork` copies the page table, not the memory. The kernel copies a 4 KB page only when the parent or the child first writes to it. That is copy-on-write.

On the test Mac, in the lab box, `cow.c` fills 512 MB and times one `memcpy` of it: 24 to 28 ms in six runs. Then it forks. The child runs 1.1 to 1.2 ms after `fork`, far faster than a copy.

How? At `fork`, the kernel gives the child its own page table, with each entry pointing at the frame of the parent. Then it marks each entry read-only, in the parent and in the child. Reads work as before.

The first write to a shared page is not allowed, so the CPU raises a page fault. The kernel copies that one page into a new frame, and points the entry of the writer at the copy. Then it runs the write again.

The kernel counts the entries of each frame. When only one entry is left, a write fault makes it writable and copies nothing.

Why does it matter in real work? Redis forks a child to write a snapshot to disk, and the parent goes on serving writes. A program that starts another program calls `fork` and then `exec`, which drops the copied memory at once.

To count shared memory, read `/proc/<pid>/smaps_rollup`. RSS counts all pages of a process in RAM. PSS, the proportional set size, splits each shared page among its sharers.

1. Right after `fork`, the child shows `Shared` 512 MB, `Private` 0 and `Pss` 256 MB.
2. The child writes one byte in each fourth page: 32,768 faults in 34 to 44 ms in three runs.
3. Now it shows `Shared` 384 MB, `Private` 128 MB and `Pss` 320 MB. RSS is 513 MB for each process all the time.

The sum of RSS says 1 GB. The two use 640 MB, and their PSS adds up to that. To add up memory, add PSS.

Copy-on-write is not free. When the child wrote to each page, the 131,072 faults took 107 to 131 ms, about 4 to 5 times one `memcpy`.

Next action: run the box, and write the `Pss` of the child after `fork`."""

def tables(after):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 130, 40, "parent table", "sky")
        s.card(x + 180, y + 4, 130, 40, "child table", "sky")
        s.line(x + 75, y + 48, x + 75, y + 104, "ln", True)
        if after:
            s.card(x + 10, y + 108, 130, 40, "frame C", "butter")
            s.card(x + 180, y + 108, 130, 40, "frame E: copy", "acc")
            s.line(x + 245, y + 48, x + 245, y + 104, "ln", True)
            s.text(x + 160, y + 172, "child wrote: one page copied", "cap mute")
        else:
            s.card(x + 10, y + 108, 130, 40, "frame C", "butter")
            s.line(x + 225, y + 48, x + 120, y + 104, "ln", True)
            s.text(x + 160, y + 172, "both read-only, one frame", "cap mute")
    return draw

L0 = ("Two versions of the same page 2. After fork, the parent table and the child table both point at frame C, read-only. "
      "After the child writes, the child table points at frame E, a copy, and the parent still points at frame C.")
V0 = [("After fork", tables(False)), ("After the child writes", tables(True))]
FIG0 = figure(
    "After fork, both tables point at one frame, until the child writes",
    "One page of the parent and the child. A card is a page table or a frame of RAM.",
    compare(L0, 184, *V0), compare(L0, 184, *V0, wide=False),
    "The kernel copies 4 KB at the write fault. In the lab box, each copy fault took 1.04 to 1.34 µs (`cow.c 512 4`, three runs).")

TRY0 = box("in the lab box", """
gcc -O2 -o /tmp/cow os/c/l07/cow.c
/tmp/cow 512 4
/tmp/cow 512 1
""", "labs/os/c/l07/cow.c")

# ------------------------------------------------------------------ part 2
S1 = """Map a file with `mmap`, and the page cache frames of the file become pages of your process. A read is then a plain memory read, with no system call and no copy.

Each page in the parts before started as zeros. That memory belongs to no file, and it is called anonymous memory: the heap and the stacks. The kernel also keeps file data in RAM, in the page cache, and all programs share it. `read()` copies bytes from the page cache into the memory of the program. So a busy part of a file sits in RAM two times.

`mmap` of a file makes a region and puts nothing in RAM. The first touch of a page faults, and the kernel points the entry at the page cache frame of that part of the file. It reads the page from disk first if it is not in the cache. The kernel counts these pages as `RssFile`, and the anonymous pages as `RssAnon`.

On the test Mac, in the lab box, `MapFile` mapped a 256 MB file read-only. `RssFile` stayed at 22 MB after the map, and grew to 278 MB after one read in each page. Two runs gave the same numbers.

A file mapping is shared or private:

- `MAP_SHARED`: a write goes into the page cache frame. The file changes, and each process that maps it sees the change.
- `MAP_PRIVATE`: the first write is a copy-on-write fault, as after `fork`. The writer gets its own anonymous copy, and the file does not change.

`MapFile` wrote `S` through a shared mapping and `P` through a private one. The file got `S`. The private mapping saw `S` and then its own `P`.

The two kinds differ when RAM runs short. The kernel can drop a clean file page at any moment and read it back later. An anonymous page has no file, so it can only go to swap.

In Java, `FileChannel.map` gives a `MappedByteBuffer`. `MapMode.READ_ONLY` and `READ_WRITE` are shared, and `MapMode.PRIVATE` is copy-on-write.

Next action: run the box, and find the letter that reached the file."""

def maps(private):
    def draw(s, x, y):
        s.card(x + 90, y + 4, 140, 40, "write 'P'" if private else "write 'S'", "sky")
        s.line(x + 160, y + 48, x + 160, y + 84, "ln", True)
        if private:
            s.card(x + 60, y + 88, 200, 40, "private copy: anon", "acc")
            s.card(x + 60, y + 150, 200, 40, "file on disk: no 'P'", "lilac")
            s.text(x + 160, y + 216, "the file does not change", "cap mute")
        else:
            s.card(x + 60, y + 88, 200, 40, "page cache frame", "butter")
            s.line(x + 160, y + 132, x + 160, y + 146, "ln", True)
            s.card(x + 60, y + 150, 200, 40, "file on disk: 'S'", "lilac")
            s.text(x + 160, y + 216, "each mapper sees 'S'", "cap mute")
    return draw

L1 = ("Two versions of one write to a mapped file. With MAP_SHARED, the write S goes into the page cache frame, and the "
      "file gets S. With MAP_PRIVATE, the write P goes into a private anonymous copy, and the file does not change.")
V1 = [("MAP_SHARED", maps(False)), ("MAP_PRIVATE", maps(True))]
FIG1 = figure(
    "A shared mapping writes into the file, and a private mapping writes into a copy",
    "Where one write to the first page of a mapped file lands.",
    compare(L1, 228, *V1), compare(L1, 228, *V1, wide=False),
    "The run of `MapFile` on the test Mac: the file bytes read back as `'S' 0`, and the private mapping saw `'S' 'P'`.")

TRY1 = box("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l07/demo/MapFile.java
java -cp /tmp/out sfz.os.l07.demo.MapFile
""", f"{lab}/demo/java/sfz/os/l07/demo/MapFile.java")

# ------------------------------------------------------------------ part 3
S2 = """Linux promises more memory than it has, because most promises are never collected. On the test Mac, `mmap` of 100 GB worked in a lab box with 7,935 MB of RAM.

Why promise? `mmap` only writes down a region, and RAM comes one page at a time. Copy-on-write makes the same promise at each `fork`: the child may write each page, and most children write few. A JVM reserves its full `-Xmx` heap at start, and each thread reserves a stack. Much of it is never touched.

`/proc/meminfo` keeps the books. `Committed_AS` is the total promised to all processes. `CommitLimit` is swap plus a share of RAM, set by `vm.overcommit_ratio`. In the lab box: 1,024 MB of swap plus 50% of 7,935 MB gives 4,991 MB.

The setting `vm.overcommit_memory` picks the rule. The kernel docs give three modes:

| Value | Rule |
|---|---|
| 0, the default | Refuse obvious overcommits, allow the rest |
| 1 | Always say yes |
| 2 | Never let the total pass swap plus a share of RAM |

The lab box runs with 1. `promise.c` raised `Committed_AS` from 1,104 MB to 103,504 MB with 100 GB, and to 1,025,104 MB with 1,000 GB. Both calls returned an address. These numbers are for the whole Docker virtual machine, because `/proc/meminfo` is not limited to one container.

Mode 2 looks safe, and it moves the failure. A refused `mmap` or `fork` returns `ENOMEM` while free RAM is still there.

The real cost of a promise is the place where it fails. A refused `mmap` gives the program an error code to check. A broken promise comes due inside a page fault, in the middle of a plain write, where no call can return an error. The kernel first reclaims: it drops clean file pages, writes dirty ones, and moves anonymous pages to swap. If that fails, it kills a process.

Next action: run the box, and compare `Committed_AS` with `MemTotal`."""

def fig2(wide):
    rows = [("Committed_AS after 100 GB", 103504, "103,504 MB", "stone"), ("MemTotal", 7935, "7,935 MB", "butter"),
            ("CommitLimit", 4991, "4,991 MB", "lilac")]
    return bars(rows, 104000, "Bars: after mmap of 100 GB, Committed_AS is 103,504 MB. MemTotal is 7,935 MB and CommitLimit "
                "is 4,991 MB.", 0, wide=wide)

FIG2 = figure(
    "The kernel promised 103,504 MB on a machine with 7,935 MB of RAM",
    "The books of `/proc/meminfo` in the lab box, in MB, after one `mmap` of 100 GB.",
    fig2(True), fig2(False),
    "`promise.c 100 0` on the test Mac, with `vm.overcommit_memory = 1`. Nothing was touched, so RAM use did not change.")

TRY2 = box("in the lab box", """
gcc -O2 -o /tmp/promise os/c/l07/promise.c
/tmp/promise 100 0
/tmp/promise 1000 0
""", "labs/os/c/l07/promise.c")

# ------------------------------------------------------------------ part 4
S3 = """When a page fault pushes a container past its limit and reclaim fails, the kernel kills the process with the highest badness score. The process gets `SIGKILL`, and it cannot clean up.

On the test Mac, in a lab box with a 256 MB limit, `promise.c` reserved 4 GB, touched 192 MB, and died. The shell printed `Killed`, the exit code was 137, and `memory.events` showed `oom_kill 1`. Three runs gave the same result.

A container limit lives in a cgroup, the kernel record for a group of processes that it counts and limits together. A limit of 256 MB writes 268435456 into the file `memory.max` of the group. The kernel charges the group for each page that its processes bring into RAM. When a fault pushes the charge past `memory.max`, the kernel reclaims inside the group first. If that fails, the OOM killer (out of memory) runs on the processes of the group only. In `memory.events`, `max` counts the times the group hit its limit (37 in each run), and `oom_kill` counts the kills.

The killer chooses by size, not by guilt. The man page gives the rule:

1. Each process gets a score from its memory in RAM and in swap, as a share of the allowed memory, 0 to 1000.
2. The kernel adds `oom_score_adj`, a setting from -1000 to 1000.
3. The highest score gets `SIGKILL`. A process at -1000 is never chosen.

So the process that asked for the last page is often not the one that dies. A 1 GB service next to a 50 MB script loses, whichever of them asked last.

An exit code of 137 is 128 plus 9, the number of `SIGKILL`. Each process of the group can be the victim, and nothing in it runs after the signal.

Next action: run the C part of the box, and read `memory.events`."""

def fig3(wide):
    return sequence(
        "Sequence with three parties: promise.c asks the kernel for 4 GB and gets it. It writes new pages, and each fault "
        "charges the cgroup. At 256 MB the charge is over the limit, reclaim frees nothing, and the kernel sends SIGKILL.",
        [(("promise.c", "promise.c"), "sky"), ("Kernel", "stone"), (("cgroup, 256 MB", "cgroup"), "lilac")],
        [("call", 0, 1, ("mmap 4 GB", "mmap 4 GB")), ("reply", 1, 0, ("address", "ok")),
         ("call", 0, 1, ("write: page fault", "fault")), ("call", 1, 2, ("charge the page", "charge")),
         ("reply", 2, 1, ("over memory.max", "over")), ("note", 1, ("reclaim fails", "reclaim fails"), "stone"),
         ("call*", 1, 0, "SIGKILL")], wide=wide)

FIG3 = figure(
    "A page fault over the limit ends in SIGKILL, not in an error code",
    "The steps of the run of `promise.c 4 1024` in a 256 MB lab box, from the top to the bottom.",
    fig3(True), fig3(False),
    "Three runs on the test Mac: killed after 192 MB, exit code 137, `oom_kill 1`.")

TRY3 = box("in the 256 MB lab box", """
gcc -O2 -o /tmp/promise os/c/l07/promise.c
/tmp/promise 4 1024
echo "exit code $?"
grep -E '^(max|oom_kill) ' /sys/fs/cgroup/memory.events
""", "labs/os/c/l07/promise.c")

# ------------------------------------------------------------------ part 5
S4 = """A Java program has two memory limits, and they fail in two ways. `-Xmx` gives an `OutOfMemoryError` that your code sees. The limit of the container gives `SIGKILL`, and your code sees nothing.

`-Xmx` is the limit of the JVM on the Java heap. When the heap is full and the garbage collector cannot free room, the JVM throws `java.lang.OutOfMemoryError: Java heap space`. That is an exception: you get a stack trace, `-XX:+HeapDumpOnOutOfMemoryError` saves a heap dump, and the program decides what happens next.

`memory.max` is the limit of the kernel, and it counts each page of the process in RAM. That is the touched heap and also the memory of the JVM outside the heap. Examples are classes, compiled code and thread stacks. The lesson on memory allocation opens that part. Over the limit, the kernel sends `SIGKILL`. No exception, no heap dump, and exit code 137.

`Hog` holds 1 MB arrays until something stops it. In the 256 MB lab box, in three runs:

- With no `-Xmx`, the JVM gave itself a 121 MB heap. The heap filled first: `OutOfMemoryError`, exit code 1, and `oom_kill` did not move.
- With `-Xmx1g`, the heap limit was 989 MB, larger than the container. After `holding 224 MB`, the kernel killed the JVM: exit code 137, `oom_kill 2`.

So a heap as large as the container is wrong. It hands the last word to the kernel, and a larger `-Xmx` after a kill makes it worse. Keep the heap well under the limit, and check the real RSS of the program under load.

A container that exits with 137 and no exception in the log is the sign of the kernel. Look at `memory.events` of its cgroup.

Next action: run the Java part of the box, and write who stopped each run."""

def heaps(big):
    def draw(s, x, y):
        s.card(x + 70, y + 4, 180, 40, "heap limit 989 MB" if big else "heap limit 121 MB", "sky")
        s.line(x + 160, y + 48, x + 160, y + 84, "ln", True)
        s.card(x + 70, y + 88, 180, 40, "container 256 MB", "lilac")
        s.line(x + 160, y + 132, x + 160, y + 146, "ln", True)
        if big:
            s.card(x + 40, y + 150, 240, 40, "kernel: SIGKILL, 137", "acc")
            s.text(x + 160, y + 216, "the container fills first", "cap mute")
        else:
            s.card(x + 40, y + 150, 240, 40, "JVM: OutOfMemoryError, 1", "mint")
            s.text(x + 160, y + 216, "the heap fills first", "cap mute")
    return draw

L4 = ("Two versions of the same Hog program in a 256 MB container. With a 121 MB heap, the heap fills first, and the JVM "
      "throws OutOfMemoryError with exit code 1. With a 989 MB heap limit, the container fills first, and the kernel "
      "sends SIGKILL with exit code 137.")
V4 = [("Default heap", heaps(False)), ("-Xmx1g", heaps(True))]
FIG4 = figure(
    "The limit that fills first decides who stops the JVM",
    "The same `Hog` in a 256 MB lab box, with two heap limits.",
    compare(L4, 228, *V4), compare(L4, 228, *V4, wide=False),
    "Three runs on the test Mac. With `-Xmx1g`, the last line before the kill was `holding 224 MB`.")

TRY4 = box("in the 256 MB lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l07/demo/Hog.java
for heap in "" -Xmx1g; do
  echo "== java $heap"
  java $heap -cp /tmp/out sfz.os.l07.demo.Hog 2>&1 | grep -v '^\\s*at '
  echo "exit code ${PIPESTATUS[0]}"
  grep -E '^oom_kill ' /sys/fs/cgroup/memory.events
done
""", f"{lab}/demo/java/sfz/os/l07/demo/Hog.java")

BOX256 = "docker run --rm -it --memory 256m --memory-swap 256m -v \"$PWD\":/labs -w /labs sfz-labbox:1 bash"

# ------------------------------------------------------------------ the record
L = {
 "id": "os-07",
 "format": 2,
 "title": "Copy-on-write, mmap and the OOM killer",
 "minutes": 60,
 "goal": "By the end, you can explain why `fork` of a 512 MB process copies almost nothing, and add up shared memory with PSS. You can also read how much the kernel promised, and tell an `OutOfMemoryError` from a kill by the kernel.",
 "before": [
  {"id": "os-02", "idea": "`fork` makes a child process as a copy of the parent, and an exit code above 128 means that a signal ended the process."},
  {"id": "os-06", "idea": "`mmap` only writes down a region, and the kernel gives each page a frame in a page fault on the first touch."}
 ],
 "warmup": {
  "q": "A process with 512 MB in RAM calls `fork`. Right after `fork`, how much RAM does the child have that it does not share with the parent?",
  "options": ["512 MB: the child gets a copy of each page", "0 MB: each page stays shared until one side writes",
              "256 MB: the kernel splits the memory in two", "1 MB: the child copies only its stack"],
  "answer": 1,
  "why": "On the test Mac, in the lab box, the child of `cow.c` showed `Shared` 512 MB and `Private` 0 right after `fork`, in six runs. `fork` copies the page table and marks each entry read-only. A page is copied only at its first write."
 },
 "sections": [
  {"h": "Copy-on-write: how fork copies 512 MB without copying it", "body": S0, "figure": FIG0,
   "refs": [{"title": "proc_pid_smaps_rollup(5), Linux manual page", "url": "https://man7.org/linux/man-pages/man5/proc_pid_smaps_rollup.5.html", "kind": "docs"}],
   "try": {"title": "Fork 512 MB and count the copies", "minutes": 4,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Read the header of `os/c/l07/cow.c`. The second number is N: the child writes one byte in each Nth page.",
              "Write your guess of `Pss`, `Shared` and `Private` of the child after `fork`, and after it writes.",
              "Run the box."],
    "code": TRY0,
    "expect": "One run on the test Mac (`...` marks lines left out):\n\n```text\ncopying 512 MB with memcpy: 24 ms\nparent before fork     Rss  513 MB  Pss  512 MB  Shared    0 MB  Private  512 MB\nfork returned in the child after 1.1 ms\nchild after fork       Rss  513 MB  Pss  256 MB  Shared  512 MB  Private    0 MB\nchild wrote to 32768 of 131072 pages: 32768 page faults in 34 ms (1.04 us each)\nchild after writes     Rss  513 MB  Pss  320 MB  Shared  384 MB  Private  128 MB\nparent after child exit Rss  513 MB  Pss  512 MB  Shared    0 MB  Private  512 MB\n...\nchild wrote to 131072 of 131072 pages: 131072 page faults in 107 ms (0.82 us each)\nchild after writes     Rss  513 MB  Pss  512 MB  Shared    0 MB  Private  512 MB\n```\n\nOne fault for each page written. `Rss` never moves. The times change from run to run."}},
  {"h": "Mapping a file: memory filled from a file instead of zeros", "body": S1, "figure": FIG1,
   "refs": [{"title": "mmap(2), Linux manual page", "url": "https://man7.org/linux/man-pages/man2/mmap.2.html", "kind": "docs"}],
   "try": {"title": "Map a file, then write through both kinds of mapping", "minutes": 4,
    "steps": ["Read `MapFile.java`. It maps a 256 MB file in `/tmp`, reads one byte in each page, then writes `S` and `P` through two mappings.",
              "Write your guess of `RssFile` after the reads, and of the letter that reaches the file.",
              "Run the box in the lab box. The program deletes the file at the end."],
    "code": TRY1,
    "expect": "One run on the test Mac:\n\n```text\nbefore map     RssAnon   23 MB   RssFile   21 MB\nafter map      RssAnon   32 MB   RssFile   22 MB\nafter reading  RssAnon   33 MB   RssFile  278 MB\nmaps: ffff3c000000-ffff4c000000 r--s 00000000 00:3c 1717051                    /tmp/ledger.dat\nfile bytes 0-1: 'S' 0   private mapping sees 'S' 'P'\n```\n\nThe map costs nothing, and the reads bring 256 MB into `RssFile`. The region is `r--s`: readable and shared. The 9 to 10 MB that `RssAnon` gains at the map is the JVM, which loads its own classes."}},
  {"h": "Overcommit: the kernel promises more memory than it has", "body": S2, "figure": FIG2,
   "refs": [{"title": "Overcommit accounting (kernel documentation)", "url": OVERCOMMIT, "kind": "docs"}],
   "try": {"title": "Ask for 100 GB and 1,000 GB", "minutes": 2,
    "steps": ["Read the header of `os/c/l07/promise.c`. With 0 as the second number, it touches nothing.",
              "Write your guess: do 100 GB and 1,000 GB work on a machine with 8 GB?",
              "Run the box in the lab box."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\nvm.overcommit_memory = 1\nbefore mmap      CommitLimit   4991 MB   Committed_AS    1104 MB   MemTotal  7935 MB\nmmap of 100 GB returned 0xffe694400000\nafter mmap       CommitLimit   4991 MB   Committed_AS  103504 MB   MemTotal  7935 MB\nvm.overcommit_memory = 1\nbefore mmap      CommitLimit   4991 MB   Committed_AS    1104 MB   MemTotal  7935 MB\nmmap of 1000 GB returned 0xff05bce00000\nafter mmap       CommitLimit   4991 MB   Committed_AS 1025104 MB   MemTotal  7935 MB\n```\n\nBoth calls work. `Committed_AS` before the call includes the promises of other containers, so your number can be different."}},
  {"h": "The OOM killer: who pays when the promises come due", "body": S3, "figure": FIG3,
   "refs": [{"title": "proc_pid_oom_score_adj(5), Linux manual page", "url": OOMADJ, "kind": "docs"},
            {"title": "Control Group v2: memory (kernel documentation)", "url": CGROUP2, "kind": "docs"}],
   "try": {"title": "Get killed by the kernel", "minutes": 3,
    "steps": [f"From the `labs` folder, start a lab box with a 256 MB limit: `{BOX256}`.",
              "Write your guess: how far does `promise.c` get in 4 GB?",
              "Run the box. The program runs as a child of `bash`, so the box survives the kill."],
    "code": TRY3,
    "expect": "One run on the test Mac:\n\n```text\nvm.overcommit_memory = 1\nbefore mmap      CommitLimit   4991 MB   Committed_AS    1062 MB   MemTotal  7935 MB\nmmap of 4 GB returned 0xfffea2600000\nafter mmap       CommitLimit   4991 MB   Committed_AS    5158 MB   MemTotal  7935 MB\ntouched   64 MB, RSS   65 MB\ntouched  128 MB, RSS  129 MB\ntouched  192 MB, RSS  193 MB\nKilled\nexit code 137\nmax 37\noom_kill 1\n```\n\n`MemTotal` still says 7,935 MB in a 256 MB container: `/proc/meminfo` shows the whole virtual machine, and the limit is in `/sys/fs/cgroup/memory.max`. The `Killed` line of bash also names the pid and the command."}},
  {"h": "Two limits for a JVM: OutOfMemoryError or SIGKILL", "body": S4, "figure": FIG4,
   "refs": [{"title": "Control Group v2: memory (kernel documentation)", "url": CGROUP2, "kind": "docs"}],
   "try": {"title": "Get stopped by the JVM, then by the kernel", "minutes": 3,
    "steps": ["Keep the 256 MB lab box of the box above.",
              "Write your guess for each run: does the JVM or the kernel stop `Hog`?",
              "Run the box, and compare the exit codes and `oom_kill`."],
    "code": TRY4,
    "expect": "One run on the test Mac, after the C part of the box above:\n\n```text\n== java \nmax heap 121 MB\nholding 32 MB\nholding 64 MB\nholding 96 MB\nException in thread \"main\" java.lang.OutOfMemoryError: Java heap space\nexit code 1\noom_kill 1\n== java -Xmx1g\nmax heap 989 MB\nholding 32 MB\n...\nholding 224 MB\nexit code 137\noom_kill 2\n```\n\nThe JVM with its own heap stopped itself with an exception. With `-Xmx1g`, there is no exception and no stack trace: only 137, and a second `oom_kill`."}}
 ],
 "analogy": "A café kitchen has one recipe binder. A second cook gets the promise of an own copy. The manager does not copy the binder. Both cooks share it, and each page gets a sticker: ask before you write. A cook who wants to change a page gets a copy of that one page. The manager is the kernel, a sheet is a frame, and a sticker is a read-only entry.\n\nThe manager promises copies to each cook and buys paper only when a cook writes. When the paper runs out in a shift, the manager sends home the cook with the most pages. That cook did not always ask last. The picture breaks there: a real manager asks first, and the kernel sends `SIGKILL` with no warning.",
 "in_your_world": "You meet copy-on-write in each Redis snapshot: each page that the parent writes during the snapshot is copied, so memory grows with the write load. You meet PSS when you add up the memory of worker processes that share code. You meet the OOM killer as a pod or a container that exits with 137 and no exception in its log. Check `memory.events` of its cgroup before you raise `-Xmx`.",
 "mistake": "The usual mistake is to set `-Xmx` equal to the memory limit of the container, and to raise it after a kill. The heap is only part of the JVM, so the container fills first, and the kernel kills the JVM with no stack trace. Keep the heap well under the limit, and size the limit from the RSS under load.",
 "compare": {
  "title": "One Hog, two heap limits, in a 256 MB container",
  "a": {"label": "Default heap: the JVM stops it", "lang": "text", "title": "java -cp /tmp/out sfz.os.l07.demo.Hog",
        "src": "max heap 121 MB\nholding 32 MB\nholding 64 MB\nholding 96 MB\nException in thread \"main\" java.lang.OutOfMemoryError: Java heap space\nexit code 1\noom_kill 1"},
  "b": {"label": "-Xmx1g: the kernel stops it", "lang": "text", "title": "java -Xmx1g -cp /tmp/out sfz.os.l07.demo.Hog",
        "src": "max heap 989 MB\nholding 32 MB\n...\nholding 224 MB\nexit code 137\noom_kill 2"},
  "note": "The same program and the same container. With a heap under the limit, the program sees an exception and can log it. With a heap over the limit, the kernel kills it, and the only traces are the exit code and the count in `memory.events`."
 },
 "worked": {
  "title": "Read a container that exited with 137",
  "steps": [
   {"say": "Start from the exit code. 137 is 128 plus 9, so a `SIGKILL` ended the process. An `OutOfMemoryError` ends the JVM with exit code 1.", "lang": "text",
    "code": "exit code 137   -> SIGKILL (9)\nexit code 1     -> the JVM ended itself, for example after OutOfMemoryError"},
   {"say": "Read the counts of the cgroup. `oom_kill` above 0 means that the kernel killed a process of the group at its limit.", "lang": "bash",
    "code": "cat /sys/fs/cgroup/memory.max\n# 268435456\ngrep -E '^(max|oom_kill) ' /sys/fs/cgroup/memory.events\n# max 37\n# oom_kill 1"},
   {"say": "Compare the heap limit with the container limit. A heap limit over the container limit hands the last word to the kernel.", "lang": "text",
    "code": "max heap 989 MB   >  memory.max 256 MB   -> the kernel decides\nmax heap 121 MB   <  memory.max 256 MB   -> the JVM decides"},
   {"say": "Fix the size: a smaller heap, or a larger limit from the RSS under load. Then run the same load again and read `oom_kill`.", "lang": "text",
    "code": "java -Xmx1g ...  -> exit 137, oom_kill 2\njava ...         -> OutOfMemoryError, exit 1, oom_kill unchanged"}
  ]
 },
 "lab": {
  "title": "Build a copy-on-write memory model with an OOM killer",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/os/l07/CopyOnWrite.kt", f"{lab}/test/resources/sfz/os/l07/cow-512m.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 failed. `cow-512m.txt` is a real run of `cow.c` that one test replays.",
   "Write `fork`: the child gets a read-only entry on the same frame for each page of the parent.",
   "Write `write`, the decisions of the fault handler: `ZERO_FILL`, `NONE`, `REUSE` or `COPY`. Return `KILLED` when `frameFor` gives null.",
   "Write `smaps` and `oomVictim`.",
   "Run the tests again: all 9 pass. Read the last test: a snapshot child whose parent rewrites each page."
  ],
  "hints": [
   "In `fork`, set `pte.writable = false` on the entry of the parent before you make `Pte(pte.frame, writable = false)` for the child, and call `ram.share` on the frame.",
   "In the `COPY` case, release the old frame only after you have the new one. If `frameFor` returns null, the old frame still belongs to this entry.",
   "PSS is the sum of `1.0 / ram.refCount(frame)`. Badness is `rss + oomScoreAdj * ram.limit / 1000`; use `>=`, so a newer process wins a tie."
  ],
  "done_when": "All 9 tests in `CopyOnWriteTest` pass with `./gradlew :os:test --tests 'sfz.os.l07.*'`."
 },
 "drill": {
  "title": "Add up shared memory",
  "minutes": 4,
  "prompt": "Close the lesson. A parent with 512 MB forks. The child writes to one page in four. Write `Shared`, `Private` and `Pss` of the child, and the RAM that the two use together. Then write what decides which process the OOM killer chooses.",
  "answer": {"lang": "text",
             "src": "after fork:    child Shared 512 MB, Private 0,      Pss 256 MB\nafter writes:  child Shared 384 MB, Private 128 MB, Pss 384/2 + 128 = 320 MB\nparent:        Shared 384 MB, Private 128 MB, Pss 320 MB\ntogether:      384 + 128 + 128 = 640 MB = 320 + 320 (add PSS, not RSS: 513 + 513)\n\nOOM victim: the highest badness = memory in RAM and swap, as a share of the limit,\n            plus oom_score_adj (-1000 to 1000); -1000 is never chosen"}
 },
 "recap": [
  "`fork` copies the page table and marks each entry read-only, and the kernel copies a page only at its first write.",
  "A file mapping points the page table at the page cache: a shared mapping writes the file, and a private mapping writes a copy.",
  "Linux overcommits: `mmap` of 100 GB works on 8 GB of RAM, and `Committed_AS` counts each promise.",
  "A page fault over a cgroup limit that reclaim cannot fix ends in `SIGKILL` for the process with the highest badness.",
  "`-Xmx` gives an `OutOfMemoryError` that your code sees, and the container limit gives a kill with exit code 137."
 ],
 "quiz": [
  {"q": "A shell runs a command with `fork` and then `exec`. The parent is a Java program with 2 GB of touched memory in 4 KB pages. What does that `fork` cost with copy-on-write?",
   "options": ["A 2 GB copy, which `exec` then drops", "A page table for 2 GB, and few page copies",
               "Nothing, because the child shares the page table", "Half of 2 GB, because only the heap is copied"],
   "answer": 1, "from": "os-02",
   "why": "`fork` copies the page table, about 1 MB of entries for each 512 MB of pages, and marks each entry read-only. The child writes a few pages before `exec`, so few pages are copied. Each process needs its own table, so the child cannot share the table of the parent."},
  {"q": "A program and three forked copies each show RSS 900 MB in `ps`. `smaps_rollup` gives each one `Pss` 300 MB. How much RAM do the four use together?",
   "options": ["3.6 GB: four times 900 MB", "900 MB: they all use the same memory",
               "About 1.2 GB: the sum of the PSS values", "300 MB: PSS is the shared part"],
   "answer": 2,
   "why": "PSS splits each shared page among its sharers, so the PSS values add up to the real total. RSS counts a shared page in full in each process. In `cow.c`, RSS said 513 MB for each process while the two used 640 MB, the sum of their PSS."},
  {"q": "A program maps a 1 GB file with `MapMode.PRIVATE` and changes a few entries in memory for a test. What happens to the file on disk?",
   "options": ["The kernel writes the changed pages to the file later", "Nothing: each changed page became a private copy",
               "The write fails, because the mapping is private", "The file changes, and other mappers see it at once"],
   "answer": 1,
   "why": "A private mapping is copy-on-write. The first write to a page copies it into an anonymous page of the process, and the file stays as it was. In `MapFile`, the private write `P` never reached the file."},
  {"q": "A container with a 2 GB limit runs a JVM with `-Xmx1800m`. After hours, it exits with 137, and the log ends in the middle of a request with no exception. What happened?",
   "options": ["An `OutOfMemoryError` was thrown, and its log line was lost", "The JVM crashed in its own native code",
               "The kernel killed the JVM when its RSS reached 2 GB", "The orchestrator stopped it for a health check"],
   "answer": 2,
   "why": "137 is `SIGKILL`. The heap can grow to 1,800 MB, and the JVM also needs memory outside the heap. So the total RSS reached the limit first. `memory.events` of the cgroup shows the `oom_kill`. In the lab box, `-Xmx1g` in 256 MB gave the same result."},
  {"q": "In one container, a JVM with 1.2 GB in RAM and a 50 MB script share a 1.5 GB limit. The script asks for 300 MB more, and reclaim fails. Both have `oom_score_adj` 0. Which process dies?",
   "options": ["The JVM: it has by far the highest badness", "The script: it asked for the memory",
               "Both, because the whole group is over its limit", "Neither: the request fails with ENOMEM"],
   "answer": 0,
   "why": "The OOM killer chooses by memory, not by the last request. The JVM holds far more of the allowed memory, so its score is the highest. Under overcommit, the request of the script returns an address, and the failure comes later, in a page fault."}
 ],
 "terms": [
  {"term": "Copy-on-write", "plain": "Share each page after `fork`, and copy a page only at the first write to it."},
  {"term": "PSS", "plain": "Proportional set size: RSS with each shared page split among its sharers, so the values add up."},
  {"term": "Anonymous memory", "plain": "Memory that belongs to no file, such as the heap and the stacks. It starts as zeros."},
  {"term": "Page cache", "plain": "The copy of file data in RAM that the kernel keeps and all programs share."},
  {"term": "Overcommit", "plain": "The kernel promises more memory than RAM plus swap, because most promises are never used."},
  {"term": "cgroup", "plain": "A kernel group of processes that the kernel counts and limits together, such as a container."},
  {"term": "OOM killer", "plain": "The part of the kernel that kills the process with the highest badness when memory runs out."},
  {"term": "oom_score_adj", "plain": "A value from -1000 to 1000 added to the badness of a process; -1000 is never chosen."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our service died with exit code 137, so raise `-Xmx`.\" Explain what 137 means, why a larger heap makes it worse, and what you check.",
  "answer": "137 is 128 plus 9: a `SIGKILL`. In a container, that is the OOM killer, which acted because the RSS of the process passed the cgroup limit. The heap is only part of the JVM, so a larger `-Xmx` lets the heap push the total over the limit sooner. I check `oom_kill` in `memory.events`, then the RSS under load, and I keep the heap well under the limit."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the overcommit accounting page of the kernel documentation for the exact modes. The cgroup v2 documentation explains `memory.high`, a soft limit that slows a group with reclaim and never kills.\n\nThe man page of `oom_score_adj` explains how the score is computed, and how a process can lower its own risk."
 },
 "sources": [
  {"title": "Overcommit accounting (kernel documentation)", "url": OVERCOMMIT},
  {"title": "proc_pid_oom_score_adj(5), Linux manual page", "url": OOMADJ},
  {"title": "Control Group v2 (kernel documentation)", "url": CGROUP2},
  {"title": "mmap(2), Linux manual page", "url": "https://man7.org/linux/man-pages/man2/mmap.2.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os07_stage.py)
from os07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
