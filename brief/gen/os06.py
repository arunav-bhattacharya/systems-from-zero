"""Lesson os-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os06.py

The running example: the payments program, which reserves memory and touches it, as touch.c (1 GB), tlb.c and the
JVM demo Idle.java do. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max;
Linux runs in the lab box, Linux 6.12 on this Mac) or from a source that the text names. The runs are listed in
brief/retrofit/os-06.md.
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


OSTEP = "https://pages.cs.wisc.edu/~remzi/OSTEP/"
THP = "https://docs.kernel.org/admin-guide/mm/transhuge.html"

# ------------------------------------------------------------------ part 1 (the video "page-fault" sits here)
S0 = """Each process gets its own addresses, and a page table maps each of its pages to a frame of RAM. Two processes can use the same address, and each reads its own data.

Run `cat /proc/self/maps` in the lab box, and `cat` lists the regions of addresses that it can use. First comes its code, at `aaaab3bc0000`. Then come the heap, the C library and, near `fffff4a47000`, the stack. These addresses are virtual. On each read and write, the hardware translates the address into a place in physical RAM.

A hotel does the same for tour groups. The letter of each group says rooms 1 to 40. The front desk keeps a list for each group with the real room of each number. Room 12 of two groups is two different rooms, and a guest cannot reach a room that is not on the list of the group.

Why not give each program real RAM addresses? Then two programs that use the same addresses cannot both run, and a bad pointer in one program writes over the memory of another. A base and a limit for each program fix that. But then each program needs one unbroken run of RAM, and free memory breaks into gaps.

So the hardware cuts both sides into pieces of one size. RAM is cut into frames, and virtual addresses into pages of the same size. In the lab box, `getconf PAGESIZE` prints 4096. On the Mac itself it prints 16384.

The page table of a process says which frame holds each of its pages. Any page can live in any frame, so a 1 GB heap needs no unbroken gigabyte. A process cannot touch the frames of another process, because those frames are not in its table.

Code that rounds to pages must ask the system for the page size. The two numbers above show why a fixed 4096 is wrong on some computers.

Next action: run the box, and find the `[heap]` line."""

def tables(b):
    def draw(s, x, y):
        s.card(x + 80, y + 4, 160, 40, "address 0x1234", "sky")
        s.line(x + 160, y + 48, x + 160, y + 74, "ln", True)
        s.card(x + 80, y + 78, 160, 40, "page table of " + ("B" if b else "A"), "lilac")
        s.line(x + 160, y + 122, x + 160, y + 148, "ln", True)
        s.card(x + 80, y + 152, 160, 40, "frame 9" if b else "frame 5", "acc" if b else "butter")
    return draw

L0 = ("Two versions of one address. Process A and process B both read address 0x1234. The page table of A sends it to "
      "frame 5. The page table of B sends it to frame 9.")
V0 = [("Process A", tables(False)), ("Process B", tables(True))]
FIG0 = figure(
    "The same address in two processes goes to two different frames",
    "One virtual address, read by two processes. A card is an address, a table or a frame of RAM.",
    compare(L0, 196, *V0), compare(L0, 196, *V0, wide=False),
    "Example frame numbers. The page table of each process holds only its own frames.")

TRY0 = box("in the lab box", """
getconf PAGESIZE
cat /proc/self/maps
""")

# ------------------------------------------------------------------ part 2
S1 = """Split an address into five fields: four 9-bit indices, one for each level of the page table, and a 12-bit offset inside the page.

Why 12 bits? A page has 4,096 bytes, and 2 to the power 12 is 4,096. So the last three hexadecimal digits of an address are the offset. The rest is the page number. `0xffff42401234` is byte `0x234` of page `0xffff42401`.

Why a tree and not one list? The kernel of the lab box uses 48-bit virtual addresses: its config has `CONFIG_ARM64_VA_BITS=48`. That is 256 TB, or 2 to the power 36 pages. One list with an 8-byte entry for each page needs 512 GB for each process. The lab box has 7,935 MB of RAM in total.

So the table is a tree with four levels (`CONFIG_PGTABLE_LEVELS=4`). The 36 bits of the page number split into four groups of 9 bits:

1. The first group picks one of 512 entries in the root table. That entry points to a level 1 table.
2. The second and third groups do the same at levels 1 and 2.
3. The fourth group picks the entry at level 3, which holds the frame number.
4. The offset picks the byte inside that frame.

512 entries of 8 bytes fill exactly one 4 KB page. A table exists only under addresses that the process uses, so a small program needs only a few tables. The `cat` of the box above had 44 KB of tables or less in the runs of the next parts.

At the hotel, the list is a binder with tabs. The first part of the room number picks a tab, the next part picks a page behind it, and the last part picks the line.

Four reads from memory before each read of the program is slow. The next part gives the shortcut.

Next action: split the address of the box by hand, then check it with the command."""

def addr_wide():
    s = Svg(700, 150, "The address 0xffff42401234 in five fields: level 0 index 511, level 1 index 509, level 2 index 18, "
                      "level 3 index 1, which gives the frame, and the offset 0x234, the byte inside the page.")
    s.text(350, 18, "0xffff42401234, 48 bits", "cap mute")
    fields = [("511", "lilac", "level 0", "9 bits"), ("509", "lilac", "level 1", "9 bits"),
              ("18", "lilac", "level 2", "9 bits"), ("1", "acc", "level 3", "9 bits: frame"),
              ("0x234", "butter", "offset", "12 bits")]
    x = 35
    for t, hue, a, b in fields:
        w = 110 if t != "0x234" else 130
        s.card(x, 32, w, 44, t, hue, "code")
        s.text(x + w / 2, 100, a, "lbl")
        s.text(x + w / 2, 120, b, "cap sm mute")
        x += w + 15
    return s.svg()


def addr_phone():
    s = Svg(340, 300, "The address 0xffff42401234 in five fields: four 9-bit indices 511, 509, 18 and 1, and the 12-bit "
                      "offset 0x234.")
    s.text(170, 16, "0xffff42401234", "cap mute")
    fields = [("511", "lilac", "level 0, 9 bits"), ("509", "lilac", "level 1, 9 bits"),
              ("18", "lilac", "level 2, 9 bits"), ("1", "acc", "level 3: the frame"),
              ("0x234", "butter", "offset, 12 bits")]
    for i, (t, hue, a) in enumerate(fields):
        y = 28 + i * 54
        s.card(56, y, 100, 42, t, hue, "code")
        s.text(172, y + 26, a, "lbl", "start")
    return s.svg()

FIG1 = figure(
    "Four 9-bit indices find the frame, and 12 bits find the byte",
    "The fields of one virtual address from the lab box, from the high bits to the low bits.",
    addr_wide(), addr_phone(),
    "48-bit addresses and 4 levels: the kernel config of the lab box. The level 3 entry holds the frame number.")

TRY1 = box("on your Mac", """
python3 -c "va=0xffff42401234; print([(va >> s) & 511 for s in (39, 30, 21, 12)], hex(va & 4095))"
""")

# ------------------------------------------------------------------ part 3
S2 = """The CPU keeps recent translations in the TLB, a small cache of page number to frame. When a loop touches more pages than the TLB holds, each access pays a walk, and 2 MB huge pages fix that.

TLB means translation lookaside buffer. A hit adds almost nothing. A miss walks the four tables, and each read of the walk waits for the read before it. At the hotel, the TLB is a note on the desk with the last few lookups, so a guest does not wait for the binder.

The reach of the TLB is its number of entries times the page size. A huge page of 2 MB is mapped by one entry at level 2, so one TLB entry covers 512 times as much memory.

`tlb.c` visits one 64-byte cache line in each 4 KB page of a buffer, in random order. It runs each size two times, with 4 KB pages and with 2 MB pages. Both runs touch the same cache lines, so only the number of translations changes. Three runs on the test Mac, in the lab box, gave these times for each visit:

- 1 MB, 256 pages: 0.9 ns with both page sizes. The translations fit in the TLB.
- 16 MB, 4,096 pages: 29.2 to 30.1 ns with 4 KB pages. With 2 MB pages, which need only 8 entries, 7.0 to 7.1 ns.
- 1 GB: 106.8 to 113.0 ns, and 71.3 to 78.9 ns. Now the data also misses the CPU caches, so both columns are slow.

The 64 MB row moved a lot between runs with 2 MB pages (14.8 to 35.1 ns). The times change with the load of the computer.

Linux gives huge pages in two ways. Transparent huge pages (THP) let the kernel use 2 MB pages for large regions without a request. The lab box has THP set to `always`. Reserved huge pages (hugetlbfs) are set aside by an administrator.

Next action: run the box, and find the size where the 4 KB column jumps."""

def fig2(wide):
    rows = [("1 MB, 4 KB pages", 0.9, "0.9 ns", "stone"), ("1 MB, 2 MB pages", 0.9, "0.9 ns", "mint"),
            ("16 MB, 4 KB pages", 29.4, "29.4 ns", "stone"), ("16 MB, 2 MB pages", 7.1, "7.1 ns", "mint"),
            ("1 GB, 4 KB pages", 111.2, "111.2 ns", "stone"), ("1 GB, 2 MB pages", 72.2, "72.2 ns", "mint")]
    return bars(rows, 120, "Bars of the time for one visit: 1 MB, 0.9 ns with both page sizes. 16 MB, 29.4 ns with 4 KB "
                "pages and 7.1 ns with 2 MB pages. 1 GB, 111.2 ns and 72.2 ns.", 2, wide=wide)

FIG2 = figure(
    "At 16 MB, 4 KB pages make each visit about 4 times as slow as 2 MB pages",
    "Time for one visit to a random page, in ns, in the lab box (the median of three runs).",
    fig2(True), fig2(False),
    "Three runs of `tlb.c` on the test Mac. At 1 GB, the data itself misses the CPU caches, so both page sizes are slow.")

TRY2 = box("in the lab box", """
gcc -O2 -o /tmp/tlb os/c/l06/tlb.c
/tmp/tlb
""", "labs/os/c/l06/tlb.c")

# ------------------------------------------------------------------ part 4
S3 = """`mmap` of 1 GB only writes down a region. The kernel gives each page a frame on the first touch, through a page fault.

After `mmap`, RSS does not move. RSS, the resident set size, is the part of the memory of a process that is in RAM. The kernel noted one region: this range is valid and writable, and nothing backs it yet. The page table entries stay empty. At the hotel, the booking is confirmed, and no room is ready.

The first write to a page goes like this:

1. The TLB misses, the walk finds an empty entry, and the CPU cannot finish the instruction. It raises a page fault: a jump into the kernel.
2. The kernel finds the address in a writable region.
3. It takes a free frame, fills it with zeros, and writes the frame number into the table.
4. The CPU runs the same instruction again, and now it works.

This is demand paging. On the test Mac, in the lab box, `touch.c` reserved 1 GB with RSS at 1 MB. One write to each 4 KB page then gave 262,147 faults in 121 to 131 ms, and RSS 1,025 MB. That is 0.46 to 0.50 µs for each fault. 262,144 of the faults are the pages, and 3 come from `printf`. With 2 MB pages, 515 faults did the same gigabyte in 18 to 24 ms.

A fault that the kernel serves from RAM is a minor fault. A fault that waits for the disk is a major fault. Examples are a page of a file that is not in memory, and a page in swap. `/usr/bin/time -v` counted 262,216 minor faults and 0 major faults for the 4 KB run.

An address in no region has nothing to fill in. The kernel sends the thread `SIGSEGV`, a segmentation fault. At the hotel, that is a guest who asks for room 99 of a booking of 40 rooms.

Next action: run the box, and compare the fault counts of `4k` and `huge`."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: the program writes to a new page. The CPU walks the page table and finds an empty "
        "entry, so it raises a page fault to the kernel. The kernel writes a zeroed frame into the table and returns. "
        "The CPU runs the write again, and it works.",
        [("Program", "sky"), ("CPU", "stone"), (("Page table", "Table"), "lilac"), ("Kernel", "mint")],
        [("call", 0, 1, ("write to new page", "write")), ("call", 1, 2, "walk"), ("reply", 2, 1, ("empty entry", "empty")),
         ("call*", 1, 3, "page fault"), ("note", 3, ("zeroed frame", "zero frame"), "butter"),
         ("call", 3, 2, ("write frame number", "set entry")), ("reply", 3, 1, "return"),
         ("note", 1, ("run the write again", "run again"), "stone"), ("reply", 1, 0, ("write done", "done"))], wide=wide)

FIG3 = figure(
    "The first write to a page stops in the kernel, which gives the page a frame",
    "One minor page fault, from the top to the bottom.",
    fig3(True), fig3(False),
    "In the lab box, each such fault took 0.46 to 0.50 µs, measured by `touch.c` over 262,147 faults.")

TRY3 = box("in the lab box", """
gcc -O2 -o /tmp/touch os/c/l06/touch.c
/tmp/touch 1024 none
/tmp/touch 1024 4k
/tmp/touch 1024 huge
/usr/bin/time -v /tmp/touch 1024 4k 2>&1 | grep -E "Major|Minor|Maximum resident"
""", "labs/os/c/l06/touch.c")

# ------------------------------------------------------------------ part 5
S4 = """Watch RSS, not VSZ. A JVM with `-Xmx4g` reserves gigabytes of addresses at start, and only the pages it touches use RAM.

VSZ, the virtual size, is the sum of all regions of the process. On the test Mac, in the lab box, `Idle` with `-Xmx4g` and 64 MB of arrays showed VSZ 7,304,260 kB and RSS 181,212 kB. That is about 7.0 GB reserved and 177 MB in RAM. Of the RSS, 137,216 kB were in 2 MB pages (`AnonHugePages`), because THP is `always`. At the hotel, VSZ is the rooms that are booked, and RSS is the rooms in use.

A memory limit of a container counts pages in RAM, not reserved addresses. So a large VSZ is normal for a JVM.

The heap fills in by demand paging. `-XX:+AlwaysPreTouch` makes the JVM touch each heap page at start. With `-Xms1g -Xmx1g`, in three runs:

- Without it: maximum RSS about 175 MB, 5,108 to 5,115 minor faults.
- With it: maximum RSS about 1,089 MB, 7,855 to 7,857 minor faults. The count is far below 262,144, because THP gave the heap 2 MB pages.

Pre-touch also proves that the memory is there. In a container with a 300 MB limit, `-Xms400m` started and ended with exit code 0, because it touched little of its heap. With `-XX:+AlwaysPreTouch`, the kernel killed it at start: exit code 137, and `memory.events` showed `oom_kill 1`. A kill at start is easy to see. Without pre-touch, the same service can die hours later, when traffic grows the heap into the limit. The price is a full heap in RSS from the first second.

Next action: run the box, and write VSZ and RSS in MB."""

def fig4(wide):
    rows = [("VSZ, -Xmx4g", 7133, "7,133 MB", "stone"), ("RSS, -Xmx4g", 177, "177 MB", "butter"),
            ("Max RSS, 1 GB heap", 175, "175 MB", "butter"), ("Max RSS, pre-touch", 1089, "1,089 MB", "butter")]
    return bars(rows, 7200, "Bars: VSZ of the JVM with -Xmx4g is 7,133 MB, and its RSS is 177 MB. With a 1 GB heap, "
                "maximum RSS is 175 MB, and with AlwaysPreTouch it is 1,089 MB.", 1, wide=wide)

FIG4 = figure(
    "The JVM reserves 7,133 MB and holds 177 MB in RAM",
    "Memory of the demo `Idle` in the lab box, in MB (1 MB = 1,024 kB).",
    fig4(True), fig4(False),
    "From `ps`, `/proc/<pid>/smaps_rollup` and `/usr/bin/time -v` on the test Mac. The pre-touch numbers are the same in three runs within 0.1%.")

TRY4 = box("in the lab box", """
javac -d /tmp/out os/src/demo/java/sfz/os/l06/demo/Idle.java
java -Xmx4g -cp /tmp/out sfz.os.l06.demo.Idle 20 & pid=$!
sleep 3
ps -o pid,vsz,rss,comm -p $pid
grep -E "^(Rss|AnonHugePages)" /proc/$pid/smaps_rollup
kill $pid
for flag in -XX:-AlwaysPreTouch -XX:+AlwaysPreTouch; do
  echo "== $flag"
  /usr/bin/time -v java -Xms1g -Xmx1g $flag -cp /tmp/out sfz.os.l06.demo.Idle 0 2>&1 | grep -E "Minor|Maximum resident"
done
""", f"{lab}/demo/java/sfz/os/l06/demo/Idle.java")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-06",
 "format": 2,
 "title": "Virtual memory: page tables, the TLB and page faults",
 "minutes": 60,
 "goal": "By the end, you can follow one address through the page table by hand and say when the TLB runs out. You can also tell reserved memory from used memory.",
 "before": [
  {"id": "os-01", "idea": "The kernel runs in a privileged mode, and a program enters it through a system call or a fault."},
  {"id": "os-03", "idea": "Each JVM platform thread reserves a stack of its own, 2 MB by default on Linux."},
  {"id": "os-05", "idea": "A futex word lives in the memory of the program, and the kernel acts only when a thread must wait."}
 ],
 "warmup": {
  "q": "A C program reserves 1 GB with `mmap`, and never touches it. RSS is the memory that the program has in RAM. How much does RSS grow?",
  "options": ["1 GB", "About 512 MB: the kernel fills half at once", "About nothing", "The call fails unless 1 GB of RAM is free"],
  "answer": 2,
  "why": "`mmap` only writes down a range of addresses. In the lab box on the test Mac, RSS stayed at 1 MB after `touch.c` reserved 1 GB. It grew to 1,025 MB only after a write to each page."
 },
 "sections": [
  {"h": "Every program gets its own addresses, and a page table maps them to RAM", "body": S0, "figure": FIG0,
   "refs": [{"title": "OSTEP chapter 18: Paging: Introduction", "url": OSTEP + "vm-paging.pdf", "kind": "read"}],
   "try": {"title": "Page size and the regions of a process", "minutes": 3,
    "steps": ["On your Mac, in a terminal, run `getconf PAGESIZE`.",
              "From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`.",
              "Run the box. `/proc/self/maps` lists the regions of the process that reads it, here `cat`.",
              "Find the code, the heap, the C library and the stack."],
    "code": TRY0,
    "expect": "On the Mac, `16384`. In the box (the addresses change in each run):\n\n```text\n4096\naaaab3bc0000-aaaab3bc7000 r-xp 00000000 00:48 1092722                    /usr/bin/cat\n...\naaaada0fd000-aaaada11e000 rw-p 00000000 00:00 0                          [heap]\n...\nffffacb00000-ffffacc9a000 r-xp 00000000 00:48 1093276                    /usr/lib/aarch64-linux-gnu/libc.so.6\n...\nfffff4a26000-fffff4a47000 rw-p 00000000 00:00 0                          [stack]\n```\n\nEach line is one region: start and end, the permissions, and the file, if any. `r-xp` is code to read and run, and `rw-p` is private data. This heap is `0x21000` bytes: 33 pages."}},
  {"h": "One address, four tables: how the hardware walks the page table", "body": S1, "figure": FIG1,
   "refs": [{"title": "OSTEP chapter 20: Paging: Smaller Tables", "url": OSTEP + "vm-smalltables.pdf", "kind": "read"},
            {"title": "Memory Layout on AArch64 Linux (kernel documentation)", "url": "https://docs.kernel.org/arch/arm64/memory.html", "kind": "docs"}],
   "try": {"title": "Split one address by hand", "minutes": 3,
    "steps": ["Write `0xffff42401234` in binary groups: 9, 9, 9, 9 and 12 bits, from the high bits after the top 16.",
              "Write the four indices and the offset.",
              "Check your answer with the command of the box."],
    "code": TRY1,
    "expect": "```text\n[511, 509, 18, 1] 0x234\n```\n\nThe root entry is 511, then 509 and 18, and the level 3 entry 1 holds the frame. The byte is `0x234` inside that frame."}},
  {"h": "The TLB remembers recent translations, and its reach decides what is cheap to touch", "body": S2, "figure": FIG2,
   "refs": [{"title": "OSTEP chapter 19: Paging: Faster Translations (TLBs)", "url": OSTEP + "vm-tlbs.pdf", "kind": "read"},
            {"title": "Transparent Hugepage Support (kernel documentation)", "url": THP, "kind": "docs"}],
   "try": {"title": "Measure what a TLB miss costs", "minutes": 3,
    "steps": ["Read the header of `os/c/l06/tlb.c`. It asks for each page size with `madvise`.",
              "Write the size where you expect the 4 KB column to jump.",
              "Run the box in the lab box."],
    "code": TRY2,
    "expect": "One run on the test Mac:\n\n```text\nbuffer    pages(4 KB)   4 KB pages   2 MB pages\n    1 MB         256       0.9 ns       0.9 ns\n   16 MB        4096      29.4 ns       7.1 ns\n   64 MB       16384      31.0 ns      23.1 ns\n  256 MB       65536      64.7 ns      47.6 ns\n 1024 MB      262144     113.0 ns      78.9 ns\n```\n\nThe 4 KB column jumps between 1 MB and 16 MB. Your times change with your computer and its load."}},
  {"h": "A page fault: the kernel fills in the table on first touch", "body": S3, "figure": FIG3,
   "refs": [{"title": "OSTEP chapter 21: Beyond Physical Memory: Mechanisms", "url": OSTEP + "vm-beyondphys.pdf", "kind": "read"}],
   "try": {"title": "Count the faults for 1 GB", "minutes": 4,
    "steps": ["Read the header of `os/c/l06/touch.c`. The modes are `none`, `4k` (one write in each page) and `huge`.",
              "Write your guess of the faults and RSS of each run.",
              "Run the box. The last line counts the faults from outside the program."],
    "code": TRY3,
    "expect": "One run on the test Mac:\n\n```text\nreserved 1024 MB at 0xffff5a000000, page size 4096 bytes, RSS 1 MB, page tables 44 KB\ntouched (none): 3 page faults in 0 ms, RSS 1 MB, page tables 44 KB\nreserved 1024 MB at 0xffff55e00000, page size 4096 bytes, RSS 1 MB, page tables 40 KB\ntouched (4k): 262147 page faults in 131 ms (0.50 us each), RSS 1025 MB, page tables 2092 KB\nreserved 1024 MB at 0xffff5cc00000, page size 4096 bytes, RSS 1 MB, page tables 40 KB\ntouched (huge): 515 page faults in 24 ms, RSS 1025 MB, page tables 2092 KB\n\tMaximum resident set size (kbytes): 1049960\n\tMajor (requiring I/O) page faults: 0\n\tMinor (reclaiming a frame) page faults: 262216\n```\n\nThe page tables grow by about 2 MB: 512 level 3 tables of 4 KB for 1 GB. The addresses and times change in each run."}},
  {"h": "The JVM reserves gigabytes and touches megabytes", "body": S4, "figure": FIG4,
   "refs": [{"title": "Transparent Hugepage Support (kernel documentation)", "url": THP, "kind": "docs"}],
   "try": {"title": "VSZ, RSS and AlwaysPreTouch in a JVM", "minutes": 4,
    "steps": ["Read `Idle.java`: it fills 64 MB with arrays and then waits.",
              "Write your guess of VSZ and RSS with `-Xmx4g`.",
              "Run the box. Compare maximum RSS without and with `-XX:+AlwaysPreTouch`."],
    "code": TRY4,
    "expect": "One run on the test Mac:\n\n```text\npid 35 holds 64 MB of arrays\n  PID    VSZ   RSS COMMAND\n   35 7304260 181212 java\nRss:              181212 kB\nAnonHugePages:    137216 kB\n== -XX:-AlwaysPreTouch\n\tMaximum resident set size (kbytes): 178688\n\tMinor (reclaiming a frame) page faults: 5108\n== -XX:+AlwaysPreTouch\n\tMaximum resident set size (kbytes): 1115332\n\tMinor (reclaiming a frame) page faults: 7855\n```\n\nWith pre-touch, the JVM holds the full 1 GB heap before `main` runs."}}
 ],
 "analogy": "A hotel takes tour groups. The letter of each group says rooms 1 to 40. The front desk keeps a list for each group with the real room of each number. The list is the page table, and a room is a frame. A note on the desk with the last few lookups is the TLB.\n\nA booking is confirmed before any room is ready. A room is made up when a guest first opens its door: that is demand paging. The picture breaks at speed: a desk looks up a room one time, and the CPU translates on each read and write.",
 "in_your_world": "You meet this when a JVM service shows a large VSZ on a dashboard. VSZ is reserved addresses, so alert on RSS and on the working set of the container. A service in a container with a memory limit can start and then die hours later, when its heap grows into the limit. `-XX:+AlwaysPreTouch` with `-Xms` equal to `-Xmx` moves that failure to start. Major faults that climb during steady work mean reads from disk: alert on `maj_flt`, not on `min_flt`.",
 "mistake": "The usual mistake is to read VSZ as memory use and to size a container from it. The opposite mistake is to trust a JVM because it started in its limit. A start proves only that the touched pages fit. Set `-Xms` equal to `-Xmx` with `-XX:+AlwaysPreTouch` in a test, and see if the container survives the start.",
 "compare": {
  "title": "Touching 1 GB with 4 KB pages and with 2 MB pages",
  "a": {"label": "4 KB pages (MADV_NOHUGEPAGE)", "lang": "text", "title": "touch.c 1024 4k",
        "src": "reserved 1024 MB at 0xffff55e00000, page size 4096 bytes, RSS 1 MB, page tables 40 KB\ntouched (4k): 262147 page faults in 131 ms (0.50 us each), RSS 1025 MB, page tables 2092 KB"},
  "b": {"label": "2 MB pages (MADV_HUGEPAGE)", "lang": "text", "title": "touch.c 1024 huge",
        "src": "reserved 1024 MB at 0xffff5cc00000, page size 4096 bytes, RSS 1 MB, page tables 40 KB\ntouched (huge): 515 page faults in 24 ms, RSS 1025 MB, page tables 2092 KB"},
  "note": "The same gigabyte of RAM. Huge pages need 515 faults in place of 262,147. In three runs, the time fell from 121 to 131 ms to 18 to 24 ms. The time did not fall by the same factor, because both runs fill 1 GB with zeros. The page tables did not shrink. `getconf PAGESIZE` still prints 4096: a huge page is an extra size for some regions."
 },
 "worked": {
  "title": "Read the memory of a JVM from outside the JVM",
  "steps": [
   {"say": "Start with the two totals. VSZ is reserved addresses, and RSS is pages in RAM. `MINFL` and `MAJFL` count the minor and major faults.", "lang": "bash",
    "code": "ps -o pid,vsz,rss,min_flt,maj_flt,comm -p $pid\n#   PID    VSZ   RSS  MINFL  MAJFL COMMAND\n#    35 7304260 181212 6262      0 java"},
   {"say": "Split RSS into anonymous memory (heap, stacks) and file pages (the code of the JDK). `VmPTE` is the size of the page tables.", "lang": "bash",
    "code": "grep -E '^(VmSize|VmRSS|RssAnon|RssFile|VmPTE)' /proc/$pid/status\n# VmSize:\t 7304260 kB\n# VmRSS:\t  181212 kB\n# RssAnon:\t  159208 kB\n# RssFile:\t   22004 kB\n# VmPTE:\t     696 kB"},
   {"say": "Check the huge pages. With THP at `always`, the heap gets 2 MB pages with no flag.", "lang": "bash",
    "code": "cat /sys/kernel/mm/transparent_hugepage/enabled\n# [always] madvise never\ngrep AnonHugePages /proc/$pid/smaps_rollup\n# AnonHugePages:    137216 kB"},
   {"say": "Read the faults. `MINFL` grows while the heap grows. `MAJFL` above 0 and climbing during steady work means pages from disk, and that number is worth an alert.", "lang": "bash",
    "code": "watch -n 5 ps -o min_flt,maj_flt,rss -p $pid"}
  ]
 },
 "lab": {
  "title": "Build a page-table walker with a TLB",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/os/l06/Paging.kt", f"{lab}/test/resources/sfz/os/l06/touch-1g.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 failed. `touch-1g.txt` is a real run of `touch.c` that the tests replay.",
   "Write `Paging.split`: shift and mask four times for the indices, and one time for the offset.",
   "Write `PageTable.lookup` and `map`. `map` makes a `Table` at each empty entry, and counts it in `tables`.",
   "Write `Tlb`: a cache of `capacity` translations that drops the least recently used entry when it is full.",
   "Write `Mmu.access`: the TLB first, then the walk, then a fault or a segfault. Run the tests again: all 9 pass."
  ],
  "hints": [
   "The index at level `l` (0 is the root) is `((va ushr (12 + 9 * (3 - l))) and 511).toInt()`. The offset is `(va and 4095).toInt()`.",
   "`object : LinkedHashMap<Long, Long>(16, 0.75f, true) { override fun removeEldestEntry(eldest: MutableMap.MutableEntry<Long, Long>) = size > capacity }` is a full LRU cache.",
   "In `access`, count a fault or a segfault as a TLB miss too, and add `Paging.LEVELS` to `walkReads` on each miss."
  ],
  "done_when": "All 9 tests in `PagingTest` pass with `./gradlew :os:test --tests 'sfz.os.l06.*'`."
 },
 "drill": {
  "title": "Walk an address and count the tables",
  "minutes": 4,
  "prompt": "Close the lesson. Write the four indices and the offset of `0x0000aaaab3bc7010`. Then write how many level 3 tables 1 GB of 4 KB pages needs, and their size.",
  "answer": {"lang": "text",
             "src": "0x0000aaaab3bc7010\nlevel 0: (va >> 39) & 511 = 341\nlevel 1: (va >> 30) & 511 = 170\nlevel 2: (va >> 21) & 511 = 413\nlevel 3: (va >> 12) & 511 = 455\noffset:  va & 4095      = 0x010\n\n1 GB / 4 KB = 262,144 pages\n262,144 / 512 entries = 512 level 3 tables\n512 x 4 KB = 2 MB of tables (touch.c: 40 KB -> 2,092 KB)"}
 },
 "recap": [
  "Each process has its own virtual addresses, and its page table maps each page to a frame of RAM.",
  "An address splits into four 9-bit indices, one for each level of the table, and a 12-bit offset.",
  "The TLB caches recent translations, and a buffer with more pages than its reach pays a walk on each access, which 2 MB pages reduce.",
  "`mmap` only writes down a region, and the kernel gives each page a frame in a page fault on the first touch.",
  "A JVM reserves gigabytes of addresses (VSZ) and holds only the pages that it touched (RSS)."
 ],
 "quiz": [
  {"q": "Each JVM platform thread reserves a 2 MB stack. A JVM starts 500 threads. VSZ grows by about 1 GB, and RSS by a few tens of MB. Why?",
   "options": ["The kernel compresses the stacks of idle threads", "The JVM shares one stack among waiting threads",
               "Each stack is a region, and only touched pages have frames", "`ps` counts stacks in VSZ by mistake"],
   "answer": 2, "from": "os-03",
   "why": "A thread stack is a region like the 1 GB `mmap` of this lesson, and its pages get RAM on the first touch. A thread that goes a few calls deep touches a few pages, so RSS counts only those. There is nothing to compress: the untouched pages never had RAM."},
  {"q": "A service checks each payment against a 64 MB table, at a random place each time. The TLB holds 2,048 translations. With 4 KB pages, what share of the lookups miss the TLB?",
   "options": ["Most: 64 MB is 16,384 pages, eight times the TLB", "Almost none: 2,048 entries are enough for one table",
               "About half of them", "None after the first pass over the table"],
   "answer": 0,
   "why": "The TLB holds 2,048 of 16,384 pages, so a random lookup finds its page about one time in eight. With 2 MB pages, the table is 32 pages, and nearly each lookup hits. A TLB drops old entries to make room, like any cache."},
  {"q": "`/usr/bin/time -v` reports 300,000 minor page faults and 0 major ones for a nightly job. What does that tell you?",
   "options": ["The job swapped heavily", "The job touched about 1.2 GB of new memory, with nothing from disk",
               "The job crashed 300,000 times", "The job read 300,000 pages of files from disk"],
   "answer": 1,
   "why": "A minor fault is a first touch that the kernel served from RAM. 300,000 times 4 KB is about 1.2 GB. Swap and file reads from disk count as major faults, and there were none."},
  {"q": "A JVM runs with `-Xms4g -Xmx4g` in a container with a 3 GB limit, without `AlwaysPreTouch`. What happens?",
   "options": ["It refuses to start, because -Xms is over the limit", "Nothing: the heap is virtual, so the limit does not count it",
               "The kernel kills it at once, while it reserves the heap", "It runs, and the kernel kills it when touched pages pass 3 GB"],
   "answer": 3,
   "why": "The reserve only makes a region, and the limit counts pages in RAM. As the heap fills, its pages fault in, until the container reaches 3 GB and the kernel kills the process. In the lab box, a 400 MB heap in a 300 MB container ran with exit code 0. With `AlwaysPreTouch`, it died at start with exit code 137."},
  {"q": "Touching 1 GB of 4 KB pages made the page tables grow by about 2 MB. Where do the 2 MB come from?",
   "options": ["Each 4 KB page needs its own 4 KB table", "The kernel saves the TLB to RAM",
               "512 level 3 tables of 4 KB, one for each 2 MB", "One flat array for the whole 1 GB region"],
   "answer": 2,
   "why": "A level 3 table holds 512 entries of 8 bytes and maps 2 MB, so 1 GB needs 512 of them. `touch.c` went from 40 KB to 2,092 KB of tables. A table for each page costs 1 GB, and a flat array for all 48 bits costs 512 GB."}
 ],
 "terms": [
  {"term": "Virtual address", "plain": "An address as a program sees it, private to its process. The hardware translates it into a place in RAM."},
  {"term": "Page and frame", "plain": "A piece of virtual memory of fixed size (4 KB in the lab box), and the piece of RAM that it maps to."},
  {"term": "Page table", "plain": "The tree of tables of a process that maps its pages to frames. The hardware walks it, and the kernel fills it in."},
  {"term": "TLB", "plain": "Translation lookaside buffer: the small cache of recent translations in the CPU."},
  {"term": "Page fault", "plain": "The jump into the kernel that the CPU makes when a translation is missing or not allowed."},
  {"term": "Demand paging", "plain": "A page gets RAM when the program first touches it, not when the program reserves it."},
  {"term": "RSS and VSZ", "plain": "Resident set size (the pages of a process in RAM) and virtual size (all its reserved addresses)."},
  {"term": "Huge page", "plain": "A 2 MB page that one level 2 entry maps, so one TLB entry covers 512 times as much memory."}
 ],
 "explain_back": {
  "prompt": "A teammate sees VSZ 7 GB for a JVM with `-Xmx4g` in a 2 GB container, and wants to raise the limit to 8 GB. Explain what VSZ and RSS count, and what you check first.",
  "answer": "VSZ counts reserved addresses: the 4 GB heap region, thread stacks and other regions. Nothing of it uses RAM until the JVM touches a page, which a page fault then backs with a frame. The limit counts RSS, the pages in RAM. I check RSS and the heap size that the service needs at peak, and I test with `-Xms` equal to `-Xmx` and `AlwaysPreTouch` to see if the heap fits."
 },
 "deeper": {
  "minutes": 10,
  "body": "Page tables cost memory too. `VmPTE` in `/proc/<pid>/status` is their size: 696 kB for the idle JVM of part 5. `touch.c` went from 40 KB to 2,092 KB for 1 GB. That is about 2 MB of tables for each GB of 4 KB pages.\n\nRead the kernel documentation on transparent huge pages. It explains the settings `always`, `madvise` and `never`, and `khugepaged`, which merges small pages later."
 },
 "sources": [
  {"title": "OSTEP chapter 18: Paging: Introduction", "url": OSTEP + "vm-paging.pdf"},
  {"title": "OSTEP chapter 19: Paging: Faster Translations (TLBs)", "url": OSTEP + "vm-tlbs.pdf"},
  {"title": "OSTEP chapter 20: Paging: Smaller Tables", "url": OSTEP + "vm-smalltables.pdf"},
  {"title": "Transparent Hugepage Support (kernel documentation)", "url": THP}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os06_stage.py)
from os06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
