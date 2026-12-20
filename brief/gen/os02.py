"""Lesson os-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os02.py

The running example: a payment service on the JVM that starts other programs and must stop cleanly, and the
50-line shell `tinysh.c` of the lab. The Linux runs are in the lab box (Linux 6.12 on arm64, in Docker on the test
Mac, an Apple M2 Max). Each number and each output comes from a run in this session or from a source that the text
names. The runs are listed in brief/retrofit/os-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

read = lambda p: (ROOT / p).read_text()
MAN = "https://man7.org/linux/man-pages/"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def c_block(path, start, end):
    """Lines start..end (1-based, inclusive) of a C file of the lab."""
    lines = read(path).splitlines()[start - 1:end]
    return "\n".join(lines) + "\n"


BOX = "From the `labs` folder, start the lab box: `docker compose -f env/labbox.yml run --rm box`."

# ------------------------------------------------------------------ part 1
S0 = """Read `/proc/<pid>/status`, and you see the record that the kernel keeps for one running program. A running program and that record together are a process.

The record answers the questions that the kernel must answer at each moment. Which memory belongs to the program? Which files does it have open? Who started it? Does it run now, or does it wait? Linux keeps it in a structure called `task_struct`, one for each task.

Each process has a number, its PID, and the PID of the process that started it, its parent, the PPID. Each process except the first has a parent, so the processes make a tree with PID 1 at the root.

In the lab box on the test Mac, `head -9 /proc/self/status` printed the record of `head` itself:

```text
Name:	head
State:	R (running)
Tgid:	7
Pid:	7
PPid:	1
```

`PPid: 1` says that the shell of the box, PID 1, started `head`. `Tgid` is the thread group, and the lesson on threads opens it.

The state is one letter in the `STAT` column of `ps`:

- `R`: it runs, or it can run when a CPU is free.
- `S`: it sleeps until an event, such as a timer, data on a socket or the end of a child.
- `D`: it sleeps and cannot be interrupted, usually for a disk.
- `T`: it is stopped.
- `Z`: it is a zombie. It ended, and its parent did not collect its status yet.

In the box, `sleep 100 &` showed `State: S (sleeping)`. A sleeping process uses no CPU time.

Each process takes the same path. A parent makes it with `fork`. It loads its program with `exec`. It ends with `exit`. Its parent collects the end with `wait`. The parts below follow that path, and then the signals that end it.

Next action: start the lab box, and read your own record with the box below."""


def anatomy(wide):
    rows = [("Name: head", "sky", "the program", "the command"),
            ("State: R (running)", "mint", "the state", "R, S, D, T or Z"),
            ("Pid: 7", "stone", "its number", "the PID"),
            ("PPid: 1", "acc", "its parent", "from PID 1")]
    label = ("Four lines of /proc/self/status: Name head, State R running, Pid 7, and PPid 1, which says that PID 1 "
             "started the process.")
    if wide:
        s = Svg(700, 140, label)
        widths, gap = [130, 190, 100, 110], 26
        x = (700 - sum(widths) - gap * 3) / 2
        for (t, hue, a, b), w in zip(rows, widths):
            s.card(x, 18, w, 44, t, hue, "code")
            s.text(x + w / 2, 90, a, "lbl")
            s.text(x + w / 2, 110, b, "cap sm mute")
            x += w + gap
        return s.svg()
    s = Svg(340, 4 * 56 + 16, label)
    for i, (t, hue, a, b) in enumerate(rows):
        y = 12 + i * 56
        s.card(30, y, 176, 44, t, hue, "code")
        s.text(218, y + 19, a, "lbl", "start")
        s.text(218, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG0 = figure(
    "The record of each process names its parent",
    "Four lines of `/proc/self/status` from the lab box. A card is one field of the record.",
    anatomy(True), anatomy(False),
    "From the run of the box on the test Mac. Your PID can be different.")

TRY0 = sh("in the lab box", """
head -9 /proc/self/status
ps -o pid,ppid,stat,cmd
sleep 100 &
grep -E '^(State|PPid)' /proc/$!/status
kill $!
""")

# ------------------------------------------------------------------ part 2 (the video "fork-exec" sits here)
TINY = "labs/os/c/l02/tinysh.c"
S1 = """A shell starts a program with three system calls. `fork` copies the shell, `execve` replaces the program in the copy, and `wait` collects the end.

Why two calls to start one program, and not one `spawn`? Think of `ls os > /tmp/listing.txt`. The output of `ls` must go to a file. With one `spawn` call, the call needs a setting for the output, then for the input, a pipe, the folder, the environment and the limits. Unix split the job in two, and your own code runs in the gap.

- `fork()` makes a copy of the calling process. The child gets a new PID, and a copy of the memory, the open files and the signal handlers. The parent gets the PID of the child as the result, and the child gets 0.
- `execve()` throws away the code and the memory of the process and loads a new program from disk. The PID, the parent and the open files stay. A good `execve` never returns.
- `wait()` puts the parent to sleep until a child ends, and gives it the exit status. On Linux the call is `wait4`.

In the gap, the child still runs the code of the shell. It opens the file and puts it on file descriptor 1. Then it runs `execve`. `ls` writes to descriptor 1, as always, and never knows that a file is there.

The trace in the box showed the order on the test Mac. Shell 28 made child 29 with `clone(..., flags=...|SIGCHLD)`, which is `fork` in glibc. Child 29 opened `/tmp/listing.txt` as descriptor 3 and ran `dup3(3, 1, 0)`. Then it ran `execve("/usr/bin/ls", ...)`. The shell slept in `wait4` until it returned 29 with status 0. arm64 has no `fork` and no `dup2` system call, so glibc uses `clone` and `dup3`.

If `execve` fails, the code after it runs. `tinysh` exits with 127 there, the code that real shells give for "command not found". `nosuchcmd` gave status 127 in the box.

Copying all the memory of a big process sounds slow. The kernel shares the pages and copies a page only when one side writes to it. The lesson on copy-on-write shows that.

Next action: run the box, and find the `dup3` line between `clone` and `execve`."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: shell 28 calls clone, and the kernel returns child 29. The shell sleeps in wait4. "
        "Child 29 opens /tmp/listing.txt as descriptor 3, runs dup3 3 to 1, then execve of /usr/bin/ls, and exits with 0. "
        "The kernel sends SIGCHLD, and wait4 returns 29 with status 0.",
        [(("Shell (PID 28)", "Shell 28"), "sky"), ("Kernel", "stone"), (("Child (PID 29)", "Child 29"), "mint")],
        [("call", 0, 1, ("clone (fork)", "clone")),
         ("reply", 1, 0, ("child 29", "29")),
         ("call", 0, 1, ("wait4(29): sleep", "wait4")),
         ("call", 2, 1, ("openat listing.txt", "openat")),
         ("call*", 2, 1, ("dup3(3, 1)", "dup3(3,1)")),
         ("call", 2, 1, ("execve /usr/bin/ls", "execve ls")),
         ("note", 2, ("ls writes to fd 1", "writes fd 1"), "mint", ("exits with 0", "exit 0")),
         ("reply", 1, 0, ("SIGCHLD, 29, status 0", "29, status 0"))], wide=wide)


FIG1 = figure(
    "The child points descriptor 1 at the file between fork and exec",
    "The system calls of `ls os > /tmp/listing.txt` in `tinysh`, from the top to the bottom.",
    fig1(True), fig1(False),
    "From `strace -f` of `tinysh` in the lab box on the test Mac. The PIDs change in each run.")

TRY1 = sh("in the lab box", """
gcc -O2 -o /tmp/tinysh os/c/l02/tinysh.c
printf 'echo hello from a child\\nls /nope\\nnosuchcmd\\nls os > /tmp/listing.txt\\ncat /tmp/listing.txt\\nexit\\n' | /tmp/tinysh
printf 'ls os > /tmp/listing.txt\\nexit\\n' | strace -f -o /tmp/sh.txt -e trace=clone,openat,dup3,execve,wait4 /tmp/tinysh
grep -v -e ENOENT -e '\\.so' /tmp/sh.txt
""")

# ------------------------------------------------------------------ part 3
S2 = """When a process ends, the kernel frees its memory and closes its files at once. It keeps a small record with the PID and the exit status. The process is then a zombie, until its parent calls `wait`.

Why keep anything? The parent must learn how the child ended. The shell needs it for `$?`, and a build tool needs it to stop at the first failed step. The child can end long before the parent asks. So the status waits in the zombie.

When the parent calls `wait`, the kernel gives it the status and deletes the record. That step is called reaping.

`ps` shows a zombie as `Z` and `<defunct>`. It uses no CPU time and almost no memory. You cannot kill it, because it is already dead. But it keeps its PID.

The kernel tells the parent with the signal `SIGCHLD`. A shell or a JVM reacts with `wait`. A parent that never waits collects zombies.

In the box, `zombie.c` lets its child exit with status 7 at once, and waits 10 seconds before it reaps. On the test Mac, `ps` showed `43 41 Z [zombie] <defunct>` for those 10 seconds. Then the parent printed `parent reaped 43, exit status 7`, and the line was gone.

Now the other order. If the parent dies first, the child is an orphan. It keeps on, and the kernel gives it a new parent. That is PID 1 of its PID namespace, or the nearest ancestor that asked to be a subreaper. The `pid_namespaces(7)` manual page gives this rule. In the box, `orphan.c` printed `child 48: my parent is 47`, and after its parent exited, `child 48: my parent is now 1`.

The new parent then must reap the orphan when it ends. On a normal Linux host, PID 1 is systemd, and it does. In the lab box, PID 1 is bash, and bash waits for each child. In a container that runs your JVM, PID 1 is the JVM. The next part shows what that does.

Next action: run the box, and read the PPID of the zombie and of the orphan."""


def fig2(wide):
    return flow("Flow of one child process in three states: it runs; after exit it is a zombie that keeps its PID and "
                "exit status; after its parent calls wait, it is reaped and the PID is free.",
                [("Running", ("PID 43, state S or R", "PID 43, S or R"), "mint"),
                 ("Zombie (Z)", ("keeps PID and status 7", "keeps PID, status 7"), "acc"),
                 ("Reaped", ("parent called wait", "after wait"), "stone")], wide=wide)


FIG2 = figure(
    "A dead child keeps its PID until its parent calls wait",
    "The states of the child of `zombie.c`, from left to right.",
    fig2(True), fig2(False),
    "From the run of the box on the test Mac: 10 seconds as a zombie, then reaped with exit status 7.")

TRY2 = sh("in the lab box", """
gcc -O2 -o /tmp/zombie os/c/l02/zombie.c
gcc -O2 -o /tmp/orphan os/c/l02/orphan.c
/tmp/zombie 10 &
sleep 1; ps -o pid,ppid,stat,cmd
sleep 10; ps -o pid,ppid,stat,cmd
/tmp/orphan
""")

# ------------------------------------------------------------------ part 4
ORPH = "labs/os/src/demo/java/sfz/os/l02/demo/Orphaner.java"
S3 = """Give a container a real init process with `docker run --init`, when its JVM starts other programs. A JVM as PID 1 reaps only the children that it started itself.

`Orphaner.java` plays a payment service that runs a small script for each receipt. The script is `sh -c 'sleep 1 & exit 0'`: the shell starts `sleep` in the background and exits at once. So each `sleep` is an orphan, and the kernel gives it to PID 1. The JVM waits for the `sh` that it started, and it knows nothing about the `sleep`.

On the test Mac, with the JVM as PID 1 and 5 rounds, `ps` showed 5 lines of `Z [sleep] <defunct>` with PPID 1. Two runs gave the same 5. With `--init`, PID 1 was `/sbin/docker-init`, the JVM was PID 7, and no zombie was left. The small init process reaps each orphan that comes to it.

Why does it matter? Each zombie holds a PID, and a container can have a limit on its PIDs. A service that leaves one zombie for each receipt reaches that limit some day, and then it cannot start a process or a thread. The lesson on threads measures that limit.

PID 1 has a second job: signals. The `pid_namespaces(7)` page says that the init process of a namespace gets only the signals for which it has a handler. `SIGKILL` and `SIGSTOP` from outside are the exceptions. When PID 1 dies, the kernel kills each other process of the namespace with `SIGKILL`.

The worked example below shows the cost. With `sh -c "...; java ..."` as PID 1, `docker stop -t 3` waited 3.12 seconds, and the exit code was 137. `sh` had no handler for `SIGTERM`, so the signal did not arrive, and the JVM died with no shutdown hook. With `exec java`, the JVM was PID 1, the hook ran, and the stop took 0.12 seconds.

So check two things in each Dockerfile. Is the JVM PID 1, or is a shell in front of it? Does anything reap the orphans?

Next action: run the box from the `labs` folder on your Mac, with and without `--init`."""


def p1_panel(init):
    def draw(s, x, y):
        cx = x + 160
        if init:
            s.card(cx - 100, y + 4, 200, 34, "PID 1: docker-init", "acc")
            s.line(cx, y + 42, cx, y + 68, "ln-b")
            s.card(cx - 90, y + 72, 180, 34, "PID 7: java", "sky")
            s.text(cx, y + 136, "orphans reaped: 0 zombies", "cap mute")
        else:
            s.card(cx - 90, y + 4, 180, 34, "PID 1: java", "sky")
            for i in range(5):
                zx = x + 60 + i * 41
                s.line(cx, y + 42, zx + 18, y + 68, "ln-b")
                s.card(zx, y + 72, 36, 34, "Z", "stone")
            s.text(cx, y + 136, "5 zombies of sleep", "cap mute")
    return draw


def fig3(wide):
    return compare("Two panels. With the JVM as PID 1, five sleep orphans stay as zombies under it. With docker-init as "
                   "PID 1 and the JVM as PID 7, the orphans are reaped and no zombie is left.", 146,
                   ("JVM as PID 1", p1_panel(False)), ("docker run --init", p1_panel(True)), wide=wide)


FIG3 = figure(
    "With --init, a small PID 1 reaps the orphans that the JVM leaves",
    "The process tree of the container after 5 rounds of `Orphaner`. A dotted line goes from a process to its parent.",
    fig3(True), fig3(False),
    "From `ps` inside the two containers on the test Mac. The JVM waits only for the `sh` processes that it started.")

TRY3 = sh("on your Mac, in labs/", """
docker run --rm -v "$PWD":/labs -w /labs sfz-labbox:1 \\
  java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5
docker run --rm --init -v "$PWD":/labs -w /labs sfz-labbox:1 \\
  java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5
""")
TRY3["file"] = ORPH

# ------------------------------------------------------------------ part 5
S4 = """Stop a service with `SIGTERM` first, and use `SIGKILL` only when the service does not stop. `SIGTERM` asks the program to stop. `SIGKILL` ends it, and the program has no say.

A signal is a small numbered message that the kernel delivers to a process. The kernel sends some itself, such as `SIGCHLD` when a child ends. Another process sends one with the `kill` system call, which sends any signal, despite its name. `kill -l` in the box gave the numbers: 1 `HUP`, 2 `INT`, 9 `KILL`, 15 `TERM`, 17 `CHLD` and 19 `STOP`.

For each signal, a process can take the default action, ignore it, or run a handler. For most signals the default ends the process. A stuck program can catch the stop request and never stop, so two signals cannot be caught, blocked or ignored: `SIGKILL` and `SIGSTOP`.

The JVM has handlers for `SIGTERM`, `SIGINT` and `SIGHUP`. On each, it runs your shutdown hooks, and then it exits. In the box, `GracefulShutdown` showed the difference:

- After `kill -TERM`, the hook printed `shutdown hook: flushed 3 pending ledger entries`, and the exit status was 143.
- After `kill -KILL`, nothing printed, bash reported `Killed`, and the exit status was 137.

Where do 143 and 137 come from? When a signal ends a process, bash shows 128 plus the number of the signal: 137 is 128 + 9. A plain `sh` that sent `SIGTERM` to itself also gave 143. The JVM handles `SIGTERM`, and then it exits with the same 143 by its own choice.

`docker stop` sends `SIGTERM` to PID 1, waits, and then sends `SIGKILL`. The Docker docs give a wait of 10 seconds for Linux containers.

On the test Mac (Docker Engine 29.5.3), the containers had a stop timeout of 1 second. A container that ignored `SIGTERM` stopped after 1.1 seconds with 137. `docker stop -t 10` waited 10.1 seconds. Read your own value with `docker inspect -f '{{.Config.StopTimeout}}' <name>`.

Kubernetes gives a grace period of 30 seconds by default. So a container that ends with 137 got `SIGKILL`. The grace period ended, or the kernel killed it for its memory, as the lesson on the OOM killer shows.

Next action: run the box, and write the two exit statuses before you read them."""


def sig_panel(term):
    def draw(s, x, y):
        cx = x + 160
        s.card(cx - 80, y + 4, 160, 34, "kill -TERM" if term else "kill -KILL", "sky")
        s.line(cx, y + 42, cx, y + 68, "ln", True)
        if term:
            s.card(cx - 90, y + 74, 180, 34, "JVM handler: hooks", "acc")
            s.line(cx, y + 112, cx, y + 138, "ln", True)
            s.card(cx - 90, y + 144, 180, 34, "exit status 143", "mint")
        else:
            s.card(cx - 90, y + 74, 180, 34, "kernel ends it", "stone")
            s.line(cx, y + 112, cx, y + 138, "ln", True)
            s.card(cx - 90, y + 144, 180, 34, "exit status 137", "stone")
    return draw


def fig4(wide):
    return compare("Two panels. kill TERM reaches the JVM handler, which runs the shutdown hooks and exits with 143. "
                   "kill KILL goes to the kernel, which ends the process with no hook, and bash shows 137.", 186,
                   ("SIGTERM: a request", sig_panel(True)), ("SIGKILL: no request", sig_panel(False)), wide=wide)


FIG4 = figure(
    "Only SIGTERM gives the JVM a chance to run its shutdown hooks",
    "The path of each signal to `GracefulShutdown` in the lab box, from the top to the bottom.",
    fig4(True), fig4(False),
    "From the run of the box on the test Mac: 143 with the hook line, 137 with none.")

TRY4 = sh("in the lab box", """
java os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java &
sleep 2; kill -TERM $!; wait $!; echo "exit status: $?"
java os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java &
sleep 2; kill -KILL $!; wait $!; echo "exit status: $?"
""")
TRY4["file"] = "labs/os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java"

# ------------------------------------------------------------------ the record
L = {
 "id": "os-02",
 "format": 2,
 "title": "Processes: fork, exec, wait and signals",
 "minutes": 65,
 "goal": "By the end, you can follow a shell through fork, exec and wait, and explain zombies and orphans. You can also make a JVM in a container stop cleanly.",
 "before": [
  {"id": "os-01", "idea": "A program asks the kernel for each resource with a system call, and `strace -f` shows each call of each thread."},
  {"id": "os-01", "idea": "glibc starts a thread with `clone` and the flag `CLONE_THREAD`."}
 ],
 "warmup": {
  "q": "A JVM in a container ends with exit code 137, and the last line of its shutdown hook is not in the log. What occurred?",
  "options": ["The JVM threw an `OutOfMemoryError` and exited",
              "The JVM got `SIGTERM` and ran its hooks",
              "Something sent `SIGKILL`, and the hooks never ran",
              "The code called `System.exit(137)`"],
  "answer": 2,
  "why": "137 is 128 + 9, and 9 is `SIGKILL`. In the lab box on the test Mac, `kill -KILL` gave 137 and no hook line. `kill -TERM` gave 143 and the hook line. No process can catch `SIGKILL`, so no Java code runs."
 },
 "sections": [
  {"h": "A process is a running program and its record in the kernel", "body": S0, "figure": FIG0,
   "refs": [{"title": "proc_pid_status(5) manual page", "url": MAN + "man5/proc_pid_status.5.html", "kind": "docs"}],
   "try": {"title": "Read the record of a process", "minutes": 3,
    "steps": [BOX, "Before the `grep` line, guess the state of a process that runs `sleep 100`.", "Run the box, and read `State` and `PPid`."],
    "code": TRY0,
    "expect": "On the test Mac:\n\n```text\nName:\thead\nUmask:\t0022\nState:\tR (running)\nTgid:\t7\nNgid:\t0\nPid:\t7\nPPid:\t1\nTracerPid:\t0\nUid:\t0\t0\t0\t0\n  PID  PPID STAT CMD\n    1     0 Ss   bash -s\n    8     1 R    ps -o pid,ppid,stat,cmd\nState:\tS (sleeping)\nPPid:\t1\n```\n\n`head` and `ps` show `R`, because they ran when they read their own record. `sleep` waits for a timer, so it is `S`. PID 1 is the shell of the box. The test run used `bash -s`, so your PID 1 and your PIDs can be different."}},
  {"h": "fork, exec and wait: how a shell starts a program", "body": S1, "figure": FIG1,
   "refs": [{"title": "fork(2) manual page", "url": MAN + "man2/fork.2.html", "kind": "docs"},
            {"title": "execve(2) manual page", "url": MAN + "man2/execve.2.html", "kind": "docs"}],
   "try": {"title": "Run tinysh, then trace it", "minutes": 5,
    "steps": ["In the lab box, read `os/c/l02/tinysh.c`. It has 50 lines.",
              "Run the first two lines of the box. `printf` types the commands for you.",
              "Run the last two lines, and find `clone`, `dup3` and `execve` in the trace."],
    "code": TRY1,
    "expect": "On the test Mac (the PIDs change):\n\n```text\ntinysh$ hello from a child\n[pid 19 exited with status 0]\ntinysh$ ls: cannot access '/nope': No such file or directory\n[pid 20 exited with status 2]\ntinysh$ nosuchcmd: No such file or directory\n[pid 21 exited with status 127]\ntinysh$ [pid 22 exited with status 0]\ntinysh$ build\nbuild.gradle.kts\nc\nsrc\n[pid 23 exited with status 0]\n```\n\nThe trace, trimmed:\n\n```text\n28    clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|CLONE_CHILD_SETTID|SIGCHLD, child_tidptr=0xffffb0b09fb0) = 29\n28    wait4(29,  <unfinished ...>\n29    openat(AT_FDCWD, \"/tmp/listing.txt\", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3\n29    dup3(3, 1, 0)                     = 1\n29    execve(\"/usr/bin/ls\", [\"ls\", \"os\"], 0xffffd02ff758 /* 13 vars */) = 0\n29    +++ exited with 0 +++\n28    <... wait4 resumed>[{WIFEXITED(s) && WEXITSTATUS(s) == 0}], 0, NULL) = 29\n28    --- SIGCHLD {si_signo=SIGCHLD, si_code=CLD_EXITED, si_pid=29, si_uid=0, si_status=0, si_utime=0, si_stime=0} ---\n```\n\nThe file opens in the child, after `clone` and before `execve`."}},
  {"h": "Zombies and orphans: the exit status waits for the parent", "body": S2, "figure": FIG2,
   "refs": [{"title": "wait(2) manual page", "url": MAN + "man2/wait.2.html", "kind": "docs"},
            {"title": "pid_namespaces(7) manual page", "url": MAN + "man7/pid_namespaces.7.html", "kind": "docs"}],
   "try": {"title": "Make a zombie and an orphan", "minutes": 4,
    "steps": ["In the lab box, read `os/c/l02/zombie.c` and `os/c/l02/orphan.c`.",
              "Guess the PPID of the orphan after its parent ends.",
              "Run the box. The second `ps` comes 10 seconds after the first."],
    "code": TRY2,
    "expect": "On the test Mac:\n\n```text\nparent 41 forked child 43; reaping it in 10 s\n  PID  PPID STAT CMD\n    1     0 Ss   bash -s\n   41     1 S    /tmp/zombie 10\n   43    41 Z    [zombie] <defunct>\n   44     1 R    ps -o pid,ppid,stat,cmd\nparent reaped 43, exit status 7\n  PID  PPID STAT CMD\n    1     0 Ss   bash -s\n   46     1 R    ps -o pid,ppid,stat,cmd\nchild 48: my parent is 47\nparent 47: exiting without waiting\nchild 48: my parent is now 1\n```\n\nPID 43 is a zombie for 10 seconds. The orphan gets PID 1, the bash of the box, as its new parent."}},
  {"h": "PID 1 in a container must reap orphans and handle signals", "body": S3, "figure": FIG3,
   "refs": [{"title": "pid_namespaces(7): the init process and signals", "url": MAN + "man7/pid_namespaces.7.html", "kind": "docs"},
            {"title": "Docker docs: docker container run --init", "url": "https://docs.docker.com/reference/cli/docker/container/run/", "kind": "docs"}],
   "try": {"title": "Count the zombies under a JVM as PID 1", "minutes": 4,
    "steps": ["Read `Orphaner.java`. Each round leaves one `sleep` with no parent.",
              "From the `labs` folder on your Mac, run the first command. Count the `Z` lines.",
              "Run the second command, with `--init`, and find PID 1."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\n  PID  PPID STAT CMD\n    1     0 Ssl  java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5\n   30     1 Z    [sleep] <defunct>\n   33     1 Z    [sleep] <defunct>\n   35     1 Z    [sleep] <defunct>\n   37     1 Z    [sleep] <defunct>\n   39     1 Z    [sleep] <defunct>\n   40     1 R    ps -o pid,ppid,stat,cmd\n  PID  PPID STAT CMD\n    1     0 Ss   /sbin/docker-init -- /__cacert_entrypoint.sh java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5\n    7     1 Sl   java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5\n   41     7 R    ps -o pid,ppid,stat,cmd\n```\n\nFive zombies with the JVM as PID 1. None with `--init`."}},
  {"h": "Stopping a program: SIGTERM asks, SIGKILL does not", "body": S4, "figure": FIG4,
   "refs": [{"title": "signal(7) manual page", "url": MAN + "man7/signal.7.html", "kind": "docs"},
            {"title": "Docker docs: docker container stop", "url": "https://docs.docker.com/reference/cli/docker/container/stop/", "kind": "docs"},
            {"title": "Kubernetes docs: Pod lifecycle, termination of Pods", "url": "https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/", "kind": "docs"}],
   "try": {"title": "SIGTERM against SIGKILL on a JVM", "minutes": 4,
    "steps": ["Read `GracefulShutdown.java`. Its hook prints one line, as a stand-in for a flush of 3 ledger entries.",
              "Write the two exit statuses that you expect, and if the hook line prints each time.",
              "Run the box in the lab box. `sleep 2` gives the JVM time to start."],
    "code": TRY4,
    "expect": "On the test Mac:\n\n```text\npid 50: settlement batch running\nshutdown hook: flushed 3 pending ledger entries\nexit status: 143\npid 76: settlement batch running\nbash: line 21:    76 Killed                  java os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java\nexit status: 137\n```\n\n`SIGTERM` reached the handler of the JVM, and the hook ran. `SIGKILL` never reached the program. Your PIDs and the line number of bash can be different."}}
 ],
 "analogy": "`POST /jobs` on an async job API returns a job id, and the job runs. When it ends, the API keeps a small row with the id and the result until the caller fetches it. That row is a zombie: the work is gone, and the id stays taken. If the caller dies, an admin account takes over its jobs, as PID 1 adopts an orphan. An admin that never fetches fills the table. The picture breaks on time: a job API drops old results after a TTL, and a zombie stays until its parent waits or dies.",
 "in_your_world": "You meet this in each container image. A Dockerfile with `ENTRYPOINT java -jar app.jar` (the shell form) puts `sh` in front of the JVM, and `docker stop` then kills the JVM with no shutdown hook. Use the exec form, `ENTRYPOINT [\"java\", \"-jar\", \"app.jar\"]`, or `exec java` at the end of a script. If the service starts other programs, add `--init` or `tini`. In Kubernetes, exit code 137 in `kubectl describe pod` means `SIGKILL`: the grace period ended, or the memory limit killed it.",
 "mistake": "The usual mistake is to run `kill -9` first. The process ends at once, and its shutdown hooks, open transactions and buffered log lines are lost. Send `SIGTERM`, wait for the grace period, and only then send `SIGKILL`. The second mistake is to `kill -9` a zombie. It is already dead: reap it through its parent, or give the container an init process.",
 "compare": {
  "title": "The same JVM, stopped with SIGTERM and with SIGKILL",
  "a": {"label": "kill -TERM", "lang": "text", "title": "lab box",
        "src": "$ java os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java &\npid 50: settlement batch running\n$ kill -TERM $!; wait $!; echo \"exit status: $?\"\nshutdown hook: flushed 3 pending ledger entries\nexit status: 143"},
  "b": {"label": "kill -KILL", "lang": "text", "title": "lab box",
        "src": "$ java os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java &\npid 76: settlement batch running\n$ kill -KILL $!; wait $!; echo \"exit status: $?\"\nbash: line 21:    76 Killed    java os/src/demo/...\nexit status: 137"},
  "note": "`SIGTERM` is a request: the JVM runs the hooks and exits with 143 (128 + 15). `SIGKILL` never reaches the program: the kernel ends the process, and bash shows 137 (128 + 9). Only the first gives your code a chance to finish its work."
 },
 "worked": {
  "title": "Why did the shutdown hook not run on docker stop?",
  "steps": [
   {"say": "Start the demo the way a shell-form `ENTRYPOINT` does: through `sh -c`. Then look at the processes. `sh` is PID 1, and the JVM is its child.", "lang": "bash",
    "code": "docker run -d --name sfz-os02-stop -v \"$PWD\":/labs sfz-labbox:1 \\\n  sh -c \"echo starting; java /labs/os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java\"\ndocker exec sfz-os02-stop ps -o pid,ppid,cmd\n#   PID  PPID CMD\n#     1     0 sh -c echo starting; java /labs/os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java\n#     7     1 java /labs/os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java"},
   {"say": "Stop it with a grace period of 3 seconds. On the test Mac the stop took 3.12 seconds, the hook line is missing, and the exit code is 137.", "lang": "bash",
    "code": "time docker stop -t 3 sfz-os02-stop      # real 3.12\ndocker logs sfz-os02-stop\n# starting\n# pid 7: settlement batch running\ndocker inspect -f '{{.State.ExitCode}}' sfz-os02-stop\n# 137\ndocker rm sfz-os02-stop"},
   {"say": "Docker sent `SIGTERM` to PID 1, which is `sh`. PID 1 of a namespace gets only the signals that it has a handler for, and `sh` has none for `SIGTERM`. After 3 seconds, Docker sent `SIGKILL`. When PID 1 dies, the kernel kills each other process of the namespace, so the JVM died with no hook.", "lang": "text",
    "code": "docker stop -> SIGTERM -> PID 1 (sh, no handler): not delivered\n3 s later   -> SIGKILL -> PID 1 dies -> the kernel kills PID 7 (java)"},
   {"say": "Make the JVM PID 1 with `exec`. On the test Mac the stop took 0.12 seconds, the hook ran, and the exit code is 143.", "lang": "bash",
    "code": "docker run -d --name sfz-os02-stop -v \"$PWD\":/labs sfz-labbox:1 \\\n  sh -c \"echo starting; exec java /labs/os/src/demo/java/sfz/os/l02/demo/GracefulShutdown.java\"\ntime docker stop -t 3 sfz-os02-stop      # real 0.12\ndocker logs sfz-os02-stop\n# starting\n# pid 1: settlement batch running\n# shutdown hook: flushed 3 pending ledger entries\ndocker inspect -f '{{.State.ExitCode}}' sfz-os02-stop\n# 143\ndocker rm sfz-os02-stop"}
  ]
 },
 "lab": {
  "title": "Model the process table of the kernel",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l02/ProcessTable.kt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed.",
   "Read `ProcessTable.kt`. `fork`, `exec` and `handle` are given. Write `shellCode`: one `when` over the two kinds of `ExitStatus`.",
   "Write `exit` with a private helper `terminate(p, status)`. It makes the zombie, gives its children PID 1 as parent, and reaps if `initReaps` is true.",
   "Write `kill` and `waitpid` in the order of their KDoc. No children at all is the error `ECHILD`.",
   "Run the tests until all 10 pass. The last test is the story of a JVM as PID 1."
  ],
  "hints": [
   "`check(condition) { \"ECHILD: ...\" }` throws an `IllegalStateException` with your message, which the tests look for.",
   "Give the children a new parent before you reap. A child that was already a zombie becomes the zombie of init, and an init that reaps removes it in the same step.",
   "Test for `SIGKILL` before you look at the handlers. Collect the PIDs to remove in a list first, then remove them."
  ],
  "done_when": "All 10 tests in `ProcessTableTest` pass."
 },
 "drill": {
  "title": "fork, exec and wait in C, from memory",
  "minutes": 5,
  "prompt": "Close the lesson. Write C that runs `ls -l` in a child process and waits for it. Print its exit status, or the signal that ended it and the number that bash shows. Then compare with the answer.",
  "answer": {"lang": "c", "src": "pid_t pid = fork();\nif (pid < 0) { perror(\"fork\"); exit(1); }\nif (pid == 0) {                              // child\n    execlp(\"ls\", \"ls\", \"-l\", (char *)NULL);\n    perror(\"exec\");                          // runs only if exec failed\n    _exit(127);                              // skip the stdio buffers of the parent\n}\nint status;\nwaitpid(pid, &status, 0);                    // parent: sleep until the child ends\nif (WIFEXITED(status))\n    printf(\"exit code %d\\n\", WEXITSTATUS(status));\nelse if (WIFSIGNALED(status))\n    printf(\"signal %d, bash shows %d\\n\", WTERMSIG(status), 128 + WTERMSIG(status));"}
 },
 "recap": [
  "A process is a running program and its record in the kernel, with a PID, a parent and a state that `/proc/<pid>/status` shows.",
  "A shell runs `fork`, sets up the child in the gap, runs `execve`, and collects the end with `wait`.",
  "A dead child stays a zombie until its parent calls `wait`, and an orphan gets PID 1 as its new parent.",
  "A JVM as PID 1 of a container does not reap orphans, so use `--init`, and the exec form so that the JVM gets `SIGTERM`.",
  "`SIGTERM` lets the JVM run its shutdown hooks and exit with 143, and `SIGKILL` ends it at once with 137."
 ],
 "quiz": [
  {"q": "`ps` in a container shows 300 lines of `[curl] <defunct>` with PPID 1, and PID 1 is `java -jar app.jar`. What fixes it?",
   "options": ["`kill -9` on each defunct PID", "Run the container with `--init`, so that an init reaps orphans",
               "Wake the zombies with `kill -CONT`", "Give the container more memory"],
   "answer": 1,
   "why": "These are orphans that ended under a PID 1 that waits only for its own children. They are already dead, so no signal changes them. In the lab box, `--init` made `docker-init` PID 1, and no zombie was left. Each zombie holds a PID, not memory."},
  {"q": "A shell runs `java -jar ledger.jar > ledger.log`. Which process opens `ledger.log`, and when?",
   "options": ["The JVM, when it prints its first line", "The kernel, during `execve`",
               "The shell, before `fork`, and it gives the name to java", "The child, after `fork` and before `execve`"],
   "answer": 3,
   "why": "The child still runs the code of the shell after `fork`. It opens the file and puts it on descriptor 1, and then it runs `execve`. The trace of `tinysh` showed `openat` and `dup3` in the child, between `clone` and `execve`."},
  {"q": "A Java service has a shutdown hook that saves the payments in memory. Which command skips the hook?",
   "options": ["`kill <pid>`", "`kill -9 <pid>`", "Ctrl-C in its terminal", "`docker stop` on a container where the JVM is PID 1"],
   "answer": 1,
   "why": "`kill -9` sends `SIGKILL`, which no process can catch. Plain `kill` sends `SIGTERM` and Ctrl-C sends `SIGINT`, and the JVM runs its hooks on each. `docker stop` sends `SIGTERM` first, and a JVM as PID 1 has a handler for it: the hook ran in 0.12 seconds on the test Mac."},
  {"q": "strace on a shell shows `clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|CLONE_CHILD_SETTID|SIGCHLD, ...) = 45`. What did the shell do?",
   "options": ["It called `fork`: with no `CLONE_THREAD`, 45 is a new process", "It started thread 45 in its own process",
               "It ran `execve` for a new program", "It sent `SIGCHLD` to process 45"],
   "answer": 0,
   "why": "glibc makes `fork` from `clone`. With no `CLONE_THREAD` and no `CLONE_VM`, the new task gets its own copy of the memory, so it is a new process. `SIGCHLD` in the flags asks the kernel to tell the parent when the child ends.",
   "from": "os-01"},
  {"q": "A Dockerfile ends with `ENTRYPOINT java -jar app.jar` (the shell form). `docker stop -t 30` always takes 30 seconds, and the exit code is 137. Why?",
   "options": ["The JVM takes 30 seconds to run its hooks", "Docker sends `SIGKILL` first and `SIGTERM` after 30 seconds",
               "`sh` is PID 1 and has no `SIGTERM` handler, so the JVM never hears the request", "The JVM ignores `SIGTERM` when it runs in a container"],
   "answer": 2,
   "why": "The shell form runs the command through `sh -c`, so `sh` is PID 1. PID 1 gets only the signals that it handles. Docker waits the full grace period and sends `SIGKILL`. In the worked example, the same test took 3.12 seconds with `-t 3`, and 0.12 seconds with `exec java`."}
 ],
 "terms": [
  {"term": "Process", "plain": "A running program and the record that the kernel keeps for it: its memory, its open files, its parent and its state."},
  {"term": "PID and PPID", "plain": "The number of a process, and the number of its parent."},
  {"term": "fork", "plain": "The call that copies the calling process. The parent gets the PID of the child, and the child gets 0."},
  {"term": "execve", "plain": "The call that replaces the program of a process. The PID and the open files stay."},
  {"term": "Zombie", "plain": "A process that ended and keeps only its PID and exit status, until its parent calls `wait`."},
  {"term": "Orphan", "plain": "A process whose parent ended first. The kernel gives it PID 1 or a subreaper as its new parent."},
  {"term": "Signal", "plain": "A small numbered message that the kernel delivers to a process, such as `SIGTERM` (15) or `SIGKILL` (9)."},
  {"term": "Shutdown hook", "plain": "Code that the JVM runs before it exits on `SIGTERM`, `SIGINT`, `SIGHUP` or a normal exit."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our pod restarts with exit code 137, so the code has a bug that calls exit with 137.\" Explain what 137 means, two causes, and what you check.",
  "answer": "137 is 128 + 9: the process got `SIGKILL`, and no code chose that number. One cause is a grace period that ended: Kubernetes sent `SIGTERM`, waited 30 seconds by default, and then sent `SIGKILL`. That occurs when the JVM is not PID 1 and never hears `SIGTERM`, or when its hooks take too long. The other cause is the memory limit of the container. I check the entrypoint for the shell form and the reason in `kubectl describe pod`."
 },
 "deeper": {
  "minutes": 10,
  "body": "Java starts a process with `ProcessBuilder`, and on Linux the JVM does not call plain `fork`. In the lab box, `strace -f` of `Orphaner` showed `clone(..., flags=CLONE_VM|CLONE_VFORK|SIGCHLD)`, which is `vfork`: the child shares the memory of the JVM until its `execve`. The child ran `execve(\"/opt/java/openjdk/lib/jspawnhelper\", ...)`, and the helper then ran `execve(\"/usr/bin/sh\", ...)` after it tried four other folders of `PATH`.\n\nThe lesson on containers opens PID namespaces. With them, a container has its own PID 1, and one process has a PID inside the container and another on the host."
 },
 "sources": [
  {"title": "fork(2), execve(2) and wait(2), Linux manual pages", "url": MAN + "man2/fork.2.html"},
  {"title": "signal(7), Linux manual page", "url": MAN + "man7/signal.7.html"},
  {"title": "pid_namespaces(7), Linux manual page", "url": MAN + "man7/pid_namespaces.7.html"},
  {"title": "Docker docs: docker container stop", "url": "https://docs.docker.com/reference/cli/docker/container/stop/"},
  {"title": "Kubernetes docs: Pod lifecycle", "url": "https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/os02_stage.py)
from os02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
