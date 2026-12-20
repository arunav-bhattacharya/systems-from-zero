"""Lesson batch-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch02.py

The running example: one day of the access log of a payments API, 2,000,000 lines and 231 MB, written by
labs/sim/src/demo/kotlin/sfz/batch/l02/demo/WriteLogDemo.kt. Each number and each output in the text comes from a
run on the test Mac (Apple M2 Max) or in the lab box on it, or from a source that the text names. The runs are listed
in brief/retrofit/batch-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/batch/l02/demo"
BOX = "docker compose -f env/labbox.yml run --rm box"

# ------------------------------------------------------------------ part 1
S0 = """Pick the field, sort it, and count each run of equal lines. One line of shell gives the five busiest paths of a log of 2,000,000 lines:

```bash
awk '{print $7}' access.log | sort | uniq -c | sort -rn | head -5
```

The log is one day of a payments API behind NGINX, written by the demo of this lesson: 231 MB. Its first line:

```text
10.0.23.180 - - [07/Nov/2026:00:00:00 +0000] "POST /v1/payments/pay_0556303 HTTP/1.1" 201 1652 "-" "curl/8.11.1"
```

Read the pipeline from the left:

1. `awk '{print $7}'` prints the seventh field of each line: the path.
2. `sort` puts the paths in order.
3. `uniq -c` turns each run of equal lines into one line with a count.
4. `sort -rn` orders those lines by the count, largest first.
5. `head -5` keeps five lines.

In the lab box, the answer was `/v1/authorizations` with 100,759 requests, then `/v1/captures` with 59,071.

Why the first `sort`? `uniq` compares each line only with the line before it. So it counts only copies that are next to each other. Without the sort, `uniq -c` printed `/v1/authorizations` on 95,760 separate lines, and its largest count was 4. No program reported an error.

So the job must bring equal keys together. The key is the value that you group by, here the path. That step is the expensive part of each batch job in this track, on one machine and on many.

This is a batch job: its input exists before it starts and does not change. If the `awk` part is wrong, fix it and run it again. The log is untouched.

Next action: write the log with the demo, and run the pipeline in the lab box."""


def panel(sorted_):
    keys = ["auth", "auth", "auth", "captures"] if sorted_ else ["auth", "captures", "auth", "auth"]
    outs = [("3  auth", "mint"), ("1  captures", "mint")] if sorted_ else [("1  auth", "mint"), ("1  captures", "mint"), ("2  auth", "acc")]

    def draw(s, x, y):
        for i, k in enumerate(keys):
            s.card(x + 10, y + i * 34, 110, 28, k, "peach")
        s.line(x + 128, y + 62, x + 172, y + 62, "ln", True)
        s.text(x + 150, y + 52, "uniq -c", "cap sm mute")
        for i, (t, hue) in enumerate(outs):
            s.card(x + 180, y + 10 + i * 34, 130, 28, t, hue)
    return draw


L0 = ("Two versions of one input to uniq -c. Unsorted, the keys are auth, captures, auth, auth, and uniq prints 1 auth, "
      "1 captures, 2 auth: auth is split. Sorted, the keys are auth, auth, auth, captures, and uniq prints 3 auth, 1 captures.")
FIG0 = figure(
    "Unsorted, uniq -c splits one key into counts",
    "Four keys go into `uniq -c`, which compares each line with the line before it.",
    compare(L0, 136, ("Unsorted input", panel(False)), ("Sorted input", panel(True))),
    compare(L0, 136, ("Unsorted input", panel(False)), ("Sorted input", panel(True)), wide=False),
    "On the full log, unsorted input put `/v1/authorizations` on 95,760 lines, each with a count of 4 or less.")

TRY0 = sh("in the lab box", r"""
cd /labs/sim/build/l02
awk '{print $7}' access.log | sort | uniq -c | sort -rn | head -5

# without the first sort: on how many lines does one path appear?
awk '{print $7}' access.log | uniq -c | grep -c ' /v1/authorizations$'
awk '{print $7}' access.log | uniq -c | sort -rn | head -3
""")

# ------------------------------------------------------------------ part 2
S1 = """Build the job from small programs that read and write lines, and let the shell connect them. Each stage then has one job, and you change one stage without a change to the others.

Doug McIlroy, the inventor of the Unix pipe, wrote the rules down in a foreword to the Bell System Technical Journal in 1978. The first rule is "Make each program do one thing well." The second rule says that the output of each program can become the input of another program.

The pipeline follows both. `sort` knows nothing about logs. Change `$7` to `$9`, and the same pipeline counts status codes. In the lab box, that gave 1,444,861 lines with 201 and 60,268 lines with 402, the code for a declined card.

The `|` is a pipe. The kernel runs each program as its own process and connects the output of one to the input of the next. The pipe(7) manual gives these facts:

- A pipe holds 65,536 bytes by default on Linux.
- A writer to a full pipe waits until the reader takes data. A slow stage slows the stages before it, and memory does not fill. That is backpressure.
- When the reader exits, the next write of the writer gets the signal SIGPIPE, and the writer stops.

The last fact makes `head` cheap. In the lab box, `awk '{print $7}' access.log | head -3` took 0.008 s in three runs. The same `awk` on the full file took 0.47 to 0.48 s.

The stages line up with MapReduce, the subject of the lesson on HDFS and MapReduce. `awk` is the map: it turns each record into a key. The first `sort` is the shuffle: it brings equal keys together. `uniq -c` is the reduce: it writes one result for each group. MapReduce keeps the small steps and the input that does not change. It replaces the pipe with files on many machines, and the local sort with a sort across machines.

Next action: change `$7` to `$9` in the pipeline, and run it."""

FIG1 = figure(
    "The first sort is the shuffle of the pipeline",
    "The stages of the pipeline from left to right, with the MapReduce name of each.",
    flow("Flow in four stages: awk prints the path, the map. sort brings equal paths together, the shuffle. uniq -c "
         "counts each group, the reduce. sort -rn and head rank the counts.",
         [("awk $7", "map: one key", "sky"), ("sort", "shuffle", "acc"),
          ("uniq -c", "reduce: counts", "mint"), ("sort -rn, head", "top five", "stone")]),
    flow("Flow in four stages: awk is the map, sort is the shuffle, uniq -c is the reduce, sort -rn and head rank the counts.",
         [("awk $7", "map: one key", "sky"), ("sort", "shuffle", "acc"),
          ("uniq -c", "reduce: counts", "mint"), ("sort -rn, head", "top five", "stone")], wide=False),
    "Each stage is its own process. The kernel connects them with pipes of 65,536 bytes (pipe(7)).")

TRY1 = sh("in the lab box, in /labs/sim/build/l02", r"""
awk '{print $9}' access.log | sort | uniq -c | sort -rn

TIMEFORMAT='%R s'
time (awk '{print $7}' access.log | head -3)
time (awk '{print $7}' access.log > /dev/null)
""")

# ------------------------------------------------------------------ part 3
S2 = """Count with a hash map when the distinct keys fit in memory. One pass, one lookup for each line, and no sort:

```bash
awk '{n[$7]++} END {for (p in n) print n[p], p}' access.log | sort -rn | head -5
```

This is hash aggregation. In the lab box it printed the same five lines as the sorted pipeline. The last `sort` orders only the distinct paths, not the 2,000,000 lines.

What must fit? Not the lines: the distinct keys. A count by status code needs 5 entries. A count by raw path needs one entry for each payment page, such as `/v1/payments/pay_0556303`. This log has 351,305 distinct paths. `/usr/bin/time` showed 41 MB of memory for the `awk` map in three runs.

On the JVM, an entry costs more than its key. `HashMemoryDemo` counts 1,000,000 distinct paths of 24 bytes in a `HashMap<String, Long>`. On the test Mac, with OpenJDK 25, the map took 111 MB of heap: 111 bytes for each entry, in three runs. At that rate, 50 million idempotency keys need more than 5 GB.

The demo then starts a second JVM with a heap of 64 MB and adds new paths. It failed with `OutOfMemoryError` after 616,799 to 616,920 paths. It did not slow down first: the map must hold each distinct key until the last line.

So count the distinct keys, not the lines, and then choose:

1. Status, endpoint, shop, currency: a hash map almost always fits.
2. Card number, idempotency key, raw path: estimate distinct keys times bytes for each entry first.

Next action: run `HashMemoryDemo`, and divide 64 MB by 111 bytes before you read its last line."""

ROWS2 = [("5 status codes", 0.000555, "0.0006 MB", "stone"), ("351,305 paths", 39.0, "39 MB", "butter"),
         ("1,000,000 paths", 111.0, "111 MB", "butter")]
L2 = ("Bar chart of the heap that a HashMap of counts needs at 111 bytes for each entry: 5 status codes 0.0006 MB, "
      "351,305 paths 39 MB, 1,000,000 paths 111 MB. A dashed mark shows a heap of 64 MB. The bar of 1,000,000 paths has the accent.")
FIG2 = figure(
    "A million paths do not fit in a 64 MB heap",
    "Heap for a `HashMap<String, Long>` of counts, at the 111 bytes for each entry that `HashMemoryDemo` measured. In the wide drawing, the dashed mark is a heap of 64 MB.",
    bars(ROWS2, 120, L2, 2, ref=(64, "heap of 64 MB")), bars(ROWS2, 120, L2, 2, wide=False),
    "111 MB for 1,000,000 entries is measured; the other two bars are 111 bytes times the key count. The 64 MB JVM failed after about 617,000 paths.")

# ------------------------------------------------------------------ part 4 (the video "external-sort" sits here)
S3 = """Sort more than fits in memory in two phases: sort chunks that fit, then merge the sorted chunks. That is an external merge sort, and its memory stays small however many keys come in.

1. Make runs. Sort a buffer of lines in memory, and write it to a temporary file. That sorted file is a run.
2. Merge. Keep the first line of each open run in a priority queue. Write the smallest line, and refill from its run.

A priority queue always gives back its smallest item.

The number of runs that one merge reads at once is the fan-in. With more runs than the fan-in, the sort merges groups of runs, then merges the results. Each round over all the data is a pass. A pass turns r runs into r / fan-in, rounded up. 100 GB with a 1 GB buffer gives 100 runs. A fan-in of 16 needs two merge passes: 100, then 7, then 1.

GNU sort does this alone. In the lab box (GNU coreutils 9.4), the 2,000,000 paths were 46 MB. `sort -S 4M` set a buffer of 4 MB, and `strace` counted the temporary files:

| `--batch-size` (fan-in) | Temporary files |
|---|---|
| 64 | 74 |
| 16 | 77 |
| 2 | 144 |

The counts fit 73 runs. With 64, the sort merged 64 runs into one file, and then merged it with the other 9: 73 + 1. With 16, it needed 4 extra files, and with 2, it needed 71. Without `--batch-size`, it also wrote 77 files.

With the 4 MB buffer, `sort` used 6.8 MB of memory and 0.43 to 0.44 s, in three runs. With its own buffer, it used 300 MB, wrote no temporary file, and took 0.17 to 0.19 s. So sorting trades disk passes for memory, and it gets slower as the input grows. It does not fail.

Set `LC_ALL=C` too. The help of `sort` says that it gives the traditional order of byte values.

Next action: run the box, and predict which fan-in writes the most files before you read the output."""

ROWS3 = [("fan-in 64", 74, "74 files", "lilac"), ("fan-in 16", 77, "77 files", "lilac"), ("fan-in 2", 144, "144 files", "lilac")]
L3 = ("Bar chart of the temporary files of GNU sort for 73 runs: fan-in 64 74 files, fan-in 16 77 files, fan-in 2 144 files. "
      "The bar of fan-in 2 has the accent.")
FIG3 = figure(
    "A fan-in of 2 writes 144 files for 73 runs",
    "Temporary files that `sort -S 4M` created for 46 MB of paths, counted with `strace`. In the wide drawing, the dashed mark is the 73 runs.",
    bars(ROWS3, 150, L3, 2, ref=(73, "73 runs")), bars(ROWS3, 150, L3, 2, wide=False),
    "Lab box on the test Mac, GNU sort 9.4, `LC_ALL=C`. Each count above 73 is one merged file.")

TRY3 = sh("in the lab box", r"""
cd /tmp
awk '{print $7}' /labs/sim/build/l02/access.log > paths.txt    # 2,000,000 keys, 46 MB
wc -lc paths.txt
export LC_ALL=C
mkdir -p runs
for b in 16 64 2; do
  strace -f -qq -e trace=openat -o trace.txt sort -S 4M --batch-size=$b -T /tmp/runs paths.txt > sorted.txt
  echo "batch-size $b: $(grep -c 'runs/sort.*O_CREAT' trace.txt) temporary files"
done
/usr/bin/time -f '%M KB max memory, %e s' sort -S 4M -T /tmp/runs paths.txt > /dev/null
/usr/bin/time -f '%M KB max memory, %e s' sort -T /tmp/runs paths.txt > /dev/null
""")

# ------------------------------------------------------------------ part 5
S4 = """Time the pipeline one stage longer at a time, and fix the slowest stage. In the lab box, the slowest stage was the sort in a UTF-8 locale, not the reading.

| Command, in the lab box | Three runs |
|---|---|
| `cat access.log` | 0.08 to 0.10 s |
| `awk '{print $7}'` | 0.49 to 0.69 s |
| `awk` into `sort`, locale en_US.UTF-8 | 5.38 to 5.63 s |
| `awk` into `sort`, `LC_ALL=C` | 0.96 to 1.03 s |
| the full pipeline, `LC_ALL=C` | 1.14 to 1.16 s |

The file was in the page cache, so `cat` read 231 MB in a tenth of a second. The UTF-8 sort was about 5 times as slow as the byte sort. On macOS, the same pipeline with the tools of the Mac gave the same counts in 13 s.

A famous example makes the same point. In 2014, Adam Drake answered a post of Tom Hayden. Hayden counted chess results with Hadoop on 7 `c1.medium` machines: about 1.75 GB in 26 minutes, about 1.14 MB per second. Drake used `find`, `xargs -P4` and `mawk` on his laptop: 3.46 GB in about 12 seconds, about 270 MB per second. Plain `cat` read at 272 MB per second, so his pipeline ran at the speed of his disk. His job kept three counters in `mawk`, a hash map of three keys, and never sorted.

His headline says 235 times faster, with an assumption of linear scaling. The raw times are 26 minutes against 12 seconds, about 130 times, on twice the data.

One machine stops being enough in clear cases. The input is larger than its disks. The job misses its deadline even at disk speed. A job of hours must survive the loss of a machine. Then you need storage across machines, a scheduler, and a sort across machines.

Next action: run the five timings, and mark the line that takes the most time."""

ROWS4 = [("cat", 0.079, "0.08 s", "stone"), ("awk", 0.515, "0.52 s", "sky"), ("awk | sort, UTF-8", 5.424, "5.42 s", "lilac"),
         ("awk | sort, C", 0.960, "0.96 s", "lilac"), ("full pipeline, C", 1.156, "1.16 s", "mint")]
L4 = ("Bar chart of the time of each stage, first run in the lab box: cat 0.08 s, awk 0.52 s, awk into sort in UTF-8 "
      "5.42 s, awk into sort with LC_ALL=C 0.96 s, the full pipeline with LC_ALL=C 1.16 s. The UTF-8 sort has the accent.")
FIG4 = figure(
    "The UTF-8 sort takes most of the time",
    "Seconds for the pipeline, one stage longer at a time, on the 231 MB log.",
    bars(ROWS4, 5.6, L4, 2), bars(ROWS4, 5.6, L4, 2, wide=False),
    "First of three runs in the lab box (GNU sort 9.4, mawk 1.3.4). The other runs moved each time, and kept the order.")

TRY4 = sh("in the lab box, in /labs/sim/build/l02", r"""
TIMEFORMAT='%R s'
time (cat access.log > /dev/null)
time (awk '{print $7}' access.log > /dev/null)
time (awk '{print $7}' access.log | sort > /dev/null)
time (awk '{print $7}' access.log | LC_ALL=C sort > /dev/null)
time (export LC_ALL=C; awk '{print $7}' access.log | sort | uniq -c | sort -rn | head -5 > /dev/null)
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-02",
 "format": 2,
 "title": "Batch on one machine: pipes, sorting and hashing",
 "minutes": 60,
 "goal": "By the end, you can read a shell pipeline as a batch job. You can choose between a hash map and a sort from the number of distinct keys. You can also compute the runs and merge passes of an external sort.",
 "before": [
  {"id": "sql-04", "idea": "GROUP BY puts the rows of each key into one group, and the database computes one aggregate for each group."},
  {"id": "batch-01", "idea": "A full scan costs the bytes that it reads divided by the bandwidth of the slowest stage."}
 ],
 "warmup": {
  "q": "A JVM with a heap of 64 MB counts distinct paths of 24 bytes in a `HashMap<String, Long>`. After how many distinct paths does it fail?",
  "options": ["About 2.6 million, 64 MB divided by 24 bytes",
              "About 600,000",
              "About 60,000",
              "Never, because the garbage collector frees old entries"],
  "answer": 1,
  "why": "On the test Mac, `HashMemoryDemo` measured 111 bytes for each entry. The 64 MB JVM threw `OutOfMemoryError` after 616,799 to 616,920 paths in three runs. The entry object, the `String`, its bytes and the boxed `Long` each cost memory. The collector cannot free an entry that the map still holds."
 },
 "sections": [
  {"h": "Five programs count the busiest paths", "body": S0, "figure": FIG0,
   "try": {"title": "Count the busiest paths", "minutes": 4,
    "steps": ["From the `labs` folder, run `./gradlew :sim:demo -Pmain=sfz.batch.l02.demo.WriteLogDemoKt`.",
              f"Start the lab box: `{BOX}`. The `labs` folder is `/labs` inside it.",
              "Predict on how many lines `/v1/authorizations` appears without the first sort.",
              "Run the box."],
    "code": TRY0,
    "expect": "The demo printed `wrote build/l02/access.log: 2,000,000 lines, 231,439,763 bytes, 351,305 distinct paths`. Then, in the lab box:\n\n```text\n 100759 /v1/authorizations\n  59071 /v1/captures\n  41915 /healthz\n  32574 /v1/refunds\n  26302 /v1/tokens\n95760\n      4 /v1/captures\n      4 /v1/captures\n      4 /v1/captures\n```\n\nThe log is the same on each computer: the demo uses a fixed seed. The tools of macOS give the same counts with no spaces in front."}},
  {"h": "Small programs, pipes, and the shuffle", "body": S1, "figure": FIG1,
   "refs": [{"title": "Unix philosophy (with the 1978 foreword of McIlroy, Pinson and Tague)", "url": "https://en.wikipedia.org/wiki/Unix_philosophy", "kind": "read"},
            {"title": "pipe(7): pipe capacity and SIGPIPE (Linux manual)", "url": "https://man7.org/linux/man-pages/man7/pipe.7.html", "kind": "docs"}],
   "try": {"title": "Change one stage, keep the rest", "minutes": 3,
    "steps": ["In the lab box, run the first command of the box: it counts status codes.",
              "Predict: is `awk | head -3` as slow as `awk` on the full file?",
              "Run the two timings."],
    "code": TRY1,
    "expect": "```text\n1444861 201\n 454728 200\n  60268 402\n  20076 500\n  20067 404\n/v1/payments/pay_0556303\n/v1/authorizations\n/v1/payments/pay_0006585\n0.008 s\n0.468 s\n```\n\n`head` exits after three lines, so `awk` gets SIGPIPE at its next write and stops. Three runs gave 0.008 s and 0.47 to 0.48 s. Your times can be different; the gap stays."}},
  {"h": "A hash map counts in one pass", "body": S2, "figure": FIG2,
   "try": {"title": "Measure a HashMap, then fill a heap", "minutes": 3,
    "steps": ["Read `HashMemoryDemo.kt`. Part 2 starts a second JVM with `-Xmx64m`.",
              "Divide 64 MB by 111 bytes, and write the number.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/HashMemoryDemo.kt", "sfz.batch.l02.demo.HashMemoryDemoKt"),
    "expect": "```text\n1,000,000 distinct 24-byte paths: about 111 MB of heap, 111 bytes per entry\n-Xmx64m: OutOfMemoryError after 616,920 distinct paths (Java heap space)\n```\n\nThree runs on the test Mac gave 616,920, 616,828 and 616,799 paths. The JVM was OpenJDK 25; another JVM can give another count."}},
  {"h": "External merge sort: runs, then merges", "body": S3, "figure": FIG3,
   "refs": [{"title": "GNU coreutils manual: sort invocation", "url": "https://www.gnu.org/software/coreutils/manual/html_node/sort-invocation.html", "kind": "docs"}],
   "try": {"title": "Count the runs of GNU sort", "minutes": 5,
    "steps": ["In the lab box, run the first five lines of the box: they write the 46 MB of paths.",
              "Predict which fan-in writes the most temporary files.",
              "Run the loop, then the two `/usr/bin/time` lines."],
    "code": TRY3,
    "expect": "```text\n 2000000 46478507 paths.txt\nbatch-size 16: 77 temporary files\nbatch-size 64: 74 temporary files\nbatch-size 2: 144 temporary files\n6836 KB max memory, 0.44 s\n299604 KB max memory, 0.18 s\n```\n\nThe counts were the same in each run. The times moved between runs: 0.43 to 0.44 s and 0.17 to 0.19 s."}},
  {"h": "Find the slow stage", "body": S4, "figure": FIG4,
   "refs": [{"title": "Adam Drake: Command-line tools can be 235x faster than your Hadoop cluster (2014)", "url": "https://adamdrake.com/command-line-tools-can-be-235x-faster-than-your-hadoop-cluster.html", "kind": "read"}],
   "try": {"title": "Time each stage", "minutes": 3,
    "steps": ["In the lab box, go to `/labs/sim/build/l02`.",
              "Predict the slowest stage: the read, the field, or the sort.",
              "Run the five timings of the box."],
    "code": TRY4,
    "expect": "The first run in the lab box:\n\n```text\n0.079 s\n0.515 s\n5.424 s\n0.960 s\n1.156 s\n```\n\nThe times change with the load of the computer. In three runs, the UTF-8 sort was always the slowest stage."}}
 ],
 "analogy": "Picture the shoebox of paper receipts from the lesson on GROUP BY, with one tray for each shop on the table. You take each receipt, find its tray, and add one to the count on the label: a hash map. Ten trays fit on the table, but one tray for each card does not. Then take an armful of receipts, sort it by card, and put the sorted stack aside: a run. Merge the stacks: look at the top receipt of each stack, take the smallest, and count equal cards as they pass. The picture breaks at the merge: a person sees all the stacks at once, but a program holds one line from each open run.",
 "in_your_world": "You meet this choice in each job that groups by a key. Examples are a nightly dedup of payments by idempotency key, and a GROUP BY in Spark. Before you write a `HashMap`, estimate the distinct keys times about 100 bytes, and compare that with the heap. For a quick look at a log of a few gigabytes, a shell pipeline in the lab box is often faster than a new program. Set `LC_ALL=C` on each `sort` in a script.",
 "mistake": "The usual mistake is to test a hash-map count on a sample of one day, and run it on a year. The sample has a few hundred thousand keys, and the year has tens of millions. The job dies with `OutOfMemoryError` near the end, after most of the work. Estimate the distinct keys of the full input first. If they do not fit, sort, or split the keys by hash into files that each fit.",
 "compare": {
  "title": "The same top five, by hashing and by sorting",
  "a": {"label": "Hash aggregation in awk", "lang": "bash", "title": "one pass, memory for each distinct key",
        "src": "awk '{n[$7]++} END {for (p in n) print n[p], p}' access.log \\\n  | sort -rn | head -5\n\n# the map holds 351,305 paths until END\n# about 41,000 KB max memory in the lab box"},
  "b": {"label": "Sort, then count neighbours", "lang": "bash", "title": "sorted runs, memory set by -S",
        "src": "awk '{print $7}' access.log \\\n  | LC_ALL=C sort -S 4M | uniq -c | sort -rn | head -5\n\n# sort keeps a 4 MB buffer and writes runs to disk\n# 6,836 KB max memory for sort -S 4M on these keys"},
  "note": "Both print the same five lines. The `awk` map grows with each new path: `/usr/bin/time` showed 40,940 to 41,024 KB in three runs. The sort keeps a fixed buffer, writes sorted runs and merges them, so its memory stays near the `-S` value. `uniq -c` then needs one counter."
 },
 "worked": {
  "title": "Find the payments that a bank recorded twice",
  "steps": [
   {"say": "The bank sends a daily file of 80 million payments, with an idempotency key of 36 characters on each line. Estimate the hash map: distinct keys times bytes for each entry.", "lang": "kotlin",
    "code": "val distinct = 80_000_000L\nval perEntry = 111 - 24 + 36             // the demo's 111 bytes, with a 36-byte key in place of 24\nval heap = distinct * perEntry           // 9,840,000,000 bytes: about 10 GB\n// the job's JVM has a 4 GB heap, so hashing is out"},
   {"say": "Size the sort. The keys are about 80 million times 37 bytes with the newline: about 3 GB. A buffer of 256 MB gives at least 12 runs.", "lang": "kotlin",
    "code": "val keyBytes = 80_000_000L * 37                         // 2,960,000,000 bytes\nval buffer = 256_000_000L\nval runs = ((keyBytes + buffer - 1) / buffer).toInt()   // 12 runs\nmergePasses(runs, fanIn = 16)                            // 1 pass"},
   {"say": "Write the pipeline. `uniq -d` prints each line that occurs more than one time, so each output line is a payment that moved twice.", "lang": "bash",
    "code": "cut -d, -f4 bank_file.csv | LC_ALL=C sort -S 256M -T /big/disk | uniq -d > twice.txt"}
  ]
 },
 "lab": {
  "title": "Count a log by hashing and by sorting",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/batch/l02/Pipeline.kt", f"{lab}/main/kotlin/sfz/batch/l02/HashCounter.kt",
            f"{lab}/main/kotlin/sfz/batch/l02/ExternalSort.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.batch.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 tests failed. Read `ExternalSorter.sort`: it calls the two parts that you write.",
   "In `Pipeline.kt`, write `field` (the `$n` of `awk`) and `countAdjacent` (`uniq -c`).",
   "In `HashCounter.kt`, write `add`. A new key costs `entryBytes`. Over the budget, throw `MemoryBudgetExceeded` and change nothing.",
   "In `ExternalSort.kt`, write `mergePasses`, then `writeRuns` and `mergeGroup`. Use `store.write` and `store.open`, because the tests read their counters.",
   "Run the tests until all 14 pass. The last test runs both counters on 200,000 lines."
  ],
  "hints": [
   "In `add`, look the key up first. Only a missing key costs memory, and the budget check comes before each change.",
   "`mergePasses` is a loop: while more than one run is left, `runs = (runs + fanIn - 1) / fanIn`, and count a pass.",
   "For the merge, use a `PriorityQueue<Pair<String, Int>>` of (line, reader index), ordered by line. Close the readers and delete the inputs in a `finally`."
  ],
  "done_when": "All 14 tests in `PipelineTest`, `HashCounterTest` and `ExternalSortTest` pass."
 },
 "drill": {
  "title": "Write the merge from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write a function that merges sorted lists of strings with a priority queue. It holds one element of each list at a time. Then compute the merge passes for 250 runs with a fan-in of 10.",
  "answer": {"lang": "kotlin", "src": "fun merge(runs: List<Iterator<String>>): List<String> {\n    // (current line, which run), ordered by line: the smallest head is first\n    val heads = PriorityQueue<Pair<String, Int>>(compareBy { it.first })\n    runs.forEachIndexed { i, r -> if (r.hasNext()) heads += r.next() to i }\n    val out = mutableListOf<String>()\n    while (heads.isNotEmpty()) {\n        val (line, i) = heads.poll()\n        out += line                                            // write the smallest\n        if (runs[i].hasNext()) heads += runs[i].next() to i     // refill from the same run\n    }\n    return out\n}\n\n// 250 runs, fan-in 10: 250 -> 25 -> 3 -> 1, so 3 merge passes\n"}
 },
 "recap": [
  "A pipeline of `awk`, `sort` and `uniq -c` is a batch job, and the sort must come first because `uniq` compares only neighbours.",
  "Small programs on pipes form a map, a shuffle and a reduce, and a full pipe slows the writer.",
  "A hash map counts in one pass, but each distinct key costs about 111 bytes on the JVM, and a full heap fails at once.",
  "An external merge sort writes sorted runs and merges them, so its memory stays small and it only gets slower.",
  "Time the pipeline one stage at a time: here the sort in a UTF-8 locale was the slowest stage."
 ],
 "quiz": [
  {"q": "A teammate runs `awk '{print $9}' access.log | uniq -c` to count status codes, and 201 appears on many lines with counts of 1, 2 or 3. What went wrong?",
   "options": ["`uniq -c` stops counting at a small number", "awk printed the wrong field",
               "The input was not sorted, so `uniq` counted only neighbours", "The log is too big for `uniq`"],
   "answer": 2,
   "why": "`uniq` compares each line only with the line before it. On unsorted input, each other code between two 201 lines starts a new count. Put `sort` before `uniq -c`."},
  {"q": "A job counts payments for each card over a year: 4 billion lines and 300 million distinct cards. The JVM has a heap of 16 GB. Which plan fits?",
   "options": ["A `HashMap<String, Long>`, because 300 million entries is less than 4 billion",
               "An external merge sort, or a split of the keys by hash into files, then a count",
               "Load the full year into memory and call `sorted()`",
               "Any of them, because the JVM moves a full map to disk"],
   "answer": 1,
   "why": "300 million entries at about 100 bytes or more is over 30 GB, about twice the heap. A sort in memory needs all 4 billion lines. An external sort holds only its buffer, and files split by hash each fit in a map. A JVM `HashMap` never moves to disk: it throws `OutOfMemoryError`.",
   "from": "sql-04"},
  {"q": "A sort of 400 GB uses a buffer of 2 GB and a fan-in of 16. How many merge passes does it need after it makes the runs?",
   "options": ["1", "8", "2", "200"],
   "answer": 2,
   "why": "400 GB / 2 GB gives 200 runs. One pass merges groups of 16 and leaves 13 runs. A second pass merges those 13 into one. 200 is the run count, not the pass count."},
  {"q": "Drake's pipeline read 3.46 GB in about 12 seconds, and the Hadoop job read 1.75 GB in about 26 minutes. Which speedup do you quote?",
   "options": ["235 times, the headline", "About 2 times, because the laptop read twice the data",
               "About 130 times: the two measured times", "None, because the inputs are different"],
   "answer": 2,
   "why": "1,560 seconds divided by 12 is 130, from the two runs as measured. The 235 times assumes that Hadoop takes twice as long for twice the data, and nobody measured that."},
  {"q": "A nightly job must sort 6 TB of keys, and the disks of one machine read and write at 2 GB per second. A sort with one merge pass reads the input, writes the runs, reads them back and writes the output. How long do the disk trips take?",
   "options": ["About 50 minutes", "About 3 hours and 20 minutes", "About 12 minutes", "About 20 hours"],
   "answer": 1,
   "why": "Four full trips over 6 TB move 24 TB. At 2 GB per second, that is 12,000 seconds. The choice of 50 minutes counts only one read of the input.",
   "from": "batch-01"}
 ],
 "terms": [
  {"term": "Pipe", "plain": "A buffer in the kernel that connects the output of one process to the input of the next."},
  {"term": "Backpressure", "plain": "A slow stage makes the stages before it wait, so memory does not fill."},
  {"term": "Key", "plain": "The value that a job groups by, such as a path or a card number."},
  {"term": "Shuffle", "plain": "The step that brings each record to the other records with its key."},
  {"term": "Hash aggregation", "plain": "A count or a sum in a hash map from key to value, in one pass."},
  {"term": "Distinct keys", "plain": "The number of different values of the key. It decides the memory of a hash map."},
  {"term": "Run", "plain": "A sorted chunk of the input, written to a temporary file by an external sort."},
  {"term": "Fan-in", "plain": "The number of runs that one merge reads at once."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the nightly count by card died with `OutOfMemoryError` after it worked for months on the count by shop. Explain with numbers, and give a fix.",
  "answer": "A hash map holds one entry for each distinct key until the end. There are a few thousand shops, so that map was a few hundred kilobytes. Cards are tens of millions of keys, and on the JVM each entry costs about 111 bytes, so the map needs gigabytes. It does not slow down first; it fails near the end. The fix is to sort the keys with an external sort, which keeps a fixed buffer, or to split the keys by hash into files that each fit in a map."
 },
 "deeper": {
  "minutes": 10,
  "body": "Real engines start with a hash map and change to another plan when it fills. One plan is hash partitioning. Split the keys by a second hash into many files, and count one file at a time with a map that fits. Each key lands in one file, so the results of two files never need a merge. The same trick for a join is the Grace hash join.\n\nThe map step can also shrink the data before the shuffle. Four copies of `awk` each count a quarter of the file, and a last step adds the four sets of counts. The lesson on MapReduce calls that step a combiner, and shows where it gives a wrong answer."
 },
 "sources": [
  {"title": "Unix philosophy (Wikipedia, with the 1978 foreword)", "url": "https://en.wikipedia.org/wiki/Unix_philosophy"},
  {"title": "pipe(7), Linux manual", "url": "https://man7.org/linux/man-pages/man7/pipe.7.html"},
  {"title": "GNU coreutils manual: sort invocation", "url": "https://www.gnu.org/software/coreutils/manual/html_node/sort-invocation.html"},
  {"title": "Adam Drake: Command-line tools can be 235x faster than your Hadoop cluster (2014)", "url": "https://adamdrake.com/command-line-tools-can-be-235x-faster-than-your-hadoop-cluster.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/batch02_stage.py)
from batch02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
