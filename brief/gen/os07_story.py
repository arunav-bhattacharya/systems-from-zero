#!/usr/bin/env python3
"""The story video of os-07, "Copy-on-write, mmap and the OOM killer": writes content/story/os-07.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os07_stage.py): the same cafe kitchen, the
same cooks, the same binder, shelf, copier and paper gauge, and it plays alone.

The plan:
- The place: the kitchen of your cafe at the morning shift. Nina cooks from one recipe binder of 512 MB. The shelf holds printed cookbooks (files), the copier copies one page, and the paper gauge shows the paper of the shift.
- The people: Nina (the parent process), Leo (the new cook, the child of a fork) and Omar, the manager (the kernel).
- The stake: Leo needs his own binder now, and a full copy takes 24 to 28 ms. Later the paper of the shift runs out, and Omar sends a cook home with no warning: exit code 137, no stack trace.
- Steps 1 to 7 (part 1): the kitchen and the stake; a full copy (memcpy 24 to 28 ms) against a child that runs 1.1 to 1.2 ms after fork; fork copies the page table and marks each entry read-only (the sticker); the first write faults and copies one page; a sequence diagram of one write fault; PSS (Shared 512, Pss 256, then Shared 384, Private 128, Pss 320; 1 GB of RSS against 640 MB); the cost (131,072 faults in 107 to 131 ms) and Redis.
- Steps 8 and 9 (part 2): the printed cookbook is the page cache: mmap of a 256 MB file, RssFile 22 MB to 278 MB; MAP_SHARED writes S into the file, MAP_PRIVATE writes P into a copy; clean file pages can go, anonymous pages only to swap.
- Steps 10 to 12 (part 3): Omar promises paper that he does not have (mmap of 100 GB on 7,935 MB); /proc/meminfo keeps the books (Committed_AS 1,104 MB to 103,504 MB, CommitLimit 4,991 MB); the three modes, mode 2 moves the failure, and a broken promise comes due inside a page fault.
- Steps 13 to 15 (part 4): a shift with 256 MB of paper (memory.max): 4 GB reserved, 192 MB touched, Killed, 137, oom_kill 1; a sequence diagram of the fault over the limit; the badness score and oom_score_adj, by size and not by guilt.
- Steps 16 and 17 (part 5): Hog with its own 121 MB heap: OutOfMemoryError, exit code 1; Hog with -Xmx1g (989 MB): killed after 224 MB, exit code 137, oom_kill 2.
- Steps 18 and 19 (all parts): how to do it on your computer; the return.
- The first fix that fails: Omar promises paper to each cook and buys it only when a cook writes. The promise is cheap until the paper runs out inside a plain write, where no call can return an error. Mode 2 refuses early, and fails with free RAM still there.
- The turn: the paper of each shift is a cgroup limit, and Omar sends home the cook with the most pages (SIGKILL). A Java heap well under the limit fails first, with an error that the code sees.
- The real thing: cow.c and its smaps_rollup output, fork and write of the lab Kernel, MapFile, promise.c and /proc/meminfo, memory.events, oomVictim, Hog with two heap limits, in code panels, two sequence diagrams and a terminal step.
- The cost or the limit: a copy-on-write fault costs about 1 us for each page, and a child that rewrites each page pays 4 to 5 times one memcpy; overcommit moves the failure into a page fault; the OOM killer picks by size; -Xmx over the limit hands the last word to the kernel.
- The return: the next shift, the kitchen is calm. In your code, look for a container that exits with 137 and no stack trace: read memory.events before you raise -Xmx, and add up memory with PSS.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os07_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUNS = [Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-05"),
        Path("/private/tmp/claude-501/s/683815132202/scratchpad/sv-os05/run")]
LESSON = json.loads((ROOT / "content/lessons/os-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "cow": (LAB / "c/l07/cow.c").read_text(),
    "promise": (LAB / "c/l07/promise.c").read_text(),
    "hog": (LAB / "src/demo/java/sfz/os/l07/demo/Hog.java").read_text(),
    "map": (LAB / "src/demo/java/sfz/os/l07/demo/MapFile.java").read_text(),
    "lab": (LAB / "src/solution/kotlin/sfz/os/l07/CopyOnWrite.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "cmp": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in RUNS:   # the raw measured output, when this computer still has it
    if d.exists():
        for f in list(d.glob("m07*.out")) + list(d.glob("*07.txt")):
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


NB, LB, LC, OL, ON = "nb", "lb", "lc", "ol", "on"
KITCHEN = ["binder", "nina", "leo", "copier", "gauge", "omar"]
ALL = ["binder", "shelf", "sticker", "nina", "leo", "copier", "gauge", "omar"]
NO_OMAR = {OL: "hide", ON: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# the name tags of Nina and Leo sat on the shift paper and the copier: move the mirror pair two cells out
things["gauge"]["at"] = [3, -12]
things["copier"]["at"] = [12, -3]
slots = json.loads(json.dumps(STAGE["slots"]))
slots["top"] = {"wide": [0, -154], "phone": [0, -196]}

SEQ_FAULT = seq(["Leo", "Page table", "Omar", "RAM"], [
    {"from": "Leo", "to": "Page table", "label": "write page 7"},
    {"from": "Page table", "to": "Omar", "label": "page fault: read-only"},
    {"from": "Omar", "to": "RAM", "label": "new frame, copy 4 KB"},
    {"from": "Omar", "to": "Page table", "label": "entry: the copy, writable"},
    {"from": "Omar", "to": "Leo", "label": "run the write again", "kind": "reply"},
    {"from": "Leo", "to": "Page table", "label": "next write: no fault"},
], label="A copy-on-write fault: the kernel copies one page, points the entry of the writer at it, and runs the write again")

SEQ_OOM = seq(["Shell", "Leo", "Omar", "Cgroup"], [
    {"from": "Leo", "to": "Omar", "label": "write: page fault"},
    {"from": "Omar", "to": "Cgroup", "label": "charge one page"},
    {"from": "Cgroup", "to": "Omar", "label": "over memory.max", "kind": "reply"},
    {"from": "Omar", "to": "Omar", "label": "reclaim: fails"},
    {"from": "Omar", "to": "Leo", "label": "SIGKILL"},
    {"from": "Leo", "to": "Shell", "label": "Killed, exit code 137", "kind": "reply"},
], label="A page fault over the limit of the cgroup: reclaim fails, and the kernel sends SIGKILL")

STORY = {
    "slug": "os-07", "lesson": "os-07", "section": 0,
    "title": "One binder, two cooks, one manager: copy-on-write and the OOM killer",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: copy-on-write
        {"part": 0, "title": "Leo needs his own copy of the binder now",
         "chips": ["`fork` of a 512 MB process", "Nina: parent, Leo: child", "A full copy is slow"],
         "show": KITCHEN, "links": NO_OMAR, "set": {"gauge": {"value": 0.3}, "copier": {"sheets": 0}},
         "beats": [
             {"say": "It is the morning shift in the kitchen of your cafe. Nina cooks from one big recipe binder.",
              "mark": ["binder"], "move": [[NB, "req", 0, "back"]], "notes": [["left", "one binder: 512 MB", "sand"]]},
             {"say": "Leo, a new cook, starts now, and he needs his own copy of the binder.",
              "mark": ["leo"]},
             {"say": "Omar, the manager, decides who gets which page and how much paper the shift uses.",
              "mark": ["omar"], "notes": [["right", "Omar: the manager", "sand"]]},
             {"say": "In the code, Nina is a process with 512 MB of memory. Leo is her child after a `fork`, and Omar is the kernel.",
              "voice": "In the code, Nina is a process with five hundred twelve megabytes of memory. Leo is her child after a fork, and Omar is the kernel.",
              "mark": ["nina", "leo"], "notes": [["top", "Leo: a forked child", "sand"]]},
             {"say": "Later the paper runs out, and Omar sends a cook home with no warning. But first, the copy.",
              "mark": ["gauge"]},
         ]},
        {"part": 0, "title": "Copy: 24 ms. Leo starts after 1.1 ms",
         "chips": ["`memcpy` of 512 MB: 24 to 28 ms", "Child runs 1.1 to 1.2 ms after `fork`", "Nothing is copied at the fork"],
         "show": KITCHEN, "links": NO_OMAR, "set": {"copier": {"sheets": 0}},
         "code": {"title": "cow.c, and its output", "lines": cut("cow " + RUN_ALL,
             "memcpy(copy, p, size);",
             "pid_t pid = fork();",
             "copying 512 MB with memcpy: 24 ms",
             "copying 512 MB with memcpy: 28 ms",
             "fork returned in the child after 1.1 ms",
             "fork returned in the child after 1.2 ms")},
         "beats": [
             {"say": "The lab program `cow.c` fills 512 MB and copies it one time with `memcpy`. Make a guess: how long?",
              "voice": "The lab program cow dot C fills five hundred twelve megabytes and copies it one time with mem copy. Make a guess: how long?",
              "mark": ["copier"], "line": [0], "move": [[LC, "heavy", 0]]},
             {"say": "In six runs in the lab box, the copy took 24 to 28 ms.",
              "voice": "In six runs in the lab box, the copy took twenty-four to twenty-eight milliseconds.",
              "mark": ["copier"], "line": [2, 3], "notes": [["right", "memcpy: 24 to 28 ms", "plain"]]},
             {"say": "Then the program forks. The child runs 1.1 to 1.2 ms after the `fork`, far faster than a copy.",
              "voice": "Then the program forks. The child runs one point one to one point two milliseconds after the fork, far faster than a copy.",
              "mark": ["leo"], "line": [1, 4, 5], "move": [[LB, "req", 0, "back"]],
              "notes": [["right", "child after 1.1 ms", "mint"]]},
             {"say": "So the fork did not copy the binder. What did Omar do?",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "Omar shares the binder and adds a sticker",
         "chips": ["`fork` copies the page table", "Each entry becomes read-only", "Reads work as before"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 0}},
         "code": {"title": "CopyOnWrite.kt, fun fork", "lines": cut("lab",
             "val child = spawn(name)",
             "for ((vpn, pte) in parent.pages) {",
             "  pte.writable = false",
             "  child.pages[vpn] = Pte(pte.frame,...",
             "  ram.share(pte.frame)",
             "}")},
         "beats": [
             {"say": "Omar gives Leo his own list of pages, and each line points at the page of Nina. Both cooks share one binder.",
              "mark": ["binder"], "line": [0, 1, 3], "move": [[NB, "req", 0, "back"], [LB, "req", 300, "back"]]},
             {"say": "In the code, that list is the page table of the child. The kernel copies the table, not the memory.",
              "mark": ["leo"], "line": [1, 3], "notes": [["top", "copy the table only", "mint"]]},
             {"say": "Then Omar puts a sticker on each page: ask before you write. That holds for Nina and for Leo.",
              "mark": ["sticker"], "line": [2, 3], "notes": [["left", "sticker: read-only entry", "sand"]]},
             {"say": "In the code, the sticker is a read-only entry. Reads work as before, and nobody asks for anything.",
              "mark": ["sticker"], "move": [[NB, "req", 0, "back"], [LB, "req", 300, "back"]]},
             {"say": "The kernel counts the entries of each frame. Here, `ram.share` adds one entry, and no new memory.",
              "voice": "The kernel counts the entries of each frame. Here, ram dot share adds one entry, and no new memory.",
              "mark": ["binder"], "line": [4]},
         ]},
        {"part": 0, "title": "The first write copies one page, and only one",
         "chips": ["A write to a read-only entry faults", "`COPY` once, then `NONE`", "Last sharer: `REUSE`, no copy"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 0}},
         "code": {"title": "CopyOnWrite.kt, fun write", "lines": cut("lab",
             "if (pte.writable) return Fault.NONE",
             "if (ram.refCount(pte.frame) == 1) {",
             "  pte.writable = true",
             "  return Fault.REUSE",
             "}",
             "val fresh = frameFor(p) ?:...",
             "pte.frame = fresh",
             "return Fault.COPY")},
         "beats": [
             {"say": "Now Leo wants to change one recipe. The page has a sticker, so the CPU raises a page fault.",
              "voice": "Now Leo wants to change one recipe. The page has a sticker, so the C P U raises a page fault.",
              "mark": ["leo"], "move": [[LB, "write", 0]], "notes": [["right", "write: page fault", "danger"]]},
             {"say": "Omar copies that one page into a new frame, and points the entry of Leo at the copy.",
              "mark": ["copier"], "line": [5, 6, 7], "set": {"copier": {"sheets": 1}}, "move": [[LC, "heavy", 0]],
              "notes": [["right", "one 4 KB page copied", "plain"]]},
             {"say": "Then he runs the write again, on the copy. That is copy-on-write.",
              "mark": ["copier"], "set": {"copier": {"sheets": 1}}, "notes": [["top", "copy-on-write", "sand"]]},
             {"say": "The next write of Leo to that page is fast. His entry is writable now, so no fault occurs.",
              "mark": ["leo"], "line": [0], "set": {"copier": {"sheets": 1}}, "move": [[LB, "write", 0]]},
             {"say": "And when only one entry is left on a frame, a write fault makes it writable and copies nothing.",
              "mark": ["binder"], "line": [1, 2, 3], "set": {"copier": {"sheets": 1}}},
         ]},
        {"part": 0, "title": "One write fault, in the order that it occurs",
         "chips": ["Fault, copy, point, run again", "One fault for each page written", "The second write is free"],
         "flat": {"svg": SEQ_FAULT},
         "beats": [
             {"say": "Here is one write, from top to bottom. Leo writes page seven, and the entry is read-only.",
              "n": 1, "hi": ["m0"]},
             {"say": "The hardware stops the write and calls the kernel with a page fault.",
              "n": 2, "hi": ["m1"]},
             {"say": "The kernel takes a new frame and copies the four kilobytes of the page into it.",
              "n": 3, "hi": ["m2"]},
             {"say": "It points the entry of Leo at the copy, and makes the entry writable. Then it runs the write again.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The next write to that page goes straight through. So each page costs one fault, at most.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 0, "title": "PSS adds up shared pages, and RSS does not",
         "chips": ["`/proc/<pid>/smaps_rollup`", "Sum of RSS 1 GB, real use 640 MB", "Add PSS, not RSS"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 1}},
         "code": {"title": "Output of cow.c", "lines": cut(RUN_ALL + " box1",
             "child after fork       Rss  513 MB...",
             "...Pss  256 MB  Shared  512 MB...",
             "...Private    0 MB",
             "...32768 page faults in 34 ms...",
             "child after writes     Rss  513 MB...",
             "...Pss  320 MB  Shared  384 MB...",
             "...Private  128 MB")},
         "beats": [
             {"say": "How much memory do the two cooks use? The file `smaps_rollup` of each process gives the numbers.",
              "voice": "How much memory do the two cooks use? The file smaps rollup of each process gives the numbers.",
              "mark": ["binder"]},
             {"say": "RSS counts each page of a process in RAM. PSS, the proportional set size, splits each shared page among its sharers.",
              "voice": "R S S counts each page of a process in RAM. P S S, the proportional set size, splits each shared page among its sharers.",
              "mark": ["nina", "leo"], "notes": [["top", "PSS: a shared page split", "sand"]]},
             {"say": "Right after the fork, the child shows 512 MB shared and 0 private. Its PSS is 256 MB.",
              "voice": "Right after the fork, the child shows five hundred twelve megabytes shared, and zero private. Its P S S is two hundred fifty-six megabytes.",
              "mark": ["leo"], "line": [0, 1, 2]},
             {"say": "Then Leo writes one byte in each fourth page: 32,768 faults in 34 to 44 ms.",
              "voice": "Then Leo writes one byte in each fourth page: thirty-two thousand seven hundred sixty-eight faults in thirty-four to forty-four milliseconds.",
              "mark": ["copier"], "line": [3], "set": {"copier": {"sheets": 2}}, "move": [[LB, "write", 0], [LC, "heavy", 600]]},
             {"say": "Now he shows 384 MB shared and 128 MB private. His PSS is 320 MB.",
              "voice": "Now he shows three hundred eighty-four megabytes shared, and one hundred twenty-eight private. His P S S is three hundred twenty.",
              "mark": ["leo"], "line": [4, 5, 6], "set": {"copier": {"sheets": 2}}},
             {"say": "RSS stays at 513 MB for each, so the sum says 1 GB. The two really use 640 MB, and their PSS adds up to that.",
              "voice": "R S S stays at five hundred thirteen megabytes for each, so the sum says one gigabyte. The two really use six hundred forty, and their P S S adds up to that.",
              "mark": ["nina", "leo"], "set": {"copier": {"sheets": 2}}, "notes": [["top", "PSS: 640 MB in total", "mint"]]},
         ]},
        {"part": 0, "title": "A child that rewrites each page pays a lot",
         "chips": ["131,072 faults in 107 to 131 ms", "4 to 5 times one `memcpy`", "A Redis snapshot copies as it writes"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 3}},
         "code": {"title": "Output of cow.c", "lines": cut(RUN_ALL + " box1",
             "child wrote to 131072 of 131072 pages:...",
             "...131072 page faults in 107 ms...",
             "...131072 page faults in 131 ms...",
             "child after writes     Rss  513 MB...",
             "...Pss  512 MB  Shared    0 MB...",
             "...Private  512 MB")},
         "beats": [
             {"say": "In a second run, Leo wrote to each page: 131,072 faults. They took 107 to 131 ms.",
              "voice": "In a second run, Leo wrote to each page: one hundred thirty-one thousand seventy-two faults. They took one hundred seven to one hundred thirty-one milliseconds.",
              "mark": ["copier"], "line": [0, 1, 2], "move": [[LC, "heavy", 0], [LC, "heavy", 700]],
              "notes": [["right", "4 to 5 memcpy times", "danger"]]},
             {"say": "That is about four to five times one full copy. In the end, nothing was shared any more.",
              "mark": ["leo"], "line": [3, 4, 5]},
             {"say": "Redis uses this. It forks a child to write a snapshot to disk, and the parent goes on with the writes.",
              "mark": ["nina"], "move": [[NB, "write", 0]]},
             {"say": "Each page that the parent writes during the snapshot gets a copy. So memory grows with the write load.",
              "voice": "Each page that the parent writes in the snapshot time gets a copy. So memory grows with the write load.",
              "mark": ["copier"], "notes": [["left", "memory grows with writes", "danger"]]},
             {"say": "A program that starts another program calls `fork` and then `exec`, which drops the copied memory at once. But what if the binder is a file?",
              "voice": "A program that starts another program calls fork and then exec, which drops the copied memory at once. But what if the binder is a file?",
              "mark": ["shelf"]},
         ]},
        # ================= part 2: mapping a file
        {"part": 1, "title": "A printed cookbook is read where it stands",
         "chips": ["`FileChannel.map`, read-only", "`RssFile` 22 MB to 278 MB", "No system call, no copy"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 0}},
         "code": {"title": "MapFile.java, and its output", "lines": cut("map " + RUN_ALL,
             "ch.map(MapMode.READ_ONLY, 0, 256L * MB);",
             "after map      RssAnon   32 MB...",
             "...RssFile   22 MB",
             "after reading  RssAnon   33 MB...",
             "...RssFile  278 MB",
             "...r--s...")},
         "beats": [
             {"say": "The binder pages started as blank paper. Memory that belongs to no file is anonymous memory: the heap and the stacks.",
              "mark": ["binder"]},
             {"say": "The shelf holds printed cookbooks. In the code, the shelf is the page cache: file data in RAM, shared by all programs.",
              "mark": ["shelf"], "notes": [["left", "shelf: the page cache", "sand"]]},
             {"say": "A call to `read` copies bytes from the page cache into the program. So a busy part of a file sits in RAM two times.",
              "voice": "A call to read copies bytes from the page cache into the program. So a busy part of a file sits in RAM two times.",
              "mark": ["nina"], "move": [[NB, "req", 0, "back"]]},
             {"say": "With `mmap`, Nina reads the cookbook where it stands. The first touch of a page points her entry at the page cache frame.",
              "voice": "With M map, Nina reads the cookbook where it stands. The first touch of a page points her entry at the page cache frame.",
              "mark": ["shelf"], "line": [0]},
             {"say": "The demo `MapFile` mapped a 256 MB file. `RssFile` stayed at 22 MB, and grew to 278 MB after one read in each page.",
              "voice": "The demo map file mapped a two hundred fifty-six megabyte file. R S S file stayed at twenty-two megabytes, and grew to two hundred seventy-eight after one read in each page.",
              "mark": ["shelf"], "line": [1, 2, 3, 4], "notes": [["left", "RssFile: 22 to 278 MB", "plain"]]},
         ]},
        {"part": 1, "title": "Shared maps write the book, private maps a copy",
         "chips": ["`MAP_SHARED` and `MAP_PRIVATE`", "The file got `S`, not `P`", "Anonymous pages can only go to swap"],
         "show": ALL, "links": NO_OMAR, "set": {"copier": {"sheets": 0}},
         "code": {"title": "MapFile.java, and its output", "lines": cut("map " + RUN_ALL,
             "ch.map(MapMode.READ_WRITE, 0, 4096);",
             "ch.map(MapMode.PRIVATE, 0, 4096);",
             "shared.put(0, (byte) 'S');",
             "priv.put(1, (byte) 'P');",
             "file bytes 0-1: 'S' 0",
             "...private mapping sees 'S' 'P'")},
         "beats": [
             {"say": "A file mapping is shared or private. With `MAP_SHARED`, a write goes into the page cache frame, and the file changes.",
              "voice": "A file mapping is shared or private. With map shared, a write goes into the page cache frame, and the file changes.",
              "mark": ["nina"], "line": [0, 2], "move": [[NB, "write", 0]], "notes": [["left", "shared: S in the book", "plain"]]},
             {"say": "With `MAP_PRIVATE`, the first write is a copy-on-write fault. The writer gets its own copy, and the file stays the same.",
              "voice": "With map private, the first write is a copy-on-write fault. The writer gets its own copy, and the file stays the same.",
              "mark": ["copier"], "line": [1, 3], "set": {"copier": {"sheets": 1}}, "move": [[LB, "write", 0], [LC, "heavy", 600]],
              "notes": [["right", "private: P on a copy", "plain"]]},
             {"say": "The file got the S. The private mapping saw the S, and then its own P.",
              "mark": ["shelf"], "line": [4, 5], "set": {"copier": {"sheets": 1}}},
             {"say": "When RAM runs short, the kernel can drop a clean file page and read it back later. An anonymous page has no file, so it can only go to swap.",
              "mark": ["binder"], "set": {"copier": {"sheets": 1}}, "notes": [["top", "blank pages go to swap", "plain"]]},
             {"say": "In Java, `READ_ONLY` and `READ_WRITE` are shared, and `PRIVATE` is copy-on-write. And Omar keeps promising copies.",
              "voice": "In Java, read only and read write are shared, and private is copy-on-write. And Omar makes more promises.",
              "mark": ["omar"], "line": [0, 1], "set": {"copier": {"sheets": 1}}},
         ]},
        # ================= part 3: overcommit
        {"part": 2, "title": "Omar promises 100 GB in an 8 GB box",
         "chips": ["`mmap` of 100 GB and 1,000 GB", "Both calls return an address", "RAM comes one page at a time"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.3}},
         "code": {"title": "promise.c, and its output", "lines": cut("promise " + RUN_ALL + " box3",
             "char *p = mmap(NULL, size, PROT_READ...",
             "mmap of 100 GB returned 0xffe694400000",
             "mmap of 1000 GB returned 0xff05bce00000",
             "...MemTotal  7935 MB")},
         "beats": [
             {"say": "Omar promises a copy to each cook, and he buys paper only when a cook writes. Most promises are never collected.",
              "mark": ["omar"], "move": [[ON, "msg", 0], [OL, "msg", 300]], "notes": [["top", "first fix: promise, pay later", "plain"]]},
             {"say": "The lab box has 7,935 MB of RAM. Make a guess: does `mmap` of 100 GB work?",
              "voice": "The lab box has seven thousand nine hundred thirty-five megabytes of RAM. Make a guess: does M map of one hundred gigabytes work?",
              "mark": ["gauge"], "line": [0, 3]},
             {"say": "It works, and so does 1,000 GB. Both calls returned an address.",
              "voice": "It works, and so does one thousand gigabytes. Both calls returned an address.",
              "mark": ["omar"], "line": [1, 2], "notes": [["right", "100 GB: yes", "danger"]]},
             {"say": "Why does Linux say yes? An `mmap` only writes down a region, and RAM comes one page at a time.",
              "voice": "Why does Linux say yes? An M map only writes down a region, and RAM comes one page at a time.",
              "mark": ["binder"]},
             {"say": "A fork makes the same promise, and a JVM reserves its full heap at the start. Much of it is never touched.",
              "mark": ["leo"]},
         ]},
        {"part": 2, "title": "The books of Omar: Committed_AS and CommitLimit",
         "chips": ["`/proc/meminfo`", "`Committed_AS` 1,104 MB to 103,504 MB", "Far past `CommitLimit` 4,991 MB"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.3}},
         "code": {"title": "Output of promise.c", "lines": cut(RUN_ALL + " box3",
             "vm.overcommit_memory = 1",
             "before mmap      CommitLimit   4991 MB...",
             "...Committed_AS    1104 MB...",
             "mmap of 100 GB returned 0xffe694400000",
             "...Committed_AS  103504 MB...",
             "mmap of 1000 GB returned 0xff05bce00000",
             "...Committed_AS 1025104 MB...")},
         "beats": [
             {"say": "The file `/proc/meminfo` keeps the books. `Committed_AS` is the total promised to all processes.",
              "voice": "The file proc meminfo keeps the books. Committed A S is the total promised to all processes.",
              "mark": ["omar"], "line": [2]},
             {"say": "`CommitLimit` is swap plus a share of RAM. Here, 1,024 MB of swap plus half of 7,935 MB give the limit.",
              "voice": "Commit limit is swap plus a share of RAM. Here, one thousand twenty-four megabytes of swap plus half of the RAM give the limit.",
              "mark": ["gauge"], "line": [1], "notes": [["left", "CommitLimit: 4,991 MB", "plain"]]},
             {"say": "With 100 GB, `Committed_AS` rose from 1,104 MB to 103,504 MB.",
              "voice": "With one hundred gigabytes, committed A S rose from about one thousand one hundred megabytes to about one hundred three thousand.",
              "mark": ["omar"], "line": [3, 4], "notes": [["right", "promised: 103,504 MB", "danger"]]},
             {"say": "With 1,000 GB, it rose to 1,025,104 MB. These numbers are for the whole Docker virtual machine.",
              "voice": "With one thousand gigabytes, it rose to about one point zero two five million megabytes. These numbers are for the whole Docker virtual machine.",
              "mark": ["omar"], "line": [5, 6]},
         ]},
        {"part": 2, "title": "A broken promise comes due inside a write",
         "chips": ["`vm.overcommit_memory`: 0, 1 or 2", "Mode 2: `ENOMEM` with free RAM", "No call can return an error"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.9}},
         "code": {"title": "The three modes", "lines": cut("text " + RUN_ALL,
             "vm.overcommit_memory = 1",
             "vm.overcommit_ratio = 50",
             "0, the default",
             "Refuse obvious overcommits, allow the rest",
             "Always say yes",
             "Never let the total pass swap plus...")},
         "beats": [
             {"say": "The setting `vm.overcommit_memory` picks the rule. Mode 0, the default, refuses obvious overcommits and allows the rest.",
              "voice": "The setting overcommit memory picks the rule. Mode zero, the default, refuses obvious overcommits and allows the rest.",
              "mark": ["omar"], "line": [2, 3]},
             {"say": "Mode 1 always says yes, and the lab box runs with it. Mode 2 never lets the total pass the limit.",
              "voice": "Mode one always says yes, and the lab box runs with it. Mode two never lets the total pass the limit.",
              "mark": ["omar"], "line": [0, 4, 5]},
             {"say": "Mode 2 looks safe, but it moves the failure. A refused `mmap` or `fork` returns `ENOMEM` while free RAM is still there.",
              "voice": "Mode two looks safe, but it moves the failure. A refused M map or fork returns an out of memory error while free RAM is still there.",
              "mark": ["gauge"], "notes": [["left", "mode 2: refused, RAM free", "danger"]]},
             {"say": "With mode 1, a broken promise comes due inside a page fault, in a plain write. No call can return an error there.",
              "voice": "With mode one, a broken promise comes due inside a page fault, in a plain write. No call can return an error there.",
              "mark": ["leo"], "set": {"gauge": {"value": 0.95}}, "move": [[LB, "write", 0]],
              "notes": [["right", "due in a plain write", "danger"]]},
             {"say": "The kernel first reclaims: it drops clean file pages, writes dirty ones, and moves anonymous pages to swap. If that fails, it kills a process.",
              "mark": ["omar"], "set": {"gauge": {"value": 0.95}}},
         ]},
        # ================= part 4: the OOM killer
        {"part": 3, "title": "With 256 MB of paper, Leo is killed",
         "chips": ["`memory.max` = 268435456", "4 GB reserved, 192 MB touched", "`Killed`, exit code 137, `oom_kill 1`"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.55}},
         "code": {"title": "In the 256 MB lab box", "lines": cut(RUN_ALL + " box4",
             "mmap of 4 GB returned 0xfffea2600000",
             "touched   64 MB, RSS   65 MB",
             "touched  128 MB, RSS  129 MB",
             "touched  192 MB, RSS  193 MB",
             "Killed",
             "exit code 137",
             "max 37",
             "oom_kill 1")},
         "beats": [
             {"say": "Now the shift gets only 256 MB of paper. Leo reserves 4 GB, and then he writes, page by page.",
              "voice": "Now the shift gets only two hundred fifty-six megabytes of paper. Leo reserves four gigabytes, and then he writes, page by page.",
              "mark": ["gauge"], "line": [0, 1, 2], "move": [[LB, "write", 0]], "notes": [["left", "shift paper: 256 MB", "sand"]]},
             {"say": "In the code, the shift is a cgroup, the kernel record for a group of processes. Its limit is the file `memory.max`.",
              "voice": "In the code, the shift is a cgroup, the kernel record for a group of processes. Its limit is the file memory dot max.",
              "mark": ["gauge"], "notes": [["top", "the shift: a cgroup", "sand"]]},
             {"say": "Make a guess: how far does Leo get? After 192 MB, the shell printed `Killed`.",
              "voice": "Make a guess: how far does Leo get? After one hundred ninety-two megabytes, the shell printed killed.",
              "mark": ["leo"], "line": [3, 4], "set": {"gauge": {"value": 0.95}}, "move": [[OL, "kill", 0]],
              "notes": [["right", "Killed", "danger"]]},
             {"say": "The exit code was 137, and `memory.events` showed `oom_kill 1`. Three runs gave the same result.",
              "voice": "The exit code was one hundred thirty-seven, and memory events showed one O O M kill. Three runs gave the same result.",
              "mark": ["leo"], "dim": ["leo"], "line": [5, 7], "set": {"gauge": {"value": 0.95}}},
             {"say": "The count `max` says that the group hit its limit 37 times. Each time, the kernel first tried to free pages.",
              "voice": "The count max says that the group hit its limit thirty-seven times. Each time, the kernel first tried to free pages.",
              "mark": ["gauge"], "dim": ["leo"], "line": [6], "set": {"gauge": {"value": 0.95}}},
         ]},
        {"part": 3, "title": "A fault over the limit ends in SIGKILL",
         "chips": ["Charge, reclaim, kill", "`SIGKILL` cannot be caught", "137 is 128 plus 9"],
         "flat": {"svg": SEQ_OOM},
         "beats": [
             {"say": "Here is the order. Leo writes a new page, and the write faults.",
              "n": 1, "hi": ["m0"]},
             {"say": "The kernel charges the cgroup for one more page. The charge goes past `memory.max`.",
              "voice": "The kernel charges the cgroup for one more page. The charge goes past memory dot max.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The kernel reclaims inside the group first. Here, that fails.",
              "n": 4, "hi": ["m3"]},
             {"say": "Then the OOM killer, for out of memory, sends `SIGKILL`. The process cannot clean up, and no code of it runs again.",
              "voice": "Then the O O M killer, for out of memory, sends sig kill. The process cannot clean up, and no code of it runs again.",
              "n": 5, "hi": ["m4"]},
             {"say": "The shell sees exit code 137, which is 128 plus 9, the number of `SIGKILL`.",
              "voice": "The shell sees exit code one hundred thirty-seven, which is one hundred twenty-eight plus nine, the number of sig kill.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 3, "title": "Omar sends home the biggest cook, not the last",
         "chips": ["Badness: share of memory, 0 to 1000", "`oom_score_adj` -1000 to 1000", "By size, not by guilt"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.95}},
         "code": {"title": "CopyOnWrite.kt, fun oomVictim", "lines": cut("lab",
             "for (p in table.values) {",
             "  if (p.oomScoreAdj == -1000) continue",
             "  val badness = p.rss.toLong() +",
             "    p.oomScoreAdj.toLong() * ram.limit...",
             "  if (badness >= best) {",
             "    best = badness",
             "    chosen = p")},
         "beats": [
             {"say": "Whom does Omar send home? Each process gets a score from its memory in RAM and swap, from 0 to 1000.",
              "voice": "Whom does Omar send home? Each process gets a score from its memory in RAM and swap, from zero to one thousand.",
              "mark": ["omar"], "line": [2]},
             {"say": "The kernel adds `oom_score_adj`, a setting from -1000 to 1000. The highest score gets `SIGKILL`.",
              "voice": "The kernel adds the O O M score adjustment, a setting from minus one thousand to one thousand. The highest score gets sig kill.",
              "mark": ["omar"], "line": [3, 4, 5, 6], "move": [[OL, "kill", 0]]},
             {"say": "A process at -1000 is never chosen. The lab model skips it.",
              "voice": "A process at minus one thousand is never chosen. The lab model skips it.",
              "mark": ["nina"], "line": [1], "notes": [["left", "-1000: never chosen", "mint"]]},
             {"say": "So the killer picks by size, not by guilt. A 1 GB service next to a 50 MB script loses, whichever one asked last.",
              "voice": "So the killer picks by size, not by guilt. A one gigabyte service next to a fifty megabyte script loses, whichever one asked last.",
              "mark": ["leo"], "notes": [["right", "the biggest cook goes", "danger"]]},
             {"say": "And a Java program has two limits. Which one fills first?",
              "mark": ["gauge"]},
         ]},
        # ================= part 5: two limits for a JVM
        {"part": 4, "title": "A heap under the limit fails with an error",
         "chips": ["No `-Xmx`: a 121 MB heap", "`OutOfMemoryError`, exit code 1", "`oom_kill` does not move"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.5}},
         "code": {"title": "Hog.java, in the 256 MB box", "lines": cut("hog cmp",
             "byte[] block = new byte[1 << 20];",
             "held.add(block);",
             "max heap 121 MB",
             "holding 96 MB",
             "Exception in thread \"main\"...",
             "...java.lang.OutOfMemoryError:...",
             "exit code 1",
             "oom_kill 1")},
         "beats": [
             {"say": "The next shift, Leo runs `Hog`, a Java program that holds 1 MB arrays until something stops it.",
              "voice": "The next shift, Leo runs Hog, a Java program that holds one megabyte arrays until something stops it.",
              "mark": ["leo"], "line": [0, 1], "move": [[LB, "write", 0]]},
             {"say": "`-Xmx` is the limit of the JVM on its heap. With no `-Xmx`, the JVM gave itself a heap of 121 MB.",
              "voice": "X M X is the limit of the J V M on its heap. With no X M X, the J V M gave itself a heap of one hundred twenty-one megabytes.",
              "mark": ["leo"], "line": [2], "notes": [["right", "heap: 121 MB", "plain"]]},
             {"say": "Make a guess: who stops `Hog`, the JVM or Omar? The heap filled first.",
              "voice": "Make a guess: who stops Hog, the J V M or Omar? The heap filled first.",
              "mark": ["gauge"], "line": [3]},
             {"say": "The JVM threw an `OutOfMemoryError`, an exception that the code sees. It exited with code 1, and `oom_kill` did not move.",
              "voice": "The J V M threw an out of memory error, an exception that the code sees. It exited with code one, and the kill count did not move.",
              "mark": ["leo"], "line": [4, 5, 6, 7], "notes": [["right", "an error the code sees", "mint"]]},
             {"say": "With an exception, you get a stack trace and a heap dump, and the program decides what happens next.",
              "mark": ["leo"]},
         ]},
        {"part": 4, "title": "A heap bigger than the shift gets killed",
         "chips": ["`-Xmx1g`: a 989 MB heap", "Killed after 224 MB, exit code 137", "No exception, no stack trace"],
         "show": KITCHEN, "set": {"gauge": {"value": 0.5}},
         "code": {"title": "java -Xmx1g ... Hog", "lines": cut("cmp",
             "max heap 989 MB",
             "holding 32 MB",
             "...",
             "holding 224 MB",
             "exit code 137",
             "oom_kill 2")},
         "beats": [
             {"say": "Now Leo runs `Hog` with `-Xmx1g`. The heap limit is 989 MB, larger than the whole shift.",
              "voice": "Now Leo runs Hog with a one gigabyte heap. The heap limit is nine hundred eighty-nine megabytes, larger than the whole shift.",
              "mark": ["leo"], "line": [0], "move": [[LB, "write", 0]], "notes": [["right", "heap: 989 MB", "danger"]]},
             {"say": "The cgroup counts each page in RAM: the heap, and also classes, compiled code and thread stacks.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.8}}},
             {"say": "After 224 MB, Omar killed the JVM. The exit code was 137, and `oom_kill` went to 2.",
              "voice": "After two hundred twenty-four megabytes, Omar killed the J V M. The exit code was one hundred thirty-seven, and the kill count went to two.",
              "mark": ["omar"], "line": [3, 4, 5], "set": {"gauge": {"value": 0.95}}, "move": [[OL, "kill", 0]]},
             {"say": "No exception and no stack trace, only the exit code. A larger `-Xmx` after a kill makes it worse.",
              "voice": "No exception and no stack trace, only the exit code. A larger heap after a kill makes it worse.",
              "mark": ["leo"], "dim": ["leo"], "set": {"gauge": {"value": 0.95}}, "notes": [["top", "no trace, only 137", "danger"]]},
             {"say": "So keep the heap well under the limit, and check the real RSS of the program under load.",
              "voice": "So keep the heap well under the limit, and check the real R S S of the program under load.",
              "mark": ["gauge"], "set": {"gauge": {"value": 0.5}}, "notes": [["top", "heap well under the limit", "mint"]]},
         ]},
        # ================= all parts: how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, gcc, java and Gradle", "9 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box3 box4 box5 " + RUN_ALL,
             "cd labs",
             "docker compose -f env/labbox.yml run --rm box",
             "gcc -O2 -o /tmp/cow os/c/l07/cow.c",
             "/tmp/cow 512 4",
             "java -cp /tmp/out sfz.os.l07.demo.MapFile",
             "/tmp/promise 100 0",
             "docker run --rm -it --memory 256m --memory-swap 256m...",
             "/tmp/promise 4 1024",
             "grep -E '^(max|oom_kill) ' /sys/fs/cgroup/memory.events",
             "./gradlew :os:test --tests 'sfz.os.l07.*'",
             "9 tests completed, 9 failed",
             "labs/os/src/main/kotlin/sfz/os/l07/CopyOnWrite.kt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box with Docker.",
              "line": [0, 1]},
             {"say": "Build `cow.c` and fork 512 MB. Then run `MapFile` and `promise.c` with 100 GB.",
              "voice": "Build cow dot C and fork five hundred twelve megabytes. Then run map file, and promise dot C with one hundred gigabytes.",
              "line": [2, 3, 4, 5]},
             {"say": "Start a second lab box with a 256 MB limit, touch 1 GB, and read `memory.events`.",
              "voice": "Start a second lab box with a two hundred fifty-six megabyte limit, touch one gigabyte, and read memory events.",
              "line": [6, 7, 8]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 9 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all nine tests failed at first.",
              "line": [9, 10]},
             {"say": "Write `fork`, `write`, `smaps` and `oomVictim` in `CopyOnWrite.kt`. Run the tests again, and all 9 pass.",
              "voice": "Write fork, write, smaps and O O M victim in copy on write dot K T. Run the tests again, and all nine pass.",
              "line": [11, 9]},
         ]},
        {"part": 4, "title": "The next shift, the kitchen is calm",
         "chips": ["Exit code 137 and no stack trace", "Read `memory.events` first", "Add memory with PSS"],
         "show": ALL, "links": NO_OMAR, "set": {"gauge": {"value": 0.3}, "copier": {"sheets": 1}},
         "code": {"title": "In your container", "lines": cut("worked",
             "exit code 137   -> SIGKILL (9)",
             "cat /sys/fs/cgroup/memory.max",
             "# 268435456",
             "grep -E '^(max|oom_kill) ' ...",
             "# oom_kill 1")},
         "beats": [
             {"say": "The next shift, Nina and Leo share the binder. Omar copies only the pages that a cook writes, and the kitchen is calm.",
              "mark": ["binder"], "move": [[NB, "req", 0, "back"], [LB, "write", 500], [LC, "heavy", 1200]],
              "notes": [["top", "the kitchen is calm", "mint"]]},
             {"say": "In your code, look for a container that exits with 137 and no stack trace. That is the kernel, not your program.",
              "voice": "In your code, look for a container that exits with one hundred thirty-seven and no stack trace. That is the kernel, not your program.",
              "mark": ["omar"], "line": [0]},
             {"say": "Read `memory.events` of its cgroup before you raise `-Xmx`. An `oom_kill` above 0 names the cause.",
              "voice": "Read memory events of its cgroup before you raise the heap. An O O M kill count above zero names the cause.",
              "mark": ["gauge"], "line": [1, 2, 3, 4], "notes": [["left", "read memory.events first", "sand"]]},
             {"say": "To add up the memory of workers that share code, add their PSS, not their RSS.",
              "voice": "To add up the memory of workers that share code, add their P S S, not their R S S.",
              "mark": ["nina", "leo"]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "bring", "holding", "reading", "mapping", "warning", "anything", "something"}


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
            for k in bt.get("mark", []) + bt.get("add", []) + bt.get("dim", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/os-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
