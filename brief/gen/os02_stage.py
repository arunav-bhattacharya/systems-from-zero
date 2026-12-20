"""The stage of lesson os-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the job desk of your async job API. A caller posts a job, gets an id, and one row in the job table
   keeps the state of the job.
2. The people: Anna, the caller (the shell, a parent process), and Omar, the admin who takes over the jobs of dead
   callers (PID 1). The job desk is the kernel, and the job table is the process table.
3. The stake: rows of finished jobs fill the table, and one day no new job can start. A stop of the job loses its
   pending ledger entries.
4. The search: one job from near: its row, its start (fork, exec) and its end (exit, wait).
5. The first fix: let the JVM be PID 1. It waits only for its own children, so the orphans stay as zombies (5 rows),
   and a shell in front of it eats SIGTERM (3.12 s, exit code 137).
6. The turn: a real init (--init) reaps each orphan, and SIGTERM first asks the job to stop: the hook flushes 3
   entries, and the exit status is 143. SIGKILL gives the job no say.
7. The return: the job table is short again, and each stop ends with 143. In your code: who is PID 1 in your
   Dockerfile?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the async job API of the lesson text
(a job id, a result row that waits until the caller fetches it, an admin who adopts the jobs of a dead caller). Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The job table, the desk, the job and the stopwatch are
on the centre line. Anna (left) and Omar (right) are a mirror pair: each has a link to the desk (u = -4, v = 4) and
a link to the job (v = -6, u = 6).
"""

AD, OD, AJ, OJ = "ad", "od", "aj", "oj"     # Anna to the desk, Omar to the desk, Anna to the job, Omar to the job

ROWS = ["line", "line", "line"]
STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. A job table stands on a board at the back, and the job desk with a clerk stands in "
           "front of it. Anna, the caller, stands on the left, and Omar, the admin, on the right. A job stands at the "
           "front, between them.",
    "legend": [["a new job: fork", "req"], ["the exit status: wait", "back"], ["a signal", "msg"],
               ["SIGKILL", "kill"]],
    "view": {"wide": [-350, -266, 700, 516], "phone": [-170, -272, 340, 500]},
    "slots": {
        "top": {"wide": [0, -246], "phone": [0, -252]},
        "left": {"wide": [-215, -90], "phone": [0, 182]},
        "right": {"wide": [215, -90], "phone": [0, 213]},
    },
    "things": {
        "table": {"kind": "LineSheet", "at": [-12, 12], "phone": [-12, 12], "name": "Job table", "tag": "over",
                  "opts": {"title": "jobs", "lines": ROWS}},
        "desk": {"kind": "ServiceDesk", "at": [-4, 4], "phone": [-6, 6], "name": "Job desk",
                 "opts": {"sign": "jobs", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "anna": {"kind": "Person", "at": [-4, -6], "phone": [-6, -1], "name": "Anna, the caller",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "omar": {"kind": "Person", "at": [6, 4], "phone": [1, 6], "name": "Omar, the admin",
                 "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                          "hair": "#1f1a17"}},
        "job": {"kind": "Person", "at": [6, -6], "phone": [1, -1], "name": "The job",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "laptop", "skin": "medium",
                         "hair": "#a0703c"}},
        "watch": {"kind": "Stopwatch", "at": [12, -12], "phone": [6, -6], "name": "Stop timeout",
                  "opts": {"value": 0.3}},
    },
    "links": {
        AD: ["anna", "desk", {"heads": "end"}],
        OD: ["omar", "desk", {"heads": "end"}],
        AJ: ["anna", "job", {"heads": "end"}],
        OJ: ["omar", "job", {"heads": "end", "variant": "dashed"}],
    },
    "steps": [
        {   # chapter 1, part 0: a process and its record
            "part": 0,
            "title": "Each job gets one row: a PID, a parent and a state",
            "chips": ["`/proc/<pid>/status`, `task_struct`", "PID, PPID and one state letter",
                      "`Z`: ended, and nobody collected it"],
            "show": ["table", "desk", "anna", "omar", "job"],
            "links": {OJ: "hide"},
            "beats": [
                {"say": "Your service is Anna. She posts a job, and the job desk gives it one row in the job table.",
                 "mark": ["anna"], "dim": ["omar"],
                 "move": [[AD, "req", 0], [AJ, "req", 900]],
                 "notes": [["top", "Anna: the parent process", "sand"]]},
                {"say": "In the code, the desk is the kernel, and each row is the record of one process, `task_struct`.",
                 "voice": "In the code, the desk is the kernel, and a row is the record of one process.",
                 "mark": ["table"], "dim": ["omar"],
                 "set": {"table": {"lines": ["line", "line", ["new", True]]}},
                 "notes": [["top", "a row: the record of one process", "sand"]]},
                {"say": "A row has the PID, the parent and the state: PID 7, parent 1.",
                 "voice": "A row has the P I D, the parent and the state: P I D seven, parent one.",
                 "mark": ["table"], "dim": ["omar"],
                 "notes": [["top", "Pid: 7, PPid: 1, State: R (running)", "plain"]]},
                {"say": "A job that sleeps shows `S`. A job that ended, and that nobody collected, shows `Z`.",
                 "voice": "A job that sleeps shows S. A job that ended, and that nobody collected, shows Z.",
                 "mark": ["job"], "dim": ["omar"],
                 "notes": [["top", "R runs, S sleeps, Z: ended, not collected", "plain"]]},
                {"say": "Rows of `Z` can fill the table, and then no job starts. How does a job start and end?",
                 "voice": "Rows of Z can fill the table, and then no job starts. How does a job start and end?",
                 "mark": ["table"], "dim": ["omar"],
                 "set": {"table": {"lines": ["clash", "clash", "clash"]}},
                 "notes": [["top", "a full table: no new process", "danger"]]},
            ],
        },
        {   # chapter 2, part 1: fork, exec and wait
            "part": 1,
            "title": "A job starts as a copy of Anna, then swaps its program",
            "chips": ["`fork`, then `execve`, then `wait4`", "`dup3` in the gap sends output to the file",
                      "A failed `execve` gives 127"],
            "show": ["table", "desk", "anna", "omar", "job"],
            "links": {OJ: "hide"},
            "beats": [
                {"say": "Anna runs `ls` with its output in a file. First `fork` copies her, as child 29.",
                 "voice": "Anna runs L S with its output in a file. First fork copies her, as child twenty-nine.",
                 "mark": ["job"], "dim": ["omar"],
                 "move": [[AJ, "req", 0]],
                 "notes": [["top", "fork: shell 28 makes child 29", "plain"]]},
                {"say": "In the gap, the copy still runs the code of Anna. It opens the file and puts it on descriptor 1.",
                 "voice": "In the gap, the copy still runs the code of Anna. It opens the file and puts it on descriptor one.",
                 "mark": ["job"], "dim": ["omar"],
                 "notes": [["top", "dup3(3, 1, 0): output to the file", "plain"]]},
                {"say": "Then `execve` swaps in `ls`. The open files stay, so `ls` writes to the file and never knows.",
                 "voice": "Then exec swaps in L S. The open files stay, so L S writes to the file and never knows.",
                 "mark": ["job"], "dim": ["omar"],
                 "notes": [["top", "execve(\"/usr/bin/ls\"): same PID", "mint"]]},
                {"say": "Anna sleeps in `wait4` until it returns 29 with status 0.",
                 "voice": "Anna sleeps in wait until it returns twenty-nine with status zero.",
                 "mark": ["anna"], "dim": ["omar"],
                 "move": [[AJ, "back", 0, "back"]],
                 "notes": [["top", "wait4 = 29, status 0", "mint"]]},
                {"say": "Here Anna asks at once. What if the job ends long before she asks?",
                 "mark": ["job"], "dim": ["omar"]},
            ],
        },
        {   # chapter 3, part 2: zombies and orphans
            "part": 2,
            "title": "A finished job keeps its row until its parent fetches it",
            "chips": ["`exit`, `SIGCHLD`, then `wait`", "A zombie keeps its PID; an orphan gets parent 1",
                      "A parent that never waits collects zombies"],
            "show": ["table", "desk", "anna", "omar", "job"],
            "links": {OJ: "hide"},
            "beats": [
                {"say": "This job exits at once with status 7. The desk frees its memory, but its row stays, with `Z`.",
                 "voice": "This job exits at once with status seven. The desk frees its memory, but its row stays, with Z.",
                 "mark": ["table"], "dim": ["job"],
                 "set": {"table": {"lines": ["line", "line", ["clash", True]]}},
                 "notes": [["top", "43 41 Z [zombie] <defunct>", "danger"]]},
                {"say": "That row is a zombie. You cannot kill it, because it is already dead.",
                 "mark": ["table"], "dim": ["job"],
                 "set": {"table": {"lines": ["line", "line", ["clash", True]]}}},
                {"say": "After 10 seconds Anna waits and gets status 7, and the row is gone. We call that step reaping.",
                 "voice": "After ten seconds Anna waits and gets status seven, and the row is gone. We call that step reaping.",
                 "mark": ["anna"],
                 "move": [[AJ, "back", 0, "back"]],
                 "notes": [["top", "parent reaped 43, exit status 7", "mint"]]},
                {"say": "Now Anna dies first. Her job is an orphan, and the desk gives it to Omar, PID 1.",
                 "voice": "Now Anna dies first. Her job is an orphan, and the desk gives it to Omar, P I D one.",
                 "mark": ["omar"], "dim": ["anna"], "links": {AJ: "hide", OJ: "dashed"},
                 "notes": [["top", "child 48: my parent is now 1", "sand"]]},
                {"say": "Omar must fetch the status of each job that he adopts. What if Omar never does?",
                 "mark": ["omar"], "dim": ["anna"], "links": {AJ: "hide", OJ: "dashed"}},
            ],
        },
        {   # chapter 4, part 3: PID 1 in a container
            "part": 3,
            "title": "A JVM as PID 1 never fetches the orphans of its scripts",
            "chips": ["`docker run --init`, or `exec java`", "5 rounds left 5 zombies with PPID 1",
                      "A shell as PID 1 eats `SIGTERM`"],
            "callout": ["warn", "Rule", "Check who is PID 1, and check that something reaps the orphans."],
            "show": ["table", "desk", "anna", "omar", "job"],
            "links": {AJ: "hide", OJ: "dashed"},
            "beats": [
                {"say": "In a container, Omar is your JVM, PID 1. Each receipt runs a script that leaves a `sleep` behind.",
                 "voice": "In a container, Omar is your J V M, P I D one. Each receipt runs a script that leaves a sleep behind.",
                 "mark": ["omar"], "dim": ["anna"],
                 "move": [[OJ, "req", 0]],
                 "notes": [["top", "Omar: the JVM as PID 1", "sand"]]},
                {"say": "Omar waits only for his own scripts. After 5 rounds, the table has 5 zombies.",
                 "voice": "Omar waits only for his own scripts. After five rounds, the table has five zombies.",
                 "mark": ["table"], "dim": ["anna"],
                 "set": {"table": {"lines": ["clash", "clash", "clash", "clash", "clash"]}},
                 "notes": [["top", "5 lines of Z [sleep] <defunct>, PPID 1", "danger"]]},
                {"say": "With `docker run --init`, a small init is PID 1. It reaps each orphan.",
                 "voice": "With the init flag, a small init is P I D one. It reaps each orphan.",
                 "mark": ["table"], "dim": ["anna"],
                 "set": {"table": {"lines": ["line", "line"]}},
                 "notes": [["top", "--init: /sbin/docker-init reaps them", "mint"]]},
                {"say": "PID 1 gets only the signals that it handles. With a shell there, `docker stop -t 3` took 3.12 s.",
                 "voice": "P I D one gets only the signals that it handles. With a shell there, a stop took about three seconds.",
                 "mark": ["omar"], "dim": ["anna"],
                 "notes": [["top", "sh as PID 1: 3.12 s, exit code 137", "danger"]]},
                {"say": "So how must a stop reach a job?",
                 "mark": ["job"], "dim": ["anna"]},
            ],
        },
        {   # chapter 5, part 4: SIGTERM and SIGKILL; back to the first scene
            "part": 4,
            "title": "`SIGTERM` asks the job to stop, and `SIGKILL` gives no say",
            "chips": ["`kill -TERM`, then `kill -KILL`", "143 after the hook, 137 with no hook",
                      "137 in a container: the grace period ended"],
            "show": ["table", "desk", "anna", "omar", "job", "watch"],
            "links": {OJ: "hide"},
            "set": {"table": {"lines": ["line", "line"]}},
            "beats": [
                {"say": "Now the job is a payment service with 3 pending ledger entries. Anna sends `SIGTERM`: please stop.",
                 "voice": "Now the job is a payment service with three pending entries. Anna sends sig term: please stop.",
                 "mark": ["job"], "dim": ["omar"],
                 "move": [[AJ, "msg", 0]]},
                {"say": "The shutdown hook flushes the 3 entries, and the exit status is 143.",
                 "voice": "The shutdown hook flushes the three entries, and the exit status is one hundred forty-three.",
                 "mark": ["job"], "dim": ["omar"],
                 "move": [[AJ, "back", 0, "back"]],
                 "notes": [["top", "flushed 3 pending ledger entries: 143", "mint"]]},
                {"say": "`SIGKILL` gives the job no say. Nothing prints, and the status is 137.",
                 "voice": "Sig kill gives the job no say. Nothing prints, and the status is one hundred thirty-seven.",
                 "mark": ["job"], "dim": ["omar"],
                 "move": [[AJ, "kill", 0]],
                 "notes": [["top", "137 = 128 + 9: no hook ran", "danger"]]},
                {"say": "`docker stop` sends `SIGTERM`, waits, then sends `SIGKILL`. Kubernetes waits 30 seconds by default.",
                 "voice": "Docker stop sends sig term, waits, then sends sig kill. Kubernetes waits thirty seconds by default.",
                 "mark": ["watch"], "dim": ["omar"],
                 "set": {"watch": {"value": 0.8}},
                 "notes": [["top", "SIGTERM, a wait, then SIGKILL", "plain"]]},
                {"say": "Back at the job desk, the table is short, and each stop ends with 143. Who is PID 1 in your Dockerfile?",
                 "voice": "Back at the job desk, the table is short; each stop ends with one hundred forty-three. Who is P I D one in your Dockerfile?",
                 "mark": ["table"],
                 "notes": [["top", "your Dockerfile: exec java, or --init", "mint"]]},
            ],
        },
    ],
}
