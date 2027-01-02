"""Lesson found-05, the page of the film "Four times the machine, the same night" (brief/FILM.md). Run: python3 brief/gen/found05.py

The running example is the one of the film: the payout job of Fernpay with 960,000 payments and 4,800 shops, 160 minutes of checks with one worker and 80 minutes of reports.
The boxes use the demos of the lab (labs/sim/src/demo/kotlin/sfz/found/l05). PayoutNightDemo has a real file, real workers and a real clock: its seconds are from a cloud computer
(Linux x86_64, 4 processors, JDK 21), brief/runs/found-05/night.log. ScalingDemo and QuorumDemo count, so they print the same everywhere (demos.log).
EXPECT comes from the log of the boxes (brief/runs/found-05/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import found05_parts as T
import found05_figs as F
from found05_stage import STAGE

lab = "labs/sim/src"
RUNS = ROOT / "brief/runs/found-05"
DEMOS, NIGHT = (RUNS / "demos.log").read_text(), (RUNS / "night.log").read_text()
assert DEMOS.rstrip().endswith("== end of demos.sh") and NIGHT.rstrip().endswith("== end of night.py")

# the numbers of the logs that the texts use
mid = {int(l.split()[0]): l.split()[1:] for l in re.search(r"== the middle.*?\n(.*?)\n==", NIGHT, re.S)[1].split("\n") if re.match(r" +\d", l)}
lost = [2_000_000 - int(x.replace(",", "")) for x in re.findall(r"same, run \d+\n.*\none sum for both: +([\d,]+)", DEMOS)]; assert len(lost) == 8
secs = [[int(v[:-1]) for v in re.findall(r"\d+%", l)] for l in re.search(r"== night 1 4.*?\n.*?\n(.*?)\n960", NIGHT, re.S)[1].split("\n")]
calm = secs[1:10]; assert all(c[1] == 100 for c in calm), secs      # the seconds 2 to 10: core 2 is full
rng = lambda i: (lambda v: f"{v[0]}% to {v[-1]}%" if v[0] != v[-1] else f"{v[0]}%")(sorted(c[i] for c in calm))
FILL = {"LOSTMIN": f"{min(lost):,}", "LOSTMAX": f"{max(lost):,}", **dict(zip(("ONE", "TWO", "THREE", "FOUR", "ALL"), map(rng, range(5)))),
        "TABLE": "| Workers | Checks before | Checks after | All before | All after |\n|---|---|---|---|---|\n" + "\n".join(f"| {n} | " + " | ".join(f"{v[i]} s" for i in (0, 3, 2, 5)) + " |" for n, v in sorted(mid.items()))}


def box(body): return {"lang": "bash", "title": "terminal", "src": f"""
if [ ! -x gradlew ]
then echo "STOP: go into the folder labs first"
else
{body.strip()}
fi
""".strip() + "\n"}


PAY = r"""
payout() {
  ./gradlew :sim:demo --console=plain -q \
    -P main=sfz.found.l05.demo.PayoutNightDemoKt \
    -P "args=$1"
}
"""
NODES = r"""
nodes() {
  ./gradlew :sim:demo --console=plain -q \
    -P main=sfz.found.l05.demo.ScalingDemoKt \
    -P "args=$1"
}
"""
TRIES = {
 "cores": {"title": "One worker checks, four make reports", "minutes": 4,
  "steps": ["Open a terminal in the folder `labs`. All boxes of this lesson run there. They change none of your own files, and you can run each one again, in any order.",
            "Open your program with the graph of the cores beside it, and look at it while the box runs.",
            "`if [ ! -x gradlew ]` asks: is the file `gradlew` missing here? `then` prints STOP in this case. `else` begins all other lines, and `fi` ends them.",
            "`getconf _NPROCESSORS_ONLN` prints the number of cores that your computer can use now.",
            "`./gradlew :sim:demo` starts a demo of the part `sim`. `-P main=` names the program, and `-P \"args=...\"` gives it words; the quotes keep them together.",
            "`--console=plain` and `-q` hide the messages of Gradle. The `\\` at the end of a line means: the command goes on in the next line.",
            "`night 1 4` plays a small night, a thousand times shorter: one worker for the checks, and four for the reports."],
  "code": box(r"""
getconf _NPROCESSORS_ONLN
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l05.demo.PayoutNightDemoKt \
  -P "args=night 1 4"
""")},
 "parts": {"title": "Each part with one worker", "minutes": 3,
  "steps": ["`payout() { ... }` makes a small command of its own. `$1` is the text after it, so `payout \"night 1 1\"` gives `night 1 1` to the demo.",
            "Before you run it: if the checks take 10 seconds, how long do the reports take?",
            "Calculate your own floor: how long does this small night take with very many workers for the reports?"],
  "code": box(PAY.strip() + "\npayout \"night 1 1\"")},
 "floor": {"title": "Five machines in one line", "minutes": 3,
  "steps": ["`for cores in 1 2 4 16 1000` does the line between `do` and `done` five times, each time with the next number.",
            "`$((160 + 80 / cores))` calculates with whole numbers. So 80 / 1000 is 0 here.",
            "Then change the two numbers: what if the checks take 80 minutes and the reports 160?"],
  "code": box(r"""
for cores in 1 2 4 16 1000
do echo "cores: $cores, minutes: $((160 + 80 / cores))"
done
""")},
 "cut": {"title": "Who reads the line on the cut?", "minutes": 3,
  "steps": ["The demo writes a file with four lines into a folder for temporary files. `cut 2` cuts it into two pieces. The sign ` / ` stands for the end of a line.",
            "Look at the end of piece 1 and the start of piece 2. What do two careless workers read there?",
            "Then look at the two lists of sums. Why does Rosa stand in both?",
            "`same`: two workers add to one sum. Your lost number is another one each time."],
  "code": box(PAY.strip() + "\npayout \"cut 2\"\npayout same")},
 "table": {"title": "The full table on your computer", "minutes": 5,
  "steps": ["`table` plays the small night six times: with 1, 2 and 4 workers, and each time in both ways.",
            "First it plays one night more, and compares all sums with it.",
            "The left half has one worker for the checks. In the right half, the file is cut.",
            "With fewer than four cores, your last line is not much better than the one before."],
  "code": box(PAY.strip() + "\npayout table")},
 "scale": {"title": "More nodes, and dearer talks", "minutes": 4,
  "steps": ["`settlement` is this job, `merchants` are the shops, and `one thread` is one worker.",
            "This demo is a simulation: `workers` are its machines. `payments/s` is the number of payments in one second, and `speed-up` is the old time divided by the new time.",
            "The first word is the price of one talk in milliseconds, the second one is the time of the start. So `2 20` means: a talk takes 2 ms.",
            "In each run, find the line with the smallest time. Where does it stand in the second one?",
            "`USL fit`, `alpha`, `beta` and `COST` are for the lab and for the last part of this page."],
  "code": box(NODES.strip() + "\nnodes \"0.5 20\"\nnodes \"2 20\"")},
 "stop": {"title": "A lost worker, and a lost zone", "minutes": 4,
  "steps": ["`stop` reads a small file with four workers. Worker 3 stops in its piece, and worker 1 reads this piece again. It counts two times: with the half sums, and without them.",
            "Half sums = the sums of a piece that is not ready.",
            "The second demo tries each way to lose some of six copies. `cases` is the number of ways, `writes ok` and `reads ok` are the ways in which it still works.",
            "`quorum` is the number of copies that must answer. The lesson about a database with no leader builds it."],
  "code": box(PAY.strip() + "\npayout stop\n" + r"""
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l05.demo.QuorumDemoKt""".strip())},
 "add": {"title": "Is one worker enough?", "minutes": 3,
  "steps": ["`add 1 2 4` reads and adds 960,000 payments, with no check and no reports. It does this with 1, 2 and 4 workers, nine times each, and prints the middle.",
            "Guess first: how long does one worker need?",
            "Compare the time of the last sum with the time of the full run."],
  "code": box(PAY.strip() + "\npayout \"add 1 2 4\"")},
}
AFTER = {
 "cores": "Your seconds are other ones, because this demo has a real clock. But worker 1 is busy for nearly all the time, and the others only for a small part. On the graph, the work can jump from core to core: it is still one worker.",
 "parts": "The checks take about two times as long as the reports, as in the big night: 160 and 80 minutes. The floor is the line of part 1, about {TEN} seconds here.",
 "floor": "From 16 to 1,000 cores you win five minutes. With 80 minutes of checks and 160 of reports, it is 240, 160, 120, 90 and 80 minutes. The floor is lower, so the same cores help much more.",
 "cut": "Piece 1 ends after the 2 of Adam, and piece 2 begins with his 0. Worker 1 reads the line to its end, so Adam gets 20 and not 2. Rosa has a payment in each piece, so the last sum is 500 + 40 = 540. In `same`, the two workers add 1 cent a million times each. Right is 2,000,000 cents, and only the way with a sum for each gets it.",
 "table": "Your seconds are other ones. This one run came near to the calculation: {BEFORE} and {NOW} seconds with four workers. In the seven runs above, the middle was 12.8 and 6.2. The speed of a rented machine changes, so measure more than one time.\n\nLook at the form: in the left half, the checks stay the same. In the right half, both parts get shorter. The program stops with an error if the sum of one shop is not the same in each run.",
 "scale": "With 0.5 ms, 48 is the best of these numbers. With 2 ms, it turns much earlier: 24 is the best, and 128 nodes are slower than four. This demo counts, so your numbers are the same.",
 "stop": "With the half sums, 100 lines count two times, and nearly each shop is wrong. Without them, all is right. The storage can lose one zone and still write, and one more copy and still read.",
 "add": "Your seconds are other ones. One worker needs about a second or less. This is longer than the 100 milliseconds of the simulation, because here it also reads the file and takes each line apart. So for this work alone, nobody needs a second machine.",
}
if (RUNS / "boxes.log").exists():
    b5 = re.search(r"== box 5\n.*?\n +4 (.*?)\n", (RUNS / "boxes.log").read_text(), re.S)[1].split(); AFTER["table"] = AFTER["table"].replace("{BEFORE}", b5[2]).replace("{NOW}", b5[5])
    AFTER["parts"] = AFTER["parts"].replace("{TEN}", dict(zip(range(8, 21), "eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()))[round(float(re.search(r"== box 2\n.*?checks: .*?([\d.]+) s", (RUNS / "boxes.log").read_text(), re.S)[1]))])
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]; assert len(boxes) == len(TRIES)
    for k, o in zip(TRIES, boxes): TRIES[k]["expect"] = "```text\n" + o.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
for k, t in TRIES.items(): t.setdefault("expect", AFTER[k])

D = lambda t, u, k="read": {"title": t, "url": u, "kind": k}
AURORA, COST = "https://web.stanford.edu/class/cs245/readings/aurora.pdf", "https://www.usenix.org/system/files/conference/hotos15/hotos15-paper-mcsherry.pdf"
RAC = "https://docs.oracle.com/en/database/oracle/oracle-database/19/racad/introduction-to-oracle-rac.html"
STORE = "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html"
BIG = "https://aws.amazon.com/blogs/aws/new-amazon-ec2-high-memory-u7inh-instance-on-hpe-server-for-large-in-memory-databases/"
REFS = {"rac": [D("Oracle: Introduction to Oracle RAC", RAC, "docs")],
        "store": [D("AWS: what happens to the data of an instance store", STORE, "docs"), D("Verbitski and others: Amazon Aurora (2017)", AURORA), D("AWS: the limits of Lambda", "https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html", "docs")],
        "cost": [D("McSherry, Isard and Murray: Scalability! But at what COST? (2015)", COST), D("AWS: a machine with 1,920 vCPUs and 32 TB of memory", BIG)]}
FIGS = {"parts": F.GPARTS, "floor": F.GFLOOR, "cut": F.GCUT, "night": F.night((float(mid[4][2]), float(mid[4][5]), float(mid[1][2]))), "share": F.GSHARE, "store": F.GSTORE}


def fun(name):
    """One top-level Kotlin function of the solution, read from disk."""
    src = (ROOT / lab / "solution/kotlin/sfz/found/l05/Scaling.kt").read_text()
    return re.search(rf"fun {name}\b.*?\n}}\n", src, re.S)[0].replace("(z - meanZ) } / points", "(z - meanZ) } /\n        points")


L = {
 "id": "found-05",
 "format": 2,
 "title": "Growing past one machine: shared-nothing, shared-disk and the cloud",
 "film": "found-05",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "Each night, a job calculates what the shops get. It takes four hours, and that is too long. Alice rents a machine that is four times as big, and the job still takes three hours.",
 "goal": "By the end, you can find the part of a job that holds up all workers. You can calculate the gain of a bigger machine before you pay. You can cut this part with no wrong sum. And you know what several machines can share.",
 "before": [
  {"id": "found-04", "idea": "Describe the work with numbers, and look at the largest customer and not only at the average one."},
  {"id": "found-03", "idea": "A fault is a part that stops working. A retry does the work again, and a number of its own makes sure that it counts only one time."}
 ],
 "warmup": {
  "q": "A job takes 1,025 seconds with one worker. For 25 seconds of it, only one worker can work. The other 1,000 seconds can be cut for any number of workers. How long does the job take with 1,000 workers?",
  "options": ["About 1 second", "About 26 seconds", "About 512 seconds", "Longer than with one worker"],
  "answer": 1,
  "why": "The 1,000 seconds become 1 second. The 25 seconds stay, so it is 26 seconds together. Even with a million workers, it is never under 25. This rule is the heart of the lesson."
 },
 "sections": T.sections(FIGS, TRIES, REFS, FILL),
 "analogy": T.ANALOGY,
 "in_your_world": "You meet this when a slow job of the night gets more threads, a bigger machine or more nodes, and the time hardly changes. Look for the place with one worker. It can be a loop over a file, or one connection to a database. It can also be one step at the end that puts all results together.\n\nMeasure the job with 1, 2 and 4 workers on a small file before you pay for more. If two workers still take more than three quarters of the time, write down the time of each part.",
 "mistake": "The usual mistake is to cut first and to compare later, or never. A wrong cut does not stop with an error. It loses the line on the cut, or reads it two times, or two workers write the same sum. The job is quick, and some shops get the wrong money. So run the old way and the new way on the same file, and compare each sum.",
 "compare": {
  "title": "One worker, and one piece for each worker",
  "a": {"label": "160 minutes", "lang": "kotlin", "title": "OneWorker.kt",
        "src": "fun checkAll(file: File): Sums {\n    val sums = Sums()\n    file.forEachLine { line ->\n        if (isGood(line)) {\n            sums.add(line)\n        }\n    }\n    return sums\n}"},
  "b": {"label": "40 minutes, with 4 cores", "lang": "kotlin", "title": "FourWorkers.kt",
        "src": "fun checkAll(file: File): Sums {\n    val own = List(4) { Sums() }\n    val workers = List(4) { k ->\n        thread {\n            file.piece(k) { line ->\n                if (isGood(line)) {\n                    own[k].add(line)\n                }\n            }\n        }\n    }\n    workers.forEach { it.join() }\n    return own.reduce(Sums::plus)\n}"},
  "note": "A sketch of part 1, for reading. `piece(k)` gives the lines that begin in piece k. `join` waits until a worker is ready, and only then the last line adds the four sums. The real code is in `PayoutNightDemo.kt`."
 },
 "worked": {
  "title": "From four measurements to the best number of nodes",
  "steps": [
   {"say": "The lab finds the point where more nodes are slower, with a formula. Begin with four lines of `ScalingDemo`. C says how many times more work N nodes do than one node.", "lang": "text",
    "code": "N    payments/s   C\n1       975,610    1.000\n8     6,334,125    6.492\n32   13,090,547   13.418\n64   13,122,843   13.451"},
   {"say": "The Universal Scalability Law has two prices: α for the serial share, and β for each pair of nodes that talk. With β = 0, it is Amdahl's law.", "lang": "text",
    "code": "C = N / D\nD = 1 + α(N - 1)\n      + βN(N - 1)"},
   {"say": "Two unknown numbers in a fraction are hard to find. So turn it into a straight line: for each N, calculate x and z. If the law is right, z = (α + β) + β x.", "lang": "text",
    "code": "x = N - 1\nz = (N / C - 1) / (N - 1)\n\nN = 8    x = 7    z = 0.03317\nN = 32   x = 31   z = 0.04467\nN = 64   x = 63   z = 0.05965"},
   {"say": "Put the best straight line through the points. How steep it is, is β. The place where it begins, at x = 0, is α + β.", "lang": "text",
    "code": "β = 0.000473\nα + β = 0.02992\nα = 0.02945"},
   {"say": "The most work comes at this number of nodes. The demo tried 32, 48 and 64, and 48 was the best of them.", "lang": "text",
    "code": "√((1 - α) / β)\n= √(0.97055 / 0.000473)\n≈ 45 nodes"}
  ]
 },
 "lab": {
  "title": "Fit the scaling curve, then find the COST",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l05/Scaling.kt", f"{lab}/main/kotlin/sfz/found/l05/Settlement.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, all 7 fail with `NotImplementedError`.",
   "Read `Settlement.kt`. It is finished: a job that adds up payments, with one worker and on a simulated cluster that shares nothing.",
   "In `Scaling.kt`, write `amdahl`, `usl` and `uslPeak`. The comment over each function gives its formula.",
   "Write `fitUsl`: the points of the straight line, and then the line itself. Read \"From four measurements to the best number of nodes\" above first.",
   "Write `cost`, and run the tests until all 7 pass."
  ],
  "hints": [
   "For the line: slope = Σ(x - x̄)(z - z̄) / Σ(x - x̄)², and intercept = z̄ - slope × x̄. The sign x̄ is the average of all x, and Σ means: add up for all points. Then β = slope and α = intercept - slope.",
   "`uslPeak` returns `Double.POSITIVE_INFINITY` when β is 0 or less. If the talks are free, the curve never turns.",
   "`cost` is the first number of workers, from 1 up, with a time under the one of the single loop. The same time does not count."
  ],
  "done_when": "All 7 tests in `ScalingTest` pass."
 },
 "drill": {
  "title": "The straight line, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `fitUsl(measured: Map<Int, Double>): UslFit`. It gets the work in one second for each number of workers, with 1 among them. It returns α, β and the number for one worker. Write down x and z before you write the code.",
  "answer": {"lang": "kotlin", "title": "Scaling.kt (reference answer)", "src": fun("fitUsl")}
 },
 "recap": [
  "Look at each core and each part of a job. The total hides one worker at its limit.",
  "The part with one worker is the serial part, and it is the floor: time = serial part + rest / cores.",
  "Cut it into pieces if no line needs the answer of the line before. A line belongs to the piece where it begins, and each worker has its own sums.",
  "After the cut, four full cores for one hour cost the same as one core for four hours.",
  "More machines share a disk or nothing, and they wait at the thing that they share. Each new node makes the work smaller and the talk longer.",
  "Count only full pieces, and keep the data apart from the machines that calculate. But first make one worker good."
 ],
 "quiz": [
  {"q": "A job has 30 minutes with one worker, and 90 minutes that can be cut. You take nine cores in place of one. How long does it take, and what is the floor?",
   "options": ["About 13 minutes, and there is no floor", "40 minutes, and the floor is 30", "40 minutes, and the floor is 10", "30 minutes, and the floor is 30"],
   "answer": 1,
   "why": "90 / 9 = 10, and 30 + 10 = 40 minutes. With very many cores, the 10 goes to 0, and 30 stays. 13 minutes is 120 / 9: this forgets that one part has one worker."},
  {"q": "On a machine with eight cores, a job runs for hours. The graph says that the machine is busy for 13%. No other program runs. What do you look for first?",
   "options": ["A machine with more cores", "A part of the job that only one worker does", "A broken core", "A larger disk"],
   "answer": 1,
   "why": "One of eight cores is 12.5%. So very likely one worker is at its limit and seven cores have nothing to do. More cores make the number smaller, and the job takes as long as before."},
  {"q": "You cut a file into four pieces at equal numbers of characters. Each worker reads all lines that begin in its piece, and reads its last line to the end. A cut comes exactly between two lines. What happens to the line behind the cut?",
   "options": ["Both workers read it", "Nobody reads it", "Only the worker behind the cut reads it", "Only the worker before the cut reads it"],
   "answer": 2,
   "why": "The line begins behind the cut, so it belongs to the piece behind it. The worker before the cut stops, because its last line ended exactly at the cut. The worker behind looks at the one character before the cut. It is the end of a line, so this worker skips nothing. The rule asks only where a line begins, so each line has one reader, for each place of the cut."},
  {"q": "A cluster gets four times as fast with each four times the cores, up to 512 cores. With 512 cores, the job takes 10 seconds. One good program on one core takes 60 seconds. How many cores does the cluster need to win against this program?",
   "options": ["86 cores", "512 cores", "6 cores", "1 core, because it grows so well"],
   "answer": 0,
   "why": "10 seconds x 512 cores = 5,120 seconds of work for one core. 5,120 / 60 = 85.3, so with 86 cores it needs under 60 seconds. This number is its COST. 60 / 10 = 6 compares the times and forgets how many cores the cluster used."},
  {"q": "A storage keeps six copies of the data. A write needs four of them. Why two copies in each of three zones, and not three copies in each of two zones?",
   "options": ["Three zones cost less than two", "If one zone fails, four copies are left and not three, so a write still works", "Disks in other zones break less often", "A read must come from three zones"],
   "answer": 1, "from": "found-03",
   "why": "A zone is a part that all its copies need, as the drive in the lesson on faults. It can take all of them away together. With 3 and 3, three copies are left, one too few for a write. With 2, 2 and 2, four are left."}
 ],
 "terms": [
  {"term": "Core", "plain": "The place in a machine that calculates. A machine with four cores can do four things at the same moment."},
  {"term": "Worker", "plain": "A part of a program that does one thing after the other. In code: often a thread."},
  {"term": "Batch job", "plain": "A job that takes a large amount of data together, with no person who waits for a single answer."},
  {"term": "Serial part", "plain": "The part of a job that only one worker does. It is the floor for the time of the job."},
  {"term": "Amdahl's law", "plain": "The serial part limits the gain from more workers: speed-up = 1 / (s + (1 - s) / N)."},
  {"term": "Scale up, scale out", "plain": "Take a bigger machine, or take more machines."},
  {"term": "Shared disk, shared nothing", "plain": "All nodes use one disk, or each node has its own disk and sends messages."},
  {"term": "COST", "plain": "The hardware that a system needs before it is faster than one good program on one core."}
 ],
 "explain_back": {
  "prompt": "A friend says: our job of the night is too slow, so we need 64 machines. Explain what you measure first, and why more machines can make a job slower.",
  "answer": "First I write down the time of each part, and how many workers do it. The part with one worker is the floor: no number of machines gets under it. So I cut this part first, and compare the result with the old one. Then I measure with 1, 2 and 4 workers. Often one machine with more cores is enough now. With 64 machines, each one has less work, but it must talk to 63 others. At some point, the talk grows more than the work gets smaller, and the job is slower."
 },
 "deeper": {
  "minutes": 8,
  "body": "Less over the network. A database writes each change two times: first a line in its log, and later the full page of its table. With a second copy in another zone, all this goes over the network. The Aurora paper (2017) measured 7.4 writes for one transaction with a mirrored MySQL. Aurora sends only the lines of the log, and the storage builds the pages itself: 0.95. In 30 minutes, it did 27,378,000 transactions against 780,000, on the same kind of machine.\n\nSmall pieces are quick to repair. Aurora cuts its data into pieces of 10 GB. If one copy is lost, a new one is made in about 10 seconds over a fast network. So a second loss in this short time is rare.\n\nWhy are clusters often slow for one line? In the COST paper, three researchers compared known systems with one simple program on a laptop. For one question on a graph with 1,468,365,182 edges, one system needed 1,784 seconds on 128 cores, and the simple program 15. It also used a better method, and this method is hard to cut. So a good method for one worker can win against a bad one for many.\n\nServerless can cost more. In 2023, a team of Prime Video moved one service from single functions into one program, and wrote that it costs over 90% less. This is one service with steady work, and no rule for all."
 },
 "sources": [D("Verbitski and others: Amazon Aurora: Design Considerations for High Throughput Cloud-Native Relational Databases (2017)", AURORA), D("McSherry, Isard and Murray: Scalability! But at what COST? (2015)", COST),
             D("Oracle Database 19c: Introduction to Oracle RAC", RAC, "docs"), D("AWS: Data persistence for Amazon EC2 instance store volumes", STORE, "docs"),
             D("DevClass: the Prime Video monitoring service (2023)", "https://devclass.com/2023/05/05/reduce-costs-by-90-by-moving-from-microservices-to-monolith-amazon-internal-case-study-raises-eyebrows/")]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-05.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.name)
