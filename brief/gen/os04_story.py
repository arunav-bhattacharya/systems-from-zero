#!/usr/bin/env python3
"""The story video of os-04, "CPU scheduling: EEVDF, nice and CPU quotas": writes content/story/os-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/os04_stage.py): the same CPU 0, the same
people and the same objects, and it plays alone.

The plan:
- The place: CPU 0 of your server. The scheduler gives out turns on it as a load balancer with weights gives out requests to its servers.
- The people: Anna, whose checkout loop must stay fast, and Ben, whose nightly totals job can wait. Both loops never wait, and both are on CPU 0. The signpost is the scheduler, the bucket is the CPU budget, and the stopwatch is the window of 100 ms.
- The stake: Ben's totals take half the CPU (5.00 s of 10.00 s) from checkout. Later, in a container, checkout stalls for up to 99 ms while CPUs are free.
- Steps 1 and 2 (part 1): two loops on CPU 0: about 1,720 turns of about 2.9 ms each; the timer interrupt (CONFIG_HZ=1000), the run queue and the scheduler.
- Steps 3 and 4 (part 2): nice values become weights (1024, 110, 335); strict priority starves Ben; 9.02 s against 0.98 s, 7.53 s against 2.47 s.
- Steps 5 to 7 (part 3): the virtual runtime; CFS took the smallest; EEVDF: eligible (lag), then the earliest virtual deadline; the 3 ms slice; schedstat.
- Steps 8 to 11 (part 4): a weight is no ceiling, so cpu.max is a budget; 4 busy threads spend 50 ms in 12.5 ms; a sequence diagram of one throttled period; 108 stalls of up to 99 ms; --cpus=2 keeps the shape; --cpuset-cpus does not.
- Steps 12 and 13 (part 5): the JVM reads cpu.max: 1 CPU and Serial under 0.5, G1 under 2; the count does not cap the busy threads; three things to read.
- Step 14: how to do it: the lab Scheduler.kt, round robin, weighted fair and EEVDF, and its 8 tests.
- The first fix that fails: strict priority for checkout. Ben's totals then get no CPU while checkout has work, and that can be forever. Later, a CPU limit of 2 read as two CPUs.
- The turn: weights (nice 10) give Ben about a tenth, never none, and EEVDF keeps the shares turn after turn; for the container, size the busy pools to the budget, or give whole CPUs with --cpuset-cpus.
- The real thing: spin.c and its output, the weight table of Nice, WeightedFair and Eevdf of the lab, schedstat, cpu.max, cpu.stat, CpuQuota.java and its output, -XshowSettings:system, in code panels.
- The cost or the limit: a weight shares only a busy CPU; a budget throttles every thread of the group until the period ends; the JVM rounds the quota up and does not cap your threads.
- The return: CPU 0 again: Anna gets her 90%, and Ben still finishes his totals. In your code, look for the CPU limit of each pod, nr_throttled in cpu.stat, and the size of each busy pool.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from os04_stage import STAGE, EQUAL, WEIGHTED   # noqa: E402
from flat import seq                             # noqa: E402

LAB = ROOT / "labs/os"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-os-01")
LESSON = json.loads((ROOT / "content/lessons/os-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")).replace("`", "")


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "spin": (LAB / "c/l04/spin.c").read_text(),
    "quota": (LAB / "src/demo/java/sfz/os/l04/demo/CpuQuota.java").read_text(),
    "sched": (LAB / "src/solution/kotlin/sfz/os/l04/Scheduler.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + [LESSON["lab"]["run"],
                                                                                   LESSON["lab"]["done_when"]])
             ).replace("`", ""),
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in RUN.glob("os04*.out"):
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


SA, SB, BA, BB = "sa", "sb", "ba", "bb"
CPU0 = ["cpu", "sign", "anna", "ben"]
BOX = ["cpu", "sign", "anna", "ben", "bucket", "watch"]
NO_BUDGET = {BA: "hide", BB: "hide"}
W = {"sign": {"arms": WEIGHTED}}

things = json.loads(json.dumps(STAGE["things"]))
links = json.loads(json.dumps(STAGE["links"]))
# the bottom of the video frame holds the captions: the stopwatch hangs on the left wall, above Anna
things["watch"]["at"] = [-14, 2]

SEQ_THROTTLE = seq(["4 busy threads", "Kernel", "cpu.max budget"], [
    {"from": "4 busy threads", "to": "Kernel", "label": "run, on 4 CPUs"},
    {"from": "Kernel", "to": "cpu.max budget", "label": "charge 50 ms in 12.5 ms"},
    {"from": "cpu.max budget", "to": "Kernel", "label": "quota spent", "kind": "reply"},
    {"from": "Kernel", "to": "4 busy threads", "label": "throttle: all stop", "kind": "reply"},
    {"from": "Kernel", "to": "Kernel", "label": "wait to the end of 100 ms"},
    {"from": "Kernel", "to": "cpu.max budget", "label": "new period: 50 ms"},
    {"from": "Kernel", "to": "4 busy threads", "label": "run again", "kind": "reply"},
], label="One period under --cpus=0.5: four threads spend 50 ms in 12.5 ms, and all wait to the end of the 100 ms")

STORY = {
    "slug": "os-04", "lesson": "os-04", "section": 0,
    "title": "Turns, weights and budgets: how Linux shares a CPU",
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
        # ================= part 1: two loops on one CPU take turns
        {"part": 0, "title": "Checkout and the nightly totals share CPU 0",
         "chips": ["Two loops on CPU 0", "Equal halves", "Checkout loses half"],
         "show": CPU0, "links": NO_BUDGET, "set": {"sign": {"arms": EQUAL}},
         "beats": [
             {"say": "This is CPU 0 of your server. Anna runs checkout, and her loop must stay fast.",
              "voice": "This is CPU zero of your server. Anna runs checkout, and her loop must stay fast.",
              "mark": ["anna"], "dim": ["ben"], "notes": [["left", "Anna: checkout", "sand"]]},
             {"say": "Ben runs the nightly totals, and his job can wait. Both loops never wait, and both run on CPU 0.",
              "voice": "Ben runs the nightly totals, and his job can wait. Both loops never wait, and both run on CPU zero.",
              "mark": ["ben"], "notes": [["right", "Ben: totals job", "sand"]]},
             {"say": "In the code, the signpost is the scheduler. It sends each turn of the CPU to one loop, as a load balancer sends requests.",
              "mark": ["sign"], "move": [[SA, "req", 0], [SB, "req", 700]], "notes": [["top", "the signpost: the scheduler", "sand"]]},
             {"say": "Now Ben's totals take half the CPU from checkout. Later, in a container, checkout stalls while CPUs are free.",
              "mark": ["anna"], "notes": [["top", "half the CPU to totals", "danger"]]},
             {"say": "First, how does one CPU serve two loops that never stop?",
              "mark": ["cpu"]},
         ]},
        {"part": 0, "title": "Each loop gets turns of about 2.9 ms",
         "chips": ["`taskset -c 0` and `spin.c`", "1,733 and 1,716 switches", "A loop never calls the kernel"],
         "show": CPU0, "links": NO_BUDGET, "set": {"sign": {"arms": EQUAL}},
         "code": {"title": "spin.c, and two loops on CPU 0", "lines": cut("spin box0",
             "while (now_s() - start < seconds) {",
             "  for (int i = 0; i < 10000; i++) work++;",
             "taskset -c 0 /tmp/spin 10 & ...",
             "pid 17 nice  0: 5.00 s of CPU in 10.00 s ...",
             "  ... (50%), switched out 1733 times",
             "pid 18 nice  0: 5.00 s of CPU in 10.00 s ...",
             "  ... (50%), switched out 1716 times")},
         "beats": [
             {"say": "The loop `spin.c` burns CPU and never waits. At the end, it prints its CPU time and how many times the kernel switched it out.",
              "voice": "The loop spin dot C burns CPU and never waits. At the end, it prints its CPU time and its count of switches.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "`taskset -c 0` keeps two copies on CPU 0 for 10 seconds. Make a guess: how many turns does each loop get?",
              "voice": "Task set keeps two copies on CPU zero for ten seconds. Make a guess: how many turns does each loop get?",
              "mark": ["cpu"], "line": [2]},
             {"say": "Each loop got 5.00 s of CPU, in 1,733 and 1,716 turns. So each turn is about 2.9 ms.",
              "voice": "Each loop got five seconds of CPU, in about one thousand seven hundred turns. So each turn is about two point nine milliseconds.",
              "mark": ["anna", "ben"], "line": [3, 4, 5, 6],
              "move": [[SA, "req", 0], [SB, "req", 600], [SA, "req", 1200], [SB, "req", 1800]],
              "notes": [["left", "5.00 s of 10.00 s", "plain"], ["right", "5.00 s of 10.00 s", "danger"]]},
             {"say": "Why does the kernel take the CPU back? A loop that never waits never calls the kernel, so a timer interrupts each CPU.",
              "mark": ["cpu"]},
             {"say": "The lab box kernel has `CONFIG_HZ=1000`: 1,000 timer interrupts each second. At each one, the kernel can stop the loop that runs.",
              "voice": "The lab box kernel has one thousand timer interrupts each second. At each one, the kernel can stop the loop that runs.",
              "mark": ["cpu"], "notes": [["top", "CONFIG_HZ=1000", "plain"]]},
             {"say": "Each CPU has a run queue: the tasks that are ready. The scheduler picks which task runs next, and for how long.",
              "mark": ["sign"], "move": [[SA, "req", 0], [SB, "req", 700]]},
             {"say": "Equal halves are fair to two equal loops. But Ben's totals can wait, and checkout cannot.",
              "mark": ["ben"]},
         ]},
        # ================= part 2: nice and weights
        {"part": 1, "title": "A nice value becomes a weight",
         "chips": ["`nice -n 10`", "Weights: 1024, 335, 110", "Strict priority starves"],
         "show": CPU0, "links": NO_BUDGET, "set": W,
         "code": {"title": "Scheduler.kt, the weight table", "lines": cut("sched",
             "const val NICE_0 = 1024",
             "/*   0 */ 1024, 820, 655, 526, 423,",
             "/*   5 */ 335, 272, 215, 172, 137,",
             "/*  10 */ 110, 87, 70, 56, 45,",
             "/*  15 */ 36, 29, 23, 18, 15,")},
         "beats": [
             {"say": "Here is a first fix: strict priority for checkout. Then Ben gets no CPU while Anna has work, and that can be forever.",
              "mark": ["ben"], "notes": [["right", "strict priority: none", "danger"]]},
             {"say": "So Ben starts his job with `nice -n 10`. The nice value goes from -20 to 19, and each process starts at 0.",
              "voice": "So Ben starts his job with nice ten. The nice value goes from minus twenty to nineteen, and each process starts at zero.",
              "mark": ["ben"]},
             {"say": "Any user can make a process nicer. A higher priority needs a permission: as a normal user, `nice -n -5` was denied.",
              "voice": "Any user can make a process nicer. A higher priority needs a permission: as a normal user, nice minus five was denied.",
              "mark": ["anna"]},
             {"say": "The kernel turns each nice value into a weight, from a table of 40 numbers. Nice 0 is 1024, nice 5 is 335, and nice 10 is 110.",
              "voice": "The kernel turns each nice value into a weight, from a table of forty numbers. Nice zero is one thousand twenty-four, nice five is three hundred thirty-five, and nice ten is one hundred ten.",
              "mark": ["sign"], "line": [0, 1, 2, 3], "notes": [["top", "1024 against 110", "plain"]]},
             {"say": "One nice level gives about 10% less CPU, with a factor of 1.25 between levels.",
              "voice": "One nice level gives about ten percent less CPU, with a factor of one point two five between levels.",
              "mark": ["sign"], "line": [1, 2]},
         ]},
        {"part": 1, "title": "At nice 10, Ben gets 10%, never none",
         "chips": ["1024 / 1134 = 90.3%", "9.02 s against 0.98 s", "Weights share a busy CPU only"],
         "show": CPU0, "links": NO_BUDGET, "set": W,
         "code": {"title": "two loops on CPU 0, with nice", "lines": cut("box1",
             "pid 23 nice  0: 9.02 s of CPU in 10.00 s ...",
             "pid 24 nice 10: 0.98 s of CPU in 10.00 s ...",
             "pid 35 nice  0: 7.53 s of CPU in 10.00 s ...",
             "pid 36 nice  5: 2.47 s of CPU in 10.00 s ...")},
         "beats": [
             {"say": "Each loop gets its weight divided by the sum of the weights. Make a guess for nice 0 against nice 10.",
              "voice": "Each loop gets its weight divided by the sum of the weights. Make a guess for nice zero against nice ten.",
              "mark": ["sign"]},
             {"say": "Anna gets 1024 of 1134: 90.3%. The run agrees: Anna got 9.02 s, and Ben got 0.98 s.",
              "voice": "Anna gets one thousand twenty-four of one thousand one hundred thirty-four: about ninety percent. The run agrees: Anna got nine seconds, and Ben got about one.",
              "mark": ["anna"], "line": [0, 1], "move": [[SA, "req", 0], [SA, "req", 500], [SA, "req", 1000], [SB, "req", 1500]],
              "notes": [["left", "9.02 s: 90%", "mint"], ["right", "0.98 s: 10%", "plain"]]},
             {"say": "Nice 0 against nice 5 is 1024 of 1359: 75.4%. Three runs gave 7.53 s against 2.47 s.",
              "voice": "Nice zero against nice five is about seventy-five percent. Three runs gave seven point five three seconds against two point four seven.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "Only the ratio of two weights counts. So nice 10 against nice 15 splits a CPU as nice 0 against nice 5.",
              "voice": "Only the ratio of two weights counts. So nice ten against nice fifteen splits a CPU as nice zero against nice five.",
              "mark": ["sign"]},
             {"say": "Weights divide only the time that loops compete for. A nice 19 loop alone on a free CPU gets all of it.",
              "voice": "Weights divide only the time that loops compete for. A nice nineteen loop alone on a free CPU gets all of it.",
              "mark": ["ben"], "notes": [["right", "alone: all of a CPU", "mint"]]},
             {"say": "But how does the kernel keep these shares, turn after turn?",
              "mark": ["sign"]},
         ]},
        # ================= part 3: EEVDF
        {"part": 2, "title": "Each loop has a virtual clock",
         "chips": ["vruntime: time × 1024 / weight", "Ben's clock: 9.3 times faster", "CFS: smallest clock first"],
         "show": CPU0, "links": NO_BUDGET, "set": W,
         "code": {"title": "Scheduler.kt, WeightedFair", "lines": cut("sched",
             "override fun pick(tasks: List<Task>): Task =",
             "  tasks.minBy { it.vruntime }",
             "override fun charge(task: Task, ...",
             "  task.vruntime += ms * Nice.NICE_0 / ...",
             "    ... task.weight")},
         "beats": [
             {"say": "The kernel keeps a virtual clock for each loop: its virtual runtime. It is the CPU time of the loop, times 1024 divided by its weight.",
              "voice": "The kernel keeps a virtual clock for each loop: its virtual runtime. It is the CPU time of the loop, times one thousand twenty-four, divided by its weight.",
              "mark": ["anna", "ben"], "line": [2, 3]},
             {"say": "For Anna at nice 0, the clock runs at real speed. For Ben at nice 10, it runs 9.3 times faster.",
              "voice": "For Anna at nice zero, the clock runs at real speed. For Ben at nice ten, it runs nine point three times faster.",
              "mark": ["ben"], "line": [3], "notes": [["right", "clock: 9.3 times faster", "plain"]]},
             {"say": "The old scheduler, CFS, ran the loop with the smallest clock. That loop is the furthest behind.",
              "voice": "The old scheduler, C F S, ran the loop with the smallest clock. That loop is the furthest behind.",
              "mark": ["sign"], "line": [0, 1]},
             {"say": "That gave the right shares. But a task had no way to ask for short, frequent turns.",
              "mark": ["sign"], "notes": [["top", "no short turns in CFS", "danger"]]},
             {"say": "Since Linux 6.6, the kernel moves to EEVDF: Earliest Eligible Virtual Deadline First. Linux 6.12 runs it.",
              "voice": "Since Linux six point six, the kernel moves to E E V D F: earliest eligible virtual deadline first. Linux six point twelve runs it.",
              "mark": ["sign"]},
         ]},
        {"part": 2, "title": "Of the loops owed time, the earliest deadline runs",
         "chips": ["Eligible: at or behind V", "Deadline: clock plus slice", "Pick: filter, then minimum"],
         "show": CPU0, "links": NO_BUDGET, "set": W,
         "code": {"title": "Scheduler.kt, Eevdf", "lines": cut("sched",
             "fun eligible(task: Task, ...",
             "  ... task.vruntime <= average(tasks) ...",
             "override fun pick(tasks: List<Task>): Task =",
             "  tasks.filter { eligible(it, tasks) }...",
             "  ....minBy { it.deadline }",
             "fun virtualSlice(task: Task): Double = ...",
             "  ... task.sliceMs * Nice.NICE_0 / ...")},
         "beats": [
             {"say": "EEVDF keeps the virtual clock and adds two ideas. The first is lag: V is the average clock of the ready loops, by weight.",
              "voice": "E E V D F keeps the virtual clock and adds two ideas. The first is lag: V is the average clock of the ready loops, by weight.",
              "mark": ["sign"]},
             {"say": "A loop at or behind V is owed time: it is eligible. A loop ahead of V waits, also when its deadline is first.",
              "mark": ["anna"], "line": [0, 1], "notes": [["left", "behind V: eligible", "mint"]]},
             {"say": "The second idea is the virtual deadline. It is the clock of the loop plus its slice, in virtual time.",
              "mark": ["ben"], "line": [5, 6]},
             {"say": "Of the eligible loops, the one with the earliest deadline runs. In the lab, that is a filter and then a minimum.",
              "mark": ["sign"], "line": [2, 3, 4], "move": [[SA, "req", 0], [SA, "req", 500], [SB, "req", 1000]]},
             {"say": "A light loop gets a far deadline in virtual time. So its turns come rarely.",
              "mark": ["ben"], "line": [5, 6]},
         ]},
        {"part": 2, "title": "Ben gets full turns, but rarely",
         "chips": ["A slice of 3 ms", "336 turns of 2.9 ms", "`/proc/<pid>/schedstat`"],
         "show": CPU0, "links": NO_BUDGET, "set": W,
         "code": {"title": "schedstat after 5 seconds", "lines": cut("box2",
             "sleep 5; cat /proc/$a/schedstat ...",
             "4512473982 489698749 247",
             "487560039 4507375358 170")},
         "beats": [
             {"say": "How long is a slice? In Linux 6.12, the base slice is 0.75 ms times one plus the log of the CPUs, at most 8.",
              "voice": "How long is a slice? In Linux six point twelve, it is zero point seven five milliseconds, times one plus the log of the CPUs.",
              "mark": ["cpu"]},
             {"say": "With 8 or more CPUs, that is 3 ms. The turns of 2.9 ms agree.",
              "voice": "With eight or more CPUs, that is three milliseconds. The turns of two point nine milliseconds agree.",
              "mark": ["cpu"], "notes": [["top", "a slice: 3 ms", "plain"]]},
             {"say": "Ben does not get shorter turns. At nice 10, his loop got 0.98 s in about 336 turns: 2.9 ms each.",
              "voice": "Ben does not get shorter turns. At nice ten, his loop got about one second in about three hundred thirty-six turns.",
              "mark": ["ben"], "move": [[SB, "req", 0]], "notes": [["right", "336 turns of 2.9 ms", "plain"]]},
             {"say": "The file `/proc/<pid>/schedstat` shows the same: the CPU time, the time on the run queue, and the turns.",
              "voice": "The sched stat file shows the same: the CPU time, the time on the run queue, and the turns.",
              "mark": ["sign"], "line": [0]},
             {"say": "After 5 seconds, Anna had run 4.51 s and waited 0.49 s. Ben had run 0.49 s and waited 4.51 s.",
              "voice": "After five seconds, Anna had run four point five one seconds, and waited zero point four nine. Ben had the opposite.",
              "mark": ["anna", "ben"], "line": [1, 2]},
             {"say": "A task can ask for its own slice with `sched_setattr`. A shorter slice gives earlier turns, not more CPU.",
              "voice": "A task can ask for its own slice with sched set attr. A shorter slice gives earlier turns, not more CPU.",
              "mark": ["sign"]},
             {"say": "Weights only share a busy CPU. So how do you put a cap on a container?",
              "mark": ["cpu"]},
         ]},
        # ================= part 4: CPU quotas
        {"part": 3, "title": "A CPU limit is a budget per 100 ms",
         "chips": ["`cpu.max`: quota and period", "`--cpus=0.5`: 50 ms of 100 ms", "Throttle: no thread runs"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "in the container", "lines": cut("box3 text",
             "cat /sys/fs/cgroup/cpu.max",
             "50000 100000",
             "availableProcessors() = 1")},
         "beats": [
             {"say": "Now checkout runs in a container. A weight is no cap: a task alone on a CPU gets all of it.",
              "mark": ["anna"], "dim": ["ben"]},
             {"say": "So the kernel has a second tool in the cgroup of each container: the file `cpu.max`. It holds a quota and a period.",
              "voice": "So the kernel has a second tool in the C group of each container: the file C P U max. It holds a quota and a period.",
              "mark": ["bucket"], "dim": ["ben"], "line": [0]},
             {"say": "`docker run --cpus=0.5` wrote `50000 100000`: 50 ms of CPU time in each 100 ms. The bucket is that budget.",
              "voice": "Docker run with half a CPU wrote fifty thousand and one hundred thousand microseconds: fifty milliseconds in each hundred. The bucket is that budget.",
              "mark": ["bucket"], "dim": ["ben"], "line": [1], "move": [[BA, "mine", 0], [BA, "mine", 400]],
              "notes": [["top", "50 ms per 100 ms", "plain"]]},
             {"say": "When the group spends its quota, the kernel throttles it. No thread of the group runs until the period ends.",
              "mark": ["watch"], "dim": ["ben"], "notes": [["top", "spent: all wait", "danger"]]},
             {"say": "The budget is CPU time, not CPUs. Make a guess: what do four busy threads do with 50 ms?",
              "voice": "The budget is CPU time, not CPUs. Make a guess: what do four busy threads do with fifty milliseconds?",
              "mark": ["bucket"], "dim": ["ben"]},
         ]},
        {"part": 3, "title": "4 busy threads spend 50 ms in 12.5 ms",
         "chips": ["`CpuQuota.java`", "Stalls of 99 to 104 ms", "46 of 46 periods throttled"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "CpuQuota.java, under --cpus=0.5", "lines": cut("quota box3 text",
             "long gap = now - prev;",
             "if (gap > 10_000_000) stalls...",
             "4 busy threads for 2.0 s used 1.0 s of CPU",
             "stalls over 10 ms: 108, longest 99 ms",
             "nr_periods 46",
             "nr_throttled 46")},
         "beats": [
             {"say": "Four busy threads on four CPUs spend 50 ms of CPU time in 12.5 ms of real time. Then they all wait.",
              "voice": "Four busy threads on four CPUs spend fifty milliseconds of CPU time in twelve and a half milliseconds. Then they all wait.",
              "mark": ["bucket"], "dim": ["ben"], "set": {"bucket": {"fill": 0}},
              "move": [[BA, "mine", 0], [BA, "mine", 300], [BA, "slow", 900]]},
             {"say": "`CpuQuota.java` counts each gap of more than 10 ms between two small units of work. A gap is a stall: the thread was ready and did not run.",
              "voice": "Cpu quota counts each gap of more than ten milliseconds between two small units of work. A gap is a stall: the thread was ready and did not run.",
              "mark": ["anna"], "dim": ["ben"], "line": [0, 1], "set": {"bucket": {"fill": 0}}},
             {"say": "Three runs gave 108, 111 and 92 stalls, the longest 99 to 104 ms.",
              "voice": "Three runs gave one hundred eight, one hundred eleven and ninety-two stalls, the longest about one hundred milliseconds.",
              "mark": ["watch"], "dim": ["ben"], "line": [2, 3], "set": {"bucket": {"fill": 0}, "watch": {"value": 0.95}},
              "notes": [["top", "108 stalls, longest 99 ms", "danger"]]},
             {"say": "In `cpu.stat`, `nr_periods` counts the periods with work, and `nr_throttled` the periods that spent the quota: 46 of 46.",
              "voice": "In the C P U stat file, the period count was forty-six, and the throttled count was forty-six too.",
              "mark": ["bucket"], "dim": ["ben"], "line": [4, 5], "set": {"bucket": {"fill": 0}, "watch": {"value": 0.95}}},
         ]},
        {"part": 3, "title": "One throttled period, from spend to refill",
         "chips": ["Spend 50 ms in 12.5 ms", "All threads stop", "Refill at 100 ms"],
         "flat": {"svg": SEQ_THROTTLE},
         "beats": [
             {"say": "Here is one period in order. The four threads run on four CPUs.",
              "n": 1, "hi": ["m0"]},
             {"say": "The kernel charges their CPU time to the budget. After 12.5 ms of real time, they spent the 50 ms.",
              "voice": "The kernel charges their CPU time to the budget. After twelve and a half milliseconds of real time, they spent the fifty milliseconds.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "So the kernel throttles the group. All four threads stop, also when other CPUs are free.",
              "n": 4, "hi": ["m3"]},
             {"say": "They wait to the end of the 100 ms window. That wait is the stall that checkout sees.",
              "voice": "They wait to the end of the one hundred millisecond window. That wait is the stall that checkout sees.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then a new period starts with a full budget, and the threads run again.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 3, "title": "A CPU set avoids the stalls of a limit",
         "chips": ["`--cpus=2`: 23 of 25 throttled", "`--cpuset-cpus=0,1`: no budget", "Same 4.0 s of CPU"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "--cpus=2, then --cpuset-cpus=0,1", "lines": cut("box3",
             "200000 100000",
             "stalls over 10 ms: 80, longest 59 ms",
             "nr_periods 25",
             "nr_throttled 23",
             "max 100000",
             "stalls over 10 ms: 1, longest 11 ms",
             "nr_throttled 0")},
         "beats": [
             {"say": "A larger limit keeps the shape. With `--cpus=2`, the budget is 200 ms in each period, and four threads spend it in 50 ms.",
              "voice": "A larger limit keeps the shape. With two CPUs, the budget is two hundred milliseconds in each period, and four threads spend it in fifty.",
              "mark": ["bucket"], "dim": ["ben"], "line": [0], "set": {"bucket": {"fill": 0}}, "move": [[BA, "slow", 0]]},
             {"say": "Three runs gave 80 to 84 stalls, the longest 59 to 63 ms, and 22 or 23 of 25 periods throttled.",
              "voice": "Three runs gave about eighty stalls, the longest about sixty milliseconds, and twenty-three of twenty-five periods throttled.",
              "mark": ["watch"], "dim": ["ben"], "line": [1, 2, 3], "set": {"bucket": {"fill": 0}, "watch": {"value": 0.6}},
              "notes": [["top", "80 stalls, longest 59 ms", "danger"]]},
             {"say": "Now give two CPUs a different way. `--cpuset-cpus=0,1` lets the group run only on CPUs 0 and 1, with no budget.",
              "voice": "Now give two CPUs a different way. A CPU set lets the group run only on CPUs zero and one, with no budget.",
              "mark": ["cpu"], "dim": ["ben"], "line": [4], "set": {"bucket": {"fill": 1}}},
             {"say": "The same threads got the same 4.0 s of CPU, with 1 to 6 stalls, the longest 11 to 15 ms.",
              "voice": "The same threads got the same four seconds of CPU, with one to six stalls, the longest under sixteen milliseconds.",
              "mark": ["anna"], "dim": ["ben"], "line": [5, 6], "set": {"bucket": {"fill": 1}, "watch": {"value": 0.15}},
              "notes": [["top", "CPU set: 1 stall", "mint"]]},
             {"say": "The Kubernetes documentation says it plainly: the kernel enforces CPU limits with throttles.",
              "voice": "The Kubernetes documentation says it plainly: the kernel enforces C P U limits with throttles.",
              "mark": ["bucket"], "dim": ["ben"]},
         ]},
        # ================= part 5: what the JVM sees
        {"part": 4, "title": "Under 0.5 CPU, the JVM sees 1: Serial",
         "chips": ["`-XshowSettings:system`", "Effective CPU Count: 1", "Serial, not G1"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "in two containers", "lines": cut("box4",
             "    Effective CPU Count: 1",
             "    CPU Quota: 50000us",
             "[0.002s][info][gc] Using Serial",
             "    Effective CPU Count: 2",
             "    CPU Quota: 200000us",
             "[0.002s][info][gc] Using G1")},
         "beats": [
             {"say": "The JVM reads `cpu.max` when it starts, and it sizes itself from it. Make a guess: how many CPUs does it see under 0.5?",
              "voice": "The J V M reads C P U max when it starts, and it sizes itself from it. Make a guess: how many CPUs does it see under one half?",
              "mark": ["anna"], "dim": ["ben"]},
             {"say": "`-XshowSettings:system` printed `Effective CPU Count: 1`. The JVM rounds the quota up to whole CPUs.",
              "voice": "The system settings printed an effective CPU count of one. The J V M rounds the quota up to whole CPUs.",
              "mark": ["anna"], "dim": ["ben"], "line": [0, 1], "notes": [["top", "the JVM sees 1 CPU", "plain"]]},
             {"say": "The box has 12 CPUs, and the JVM saw neither 12 nor one half.",
              "voice": "The box has twelve CPUs, and the J V M saw neither twelve nor one half.",
              "mark": ["cpu"], "dim": ["ben"]},
             {"say": "Many sizes follow that count. Under `--cpus=0.5`, the JVM chose the Serial garbage collector, and under `--cpus=2`, G1.",
              "voice": "Many sizes follow that count. Under half a CPU, the J V M chose the Serial garbage collector, and under two, G one.",
              "mark": ["anna"], "dim": ["ben"], "line": [2, 3, 4, 5]},
             {"say": "The carriers of virtual threads follow the same count.",
              "mark": ["anna"], "dim": ["ben"]},
         ]},
        {"part": 4, "title": "The count of CPUs does not cap your threads",
         "chips": ["16 threads spend 200 ms in 12.5 ms", "Read three things", "Size the busy pools"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "three things to read", "lines": cut("worked text",
             "cat /sys/fs/cgroup/cpu.max",
             "grep -E 'nr_(periods|throttled)' ...",
             "  ... /sys/fs/cgroup/cpu.stat; sleep 10",
             "java -XshowSettings:system -version 2>&1 ...",
             "  ... | grep -E 'Count|Quota'")},
         "beats": [
             {"say": "Now the usual mistake: a limit of 2 reads like two CPUs. But it is 200 ms of CPU time in each 100 ms.",
              "voice": "Now the usual mistake: a limit of two reads like two CPUs. But it is two hundred milliseconds of CPU time in each hundred.",
              "mark": ["bucket"], "dim": ["ben"], "notes": [["top", "2 is not 2 CPUs", "danger"]]},
             {"say": "A pool of 16 busy threads spends that budget in 12.5 ms, and then waits. Each extra busy thread makes the stall longer.",
              "voice": "A pool of sixteen busy threads spends that budget in twelve and a half milliseconds, and then waits. Each extra busy thread makes the stall longer.",
              "mark": ["bucket"], "dim": ["ben"], "set": {"bucket": {"fill": 0}}, "move": [[BA, "mine", 0], [BA, "slow", 600]]},
             {"say": "So when a Java service in a container has pauses, read three things. First, `cpu.max`: the budget.",
              "voice": "So when a Java service in a container has pauses, read three things. First, C P U max: the budget.",
              "mark": ["bucket"], "dim": ["ben"], "line": [0], "set": {"bucket": {"fill": 0}}},
             {"say": "Second, the throttled periods in `cpu.stat`, two times, 10 seconds apart.",
              "voice": "Second, the throttled periods in C P U stat, two times, ten seconds apart.",
              "mark": ["watch"], "dim": ["ben"], "line": [1, 2]},
             {"say": "Third, the count of CPUs that the JVM uses. Then size the busy pools to the budget, or use a CPU set.",
              "voice": "Third, the count of CPUs that the J V M uses. Then size the busy pools to the budget, or use a CPU set.",
              "mark": ["anna"], "dim": ["ben"], "line": [3, 4], "set": {"bucket": {"fill": 1}}},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Real output of `spin.c`", "8 tests fail, then pass", "Round robin, fair, EEVDF"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text",
             "./gradlew :os:test --tests 'sfz.os.l04.*'",
             "... all 8 failed.",
             "labs/os/src/test/resources/sfz/os/l04/spin-nice.txt",
             "labs/os/src/main/kotlin/sfz/os/l04/Scheduler.kt",
             "Write Nice.expectedShares and RoundRobin.pick.",
             "Write WeightedFair.pick and charge.",
             "... 90/10, 75/25, 50/50.",
             "Write Eevdf.eligible, pick and charge.",
             "All 8 tests in SchedulerTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests with Gradle: on the test Mac, all 8 failed.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests with Gradle: on the test Mac, all eight failed.",
              "line": [0, 1]},
             {"say": "Open `spin-nice.txt`: real output of the loop in the lab box. `Cpu.run` is written for you.",
              "voice": "Open spin nice dot T X T: real output of the loop in the lab box. The run function of the CPU is written for you.",
              "line": [2, 3]},
             {"say": "Write the shares and round robin first. Then the weighted fair scheduler, and the test against the lab box passes: 90/10, 75/25, 50/50.",
              "voice": "Write the shares and round robin first. Then the weighted fair scheduler, and the test against the lab box passes.",
              "line": [4, 5, 6]},
             {"say": "Last, write EEVDF: eligible, pick and charge. Run the tests until all 8 pass.",
              "voice": "Last, write E E V D F: eligible, pick and charge. Run the tests until all eight pass.",
              "line": [7, 8]},
         ]},
        {"part": 4, "title": "Back on CPU 0, Anna gets 90%",
         "chips": ["`nr_throttled` in `cpu.stat`", "`nice -n 10` for batch jobs", "Busy pools to the budget"],
         "show": BOX, "links": {BB: "hide"}, "set": dict(W, bucket={"fill": 1}, watch={"value": 0.1}),
         "code": {"title": "in your pod", "lines": cut("text worked",
             "cat /sys/fs/cgroup/cpu.max",
             "nr_throttled",
             "nice -n 10")},
         "beats": [
             {"say": "Back on CPU 0, Anna gets her 90%, and Ben still finishes his totals. The bucket of checkout lasts the whole window.",
              "voice": "Back on CPU zero, Anna gets her ninety percent, and Ben still finishes his totals. The bucket of checkout lasts the whole window.",
              "mark": ["anna", "ben"], "move": [[SA, "req", 0], [SA, "req", 500], [SB, "req", 1000], [BA, "mine", 1400]],
              "notes": [["left", "90%", "mint"], ["right", "10%, never none", "plain"]]},
             {"say": "In your code, look for the CPU limit of each pod. Do you see p99 spikes of 50 to 100 ms on a half-free node?",
              "voice": "In your code, look for the CPU limit of each pod. Do you see P ninety-nine spikes of fifty to one hundred milliseconds on a half free node?",
              "mark": ["bucket"], "line": [0]},
             {"say": "Then read `nr_throttled` in `cpu.stat`. A CPU limit throttles the pod.",
              "voice": "Then read the throttled count in C P U stat. A CPU limit throttles the pod.",
              "mark": ["watch"], "line": [1]},
             {"say": "And for a batch job on a shared host, use `nice -n 10`. It gets about a tenth of a busy CPU, and all of a free one.",
              "voice": "And for a batch job on a shared host, use nice ten. It gets about a tenth of a busy CPU, and all of a free one.",
              "mark": ["ben"], "line": [2]},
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
    out = ROOT / "content/story/os-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
