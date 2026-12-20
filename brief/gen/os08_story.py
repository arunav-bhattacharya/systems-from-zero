#!/usr/bin/env python3
"""The story video of os-08, "Memory allocation: malloc, arenas and why RSS grows": writes content/story/os-08.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os08_stage.py): the same cafe, the same
cooks, the same fridge, truck and crates, and it plays alone.

The plan:
- The place: your cafe. It pours milk by the cup, and it buys the milk from a wholesaler who sells only full crates.
- The people: Ivy and Ben, two cooks (two threads). The wholesaler is the kernel (no name).
- The stake: a trip to the wholesaler for each cup costs about 270 times a cup from the fridge; later the cafe is full of crates that nobody uses (RSS that stays high), and a Java service grows past its heap with no leak in sight.
- Steps 1 to 4 (part 1): the cafe and the mapping; a trip against a cup (bulk.c: 1,871 to 2,074 ns against 7 ns); the fridge: chunks, a size field, first fit, a split, a merge; the top chunk and brk, with 128 KB of extra space (M_TOP_PAD).
- Steps 5 and 6 (part 2): a sequence diagram of sizes.c under strace (brk +135,168, mmap for 200 KB and 1 MB, munmap at once, brk for the next 1 MB); the threshold that rises to the size of a freed block, up to 32 MB.
- Steps 7 to 10 (part 3): frag.c frees 31 blocks in 32 and RSS stays at 195 MB; the heap shrinks only from the top (M_TRIM_THRESHOLD), and one block at the top holds it; malloc_trim(0) and madvise: 33 MB and 2 MB, fragmentation in whole pages; a kept peak against a leak.
- Steps 11 to 13 (part 4): sixteen cooks at one fridge door (291 to 310 ms); one fridge for each cook, an arena (68 to 74 ms, 16 arenas plus the main one); each arena keeps its own peak (253 MB, 33 MB, 17 MB).
- Steps 14 to 16 (part 5): NativeChurn and the zlib state of Deflater outside the Java heap; NMT, reserved and committed, its limits; the three layers: NMT 145 MB against RssAnon 302 MB, then 127 MB with two arenas.
- Steps 17 and 18 (all parts): how to do it on your computer; the return.
- The first fix that fails: one fridge for each cook. The wait at the fridge door ends, but each fridge keeps the leftovers of its own cook: 17 arenas hold 253 MB.
- The turn: two fridges (MALLOC_ARENA_MAX=2) hold 33 MB, at the price of some waiting (161 to 167 ms).
- The real thing: bulk.c, the first fit and grow of the lab Heap, the strace of sizes.c, free and malloc_trim in frag.c and the lab, arenaFor, the arenas.c output, NativeChurn, jcmd VM.native_memory and /proc status, in code panels, a sequence diagram and a terminal step.
- The cost or the limit: memory that malloc keeps stays in RSS; the kernel takes back only whole 4 KB pages; fewer arenas mean more waiting on one lock; NMT costs 5 to 10% of speed and does not see C libraries.
- The return: the cafe runs with two fridges, and the crates stay few. In your code, look for the gap between RSS and NMT, and for MALLOC_ARENA_MAX in the start script of each service with many threads.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os08_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUNS = [Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-05"),
        Path("/private/tmp/claude-501/s/683815132202/scratchpad/sv-os05/run")]
LESSON = json.loads((ROOT / "content/lessons/os-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "bulk": (LAB / "c/l08/bulk.c").read_text(),
    "sizes": (LAB / "c/l08/sizes.c").read_text(),
    "frag": (LAB / "c/l08/frag.c").read_text(),
    "churn": (LAB / "src/demo/java/sfz/os/l08/demo/NativeChurn.java").read_text(),
    "lab": (LAB / "src/solution/kotlin/sfz/os/l08/Malloc.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": json.dumps(LESSON["worked"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in RUNS:   # the raw measured output, when this computer still has it
    if d.exists():
        for f in list(d.glob("m08*.out")) + list(d.glob("stub08.txt")):
            SRC["run_" + f.stem] = f.read_text()
RUN_ALL = " ".join(k for k in SRC if k.startswith("run_"))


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


TF, IF, BF, TI, I2, B3 = "tf", "if", "bf", "ti", "i2", "b3"
CAFE = ["truck", "crates", "fridge", "ivy", "ben"]
ARENA = CAFE + ["f2", "f3"]
OFF_SIDE = {TI: "hide", I2: "hide", B3: "hide"}
OFF_OWN = {I2: "hide", B3: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_SIZES = seq(["Ivy", "Fridge", "Wholesaler"], [
    {"from": "Ivy", "to": "Fridge", "label": "malloc(1000)"},
    {"from": "Fridge", "to": "Wholesaler", "label": "brk +135,168"},
    {"from": "Ivy", "to": "Fridge", "label": "1000 B, then 100 KB"},
    {"from": "Fridge", "to": "Wholesaler", "label": "mmap 208,896: 200 KB"},
    {"from": "Fridge", "to": "Wholesaler", "label": "mmap 1,052,672: 1 MB"},
    {"from": "Fridge", "to": "Wholesaler", "label": "free: munmap at once"},
    {"from": "Ivy", "to": "Fridge", "label": "malloc 1 MB again"},
    {"from": "Fridge", "to": "Wholesaler", "label": "brk, not mmap"},
], label="The system calls of sizes.c: brk for small blocks, mmap for large ones, and brk for the next 1 MB")

STORY = {
    "slug": "os-08", "lesson": "os-08", "section": 0,
    "title": "Milk by the cup, crates from the wholesaler: malloc and arenas",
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
        # ================= part 1: buy in bulk, pour by the cup
        {"part": 0, "title": "Your cafe buys crates and pours cups",
         "chips": ["`malloc` is a library function", "Memory in large pieces from the kernel", "A trip for each cup is slow"],
         "show": CAFE, "links": OFF_SIDE,
         "beats": [
             {"say": "Your cafe pours milk by the cup. It buys the milk from a wholesaler who sells only full crates.",
              "mark": ["truck"], "notes": [["left", "full crates only", "sand"]]},
             {"say": "Ivy and Ben are the two cooks. They take cups from one fridge, and they put leftovers back in it.",
              "mark": ["ivy", "ben"], "move": [[IF, "req", 0, "back"], [BF, "back", 600]]},
             {"say": "In the code, each cook is a thread, and the wholesaler is the kernel. A crate is a page of memory.",
              "mark": ["ivy", "ben"], "notes": [["left", "cook: thread, crate: page", "sand"]]},
             {"say": "The fridge is `malloc`, a function of the C library. It gets memory in large pieces and gives it out in small ones.",
              "voice": "The fridge is malloc, a function of the C library. It gets memory in large pieces and gives it out in small ones.",
              "mark": ["fridge"], "notes": [["right", "the fridge: malloc", "sand"]]},
             {"say": "Today two things go wrong. Trips to the wholesaler cost too much, and later the cafe fills with crates that nobody uses.",
              "mark": ["crates"]},
         ]},
        {"part": 0, "title": "A trip costs about 270 cups from the fridge",
         "chips": ["`bulk.c`: 100,000 rounds each", "1,871 to 2,074 ns against 7 ns", "Millions of small blocks"],
         "show": CAFE, "links": OFF_SIDE,
         "code": {"title": "bulk.c, and its output", "lines": cut("bulk " + RUN_ALL + " box1",
             "char *p = mmap(NULL, 4096, PROT_READ...",
             "munmap(p, 4096);",
             "char *p = malloc(64);",
             "mmap + write + munmap:   2074 ns each",
             "malloc + write + free:      7 ns each",
             "mmap + write + munmap:   1871 ns each")},
         "beats": [
             {"say": "Why not ask the wholesaler for each cup? The lab file `bulk.c` times 100,000 rounds of each way.",
              "voice": "Why not ask the wholesaler for each cup? The lab file bulk dot C times one hundred thousand rounds of each way.",
              "mark": ["truck"], "line": [0, 1, 2]},
             {"say": "One way asks the kernel for one page with `mmap`, writes to it, and gives it back. Make a guess: how many times slower?",
              "voice": "One way asks the kernel for one page with M map, writes to it, and gives it back. Make a guess: how many times slower?",
              "mark": ["truck"], "line": [0, 1], "move": [[TF, "heavy", 0], [TF, "empty", 1300, "back"]]},
             {"say": "On the test Mac, the page took 1,871 to 2,074 ns. A block of 64 bytes from `malloc` took 7 ns.",
              "voice": "On the test Mac, the page took one thousand eight hundred seventy-one to two thousand seventy-four nanoseconds. A block from malloc took seven.",
              "mark": ["fridge"], "line": [3, 4, 5], "move": [[IF, "req", 0, "back"]],
              "notes": [["left", "page: about 2,000 ns", "danger"], ["right", "malloc: 7 ns", "mint"]]},
             {"say": "That is a factor of about 270. A database or a JVM asks for small blocks millions of times, so the factor matters.",
              "voice": "That is a factor of about two hundred seventy. A database or a J V M asks for small blocks millions of times, so the factor matters.",
              "mark": ["fridge"]},
         ]},
        {"part": 0, "title": "Each cup has a label, and leftovers merge",
         "chips": ["An 8-byte size field: a chunk", "First fit, then a split", "Free neighbours merge"],
         "show": CAFE, "links": OFF_SIDE,
         "code": {"title": "Malloc.kt", "lines": cut("lab",
             "val fit = freeChunks.entries.firstOrNull...",
             "  it.value >= size }",
             "if (free - size >= Sizes.MIN_CHUNK) {",
             "  freeChunks[start + size] = free - size",
             "freeChunks.remove(start + size)?.let...",
             "freeChunks.lowerEntry(start)?.let...")},
         "beats": [
             {"say": "Inside the fridge, each block has an 8-byte size field in front of it. The field and the block together are a chunk.",
              "voice": "Inside the fridge, each block has an eight byte size field in front of it. The field and the block together are a chunk.",
              "mark": ["fridge"], "notes": [["right", "size field + block: chunk", "sand"]]},
             {"say": "Ben gives a cup back with `free`. It reads the size and puts the chunk on a free list.",
              "voice": "Ben gives a cup back with free. It reads the size and puts the chunk on a free list.",
              "mark": ["ben"], "move": [[BF, "back", 0]]},
             {"say": "Ivy asks for a cup with `malloc`. In the lab model, it takes the first free chunk that fits, and splits off the rest.",
              "voice": "Ivy asks for a cup with malloc. In the lab model, it takes the first free chunk that fits, and splits off the rest.",
              "mark": ["ivy"], "line": [0, 1, 2, 3], "move": [[IF, "req", 0, "back"]]},
             {"say": "Two free chunks side by side merge into one, so a large request can use them later.",
              "mark": ["fridge"], "line": [4, 5]},
         ]},
        {"part": 0, "title": "An empty fridge orders a crate with brk",
         "chips": ["The top chunk, then `brk`", "`M_TOP_PAD`: 128 KB extra", "glibc 2.39 rules only"],
         "show": CAFE, "links": OFF_SIDE,
         "code": {"title": "Malloc.kt", "lines": cut("lab",
             "val topPad = 128 * 1024L",
             "if (brk - top < size + Sizes.MIN_CHUNK) {",
             "  if (size >= mmapThreshold)...",
             "  grow(size)",
             "}",
             "val extra = Sizes.pageUp(size + topPad...",
             "brk += extra")},
         "beats": [
             {"say": "The free space after the last chunk is the top chunk. When no free chunk fits, `malloc` cuts the block from the top chunk.",
              "voice": "The free space after the last chunk is the top chunk. When no free chunk fits, malloc cuts the block from the top chunk.",
              "mark": ["fridge"], "line": [1]},
             {"say": "When the top chunk is too small, `malloc` calls `brk`. It moves the end of the heap, the program break.",
              "voice": "When the top chunk is too small, malloc calls B R K. It moves the end of the heap, the program break.",
              "mark": ["truck"], "line": [3, 5, 6], "set": {"crates": {"n": 3}}, "move": [[TF, "heavy", 0]],
              "notes": [["left", "brk: a crate arrives", "plain"]]},
             {"say": "Each time, it takes 128 KB more than it needs. The man page names this `M_TOP_PAD`.",
              "voice": "Each time, it takes one hundred twenty-eight kilobytes more than it needs. The man page names this M top pad.",
              "mark": ["crates"], "line": [0, 5], "set": {"crates": {"n": 3}}, "notes": [["right", "M_TOP_PAD: 128 KB", "plain"]]},
             {"say": "So the next small requests need no system call. The lab box runs glibc 2.39, and other allocators use other rules.",
              "voice": "So the next small requests need no system call. The lab box runs G lib C two point three nine, and other allocators use other rules.",
              "mark": ["fridge"], "set": {"crates": {"n": 3}}, "move": [[IF, "req", 0, "back"]]},
         ]},
        # ================= part 2: small from the heap, large from mmap
        {"part": 1, "title": "Small cups from the fridge, large orders get crates",
         "chips": ["`sizes.c` under `strace`", "200 KB and 1 MB: own `mmap`", "The next 1 MB: `brk`"],
         "flat": {"svg": SEQ_SIZES},
         "beats": [
             {"say": "Now watch the calls to the wholesaler, in order. The lab file `sizes.c` first asks for 1,000 bytes.",
              "voice": "Now watch the calls to the wholesaler, in order. The lab file sizes dot C first asks for one thousand bytes.",
              "n": 1, "hi": ["m0"]},
             {"say": "The break moves up by 135,168 bytes. That is the chunk plus 128 KB, in whole pages.",
              "voice": "The break moves up by one hundred thirty-five thousand one hundred sixty-eight bytes. That is the chunk plus one hundred twenty-eight kilobytes, in whole pages.",
              "n": 2, "hi": ["m1"]},
             {"say": "The next 1,000 bytes and then 100 KB come from the top chunk, with no system call.",
              "voice": "The next one thousand bytes and then one hundred kilobytes come from the top chunk, with no system call.",
              "n": 3, "hi": ["m2"]},
             {"say": "200 KB gets its own crate from `mmap`, and so does 1 MB.",
              "voice": "Two hundred kilobytes gets its own crate from M map, and so does one megabyte.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Free the 1 MB block, and `munmap` gives it back to the kernel at once.",
              "voice": "Free the one megabyte block, and M unmap gives it back to the kernel at once.",
              "n": 6, "hi": ["m5"]},
             {"say": "Then ask for 1 MB again, and this time it comes from `brk`. Why the change?",
              "voice": "Then ask for one megabyte again, and this time it comes from B R K. Why the change?",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 1, "title": "glibc raises the limit after a large free",
         "chips": ["`M_MMAP_THRESHOLD`: 128 KB at start", "Raised to a freed size, up to 32 MB", "Only `mmap` memory leaves at once"],
         "show": CAFE, "set": {"crates": {"n": 3}}, "links": OFF_OWN,
         "code": {"title": "strace of sizes.c", "lines": cut(RUN_ALL + " box2",
             "brk(0xaaaacdab7000)",
             "mmap(NULL, 208896, PROT_READ|PROT_WRITE,...",
             "mmap(NULL, 1052672, PROT_READ|PROT_WRITE,...",
             "munmap(0xffffbb6cc000, 1052672)         = 0",
             "write(1, \"malloc 1 MB again\\n\", 18)     = 18",
             "brk(0xaaaacdbd0000)")},
         "beats": [
             {"say": "The man page says that `M_MMAP_THRESHOLD` is 128 KB at the start. A larger block gets its own crate from the truck.",
              "voice": "The man page says that the map threshold is one hundred twenty-eight kilobytes at the start. A larger block gets its own crate from the truck.",
              "mark": ["truck"], "line": [1, 2], "move": [[TI, "heavy", 0]], "notes": [["left", "128 KB or more: mmap", "plain"]]},
             {"say": "Ivy gives the 1 MB crate back, and it goes straight to the truck.",
              "voice": "Ivy gives the one megabyte crate back, and it goes straight to the truck.",
              "mark": ["ivy"], "line": [3], "move": [[TI, "empty", 0, "back"]], "notes": [["left", "free: munmap at once", "mint"]]},
             {"say": "Then glibc raises the threshold to the freed size, up to 32 MB. It bets that Ivy asks for that size again.",
              "voice": "Then G lib C raises the threshold to the freed size, up to thirty-two megabytes. It bets that Ivy asks for that size again.",
              "mark": ["fridge"], "line": [4, 5], "move": [[TF, "heavy", 0]], "notes": [["right", "threshold: up to 32 MB", "plain"]]},
             {"say": "A batch job with a 2 MB buffer sees the same. The first batch uses `mmap`, and the next batches use the heap.",
              "voice": "A batch job with a two megabyte buffer sees the same. The first batch uses M map, and the next batches use the heap.",
              "mark": ["fridge"]},
             {"say": "A block from `mmap` is the only memory that leaves at the moment of its `free`. So what happens to all the rest?",
              "voice": "A block from M map is the only memory that leaves at the moment of its free. So what happens to all the rest?",
              "mark": ["crates"]},
         ]},
        # ================= part 3: freed memory stays
        {"part": 2, "title": "Ivy frees 31 cups in 32, and RSS stays",
         "chips": ["`frag.c 32`", "200,000 blocks of 1,000 bytes", "RSS stays at 195 MB"],
         "show": CAFE, "set": {"crates": {"n": 9}, "fridge": {"food": 3}}, "links": OFF_SIDE,
         "code": {"title": "frag.c, and its output", "lines": cut("frag " + RUN_ALL + " box3",
             "block[i] = malloc(SIZE);",
             "if (i % keep == keep - 1) { kept++;...",
             "free(block[i]);",
             "start:                   RSS    1 MB",
             "malloc 200000 x 1000 B:  RSS  195 MB",
             "free all but 6250:       RSS  195 MB")},
         "beats": [
             {"say": "After a busy rush, Ivy holds 200,000 cups of 1,000 bytes. RSS, the memory in RAM, is 195 MB.",
              "voice": "After a busy rush, Ivy holds two hundred thousand cups of one thousand bytes. R S S, the memory in RAM, is one hundred ninety-five megabytes.",
              "mark": ["crates"], "line": [0, 4], "notes": [["right", "RSS 195 MB", "plain"]]},
             {"say": "Then she frees all cups but one in 32. Make a guess: how much RSS goes back?",
              "voice": "Then she frees all cups but one in thirty-two. Make a guess: how much R S S goes back?",
              "mark": ["ivy"], "line": [1, 2], "move": [[IF, "back", 0], [IF, "back", 700]]},
             {"say": "RSS stays at 195 MB. The freed cups go back to the fridge, not to the wholesaler.",
              "voice": "R S S stays at one hundred ninety-five megabytes. The freed cups go back to the fridge, not to the wholesaler.",
              "mark": ["fridge"], "line": [5], "notes": [["right", "after free: still 195 MB", "danger"]]},
             {"say": "In the code, `free` gives memory back to `malloc`, not to the kernel. That is not a leak.",
              "voice": "In the code, free gives memory back to malloc, not to the kernel. That is not a leak.",
              "mark": ["fridge"], "notes": [["left", "free: back to malloc", "sand"]]},
         ]},
        {"part": 2, "title": "One cup at the top holds the whole heap",
         "chips": ["The heap shrinks only from the top", "`M_TRIM_THRESHOLD`: 128 KB", "`frag.c 200000`: still 195 MB"],
         "show": CAFE, "set": {"crates": {"n": 9}, "fridge": {"food": 3}}, "links": OFF_SIDE,
         "code": {"title": "Malloc.kt, free", "lines": cut("lab",
             "if (start + size == top) {",
             "  top = start",
             "  if (brk - top >= trimThreshold)...",
             "} else {",
             "  freeChunks[start] = size",
             "}")},
         "beats": [
             {"say": "Two things keep the crates in the cafe. First, the heap can shrink only from the top, because `brk` moves one end.",
              "voice": "Two things keep the crates in the cafe. First, the heap can shrink only from the top, because B R K moves one end.",
              "mark": ["truck"], "line": [0]},
             {"say": "When the top chunk passes `M_TRIM_THRESHOLD`, 128 KB, `free` moves the break down.",
              "voice": "When the top chunk passes the trim threshold, one hundred twenty-eight kilobytes, free moves the break down.",
              "mark": ["fridge"], "line": [1, 2], "notes": [["right", "trim at 128 KB", "plain"]]},
             {"say": "But one block in use near the top holds each free chunk below it. Those chunks stay on the free list.",
              "mark": ["fridge"], "line": [3, 4], "notes": [["right", "one block holds the top", "danger"]]},
             {"say": "With `frag.c 200000`, Ivy keeps only the last cup. RSS still stayed at 195 MB.",
              "voice": "With frag dot C and two hundred thousand, Ivy keeps only the last cup. R S S still stayed at one hundred ninety-five megabytes.",
              "mark": ["crates"], "notes": [["left", "last cup kept: 195 MB", "danger"]]},
         ]},
        {"part": 2, "title": "malloc_trim gives back whole crates only",
         "chips": ["`malloc_trim(0)` and `madvise`", "RSS 33 MB, then 2 MB", "A page with one block stays"],
         "show": CAFE, "set": {"crates": {"n": 9}, "fridge": {"food": 3}}, "links": OFF_SIDE,
         "code": {"title": "frag.c, and its output", "lines": cut("frag " + RUN_ALL + " box3",
             "malloc_trim(0);",
             "after malloc_trim(0):    RSS   33 MB...",
             "free the rest:           RSS    2 MB...",
             "free all but 1:          RSS  195 MB...",
             "after malloc_trim(0):    RSS    2 MB...")},
         "beats": [
             {"say": "Second, a free chunk in the middle still has its pages in RAM. The allocator must tell the kernel with `madvise`.",
              "voice": "Second, a free chunk in the middle still has its pages in RAM. The allocator must tell the kernel with M advise.",
              "mark": ["fridge"]},
             {"say": "glibc does this when the program calls `malloc_trim(0)`. With one cup in 32 kept, RSS fell to 33 MB.",
              "voice": "G lib C does this when the program calls malloc trim. With one cup in thirty-two kept, R S S fell to thirty-three megabytes.",
              "mark": ["truck"], "line": [0, 1], "set": {"crates": {"n": 3}}, "move": [[TF, "empty", 0, "back"]],
              "notes": [["right", "after trim: 33 MB", "mint"]]},
             {"say": "With only the last cup kept, it fell to 2 MB. The heap still spanned 192 MB of addresses.",
              "voice": "With only the last cup kept, it fell to two megabytes. The heap still spanned one hundred ninety-two megabytes of addresses.",
              "mark": ["crates"], "line": [3, 4], "set": {"crates": {"n": 2}}},
             {"say": "Why not zero? The kernel takes memory back only in whole 4 KB pages, and a page with one block in use stays.",
              "voice": "Why not zero? The kernel takes memory back only in whole four kilobyte pages, and a page with one block in use stays.",
              "mark": ["crates"], "set": {"crates": {"n": 2}}, "notes": [["left", "whole 4 KB pages only", "sand"]]},
             {"say": "Free memory in pieces is fragmentation. Here the picture breaks: a crate with one cup in it stays in the cafe.",
              "mark": ["crates"], "set": {"crates": {"n": 2}}, "notes": [["left", "fragmentation", "danger"]]},
         ]},
        {"part": 2, "title": "A kept peak levels off, and a leak climbs",
         "chips": ["RSS near the peak, then flat", "A leak grows under steady work", "Judge growth, not size"],
         "show": CAFE, "set": {"crates": {"n": 9}}, "links": OFF_SIDE,
         "beats": [
             {"say": "A service that builds a large structure and keeps a few survivors looks like `frag.c`.",
              "voice": "A service that builds a large structure and keeps a few survivors looks like frag dot C.",
              "mark": ["crates"]},
             {"say": "Its RSS climbs to the peak and stays near it. A real leak grows on and on under steady work.",
              "voice": "Its R S S climbs to the peak and stays near it. A real leak grows on and on under steady work.",
              "mark": ["crates"], "notes": [["right", "a kept peak: flat", "plain"]]},
             {"say": "So judge a leak by its growth, not by its size. Now both cooks need the fridge at the same time.",
              "mark": ["ivy", "ben"], "notes": [["left", "growth, not size", "mint"]]},
         ]},
        # ================= part 4: arenas
        {"part": 3, "title": "Sixteen cooks wait at one fridge door",
         "chips": ["One lock on the free lists", "16 threads x 200,000 pairs", "One arena: 291 to 310 ms"],
         "show": CAFE, "set": {"crates": {"n": 2}}, "links": OFF_SIDE,
         "code": {"title": "arenas.c, three runs", "lines": cut(RUN_ALL + " box4",
             "MALLOC_ARENA_MAX=1, 16 threads",
             "...malloc+free pairs at once: 310 ms",
             "...malloc+free pairs at once: 309 ms",
             "...malloc+free pairs at once: 291 ms")},
         "beats": [
             {"say": "The free lists are shared. So `malloc` and `free` hold a lock while they change them, like a single fridge door.",
              "voice": "The free lists are shared. So malloc and free hold a lock while they change them, like a single fridge door.",
              "mark": ["fridge"], "move": [[IF, "req", 0, "back"], [BF, "req", 300, "back"]]},
             {"say": "The lab file `arenas.c` runs 16 threads at once, each with 200,000 `malloc` and `free` pairs.",
              "voice": "The lab file arenas dot C runs sixteen threads at once, each with two hundred thousand malloc and free pairs.",
              "mark": ["ivy", "ben"], "line": [0, 1]},
             {"say": "With one heap for all threads, the work took 291 to 310 ms. The cooks wait at the door.",
              "voice": "With one heap for all threads, the work took two hundred ninety-one to three hundred ten milliseconds. The cooks wait at the door.",
              "mark": ["fridge"], "line": [1, 2, 3], "notes": [["left", "one door: 291-310 ms", "danger"]]},
             {"say": "The first fix looks easy: give each cook a fridge of their own.",
              "mark": ["ivy", "ben"]},
         ]},
        {"part": 3, "title": "Each cook gets a fridge: an arena",
         "chips": ["An arena: a heap with its own lock", "Defaults: 68 to 74 ms", "12 CPUs: 16 arenas plus main"],
         "show": ARENA, "set": {"crates": {"n": 2}}, "links": {TI: "hide"},
         "code": {"title": "Malloc.kt, arenaFor", "lines": cut("lab",
             "byThread[thread]?.let { return it }",
             "val heap = when {",
             "  thread == 0 -> heaps[0]",
             "  heaps.size < limit -> newArena()",
             "  else -> heaps[nextShared++ % heaps.size]",
             "}",
             "byThread[thread] = heap")},
         "beats": [
             {"say": "glibc does that. Each thread can get an arena: a full heap with its own lock, free lists and top chunk.",
              "voice": "G lib C does that. Each thread can get an arena: a full heap with its own lock, free lists and top chunk.",
              "mark": ["f2", "f3"], "move": [[I2, "req", 0, "back"], [B3, "req", 0, "back"]],
              "notes": [["right", "a fridge: an arena", "sand"]]},
             {"say": "The main thread uses the `brk` heap. Another thread gets an arena at its first `malloc`, and keeps it.",
              "voice": "The main thread uses the B R K heap. Another thread gets an arena at its first malloc, and keeps it.",
              "mark": ["ivy"], "line": [0, 2, 3, 6]},
             {"say": "The limit is a multiple of the number of CPUs. With 12 CPUs in the lab box, 16 threads got 16 arenas, plus the main arena.",
              "voice": "The limit is a multiple of the number of C P Us. With twelve C P Us in the lab box, sixteen threads got sixteen arenas, plus the main arena.",
              "mark": ["f2", "f3"], "line": [3, 4]},
             {"say": "With the defaults, the same busy work took 68 to 74 ms. So what is the catch?",
              "voice": "With the defaults, the same busy work took sixty-eight to seventy-four milliseconds. So what is the catch?",
              "mark": ["f2", "f3"], "notes": [["left", "17 arenas: 68-74 ms", "mint"]]},
         ]},
        {"part": 3, "title": "Each fridge keeps the leftovers of its cook",
         "chips": ["16 threads, 16 MB each, in turn", "17 arenas: RSS 253 MB", "Fewer arenas, more waiting"],
         "callout": ["tip", "Rule", "Free memory belongs to its arena. Fewer arenas, fewer kept peaks."],
         "show": ARENA, "set": {"crates": {"n": 9}}, "links": {TI: "hide"},
         "code": {"title": "arenas.c output", "lines": cut(RUN_ALL + " box4",
             "...arenas 17, RSS 253 MB, VSZ 1155 MB",
             "MALLOC_ARENA_MAX=2, 16 threads",
             "...pairs at once: 161 ms",
             "...arenas 2, RSS 33 MB, VSZ 210 MB",
             "...arenas 1, RSS 17 MB, VSZ 146 MB")},
         "beats": [
             {"say": "Now the cooks work in turn. Each one asks for 16 MB in small blocks, and frees all but its last block.",
              "voice": "Now the cooks work in turn. Each one asks for sixteen megabytes in small blocks, and frees all but its last block.",
              "mark": ["ivy", "ben"], "move": [[I2, "req", 0, "back"], [I2, "back", 900], [B3, "req", 1500, "back"]]},
             {"say": "Free memory belongs to its arena. Ben in another fridge cannot use the leftovers of Ivy.",
              "mark": ["f2"], "notes": [["right", "leftovers stay in arena", "danger"]]},
             {"say": "So 17 arenas held 16 peaks, and RSS was 253 MB. The reserved addresses, VSZ, were 1,155 MB.",
              "voice": "So seventeen arenas held sixteen peaks, and R S S was two hundred fifty-three megabytes. The reserved addresses, V S Z, were one thousand one hundred fifty-five megabytes.",
              "mark": ["crates"], "line": [0], "notes": [["left", "17 arenas: RSS 253 MB", "danger"]]},
             {"say": "The turn: `MALLOC_ARENA_MAX=2` gave 2 arenas and RSS 33 MB. One arena gave 17 MB, because each cook reuses the chunks before.",
              "voice": "The turn: at most two arenas gave R S S thirty-three megabytes. One arena gave seventeen megabytes, because each cook reuses the chunks before.",
              "mark": ["fridge"], "line": [1, 3, 4], "remove": ["f2", "f3"], "set": {"crates": {"n": 3}},
              "notes": [["left", "2 arenas: RSS 33 MB", "mint"]]},
             {"say": "The price is the wait. With two arenas, the busy work took 161 to 167 ms.",
              "voice": "The price is the wait. With two arenas, the busy work took one hundred sixty-one to one hundred sixty-seven milliseconds.",
              "mark": ["fridge"], "line": [2], "set": {"crates": {"n": 3}}, "notes": [["right", "2 arenas: 161-167 ms", "plain"]]},
         ]},
        # ================= part 5: the memory of a JVM
        {"part": 4, "title": "A Java program pours zlib milk outside its heap",
         "chips": ["`NativeChurn`, a 64 MB heap", "1,024 `Deflater` objects", "zlib state outside the Java heap"],
         "show": ARENA, "set": {"crates": {"n": 9}}, "links": {TI: "hide"},
         "code": {"title": "NativeChurn.java", "lines": cut("churn",
             "for (int i = 0; i < PER_THREAD; i++) {",
             "  Deflater d = new Deflater(6);",
             "  d.setInput(input);",
             "  d.deflate(out);",
             "  mine.add(d);",
             "}",
             "...mine.get(i).end();")},
         "beats": [
             {"say": "Back at the cafe, the cooks now run a Java service. `NativeChurn` runs with a 64 MB heap, and 16 threads take turns.",
              "voice": "Back at the cafe, the cooks now run a Java service. Native churn runs with a sixty-four megabyte heap, and sixteen threads take turns.",
              "mark": ["ivy", "ben"]},
             {"say": "Each thread makes 64 `Deflater` objects, compresses with each, and ends all but one.",
              "voice": "Each thread makes sixty-four deflater objects, compresses with each, and ends all but one.",
              "mark": ["ivy"], "line": [0, 1, 2, 3, 4, 6], "move": [[I2, "req", 0, "back"], [I2, "back", 1100]]},
             {"say": "A `Deflater` keeps the state of zlib, a C library. zlib gets that state from `malloc`, outside the Java heap.",
              "voice": "A deflater keeps the state of Z lib, a C library. Z lib gets that state from malloc, outside the Java heap.",
              "mark": ["f2", "f3"], "line": [1], "notes": [["right", "zlib: malloc, not heap", "sand"]]},
         ]},
        {"part": 4, "title": "NMT counts only what the JVM asks for",
         "chips": ["`-XX:NativeMemoryTracking=summary`", "`reserved` and `committed`", "Costs 5 to 10%, misses zlib"],
         "show": ARENA + ["lens"], "set": {"crates": {"n": 9}}, "links": {TI: "hide"},
         "code": {"title": "jcmd in the lab box", "lines": cut("box5 " + RUN_ALL,
             "-XX:NativeMemoryTracking=summary",
             "jcmd $pid VM.native_memory summary...",
             "Total: reserved=1523MB, committed=145MB",
             "malloc: 24MB #8172, peak=24MB #8174")},
         "beats": [
             {"say": "In the code, the lens is Native Memory Tracking, or NMT. It counts the memory that the JVM itself asks for.",
              "voice": "In the code, the lens is the native memory tracker, or N M T. It counts the memory that the J V M itself asks for.",
              "mark": ["lens"], "line": [0], "notes": [["left", "the lens: NMT", "sand"]]},
             {"say": "That is the heap, metaspace, the code cache, thread stacks, the garbage collector and its own `malloc` calls.",
              "voice": "That is the heap, metaspace, the code cache, thread stacks, the garbage collector and its own malloc calls.",
              "mark": ["lens"]},
             {"say": "Start the JVM with the flag, then run `jcmd`. Each line has reserved addresses, and committed memory ready to use.",
              "voice": "Start the J V M with the flag, then run J C M D. Each line has reserved addresses, and committed memory ready to use.",
              "mark": ["lens"], "line": [1, 2, 3]},
             {"say": "In the Oracle guide, NMT costs 5 to 10% of JVM speed. It does not see memory of code such as zlib.",
              "voice": "In the Oracle guide, N M T costs five to ten percent of J V M speed. It does not see memory of code such as Z lib.",
              "mark": ["f2", "f3"], "notes": [["right", "NMT misses zlib", "danger"]]},
         ]},
        {"part": 4, "title": "NMT stays at 145 MB, and RssAnon falls",
         "chips": ["NMT committed 145 MB", "RssAnon about 302 MB, then 127 MB", "The gap is outside the JVM"],
         "show": ARENA + ["lens"], "set": {"crates": {"n": 9}}, "links": {TI: "hide"},
         "code": {"title": "Two runs in the lab box", "lines": cut("box5 " + RUN_ALL,
             "pid 35, MALLOC_ARENA_MAX=(unset)...",
             "Total: reserved=1523MB, committed=145MB",
             "RssAnon:\t  308972 kB",
             "RssFile:\t   19080 kB",
             "pid 104, MALLOC_ARENA_MAX=2...",
             "Total: reserved=1523MB, committed=144MB",
             "RssAnon:\t  129732 kB")},
         "beats": [
             {"say": "Read the memory in three layers. With the defaults, NMT committed 145 MB.",
              "voice": "Read the memory in three layers. With the defaults, N M T committed one hundred forty-five megabytes.",
              "mark": ["lens"], "line": [0, 1], "notes": [["left", "NMT: 145 MB", "plain"]]},
             {"say": "The kernel gave `RssAnon`, the anonymous memory, at about 302 MB. The gap of about 157 MB is outside the JVM.",
              "voice": "The kernel gave R S S anon, the anonymous memory, at about three hundred two megabytes. The gap of about one hundred fifty-seven megabytes is outside the J V M.",
              "mark": ["crates"], "line": [2], "notes": [["right", "RssAnon: about 302 MB", "danger"]]},
             {"say": "`RssFile`, the pages of files, was about 19 MB. A container limit counts both.",
              "voice": "R S S file, the pages of files, was about nineteen megabytes. A container limit counts both.",
              "mark": ["crates"], "line": [3]},
             {"say": "Make a guess: with two arenas, which number moves? NMT stayed at 145 MB, and its malloc line at 24 MB.",
              "voice": "Make a guess: with two arenas, which number moves? N M T stayed at one hundred forty-five megabytes, and its malloc line at twenty-four.",
              "mark": ["lens"], "line": [4, 5], "remove": ["f2", "f3"], "set": {"crates": {"n": 4}}},
             {"say": "But `RssAnon` fell to about 127 to 128 MB. About 175 MB was zlib memory that the arenas kept.",
              "voice": "But R S S anon fell to about one hundred twenty-seven megabytes. About one hundred seventy-five megabytes was Z lib memory that the arenas kept.",
              "mark": ["crates"], "line": [6], "remove": ["f2", "f3"], "set": {"crates": {"n": 4}},
              "notes": [["right", "2 arenas: about 127 MB", "mint"]]},
         ]},
        # ================= all parts: how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, strace and Gradle", "7 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box3 box4 " + RUN_ALL,
             "cd labs",
             "docker compose -f env/labbox.yml run --rm box",
             "gcc -O2 -o /tmp/bulk os/c/l08/bulk.c && /tmp/bulk",
             "/tmp/frag 32",
             "MALLOC_ARENA_MAX=2 /tmp/arenas",
             "...arenas 2, RSS 33 MB, VSZ 210 MB",
             "./gradlew :os:test --tests 'sfz.os.l08.*'",
             "7 tests completed, 7 failed",
             "labs/os/src/main/kotlin/sfz/os/l08/Malloc.kt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box with Docker.",
              "line": [0, 1]},
             {"say": "Time `bulk.c`, run `frag.c` with 32, and run `arenas.c` with two arenas.",
              "voice": "Time bulk dot C, run frag dot C with thirty-two, and run arenas dot C with two arenas.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 7 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all seven tests failed at first.",
              "line": [6, 7]},
             {"say": "Write `malloc`, `free` and `arenaFor` in `Malloc.kt`. The tests replay real runs, and with the reference answer all 7 pass.",
              "voice": "Write malloc, free and arena for, in malloc dot K T. The tests replay real runs, and with the reference answer all seven pass.",
              "line": [8, 6]},
         ]},
        {"part": 4, "title": "Two fridges, few crates, and no false leak",
         "chips": ["RSS against NMT", "`MALLOC_ARENA_MAX=2` for many threads", "Watch the trend for hours"],
         "show": CAFE + ["lens"], "set": {"crates": {"n": 4}}, "links": OFF_SIDE,
         "code": {"title": "Check your service", "lines": cut("worked box4",
             "grep -E '^(RssAnon|RssFile)'...",
             "jcmd $pid VM.native_memory summary...",
             "MALLOC_ARENA_MAX=2 /tmp/arenas")},
         "beats": [
             {"say": "The cafe now runs two fridges. The cooks wait a little, and the crates stay few.",
              "mark": ["fridge"], "move": [[IF, "req", 0, "back"], [BF, "req", 400, "back"]],
              "notes": [["left", "two fridges, few crates", "mint"]]},
             {"say": "In your code, compare the RSS of each service with its NMT total. Is the gap outside the JVM?",
              "voice": "In your code, compare the R S S of each service with its N M T total. Is the gap outside the J V M?",
              "mark": ["lens"], "line": [0, 1], "notes": [["right", "where is your gap?", "sand"]]},
             {"say": "Then look at the allocator first: `MALLOC_ARENA_MAX`, the C libraries and the JNI code.",
              "voice": "Then look at the allocator first: the arena limit, the C libraries and the J N I code.",
              "mark": ["fridge"], "line": [2]},
             {"say": "For hundreds of threads that call C code, try 2 or 4 arenas, and measure the lock cost.",
              "voice": "For hundreds of threads that call C code, try two or four arenas, and measure the lock cost.",
              "mark": ["ivy", "ben"]},
             {"say": "And before you call high RSS a leak, watch it for hours under steady load. A kept peak stays flat.",
              "voice": "And before you call high R S S a leak, watch it for hours under steady load. A kept peak stays flat.",
              "mark": ["crates"]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}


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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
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
    out = ROOT / "content/story/os-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
