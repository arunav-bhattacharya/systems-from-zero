#!/usr/bin/env python3
"""The story video of os-01, "What a kernel does: system calls and user mode": writes content/story/os-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os01_stage.py): the same bank hall, the same
people and the same objects, and it plays alone.

The plan:
- The place: a bank hall. The vault holds the disks, the network card and the memory, and only the teller goes in. Your program is a customer at the glass.
- The people: Anna, the customer (your program), Ben, the teller (the kernel), and Omar, the guard at the glass (seccomp). Helper 173 (a JVM thread) has no name.
- The stake: Anna cannot touch the vault, so each file and each line of output costs one slip (a system call), and one Java hello world takes about 1,430 slips.
- Steps 1 to 3 (part 1): the slip, its number and its error (openat = 3, -1 ENOENT, errno); the two CPU modes, EL0 and EL1; a library gives no extra power.
- Steps 4 and 5 (part 2): strace -c counts: /bin/true 27, C hello 28, static 14, Java 1,428; mmap, futex and mprotect set up the JVM; one write for the line.
- Steps 6 to 8 (part 3): a walk past the glass skips the check; one door, svc #0, a trap; a sequence diagram of write(1, "ok\n", 3) with x8 = 64; the address check; 156 to 159 ns for each trap, so a logger needs a buffer.
- Steps 9 to 11 (part 4): strace -f: Anna (172) starts helper 173 and waits on a futex; a sequence diagram of the trace; strace -p with no -f looks stuck; a normal tail of failures, and one ENOSYS.
- Steps 12 and 13 (part 5): Omar turns away clone3 (seccomp, Seccomp: 2, about 44 of 300 calls); ENOSYS and not EPERM, so glibc uses clone; box-priv has 20 clone3 lines.
- Steps 14 and 15 (part 6): the board on the wall is the vDSO ([vvar], [vdso]); 157 ns against 18 ns; 1,000,000 nanoTime() reads gave 3 clock_gettime calls in strace.
- Step 16: how to do it: the lab box, the 10 tests, the parser and the report.
- The first fix that fails: let Anna walk into the vault (a plain call into the kernel). She can land after the check, so the bank keeps one door, the trap.
- The turn: Omar turns away some forms by their number before Ben sees them (seccomp), and Ben writes the time on a board that Anna reads with no slip (the vDSO).
- The real thing: the strace lines of cat, the strace -c counts, the registers of one write, cost.c and its output, the strace -f trace of the JVM, the Docker seccomp compare, NanoLoop and StraceReport, in code panels.
- The cost or the limit: each trap costs about 157 ns, so many small writes cost time; strace and seccomp do not see the vDSO; the vDSO gives only what the kernel can write ahead of time.
- The return: Anna's next visit: she reads the board and queues only for files. In your code, look for the slips of your service: run strace -f -c -p on it and read the top calls.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os01_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-01")
LESSON = json.loads((ROOT / "content/lessons/os-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")).replace("`", "")


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "box4": _try_text(4), "box5": _try_text(5),
    "cmp": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "cost": (LAB / "c/l01/cost.c").read_text(),
    "nano": (LAB / "src/demo/java/sfz/os/l01/demo/NanoLoop.java").read_text(),
    "report": (LAB / "src/solution/kotlin/sfz/os/l01/StraceReport.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + [LESSON["lab"]["run"],
                                                                                   LESSON["lab"]["done_when"]])
             ).replace("`", ""),
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("os01*.out"):
        SRC["run_" + f.stem] = f.read_text()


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


AG, GT, AB, TB = "ag", "gt", "ab", "tb"
BASE = ["vault", "ben", "omar", "board", "anna"]
OFF = {AB: "hide", TB: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
links = json.loads(json.dumps(STAGE["links"]))
# the video frame has the captions at the bottom: helper 173 stands to the left of Anna, not in front of her, and
# the time board leaves the hall while the helper is there
things["helper"]["at"] = [1, -10]
NOBOARD = ["vault", "ben", "omar", "anna"]

SEQ_WRITE = seq(["Your code", "C library", "Kernel", "Terminal, fd 1"], [
    {"from": "Your code", "to": "C library", "label": "write(1, \"ok\\n\", 3)"},
    {"from": "C library", "to": "C library", "label": "x8 = 64, x0..x2"},
    {"from": "C library", "to": "Kernel", "label": "svc #0: EL0 to EL1"},
    {"from": "Kernel", "to": "Kernel", "label": "entry 64: checks"},
    {"from": "Kernel", "to": "Terminal, fd 1", "label": "copy 3 bytes"},
    {"from": "Kernel", "to": "C library", "label": "eret: back to EL0", "kind": "reply"},
    {"from": "C library", "to": "Your code", "label": "return 3", "kind": "reply"},
], label="One write: the wrapper fills the registers, svc traps into the kernel, the kernel checks and copies, eret returns")

SEQ_JVM = seq(["Anna, 172", "Ben, the kernel", "Helper 173"], [
    {"from": "Anna, 172", "to": "Ben, the kernel", "label": "execve java"},
    {"from": "Anna, 172", "to": "Ben, the kernel", "label": "openat libjli.so"},
    {"from": "Ben, the kernel", "to": "Anna, 172", "label": "-1 ENOENT", "kind": "reply"},
    {"from": "Anna, 172", "to": "Ben, the kernel", "label": "openat libjvm.so"},
    {"from": "Anna, 172", "to": "Ben, the kernel", "label": "clone"},
    {"from": "Ben, the kernel", "to": "Helper 173", "label": "start thread 173", "kind": "async"},
    {"from": "Anna, 172", "to": "Ben, the kernel", "label": "futex: wait"},
    {"from": "Helper 173", "to": "Ben, the kernel", "label": "write(1, ..., 19)"},
], label="The JVM start: thread 172 loads the JVM, starts thread 173 and waits; thread 173 prints the line")

STORY = {
    "slug": "os-01", "lesson": "os-01", "section": 0,
    "title": "One slip at a time: how a program asks the kernel",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: user mode, and a system call as a numbered request
        {"part": 0, "title": "Anna cannot enter the vault, so she writes slips",
         "chips": ["Your program: Anna", "The kernel: Ben", "Each request: one slip"],
         "show": BASE, "links": OFF,
         "beats": [
             {"say": "This is a bank hall. Anna, a customer, needs one paper from the vault, but she cannot go in.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "Anna needs one paper", "sand"]]},
             {"say": "Only Ben, the teller, goes into the vault. Anna writes a slip with a form number and pushes it under the glass.",
              "mark": ["ben"], "dim": ["omar", "board"], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["right", "a slip, a form number", "plain"]]},
             {"say": "In the code, Anna is your program, and Ben is the kernel. The vault holds the disks, the network card and the memory.",
              "mark": ["vault"], "dim": ["omar", "board"], "notes": [["top", "Ben: the kernel", "sand"]]},
             {"say": "The slip is a system call: a numbered request to the kernel. Each file and each line of output costs one slip.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "a slip: a system call", "sand"]]},
             {"say": "A Java program that prints one line hands in many slips. Make a guess: how many?",
              "mark": ["anna"], "dim": ["omar", "board"]},
         ]},
        {"part": 0, "title": "Each slip returns a number or an error",
         "chips": ["`openat` returns a file descriptor", "-1 and `ENOENT` for a missing file", "`errno` holds the error"],
         "show": BASE, "links": OFF,
         "code": {"title": "strace of cat, in the lab box", "lines": cut("box0",
             "strace -e trace=openat,read,write ...",
             "  ... cat /etc/hostname /etc/nope",
             "openat(AT_FDCWD, \"/etc/hostname\", ...",
             "  ... O_RDONLY) = 3",
             "read(3, \"box\\n\", 131072)                = 4",
             "openat(AT_FDCWD, \"/etc/nope\", O_RDONLY)",
             "  = -1 ENOENT (No such file or directory)",
             "+++ exited with 1 +++")},
         "beats": [
             {"say": "Anna asks for two files with the tool `cat`. The tool strace prints each slip and its answer.",
              "voice": "Anna asks for two files with the tool cat. The tool S trace prints each slip and its answer.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [0, 1]},
             {"say": "For `/etc/hostname`, the call `openat` returns 3. The 3 is a file descriptor: the small number that names the open file.",
              "voice": "For the host name file, the call open at returns three. The three is a file descriptor: the small number that names the open file.",
              "mark": ["ben"], "dim": ["omar", "board"], "line": [2, 3],
              "move": [[AG, "req", 0], [GT, "req", 700], [GT, "back", 1500, "back"], [AG, "back", 2200, "back"]],
              "notes": [["right", "openat = 3", "mint"]]},
             {"say": "The next `read` gives Ben that 3, and he copies 4 bytes.",
              "voice": "The next read gives Ben that three, and he copies four bytes.",
              "mark": ["ben"], "dim": ["omar", "board"], "line": [4],
              "move": [[AG, "req", 0], [GT, "req", 700], [GT, "back", 1500, "back"], [AG, "back", 2200, "back"]]},
             {"say": "For `/etc/nope`, the answer is -1 with `ENOENT`: no such file or directory. Then `cat` exits with status 1.",
              "voice": "For a file that does not exist, the answer is minus one: no such file or directory. Then cat exits with status one.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [5, 6, 7],
              "notes": [["right", "-1 ENOENT", "danger"]]},
             {"say": "The C library puts the error number in the variable `errno`. Java turns the same failure into a `NoSuchFileException`.",
              "voice": "The C library puts the error number in the variable err no. Java turns the same failure into a no such file exception.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [6]},
         ]},
        {"part": 0, "title": "The CPU refuses privileged instructions in user mode",
         "chips": ["Two CPU modes", "arm64: EL0 and EL1", "A library adds no power"],
         "show": BASE, "links": OFF,
         "beats": [
             {"say": "Why can Anna not go in? The CPU has two modes, and in kernel mode it runs each instruction.",
              "mark": ["ben"], "dim": ["omar", "board"], "notes": [["top", "kernel mode: all instructions", "plain"]]},
             {"say": "In user mode, it refuses the privileged instructions. They drive a device or change the memory that a program sees.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "user mode: some refused", "danger"]]},
             {"say": "On an Apple Silicon Mac, arm64 calls the two modes EL1 and EL0.",
              "voice": "On an Apple Silicon Mac, arm sixty-four calls the two modes E L one and E L zero.",
              "mark": ["vault"], "dim": ["omar", "board"], "notes": [["top", "EL0: user, EL1: kernel", "plain"]]},
             {"say": "A library gives Anna no extra power, because it runs with her rights. So each request goes through the glass.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "a library: same rights", "plain"]]},
         ]},
        # ================= part 2: count the calls
        {"part": 1, "title": "A C program takes 28 slips, and Java 1,428",
         "chips": ["`strace -c` counts the calls", "C hello world: 28", "Java hello world: about 1,430"],
         "show": BASE, "links": OFF,
         "code": {"title": "strace -c, in the lab box", "lines": cut("box1",
             "strace -c /bin/true 2>&1 | tail -1",
             "...  27         1 total",
             "strace -c /tmp/hello 2>&1 | tail -1",
             "...  28         1 total",
             "strace -c /tmp/hello-static 2>&1 | tail -1",
             "...  14           total",
             "strace -f -c -S calls -o /tmp/jc.txt ...",
             "...  1428        75 total")},
         "beats": [
             {"say": "Now count the slips of one visit. The command `strace -c` counts the system calls of a program.",
              "voice": "Now count the slips of one visit. The command S trace dash C counts the system calls of a program.",
              "mark": ["anna"], "dim": ["omar", "board"]},
             {"say": "First, `/bin/true`, a program that does nothing. It still needs 27 calls to start and stop.",
              "voice": "First, bin true, a program that does nothing. It still needs twenty-seven calls to start and stop.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [0, 1], "notes": [["top", "/bin/true: 27 calls", "plain"]]},
             {"say": "Most of them load the C library and map memory. A C hello world adds one `write`: 28 calls.",
              "voice": "Most of them load the C library and map memory. A C hello world adds one write: twenty-eight calls.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [2, 3], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["top", "C hello world: 28 calls", "plain"]]},
             {"say": "Link the C program static, with the library inside its own file. The loader has no work, and the count falls to 14.",
              "voice": "Link the C program static, with the library inside its own file. The loader has no work, and the count falls to fourteen.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [4, 5], "notes": [["top", "static: 14 calls", "mint"]]},
             {"say": "Now the Java hello world. Make your guess first.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [6]},
             {"say": "It made 1,428 calls, and 1,424 and 1,448 in two more runs. Java asks about 50 times as often.",
              "voice": "It made about one thousand four hundred thirty calls in three runs. Java asks about fifty times as often.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [7],
              "move": [[AG, "req", 0], [AG, "req", 400], [AG, "req", 800], [GT, "req", 700], [GT, "req", 1100]],
              "notes": [["top", "Java: about 1,430 calls", "danger"]]},
         ]},
        {"part": 1, "title": "Most Java slips set up the JVM",
         "chips": ["`mmap`: memory for the heap", "`futex`: threads wait", "One `write` for the line"],
         "show": BASE, "links": OFF,
         "code": {"title": "strace -f -c of Java, top calls", "lines": cut("box1",
             "hello from the JVM",
             "...     calls    errors syscall",
             "...       276           mmap",
             "...       237        32 futex",
             "...       217           mprotect",
             "...        68        17 openat",
             "...      1428        75 total")},
         "beats": [
             {"say": "Why so many? The JVM is a large program, and it sets itself up before your `main` runs.",
              "voice": "Why so many? The J V M is a large program, and it sets itself up before your main runs.",
              "mark": ["vault"], "dim": ["omar", "board"], "line": [1]},
             {"say": "It maps memory for the heap and loads its own code. So `mmap` ran 276 times in this run.",
              "voice": "It maps memory for the heap and loads its own code. So M map ran two hundred seventy-six times in this run.",
              "mark": ["vault"], "dim": ["omar", "board"], "line": [2], "notes": [["top", "mmap: 276", "plain"]]},
             {"say": "It starts about 20 threads, and they wait for each other with `futex`: 237 times here.",
              "voice": "It starts about twenty threads, and they wait for each other with futex: two hundred thirty-seven times here.",
              "mark": ["ben"], "dim": ["omar", "board"], "line": [3], "notes": [["top", "futex: 237", "plain"]]},
             {"say": "The one `write` that prints your line is near the end. So one line of output costs one call.",
              "voice": "The one write that prints your line is near the end. So one line of output costs one call.",
              "mark": ["ben"], "dim": ["omar", "board"], "line": [0], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["top", "one write for the line", "mint"]]},
             {"say": "A service that starts once and runs for days pays that start one time.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [6]},
         ]},
        # ================= part 3: the trap
        {"part": 2, "title": "A walk past the glass skips the check",
         "chips": ["First fix: a plain call", "It lands after the check", "One door: the trap"],
         "show": BASE, "links": OFF,
         "beats": [
             {"say": "Each slip costs a trip to the glass. So why not let Anna walk to the vault, with a plain function call?",
              "mark": ["anna"], "dim": ["omar", "board"], "move": [[AG, "kill", 0]],
              "notes": [["top", "first fix: walk in", "danger"]]},
             {"say": "A program that jumps to any address of the kernel can land after the permission check. Then it runs the rest with full power.",
              "mark": ["vault"], "dim": ["omar", "board"],
              "notes": [["top", "it skips the check", "danger"]]},
             {"say": "So the bank has one door, and Anna never chooses where she lands. On arm64, the door is the instruction `svc #0`.",
              "voice": "So the bank has one door, and Anna never chooses where she lands. On arm sixty-four, the door is the instruction S V C zero.",
              "mark": ["ben"], "dim": ["omar", "board"], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["top", "one door: svc #0", "mint"]]},
             {"say": "This switch is a trap. The CPU saves the place of Anna, goes to kernel mode and jumps to one fixed entry point.",
              "mark": ["ben"], "dim": ["omar", "board"], "notes": [["top", "a trap: one entry point", "sand"]]},
         ]},
        {"part": 2, "title": "One write goes through the door and back",
         "chips": ["`x8` = 64, the form number", "`svc #0`, then `eret`", "The result in `x0`"],
         "flat": {"svg": SEQ_WRITE},
         "code": {"title": "write on arm64, on paper", "lines": cut("box2",
             "write(1, \"ok\\n\", 3)",
             "x8 = 64, x0 = 1,",
             "x1 = the address of the 3 bytes, x2 = 3.",
             "The mode is EL0 before svc and EL1 after it.",
             "After eret, x0 = 3.")},
         "beats": [
             {"say": "Follow one call: `write` of three bytes to file descriptor 1. Your code calls the `write` function of the C library.",
              "voice": "Follow one call: write of three bytes to file descriptor one. Your code calls the write function of the C library.",
              "n": 1, "hi": ["m0"], "line": [0]},
             {"say": "The wrapper puts the form number 64 in the register `x8`. The three inputs go in `x0`, `x1` and `x2`.",
              "voice": "The wrapper puts the form number sixty-four in the register X eight. The three inputs go in X zero, X one and X two.",
              "n": 2, "hi": ["m1"], "line": [1, 2]},
             {"say": "Then the wrapper runs `svc #0`. The CPU switches from EL0 to EL1, and jumps in.",
              "voice": "Then the wrapper runs S V C zero. The CPU switches from E L zero to E L one, and jumps in.",
              "n": 3, "hi": ["m2"], "line": [3]},
             {"say": "The kernel finds entry 64 in its table of system calls. The handler checks file descriptor 1 and the address.",
              "voice": "The kernel finds entry sixty-four in its table of system calls. The handler checks file descriptor one and the address.",
              "n": 4, "hi": ["m3"]},
             {"say": "It copies the three bytes and puts the result, 3, in `x0`.",
              "voice": "It copies the three bytes and puts the result, three, in X zero.",
              "n": 5, "hi": ["m4"], "line": [4]},
             {"say": "Then `eret` goes back to user mode, after the `svc`. The wrapper returns 3 to your code.",
              "voice": "Then E ret goes back to user mode, after the S V C. The wrapper returns three to your code.",
              "n": 7, "hi": ["m5", "m6"], "line": [4]},
         ]},
        {"part": 2, "title": "Ben checks each address, and each trip costs time",
         "chips": ["The address check", "156 to 159 ns for each trap", "Buffer the small writes"],
         "show": BASE, "links": OFF,
         "code": {"title": "cost.c, and its output", "lines": cut("cost box5",
             "long long t0 = now_ns();",
             "for (long i = 0; i < n; i++)",
             "  sink += syscall(SYS_getpid);",
             "long long t1 = now_ns();",
             "getpid (system call):    157.3 ns per call")},
         "beats": [
             {"say": "The check of the address is the important one. The address in `x1` comes from Anna, and it can point into the vault.",
              "voice": "The check of the address is the important one. The address in X one comes from Anna, and it can point into the vault.",
              "mark": ["ben"], "dim": ["omar", "board"], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["right", "x1 can point anywhere", "danger"]]},
             {"say": "Without the check, a program can make the kernel write its own secrets to a file. So Ben checks each address before he copies a byte.",
              "mark": ["ben"], "dim": ["omar", "board"], "notes": [["right", "check, then copy", "mint"]]},
             {"say": "The trap is fast, but not free. The program `cost.c` times one million `getpid` calls.",
              "voice": "The trap is fast, but not free. The program cost dot C times one million get P I D calls.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [0, 1, 2, 3]},
             {"say": "In three runs, each call cost 156 to 159 nanoseconds.",
              "voice": "In three runs, each call cost one hundred fifty-six to one hundred fifty-nine nanoseconds.",
              "mark": ["anna"], "dim": ["omar", "board"], "line": [4], "notes": [["top", "156 to 159 ns", "plain"]]},
             {"say": "A logger that calls `write` for each line pays that price for each line. Collect the lines in a buffer, and write 8 KB at a time.",
              "voice": "A logger that calls write for each line pays that price for each line. Collect the lines in a buffer, and write eight kilobytes at a time.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "buffer: 8 KB a write", "mint"]]},
             {"say": "But who hands in the slips of a Java program?",
              "mark": ["anna"], "dim": ["omar", "board"]},
         ]},
        # ================= part 4: the JVM trace
        {"part": 3, "title": "Anna starts a helper and then only waits",
         "chips": ["`strace -f`: a TID on each line", "Anna: thread 172", "Helper 173 does the work"],
         "show": NOBOARD, "links": OFF,
         "beats": [
             {"say": "Now watch the whole Java visit with `strace -f`. Each line starts with a TID: the number that the kernel gives each thread.",
              "voice": "Now watch the whole Java visit with S trace dash F. Each line starts with a T I D: the number that the kernel gives each thread.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["top", "strace -f: 21 TIDs", "plain"]]},
             {"say": "Anna is the first thread, 172. That is also the number of the process.",
              "voice": "Anna is the first thread, one hundred seventy-two. That is also the number of the process.",
              "mark": ["anna"], "dim": ["omar", "board"], "notes": [["left", "Anna: thread 172", "sand"]]},
             {"say": "She runs the `java` launcher, finds the JVM library and starts helper 173 with `clone`.",
              "voice": "She runs the java launcher, finds the J V M library and starts helper one hundred seventy-three with clone.",
              "mark": ["helper"], "dim": ["omar", "board"], "add": ["helper"],
              "move": [[AG, "req", 0], [GT, "req", 700]], "notes": [["left", "clone: helper 173", "plain"]]},
             {"say": "Then Anna sleeps until the helper ends. The helper builds the JVM, starts the other threads and runs `main`.",
              "voice": "Then Anna sleeps until the helper ends. The helper builds the J V M, starts the other threads and runs main.",
              "mark": ["helper"], "dim": ["omar", "board", "anna"], "notes": [["left", "Anna sleeps", "plain"]]},
             {"say": "Helper 173 also hands in the one `write` of the line. Anna prints nothing.",
              "voice": "Helper one hundred seventy-three also hands in the one write of the line. Anna prints nothing.",
              "mark": ["helper"], "dim": ["omar", "board"], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["right", "173 writes the line", "mint"]]},
         ]},
        {"part": 3, "title": "The launcher waits, and the helper prints",
         "chips": ["`execve`, `openat`, `clone`", "`futex`: wake me on a change", "20 `clone` lines"],
         "flat": {"svg": SEQ_JVM},
         "code": {"title": "strace -f of Java, in the lab box", "lines": cut("box3",
             "strace -f -o /tmp/t.txt java ...",
             "172   execve(\"/opt/java/openjdk/bin/java\"...",
             "grep -c 'clone(' /tmp/t.txt",
             "20",
             "grep 'write(1' /tmp/t.txt",
             "173   write(1, \"hello from the JVM\\n\", ...")},
         "beats": [
             {"say": "Here is the trace in order. First, `execve` loads the `java` launcher: the small program that reads your command line.",
              "voice": "Here is the trace in order. First, exec V E loads the java launcher: the small program that reads your command line.",
              "n": 1, "hi": ["m0"], "line": [0, 1]},
             {"say": "Anna looks for `libjli.so` next to the launcher and gets `ENOENT`. She finds it one folder up.",
              "voice": "Anna looks for a library next to the launcher, and gets no such file. She finds it one folder up.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Then she opens `libjvm.so`, which is the JVM itself.",
              "voice": "Then she opens lib J V M dot S O, which is the J V M itself.",
              "n": 4, "hi": ["m3"]},
             {"say": "`clone` starts thread 173. In this trace, `grep` counts 20 `clone` lines: one for each thread.",
              "voice": "Clone starts thread one hundred seventy-three. In this trace, grep counts twenty clone lines: one for each thread.",
              "n": 6, "hi": ["m4", "m5"], "line": [2, 3]},
             {"say": "Anna then waits on a `futex`. A futex is the kernel service for: wake me when this value changes.",
              "voice": "Anna then waits on a futex. A futex is the kernel service for: wake me when this value changes.",
              "n": 7, "hi": ["m6"]},
             {"say": "The `write` of the line comes from TID 173, not 172.",
              "voice": "The write of the line comes from thread one hundred seventy-three, not one hundred seventy-two.",
              "n": 8, "hi": ["m7"], "line": [4, 5]},
         ]},
        {"part": 3, "title": "Without -f, a healthy Java service looks stuck",
         "chips": ["`strace -p` with no `-f`", "One `futex` line, then nothing", "Failed calls are normal"],
         "show": NOBOARD + ["helper"], "links": OFF,
         "code": {"title": "failures in the trace, by error", "lines": cut("box3",
             "grep -o '= -1 E[A-Z]*' /tmp/t.txt | ...",
             "     30 = -1 EAGAIN",
             "     23 = -1 ENOENT",
             "     15 = -1 EINVAL",
             "      3 = -1 ENOTTY",
             "      1 = -1 ENOSYS",
             "      1 = -1 EEXIST")},
         "beats": [
             {"say": "Now the usual mistake. You attach strace to a live Java service with `strace -p` and no `-f`.",
              "voice": "Now the usual mistake. You attach S trace to a live Java service with S trace dash P, and no dash F.",
              "mark": ["anna"], "dim": ["omar", "board", "helper"], "notes": [["top", "strace -p, no -f", "danger"]]},
             {"say": "You see one `futex` line, and then nothing. The service looks stuck.",
              "voice": "You see one futex line, and then nothing. The service looks stuck.",
              "mark": ["anna"], "dim": ["omar", "board", "helper"], "notes": [["top", "one futex line", "danger"]]},
             {"say": "But you watch only Anna, and she only waits. The work runs on the helpers, so add `-f`.",
              "voice": "But you watch only Anna, and she only waits. The work runs on the helpers, so add dash F.",
              "mark": ["helper"], "dim": ["omar", "board"], "move": [[AG, "req", 0], [GT, "req", 700]],
              "notes": [["top", "add -f", "mint"]]},
             {"say": "The full trace also has a normal tail of failed calls: 30 `EAGAIN` and 23 `ENOENT`.",
              "voice": "The full trace also has a normal tail of failed calls: thirty try again, and twenty-three no such file.",
              "mark": ["ben"], "dim": ["omar", "board"], "line": [0, 1, 2]},
             {"say": "But one failure is strange: one `ENOSYS`, function not implemented.",
              "voice": "But one failure is strange: one error that says, function not implemented.",
              "mark": ["omar"], "dim": ["board"], "line": [5]},
         ]},
        # ================= part 5: seccomp
        {"part": 4, "title": "Omar turns away the form clone3",
         "chips": ["seccomp: a filter at the glass", "`clone3` = -1 `ENOSYS`", "`Seccomp: 2` in the lab box"],
         "show": BASE, "links": OFF, "set": {"omar": {"open": False}},
         "code": {"title": "strace -f, lab box", "lines": cut("cmp box4",
             "172   clone3({flags=CLONE_VM|...",
             "  ... = -1 ENOSYS (Function not implemented)",
             "$ grep Seccomp: /proc/self/status",
             "Seccomp:\t2")},
         "beats": [
             {"say": "That slip asked for `clone3`, a newer form to start a thread. The answer was `ENOSYS`: function not implemented.",
              "voice": "That slip asked for clone three, a newer form to start a thread. The answer was: function not implemented.",
              "mark": ["anna"], "line": [0, 1], "move": [[AG, "kill", 0]],
              "notes": [["right", "clone3 = -1 ENOSYS", "danger"]]},
             {"say": "But the kernel of the lab box, Linux 6.12, has `clone3`. Omar, the guard, sent the slip back before Ben saw it.",
              "voice": "But the kernel of the lab box, Linux six point twelve, has clone three. Omar, the guard, sent the slip back before Ben saw it.",
              "mark": ["omar"], "notes": [["right", "Omar turns it away", "plain"]]},
             {"say": "In the code, Omar is seccomp: a filter that the kernel runs on each system call, before the call.",
              "voice": "In the code, Omar is sec comp: a filter that the kernel runs on each system call, before the call.",
              "mark": ["omar"], "notes": [["right", "Omar: seccomp", "sand"]]},
             {"say": "Why a guard? All containers on a computer share one kernel, so a bug in a rare call can reach the others.",
              "mark": ["vault"], "notes": [["top", "one kernel for all", "plain"]]},
             {"say": "So Docker gives each container a filter. Its default profile turns away about 44 of more than 300 system calls.",
              "voice": "So Docker gives each container a filter. Its default profile turns away about forty-four of more than three hundred system calls.",
              "mark": ["omar"], "notes": [["right", "about 44 of 300+ calls", "plain"]]},
             {"say": "In the lab box, the status file of the process says `Seccomp: 2`, which is filter mode.",
              "voice": "In the lab box, the status file of the process says sec comp two, which is filter mode.",
              "mark": ["omar"], "line": [2, 3]},
         ]},
        {"part": 4, "title": "Not implemented, so Anna uses the older form",
         "chips": ["glibc falls back to `clone`", "The filter cannot read memory", "`box-priv`: 20 `clone3`"],
         "show": BASE, "links": OFF, "set": {"omar": {"open": False}},
         "code": {"title": "strace -f, privileged box", "lines": cut("cmp",
             "38    clone3({flags=CLONE_VM|...",
             "$ grep -c 'clone3(' /tmp/t.txt",
             "20",
             "$ grep -c 'clone(' /tmp/t.txt",
             "0",
             "$ grep Seccomp: /proc/self/status",
             "Seccomp:\t0")},
         "beats": [
             {"say": "Omar says not implemented, so the C library hands in the older form, `clone`. All 20 threads start.",
              "voice": "Omar says not implemented, so the C library hands in the older form, clone. All twenty threads start.",
              "mark": ["anna"], "move": [[AG, "req", 0], [GT, "req", 700]], "notes": [["right", "20 clone lines", "mint"]]},
             {"say": "Why not a permission error? The C library falls back only when `clone3` looks absent, so each thread start then fails.",
              "voice": "Why not a permission error? The C library falls back only when clone three looks absent, so each thread start then fails.",
              "mark": ["omar"]},
             {"say": "Omar reads only the form number and up to six values on the slip. He cannot read a page that the slip points to.",
              "mark": ["omar"], "notes": [["right", "number and six values", "plain"]]},
             {"say": "He checks the flags of `clone`. But `clone3` keeps its flags in memory, so Omar cannot check them, and he turns the form away.",
              "voice": "He checks the flags of clone. But clone three keeps its flags in memory, so Omar cannot check them, and he turns the form away.",
              "mark": ["omar"], "notes": [["right", "flags in memory: hidden", "danger"]]},
             {"say": "In the privileged box, `box-priv`, no filter runs. The trace had 20 `clone3` lines and 0 `clone` lines.",
              "voice": "In the privileged box, box priv, no filter runs. The trace had twenty clone three lines, and zero clone lines.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4, 5, 6], "set": {"omar": {"open": True}}},
             {"say": "Anna also asks Ben the time, again and again. Must each look at the clock cost a trip?",
              "mark": ["board"], "set": {"omar": {"open": True}}},
         ]},
        # ================= part 6: the vDSO
        {"part": 5, "title": "The board on the wall gives the time",
         "chips": ["`System.nanoTime()`", "The vDSO: code in each process", "`[vvar]`: the clock page"],
         "show": BASE, "links": {},
         "code": {"title": "NanoLoop.java, and the memory map", "lines": cut("nano box5",
             "long t0 = System.nanoTime();",
             "for (int i = 0; i < calls; i++) {",
             "  sum += System.nanoTime();",
             "}",
             "grep -E 'vdso|vvar' /proc/self/maps",
             "ffff96e45000-ffff96e47000 r--p ...",
             "ffff96e47000-ffff96e49000 r-xp ...")},
         "beats": [
             {"say": "Anna times each call to the card network, twice for each payment. In Java, she reads the clock with `System.nanoTime()`.",
              "voice": "Anna times each call to the card network, twice for each payment. In Java, she reads the clock with system dot nano time.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "links": {AB: "hide", TB: "hide"},
              "move": [[AG, "req", 0], [GT, "req", 700]]},
             {"say": "Ben already knows the time. A trip of 157 nanoseconds for one number is a high price.",
              "voice": "Ben already knows the time. A trip of one hundred fifty-seven nanoseconds for one number is a high price.",
              "mark": ["ben"], "links": {AB: "hide", TB: "hide"}},
             {"say": "So Ben writes the clock on a board on the wall, and Anna reads it with no queue.",
              "mark": ["board"], "set": {"board": {"rows": ["!09:42"]}},
              "move": [[TB, "write", 0], [AB, "ping", 900]], "notes": [["left", "read with no slip", "mint"]]},
             {"say": "In the code, the board is the vDSO: a small library in each process.",
              "voice": "In the code, the board is the V D S O: a small library in each process.",
              "mark": ["board"], "notes": [["left", "the board: the vDSO", "sand"]]},
             {"say": "The kernel maps two regions. `[vvar]` is a page of data with the clock value, and the kernel keeps it current.",
              "voice": "The kernel maps two regions. V var is a page of data with the clock value, and the kernel keeps it current.",
              "mark": ["board"], "line": [4, 5], "move": [[TB, "write", 0]]},
             {"say": "`[vdso]` is code that reads that page and computes the time. The C library calls it for `clock_gettime`.",
              "voice": "V D S O is code that reads that page and computes the time. The C library calls it for clock get time.",
              "mark": ["board"], "line": [6], "move": [[AB, "ping", 0]]},
         ]},
        {"part": 5, "title": "One look costs 18 ns, and strace sees nothing",
         "chips": ["157 ns against 18 ns", "1,000,000 reads, 3 calls", "Only what the kernel writes ahead"],
         "show": BASE, "links": {}, "set": {"board": {"rows": ["!09:42"]}},
         "code": {"title": "Output on the test Mac", "lines": cut("box5",
             "getpid (system call):    157.3 ns per call",
             "clock_gettime (vDSO):     18.2 ns per call",
             "1,000,000 nanoTime() calls in 19 ms ...",
             "...  3           clock_gettime")},
         "beats": [
             {"say": "Make a guess: one million clock reads in Java. How many `clock_gettime` system calls does strace count?",
              "voice": "Make a guess: one million clock reads in Java. How many clock get time system calls does S trace count?",
              "mark": ["board"]},
             {"say": "First the price. In three runs, one `getpid` trap cost 156 to 159 nanoseconds.",
              "voice": "First the price. In three runs, one get P I D trap cost one hundred fifty-six to one hundred fifty-nine nanoseconds.",
              "mark": ["ben"], "line": [0], "move": [[AG, "req", 0], [GT, "req", 700]]},
             {"say": "One `clock_gettime` through the vDSO cost 17.6 to 18.2 nanoseconds. The Java loop gave 19 for each `nanoTime`.",
              "voice": "One clock get time through the V D S O cost seventeen point six to eighteen point two nanoseconds. The Java loop gave nineteen for each nano time.",
              "mark": ["board"], "line": [1, 2], "move": [[AB, "ping", 0], [AB, "ping", 600]],
              "notes": [["left", "17.6 to 18.2 ns", "mint"]]},
             {"say": "And strace counted 3 `clock_gettime` calls, all from the start of the JVM. One million reads never reached the kernel.",
              "voice": "And S trace counted three clock get time calls, all from the start of the J V M. One million reads never reached the kernel.",
              "mark": ["board"], "line": [3], "notes": [["top", "1,000,000 reads: 3 calls", "plain"]]},
             {"say": "So strace does not see the vDSO, and Omar does not filter it. If you count clock reads with strace, you count almost none.",
              "voice": "So S trace does not see the V D S O, and Omar does not filter it. If you count clock reads with S trace, you count almost none.",
              "mark": ["omar"], "dim": ["helper"], "notes": [["right", "strace sees none", "danger"]]},
             {"say": "The limit: the board holds only answers that Ben can write ahead of time. A file read, a send on a socket and a new thread still need a slip.",
              "mark": ["ben"], "move": [[AG, "req", 0], [GT, "req", 700]], "notes": [["top", "files still need slips", "plain"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["The lab box in Docker", "10 tests fail, then pass", "A real trace of the JVM"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text",
             "docker compose -f env/labbox.yml run --rm box",
             "./gradlew :os:test --tests 'sfz.os.l01.*'",
             "... all 10 failed with NotImplementedError.",
             "labs/os/src/main/kotlin/sfz/os/l01/StraceParser.kt",
             "labs/os/src/main/kotlin/sfz/os/l01/StraceReport.kt",
             "labs/os/src/test/resources/sfz/os/l01/hello-jvm.strace.txt",
             "./gradlew :os:test --tests 'sfz.os.l01.*'",
             "They check 1,453 calls, mmap first, 20 threads, ...",
             "... one ENOSYS and 51 opened files.",
             "All 10 tests in StraceTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start the lab box, Ubuntu with Linux 6.12, in Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start the lab box, Ubuntu with Linux six point twelve, in Docker.",
              "line": [0]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 10 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all ten tests failed at first.",
              "line": [1, 2]},
             {"say": "Write the parser and the report. The parser joins the unfinished half of each call with its resumed half.",
              "line": [3, 4]},
             {"say": "The input is a real `strace -f` trace of the Java hello world, from the lab box.",
              "voice": "The input is a real S trace dash F trace of the Java hello world, from the lab box.",
              "line": [5]},
             {"say": "Run the tests again until all 10 pass. They check 1,453 calls, 20 threads and one `ENOSYS`.",
              "voice": "Run the tests again until all ten pass. They check one thousand four hundred fifty-three calls, twenty threads and one not implemented error.",
              "line": [6, 7, 8, 9]},
         ]},
        {"part": 5, "title": "Back at the bank, Anna queues only for files",
         "chips": ["`strace -f -c -p <pid>`", "Small `write` calls: no buffer", "Many `futex`: lock waits"],
         "show": BASE, "links": {}, "set": {"board": {"rows": ["!09:42"]}},
         "code": {"title": "StraceReport.kt, and the command", "lines": cut("report text",
             "strace -f -c -p <pid>",
             "fun countsByName(): Map<String, Int> =",
             "  calls.groupingBy { it.name }.eachCount()",
             "    .entries.sortedByDescending { it.value }")},
         "beats": [
             {"say": "Back at the bank, Anna comes for her next visit. She reads the board for the time and queues only for files.",
              "mark": ["anna"], "move": [[AB, "ping", 0], [AG, "req", 900], [GT, "req", 1600]],
              "notes": [["top", "slips only for files", "mint"]]},
             {"say": "On your own service, run `strace -f -c -p` with its process number for 10 seconds. Then read the top calls.",
              "voice": "On your own service, run S trace dash F dash C dash P with its process number for ten seconds. Then read the top calls.",
              "mark": ["anna"], "line": [0, 1, 2, 3]},
             {"say": "Many `write` calls of a few bytes point at a logger with no buffer. Many `futex` calls point at threads that wait for a lock.",
              "voice": "Many write calls of a few bytes point at a logger with no buffer. Many futex calls point at threads that wait for a lock.",
              "mark": ["ben"], "notes": [["top", "small writes: no buffer", "plain"]]},
             {"say": "In a container, a call can fail with a permission error or as not implemented. If it works on your laptop, read the seccomp profile.",
              "voice": "In a container, a call can fail with a permission error or as not implemented. If it works on your laptop, read the sec comp profile.",
              "mark": ["omar"], "notes": [["right", "read the profile", "plain"]]},
             {"say": "In your code, look for the slips. How many does your service hand in, and for what?",
              "mark": ["anna"], "notes": [["top", "count your own slips", "sand"]]},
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
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            big = "flat" in st and "code" in st["flat"]
            mx, ml = (14, 60) if big else (8, 44)
            if len(code["lines"]) > mx:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l.expandtabs(8)) > ml:
                    bad.append(f"step {s + 1}: code line of {len(l)}: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\d", t):
                bad.append(f"step {s + 1} beat {b + 1}: a digit in the voice")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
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
    out = ROOT / "content/story/os-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
