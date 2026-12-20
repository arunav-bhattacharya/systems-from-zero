"""Lesson os-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os08.py

The running example: the C programs of the lab (bulk.c, sizes.c, frag.c, arenas.c) and the Java demo NativeChurn,
all run in the lab box. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max; Linux
runs in the lab box, Linux 6.12 with glibc 2.39 on this Mac) or from a source that the text names. The runs are listed
in brief/retrofit/os-08.md.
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


MALLOPT = "https://man7.org/linux/man-pages/man3/mallopt.3.html"
NMT = "https://docs.oracle.com/en/java/javase/25/troubleshoot/diagnostic-tools.html"

# ------------------------------------------------------------------ part 1
S0 = """`malloc` is a function of the C library, not a system call. It gets memory from the kernel in large pieces and gives it out in small ones.

Why not ask the kernel each time? On the test Mac, in the lab box, `bulk.c` timed 100,000 rounds of each. One page from `mmap`, one write and `munmap` took 1,871 to 2,074 ns. `malloc` of 64 bytes, one write and `free` took 7 ns. Three runs gave these ranges. A service, a database or a JVM asks for small blocks millions of times, so that factor of about 270 matters.

At a café, the kernel is the wholesaler who sells milk only in crates. `malloc` pours by the cup, and the fridge holds what is left.

The allocator of glibc keeps its blocks in a heap:

1. Each block has an 8-byte size field in front of it. The field and the block together are a chunk.
2. `free(p)` reads the size and puts the chunk on a free list. Two free chunks side by side merge into one.
3. `malloc(n)` takes a free chunk that fits, and splits off the rest.
4. The free space after the last chunk is the top chunk. When no free chunk fits, `malloc` cuts the block from the top chunk.
5. When the top chunk is too small, `malloc` calls `brk`, which moves the end of the heap: the program break.

The man page of `mallopt` gives the extra space that `malloc` takes at each `brk`: `M_TOP_PAD`, 128 KB by default. So the next small requests need no system call.

The lab box runs glibc 2.39 (`ldd --version`). Other allocators, such as jemalloc and tcmalloc, use other rules. Your numbers change with the computer and its load.

Next action: run the first line of the box, and compare the two times."""

def heap_wide():
    s = Svg(700, 160, "The heap of glibc from left to right: an 8-byte size field, a block in use, a free chunk on a free "
                      "list, and the top chunk, which ends at the program break that brk moves.")
    cells = [("size", 70, "stone", "8 bytes"), ("block in use", 150, "sky", "your data"),
             ("free chunk", 150, "butter", "on a free list"), ("top chunk", 190, "acc", "cut new blocks here")]
    x = 32
    for t, w, hue, sub in cells:
        s.card(x, 28, w, 48, t, hue)
        s.text(x + w / 2, 100, sub, "cap mute")
        x += w + 6
    s.line(x + 4, 18, x + 4, 86, "ln-r")
    s.text(x + 4, 120, "program break", "lbl")
    s.text(x + 4, 140, "brk moves it", "cap sm mute")
    return s.svg()


def heap_phone():
    s = Svg(340, 296, "The heap of glibc from the top to the bottom: a size field, a block in use, a free chunk and the top "
                      "chunk, which ends at the program break.")
    cells = [("size", "stone", "8 bytes"), ("block in use", "sky", "your data"),
             ("free chunk", "butter", "on a free list"), ("top chunk", "acc", "cut new blocks here")]
    for i, (t, hue, sub) in enumerate(cells):
        y = 8 + i * 62
        s.card(90, y, 160, 40, t, hue)
        s.text(170, y + 56, sub, "cap mute")
    s.line(70, 258, 270, 258, "ln-r")
    s.text(170, 282, "program break", "lbl")
    return s.svg()

FIG0 = figure(
    "malloc cuts new blocks from the top chunk, and brk moves its end",
    "The parts of the heap of glibc, from low addresses to high addresses.",
    heap_wide(), heap_phone(),
    "The layout of glibc 2.39 in the lab box. The `sizes.c` trace of the next part shows `brk` at the first `malloc`.")

TRY0 = box("in the lab box", """
gcc -O2 -o /tmp/bulk os/c/l08/bulk.c && /tmp/bulk
ldd --version | head -1
""", "labs/os/c/l08/bulk.c")

# ------------------------------------------------------------------ part 2
S1 = """Small blocks come from the `brk` heap. A block of 128 KB or more gets its own `mmap`, and its `free` gives it back to the kernel at once.

`sizes.c` asks for 1,000 bytes two times, then 100 KB, 200 KB and 1 MB. It frees the 1 MB block, and asks for 1 MB again. It prints a marker line before each step. On the test Mac, `strace` showed this order:

1. The first `malloc(1000)` moved the break up by `0x21000`, which is 135,168 bytes: the chunk plus 128 KB, rounded up to whole pages.
2. The second 1,000 bytes and the 100 KB came from the top chunk, with no system call.
3. 200 KB got its own `mmap` of 208,896 bytes, and 1 MB got one of 1,052,672 bytes.
4. `free` of the 1 MB block called `munmap` at once.
5. The next 1 MB came from `brk`, not from `mmap`.

Why did step 5 change? The man page of `mallopt` says that `M_MMAP_THRESHOLD` is 128 KB by default. glibc raises it to the size of a freed `mmap` block. The upper limit is `4*1024*1024*sizeof(long)`: 32 MB on 64-bit. glibc bets that the program asks for that size again, and keeps it in the heap.

A block from `mmap` is the only memory that leaves the program the moment it is freed. Each other `free` keeps the memory inside `malloc`. The next part shows what that costs.

A batch job with a 2 MB buffer for each batch sees the same. The first batch uses `mmap` and `munmap`, and the next batches use the heap.

Next action: run the box, and find the step where `brk` comes back."""

def fig1(wide):
    return sequence(
        "Sequence with three parties. malloc of 1000 bytes makes glibc call brk. 1000 bytes and 100 KB come from the top "
        "chunk with no call. malloc of 200 KB makes glibc call mmap. free of 1 MB makes glibc call munmap. The next 1 MB "
        "makes glibc call brk.",
        [(("sizes.c", "sizes.c"), "sky"), (("malloc of glibc", "glibc"), "mint"), ("Kernel", "stone")],
        [("call", 0, 1, ("malloc 1000", "1000 B")), ("call", 1, 2, ("brk +135,168", "brk")),
         ("call", 0, 1, ("1000 B, 100 KB", "100 KB")), ("note", 1, ("from the top chunk", "top chunk"), "butter"),
         ("call", 0, 1, ("malloc 200 KB", "200 KB")), ("call*", 1, 2, ("mmap 208,896", "mmap")),
         ("call", 0, 1, ("free 1 MB", "free 1 MB")), ("call", 1, 2, "munmap"),
         ("call", 0, 1, ("malloc 1 MB again", "1 MB")), ("call", 1, 2, ("brk", "brk"))], wide=wide)

FIG1 = figure(
    "Small blocks come from the brk heap, and a 200 KB block gets its own mmap",
    "The system calls of `sizes.c` under strace, from the top to the bottom.",
    fig1(True), fig1(False),
    "The trace on the test Mac (glibc 2.39). After the free of 1 MB, glibc raised its threshold, so the next 1 MB came from `brk`.")

TRY1 = box("in the lab box", """
gcc -O2 -o /tmp/sizes os/c/l08/sizes.c
strace -o /tmp/sizes.txt -e trace=brk,mmap,munmap,write /tmp/sizes > /dev/null
sed -n '/malloc 1000 bytes/,$p' /tmp/sizes.txt
""", "labs/os/c/l08/sizes.c")

# ------------------------------------------------------------------ part 3
S2 = """Memory that you free goes back to `malloc`, not to the kernel. So RSS stays near the peak after a large `free`, and that is not a leak.

On the test Mac, in the lab box, `frag.c 32` asked for 200,000 blocks of 1,000 bytes: RSS 195 MB, heap 192 MB. Then it freed all blocks but one in 32. RSS stayed at 195 MB.

Two things stop the pages from going back:

1. The heap can shrink only from the top, because `brk` moves the end of one unbroken region. `free` moves the break down when the top chunk passes `M_TRIM_THRESHOLD`, 128 KB by default. But one block in use near the top holds each free chunk below it. `frag.c 200000` keeps only the last block, and RSS still stayed at 195 MB.
2. A free chunk in the middle still has pages in RAM. To give them back, the allocator tells the kernel with `madvise` that it no longer needs them. glibc does this when the program calls `malloc_trim(0)`.

After `malloc_trim(0)`, RSS fell to 33 MB with one block in 32 in use, and to 2 MB with only the last block. The heap still spanned 192 MB of addresses. When the last block went, `free` moved the break, and RSS fell to 2 MB with a heap of 0 MB.

This is fragmentation: free memory in pieces. `malloc` can reuse a piece for a block that fits. The kernel takes memory back only in whole 4 KB pages, and a page with one block in use stays.

Here the café picture breaks. A café can give back any amount of milk. The kernel takes back only whole crates, and a crate with one cup in it stays.

A service that builds a large structure and keeps a few survivors looks like `frag.c`. RSS climbs to the peak and stays near it. A real leak keeps climbing under steady work. Judge a leak by its growth, not by its size.

Next action: run the box, and compare RSS after `free` and after `malloc_trim(0)`."""

def heaps(freed):
    def draw(s, x, y):
        s.card(x + 60, y + 4, 200, 40, "last block: freed" if freed else "last block: in use", "stone" if freed else "acc")
        s.card(x + 60, y + 52, 200, 60, "top chunk: trimmed" if freed else "192 MB of free chunks", "mint" if freed else "butter")
        s.text(x + 160, y + 140, "the break moves down" if freed else "the break cannot move", "lbl")
        s.text(x + 160, y + 162, "RSS 2 MB" if freed else "RSS 195 MB", "cap mute")
    return draw

L2 = ("Two versions of the same heap. With the last block in use, the 192 MB of free chunks under it stay, the break cannot "
      "move, and RSS is 195 MB. With the last block freed, the free chunks join the top chunk, the break moves down, and "
      "RSS is 2 MB.")
V2 = [("The last block in use", heaps(False)), ("The last block freed", heaps(True))]
FIG2 = figure(
    "One block in use at the top keeps 192 MB of free chunks in RAM",
    "The heap of `frag.c 200000` before and after the free of its last block. Higher addresses are at the top.",
    compare(L2, 172, *V2), compare(L2, 172, *V2, wide=False),
    "Runs of `frag.c` on the test Mac. `malloc_trim(0)` also brought RSS to 2 MB in this case, with the heap still at 192 MB.")

TRY2 = box("in the lab box", """
gcc -O2 -o /tmp/frag os/c/l08/frag.c
/tmp/frag 32
/tmp/frag 200000
""", "labs/os/c/l08/frag.c")

# ------------------------------------------------------------------ part 4
S3 = """glibc gives threads more than one heap, called arenas, so that they do not wait for one lock. The price is that each arena keeps its own peak.

`arenas.c` starts 16 threads. In turn, each thread asks for 16 MB in blocks of 4,000 bytes and frees all but its last block. On the test Mac, in the lab box, three runs gave the same memory:

- glibc defaults: 17 arenas, RSS 253 MB, VSZ 1,155 MB.
- `MALLOC_ARENA_MAX=2`: 2 arenas, RSS 33 MB, VSZ 210 MB.
- `MALLOC_ARENA_MAX=1`: 1 arena, RSS 17 MB, VSZ 146 MB.

Why more than one heap? The free lists are shared, so `malloc` and `free` hold a lock while they change them. The same program first runs 200,000 `malloc` and `free` pairs on 16 threads at once. That took 68 to 74 ms with the defaults, and 291 to 310 ms with one arena.

An arena is a full heap with its own lock, free lists and top chunk. The main thread uses the `brk` heap. Another thread gets an arena at its first `malloc` and keeps it. The man page of `mallopt` says that the limit is usually a multiple of the number of CPUs. On the 12 CPUs of the lab box, the 16 threads got 16 arenas of their own, plus the main one.

Free memory belongs to its arena. When thread 1 frees its 16 MB, the chunks go back to its arena, and thread 2 in another arena cannot use them. So 16 threads that each needed 16 MB at a different moment hold 16 peaks. With one arena, each thread reuses the chunks of the thread before.

At the café, that is one fridge for each cook. No cook waits at a fridge door, but each fridge fills with the leftovers of its own cook.

`MALLOC_ARENA_MAX` is read from the environment at start. For a JVM with hundreds of threads that call C code, try 2 or 4, and measure the lock cost.

Next action: run the box, and write RSS for each setting."""

def arenas(one):
    def draw(s, x, y):
        if one:
            s.card(x + 30, y + 4, 260, 40, "one arena", "butter")
            s.text(x + 160, y + 70, "each thread reuses the", "cap mute")
            s.text(x + 160, y + 88, "chunks of the thread before", "cap mute")
            s.card(x + 30, y + 112, 260, 40, "RSS 17 MB", "mint")
        else:
            for i, t in enumerate(["arena 1: 16 MB", "arena 2: 16 MB"]):
                s.card(x + 20 + i * 145, y + 4, 135, 40, t, "butter")
            s.text(x + 160, y + 70, "14 more arenas, each", "cap mute")
            s.text(x + 160, y + 88, "keeps its own 16 MB peak", "cap mute")
            s.card(x + 60, y + 112, 200, 40, "RSS 253 MB", "acc")
    return draw

L3 = ("Two versions of the same program with 16 threads. With glibc defaults, each thread has its own arena, and each arena "
      "keeps its 16 MB peak: RSS 253 MB. With one arena, each thread reuses the free chunks of the thread before: RSS 17 MB.")
V3 = [("glibc defaults: 17 arenas", arenas(False)), ("MALLOC_ARENA_MAX=1", arenas(True))]
FIG3 = figure(
    "Each arena keeps its own peak, so 17 arenas hold 253 MB and one holds 17 MB",
    "Where the freed memory of 16 threads stays, in two versions of the same run.",
    compare(L3, 164, *V3), compare(L3, 164, *V3, wide=False),
    "Three runs of `arenas.c` on the test Mac gave the same RSS. With one arena, the lock made the busy phase about 4 times as slow.")

TRY3 = box("in the lab box", """
gcc -O2 -pthread -o /tmp/arenas os/c/l08/arenas.c
/tmp/arenas
MALLOC_ARENA_MAX=2 /tmp/arenas
MALLOC_ARENA_MAX=1 /tmp/arenas
""", "labs/os/c/l08/arenas.c")

# ------------------------------------------------------------------ part 5
S4 = """Read the memory of a JVM in three layers. RSS comes from the kernel, and the committed total of Native Memory Tracking (NMT) from the JVM. The gap is outside the JVM.

`NativeChurn` runs with a 64 MB heap and `-XX:+AlwaysPreTouch`. Then 16 threads take turns. Each makes 64 `java.util.zip.Deflater` objects, compresses with each, and ends all but one. A `Deflater` keeps the state of zlib, a C library, outside the Java heap.

NMT counts the memory that the JVM itself asks for. That is the heap, metaspace, the code cache, thread stacks, the garbage collector and its own `malloc` calls. Start the JVM with `-XX:NativeMemoryTracking=summary`, then run `jcmd <pid> VM.native_memory summary`. Each line has `reserved` (addresses) and `committed` (memory that the JVM made ready to use).

The Oracle troubleshooting guide gives two limits. NMT costs 5 to 10% of JVM speed. It does not track memory that code outside the JVM allocates, such as zlib.

On the test Mac, in the lab box, two runs of each setting gave:

- glibc defaults: NMT committed 145 MB, `RssAnon` 308,944 to 308,972 kB, about 302 MB.
- `MALLOC_ARENA_MAX=2`: NMT committed 144 to 145 MB, `RssAnon` 129,732 to 131,064 kB, about 127 to 128 MB.

NMT did not move, and its `malloc` line stayed at 24 MB. `RssAnon` fell by about 175 MB. That is zlib memory that the arenas kept after the `Deflater` objects ended.

`RssAnon` is anonymous memory: the heap, the stacks, `malloc`. `RssFile` is pages of files, here about 19 MB. A container limit counts both.

When RSS and NMT disagree, look at the allocator before the heap. Check `MALLOC_ARENA_MAX`, the C libraries of the program, and its JNI code.

Next action: run the box, and compare NMT `Total` with `RssAnon` in the two runs."""

def fig4(wide):
    rows = [("NMT committed, defaults", 145, "145 MB", "lilac"), ("RssAnon, defaults", 302, "302 MB", "butter"),
            ("NMT committed, 2 arenas", 145, "145 MB", "lilac"), ("RssAnon, 2 arenas", 127, "127 MB", "butter")]
    return bars(rows, 320, "Bars: with glibc defaults, NMT committed is 145 MB and RssAnon is 302 MB. With MALLOC_ARENA_MAX=2, "
                "NMT committed is 145 MB and RssAnon is 127 MB.", 1, wide=wide)

FIG4 = figure(
    "NMT stays at 145 MB, and RssAnon falls from 302 MB to 127 MB with 2 arenas",
    "Memory of `NativeChurn` in the lab box, in MB (1 MB = 1,024 kB), from one run of each setting.",
    fig4(True), fig4(False),
    "From `jcmd VM.native_memory summary` and `/proc/<pid>/status` on the test Mac. A second run of each setting gave the same numbers within 2 MB.")

TRY4 = box("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l08/demo/NativeChurn.java
for setting in "" MALLOC_ARENA_MAX=2; do
  env $setting java -Xms64m -Xmx64m -XX:+AlwaysPreTouch -XX:NativeMemoryTracking=summary \\
    -cp /tmp/out sfz.os.l08.demo.NativeChurn 16 5 & pid=$!
  sleep 3
  jcmd $pid VM.native_memory summary scale=MB | grep -E '^Total|^ +malloc:'
  grep -E '^(RssAnon|RssFile)' /proc/$pid/status
  wait $pid
done
""", f"{lab}/demo/java/sfz/os/l08/demo/NativeChurn.java")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-08",
 "format": 2,
 "title": "Memory allocation: malloc, arenas and why RSS grows",
 "minutes": 55,
 "goal": "By the end, you can explain how `malloc` gets memory from the kernel, and why freed memory stays in RSS. You can also say what arenas trade for speed, and find the memory of a JVM that NMT does not see.",
 "before": [
  {"id": "os-06", "idea": "RSS counts the pages of a process in RAM, and a page gets a frame only at its first touch."},
  {"id": "os-07", "idea": "A container limit counts each page in RAM, and the kernel kills the process when the limit is passed."}
 ],
 "warmup": {
  "q": "A C program asks `malloc` for 200,000 blocks of 1,000 bytes, about 192 MB. Then it frees each block except the last one. What happens to its RSS?",
  "options": ["It drops to a few MB: `free` gives the memory back", "It stays at about 195 MB",
              "It halves: the memory goes back in large steps", "It drops at the next garbage collection"],
  "answer": 1,
  "why": "On the test Mac, in the lab box, `frag.c 200000` stayed at RSS 195 MB until the last block was freed too. Then RSS fell to 2 MB at once. `free` gives chunks back to `malloc`, and the heap shrinks only from the top. C has no garbage collector."
 },
 "sections": [
  {"h": "How malloc buys memory in bulk and hands it out in pieces", "body": S0, "figure": FIG0,
   "refs": [{"title": "mallopt(3), Linux manual page", "url": MALLOPT, "kind": "docs"}],
   "try": {"title": "Price a system call against malloc", "minutes": 3,
    "steps": ["From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Read the header of `os/c/l08/bulk.c`: 100,000 rounds of each way.",
              "Write your guess of the factor between the two ways, then run the box."],
    "code": TRY0,
    "expect": "One run on the test Mac:\n\n```text\nmmap + write + munmap:   1903 ns each\nmalloc + write + free:      7 ns each\nldd (Ubuntu GLIBC 2.39-0ubuntu8.13) 2.39\n```\n\nThree runs gave 1,871 to 2,074 ns and 7 ns. Your times change with the computer and its load."}},
  {"h": "Small blocks from the heap, large blocks from mmap", "body": S1, "figure": FIG1,
   "refs": [{"title": "mallopt(3), Linux manual page", "url": MALLOPT, "kind": "docs"}],
   "try": {"title": "Watch the system calls of malloc", "minutes": 4,
    "steps": ["Read `os/c/l08/sizes.c`. It prints a marker line before each step.",
              "Write which steps make a system call, and which call.",
              "Run the box. `strace -e trace=` keeps only the calls that you name, and `sed` starts at the first marker."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\nwrite(1, \"malloc 1000 bytes\\n\", 18)     = 18\nbrk(NULL)                               = 0xaaaacda96000\nbrk(0xaaaacdab7000)                     = 0xaaaacdab7000\nwrite(1, \"malloc 1000 bytes again\\n\", 24) = 24\nwrite(1, \"malloc 100 KB\\n\", 14)         = 14\nwrite(1, \"malloc 200 KB\\n\", 14)         = 14\nmmap(NULL, 208896, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0xffffbb7cd000\nwrite(1, \"malloc 1 MB\\n\", 12)           = 12\nmmap(NULL, 1052672, PROT_READ|PROT_WRITE, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0) = 0xffffbb6cc000\nwrite(1, \"free the 1 MB block\\n\", 20)   = 20\nmunmap(0xffffbb6cc000, 1052672)         = 0\nwrite(1, \"malloc 1 MB again\\n\", 18)     = 18\nbrk(0xaaaacdbd0000)                     = 0xaaaacdbd0000\nwrite(1, \"done\\n\", 5)                   = 5\nwrite(1, \"35\\n\", 3)                     = 3\n+++ exited with 0 +++\n```\n\nThe first `brk` moves the break by `0x21000`, 135,168 bytes. The addresses change in each run."}},
  {"h": "Why freed memory stays: free gives it back to malloc, not to the kernel", "body": S2, "figure": FIG2,
   "refs": [{"title": "malloc_trim(3), Linux manual page", "url": "https://man7.org/linux/man-pages/man3/malloc_trim.3.html", "kind": "docs"}],
   "try": {"title": "Free 97% and watch RSS", "minutes": 3,
    "steps": ["Read the header of `os/c/l08/frag.c`: it frees all blocks but each Nth one, calls `malloc_trim(0)`, then frees the rest.",
              "Write your guess of RSS after the large `free` for N = 32 and N = 200000.",
              "Run the box."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\nstart:                   RSS    1 MB, heap    0 MB\nmalloc 200000 x 1000 B:  RSS  195 MB, heap  192 MB\nfree all but 6250:       RSS  195 MB, heap  192 MB\nafter malloc_trim(0):    RSS   33 MB, heap  192 MB\nfree the rest:           RSS    2 MB, heap    0 MB\nstart:                   RSS    1 MB, heap    0 MB\nmalloc 200000 x 1000 B:  RSS  195 MB, heap  192 MB\nfree all but 1:          RSS  195 MB, heap  192 MB\nafter malloc_trim(0):    RSS    2 MB, heap  192 MB\nfree the rest:           RSS    2 MB, heap    0 MB\n```\n\nThe `heap` column is the program break minus the start of the heap."}},
  {"h": "Arenas: one heap per thread, and one peak per heap", "body": S3, "figure": FIG3,
   "refs": [{"title": "mallopt(3), Linux manual page", "url": MALLOPT, "kind": "docs"}],
   "try": {"title": "Same program, 17 arenas, 2 and 1", "minutes": 3,
    "steps": ["Read the header of `os/c/l08/arenas.c`: a busy phase on 16 threads, then 16 threads in turn.",
              "Write your guess of RSS for each setting. A setting before a command applies to that one run.",
              "Run the box."],
    "code": TRY3,
    "expect": "One run on the test Mac:\n\n```text\nMALLOC_ARENA_MAX=(unset), 16 threads\n16 x 200000 malloc+free pairs at once: 74 ms\neach thread built and freed 16 MB in turn: arenas 17, RSS 253 MB, VSZ 1155 MB\nMALLOC_ARENA_MAX=2, 16 threads\n16 x 200000 malloc+free pairs at once: 161 ms\neach thread built and freed 16 MB in turn: arenas 2, RSS 33 MB, VSZ 210 MB\nMALLOC_ARENA_MAX=1, 16 threads\n16 x 200000 malloc+free pairs at once: 310 ms\neach thread built and freed 16 MB in turn: arenas 1, RSS 17 MB, VSZ 146 MB\n```\n\nThe times change from run to run. The memory numbers were the same in three runs."}},
  {"h": "A Java program's memory: the heap, the rest, and what NMT cannot see", "body": S4, "figure": FIG4,
   "refs": [{"title": "Java 25 troubleshooting guide: Native Memory Tracking", "url": NMT, "kind": "docs"}],
   "try": {"title": "NMT against RSS, with and without many arenas", "minutes": 4,
    "steps": ["Read `NativeChurn.java`: 16 threads in turn, 64 `Deflater` objects each, all but one ended.",
              "Write which number moves between the two runs: NMT `Total`, `RssAnon`, or both.",
              "Run the box. It takes about 15 seconds."],
    "code": TRY4,
    "expect": "One run on the test Mac:\n\n```text\npid 35, MALLOC_ARENA_MAX=(unset), RSS at start 110 MB\n16 threads made 1024 Deflaters and ended all but 16: RSS 320 MB\nTotal: reserved=1523MB, committed=145MB\n       malloc: 24MB #8172, peak=24MB #8174\nRssAnon:\t  308972 kB\nRssFile:\t   19080 kB\npid 104, MALLOC_ARENA_MAX=2, RSS at start 110 MB\n16 threads made 1024 Deflaters and ended all but 16: RSS 145 MB\nTotal: reserved=1523MB, committed=144MB\n       malloc: 24MB #8153, peak=24MB #8155\nRssAnon:\t  129732 kB\nRssFile:\t   19160 kB\n```\n\n`RSS at start` is already 110 MB, because the 64 MB heap is touched at start."}}
 ],
 "analogy": "A café buys milk from a wholesaler who sells only full crates. The café pours it by the cup, and keeps what is left in its fridge. The wholesaler is the kernel, a crate is a page, and the fridge holds the free lists of `malloc`.\n\nMilk that a cook puts back goes to the fridge, not to the wholesaler. Give each cook a fridge, and nobody waits at a fridge door. But each fridge fills with the leftovers of its cook: those are arenas. The picture breaks at the return: the wholesaler takes back only whole crates, and a crate with one cup in it stays.",
 "in_your_world": "You meet this when a JVM service in a container grows past its heap and NMT. The cause is C code: zlib, a JNI driver, a native library for compression. A service with hundreds of threads and `MALLOC_ARENA_MAX` unset can hold one peak for each arena. A C process whose RSS climbs after a burst and then stays flat shows a kept peak, not a leak.",
 "mistake": "The usual mistake is to call RSS that stays high after a burst a leak, and to restart the service on a timer. A kept peak levels off, and a leak keeps climbing under steady work. Watch the trend over hours under steady load. If the gap is outside NMT, try `MALLOC_ARENA_MAX=2` before you change the heap.",
 "compare": {
  "title": "The same frees, with 17 arenas and with 1",
  "a": {"label": "glibc defaults", "lang": "text", "title": "/tmp/arenas",
        "src": "16 x 200000 malloc+free pairs at once: 74 ms\neach thread built and freed 16 MB in turn: arenas 17, RSS 253 MB, VSZ 1155 MB"},
  "b": {"label": "MALLOC_ARENA_MAX=1", "lang": "text", "title": "MALLOC_ARENA_MAX=1 /tmp/arenas",
        "src": "16 x 200000 malloc+free pairs at once: 310 ms\neach thread built and freed 16 MB in turn: arenas 1, RSS 17 MB, VSZ 146 MB"},
  "note": "One arena holds one peak. It makes the busy phase about 4 times as slow, because 16 threads wait for one lock. 17 arenas hold 17 peaks. `MALLOC_ARENA_MAX=2` sits between: 33 MB and about 161 to 167 ms."
 },
 "worked": {
  "title": "Find the memory of a JVM that its heap does not explain",
  "steps": [
   {"say": "Start with RSS from the kernel, split into anonymous and file pages. The container limit counts both.", "lang": "bash",
    "code": "grep -E '^(RssAnon|RssFile)' /proc/$pid/status\n# RssAnon:\t  308972 kB\n# RssFile:\t   19080 kB"},
   {"say": "Read the committed total of NMT. It needs `-XX:NativeMemoryTracking=summary` at start.", "lang": "bash",
    "code": "jcmd $pid VM.native_memory summary scale=MB | grep -E '^Total|^ +malloc:'\n# Total: reserved=1523MB, committed=145MB\n#        malloc: 24MB #8172, peak=24MB #8174"},
   {"say": "Subtract. About 302 MB of anonymous memory minus 145 MB of NMT leaves about 157 MB. That is outside the JVM: C libraries and memory that the arenas kept.", "lang": "text",
    "code": "RssAnon  302 MB\nNMT      145 MB\ngap      157 MB   -> outside the JVM"},
   {"say": "Test the arena idea with one setting and the same load. If the gap falls, the allocator kept it.", "lang": "text",
    "code": "MALLOC_ARENA_MAX=2  ->  NMT 145 MB, RssAnon 127 MB"}
  ]
 },
 "lab": {
  "title": "Build glibc-style malloc and free, then arenas",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/os/l08/Malloc.kt", f"{lab}/test/resources/sfz/os/l08/sizes.strace.txt",
            f"{lab}/test/resources/sfz/os/l08/frag.txt", f"{lab}/test/resources/sfz/os/l08/arenas.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 7 failed. The three text files are runs of `sizes.c`, `frag.c` and `arenas.c` that the tests replay.",
   "Read `Malloc.kt`. `trim`, `shrink`, `grow`, `mmapChunk`, `unmap` and `touch` are given.",
   "Write `Heap.malloc` in the four steps of its KDoc: first fit with a split, the top chunk, `mmapChunk`, `grow`.",
   "Write `Heap.free`: unmap the chunk, or merge it with its free neighbours. Then join it to the top chunk or put it in `freeChunks`.",
   "Write `Arenas.arenaFor`. Run the tests again: all 7 pass."
  ],
  "hints": [
   "`freeChunks.entries.firstOrNull { it.value >= size }` is first fit, because a `TreeMap` goes through its keys in address order.",
   "The top chunk is too small when `brk - top < size + Sizes.MIN_CHUNK`. Only then choose between `mmapChunk` (at or over `mmapThreshold`) and `grow`.",
   "In `free`, `freeChunks.remove(start + size)` takes the next chunk. The chunk before is `freeChunks.lowerEntry(start)`, if it ends exactly at `start`."
  ],
  "done_when": "All 7 tests in `MallocTest` pass with `./gradlew :os:test --tests 'sfz.os.l08.*'`."
 },
 "drill": {
  "title": "Name the system call of each step",
  "minutes": 4,
  "prompt": "Close the lesson. Write the system call that glibc makes for each step, or none. The steps are a first `malloc` of 1,000 bytes, a second one, and `malloc` of 200 KB. Then free that block, free 97% of many small blocks, and call `malloc_trim(0)`.",
  "answer": {"lang": "text",
             "src": "malloc 1000 B, new program    -> brk (chunk + 128 KB top pad, whole pages)\nmalloc 1000 B again           -> none (from the top chunk)\nmalloc 200 KB                 -> mmap (at or over the 128 KB threshold)\nfree that 200 KB block        -> munmap (and the threshold rises to 200 KB)\nfree 97% of small blocks      -> none (chunks go to the free lists; RSS stays)\nmalloc_trim(0)                -> madvise on the whole pages inside free chunks"}
 },
 "recap": [
  "`malloc` gets memory from the kernel in large pieces, so a round costs 7 ns in place of about 2 µs.",
  "Small blocks come from the `brk` heap, and a block of 128 KB or more gets its own `mmap` until glibc raises the threshold.",
  "`free` gives memory back to `malloc`, so RSS stays near the peak, and a block in use at the top holds the heap.",
  "Each arena keeps its own peak, so many threads trade memory for less waiting on one lock.",
  "NMT counts only the JVM, so the gap between RSS and NMT is C code and memory that the allocator kept."
 ],
 "quiz": [
  {"q": "Right after `/tmp/frag 32` calls `malloc_trim(0)`, its heap still spans 192 MB of addresses, but RSS is 33 MB. What happened to the other pages?",
   "options": ["They went to swap, and come back on the next touch", "glibc moved the blocks in use together",
               "Their frames went back to the kernel, and the addresses stay", "The kernel compressed them in RAM"],
   "answer": 2, "from": "os-06",
   "why": "`malloc_trim` tells the kernel with `madvise` that the whole pages inside free chunks are no longer needed. The addresses stay part of the heap, and a later touch gets a fresh zeroed page in a page fault. C cannot move blocks in use, because the program holds their addresses."},
  {"q": "A service asks `malloc` for a 64 KB buffer for each request and frees it at the end. After a busy hour, RSS stays 300 MB higher than at start, and then stays flat for days. What is the most likely cause?",
   "options": ["A leak of 64 KB for each request", "A kept peak: the allocator holds the memory of the busy hour",
               "The kernel has not yet counted the frees", "A bug in `free` that loses chunks"],
   "answer": 1,
   "why": "A leak keeps climbing under steady work. A flat line after a burst is the peak that `malloc` kept for reuse, in one or more arenas. `frag.c` shows the same: RSS stays at 195 MB after 97% of the blocks are freed."},
  {"q": "A JVM with 300 threads uses a compression library written in C now and then. What decides over how many glibc arenas that library spreads its memory?",
   "options": ["The heap size `-Xmx` of the JVM", "One arena: the JVM shares one with all threads",
               "The arena limit: a multiple of the CPUs, or `MALLOC_ARENA_MAX`", "The number of `Deflater` objects alive"],
   "answer": 2,
   "why": "A thread gets an arena at its first `malloc`, a new one while the limit allows. The `mallopt` man page says that the limit is usually a multiple of the CPUs, and `MALLOC_ARENA_MAX` sets it. In `arenas.c`, 16 threads got 17 arenas on 12 CPUs."},
  {"q": "The NMT committed total of a JVM stays at 600 MB for a day, while its RSS climbs from 700 MB to 1.4 GB. Where do you look first?",
   "options": ["Outside the JVM: C libraries and what `malloc` keeps", "At the Java heap: raise `-Xmx`",
               "At metaspace: too many loaded classes", "At the thread stacks of the JVM"],
   "answer": 0,
   "why": "Metaspace, the heap and the stacks are all in the NMT total, which did not move. NMT does not track memory that code outside the JVM allocates. So the growth is there: a native library, JNI code, or memory that the arenas kept."},
  {"q": "A C program asks for a 2 MB buffer for each batch and frees it after. `strace` shows `mmap` and `munmap` for the first batch, and one `brk` for the second. From the third batch on, what do you expect?",
   "options": ["`mmap` and `munmap` again for each batch", "No system call: the buffer comes from the heap",
               "A `brk` for each batch, and the heap grows", "`madvise` for each freed buffer"],
   "answer": 1,
   "why": "After the free of the first 2 MB block, glibc raised its `mmap` threshold to 2 MB, so the buffer comes from the heap. After the second batch, the freed chunk stays in the heap, and the third batch reuses it with no system call. `sizes.c` shows the same step with 1 MB."}
 ],
 "terms": [
  {"term": "malloc and free", "plain": "The functions of the C library that give out blocks of memory and take them back."},
  {"term": "Chunk", "plain": "A block of glibc with its 8-byte size field in front of it."},
  {"term": "Program break", "plain": "The end of the `brk` heap, which the `brk` system call moves."},
  {"term": "Top chunk", "plain": "The free space after the last chunk of the heap, up to the program break."},
  {"term": "Fragmentation", "plain": "Free memory in pieces between blocks in use, which the kernel cannot take back in whole pages."},
  {"term": "Arena", "plain": "A full heap of glibc with its own lock, free lists and top chunk."},
  {"term": "NMT", "plain": "Native Memory Tracking: the account of the memory that the JVM itself asks for."}
 ],
 "explain_back": {
  "prompt": "A teammate sees a JVM service with a 1 GB heap and RSS 1.8 GB, and wants to raise the container limit. Explain where the other 800 MB can be, and how you find out.",
  "answer": "RSS counts the touched heap, the rest of the JVM, and memory of C code. NMT counts what the JVM asks for: the heap, metaspace, the code cache, stacks and its own `malloc`. I compare the NMT committed total with `RssAnon`. If the gap is large, it is outside the JVM, in a native library or in memory that glibc arenas kept. I test `MALLOC_ARENA_MAX=2` under the same load before I raise the limit."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the `mallopt` man page for each setting of glibc malloc: `M_MMAP_THRESHOLD`, `M_TRIM_THRESHOLD`, `M_TOP_PAD` and `M_ARENA_MAX`, and their environment variables.\n\nThe Java troubleshooting guide shows NMT baselines: `jcmd <pid> VM.native_memory baseline`, then `summary.diff` later, to see which part of the JVM grows."
 },
 "sources": [
  {"title": "mallopt(3), Linux manual page", "url": MALLOPT},
  {"title": "malloc_trim(3), Linux manual page", "url": "https://man7.org/linux/man-pages/man3/malloc_trim.3.html"},
  {"title": "Java 25 troubleshooting guide: diagnostic tools (NMT)", "url": NMT}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os08_stage.py)
from os08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
