"""The stage of lesson os-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: CPU 0 of your server. The scheduler gives out turns on it as a load balancer with weights gives out
   requests to its servers.
2. The people: Anna, whose checkout loop must stay fast, and Ben, whose nightly totals job can wait. Both loops never
   wait, and both are on CPU 0.
3. The stake: Ben's totals take half the CPU (5.00 s of 10.00 s) from checkout. Later, in a container, checkout stalls
   for up to 99 ms while CPUs are free.
4. The search: count the turns: about 1,720 turns of about 2.9 ms for each loop.
5. The first fix: a weight for Ben (nice 10). Anna gets 9.02 s and Ben 0.98 s, never none. But a weight is no ceiling,
   so the container gets a budget (--cpus=0.5), and 4 busy threads spend it early: 108 stalls of up to 99 ms.
6. The turn: EEVDF gives each turn to the earliest deadline of the loops that are owed time, so the weights hold turn
   after turn. For the budget: size the busy pools to it, or give whole CPUs with --cpuset-cpus (1 to 6 stalls).
7. The return: CPU 0 again: Anna gets her 90%, and Ben still finishes his totals. In your code: read cpu.max,
   cpu.stat and the CPU count that the JVM saw.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the weighted load balancer (nginx
upstream weights) and the rate limit with a window of 100 ms of the lesson text. The signpost is the balancer, each
board shows a weight, and the bucket is the budget of the window (the same picture as a rate limit in the other
courses). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). CPU 0, the signpost, the bucket and the stopwatch are on
the centre line. Anna's loop (left) and Ben's loop (right) are a mirror pair with links from the signpost (u = -4,
v = 4). The bucket feeds Anna's loop along v = -7, and Ben's loop along u = 7.
"""

SA, SB, BA, BB = "sa", "sb", "ba", "bb"     # signpost to Anna, signpost to Ben, bucket to Anna, bucket to Ben


def arms(a, b, on=None):
    """The two boards of the signpost, toward Anna (-V) and toward Ben (U). The weights a and b are in the notes:
    a label on a board is too small to read."""
    return [{"dir": "-V", "label": "", "on": on == "a"}, {"dir": "U", "label": "", "on": on == "b"}]


EQUAL, WEIGHTED = arms("1024", "1024"), arms("1024", "110")
NO_BUDGET = {BA: "hide", BB: "hide"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor. CPU 0, an adding machine, stands at the back. A signpost in front of it has two boards "
           "with weights. Anna's checkout loop is on the left, and Ben's totals job is on the right. "
           "A bucket of tokens and a stopwatch stand at the front.",
    "legend": [["a turn on CPU 0", "req"], ["CPU time from the budget", "mine"], ["a stall: the budget is spent", "slow"]],
    "view": {"wide": [-350, -266, 700, 516], "phone": [-170, -282, 340, 540]},
    "slots": {
        "top": {"wide": [0, -246], "phone": [0, -262]},
        "left": {"wide": [-215, -90], "phone": [0, 202]},
        "right": {"wide": [215, -90], "phone": [0, 233]},
    },
    "things": {
        "cpu": {"kind": "Adder", "at": [-11, 11], "phone": [-12, 12], "name": "CPU 0", "tag": "over"},
        "sign": {"kind": "Signpost", "at": [-4, 4], "phone": [-5, 5], "name": "Scheduler",
                 "opts": {"arms": EQUAL}},
        "anna": {"kind": "Server", "at": [-4, -7], "phone": [-5, -1], "name": "Anna: checkout", "tag": "over"},
        "ben": {"kind": "Server", "at": [7, 4], "phone": [1, 5], "name": "Ben: totals job", "tag": "over"},
        "bucket": {"kind": "Bucket", "at": [7, -7], "phone": [1, -1], "name": "CPU budget",
                   "opts": {"fill": 1}},
        "watch": {"kind": "Stopwatch", "at": [12, -12], "phone": [6, -6], "name": "100 ms window",
                  "opts": {"value": 0.5}},
    },
    "links": {
        SA: ["sign", "anna", {"heads": "end"}],
        SB: ["sign", "ben", {"heads": "end"}],
        BA: ["bucket", "anna", {"heads": "end"}],
        BB: ["bucket", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: two loops on one CPU take turns
            "part": 0,
            "title": "Two loops on one CPU get turns of 2.9 ms, and half each",
            "chips": ["`taskset -c 0` and two `spin` loops", "5.00 s each in 10.00 s, about 1,720 turns",
                      "A loop that never waits keeps the CPU"],
            "show": ["cpu", "sign", "anna", "ben"],
            "links": NO_BUDGET,
            "beats": [
                {"say": "Two loops never wait, and `taskset -c 0` puts both on CPU 0. Anna runs checkout, and Ben runs the nightly totals.",
                 "voice": "Two loops never wait, and both run on CPU zero. Anna runs checkout, and Ben runs the nightly totals.",
                 "mark": ["cpu"],
                 "notes": [["top", "two loops pinned to CPU 0", "plain"]]},
                {"say": "Neither loop calls the kernel. So a timer interrupts the CPU 1,000 times each second.",
                 "voice": "Neither loop calls the kernel. So a timer stops the CPU one thousand times each second.",
                 "mark": ["cpu"],
                 "notes": [["top", "CONFIG_HZ=1000", "plain"]]},
                {"say": "In the code, the signpost is the scheduler. It picks the loop that runs next, and for how long.",
                 "mark": ["sign"],
                 "move": [[SA, "req", 0], [SB, "req", 700], [SA, "req", 1400]],
                 "notes": [["top", "the signpost: the scheduler", "sand"]]},
                {"say": "After 10 s, each loop got 5.00 s in about 1,720 turns. That is about 2.9 ms for each turn.",
                 "voice": "After ten seconds, each loop got five seconds in about seventeen hundred turns. That is about three milliseconds for each turn.",
                 "mark": ["anna", "ben"],
                 "move": [[SA, "req", 0], [SB, "req", 600], [SA, "req", 1200], [SB, "req", 1800]],
                 "notes": [["left", "5.00 s of 10.00 s", "plain"], ["right", "5.00 s of 10.00 s", "danger"]]},
                {"say": "Equal halves are fair to two loops. But Ben's totals can wait, and checkout cannot.",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 2, part 1: nice values become weights
            "part": 1,
            "title": "At nice 10, Ben gets about 10% of the CPU, never none",
            "chips": ["`nice -n 10`, `renice`", "1024 against 110: 9.02 s against 0.98 s",
                      "A higher priority needs `CAP_SYS_NICE`"],
            "show": ["cpu", "sign", "anna", "ben"],
            "links": NO_BUDGET,
            "set": {"sign": {"arms": WEIGHTED}},
            "beats": [
                {"say": "So Ben starts his job with `nice -n 10`. As in a load balancer, each nice value becomes a weight.",
                 "voice": "So Ben starts his job at nice ten. As in a load balancer, each nice value becomes a weight.",
                 "mark": ["sign"],
                 "notes": [["top", "nice 0: 1024, nice 10: 110", "sand"]]},
                {"say": "Each loop gets its weight divided by the sum of the weights. Anna gets 1024 / 1134, or 90.3%.",
                 "voice": "Each loop gets its weight divided by the sum of the weights. Anna gets about ninety percent.",
                 "mark": ["anna"],
                 "notes": [["left", "1024 / 1134 = 90.3%", "plain"]]},
                {"say": "The run agrees: Anna got 9.02 s, and Ben got 0.98 s.",
                 "voice": "The run agrees: Anna got about nine seconds, and Ben got about one second.",
                 "mark": ["anna", "ben"],
                 "move": [[SA, "req", 0], [SA, "req", 500], [SA, "req", 1000], [SB, "req", 1500]],
                 "notes": [["left", "9.02 s", "mint"], ["right", "0.98 s", "mint"]]},
                {"say": "With strict priority, Ben gets nothing while Anna has work. With weights, his totals still finish.",
                 "mark": ["ben"],
                 "notes": [["right", "a smaller share, never none", "mint"]]},
                {"say": "But how does the kernel keep these shares, turn after turn?",
                 "mark": ["sign"]},
            ],
        },
        {   # chapter 3, part 2: EEVDF
            "part": 2,
            "title": "Of the loops that are owed time, the earliest deadline runs",
            "chips": ["EEVDF in Linux 6.12, `kernel/sched/fair.c`", "Ben: full 2.9 ms turns, about 336 of them",
                      "A short slice gives early turns, not more CPU"],
            "show": ["cpu", "sign", "anna", "ben"],
            "links": NO_BUDGET,
            "set": {"sign": {"arms": WEIGHTED}},
            "beats": [
                {"say": "Linux 6.12 runs EEVDF. It keeps a virtual clock for each loop: its CPU time, times 1024 divided by its weight.",
                 "voice": "Linux six point twelve runs E E V D F. It keeps a virtual clock for each loop, scaled by its weight.",
                 "mark": ["sign"],
                 "notes": [["top", "virtual runtime = CPU time x 1024 / weight", "plain"]]},
                {"say": "Ben's clock runs 9.3 times faster. A loop at or behind the average is owed time: it is eligible.",
                 "voice": "Ben's clock runs about nine times faster. A loop at or behind the average is owed time.",
                 "mark": ["ben"],
                 "notes": [["right", "Ben's clock: 9.3 times faster", "plain"]]},
                {"say": "Each turn has a deadline: the clock plus the slice. Of the eligible loops, the earliest deadline runs.",
                 "mark": ["anna"],
                 "move": [[SA, "req", 0], [SA, "req", 700]],
                 "notes": [["left", "eligible, earliest deadline: runs", "mint"]]},
                {"say": "Ben does not get shorter turns. He gets full turns, but rarely: about 336 of them.",
                 "voice": "Ben does not get shorter turns. He gets full turns, but rarely: about three hundred of them.",
                 "mark": ["ben"],
                 "move": [[SB, "req", 0]],
                 "notes": [["right", "0.98 s in about 336 turns of 2.9 ms", "plain"]]},
                {"say": "Weights only share a busy CPU. So how do you put a ceiling on a container?",
                 "mark": ["bucket"], "add": ["bucket"]},
            ],
        },
        {   # chapter 4, part 3: the CPU quota
            "part": 3,
            "title": "A budget of 50 ms in each 100 ms, spent early, stalls all",
            "chips": ["`--cpus=0.5` writes `50000 100000` to `cpu.max`", "108 stalls, the longest 99 ms",
                      "Throttled in 46 of 46 periods"],
            "callout": ["warn", "Rule", "A CPU limit is a budget of time, not a number of CPUs."],
            "show": ["cpu", "sign", "anna", "ben", "bucket", "watch"],
            "set": {"sign": {"arms": WEIGHTED}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "Now checkout runs in a container with `--cpus=0.5`: 50 ms in each 100 ms.",
                 "voice": "Now checkout runs in a container with half a CPU: fifty milliseconds in each hundred.",
                 "mark": ["bucket"], "dim": ["ben"],
                 "notes": [["top", "cpu.max: 50000 100000", "sand"]]},
                {"say": "Her 4 busy threads spend the 50 ms in 12.5 ms of real time. Then the kernel throttles every thread.",
                 "voice": "Her four busy threads spend the budget in about twelve milliseconds. Then the kernel throttles every thread.",
                 "mark": ["bucket"], "dim": ["ben"], "set": {"bucket": {"fill": 0}},
                 "move": [[BA, "mine", 0], [BA, "mine", 300], [BA, "slow", 900]],
                 "notes": [["top", "the budget is spent: no thread runs", "danger"]]},
                {"say": "They wait for the next period. Three runs gave 92 to 111 stalls, the longest 99 to 104 ms.",
                 "voice": "They wait for the next period. Three runs gave about a hundred stalls, each up to a hundred milliseconds.",
                 "mark": ["watch"], "dim": ["ben"], "set": {"bucket": {"fill": 0}, "watch": {"value": 0.95}},
                 "notes": [["top", "stalls over 10 ms: 108, longest 99 ms", "danger"]]},
                {"say": "`cpu.stat` shows `nr_throttled 46` in `nr_periods 46`. A limit of 2 CPUs keeps the shape.",
                 "voice": "The stat file shows throttling in each period. A limit of two CPUs keeps the shape.",
                 "mark": ["anna"], "dim": ["ben"], "set": {"bucket": {"fill": 0}},
                 "notes": [["top", "nr_throttled 46 of nr_periods 46", "plain"]]},
                {"say": "With `--cpuset-cpus=0,1`, two whole CPUs and no budget give 1 to 6 stalls. And what does the JVM see?",
                 "voice": "With two whole CPUs and no budget, only a few stalls remain. And what does the J V M see?",
                 "mark": ["anna"], "dim": ["ben"], "set": {"bucket": {"fill": 1}},
                 "move": [[BA, "mine", 0]],
                 "notes": [["top", "--cpuset-cpus=0,1: 1 to 6 stalls", "mint"]]},
            ],
        },
        {   # chapter 5, part 4: the JVM sizes itself from the limit; back to the first scene
            "part": 4,
            "title": "Under 0.5 CPU the JVM sees 1 CPU, and picks Serial",
            "chips": ["`java -XshowSettings:system -version`", "Effective CPU Count: 1, `Using Serial`",
                      "16 busy threads still spend the budget"],
            "show": ["cpu", "sign", "anna", "ben", "bucket", "watch"],
            "set": {"sign": {"arms": WEIGHTED}},
            "links": {BB: "hide"},
            "beats": [
                {"say": "The JVM reads `cpu.max` at the start. Under `--cpus=0.5`, `availableProcessors()` returns 1, not 12.",
                 "voice": "The J V M reads the budget at the start. Under half a CPU, it counts one processor, not twelve.",
                 "mark": ["anna"], "dim": ["ben"],
                 "notes": [["top", "Effective CPU Count: 1", "plain"]]},
                {"say": "With that count, it uses the Serial collector. Under `--cpus=2`, it uses G1.",
                 "voice": "With that count, it uses the serial collector. Under two CPUs, it uses G one.",
                 "mark": ["anna"], "dim": ["ben"],
                 "notes": [["top", "Using Serial, and Using G1 at --cpus=2", "plain"]]},
                {"say": "The count does not cap your threads. 16 busy threads under `--cpus=2` spend the 200 ms in 12.5 ms.",
                 "voice": "The count does not cap your threads. Sixteen busy threads under two CPUs spend the budget in about twelve milliseconds.",
                 "mark": ["bucket"], "dim": ["ben"], "set": {"bucket": {"fill": 0}},
                 "move": [[BA, "mine", 0], [BA, "mine", 200], [BA, "slow", 700]],
                 "notes": [["top", "16 threads: a longer stall, same CPU time", "danger"]]},
                {"say": "Back on CPU 0, Anna gets her 90%, and Ben still finishes his totals.",
                 "voice": "Back on CPU zero, Anna gets her ninety percent, and Ben still finishes his totals.",
                 "mark": ["anna", "ben"], "set": {"bucket": {"fill": 1}},
                 "move": [[SA, "req", 0], [SA, "req", 600], [SB, "req", 1200]]},
                {"say": "So size the busy pools to the budget. What do `cpu.max` and `cpu.stat` say in your container?",
                 "voice": "So size the busy pools to the budget. What do the budget and the throttle count say in your container?",
                 "mark": ["bucket"], "set": {"bucket": {"fill": 1}},
                 "notes": [["top", "read cpu.max, cpu.stat, -XshowSettings", "mint"]]},
            ],
        },
    ],
}
