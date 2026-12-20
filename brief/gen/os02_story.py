#!/usr/bin/env python3
"""The story video of os-02, "Processes: fork, exec, wait and signals": writes content/story/os-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os02_stage.py): the same job desk, the same
people and the same objects, and it plays alone.

The plan:
- The place: the job desk of your async job API. A caller posts a job, gets an id, and one row in the job table keeps the state of the job.
- The people: Anna, the caller (the shell, a parent process), and Omar, the admin who takes over the jobs of dead callers (PID 1). The job desk is the kernel, the job table is the process table, and the job is a child process.
- The stake: rows of finished jobs fill the table, and one day no new job can start. A stop of a payment job loses its 3 pending ledger entries.
- Steps 1 and 2 (part 1): a process is a program and its row: PID, PPID, a state letter (R, S, D, T, Z) in /proc/<pid>/status.
- Steps 3 to 5 (part 2): fork, execve, wait: the gap between fork and exec, where the child opens the file and runs dup3 (a sequence diagram of the trace); 127 when execve fails.
- Steps 6 and 7 (part 3): a zombie keeps its row and its PID until the parent waits (status 7, 10 s); an orphan gets PID 1 as its parent.
- Steps 8 to 11 (part 4): a JVM as PID 1 leaves 5 zombies; --init reaps them; a shell as PID 1 eats SIGTERM (3.12 s, 137, a sequence diagram); exec java (0.12 s, 143).
- Steps 12 to 14 (part 5): a signal; SIGTERM runs the hook and gives 143, SIGKILL gives 137 (128 + 9); docker stop waits, then kills; Kubernetes waits 30 s.
- Step 15: how to do it: the lab model of the process table and its 10 tests.
- The first fix that fails: let the JVM be PID 1. It waits only for its own children, so the orphans stay as zombies, and a shell in front of it eats SIGTERM.
- The turn: a real init (--init) reaps each orphan, exec java makes the JVM PID 1, and SIGTERM first asks the job to stop.
- The real thing: /proc/self/status, tinysh.c and its strace, zombie.c, orphan.c, Orphaner.java and ps, the docker stop runs, GracefulShutdown.java, ProcessTable.kt, in code panels.
- The cost or the limit: each zombie holds a PID up to the PID limit of the container; SIGKILL gives no hook, so a kill -9 first loses the ledger entries; a zombie cannot be killed.
- The return: the job table is short, and each stop ends with 143. In your code, look for the first line of your Dockerfile ENTRYPOINT: is the JVM PID 1, and does something reap the orphans?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os02_stage import STAGE           # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/os"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-01")
LESSON = json.loads((ROOT / "content/lessons/os-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")).replace("`", "")


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "tinysh": (LAB / "c/l02/tinysh.c").read_text(),
    "zombie": (LAB / "c/l02/zombie.c").read_text(),
    "orphaner": (LAB / "src/demo/java/sfz/os/l02/demo/Orphaner.java").read_text(),
    "graceful": (LAB / "src/demo/java/sfz/os/l02/demo/GracefulShutdown.java").read_text(),
    "table": (LAB / "src/solution/kotlin/sfz/os/l02/ProcessTable.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + [LESSON["lab"]["run"],
                                                                                   LESSON["lab"]["done_when"]])
             ).replace("`", ""),
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("os02*.out"):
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


AD, OD, AJ, OJ = "ad", "od", "aj", "oj"
BASE = ["table", "desk", "anna", "omar", "job"]
ROWS3 = ["line", "line", "line"]
ADOPT = {AJ: "hide", OJ: "dashed"}

things = json.loads(json.dumps(STAGE["things"]))
links = json.loads(json.dumps(STAGE["links"]))
# the bottom of the video frame holds the captions: the stopwatch hangs on the left wall, above Anna
things["watch"]["at"] = [-11, 1]

SEQ_FORK = seq(["Shell 28", "Kernel", "Child 29"], [
    {"from": "Shell 28", "to": "Kernel", "label": "clone(...SIGCHLD)"},
    {"from": "Kernel", "to": "Child 29", "label": "a copy of the shell", "kind": "async"},
    {"from": "Shell 28", "to": "Kernel", "label": "wait4(29): sleep"},
    {"from": "Child 29", "to": "Kernel", "label": "openat listing.txt = 3"},
    {"from": "Child 29", "to": "Kernel", "label": "dup3(3, 1, 0)"},
    {"from": "Child 29", "to": "Kernel", "label": "execve /usr/bin/ls"},
    {"from": "Child 29", "to": "Kernel", "label": "exit 0"},
    {"from": "Kernel", "to": "Shell 28", "label": "wait4 = 29, SIGCHLD", "kind": "reply"},
], label="fork, exec, wait: the child opens the file and moves it to descriptor 1 between clone and execve")

SEQ_STOP = seq(["Docker", "Kernel", "sh, PID 1", "JVM, PID 7"], [
    {"from": "Docker", "to": "Kernel", "label": "SIGTERM to PID 1"},
    {"from": "Kernel", "to": "Kernel", "label": "sh: no handler, drop"},
    {"from": "Docker", "to": "Docker", "label": "wait 3 s"},
    {"from": "Docker", "to": "Kernel", "label": "SIGKILL to PID 1"},
    {"from": "Kernel", "to": "sh, PID 1", "label": "end sh"},
    {"from": "Kernel", "to": "JVM, PID 7", "label": "SIGKILL: no hook"},
], label="docker stop with a shell as PID 1: SIGTERM does not arrive, and SIGKILL ends the JVM with no hook")

STORY = {
    "slug": "os-02", "lesson": "os-02", "section": 0,
    "title": "One row for each job: how processes start, end and stop",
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
        # ================= part 1: a process and its record
        {"part": 0, "title": "Each job gets one row in the job table",
         "chips": ["Your service: Anna", "The kernel: the job desk", "A process: one row"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "beats": [
             {"say": "This is the job desk of your async job API. Anna posts a job, and the desk gives it an id and one row in the job table.",
              "mark": ["anna"], "dim": ["omar"], "move": [[AD, "req", 0], [AJ, "req", 900]],
              "set": {"table": {"lines": ["line", "line", ["new", True]]}},
              "notes": [["top", "one job, one row", "sand"]]},
             {"say": "In the code, Anna is a program that starts other programs, such as a shell. The job is a new process.",
              "mark": ["job"], "dim": ["omar"], "notes": [["top", "the job: a process", "sand"]]},
             {"say": "The desk is the kernel. Each row is the record that the kernel keeps for one process.",
              "mark": ["desk"], "dim": ["omar"], "notes": [["top", "the desk: the kernel", "sand"]]},
             {"say": "Omar is the admin. He takes over the jobs of a caller who leaves.",
              "mark": ["omar"], "notes": [["right", "Omar: the admin", "sand"]]},
             {"say": "Two things go wrong here. Rows of finished jobs fill the table, and then no new job can start.",
              "mark": ["table"], "dim": ["omar"], "set": {"table": {"lines": ["clash", "clash", "clash"]}},
              "notes": [["top", "a full table", "danger"]]},
             {"say": "And a stop of a payment job can lose its three pending ledger entries.",
              "mark": ["job"], "dim": ["omar"], "set": {"table": {"lines": ["clash", "clash", "clash"]}},
              "notes": [["top", "three entries lost", "danger"]]},
         ]},
        {"part": 0, "title": "A row holds a PID, a parent, a state",
         "chips": ["`/proc/<pid>/status`", "PID, PPID, one state letter", "`S` sleeps, `Z` waits to be collected"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "in the lab box", "lines": cut("box0",
             "head -9 /proc/self/status",
             "Name:\thead",
             "State:\tR (running)",
             "Pid:\t7",
             "PPid:\t1",
             "grep -E '^(State|PPid)' /proc/$!/status",
             "State:\tS (sleeping)")},
         "beats": [
             {"say": "Read one row with `/proc/<pid>/status`. In the lab box, the program `head` read its own row.",
              "voice": "Read one row in the status file of a process, under slash proc. In the lab box, the program head read its own row.",
              "mark": ["table"], "dim": ["omar"], "line": [0, 1]},
             {"say": "Each process has a number, its PID. Here it is 7.",
              "voice": "Each process has a number, its P I D. Here it is seven.",
              "mark": ["job"], "dim": ["omar"], "line": [3], "notes": [["top", "Pid: 7", "plain"]]},
             {"say": "It also has the PID of its parent, the PPID: here 1, the shell of the box. So the processes make a tree with PID 1 at the root.",
              "voice": "It also has the P I D of its parent: here one, the shell of the box. So the processes make a tree, with P I D one at the root.",
              "mark": ["anna"], "dim": ["omar"], "line": [4], "move": [[AJ, "req", 0]],
              "notes": [["top", "PPid: 1", "plain"]]},
             {"say": "One letter gives the state. `R` runs, or can run when a CPU is free.",
              "voice": "One letter gives the state. R runs, or can run when a CPU is free.",
              "mark": ["job"], "dim": ["omar"], "line": [2]},
             {"say": "`S` sleeps until an event, such as a timer. A `sleep 100` in the box showed `S`, and it used no CPU time.",
              "voice": "S sleeps until an event, such as a timer. A sleep of one hundred seconds showed S, and it used no CPU time.",
              "mark": ["job"], "dim": ["omar"], "line": [5, 6], "notes": [["top", "State: S (sleeping)", "plain"]]},
             {"say": "`D` waits for a disk, and `T` is stopped. `Z` is a zombie: it ended, and its parent did not collect it yet.",
              "voice": "D waits for a disk, and T is stopped. Z is a zombie: it ended, and its parent did not collect it yet.",
              "mark": ["table"], "dim": ["omar"], "notes": [["top", "Z: ended, not collected", "danger"]]},
             {"say": "Each job takes one path: `fork`, then `exec`, then `exit`. Last, its parent collects the end with `wait`.",
              "voice": "Each job takes one path: fork, then exec, then exit. Last, its parent collects the end with wait.",
              "mark": ["desk"], "dim": ["omar"]},
         ]},
        # ================= part 2: fork, exec and wait
        {"part": 1, "title": "One program starts with two calls, not one",
         "chips": ["`fork` copies the shell", "Your code runs in the gap", "`execve` loads the new program"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "tinysh.c", "lines": cut("tinysh",
             "pid_t pid = fork();",
             "if (pid == 0) {",
             "  int fd = open(argv[i + 1], ...",
             "  dup2(fd, 1);",
             "  execvp(argv[0], argv);",
             "}",
             "waitpid(pid, &status, 0);")},
         "beats": [
             {"say": "Anna, the shell, runs `ls os > /tmp/listing.txt`. The output of `ls` must go to a file.",
              "voice": "Anna, the shell, runs L S, with its output in a file.",
              "mark": ["anna"], "dim": ["omar"]},
             {"say": "One call that starts a program needs settings for the output, the input, the folder and the limits.",
              "mark": ["desk"], "dim": ["omar"], "notes": [["top", "one call: many settings", "danger"]]},
             {"say": "Unix splits the job in two. First, `fork` makes a copy of Anna, with a new PID.",
              "voice": "Unix splits the job in two. First, fork makes a copy of Anna, with a new P I D.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1], "move": [[AJ, "req", 0]],
              "notes": [["top", "fork: a copy", "plain"]]},
             {"say": "In the gap, the copy still runs the code of the shell. It opens the file and puts it on descriptor 1.",
              "voice": "In the gap, the copy still runs the code of the shell. It opens the file and puts it on descriptor one.",
              "mark": ["job"], "dim": ["omar"], "line": [2, 3], "notes": [["top", "your code, in the gap", "mint"]]},
             {"say": "Then `execve` throws away the code and the memory, and loads `ls`. The PID and the open files stay.",
              "voice": "Then exec V E throws away the code and the memory, and loads L S. The P I D and the open files stay.",
              "mark": ["job"], "dim": ["omar"], "line": [4]},
             {"say": "`ls` writes to descriptor 1, as always, and never knows that a file is there. Anna waits for the end.",
              "voice": "L S writes to descriptor one, as always, and never knows that a file is there. Anna waits for the end.",
              "mark": ["anna"], "dim": ["omar"], "line": [6], "move": [[AJ, "back", 0, "back"]]},
         ]},
        {"part": 1, "title": "The trace shows the file open in the gap",
         "chips": ["`clone`, then `dup3`, then `execve`", "`wait4` returns 29", "arm64: no `fork` call"],
         "flat": {"svg": SEQ_FORK},
         "code": {"title": "strace of tinysh, trimmed", "lines": cut("box1",
             "28    clone(child_stack=NULL, ...",
             "28    wait4(29,  <unfinished ...>",
             "29    openat(AT_FDCWD, \"/tmp/listing.txt\"...",
             "29    dup3(3, 1, 0)                     = 1",
             "29    execve(\"/usr/bin/ls\", [\"ls\", ...",
             "29    +++ exited with 0 +++",
             "...  0, NULL) = 29")},
         "beats": [
             {"say": "Here is the real order, from strace in the lab box. Shell 28 makes child 29 with `clone`.",
              "voice": "Here is the real order, from S trace in the lab box. Shell twenty-eight makes child twenty-nine with clone.",
              "n": 2, "hi": ["m0", "m1"], "line": [0]},
             {"say": "arm64 has no `fork` system call. So the C library uses `clone` with the flag `SIGCHLD`, and that is `fork`.",
              "voice": "Arm sixty-four has no fork system call. So the C library uses clone with the flag sig child, and that is fork.",
              "n": 2, "hi": ["m0"], "line": [0]},
             {"say": "The shell sleeps in `wait4` until its child ends.",
              "voice": "The shell sleeps in wait four until its child ends.",
              "n": 3, "hi": ["m2"], "line": [1]},
             {"say": "Child 29 opens the file as descriptor 3. Then `dup3` puts it on descriptor 1.",
              "voice": "Child twenty-nine opens the file as descriptor three. Then dup three puts it on descriptor one.",
              "n": 5, "hi": ["m3", "m4"], "line": [2, 3]},
             {"say": "Only then does `execve` load `ls`. A good `execve` never returns.",
              "voice": "Only then does exec V E load L S. A good exec V E never returns.",
              "n": 6, "hi": ["m5"], "line": [4]},
             {"say": "The child exits with 0. The shell wakes up, and `wait4` returns 29 with status 0.",
              "voice": "The child exits with zero. The shell wakes up, and wait four returns twenty-nine with status zero.",
              "n": 8, "hi": ["m6", "m7"], "line": [5, 6]},
         ]},
        {"part": 1, "title": "A failed execve runs the next line: 127",
         "chips": ["`_exit(127)` after `execvp`", "Status 0, 2 and 127", "Copies share pages"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "tinysh, in the lab box", "lines": cut("tinysh box1",
             "execvp(argv[0], argv);",
             "perror(argv[0]);",
             "_exit(127);",
             "tinysh$ hello from a child",
             "[pid 19 exited with status 0]",
             "[pid 20 exited with status 2]",
             "tinysh$ nosuchcmd: No such file or directory",
             "[pid 21 exited with status 127]")},
         "beats": [
             {"say": "What if the program does not exist? Then `execve` fails and returns, and the next line of the copy runs.",
              "voice": "What if the program does not exist? Then exec V E fails and returns, and the next line of the copy runs.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1]},
             {"say": "The small shell of the lab exits there with 127. Real shells give 127 for: command not found.",
              "voice": "The small shell of the lab exits there with one hundred twenty-seven. Real shells give that code for: command not found.",
              "mark": ["job"], "dim": ["omar"], "line": [2], "notes": [["top", "127: command not found", "danger"]]},
             {"say": "Make a guess for three commands: an `echo`, an `ls` of a lost folder, and a false name, `nosuchcmd`.",
              "voice": "Make a guess for three commands: an echo, an L S of a lost folder, and a false command name.",
              "mark": ["anna"], "dim": ["omar"]},
             {"say": "The shell got status 0, then 2 from `ls`, then 127. Anna gets each number from `wait`.",
              "voice": "The shell got status zero, then two from L S, then one hundred twenty-seven. Anna gets each number from wait.",
              "mark": ["anna"], "dim": ["omar"], "line": [3, 4, 5, 6, 7], "move": [[AJ, "back", 0, "back"]]},
             {"say": "Is a copy of a big process slow? The kernel shares the pages, and copies a page only when one side writes to it.",
              "mark": ["desk"], "dim": ["omar"], "notes": [["top", "copy a page on write", "plain"]]},
             {"say": "Here Anna waits at once. What if the job ends long before she asks?",
              "mark": ["job"], "dim": ["omar"]},
         ]},
        # ================= part 3: zombies and orphans
        {"part": 2, "title": "A finished job keeps its row: a zombie",
         "chips": ["Exit frees memory, keeps the status", "`Z` and `<defunct>`", "`wait` reaps the row"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "zombie.c, and ps in the lab box", "lines": cut("zombie box2",
             "if (pid == 0) _exit(7);",
             "sleep(delay);",
             "waitpid(pid, &status, 0);",
             "   41     1 S    /tmp/zombie 10",
             "   43    41 Z    [zombie] <defunct>",
             "parent reaped 43, exit status 7")},
         "beats": [
             {"say": "This job ends at once with status 7, but Anna waits 10 seconds before she asks.",
              "voice": "This job ends at once with status seven, but Anna waits ten seconds before she asks.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1]},
             {"say": "The desk frees the memory of the job and closes its files at once. But its row stays, with the PID and the status.",
              "voice": "The desk frees the memory of the job and closes its files at once. But its row stays, with the P I D and the status.",
              "mark": ["table"], "dim": ["omar", "job"], "set": {"table": {"lines": ["line", "line", ["clash", True]]}},
              "notes": [["top", "the row stays", "danger"]]},
             {"say": "Why? The parent must learn how the child ended, for example a build tool that stops at the first failed step.",
              "mark": ["anna"], "dim": ["omar", "job"], "set": {"table": {"lines": ["line", "line", ["clash", True]]}}},
             {"say": "For those 10 seconds, `ps` showed process 43 as `Z` and `<defunct>`. That is a zombie.",
              "voice": "For those ten seconds, P S showed process forty-three as Z, and defunct. That is a zombie.",
              "mark": ["table"], "dim": ["omar", "job"], "line": [3, 4],
              "set": {"table": {"lines": ["line", "line", ["clash", True]]}},
              "notes": [["top", "43 41 Z <defunct>", "danger"]]},
             {"say": "The kernel tells Anna with the signal `SIGCHLD`. Then Anna calls `wait`, gets status 7, and the row is gone.",
              "voice": "The kernel tells Anna with the signal sig child. Then Anna calls wait, gets status seven, and the row is gone.",
              "mark": ["anna"], "dim": ["omar"], "line": [2, 5], "move": [[AJ, "back", 0, "back"]],
              "set": {"table": {"lines": ["line", "line"]}}, "notes": [["top", "reaped: status 7", "mint"]]},
             {"say": "We say that Anna reaps the job. A parent that never waits collects zombies.",
              "mark": ["table"], "dim": ["omar"], "set": {"table": {"lines": ["line", "line"]}}},
         ]},
        {"part": 2, "title": "A zombie stays, and an orphan gets PID 1",
         "chips": ["A zombie keeps its PID", "An orphan gets parent 1", "PID 1 must reap it"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "orphan.c, in the lab box", "lines": cut("box2",
             "/tmp/orphan",
             "child 48: my parent is 47",
             "parent 47: exiting without waiting",
             "child 48: my parent is now 1")},
         "beats": [
             {"say": "A zombie uses no CPU time and almost no memory. But it keeps its PID, and you cannot kill it, because it is already dead.",
              "voice": "A zombie uses no CPU time and almost no memory. But it keeps its P I D, and you cannot kill it, because it is already dead.",
              "mark": ["table"], "dim": ["omar"], "set": {"table": {"lines": ["line", "line", ["clash", True]]}}},
             {"say": "Now the other order: Anna leaves before her job ends. The job is an orphan.",
              "mark": ["anna"], "line": [0, 1, 2], "notes": [["left", "Anna leaves first", "plain"]]},
             {"say": "The job keeps on, and the desk gives it a new parent: Omar, PID 1.",
              "voice": "The job keeps on, and the desk gives it a new parent: Omar, P I D one.",
              "mark": ["omar"], "dim": ["anna"], "links": ADOPT, "line": [3],
              "notes": [["right", "my parent is now 1", "sand"]]},
             {"say": "In the box, child 48 printed parent 47 first. After its parent exited, it printed parent 1.",
              "voice": "In the box, child forty-eight printed parent forty-seven first. After its parent exited, it printed parent one.",
              "mark": ["job"], "dim": ["anna"], "links": ADOPT, "line": [1, 3]},
             {"say": "In the code, Omar is PID 1, the first process. He must reap each orphan when it ends.",
              "voice": "In the code, Omar is P I D one, the first process. He must reap each orphan when it ends.",
              "mark": ["omar"], "dim": ["anna"], "links": ADOPT, "move": [[OJ, "back", 0, "back"]]},
             {"say": "On a normal Linux host, PID 1 is systemd, and it reaps. In the lab box, PID 1 is bash, and bash reaps too.",
              "voice": "On a normal Linux host, P I D one is system D, and it reaps. In the lab box, P I D one is bash, and bash reaps too.",
              "mark": ["omar"], "dim": ["anna"], "links": ADOPT},
             {"say": "But in a container that runs your JVM, PID 1 is the JVM. What does that do?",
              "voice": "But in a container that runs your J V M, P I D one is the J V M. What does that do?",
              "mark": ["omar"], "dim": ["anna"], "links": ADOPT},
         ]},
        # ================= part 4: PID 1 in a container
        {"part": 3, "title": "A JVM as PID 1 never reaps the orphans",
         "chips": ["`sh -c 'sleep 1 & exit 0'`", "5 rounds, 5 zombies", "PPID 1: the JVM"],
         "show": BASE, "links": ADOPT, "set": {"table": {"lines": ROWS3}},
         "code": {"title": "Orphaner.java, and ps", "lines": cut("orphaner box3",
             "new ProcessBuilder(\"sh\", \"-c\", ...",
             "  ... \"sleep 1 & exit 0\")...",
             "    1     0 Ssl  java os/src/demo/...",
             "   30     1 Z    [sleep] <defunct>",
             "   33     1 Z    [sleep] <defunct>",
             "   39     1 Z    [sleep] <defunct>")},
         "beats": [
             {"say": "Now Omar is your JVM, PID 1 of a container. It plays a payment service that runs a small script for each receipt.",
              "voice": "Now Omar is your J V M, P I D one of a container. It plays a payment service that runs a small script for each receipt.",
              "mark": ["omar"], "dim": ["anna"], "line": [0, 1], "notes": [["right", "Omar: the JVM, PID 1", "sand"]]},
             {"say": "The script starts `sleep` in the background and exits at once. So each `sleep` is an orphan, and it goes to PID 1.",
              "voice": "The script starts sleep in the background and exits at once. So each sleep is an orphan, and it goes to P I D one.",
              "mark": ["job"], "dim": ["anna"], "move": [[OJ, "req", 0]]},
             {"say": "Omar waits only for the scripts that he started. Make a guess: what does the table show after five rounds?",
              "mark": ["omar"], "dim": ["anna"]},
             {"say": "`ps` showed five lines of `Z [sleep] <defunct>`, each with PPID 1. Two runs gave the same five.",
              "voice": "P S showed five sleep zombies, each with parent one. Two runs gave the same five.",
              "mark": ["table"], "dim": ["anna"], "line": [2, 3, 4, 5],
              "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}},
              "notes": [["top", "5 zombies, PPID 1", "danger"]]},
             {"say": "So the JVM as PID 1 is the first fix that fails. It reaps only the children that it started itself.",
              "voice": "So the J V M as P I D one is the first fix that fails. It reaps only the children that it started itself.",
              "mark": ["omar"], "dim": ["anna"], "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}}},
         ]},
        {"part": 3, "title": "A small init process reaps each orphan",
         "chips": ["`docker run --init`", "`/sbin/docker-init` is PID 1", "Each zombie holds a PID"],
         "show": BASE, "links": ADOPT, "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}},
         "code": {"title": "ProcessTable.kt, the lab answer", "lines": cut("table",
             "p.state = State.ZOMBIE",
             "p.status = status",
             "table.values.filter { it.ppid == p.pid }",
             "  .forEach { it.ppid = 1 }",
             "if (initReaps) {",
             "  table.values.filter { it.ppid == 1 &&",
             "    it.state == State.ZOMBIE }",
             "    .map { it.pid }...")},
         "beats": [
             {"say": "Now run the same container with `docker run --init`. A small init program is PID 1, and the JVM is PID 7.",
              "voice": "Now run the same container with the init flag of docker run. A small init program is P I D one, and the J V M is P I D seven.",
              "mark": ["omar"], "dim": ["anna"], "notes": [["right", "PID 1: docker-init", "mint"]]},
             {"say": "The small init calls `wait` in a loop. It reaps each orphan that comes to it, and no zombie was left.",
              "voice": "The small init calls wait in a loop. It reaps each orphan that comes to it, and no zombie was left.",
              "mark": ["table"], "dim": ["anna"], "set": {"table": {"lines": ["line", "line"]}},
              "move": [[OJ, "back", 0, "back"]], "notes": [["top", "no zombie left", "mint"]]},
             {"say": "The lab models the same rules. When a process ends, it becomes a zombie, and its children get parent 1.",
              "voice": "The lab models the same rules. When a process ends, it becomes a zombie, and its children get parent one.",
              "mark": ["table"], "dim": ["anna"], "line": [0, 1, 2, 3], "set": {"table": {"lines": ["line", "line"]}}},
             {"say": "A real init then removes each zombie that it owns.",
              "mark": ["omar"], "dim": ["anna"], "line": [4, 5, 6, 7], "set": {"table": {"lines": ["line", "line"]}}},
             {"say": "Why does it matter? Each zombie holds a PID, and a container can have a limit on its PIDs.",
              "voice": "Why does it matter? Each zombie holds a P I D, and a container can have a limit on its P I Ds.",
              "mark": ["table"], "dim": ["anna"], "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}}},
             {"say": "One zombie for each receipt reaches that limit some day. Then the service cannot start a process or a thread.",
              "mark": ["table"], "dim": ["anna"], "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}},
              "notes": [["top", "PID limit: no new process", "danger"]]},
         ]},
        {"part": 3, "title": "A shell as PID 1 drops SIGTERM",
         "chips": ["Shell form: `sh -c` is PID 1", "`docker stop -t 3`: 3.12 s", "Exit code 137, no hook"],
         "flat": {"svg": SEQ_STOP},
         "code": {"title": "docker stop, shell form", "lines": cut("worked",
             "#     1     0 sh -c echo starting; ...",
             "#     7     1 java /labs/os/src/demo/...",
             "time docker stop -t 3 sfz-os02-stop ...",
             "...  # real 3.12",
             "# pid 7: settlement batch running",
             "# 137")},
         "beats": [
             {"say": "PID 1 has a second job: signals. Start the JVM through `sh -c`, as a Dockerfile in the shell form does.",
              "voice": "P I D one has a second job: signals. Start the J V M through a shell, as a Dockerfile in the shell form does.",
              "n": 0, "line": [0, 1]},
             {"say": "Now `sh` is PID 1, and the JVM is PID 7. Stop it with `docker stop -t 3`, which sends `SIGTERM` to PID 1.",
              "voice": "Now the shell is P I D one, and the J V M is P I D seven. Stop it with a grace of three seconds: sig term goes to P I D one.",
              "n": 1, "hi": ["m0"], "line": [2]},
             {"say": "PID 1 of a namespace gets only the signals that it has a handler for. `sh` has none for `SIGTERM`, so it never arrives.",
              "voice": "P I D one of a container gets only the signals that it has a handler for. The shell has none for sig term, so it never arrives.",
              "n": 2, "hi": ["m1"]},
             {"say": "Docker waits 3 seconds, and then it sends `SIGKILL`.",
              "voice": "Docker waits three seconds, and then it sends sig kill.",
              "n": 4, "hi": ["m2", "m3"], "line": [3]},
             {"say": "When PID 1 dies, the kernel kills each other process of the container. So the JVM dies with no shutdown hook.",
              "voice": "When P I D one dies, the kernel kills each other process of the container. So the J V M dies with no shutdown hook.",
              "n": 6, "hi": ["m4", "m5"], "line": [4]},
             {"say": "The stop took 3.12 seconds, and the log has no hook line. The exit code is 137.",
              "voice": "The stop took three point one two seconds, and the log has no hook line. The exit code is one hundred thirty-seven.",
              "n": 6, "line": [3, 4, 5]},
         ]},
        {"part": 3, "title": "With exec java, the JVM is PID 1",
         "chips": ["`exec java`", "0.12 s, and the hook ran", "Exit code 143"],
         "show": BASE + ["watch"], "links": ADOPT, "set": {"table": {"lines": ["line", "line"]}, "watch": {"value": 0.1}},
         "code": {"title": "docker stop, with exec", "lines": cut("worked",
             "  sh -c \"echo starting; exec java ...",
             "time docker stop -t 3 sfz-os02-stop ...",
             "...  # real 0.12",
             "# pid 1: settlement batch running",
             "# shutdown hook: flushed 3 pending ...",
             "# 143")},
         "beats": [
             {"say": "Now put `exec` in front of `java`. The shell replaces itself with the JVM, so the JVM is PID 1.",
              "voice": "Now put exec in front of java. The shell replaces itself with the J V M, so the J V M is P I D one.",
              "mark": ["omar"], "dim": ["anna"], "line": [0, 3], "notes": [["right", "exec java: PID 1", "mint"]]},
             {"say": "The JVM has a handler for `SIGTERM`. Make a guess: how long does the stop take now?",
              "voice": "The J V M has a handler for sig term. Make a guess: how long does the stop take now?",
              "mark": ["watch"], "dim": ["anna"]},
             {"say": "The stop took 0.12 seconds. The hook flushed 3 pending ledger entries, and the exit code was 143.",
              "voice": "The stop took zero point one two seconds. The hook flushed three pending ledger entries, and the exit code was one hundred forty-three.",
              "mark": ["watch"], "dim": ["anna"], "line": [1, 2, 4, 5], "notes": [["top", "0.12 s, hook ran, 143", "mint"]]},
             {"say": "Check two things in each Dockerfile: is the JVM PID 1, and what reaps the orphans?",
              "voice": "Check two things in each Dockerfile: is the J V M P I D one, and what reaps the orphans?",
              "mark": ["omar"], "dim": ["anna"]},
         ]},
        # ================= part 5: signals, SIGTERM and SIGKILL
        {"part": 4, "title": "A signal is a small numbered message",
         "chips": ["`kill` sends any signal", "15 `TERM`, 9 `KILL`", "`SIGKILL` cannot be caught"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ["line", "line"]}},
         "code": {"title": "GracefulShutdown.java", "lines": cut("graceful",
             "Runtime.getRuntime().addShutdownHook(...",
             "  ...new Thread(() ->",
             "  System.out.println(\"shutdown hook: ...",
             "System.out.println(\"pid \" + ...",
             "Thread.sleep(60_000);")},
         "beats": [
             {"say": "Now, how does a stop reach a job? With a signal: a small numbered message that the kernel delivers to a process.",
              "mark": ["desk"], "dim": ["omar"], "move": [[AD, "msg", 0]], "notes": [["top", "a signal: a number", "sand"]]},
             {"say": "Anna sends one with the `kill` system call, which sends any signal. `SIGTERM` is 15, and `SIGKILL` is 9.",
              "voice": "Anna sends one with the kill system call, which sends any signal. Sig term is fifteen, and sig kill is nine.",
              "mark": ["anna"], "dim": ["omar"], "move": [[AJ, "msg", 0]], "notes": [["top", "15 TERM, 9 KILL", "plain"]]},
             {"say": "A process can run a handler for most signals. But `SIGKILL` and `SIGSTOP` cannot be caught, blocked or ignored.",
              "voice": "A process can run a handler for most signals. But sig kill and sig stop cannot be caught, blocked or ignored.",
              "mark": ["job"], "dim": ["omar"], "notes": [["top", "KILL, STOP: no handler", "danger"]]},
             {"say": "Now the job is a payment batch with 3 pending ledger entries. Its shutdown hook flushes them.",
              "voice": "Now the job is a payment batch with three pending ledger entries. Its shutdown hook flushes them.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1, 2, 3, 4]},
             {"say": "The JVM has handlers for `SIGTERM`, `SIGINT` and `SIGHUP`. On each, it runs your shutdown hooks and then exits.",
              "voice": "The J V M has handlers for sig term, sig int and sig hup. On each, it runs your shutdown hooks and then exits.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1, 2]},
         ]},
        {"part": 4, "title": "SIGTERM gives 143 after the hook, SIGKILL 137",
         "chips": ["`kill -TERM`: the hook runs", "`kill -KILL`: nothing prints", "128 plus the signal number"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ["line", "line"]}},
         "code": {"title": "in the lab box", "lines": cut("box4",
             "sleep 2; kill -TERM $!; wait $!; ...",
             "shutdown hook: flushed 3 pending ledger ...",
             "exit status: 143",
             "sleep 2; kill -KILL $!; wait $!; ...",
             "... 76 Killed                  java ...",
             "exit status: 137")},
         "beats": [
             {"say": "Make a guess before you look: which exit status does each signal give?",
              "mark": ["job"], "dim": ["omar"]},
             {"say": "Anna sends `SIGTERM`. The hook prints the line about 3 pending ledger entries, and the exit status is 143.",
              "voice": "Anna sends sig term. The hook prints the line about three pending ledger entries, and the exit status is one hundred forty-three.",
              "mark": ["job"], "dim": ["omar"], "line": [0, 1, 2], "move": [[AJ, "msg", 0], [AJ, "back", 1200, "back"]],
              "notes": [["top", "hook ran: 143", "mint"]]},
             {"say": "Then Anna sends `SIGKILL` to a new batch. Nothing prints, bash reports `Killed`, and the status is 137.",
              "voice": "Then Anna sends sig kill to a new batch. Nothing prints, bash reports killed, and the status is one hundred thirty-seven.",
              "mark": ["job"], "dim": ["omar"], "line": [3, 4, 5], "move": [[AJ, "kill", 0]],
              "notes": [["top", "no hook: 137", "danger"]]},
             {"say": "When a signal ends a process, bash shows 128 plus its number. So 9 gives 137.",
              "voice": "When a signal ends a process, bash shows one hundred twenty-eight plus its number. So nine gives one hundred thirty-seven.",
              "mark": ["anna"], "dim": ["omar"], "line": [5]},
             {"say": "So the usual mistake is a `kill -9` first. The hooks, the open transactions and the buffered log lines are lost.",
              "voice": "So the usual mistake is a kill dash nine first. The hooks, the open transactions and the buffered log lines are lost.",
              "mark": ["job"], "dim": ["omar"], "notes": [["top", "kill -9 first: lost", "danger"]]},
         ]},
        {"part": 4, "title": "docker stop asks first, waits, then kills",
         "chips": ["`SIGTERM`, a wait, then `SIGKILL`", "Kubernetes: 30 s", "137 in a pod: no say"],
         "show": BASE + ["watch"], "links": {OJ: "hide"}, "set": {"table": {"lines": ["line", "line"]}, "watch": {"value": 0.1}},
         "code": {"title": "read your own stop timeout", "lines": cut("box4 text",
             "docker inspect -f ...",
             "  ... '{{.Config.StopTimeout}}' <name>")},
         "beats": [
             {"say": "`docker stop` does both. It sends `SIGTERM` to PID 1, waits, and then sends `SIGKILL`.",
              "voice": "Docker stop does both. It sends sig term to P I D one, waits, and then sends sig kill.",
              "mark": ["watch"], "dim": ["omar"], "move": [[AJ, "msg", 0]], "set": {"watch": {"value": 0.5}}},
             {"say": "The Docker docs give a wait of 10 seconds. On the test Mac, the containers had a stop timeout of 1 second.",
              "voice": "The Docker docs give a wait of ten seconds. On the test Mac, the containers had a stop timeout of one second.",
              "mark": ["watch"], "dim": ["omar"], "line": [0, 1], "set": {"watch": {"value": 0.5}}},
             {"say": "A container that ignored `SIGTERM` stopped after 1.1 seconds with 137. With `-t 10`, the stop waited 10.1 seconds.",
              "voice": "A container that ignored sig term stopped after one point one seconds, with one hundred thirty-seven. With ten seconds, the stop waited ten point one seconds.",
              "mark": ["watch"], "dim": ["omar"], "move": [[AJ, "kill", 0]], "set": {"watch": {"value": 0.9}},
              "notes": [["top", "1.1 s, then 137", "danger"]]},
             {"say": "Kubernetes gives a grace period of 30 seconds by default. So a pod that ends with 137 got `SIGKILL`.",
              "voice": "Kubernetes gives a grace period of thirty seconds by default. So a pod that ends with one hundred thirty-seven got sig kill.",
              "mark": ["job"], "dim": ["omar"], "set": {"watch": {"value": 0.9}}},
             {"say": "Either the grace period ended, or the kernel killed it for its memory.",
              "mark": ["job"], "dim": ["omar"], "notes": [["top", "137: grace over, or memory", "plain"]]},
             {"say": "And never send `kill -9` to a zombie. It is already dead: reap it through its parent, or give the container an init.",
              "voice": "And never send kill dash nine to a zombie. It is already dead: reap it through its parent, or give the container an init.",
              "mark": ["table"], "dim": ["omar"]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["A model of the process table", "10 tests fail, then pass", "The JVM as PID 1, in a test"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text table",
             "./gradlew :os:test --tests 'sfz.os.l02.*'",
             "... all 10 failed.",
             "labs/os/src/main/kotlin/sfz/os/l02/ProcessTable.kt",
             "fun ExitStatus.shellCode(): Int = when (this) {",
             "    is ExitStatus.Exited -> code",
             "    is ExitStatus.Killed -> 128 + signal.number",
             "private fun terminate(p: Process, status: ExitStatus) {",
             "fun kill(pid: Int, signal: Signal) {",
             "fun waitpid(parent: Int, child: Int = -1): ...",
             "./gradlew :os:test --tests 'sfz.os.l02.*'",
             "All 10 tests in ProcessTableTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle: on the test Mac, all 10 failed.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle: on the test Mac, all ten failed.",
              "line": [0, 1]},
             {"say": "Open `ProcessTable.kt`. It is a small model of the process table, and `fork` and `exec` are given.",
              "voice": "Open process table dot K T. It is a small model of the process table, and fork and exec are given.",
              "line": [2]},
             {"say": "First write `shellCode`: the exit code, or 128 plus the number of the signal.",
              "voice": "First write shell code: the exit code, or one hundred twenty-eight plus the number of the signal.",
              "line": [3, 4, 5]},
             {"say": "Then write `exit`, with a helper that makes the zombie and gives its children PID 1. Then `kill` and `waitpid`.",
              "voice": "Then write exit, with a helper that makes the zombie and gives its children P I D one. Then kill, and wait P I D.",
              "line": [6, 7, 8]},
             {"say": "Run the tests until all 10 pass. The last test is the story of a JVM as PID 1.",
              "voice": "Run the tests until all ten pass. The last test is the story of a J V M as P I D one.",
              "line": [9, 10]},
         ]},
        {"part": 4, "title": "Back at the job desk, the table is short",
         "chips": ["Exec form `ENTRYPOINT`", "`--init` or `tini`", "Exit code 137 in a pod"],
         "show": BASE, "links": {OJ: "hide"}, "set": {"table": {"lines": ["line", "line"]}},
         "code": {"title": "Dockerfile", "lines": cut("text",
             "ENTRYPOINT java -jar app.jar",
             "ENTRYPOINT [\"java\", \"-jar\", \"app.jar\"]",
             "exec java")},
         "beats": [
             {"say": "Back at the job desk, each job gets its row, and each row goes away. The table is short, and each stop ends with 143.",
              "voice": "Back at the job desk, each job gets its row, and each row goes away. The table is short, and each stop ends with one hundred forty-three.",
              "mark": ["table"], "move": [[AJ, "req", 0], [AJ, "back", 1200, "back"]], "notes": [["top", "a short table", "mint"]]},
             {"say": "In your code, look first at the `ENTRYPOINT` of each Dockerfile. The shell form puts `sh` in front of the JVM.",
              "voice": "In your code, look first at the entry point of each Dockerfile. The shell form puts a shell in front of the J V M.",
              "mark": ["omar"], "line": [0], "notes": [["right", "shell form: sh first", "danger"]]},
             {"say": "Use the exec form, or `exec java` at the end of a script. Then the JVM is PID 1, and it gets `SIGTERM`.",
              "voice": "Use the exec form, or exec java at the end of a script. Then the J V M is P I D one, and it gets sig term.",
              "mark": ["omar"], "line": [1, 2], "notes": [["right", "exec form: JVM first", "mint"]]},
             {"say": "If the service starts other programs, add `--init` or `tini`. Then a real init reaps the orphans.",
              "voice": "If the service starts other programs, add the init flag or tini. Then a real init reaps the orphans.",
              "mark": ["table"]},
             {"say": "When a pod ends with 137, ask who sent `SIGKILL`, and why.",
              "voice": "When a pod ends with one hundred thirty-seven, ask who sent sig kill, and why.",
              "mark": ["job"], "notes": [["top", "137: who sent SIGKILL?", "plain"]]},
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
    out = ROOT / "content/story/os-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
