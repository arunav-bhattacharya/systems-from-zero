#!/usr/bin/env python3
"""The story video of os-06, "Virtual memory: page tables, the TLB and page faults": writes content/story/os-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os06_stage.py): the same hotel desk, the
same people and the same objects, and it plays alone.

The plan:
- The place: the front desk of your hotel, which takes tour groups. The letter of each group says rooms 1 to 40.
- The people: Mia at the front desk (the hardware that translates), Omar the manager (the kernel), and two tour groups, A and B (two processes).
- The stake: both groups have a room 12. If the desk gives out the number on the letter, two groups meet in one room, and a guest can walk into the room of another group.
- Steps 1 to 3 (part 1): two groups, one list for each (the page table); the regions of cat in /proc/self/maps; why not real rooms (base and limit, gaps), pages and frames of one size (4096 in the box, 16384 on the Mac).
- Steps 4 to 6 (part 2): one flat list is 512 GB for each process; a binder with tabs (four 9-bit indices and a 12-bit offset, 0xffff42401234 gives 511, 509, 18, 1 and 0x234); a sequence diagram of the walk, four reads in order.
- Steps 7 to 9 (part 3): the note on the desk (the TLB, an LRU cache in the lab); the note overflows at 16 MB (29.2 to 30.1 ns against 0.9 ns); one line for a full floor (2 MB pages: 7.0 to 7.1 ns, THP always).
- Steps 10 to 13 (part 4): a booking of 1 GB with RSS at 1 MB; a sequence diagram of the page fault; 262,147 faults in 121 to 131 ms, 515 with huge pages; minor and major faults, SIGSEGV for room 99.
- Steps 14 to 16 (part 5): a JVM books 7.0 GB and uses 177 MB (VSZ and RSS); AlwaysPreTouch (175 MB against 1,089 MB); a 300 MB container (exit 0, then exit 137 at start).
- Steps 17 and 18 (all parts): how to do it on your computer; the return.
- The first fix that fails: one fixed room for each program (a base and a limit). Each group then needs one unbroken run of rooms, and the free rooms break into gaps.
- The turn: cut the hotel and the letters into pieces of one size, and keep a list for each group. A note on the desk saves the walk, and a room is made up only on the first open of its door.
- The real thing: /proc/self/maps, getconf, the kernel config, Paging.split, the Tlb and Mmu of the lab, tlb.c and touch.c with their output, /usr/bin/time -v, ps and smaps_rollup of the JVM, in code panels, two sequence diagrams and a terminal step.
- The cost or the limit: four dependent reads on each TLB miss; a TLB reach of entries times page size; one fault of about half a microsecond for each page; huge pages do not shrink the tables; a heap that grows into its limit dies hours later; pre-touch puts the full heap in RAM from the first second.
- The return: next season, Mia watches the rooms in use. In your code, look for the alert on VSZ, and change it to RSS and to major faults.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os06_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUNS = [Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-05"),
        Path("/private/tmp/claude-501/s/683815132202/scratchpad/sv-os05/run")]
LESSON = json.loads((ROOT / "content/lessons/os-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "touch": (LAB / "c/l06/touch.c").read_text(),
    "tlbc": (LAB / "c/l06/tlb.c").read_text(),
    "idle": (LAB / "src/demo/java/sfz/os/l06/demo/Idle.java").read_text(),
    "lab": (LAB / "src/solution/kotlin/sfz/os/l06/Paging.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": json.dumps(LESSON["worked"]).replace("\\n", "\n").replace("\\t", "\t").replace('\\"', '"'),
    "note": (ROOT / "brief/retrofit/os-06.md").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in RUNS:   # the raw measured output, when this computer still has it
    if d.exists():
        for f in list(d.glob("m06*.out")) + list(d.glob("*06.txt")):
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


GA, GB, DA, DB, AR, BR = "ga", "gb", "da", "db", "ar", "br"
ALL = ["rooms", "la", "lb", "desk", "ga", "gb"]
NOTE = ALL + ["note"]
MGR = ALL + ["omar"]
R0 = {"rooms": {"rooms": ["A12", "", "B12", "A1", "B1", ""], "ready": [0, 2, 3, 4]}}
BOOKED = {"rooms": {"rooms": ["A12", "", "B12", "A1", "", ""], "ready": [0, 2, 3]},
          "lb": {"lines": ["line", "free", "free", "free"]}}
MADE = {"rooms": {"rooms": ["A12", "", "B12", "A1", "B1", ""], "ready": [0, 2, 3, 4]},
        "lb": {"lines": ["line", "new", "free", "free"]}}

things = json.loads(json.dumps(STAGE["things"]))

TLB_OUT = cut("box3 " + RUN_ALL,
    "buffer    pages(4 KB)   4 KB pages",
    "    1 MB         256       0.9 ns",
    "   16 MB        4096      29.2 ns",
    "   16 MB        4096      30.1 ns",
    " 1024 MB      262144     106.8 ns")

SEQ_WALK = seq(["Mia", "Root table", "Levels 1, 2", "Level 3"], [
    {"from": "Mia", "to": "Root table", "label": "entry 511"},
    {"from": "Root table", "to": "Mia", "label": "next table", "kind": "reply"},
    {"from": "Mia", "to": "Levels 1, 2", "label": "entry 509, then 18"},
    {"from": "Levels 1, 2", "to": "Mia", "label": "next table", "kind": "reply"},
    {"from": "Mia", "to": "Level 3", "label": "entry 1"},
    {"from": "Level 3", "to": "Mia", "label": "the frame", "kind": "reply"},
    {"from": "Mia", "to": "Mia", "label": "byte 0x234"},
], label="The walk for 0xffff42401234: each read waits for the read before it")

SEQ_FAULT = seq(["Guest", "Mia", "Omar", "List"], [
    {"from": "Guest", "to": "Mia", "label": "write to a page"},
    {"from": "Mia", "to": "List", "label": "walk"},
    {"from": "List", "to": "Mia", "label": "empty entry", "kind": "reply"},
    {"from": "Mia", "to": "Omar", "label": "page fault"},
    {"from": "Omar", "to": "Omar", "label": "zero a free frame"},
    {"from": "Omar", "to": "List", "label": "write the frame"},
    {"from": "Omar", "to": "Mia", "label": "return", "kind": "reply"},
    {"from": "Mia", "to": "List", "label": "same write again: it works"},
], label="A page fault: the walk finds an empty entry, the kernel fills it, and the instruction runs again")

STORY = {
    "slug": "os-06", "lesson": "os-06", "section": 0,
    "title": "Two tour groups, one hotel desk: virtual memory",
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
        # ================= part 1: own addresses, and a page table for each process
        {"part": 0, "title": "Two tour groups both have a room 12",
         "chips": ["Two processes, one RAM", "Each letter says rooms 1 to 40", "Two groups in one room"],
         "show": ALL, "set": R0,
         "beats": [
             {"say": "Your hotel takes tour groups. The letter of each group says rooms 1 to 40, so groups A and B both have a room 12.",
              "voice": "Your hotel takes tour groups. The letter of each group says rooms one to forty, so groups A and B both have a room twelve.",
              "mark": ["ga", "gb"], "notes": [["left", "two groups, two letters", "sand"]]},
             {"say": "If the desk gives out the number on the letter, both groups go into one room.",
              "mark": ["rooms"], "notes": [["right", "two groups, one room", "danger"]]},
             {"say": "And a guest of group A can walk into the room of group B.",
              "mark": ["gb"]},
             {"say": "So Mia at the front desk keeps one list for each group: the real room of each number.",
              "mark": ["desk"], "move": [[GA, "req", 0], [DA, "req", 700], [AR, "req", 1400]]},
             {"say": "In the code, a group is a process, and a room is a place in RAM. The list is the page table.",
              "mark": ["la", "lb"], "notes": [["left", "the list: the page table", "sand"]]},
         ]},
        {"part": 0, "title": "Each process sees only its own addresses",
         "chips": ["`cat /proc/self/maps`", "Code, heap, C library, stack", "An address is not a place in RAM"],
         "show": ALL, "set": R0,
         "code": {"title": "cat /proc/self/maps, lab box", "lines": cut("box1 " + RUN_ALL,
             "aaaab3bc0000-aaaab3bc7000 r-xp...",
             "...    /usr/bin/cat",
             "aaaada0fd000-aaaada11e000 rw-p...",
             "...    [heap]",
             "ffffacb00000-ffffacc9a000 r-xp...",
             "...    /usr/lib/aarch64-linux-gnu/libc.so.6",
             "fffff4a26000-fffff4a47000 rw-p...",
             "...    [stack]")},
         "beats": [
             {"say": "Here is the letter of one real process. In the lab box, `cat /proc/self/maps` lists the regions that `cat` can use.",
              "voice": "Here is the letter of one real process. In the lab box, cat of proc self maps lists the regions that cat can use.",
              "mark": ["ga"], "line": [0, 1]},
             {"say": "First comes its code. Then come the heap and the C library, and at the end, the stack.",
              "mark": ["la"], "line": [2, 3, 4, 5, 6, 7]},
             {"say": "These addresses are virtual. On each read and write, the hardware translates the address into a place in RAM.",
              "mark": ["desk"], "move": [[GA, "req", 0], [DA, "req", 700], [AR, "req", 1400]],
              "notes": [["left", "virtual addresses", "plain"]]},
             {"say": "In the code, Mia is that hardware. Group B uses the same numbers, and it reaches other rooms.",
              "mark": ["rooms"], "move": [[GB, "req", 0], [DB, "req", 700], [BR, "req", 1400]],
              "notes": [["right", "same number, two rooms", "mint"]]},
         ]},
        {"part": 0, "title": "Rooms and numbers come in pieces of one size",
         "chips": ["`getconf PAGESIZE`", "4096 in the box, 16384 on the Mac", "A fixed 4096 is wrong"],
         "show": ALL, "set": R0,
         "code": {"title": "getconf PAGESIZE", "lines": cut("box1 " + RUN_ALL,
             "getconf PAGESIZE",
             "4096",
             "16384")},
         "beats": [
             {"say": "Why not one fixed run of rooms for each group, with a first room and a last room? That is a base and a limit.",
              "mark": ["rooms"]},
             {"say": "That first fix fails. Each group needs one unbroken run of rooms, and the free rooms break into gaps.",
              "mark": ["rooms"], "notes": [["right", "base and limit: gaps", "danger"]]},
             {"say": "So the hardware cuts both sides into pieces of one size. RAM has frames, and virtual addresses have pages.",
              "mark": ["la"], "notes": [["left", "pages map to frames", "plain"]]},
             {"say": "In the lab box, `getconf PAGESIZE` prints 4096. On the Mac itself, it prints 16384.",
              "voice": "In the lab box, get conf page size prints four thousand ninety-six. On the Mac itself, it prints sixteen thousand three hundred eighty-four.",
              "mark": ["desk"], "line": [0, 1, 2]},
             {"say": "Any page can live in any frame, so a 1 GB heap needs no unbroken gigabyte. Code that rounds to pages must ask for the size.",
              "voice": "Any page can live in any frame, so a one gigabyte heap needs no unbroken gigabyte. Code that rounds to pages must ask for the size.",
              "mark": ["rooms"], "notes": [["right", "ask for the page size", "mint"]]},
         ]},
        # ================= part 2: the walk through four tables
        {"part": 1, "title": "One flat list is 512 GB for each group",
         "chips": ["48-bit virtual addresses", "2 to the power 36 pages", "Flat list: 512 GB, RAM: 7,935 MB"],
         "show": ALL, "set": R0,
         "code": {"title": "kernel config of the lab box", "lines": cut("text note",
             "CONFIG_ARM64_VA_BITS=48",
             "CONFIG_PGTABLE_LEVELS=4",
             "CONFIG_ARM64_4K_PAGES=y")},
         "beats": [
             {"say": "How long is one list? The kernel of the lab box uses 48-bit virtual addresses.",
              "voice": "How long is one list? The kernel of the lab box uses forty-eight-bit virtual addresses.",
              "mark": ["la"], "line": [0]},
             {"say": "That is 256 TB, or 2 to the power 36 pages.",
              "voice": "That is two hundred fifty-six terabytes, or two to the power thirty-six pages.",
              "mark": ["la"]},
             {"say": "One flat list with 8 bytes for each page needs 512 GB for each process.",
              "voice": "One flat list with eight bytes for each page needs five hundred twelve gigabytes for each process.",
              "mark": ["la"], "notes": [["left", "flat list: 512 GB", "danger"]]},
             {"say": "The lab box has 7,935 MB of RAM in total. So the list cannot be flat.",
              "voice": "The lab box has seven thousand nine hundred thirty-five megabytes of RAM in total. So the list cannot be flat.",
              "mark": ["rooms"]},
         ]},
        {"part": 1, "title": "The list is a binder with four tabs",
         "chips": ["Four 9-bit indices, a 12-bit offset", "`0xffff42401234`: 511, 509, 18, 1", "Four reads for each lookup"],
         "show": ALL, "set": dict(R0, la={"pages": 2}, lb={"pages": 2}),
         "code": {"title": "Paging.kt, and the box", "lines": cut("lab box2",
             "fun split(va: Long): Split {",
             "  val indices = (0 until LEVELS).map {",
             "    ...// 39, 30, 21, 12",
             "    ...// keep 9 bits",
             "  }",
             "  return Split(indices, ...",
             "[511, 509, 18, 1] 0x234")},
         "beats": [
             {"say": "So each list is a binder with tabs. One part of the number picks a tab, the next picks a page, and the last picks a line.",
              "mark": ["la"], "move": [[GA, "req", 0], [DA, "req", 700]]},
             {"say": "A page has 4,096 bytes, so the last 12 bits of an address are the offset.",
              "voice": "A page has four thousand ninety-six bytes, so the last twelve bits of an address are the offset.",
              "mark": ["la"], "line": [5]},
             {"say": "The other 36 bits split into four groups of 9. That is the table tree with four levels.",
              "voice": "The other thirty-six bits split into four groups of nine. That is the table tree with four levels.",
              "mark": ["la"], "line": [0, 1, 2, 3], "notes": [["left", "four levels of 9 bits", "plain"]]},
             {"say": "Take the address `0xffff42401234`. Its indices are 511, 509, 18 and 1, and its byte is `0x234`.",
              "voice": "Take the address in the box. Its indices are five hundred eleven, five hundred nine, eighteen and one, and its byte is hex two three four.",
              "mark": ["la"], "line": [6], "move": [[AR, "req", 0]],
              "notes": [["left", "511, 509, 18, 1, 0x234", "plain"]]},
             {"say": "Each table has 512 entries of 8 bytes, so it fills exactly one 4 KB page.",
              "voice": "Each table has five hundred twelve entries of eight bytes, so it fills exactly one four kilobyte page.",
              "mark": ["lb"]},
         ]},
        {"part": 1, "title": "Four reads in a row before each read",
         "chips": ["Root, level 1, level 2, level 3", "Each read waits for the one before", "Slow when each read pays a walk"],
         "flat": {"svg": SEQ_WALK},
         "beats": [
             {"say": "Here is the walk, from top to bottom. Entry 511 of the root table points to the next table.",
              "voice": "Here is the walk, from top to bottom. Entry five hundred eleven of the root table points to the next table.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Entries 509 and 18 do the same at levels 1 and 2.",
              "voice": "Entries five hundred nine and eighteen do the same at levels one and two.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Entry 1 at level 3 holds the frame. Then the offset picks the byte.",
              "voice": "Entry one at level three holds the frame. Then the offset picks the byte.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "A table exists only under addresses that the process uses. The tables of `cat` took 44 KB or less.",
              "voice": "A table exists only under addresses that the process uses. The tables of cat took forty-four kilobytes or less.",
              "n": 7, "hi": ["p:Level 3"]},
             {"say": "But each read waits for the read before it. So four reads before each read are slow.",
              "n": 7, "hi": ["m0", "m2", "m4"]},
         ]},
        # ================= part 3: the TLB
        {"part": 2, "title": "A note on the desk saves the walk",
         "chips": ["The TLB: recent translations", "A hit costs almost nothing", "A miss walks four tables"],
         "show": NOTE, "set": R0,
         "code": {"title": "Paging.kt", "lines": cut("lab",
             "class Tlb(val capacity: Int) {",
             "  ...LinkedHashMap<Long, Long>(...",
             "    ...removeEldestEntry(...",
             "      ...size > capacity",
             "fun lookup(vpn: Long): Long? = entries[vpn]")},
         "beats": [
             {"say": "Mia writes the last few lookups on a note on the desk. A guest on the note goes up at once.",
              "mark": ["note"], "move": [[GA, "req", 0], [GA, "back", 700, "back"]],
              "notes": [["left", "the last few lookups", "sand"]]},
             {"say": "In the code, the note is the TLB, the translation lookaside buffer. It caches page numbers and their frames.",
              "voice": "In the code, the note is the T L B, the translation lookaside buffer. It caches page numbers and their frames.",
              "mark": ["note"], "line": [0, 4], "notes": [["left", "the note is the TLB", "sand"]]},
             {"say": "In the lab, the TLB keeps recent translations. When it is full, it drops the oldest one.",
              "voice": "In the lab, the T L B keeps recent translations. When it is full, it drops the oldest one.",
              "mark": ["note"], "line": [1, 2, 3]},
             {"say": "A hit adds almost nothing. A miss walks the four tables.",
              "mark": ["la"], "move": [[GA, "req", 0], [DA, "req", 600], [AR, "req", 1200]]},
             {"say": "The reach of the TLB is its number of entries times the page size. What happens past the reach?",
              "voice": "The reach of the T L B is its number of entries times the page size. What happens past the reach?",
              "mark": ["note"], "notes": [["right", "reach: entries x page size", "plain"]]},
         ]},
        {"part": 2, "title": "At 16 MB, the note overflows",
         "chips": ["`tlb.c`: one visit in each page", "16 MB: 29.2 to 30.1 ns", "Each visit pays a walk"],
         "show": NOTE, "set": R0,
         "code": {"title": "Output of tlb.c, lab box", "lines": TLB_OUT},
         "beats": [
             {"say": "The lab program `tlb.c` visits one cache line in each 4 KB page, in random order.",
              "voice": "The lab program T L B dot C visits one cache line in each four kilobyte page, in random order.",
              "mark": ["ga"], "line": [0]},
             {"say": "With 1 MB, a visit took 0.9 ns. All 256 translations fit on the note.",
              "voice": "With one megabyte, a visit took zero point nine nanoseconds. All two hundred fifty-six translations fit on the note.",
              "mark": ["note"], "line": [1], "notes": [["right", "1 MB: 0.9 ns", "mint"]]},
             {"say": "Make a guess: what does a visit cost at 16 MB, with 4,096 pages?",
              "voice": "Make a guess: what does a visit cost at sixteen megabytes, with four thousand ninety-six pages?",
              "mark": ["note"]},
             {"say": "In three runs, it took 29.2 to 30.1 ns. The note overflows, so each visit pays a walk.",
              "voice": "In three runs, it took about thirty nanoseconds. The note overflows, so each visit pays a walk.",
              "mark": ["la"], "line": [2, 3], "move": [[GA, "req", 0], [DA, "req", 600], [AR, "req", 1200]],
              "notes": [["right", "16 MB: 29.2-30.1 ns", "danger"]]},
             {"say": "At 1 GB, a visit took 106.8 to 113.0 ns. Now the data also misses the caches of the CPU.",
              "voice": "At one gigabyte, a visit took about one hundred ten nanoseconds. Now the data also misses the caches of the C P U.",
              "mark": ["rooms"], "line": [4]},
         ]},
        {"part": 2, "title": "One line for a full floor cuts the walks",
         "chips": ["2 MB huge pages, `madvise`", "16 MB: 7.0 to 7.1 ns", "At 1 GB, both stay slow"],
         "show": NOTE, "set": R0,
         "code": {"title": "tlb.c, and its output", "lines": cut("tlbc box3 " + RUN_ALL,
             "madvise(p, size, huge ? MADV_HUGEPAGE...",
             "...pages(4 KB)   4 KB pages   2 MB pages",
             "...4096      29.2 ns       7.0 ns",
             "...4096      30.1 ns       7.1 ns",
             "...262144     113.0 ns      78.9 ns",
             "[always] madvise never")},
         "beats": [
             {"say": "Now Mia writes one line for a full floor. In the code, that is a huge page of 2 MB.",
              "voice": "Now Mia writes one line for a full floor. In the code, that is a huge page of two megabytes.",
              "mark": ["note"], "line": [0], "notes": [["left", "one line, one floor", "sand"]]},
             {"say": "One entry at level 2 maps it, so one TLB entry covers 512 times as much memory.",
              "voice": "One entry at level two maps it. So one T L B entry covers five hundred twelve times as much memory.",
              "mark": ["note"]},
             {"say": "At 16 MB, the same visits took 7.0 to 7.1 ns with 2 MB pages. They need only 8 entries.",
              "voice": "With two megabyte pages, the same visits took about seven nanoseconds at sixteen megabytes. They need only eight entries.",
              "mark": ["note"], "line": [1, 2, 3], "notes": [["right", "2 MB: 7.0-7.1 ns", "mint"]]},
             {"say": "At 1 GB, both columns are slow, because the data misses the caches too. The times change with the load.",
              "voice": "At one gigabyte, both columns are slow, because the data misses the caches too. The times change with the load.",
              "mark": ["rooms"], "line": [4]},
             {"say": "Linux gives huge pages in two ways. Transparent huge pages need no request, and the lab box sets them to always.",
              "mark": ["desk"], "line": [5]},
             {"say": "An administrator can also set huge pages aside, with hugetlbfs. But what if a room is not ready yet?",
              "voice": "An administrator can also set huge pages aside, with huge T L B F S. But what if a room is not ready yet?",
              "mark": ["rooms"]},
         ]},
        # ================= part 4: the page fault
        {"part": 3, "title": "A booking of 1 GB readies no room",
         "chips": ["`mmap` of 1 GB", "RSS stays at 1 MB", "The table entries stay empty"],
         "show": MGR, "set": BOOKED,
         "code": {"title": "touch.c, and its output", "lines": cut("touch box4 " + RUN_ALL,
             "char *p = mmap(NULL, size, PROT_READ...",
             "reserved 1024 MB at 0xffff5a000000...",
             "...RSS 1 MB, page tables 44 KB",
             "touched (none): 3 page faults in 0 ms...")},
         "beats": [
             {"say": "Group B books 1 GB of rooms. In the code, the booking is `mmap`.",
              "voice": "Group B books one gigabyte of rooms. In the code, the booking is M map.",
              "mark": ["gb"], "line": [0], "notes": [["right", "booked: 1 GB", "plain"]]},
             {"say": "RSS, the resident set size, is the part of the memory of a process that is in RAM. After the booking, RSS stays at 1 MB.",
              "voice": "R S S, the resident set size, is the part of the memory of a process that is in RAM. After the booking, R S S stays at one megabyte.",
              "mark": ["rooms"], "line": [1, 2], "notes": [["right", "RSS stays at 1 MB", "mint"]]},
             {"say": "The kernel only noted one region: this range is valid and writable, and nothing backs it yet.",
              "mark": ["omar"], "line": [3]},
             {"say": "The booking is confirmed, and no room is ready. So what happens when a guest opens a door?",
              "mark": ["lb"]},
         ]},
        {"part": 3, "title": "The first open of a door calls the manager",
         "chips": ["Empty entry: a page fault", "The kernel zeros a frame", "No region: no frame to give"],
         "flat": {"svg": SEQ_FAULT},
         "beats": [
             {"say": "Here is the first write to a page, from top to bottom. The walk finds an empty entry.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "The CPU cannot finish the instruction. It raises a page fault: a jump into the kernel.",
              "voice": "The C P U cannot finish the instruction. It raises a page fault: a jump into the kernel.",
              "n": 4, "hi": ["m3"]},
             {"say": "Omar finds the address in a writable region. He takes a free frame and fills it with zeros.",
              "n": 5, "hi": ["m4"]},
             {"say": "He writes the frame number into the table and returns.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The CPU runs the same instruction again, and now it works. This is demand paging.",
              "voice": "The C P U runs the same instruction again, and now it works. This is demand paging.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 3, "title": "One write per page gives 262,147 faults",
         "chips": ["`touch.c 1024 4k`", "121 to 131 ms, RSS 1,025 MB", "About 0.5 us for each fault"],
         "show": MGR, "set": MADE,
         "code": {"title": "Output of touch.c, lab box", "lines": cut("box4 " + RUN_ALL,
             "touched (4k): 262147 page faults...",
             "...in 131 ms (0.50 us each)",
             "...in 121 ms (0.46 us each)",
             "...RSS 1025 MB, page tables 2092 KB",
             "touched (huge): 515 page faults in 24 ms...",
             "touched (huge): 515 page faults in 18 ms...")},
         "beats": [
             {"say": "Now one write to each 4 KB page of the gigabyte. Make a guess: how many faults?",
              "voice": "Now one write to each four kilobyte page of the gigabyte. Make a guess: how many faults?",
              "mark": ["gb"], "move": [[GB, "req", 0], [DB, "req", 700], [BR, "write", 1400]]},
             {"say": "The run gave 262,147 faults in 121 to 131 ms, and RSS grew to 1,025 MB.",
              "voice": "The run gave about two hundred sixty-two thousand faults, in about one hundred thirty milliseconds.",
              "mark": ["omar"], "line": [0, 1, 2, 3], "notes": [["right", "262,147 faults", "plain"]]},
             {"say": "That is 0.46 to 0.50 µs for each fault. Of the faults, 262,144 are the pages, and 3 come from `printf`.",
              "voice": "That is about half a microsecond for each fault. Each page gave one fault, and print F gave three more.",
              "mark": ["omar"], "line": [1, 2], "notes": [["left", "about 0.5 us each", "plain"]]},
             {"say": "With 2 MB pages, 515 faults did the same gigabyte in 18 to 24 ms.",
              "voice": "With two megabyte pages, five hundred fifteen faults did the same gigabyte in eighteen to twenty-four milliseconds.",
              "mark": ["rooms"], "line": [4, 5], "notes": [["right", "2 MB pages: 515 faults", "mint"]]},
             {"say": "The page tables grew by about 2 MB in both runs. A huge page does not shrink the tables.",
              "voice": "The page tables grew by about two megabytes in both runs. A huge page does not shrink the tables.",
              "mark": ["lb"], "line": [3]},
         ]},
        {"part": 3, "title": "Room 99 of a 40-room booking is a segfault",
         "chips": ["Minor fault: from RAM", "Major fault: waits for the disk", "No region: `SIGSEGV`"],
         "show": MGR, "set": dict(MADE, rooms={"rooms": ["A12", "", "B12", "A1", "B1", ""], "ready": [0, 2, 3, 4], "hot": 5}),
         "code": {"title": "time -v, and Paging.kt", "lines": cut("box4 lab " + RUN_ALL,
             "Major (requiring I/O) page faults: 0",
             "Minor (reclaiming a frame)...",
             "...page faults: 262216",
             "if (regions.none { va in it }) {",
             "  segfaults++",
             "  return Outcome.SEGFAULT",
             "}",
             "pageFaults++")},
         "beats": [
             {"say": "A fault that the kernel serves from RAM is a minor fault. A fault that waits for the disk is a major fault.",
              "mark": ["omar"]},
             {"say": "A page of a file that is not in memory gives a major fault. So does a page in swap.",
              "mark": ["omar"]},
             {"say": "With 4 KB pages, `/usr/bin/time -v` counted 262,216 minor faults. It counted 0 major faults.",
              "voice": "With four kilobyte pages, the time tool counted about two hundred sixty-two thousand minor faults. It counted zero major faults.",
              "mark": ["omar"], "line": [0, 1], "notes": [["left", "0 major faults", "mint"]]},
             {"say": "A guest of group B asks for room 99 of a booking of 40 rooms. No region holds that address.",
              "voice": "A guest of group B asks for room ninety-nine of a booking of forty rooms. No region holds that address.",
              "mark": ["gb"], "move": [[GB, "req", 0], [DB, "req", 700]], "line": [2]},
             {"say": "The kernel sends the thread `SIGSEGV`, a segmentation fault. In the lab, `Mmu.access` returns `SEGFAULT`.",
              "voice": "The kernel sends the thread a segmentation fault. In the lab, the access function of the M M U returns segfault.",
              "mark": ["rooms"], "line": [3, 4], "notes": [["right", "no region: a segfault", "danger"]]},
         ]},
        # ================= part 5: VSZ and RSS of a JVM
        {"part": 4, "title": "A JVM books 7.0 GB and uses 177 MB",
         "chips": ["`-Xmx4g`, then `ps -o vsz,rss`", "VSZ 7,304,260 kB, RSS 181,212 kB", "An alert on VSZ misleads"],
         "show": MGR, "set": R0,
         "code": {"title": "ps and smaps_rollup, lab box", "lines": cut("box5 " + RUN_ALL,
             "pid 35 holds 64 MB of arrays",
             "  PID    VSZ   RSS COMMAND",
             "   35 7304260 181212 java",
             "Rss:              181212 kB",
             "AnonHugePages:    137216 kB")},
         "beats": [
             {"say": "Next season, a big group comes: a JVM with a heap of up to 4 GB. It fills 64 MB with arrays and waits.",
              "voice": "Next season, a big group comes: a J V M with a heap of up to four gigabytes. It fills sixty-four megabytes with arrays and waits.",
              "mark": ["ga"], "line": [0]},
             {"say": "VSZ, the virtual size, is the sum of all regions of the process. It showed 7,304,260 kB, about 7.0 GB.",
              "voice": "V S Z, the virtual size, is the sum of all regions of the process. It showed about seven gigabytes.",
              "mark": ["la"], "line": [1, 2], "notes": [["left", "VSZ: about 7.0 GB", "plain"]]},
             {"say": "RSS showed 181,212 kB, about 177 MB. In the code, the booking is VSZ, and the rooms in use are RSS.",
              "voice": "R S S showed about one hundred seventy-seven megabytes. In the code, the booking is V S Z, and the rooms in use are R S S.",
              "mark": ["rooms"], "line": [2, 3], "notes": [["right", "RSS: about 177 MB", "mint"]]},
             {"say": "Of the RSS, 137,216 kB were in 2 MB pages. THP is always on in the box.",
              "voice": "Of the R S S, about one hundred thirty-four megabytes were in two megabyte pages. Transparent huge pages are always on in the box.",
              "mark": ["rooms"], "line": [4]},
             {"say": "A memory limit of a container counts pages in RAM, not reserved addresses. So a large VSZ is normal for a JVM.",
              "voice": "A memory limit of a container counts pages in RAM, not reserved addresses. So a large V S Z is normal for a J V M.",
              "mark": ["omar"], "notes": [["right", "a limit counts RSS", "sand"]]},
         ]},
        {"part": 4, "title": "Pre-touch readies each room of the heap at start",
         "chips": ["`-XX:+AlwaysPreTouch`, `-Xms1g -Xmx1g`", "About 175 MB against 1,089 MB", "A full heap in RAM at once"],
         "show": MGR, "set": R0,
         "code": {"title": "time -v of the JVM, lab box", "lines": cut("box5 " + RUN_ALL,
             "== -XX:-AlwaysPreTouch",
             "Maximum resident set size (kbytes): 178688",
             "Minor (reclaiming a frame) page faults: 5108",
             "== -XX:+AlwaysPreTouch",
             "...size (kbytes): 1115332",
             "Minor (reclaiming a frame) page faults: 7855")},
         "beats": [
             {"say": "The heap fills in by demand paging. The flag `AlwaysPreTouch` makes the JVM touch each heap page at start.",
              "voice": "The heap fills in by demand paging. The flag always pre-touch makes the J V M touch each heap page at start.",
              "mark": ["omar"], "line": [3]},
             {"say": "With 1 GB of fixed heap and no pre-touch, maximum RSS was about 175 MB.",
              "voice": "With one gigabyte of fixed heap and no pre-touch, maximum R S S was about one hundred seventy-five megabytes.",
              "mark": ["rooms"], "line": [0, 1, 2]},
             {"say": "With pre-touch, the maximum RSS was about 1,089 MB. Omar readies each room before `main` runs.",
              "voice": "With pre-touch, the maximum R S S was about one thousand eighty-nine megabytes. Omar readies each room before main runs.",
              "mark": ["rooms"], "set": {"rooms": {"rooms": ["A12", "A2", "B12", "A1", "B1", "A3"], "ready": [0, 1, 2, 3, 4, 5]}},
              "line": [3, 4], "notes": [["right", "pre-touch: about 1,089 MB", "plain"]]},
             {"say": "That run made only 7,855 to 7,857 minor faults. THP gave the heap 2 MB pages.",
              "voice": "That run made only about seven thousand nine hundred minor faults. Transparent huge pages gave the heap two megabyte pages.",
              "mark": ["omar"], "line": [5]},
         ]},
        {"part": 4, "title": "A limit that is too small fails at start",
         "chips": ["A container with a 300 MB limit", "`-Xms400m`: exit 0", "Pre-touch: exit 137, `oom_kill 1`"],
         "show": MGR, "set": R0,
         "code": {"title": "a 300 MB container, lab box", "lines": cut(RUN_ALL,
             "exit 0",
             "exit 137",
             "Killed                  java -Xms400m...",
             "oom_kill 1")},
         "beats": [
             {"say": "Pre-touch also proves that the memory is there. Take a container with a limit of 300 MB, and a heap of 400 MB.",
              "voice": "Pre-touch also proves that the memory is there. Take a container with a limit of three hundred megabytes, and a heap of four hundred megabytes.",
              "mark": ["ga"]},
             {"say": "Without pre-touch, it started and ended with exit code 0, because it touched little of its heap.",
              "voice": "Without pre-touch, it started and ended with exit code zero, because it touched little of its heap.",
              "mark": ["rooms"], "line": [0], "notes": [["left", "no pre-touch: exit 0", "danger"]]},
             {"say": "With pre-touch, the kernel killed it at start: exit code 137, and the memory events showed one kill.",
              "voice": "With pre-touch, the kernel killed it at start: exit code one hundred thirty-seven, and the memory events showed one kill.",
              "mark": ["omar"], "line": [1, 2, 3], "notes": [["right", "pre-touch: exit 137", "mint"]]},
             {"say": "A kill at start is easy to see. Without pre-touch, the same service can die hours later, when traffic grows the heap into the limit.",
              "mark": ["omar"]},
             {"say": "The price of pre-touch is a full heap in RSS from the first second.",
              "voice": "The price of pre-touch is a full heap in R S S from the first second.",
              "mark": ["rooms"], "notes": [["right", "full heap in RAM", "danger"]]},
         ]},
        # ================= all parts: how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "9 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box3 box4 box5 " + RUN_ALL,
             "cd labs",
             "docker compose -f env/labbox.yml run --rm box",
             "cat /proc/self/maps",
             "gcc -O2 -o /tmp/tlb os/c/l06/tlb.c",
             "/tmp/tlb",
             "gcc -O2 -o /tmp/touch os/c/l06/touch.c",
             "/tmp/touch 1024 4k",
             "touched (4k): 262147 page faults in 131 ms...",
             "ps -o pid,vsz,rss,comm -p $pid",
             "./gradlew :os:test --tests 'sfz.os.l06.*'",
             "9 tests completed, 9 failed",
             "labs/os/src/main/kotlin/sfz/os/l06/Paging.kt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box with Docker, and read the maps of `cat`.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box with Docker, and read the maps of cat.",
              "line": [0, 1, 2]},
             {"say": "Build and run `tlb.c`, and find the size where the 4 KB column jumps.",
              "voice": "Build and run T L B dot C, and find the size where the four kilobyte column jumps.",
              "line": [3, 4]},
             {"say": "Build `touch.c`, and count the faults for one gigabyte.",
              "voice": "Build touch dot C, and count the faults for one gigabyte.",
              "line": [5, 6, 7]},
             {"say": "Start the `Idle` demo with a big heap, and read its VSZ and RSS.",
              "voice": "Start the idle demo with a big heap, and read its V S Z and R S S.",
              "line": [8]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 9 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all nine tests failed at first.",
              "line": [9, 10]},
             {"say": "Write the split, the table, the TLB and the access in `Paging.kt`. Run the tests again, and all 9 pass.",
              "voice": "Write the split, the table, the T L B and the access in paging dot K T. Run the tests again, and all nine pass.",
              "line": [11, 9]},
         ]},
        {"part": 4, "title": "Next season, Mia watches the rooms in use",
         "chips": ["Alert on RSS, not VSZ", "`-Xms` equal to `-Xmx`, with pre-touch", "Climbing `maj_flt`: reads from disk"],
         "show": MGR, "set": R0,
         "code": {"title": "ps, on your servers", "lines": cut("worked",
             "ps -o pid,vsz,rss,min_flt,maj_flt,comm...",
             "#   PID    VSZ   RSS  MINFL  MAJFL COMMAND",
             "#    35 7304260 181212 6262      0 java")},
         "beats": [
             {"say": "Back at the desk, each group reaches its own room 12. No guest walks into the wrong room.",
              "voice": "Back at the desk, each group reaches its own room twelve. No guest walks into the wrong room.",
              "mark": ["rooms"], "move": [[GA, "req", 0], [DA, "req", 600], [AR, "req", 1200], [GB, "req", 300], [DB, "req", 900], [BR, "req", 1500]],
              "notes": [["left", "each group, its own rooms", "mint"]]},
             {"say": "In your code, look for the alert on memory. Does it watch VSZ, the booking, or RSS, the rooms in use?",
              "voice": "In your code, look for the alert on memory. Does it watch V S Z, the booking, or R S S, the rooms in use?",
              "mark": ["desk"], "line": [0, 1, 2], "notes": [["right", "alert on RSS", "sand"]]},
             {"say": "In a test, set the minimum heap equal to the maximum, with pre-touch. Then see if the container survives the start.",
              "mark": ["omar"]},
             {"say": "And watch major faults. A count that climbs during steady work means reads from disk.",
              "mark": ["omar"], "line": [2], "notes": [["right", "alert on major faults", "mint"]]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "paging", "booking", "during"}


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
    out = ROOT / "content/story/os-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
