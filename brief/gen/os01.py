"""Lesson os-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os01.py

The running example: the smallest JVM program (`Hello.java`, one line of output) and its requests to the kernel,
traced with strace in the lab box (Linux 6.12 on arm64, in Docker on the test Mac, an Apple M2 Max). Each number
and each output in the text comes from a run in this session or from a source that the text names. The runs are
listed in brief/retrofit/os-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()


def sh(title, src):
    """The shell lines of a try box: the learner types them in the lab box."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


MAN = "https://man7.org/linux/man-pages/"

# ------------------------------------------------------------------ part 1
S0 = """Run `strace` on a program, and you see each request that it makes to the kernel. A program cannot open a file or print a line without one.

The reason is in the CPU. It has two modes. In kernel mode it runs each instruction. In user mode it refuses the privileged instructions: the ones that drive a device or change which memory a program can see. arm64, the CPU family of an Apple Silicon Mac, calls the two modes EL1 and EL0.

The kernel is the one program that runs in kernel mode. It owns the disks, the network card and the memory of each process. Your JVM, your shell and PostgreSQL run in user mode. A library cannot give them more power, because library code runs with the rights of the program that calls it.

So a program asks. A system call is a numbered request to the kernel. `openat` opens a file, `read` and `write` move bytes, `mmap` gets memory, and `clone` starts a thread. The kernel checks the request, does the work and returns a number.

The box makes `cat` print one file that exists and one that does not. In the lab box on the test Mac, the two answers were:

- `openat(AT_FDCWD, "/etc/hostname", O_RDONLY) = 3`. The 3 is a file descriptor: the small number that names the open file in the next `read`.
- `openat(AT_FDCWD, "/etc/nope", O_RDONLY) = -1 ENOENT (No such file or directory)`. The call failed.

The kernel returns an error as a negative number. The C library turns it into the return value -1 and puts the error number in the variable `errno`. strace prints the two together. Java turns the same failure into a `NoSuchFileException`.

strace runs only on Linux, so the boxes of this track run in the lab box. It is Ubuntu 24.04 with Linux 6.12, in Docker on your Mac. On arm64 Linux there is no `open` system call, only `openat`. A guide written on x86-64 can show `open`.

Next action: start the lab box, and run the box below."""


def anatomy(wide):
    parts = [("openat", "sky", "the call", "a numbered request"),
             ('"/etc/nope"', "peach", "its input", "a path, in memory"),
             ("= -1", "stone", "the result", "-1: the call failed"),
             ("ENOENT", "acc", "the error name", "the value of errno")]
    label = ("One strace line in four parts: the call openat, its input the path /etc/nope, the result -1, and the "
             "error name ENOENT, which is the value of errno.")
    if wide:
        s = Svg(700, 136, label)
        widths, gap = [120, 160, 110, 140], 22
        x = (700 - sum(widths) - gap * 3) / 2
        for (t, hue, a, b), w in zip(parts, widths):
            s.card(x, 18, w, 44, t, hue, "code")
            s.text(x + w / 2, 90, a, "lbl")
            s.text(x + w / 2, 110, b, "cap sm mute")
            x += w + gap
        return s.svg()
    s = Svg(340, 4 * 56 + 16, label)
    for i, (t, hue, a, b) in enumerate(parts):
        y = 12 + i * 56
        s.card(28, y, 130, 44, t, hue, "code")
        s.text(172, y + 19, a, "lbl", "start")
        s.text(172, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "A failed call comes back as -1 and an error name",
    "The `openat` line for the missing file, as strace printed it, cut into its parts.",
    anatomy(True), anatomy(False),
    "From the run of the box in the lab box on the test Mac. A good `openat` returns a file descriptor, here 3.")

TRY0 = sh("in the lab box", "strace -e trace=openat,read,write cat /etc/hostname /etc/nope")

# ------------------------------------------------------------------ part 2
S1 = """Count the calls with `strace -c`. A Java hello world asked the kernel about 1,430 times. A C hello world asked 28 times.

The box counts four programs in the lab box. These are the totals on the test Mac:

| Program | System calls |
|---|---|
| `/bin/true`, which does nothing | 26 or 27 |
| C hello world | 28 |
| C hello world, linked static | 14 |
| Java hello world (3 runs) | 1,424, 1,428, 1,448 |

`/bin/true` still needs 26 calls to start and stop. Most of them load the C library, `libc.so.6`, and map memory. The static C program has the library inside its own file, so the loader has no work, and the count falls to 14. The C hello world adds one `write`.

Why does Java ask 50 times as often? The JVM is a large program, and it sets itself up before your `main` runs. It maps memory for the heap and loads its own code, so `mmap` ran 275 times in each run. It starts about 20 threads, and they wait for each other with `futex`: 237 to 266 times. `mprotect` changes what a region of memory may do, such as "run as code": 217 or 218 times.

The one `write` that prints your line is near the end of the list. So the cost of one line of output is one call, and the rest is the start of the JVM. A service that starts once and runs for days pays that start one time.

The count changes from run to run by a few calls, mostly in `futex`, because the threads meet in a different order.

Next action: before you run the box, write your guess for each of the four totals."""

FIG1 = figure(
    "The JVM asks the kernel about 50 times as often as a C program",
    "System calls from the start to the exit of each program, counted by `strace -c`.",
    bars([("/bin/true", 26, "26", "stone"), ("C, static", 14, "14", "stone"), ("C hello", 28, "28", "sky"),
          ("Java hello", 1428, "1,428", "sky")], 1500,
         "Bars: /bin/true 26 system calls, static C hello world 14, C hello world 28, Java hello world 1,428.", 3),
    bars([("/bin/true", 26, "26", "stone"), ("C, static", 14, "14", "stone"), ("C hello", 28, "28", "sky"),
          ("Java hello", 1428, "1,428", "sky")], 1500,
         "Bars: /bin/true 26, static C 14, C hello 28, Java hello 1,428 system calls.", 3, wide=False),
    "One run of each in the lab box on the test Mac. Two more Java runs gave 1,424 and 1,448.")

TRY1 = sh("in the lab box", """
strace -c /bin/true 2>&1 | tail -1
gcc -O2 -o /tmp/hello os/c/l01/hello.c
strace -c /tmp/hello 2>&1 | tail -1
gcc -O2 -static -o /tmp/hello-static os/c/l01/hello.c
strace -c /tmp/hello-static 2>&1 | tail -1
javac -d /tmp/out os/src/demo/java/sfz/os/l01/demo/*.java
strace -f -c -S calls -o /tmp/jc.txt java -cp /tmp/out sfz.os.l01.demo.Hello
head -7 /tmp/jc.txt; tail -1 /tmp/jc.txt
""")

# ------------------------------------------------------------------ part 3 (the video "syscall" sits here)
S2 = """A system call is one special CPU instruction. On arm64 it is `svc #0`. It switches to kernel mode, saves the place of the program and jumps to an entry point that the kernel chose at boot.

Why not a plain function call into the kernel? A program that can jump to any address of the kernel can land after the permission check, and run the rest with full power. With `svc`, the program never chooses where it lands. This switch is a trap.

One door serves each service, so the request carries a number and its inputs in registers. The `syscall(2)` manual page gives the rule for arm64. The number goes in `x8`, and the inputs go in `x0` to `x5`. The result comes back in `x0`. The C headers of the lab box give `write` the number 64.

Follow `write(1, "ok\\n", 3)`:

1. Your code calls the `write` function of the C library. That is a plain call, in user mode.
2. The wrapper puts 64 in `x8`, and 1, the address of the bytes and 3 in `x0`, `x1` and `x2`. It runs `svc #0`.
3. The CPU saves the program counter, switches from EL0 to EL1 and jumps to the entry point.
4. The kernel finds entry 64 in its system call table. The handler checks that file descriptor 1 is open for writing, checks the address, and copies the 3 bytes.
5. The kernel puts 3 in `x0` and runs `eret`, which goes back to user mode after the `svc`.

Step 4 has the important check. The address in `x1` comes from the program, and it can point at kernel memory. Without a check, a program can make the kernel write its own secrets to a file. So the kernel checks each address from user mode before it copies a byte.

The trap is fast and not free. In the lab box, `cost.c` timed 1,000,000 `getpid` calls: 156 to 159 ns for each call in three runs. A logger that calls `write` once for each line pays that for each line. Collect the lines in a buffer, and write 8 KB at a time.

Next action: do the box on paper, and then check it against the steps above."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: your code calls write in the C library. The wrapper puts 64 in x8 and runs svc 0, "
        "which traps into the kernel. The kernel checks file descriptor 1 and the buffer address, copies 3 bytes, and "
        "returns with eret and 3 in x0. The wrapper returns 3.",
        [(("Your code", "Code"), "sky"), (("libc wrapper", "libc"), "sky"), ("Kernel", "stone")],
        [("call", 0, 1, ("write(1, buf, 3)", "write(1,buf,3)")),
         ("note", 1, ("x8 = 64, x0..x2", "x8 = 64"), "stone", ("user mode, EL0", "EL0")),
         ("call*", 1, 2, "svc #0"),
         ("note", 2, ("check fd 1 and buf", "check fd, buf"), "butter", ("kernel mode, EL1", "EL1")),
         ("reply", 2, 1, ("eret, x0 = 3", "eret, 3")),
         ("reply", 1, 0, "3")], wide=wide)


FIG2 = figure(
    "One svc instruction carries the request into the kernel and back",
    "The steps of `write(1, buf, 3)` on arm64 Linux, from the top to the bottom.",
    fig2(True), fig2(False),
    "Registers from the syscall(2) manual page. 64 is `SYS_write` in the C headers of the lab box.")

TRY2 = {"lang": "text", "title": "on paper", "src": "write(1, \"ok\\n\", 3)\n\nx8 = ?   x0 = ?   x1 = ?   x2 = ?\nmode before svc: ?   mode after svc: ?\nx0 after eret: ?\n"}

# ------------------------------------------------------------------ part 4
S3 = """Trace a JVM with `strace -f`. Without `-f`, strace watches only the first thread, and that thread waits until the program ends.

The box saves a full trace of the hello world. strace starts each line with the TID, the number that the kernel gives each thread. In the run on the test Mac, the trace had 21 TIDs. The first thread, 172, has the same number as the process.

This is what thread 172 did:

1. `execve` loaded the `java` launcher, the small program that reads your command line.
2. `openat` looked for `libjli.so` next to the launcher and got `ENOENT`. It found it one folder up and got file descriptor 3. Then it opened `libjvm.so`, which is the JVM.
3. `clone` started thread 173.
4. `futex` put thread 172 to sleep until thread 173 ends. A futex is the kernel service for "wake me when this value changes".

Thread 173 built the JVM, started the other threads with `clone`, and ran `main`. It made the one `write`: `173 write(1, "hello from the JVM\\n", 19) = 19`. The trace had 20 `clone` lines.

That order trips up many engineers. Attach strace to a running Java service with `strace -p <pid>` and no `-f`, and you see one `futex` line and then nothing. The service looks stuck, but its work runs on threads that strace does not watch.

The same trace also has a normal tail of failures. `grep` counted 30 `EAGAIN`, 23 `ENOENT`, 15 `EINVAL`, 3 `ENOTTY`, 1 `ENOSYS` and 1 `EEXIST`. Each `EAGAIN` came from `futex`, and most `ENOENT` came from the search for files. A failed call in a trace is not a bug by itself. The lab builds a parser that groups these failures for you.

Next action: run the box, and find the TID of the thread that printed the line."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: thread 172 runs execve of the java launcher, then clone, and the kernel returns the "
        "new thread 173. Thread 172 calls futex and waits. Thread 173 builds the JVM, starts 19 more threads and makes "
        "the write of 19 bytes.",
        [(("Thread 172 (launcher)", "Thread 172"), "sky"), ("Kernel", "stone"), (("Thread 173 (main)", "Thread 173"), "mint")],
        [("call", 0, 1, ("execve java", "execve")),
         ("call", 0, 1, "clone"),
         ("reply", 1, 0, ("new thread 173", "173")),
         ("call", 0, 1, ("futex: wait for 173", "futex wait")),
         ("note", 2, ("builds the JVM", "builds JVM"), "mint", ("19 more threads", "19 threads")),
         ("call*", 2, 1, ("write(1, ..., 19)", "write(1,..)")),
         ("reply", 1, 2, "19")], wide=wide)


FIG3 = figure(
    "The launcher thread starts thread 173 and waits, and thread 173 prints",
    "The order of the first calls in `strace -f` of the hello world, from the top to the bottom.",
    fig3(True), fig3(False),
    "One run in the lab box on the test Mac. The TIDs change in each run; the order stays.")

TRY3 = sh("in the lab box", """
strace -f -o /tmp/t.txt java -cp /tmp/out sfz.os.l01.demo.Hello
head -1 /tmp/t.txt
grep -c 'clone(' /tmp/t.txt
grep 'write(1' /tmp/t.txt
grep -o '= -1 E[A-Z]*' /tmp/t.txt | sort | uniq -c | sort -rn
""")

# ------------------------------------------------------------------ part 5
S4 = """The trace above has one `clone3` that failed with `ENOSYS`, "function not implemented". The kernel has `clone3`. Docker hid it with seccomp.

seccomp is a filter that the kernel runs on each system call of a process, before the call runs. All containers on a computer share one kernel. A bug in a rare system call, reachable from one container, can reach the others. So Docker gives each container a filter. The Docker docs say that the default profile is an allowlist, and that it disables about 44 of more than 300 system calls.

`grep Seccomp /proc/self/status` printed `Seccomp: 2` in the lab box, which is filter mode. In the privileged box, `box-priv`, it printed `Seccomp: 0`.

The same hello world in the two boxes:

- In `box`, the first `clone3` returned `-1 ENOSYS`. glibc, the C library, then used the older `clone`, and the trace had 20 `clone` lines.
- In `box-priv`, the trace had 20 `clone3` lines and 0 `clone` lines.

Why `ENOSYS`, and not `EPERM`? The Docker profile on GitHub gives `clone3` the error number 38, which is `ENOSYS`. glibc falls back to `clone` only when `clone3` looks missing. With `EPERM`, each thread start of the JVM fails.

Why hide `clone3` at all? The filter reads only the call number and up to six argument values (the `seccomp(2)` manual page). The profile allows `clone` with a mask on its flags argument, so a container cannot ask for new namespaces. `clone3` keeps its flags in a structure in memory, and the filter cannot read memory. So the profile cannot check those flags, and it hides the call. That last step is our reading of the two sources.

In the bank picture of this lesson, seccomp is a guard in front of the counter. The guard turns away some slips by their form number, before a teller sees them.

Next action: run the box in `box-priv`, and compare the two counts."""


def panel(filtered):
    def draw(s, x, y):
        cx = x + 160
        s.card(cx - 90, y + 4, 180, 34, "glibc: clone3", "sky")
        if filtered:
            s.line(cx, y + 42, cx, y + 70, "ln", True)
            s.card(cx - 90, y + 76, 180, 34, "seccomp filter", "acc")
            s.text(cx + 98, y + 97, "ENOSYS", "cap", "start")
            s.line(cx, y + 114, cx, y + 142, "ln", True)
            s.card(cx - 90, y + 148, 180, 34, "kernel", "stone")
            s.text(cx, y + 206, "then clone: 20 threads", "cap mute")
        else:
            s.line(cx, y + 42, cx, y + 142, "ln", True)
            s.text(cx + 10, y + 97, "no filter", "cap mute", "start")
            s.card(cx - 90, y + 148, 180, 34, "kernel", "stone")
            s.text(cx, y + 206, "clone3: 20 threads", "cap mute")
    return draw


def fig4(wide):
    return compare("Two panels. In the box, a call to clone3 from glibc meets the seccomp filter, which answers ENOSYS, "
                   "so glibc uses clone for 20 threads. In box-priv there is no filter, and clone3 reaches the kernel "
                   "and starts 20 threads.", 214,
                   ("box: Docker's filter", panel(True)), ("box-priv: no filter", panel(False)), wide=wide)


FIG4 = figure(
    "Docker's seccomp filter answers clone3 before the kernel sees it",
    "The same JVM start in two lab boxes. A card is one layer of the path of a system call.",
    fig4(True), fig4(False),
    "Counts from `strace -f` in the two boxes on the test Mac. The error number 38 comes from the Docker profile.")

TRY4 = sh("in the lab box", """
grep Seccomp /proc/self/status
grep -c 'clone3(' /tmp/t.txt
exit
docker compose -f env/labbox.yml run --rm box-priv
javac -d /tmp/out os/src/demo/java/sfz/os/l01/demo/Hello.java
strace -f -o /tmp/t.txt java -cp /tmp/out sfz.os.l01.demo.Hello
grep -c 'clone3(' /tmp/t.txt; grep -c 'clone(' /tmp/t.txt
grep Seccomp /proc/self/status
""")

# ------------------------------------------------------------------ part 6
S5 = """Read the clock in Java with `System.nanoTime()`, and no trap occurs. The kernel puts a small library, the vDSO, inside each process, and the vDSO reads the time in user mode.

Why? Programs read the clock very often. A payment service can time each call to the card network, twice for each payment. The time is a number that the kernel already knows. A trap of about 157 ns to read it is a high price.

So the kernel maps two regions into each process. `[vvar]` is a page of data that the kernel keeps current: the clock value and the factors that turn ticks into nanoseconds. `[vdso]` is code that reads that page, reads again if the kernel changed it during the read, and computes the time. `grep -E 'vdso|vvar' /proc/self/maps` shows the two regions.

The `vdso(7)` manual page lists what the vDSO gives on arm64: `clock_gettime`, `gettimeofday`, `clock_getres` and `rt_sigreturn`. The C library calls the vDSO for these, not the kernel.

The lab box measured the difference. On the test Mac, in three runs each:

- one `getpid` system call: 156 to 159 ns;
- one `clock_gettime` through the vDSO: 17.6 to 18.2 ns;
- one `System.nanoTime()` in a Java loop of 1,000,000: 19 ns.

There is a catch for tools. The vDSO calls never reach the kernel, so strace does not see them, and seccomp does not filter them. The manual page says both. A trace of the Java loop of 1,000,000 clock reads counted 3 `clock_gettime` system calls, from the start of the JVM. If you count clock reads with strace, you count almost none.

The limit: the vDSO works only for answers that the kernel can put in a page ahead of time. A read of a file, a send on a socket and a new thread each still need a real system call.

Next action: run the box, and compare the strace count with the 1,000,000 calls of the loop."""

FIG5 = figure(
    "A clock read through the vDSO costs about a ninth of a trap",
    "Nanoseconds for one call, the mean of 1,000,000 calls in the lab box.",
    bars([("getpid (trap)", 157, "157 ns", "stone"), ("clock_gettime (vDSO)", 18, "18 ns", "butter"),
          ("System.nanoTime()", 19, "19 ns", "sky")], 170,
         "Bars: getpid system call 157 ns, clock_gettime through the vDSO 18 ns, System.nanoTime 19 ns.", 1),
    bars([("getpid (trap)", 157, "157 ns", "stone"), ("clock_gettime (vDSO)", 18, "18 ns", "butter"),
          ("System.nanoTime()", 19, "19 ns", "sky")], 170,
         "Bars: getpid 157 ns, clock_gettime vDSO 18 ns, nanoTime 19 ns.", 1, wide=False),
    "The middle run of three on the test Mac. The times change with the load of the computer.")

TRY5 = sh("in the lab box", """
gcc -O2 -o /tmp/cost os/c/l01/cost.c && /tmp/cost
java -cp /tmp/out sfz.os.l01.demo.NanoLoop
strace -f -c -e trace=clock_gettime java -cp /tmp/out sfz.os.l01.demo.NanoLoop 2>&1 | grep -v attached
grep -E 'vdso|vvar' /proc/self/maps
""")

BOX = "From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`."

# ------------------------------------------------------------------ the record
L = {
 "id": "os-01",
 "format": 2,
 "title": "What a kernel does: system calls and user mode",
 "minutes": 65,
 "goal": "By the end, you can read an strace trace of a JVM and follow one system call into the kernel and back. You can also name the calls that never reach the kernel.",
 "before": [
  {"id": "net-06", "idea": "A socket is a file descriptor, and each `sendto` or `recvfrom` is a request to the kernel."},
  {"id": "found-02", "idea": "A small cost that occurs on each request adds up, and the total shows in the latency."}
 ],
 "warmup": {
  "q": "A Java program prints one line, `hello from the JVM`, and exits. In the lab box, about how many system calls does it make from start to exit?",
  "options": ["1: the one `write` of the line",
              "About 30, as a small C program",
              "About 1,400",
              "About 100,000: one for each step of the program"],
  "answer": 2,
  "why": "On the test Mac, `strace -f -c` counted 1,424, 1,428 and 1,448 in three runs. A C hello world made 28. The JVM maps memory, loads its code and starts about 20 threads before `main`. The print itself is one `write`. Plain steps, such as an addition, run on the CPU with no system call."
 },
 "sections": [
  {"h": "Programs run in user mode and ask the kernel", "body": S0, "figure": FIG0,
   "refs": [{"title": "strace(1) manual page", "url": MAN + "man1/strace.1.html", "kind": "docs"}],
   "try": {"title": "Watch a call succeed, then fail", "minutes": 3,
    "steps": [BOX, "Run the box. strace and `cat` write to the same terminal, so their lines mix.",
              "Find the two `openat` lines for `/etc/hostname` and `/etc/nope`, and compare their results."],
    "code": TRY0,
    "expect": "Trimmed to the lines of the two files:\n\n```text\nopenat(AT_FDCWD, \"/etc/hostname\", O_RDONLY) = 3\nread(3, \"box\\n\", 131072)                = 4\nbox\nwrite(1, \"box\\n\", 4)                    = 4\nread(3, \"\", 131072)                     = 0\nopenat(AT_FDCWD, \"/etc/nope\", O_RDONLY) = -1 ENOENT (No such file or directory)\nwrite(2, \"cat: \", 5cat: )                    = 5\n...\n+++ exited with 1 +++\n```\n\nThe first `openat` returns 3, and the `read` calls use it. A `read` that returns 0 is the end of the file. The second `openat` returns -1 with `ENOENT`, so `cat` writes to file descriptor 2 and exits with status 1."}},
  {"h": "Count the calls of four small programs", "body": S1, "figure": FIG1,
   "refs": [{"title": "strace(1) manual page: -c, -f and -S", "url": MAN + "man1/strace.1.html", "kind": "docs"}],
   "try": {"title": "Count system calls for four programs", "minutes": 4,
    "steps": ["In the lab box, write your guess for each of the four totals.",
              "Run the box. The C program is `os/c/l01/hello.c`, and the Java program is `Hello.java` of the lab.",
              "Compare the top three calls of the JVM with the part above."],
    "code": TRY1,
    "expect": "Totals of about 26, 28, 14 and 1,430. On the test Mac:\n\n```text\n100.00    0.000000           0        27         1 total\n100.00    0.000000           0        28         1 total\n100.00    0.000000           0        14           total\nhello from the JVM\n% time     seconds  usecs/call     calls    errors syscall\n------ ----------- ----------- --------- --------- ------------------\n  2.40    0.004017          14       276           mmap\n 89.29    0.149148         629       237        32 futex\n  1.67    0.002792          12       217           mprotect\n  1.76    0.002933          20       141           rt_sigprocmask\n  0.52    0.000873          12        68        17 openat\n100.00    0.167040         116      1428        75 total\n```\n\nThe counts move by a few calls between runs. The times change with the load of the computer."}},
  {"h": "The trap: how one write crosses into the kernel and back", "body": S2, "figure": FIG2,
   "refs": [{"title": "syscall(2): the calling convention of each CPU family", "url": MAN + "man2/syscall.2.html", "kind": "docs"},
            {"title": "OSTEP chapter 6: Limited Direct Execution", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf", "kind": "read"}],
   "try": {"title": "Fill in the registers of one write", "minutes": 3,
    "steps": ["Copy the box to paper.", "Fill in each value for `write(1, \"ok\\n\", 3)` on arm64.",
              "Check your answers against the steps of the part."],
    "code": TRY2,
    "expect": "`x8` = 64, `x0` = 1, `x1` = the address of the 3 bytes, `x2` = 3. The mode is EL0 before `svc` and EL1 after it. After `eret`, `x0` = 3."}},
  {"h": "Read a JVM trace: the launcher thread waits", "body": S3, "figure": FIG3,
   "try": {"title": "Find the thread that printed the line", "minutes": 4,
    "steps": ["In the lab box, run the `javac` line of the second box again if the box is new.",
              "Run the box below.", "Write the TID of the first line and the TID of the `write`. Are they the same?"],
    "code": TRY3,
    "expect": "The TIDs change in each run. On the test Mac:\n\n```text\nhello from the JVM\n172   execve(\"/opt/java/openjdk/bin/java\", [\"java\", \"-cp\", \"/tmp/out\", \"sfz.os.l01.demo.Hello\"], 0xffffed52acd0 /* 13 vars */) = 0\n20\n173   write(1, \"hello from the JVM\\n\", 19) = 19\n     30 = -1 EAGAIN\n     23 = -1 ENOENT\n     15 = -1 EINVAL\n      3 = -1 ENOTTY\n      1 = -1 ENOSYS\n      1 = -1 EEXIST\n```\n\nThread 173 wrote the line, not 172, whose TID is the process ID."}},
  {"h": "seccomp: a filter in front of the system calls", "body": S4, "figure": FIG4,
   "refs": [{"title": "Docker docs: Seccomp security profiles", "url": "https://docs.docker.com/engine/security/seccomp/", "kind": "docs"},
            {"title": "The default seccomp profile of Docker (moby/profiles)", "url": "https://github.com/moby/profiles/blob/main/seccomp/default.json", "kind": "read"},
            {"title": "seccomp(2) manual page", "url": MAN + "man2/seccomp.2.html", "kind": "docs"}],
   "try": {"title": "The same JVM, with and without the filter", "minutes": 4,
    "steps": ["In the lab box, run the first two lines. Keep the count.",
              "Leave the box with `exit`, and start `box-priv` from the `labs` folder.",
              "In `box-priv`, run the rest of the box, and compare the counts."],
    "code": TRY4,
    "expect": "```text\nSeccomp:\t2\nSeccomp_filters:\t1\n1\n```\n\nThen in `box-priv`:\n\n```text\nhello from the JVM\n20\n0\nSeccomp:\t0\n```\n\nIn `box`, one `clone3` failed and 20 `clone` calls followed. In `box-priv`, each thread started with `clone3`."}},
  {"h": "The vDSO: clock reads with no trap", "body": S5, "figure": FIG5,
   "refs": [{"title": "vdso(7) manual page", "url": MAN + "man7/vdso.7.html", "kind": "docs"}],
   "try": {"title": "Time a trap, then watch the vDSO hide", "minutes": 4,
    "steps": ["In the lab box, guess how many `clock_gettime` system calls strace counts for 1,000,000 `System.nanoTime()` calls.",
              "Run the box. `cost.c` times 1,000,000 `getpid` calls and 1,000,000 vDSO clock reads.",
              "Find the `[vdso]` and `[vvar]` lines of the memory map."],
    "code": TRY5,
    "expect": "On the test Mac:\n\n```text\ngetpid (system call):    157.3 ns per call\nclock_gettime (vDSO):     18.2 ns per call\n1,000,000 nanoTime() calls in 19 ms (19 ns each), checksum 2\n1,000,000 nanoTime() calls in 20 ms (20 ns each), checksum 0\n% time     seconds  usecs/call     calls    errors syscall\n------ ----------- ----------- --------- --------- ----------------\n100.00    0.000090          30         3           clock_gettime\n------ ----------- ----------- --------- --------- ----------------\n100.00    0.000090          30         3           total\nffff96e45000-ffff96e47000 r--p 00000000 00:00 0                          [vvar]\nffff96e47000-ffff96e49000 r-xp 00000000 00:00 0                          [vdso]\n```\n\n1,000,000 clock reads, and strace counted 3. Your times and addresses can be different."}}
 ],
 "analogy": "A bank keeps the money in a vault, and a customer cannot go in. The customer fills in a slip with a form number, pushes it under the glass, and a teller checks it and does the work. The vault is the hardware, the teller is the kernel, and the slip is a system call with a form number. A guard who turns away some form numbers is seccomp. The board of exchange rates on the wall is the vDSO: you read it, and you do not queue. The picture breaks on time: a teller takes minutes, and a system call takes about 157 ns on your own CPU.",
 "in_your_world": "You meet system calls when a Java service is slow and the profiler shows nothing: run `strace -f -c -p <pid>` for 10 seconds and read the top calls. Many `write` calls of a few bytes point at a logger with no buffer. Many `futex` calls point at threads that wait for a lock. A service that looks stuck under `strace -p` with no `-f` is frequently fine. In a container, an `EPERM` or `ENOSYS` from a call that works on your laptop points at the seccomp profile.",
 "mistake": "The usual mistake is to attach strace to a JVM with no `-f`. You see one `futex` line, and you decide that the service hangs. That thread is the launcher, and it waits for the end of the program. Add `-f`, and strace follows each thread.",
 "compare": {
  "title": "The same JVM start, with and without Docker's seccomp filter",
  "a": {"label": "box (Docker's default filter)", "lang": "text", "title": "strace -f, lab box",
        "src": "172   clone3({flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|...}, 88) = -1 ENOSYS (Function not implemented)\n172   clone(child_stack=0xffff824eea60, flags=CLONE_VM|...|CLONE_THREAD|..., parent_tid=[173], ...) = 173\n\n$ grep -c 'clone3(' /tmp/t.txt\n1\n$ grep -c 'clone(' /tmp/t.txt\n20\n$ grep Seccomp: /proc/self/status\nSeccomp:\t2"},
  "b": {"label": "box-priv (no filter)", "lang": "text", "title": "strace -f, privileged box",
        "src": "38    clone3({flags=CLONE_VM|CLONE_FS|CLONE_FILES|CLONE_SIGHAND|CLONE_THREAD|...}, ...)\n\n$ grep -c 'clone3(' /tmp/t.txt\n20\n$ grep -c 'clone(' /tmp/t.txt\n0\n$ grep Seccomp: /proc/self/status\nSeccomp:\t0"},
  "note": "Same kernel (Linux 6.12), same JDK 25, same program. In `box`, seccomp answers `clone3` with error 38, `ENOSYS`, and glibc starts each thread with `clone`. In `box-priv` no filter runs, and `clone3` works. Long lines are cut."
 },
 "worked": {
  "title": "Read a JVM start-up from its trace",
  "steps": [
   {"say": "Start with the shape of the trace: the number of threads and the first call. These numbers come from the trace of the lab, `hello-jvm.strace.txt`, which was taken in the lab box.", "lang": "bash",
    "code": "awk '{print $1}' hello-jvm.strace.txt | sort -u | wc -l\n# 21\nhead -1 hello-jvm.strace.txt\n# 143   execve(\"/opt/java/openjdk/bin/java\", [\"java\", \"-cp\", \"/tmp/out\", \"sfz.os.l01.demo.Hello\"], ...) = 0"},
   {"say": "Group the failures by error name. A healthy JVM start has a tail of failures. The lab test checks 29 `EAGAIN`, 23 `ENOENT` and 1 `ENOSYS` in this file.", "lang": "bash",
    "code": "grep -o '= -1 E[A-Z]*' hello-jvm.strace.txt | sort | uniq -c | sort -rn\n#   29 = -1 EAGAIN\n#   23 = -1 ENOENT\n#   ..."},
   {"say": "Find the thread starts. A start is a `clone` or `clone3` with `CLONE_THREAD` that returned a positive number. When another thread prints during a call, strace cuts the call into an `<unfinished ...>` line and a `resumed` line. So the result can be far from the flags. A `grep` misses that. The lab parser joins the two halves.", "lang": "text",
    "code": "144   clone(child_stack=0xffff890c3a60, flags=CLONE_VM|...|CLONE_THREAD|... <unfinished ...>\n145   rseq(0xffff890c48c0, 0x20, 0, 0xd428bc00 <unfinished ...>\n144   <... clone resumed>, parent_tid=[145], tls=0xffff890c48e0, child_tidptr=0xffff890c4270) = 145"}
  ]
 },
 "lab": {
  "title": "Build an strace log analyzer",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l01/StraceParser.kt",
            "labs/os/src/main/kotlin/sfz/os/l01/StraceReport.kt",
            "labs/os/src/test/resources/sfz/os/l01/hello-jvm.strace.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed with `NotImplementedError`.",
   "Open `hello-jvm.strace.txt`, a real `strace -f` trace of the hello world. Find one `<unfinished ...>` line and its `resumed` line.",
   "Write `StraceParser.parseResult` and then `StraceParser.parse` from their KDoc. Keep each unfinished half in a map by TID.",
   "Write the four methods of `StraceReport`. Each one is a `filter` and then a `groupingBy` or a `map`.",
   "Run the tests until all 10 pass. They check 1,453 calls, `mmap` first, 20 threads, one `ENOSYS` and 51 opened files."
  ],
  "hints": [
   "`groupingBy { it.name }.eachCount()` gives the counts. Sort the entries with `sortedByDescending { it.value }`, and keep the order with `associate`.",
   "For a hexadecimal result, `removePrefix(\"0x\").toULong(16).toLong()` reads each 64-bit value. `toLong(16)` fails above `Long.MAX_VALUE`.",
   "A `clone` without `CLONE_THREAD` makes a process, not a thread. One test gives you such a line from a small shell."
  ],
  "done_when": "All 10 tests in `StraceTest` pass."
 },
 "drill": {
  "title": "The trap, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write the steps from the moment your code calls `write(1, buf, 3)` until it gets 3 back. Name the CPU mode at each step, and the register that holds the call number on arm64. Then compare with the answer.",
  "answer": {"lang": "text", "src": "1. EL0: your code calls write() of the C library, a plain function call\n2. EL0: the wrapper puts 64 in x8 and the inputs in x0, x1, x2\n3. svc #0: the CPU saves the program counter, switches EL0 -> EL1,\n   and jumps to the entry point of the kernel\n4. EL1: the kernel finds entry 64 in its table, checks fd 1 and the\n   buffer address, and copies 3 bytes\n5. EL1: the kernel puts the result in x0 (3, or a negative error number)\n6. eret: back to EL0, at the instruction after svc\n7. EL0: the wrapper returns 3 (or -1, and sets errno)"}
 },
 "recap": [
  "A program runs in user mode and asks the kernel for each file, byte of output, memory region and thread, and strace shows each request.",
  "A Java hello world made about 1,430 system calls in the lab box, and a C hello world made 28.",
  "On arm64, `svc #0` traps into the kernel with the call number in `x8`, and `eret` comes back with the result in `x0`.",
  "Trace a JVM with `strace -f`, because the launcher thread only waits and another thread does the work.",
  "seccomp filters system calls by number and argument values, and Docker answers `clone3` with `ENOSYS` so that glibc uses `clone`.",
  "The vDSO answers clock reads in user mode in about 18 ns, and strace and seccomp never see those calls."
 ],
 "quiz": [
  {"q": "A payment service writes one log line for each payment with one `write` call, at 20,000 lines a second. Which change cuts the number of system calls the most?",
   "options": ["Write shorter lines", "Collect lines in a buffer and write 8 KB at a time",
               "Write the lines to standard error", "Run the service on a host with more CPUs"],
   "answer": 1,
   "why": "Each `write` is one trap, whatever its size. With lines of 80 bytes, a buffer of 8 KB holds about 100 lines, so the traps fall about 100 times. Shorter lines send fewer bytes through the same number of calls. Standard error is file descriptor 2, so the count stays the same. More CPUs do not change the calls that the code makes.",
   "from": "found-02"},
  {"q": "`strace -f -c` on a program that calls `System.currentTimeMillis()` 5,000,000 times shows `clock_gettime` only 4 times. Why?",
   "options": ["strace misses calls when a program runs fast", "The JIT compiler removed the calls",
               "`currentTimeMillis` caches the time and reads it 4 times", "The vDSO answers the reads in user mode"],
   "answer": 3,
   "why": "The C library answers `clock_gettime` from the vDSO, inside the process. So the kernel never sees those reads. strace stops the program at each call that enters the kernel, so it does not miss them. The JIT cannot remove a call whose result the program uses."},
  {"q": "A trace of a service that starts normally shows `openat(AT_FDCWD, \"/etc/cafe/override.yaml\", O_RDONLY) = -1 ENOENT`. What does the line tell you?",
   "options": ["The service looked for an optional file that is not there", "The service crashed while it read its settings",
               "seccomp blocked the call", "The disk has an error"],
   "answer": 0,
   "why": "`ENOENT` means that no such file exists. Programs look for optional files frequently: the JVM start in the lab box had 23 `ENOENT` results. A seccomp block in Docker gives `EPERM` or `ENOSYS`. A service that crashed does not then start normally."},
  {"q": "What stops a program in user mode from sending commands to the disk directly?",
   "options": ["The C library refuses to send them", "The CPU refuses privileged instructions in user mode",
               "strace watches each program", "The JVM checks each instruction"],
   "answer": 1,
   "why": "In user mode the CPU refuses the instructions that drive devices or change the memory map. Library code runs with the rights of its caller. So a program can skip the library. strace is a tool that you start, and it does not run all the time. A C program has no JVM."},
  {"q": "A JVM in a container fails at start with each thread start refused, after a change of the seccomp profile. The new profile answers `clone3` with `EPERM`. Why does this break the JVM, when `ENOSYS` did not?",
   "options": ["EPERM also blocks `clone`", "The JVM retries `clone3` until a timeout",
               "glibc falls back to `clone` only on `ENOSYS`", "EPERM stops the whole process"],
   "answer": 2,
   "why": "glibc tries `clone3` first and uses `clone` only when `clone3` looks missing, which is `ENOSYS`. With `EPERM`, glibc reports the failure, and the thread start fails. That is why the Docker profile uses the error number 38."}
 ],
 "terms": [
  {"term": "Kernel", "plain": "The one program that runs in kernel mode. It owns the hardware and the memory of each process."},
  {"term": "User mode and kernel mode", "plain": "The two modes of the CPU. User mode (EL0 on arm64) refuses privileged instructions; kernel mode (EL1) runs them."},
  {"term": "System call", "plain": "A numbered request from a program to the kernel, such as `openat`, `write`, `mmap` or `clone`."},
  {"term": "Trap", "plain": "The switch from user mode into the kernel at a fixed entry point, caused by `svc` on arm64 or `syscall` on x86-64."},
  {"term": "File descriptor", "plain": "A small number that names an open file or socket in a process. 0, 1 and 2 are the input, output and error streams."},
  {"term": "errno", "plain": "The variable where the C library puts the error number of the last failed call, such as `ENOENT`."},
  {"term": "seccomp", "plain": "A filter that the kernel runs on each system call of a process. It can allow a call or answer it with an error."},
  {"term": "vDSO", "plain": "A small library that the kernel maps into each process, so that clock reads run with no trap."}
 ],
 "explain_back": {
  "prompt": "A teammate ran `strace -f -c` on a service for 10 seconds. It showed 300,000 `write` calls and almost no `clock_gettime`, but the code reads the clock for each request. Explain the two numbers, and say what you change.",
  "answer": "Each `write` is a trap into the kernel, about 157 ns on the test Mac. 300,000 calls in 10 seconds is one call for each log line, so the logger has no buffer. With lines of 80 bytes, a buffer of 8 KB cuts the calls about 100 times. The clock reads are missing because `clock_gettime` goes to the vDSO, which reads the time from a page in user mode. strace sees only calls that enter the kernel. The clock reads cost about 18 ns, so I leave them."
 },
 "deeper": {
  "minutes": 10,
  "body": "The timer interrupt gives the CPU back to the kernel when a program never makes a system call. The lab box kernel has `CONFIG_HZ=1000`, so the timer fires 1,000 times a second on each busy CPU. The lesson on CPU scheduling shows what the kernel does with that moment.\n\nMany system calls cost more than `getpid`, because the kernel does real work. A `read` of a file copies bytes, and `mmap` changes the page tables. The 157 ns of the trap is the floor, not the average.\n\nA seccomp filter is a small BPF program that the kernel runs at the trap. It reads the call number, the CPU family, the address of the instruction and six argument values. It cannot follow a pointer, so it cannot check a path. Rules about paths need AppArmor or SELinux. The lesson on containers shows the namespaces that the `clone` flags of the Docker profile protect."
 },
 "sources": [
  {"title": "Arpaci-Dusseau, OSTEP chapter 6: Mechanism: Limited Direct Execution", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf"},
  {"title": "syscall(2), Linux manual page", "url": MAN + "man2/syscall.2.html"},
  {"title": "strace(1), Linux manual page", "url": MAN + "man1/strace.1.html"},
  {"title": "vdso(7), Linux manual page", "url": MAN + "man7/vdso.7.html"},
  {"title": "Docker docs: Seccomp security profiles", "url": "https://docs.docker.com/engine/security/seccomp/"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/os01_stage.py)
from os01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
