"""Lesson found-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found03.py

The running example: the payments company of the course. Its nightly job pays the shops (m-cafe, m-bikes, ...), and
its payment program serves 800 requests a second against a capacity of 1,000, the data of the lab
(labs/sim/src/main/kotlin/sfz/found/l03/RetryStorm.kt). Each number and each output in the text comes from a run on
the test Mac or from a source that the text names. The runs and the sources are listed in brief/retrofit/found-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew :sim:demo -Pmain={main} --console=plain -q" + (f" -Pargs={args}" if args else "")


def kt(path, main=None, args=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


def excerpt(path, first, last, main=None, args=None):
    """The lines of a lab file from the line that contains `first` to the line that contains `last`, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    b = next(i for i, l in enumerate(lines) if i >= a and last in l)
    body = lines[a:b + 1]
    pad = min(len(l) - len(l.lstrip()) for l in body if l.strip())
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
         "src": "\n".join(l[pad:] for l in body) + "\n", "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


DISK_DEMO = f"{lab}/demo/kotlin/sfz/found/l03/demo/DiskOddsDemo.kt"
ERR_DEMO = f"{lab}/demo/kotlin/sfz/found/l03/demo/ErrorHandlerDemo.kt"
STORM_DEMO = f"{lab}/demo/kotlin/sfz/found/l03/demo/RetryStormDemo.kt"
STORM_MAIN = "sfz.found.l03.demo.RetryStormDemoKt"

# ------------------------------------------------------------------ part 1
S0 = """A fault is one part that does not work. A failure is the whole service that misses its promise to the users. A design is reliable when faults occur and failures do not.

Take the payments company of this course. At 03:12, a disk dies in the computer of the payments database. Did the service fail? That depends on the design:

- If a second computer keeps a copy of the data and takes over in seconds, no card reader notices. The fault stays a fault.
- If this disk held the only copy, no payment works after 03:12, and the last payments can be lost. The fault is now a failure.

The lesson "Latency, percentiles and the tail" made the promise exact: a target, the SLO, such as 99.9% of payments answered well over 30 days. A failure is a miss of that target.

A fault-tolerant design survives named faults, up to a number: any one disk, any one computer, or one availability zone. An availability zone is one building of a cloud region, with its own power and network. No design survives each fault. A bug in each copy of the code defeats any number of spare computers. So ask of each design: which faults, and how many?

A part whose fault alone is a failure is a single point of failure. Examples: the one database with no copy, and the one load balancer in front of the servers. One engineer who alone can restart the nightly payout job is one too.

Two kinds of failure have different costs. An outage ends, and then payments work again. A payment that the system accepted and then lost stays wrong until a person finds it. So a payment system must refuse a payment before it accepts one that it can lose.

Next action: read the setup in the box, and mark each single point of failure."""


def spare(copy):
    def draw(s, x, y):
        s.card(x + 85, y, 150, 40, "Payment API", "sky")
        s.card(x + 10, y + 74, 140, 46, "Database", "stone", sub="disk dead")
        if copy:
            s.card(x + 170, y + 74, 140, 46, "Copy", "acc", sub="takes over")
            s.line(x + 190, y + 42, x + 228, y + 70, "ln", True)
            s.text(x + 160, y + 144, "payments go on: a fault", "cap mute")
        else:
            s.card(x + 170, y + 74, 140, 46, "No copy", "", sub="nothing to use")
            s.line(x + 130, y + 42, x + 92, y + 70, "ln", True)
            s.text(x + 160, y + 144, "payments stop: a failure", "cap mute")
    return draw


L0 = ("Two versions of one design. In each, the disk of the database is dead. With no copy, the payment API calls the "
      "dead database and payments stop: a failure. With a copy, the copy takes over and payments go on: a fault.")
V0 = [("Only one copy", spare(False)), ("A second copy", spare(True))]
FIG0 = figure(
    "The same dead disk is a failure with one copy and a fault with two",
    "One database with a dead disk, in two designs. An arrow is the path of a payment.",
    compare(L0, 152, *V0), compare(L0, 152, *V0, wide=False),
    "The copy helps only if the switch to it works. Test the switch before you count on it.")

SETUP = """two servers run the payments program, behind one load balancer
one PostgreSQL database keeps the payments
a copy of the database, updated with each payment, sits in the same rack
a Redis cache holds the balance of each shop
a nightly job pays the shops, on one computer, and one engineer knows its schedule
the two payment servers read the bank password from one file on one network drive
"""

# ------------------------------------------------------------------ part 2
S1 = """Count hardware faults with one number: the annualized failure rate (AFR), the share of parts that fail in one year. Then multiply it by the size of the fleet.

Backblaze stores files for its customers, and it publishes the failures of its hard drives. For 2025, it reported an AFR of 1.36% over 344,196 drives. For the second quarter of 2026, it reported 1.73%. The worst model was a 10 TB drive of about 8.5 years, at 9.33%. Old drives fail more.

The demo of the box does the multiplication. At 1.36%, a server with 12 disks has a 15.2% chance to lose a disk this year. A fleet of 10,000 disks loses about 136 disks a year, one each 2 or 3 days. At that size, a dead disk is a routine job, and the software must treat it so.

Memory and processors fail too:

- A Google study of 2009 found that about a third of its machines saw at least one memory error in a year. ECC memory corrects these errors. Each year, 1.3% of the machines got an error that ECC did not correct.
- Google reported in 2021 a few bad cores in each several thousand machines. A bad core computes a wrong result and reports no error: silent data corruption.

The fix for hardware faults is redundancy: more than one copy, on more than one disk. With 2 copies, the data is lost only when the second disk dies before the first copy is made again. With a 24-hour repair, the demo gives these chances per year for one piece of data:

- 1 copy: 1.37e-02, about 1 in 73.
- 2 copies: 1.03e-06, about 1 in a million.
- 3 copies: 5.78e-11.

The formula assumes that disks fail independently. They do not, quite. Drives of one batch share defects, and the disks of one rack share one power supply. So put the copies in different racks and zones, and make the repair fast.

Next action: run the demo, and guess the line for 5,000 mirrored pairs before it prints."""

FLEET = [("1.36% AFR, 1-day repair", "1.36%, 1 day", 0.51, "0.51%"), ("1.36% AFR, 1-week repair", "1.36%, 1 week", 3.53, "3.53%"),
         ("8% AFR, 1-day repair", "8%, 1 day", 17.34, "17.34%"), ("8% AFR, 1-week repair", "8%, 1 week", 73.65, "73.65%")]
L1 = ("Bars: the chance per year that some pair of 5,000 mirrored pairs loses its data. At an AFR of 1.36%, 0.51% with a "
      "one-day repair and 3.53% with a one-week repair. At an AFR of 8%, 17.34% and 73.65%.")
FIG1 = figure(
    "A week of repair makes a fleet of pairs about 7 times as likely to lose data",
    "The chance per year that some pair of 10,000 disks, as 5,000 mirrored pairs, loses its data.",
    bars([(a, v, t, "lilac") for a, _, v, t in FLEET], 80, L1, 1),
    bars([(b, v, t, "lilac") for _, b, v, t in FLEET], 80, L1, 1, wide=False),
    "Two runs of `DiskOddsDemo` on the test Mac: `AFR = 0.0136`, then `AFR = 0.08`. The formula assumes independent failures.")

# ------------------------------------------------------------------ part 3
S2 = """A disk fault hits one computer. A bug hits each computer that runs the code, at the same moment, because each copy gets the same input. Redundancy then copies the damage.

Three outages of 2025 show the pattern. Each company published a report:

- Google Cloud, 12 June: a policy change with blank fields reached every region within seconds. Code from 29 May read it with no error handling and no feature flag, and crashed on a null value.
- AWS, 19 and 20 October: a race condition in the DNS automation of DynamoDB left an empty DNS record for its endpoint in us-east-1. A race condition is two steps that run in an order that nobody planned. DynamoDB errors lasted from 11:48 PM to 2:40 AM Pacific time.
- Cloudflare, 18 November: a change of database permissions made a query return duplicate rows. A feature file doubled in size and went over a limit of the software, and the software failed across the network.

In each case, data that the system accepted as valid reached all machines at once, and it hit code that never saw that case. Roll out a change in stages. Check each input for size and missing fields, and keep the last good version. Put new code behind a feature flag, a switch that turns it off with no new release.

Error handlers hide many of these bugs. Yuan and others studied 198 failures of five data systems, Redis among them (OSDI 2014). In 92% of the catastrophic failures, the cause was wrong handling of an error that the software already saw. In 35%, the handler was trivial: empty or only a log line, an abort on a general exception, or a `TODO`. In 58%, a simple test of the handler finds the bug.

The hardest faults crash nothing. In a gray failure, the failure detector sees a healthy part, and the users see a broken one. Microsoft Azure reported VMs with a broken network after a driver bug. Their heartbeats came through a separate path, so nothing recovered until a user reported it. Check health through the path that the users take.

Next action: run the box, and guess what each handler reports."""


def servers(bug):
    def draw(s, x, y):
        s.card(x + 85, y, 150, 44, "Settings file", "acc" if bug else "stone", sub="blank fields" if bug else "good")
        for i, cx in enumerate((58, 160, 262)):
            s.line(x + 160 + (i - 1) * 30, y + 46, x + cx, y + 78, "ln", True)
            down = bug or i == 0
            s.card(x + cx - 48, y + 82, 96, 46, f"Server {i + 1}", "stone" if down else "mint",
                   sub=("crash" if bug else "disk dead") if down else "serves")
        s.text(x + 160, y + 148, "every copy stops: a failure" if bug else "two of three serve: a fault", "cap mute")
    return draw


L2 = ("Two versions of three servers that read one settings file. With a disk fault, server 1 is down and servers 2 and 3 "
      "serve. With a settings file that has blank fields, the same file reaches the three servers, and each one crashes.")
V2 = [("A disk fault", servers(False)), ("A bad settings file", servers(True))]
FIG2 = figure(
    "A disk fault stops one copy, and a bad settings file stops every copy",
    "Three copies of one program that read one settings file. An arrow is the path of the file.",
    compare(L2, 156, *V2), compare(L2, 156, *V2, wide=False),
    "The pattern of the Google Cloud outage of 12 June 2025, from its incident report. More copies do not help here.")

# ------------------------------------------------------------------ part 4 (the video "retry-storm" sits here)
S3 = """Retries can keep a server down after the cause is gone. The box below shows it: a slowdown of 5 seconds, and the service is still down at t = 59 s.

The lab simulates a server that can finish 1,000 requests a second. Clients send 800 new requests a second, so the server is 80% busy. A client waits 200 ms for an answer: its timeout. Then it gives up and sends the request again at once, up to 4 attempts in all. From t = 10 s to t = 15 s, a slow dependency cuts the server to 400 requests a second.

The trouble starts in the queue. Each second, 400 more requests come in than go out. After 0.2 s, 80 requests wait: 200 ms of work at the slow speed. From then on, each attempt waits longer than its timeout. Each new request becomes 4 attempts, so the server gets 3,200 attempts a second.

The server cannot see that a client gave up. It works through its queue, oldest first, and each answer goes to a client that left. Goodput is the rate of answers that a client still waits for. At t = 11 s, goodput was 0.

At t = 15 s, the server can do 1,000 a second again. That does not help, because 3,200 attempts a second come in. At t = 59 s, goodput was still 0, and 111,557 attempts waited in the queue.

Bronson and others (HotOS 2021) named this a metastable failure. A trigger puts the system in a bad state, and a sustaining effect keeps it there after the trigger is gone. Here the retries are the sustaining effect. Huang and others (OSDI 2022) studied 22 metastable failures at 11 organizations. At least 4 of 15 major AWS outages of a decade were metastable, and retries sustained more than half of the 22 failures.

Next action: run the box, and find the second where goodput drops to 0."""


def fig3(wide):
    return sequence(
        "Sequence with two parties during the storm: the client sends attempt 1 to the server, waits 200 ms with no answer "
        "and sends attempt 2. Then the server answers attempt 1, but nobody waits for it. The client sends attempt 3, and "
        "the queue grows: 3,200 attempts come in each second and at most 1,000 go out.",
        [("Client", "sky"), ("Server", "mint")],
        [("call", 0, 1, "attempt 1"), ("note", 0, ("200 ms, no answer", "200 ms"), "stone", "gives up"),
         ("call", 0, 1, "attempt 2"), ("reply*", 1, 0, ("answer to attempt 1: nobody waits", "answer 1: nobody waits")),
         ("note", 0, ("200 ms, no answer", "200 ms"), "stone", "gives up"), ("call", 0, 1, "attempt 3"),
         ("note", 1, "queue grows", "lilac", ("3,200 in, 1,000 out each second", "3,200 in, 1,000 out"))], wide=wide)


FIG3 = figure(
    "Each answer reaches a client that already gave up",
    "The messages of one request during the storm, from the top to the bottom.",
    fig3(True), fig3(False),
    "The order of `simulateStorm` in the lab. On the test Mac, goodput was 0 from t = 11 s to the end of the run at t = 59 s.")

# ------------------------------------------------------------------ part 5
S4 = """Give retries a budget, and let the server drop each attempt whose client gave up. The lab tried five rules on the same trigger. The second fix brought the service back when the trigger ended.

The results on the test Mac. A run recovers when goodput stays at 95% of the new requests from that second on:

- Retry up to 4 times at once: never.
- Exponential backoff with jitter, 4 attempts: never.
- No retries: at t = 24 s.
- A 10% retry budget: at t = 34 s.
- Retry up to 4 times, and the server drops expired attempts: at t = 15 s.

Backoff waits longer before each retry, two times as long each time, with a random part (jitter), so that clients do not retry together. It spreads the retries over time. But each attempt still times out, so their number stays the same: 3,207 attempts in the second t = 59 s.

No retries at all recovers at t = 24 s. But then each dropped connection on a normal day is an error for the user.

A retry budget caps the number. Each new request adds 0.1 of a token to a bucket, and each retry spends one token. So retries add at most 10% to the load, and the server never gets more than 880 attempts a second. It still recovers slowly, because it works through a backlog of attempts that nobody waits for.

Dropping expired work fixes that. Each attempt carries its deadline, and the server drops an attempt after its deadline and does no work on it. During the trigger, all 400 answers a second were useful. At t = 15 s the service was back, and in the next second it gave 880 good answers.

Next action: run the box with `budget`, then with `shed`, and compare the queues."""

RULES = [("Drop expired work", 15, "t = 15 s", "mint"), ("No retries", 24, "t = 24 s", "stone"),
         ("10% retry budget", 34, "t = 34 s", "stone"), ("Backoff with jitter", 60, "never", "stone"),
         ("Retry up to 4", 60, "never", "stone")]
L4 = ("Bars: the second from which goodput stays at 95% of new requests. The trigger ends at t = 15 s. Dropping expired "
      "work: t = 15 s. No retries: t = 24 s. A 10% retry budget: t = 34 s. Backoff with jitter and plain retries: never, "
      "by the end of the run at t = 59 s.")
FIG4 = figure(
    "Only dropping expired work brings goodput back the moment the trigger ends",
    "The second from which goodput stays at 95% of new requests. The trigger ends at t = 15 s.",
    bars(RULES, 60, L4, 0), bars(RULES, 60, L4, 0, wide=False),
    "Five runs of `RetryStormDemo` on the test Mac. \"never\" means not by the end of the run at t = 59 s.")

# ------------------------------------------------------------------ part 6
S5 = """Most outages start with a change that a person made. The Google SRE book says that roughly 70% of outages come from changes in a live system. Its answer: roll out in stages, find problems fast and correctly, and roll back safely.

Amazon S3, on 28 February 2017, is the known example. An engineer of the S3 team ran a command from an established playbook to remove a few servers. One input of the command was wrong, and the command removed many more servers. Among them were servers of two subsystems, index and placement, that each S3 request in the region needs. Both needed a full restart. AWS had not restarted them fully in its larger regions for many years, and the restart was slow.\n\nThe outage started at 9:37 AM PST, and S3 worked normally at 1:54 PM.

"Human error" is where the search starts. The engineer followed the playbook. The useful question is: why did one wrong input remove so much? AWS changed the tool. It now removes capacity more slowly, and it does not let a subsystem go below its minimum capacity.

Two habits make teams better:

1. A blameless post-mortem: a written record of the incident, its harm, its causes and its actions. It assumes that each person acted reasonably with the facts of that moment. A person who expects blame hides facts, and then nobody learns.
2. Chaos engineering: define the steady state, for example the share of card payments that succeed. Predict that it stays. Then cause a real fault, such as a crashed server or a cut network link, and look for a difference. Chaos Monkey of Netflix stops random instances in production.

Both habits come back to the finding of Yuan: the worst bugs hide in recovery code that never ran. So run that code, at a time that you choose.

Next action: do the box, and rewrite the three post-mortem lines."""

FIG5 = figure(
    "One wrong input started a restart that nobody had run for years",
    "The S3 outage of 28 February 2017, from left to right. Times in PST.",
    flow("Flow in four stages: at 9:37 AM one input of a command is wrong. Many servers of the index and placement "
         "subsystems are removed. The two subsystems need a full restart, which nobody ran for years. At 1:54 PM S3 works normally.",
         [("9:37 AM", "one input wrong", "peach"), ("Servers removed", "index, placement", "stone"),
          ("Full restart", "not run in years", "acc"), ("1:54 PM", "S3 works normally", "mint")]),
    flow("Flow in four stages: at 9:37 AM one input is wrong. Servers of index and placement are removed. They need a "
         "full restart, not run in years. At 1:54 PM S3 works normally.",
         [("9:37 AM", "one input wrong", "peach"), ("Servers removed", "index and placement", "stone"),
          ("Full restart", "not run in years", "acc"), ("1:54 PM", "S3 works normally", "mint")], wide=False),
    "From the AWS summary of the event. The fix limits the tool: it removes capacity slowly and keeps each subsystem above its minimum.")

# ------------------------------------------------------------------ the record
STORM_EXPECT_RETRY = """```text
-- retry up to 4 attempts: recovered at never
   t   new  attempts  goodput  wasted  queued
   5   800       800      800       0       0
  10   800      1757      161     239    1357
  11   800      3200        0     400    4157
  15   800      3200        0    1000   14757
  20   800      3200        0    1000   25757
  59   800      3200        0    1000  111557
```

The output is shortened to six rows. `new` is the new requests of the second, and `attempts` adds the retries. `wasted` counts the answers that nobody waited for, and `queued` is the length of the queue. Goodput falls to 0 in the second t = 11 s, and it stays 0.\n\nAt t = 15 s the server finishes 1,000 a second, and each of the 1,000 answers is wasted. The simulation counts; it does not time. So your output is the same."""

STORM_EXPECT_FIX = """```text
-- retry budget, 10%: recovered at t=34s
   t   new  attempts  goodput  wasted  queued
  11   800       880        0     400     937
  15   800       880        0    1000    2257
  30   800       880        0    1000     457
  40   800       800      800       0       0
-- retry up to 4, server sheds expired work: recovered at t=15s
   t   new  attempts  goodput  wasted  queued
  11   800      2000      400       0     404
  15   800       978     1000       0      80
  16   800       800      880       0       0
```

The output is shortened. With the budget, attempts stay at 880 a second. But the server spends the trigger on old attempts, and goodput is 0 until the backlog is gone. With shedding, the queue holds about 400 attempts at most. Each answer is useful: 400 a second during the trigger, 1,000 at t = 15 s."""

L = {
 "id": "found-03",
 "format": 2,
 "title": "Faults, failures and the people who run systems",
 "minutes": 65,
 "goal": "By the end, you can tell a fault from a failure, and estimate disk failures and what extra copies buy. You can show how retries keep a service down, and how staged changes and blameless reviews stop faults from becoming failures.",
 "before": [
  {"id": "found-02", "idea": "An SLO is a target for one measurement over a window, such as 99.9% of payments answered well over 30 days."},
  {"id": "found-02", "idea": "An idempotency key lets the bank charge a repeated request one time only."},
  {"id": "found-01", "idea": "Derived data, such as a cache, can be built again from the system of record."}
 ],
 "warmup": {
  "q": "A server can answer 1,000 requests a second, and 800 arrive each second. A dependency slows it to 400 a second for 5 seconds. Clients give up after 200 ms and send again, up to 4 attempts. Then the dependency is fast again. When is the service back?",
  "options": ["About 1 second after the slowdown ends, when the queue is empty",
              "About 5 seconds after the slowdown ends, as long as it lasted",
              "Not by the end of the run, 44 seconds after the slowdown",
              "At once: the server restarts and starts with an empty queue"],
  "answer": 2,
  "why": "On the test Mac, the lab simulation still had goodput 0 at t = 59 s, with 111,557 attempts in the queue. Each attempt timed out, so each request became 4 attempts: 3,200 a second against a capacity of 1,000. The first two choices assume that the queue empties, and that occurs only when less work comes in than the server can do."
 },
 "sections": [
  {"h": "A part breaks, but does the service? Faults and failures", "body": S0, "figure": FIG0,
   "try": {"title": "Find the single points of failure", "minutes": 4,
    "steps": ["Read the setup in the box. Each line is one part of the payments company.",
              "For each part, ask: if this part alone breaks, do card payments stop? Do the shops still get paid?",
              "Write each single point of failure. For each fault that the design survives, write what must be true."],
    "code": {"lang": "text", "title": "the setup", "src": SETUP},
    "expect": "The single points of failure:\n\n- The one load balancer in front of the two servers.\n- The network drive. If it is down, neither server can read the bank password, so both fail together. One shared part cancels the spare server.\n- The rack. The database and its copy share one power supply, so one power fault stops both.\n- For the payouts, the one computer and the one engineer. Card payments go on, but the shops do not get paid.\n\nThe design survives the loss of one payment server. It survives a dead database disk if the switch to the copy works and somebody tested it. It survives a lost Redis cache if the code then reads the database. The cache is derived data, so its loss costs speed, not facts."}},
  {"h": "Disks, memory and processors: rare for one machine, routine for thousands", "body": S1, "figure": FIG1,
   "refs": [{"title": "Backblaze Drive Stats for 2025", "url": "https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/", "kind": "read"},
            {"title": "Backblaze Drive Stats for Q2 2026", "url": "https://www.backblaze.com/blog/backblaze-drive-stats-for-q2-2026/", "kind": "read"},
            {"title": "Schroeder, Pinheiro and Weber: DRAM Errors in the Wild (SIGMETRICS 2009)", "url": "https://www.cs.toronto.edu/~bianca/papers/sigmetrics09.pdf", "kind": "read"},
            {"title": "Hochschild et al.: Cores that don't count (HotOS 2021)", "url": "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s01-hochschild.pdf", "kind": "read"}],
   "try": {"title": "Count disk failures and lost data", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before it prints, guess the yearly chance that some pair of 5,000 mirrored pairs loses its data.",
              "In `DiskOddsDemo.kt`, set `AFR` to `0.08`, near the worst old drives of the Backblaze report. Run it again.",
              "Compare the fleet lines of the two runs. Then set `AFR` back to `0.0136`."],
    "code": kt(DISK_DEMO, "sfz.found.l03.demo.DiskOddsDemoKt"),
    "expect": "```text\nAFR 1.36%, repair 24 h\n     12 disks:    0.2 failures a year expected, chance of at least one: 15.2%\n  1,000 disks:   13.6 failures a year expected, chance of at least one: 100.0%\n 10,000 disks:  136.0 failures a year expected, chance of at least one: 100.0%\n\none piece of data on N disks, chance per year of losing every copy:\n  1 copy : 1.37e-02\n  2 copies: 1.03e-06\n  3 copies: 5.78e-11\n10,000 disks as 5,000 mirrored pairs: chance some pair loses its data this year: 0.51%\nsame pairs, repair takes a week instead of a day: 3.53%\n\ncheck: 2 copies, 1 failure per 1,000 h, 10 h repair, 2e+07 hours: formula 400 losses, simulation 385\n```\n\nThe fleet of pairs has about 1 chance in 200 a year to lose some data. A week of repair makes it about 7 times as large. The last line checks the formula against a simulation at high failure rates. With `AFR = 0.08`, one pair has 3.81e-05 a year, and the fleet line is 17.34% (73.65% with a week of repair). The demo counts and does not time, so your output is the same."}},
  {"h": "One bug, every machine: software faults and health checks that lie", "body": S2, "figure": FIG2,
   "refs": [{"title": "Google Cloud incident report, 12 June 2025", "url": "https://status.cloud.google.com/incidents/ow5i3PPK96RduMcb1SsW", "kind": "read"},
            {"title": "AWS: Summary of the DynamoDB service disruption in us-east-1, October 2025", "url": "https://aws.amazon.com/message/101925/", "kind": "read"},
            {"title": "Cloudflare: the outage of 18 November 2025", "url": "https://blog.cloudflare.com/18-november-2025-outage/", "kind": "read"},
            {"title": "Yuan et al.: Simple Testing Can Prevent Most Critical Failures (OSDI 2014)", "url": "https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf", "kind": "read"},
            {"title": "Huang et al.: Gray Failure, the Achilles' Heel of Cloud-Scale Systems (HotOS 2017)", "url": "https://www.microsoft.com/en-us/research/wp-content/uploads/2017/06/paper-1.pdf", "kind": "read"}],
   "try": {"title": "Run three error handlers against one fault", "minutes": 3,
    "steps": ["From the `labs` folder, run the demo. A nightly job sends five payouts to a fake bank.",
              "The upload for `m-bikes` fails one time in the first three runs, and each time in the last run.",
              "Before it prints, guess what each version reports, and how many payouts the bank got.",
              "Write one test that catches the first version."],
    "code": kt(ERR_DEMO, "sfz.found.l03.demo.ErrorHandlerDemoKt"),
    "expect": "```text\n-- swallow the exception, one dropped connection\n    reports: job finished: OK\n    the bank received 4 of 5 payouts\n-- log and continue, one dropped connection\n    warn: upload for m-bikes failed: connection reset by peer\n    reports: job finished: OK (1 warnings)\n    the bank received 4 of 5 payouts\n-- retry, then fail the job, one dropped connection\n    reports: job finished: OK\n    the bank received 5 of 5 payouts\n-- retry, then fail the job, bank keeps failing\n    reports: job FAILED: no payout for [m-bikes], settlement blocked\n    the bank received 4 of 5 payouts\n```\n\nThe first two versions report OK, and `m-bikes` does not get paid. The third retries, so the dropped connection does no harm. When the bank keeps failing, the job fails loudly, and a person learns it the same night. The test: make `bank.upload` throw for one shop, and expect the job to fail. The retry is safe only because the bank drops a repeated payout with the same idempotency key."}},
  {"h": "Retry storms: when trying again keeps the outage going", "body": S3, "figure": FIG3,
   "refs": [{"title": "Bronson et al.: Metastable Failures in Distributed Systems (HotOS 2021)", "url": "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf", "kind": "read"},
            {"title": "Huang et al.: Metastable Failures in the Wild (OSDI 2022)", "url": "https://www.usenix.org/system/files/osdi22-huang-lexiang.pdf", "kind": "read"}],
   "try": {"title": "Tip a service into a retry storm", "minutes": 4,
    "steps": ["Read the excerpt: one line sends the retry, and one loop serves the queue.",
              "From the `labs` folder, run the demo with `-Pargs=retry`, as the box shows.",
              "Before you read the rows, guess the goodput at t = 20 s.",
              "Find the second where goodput drops to 0, and the queue at t = 59 s."],
    "code": excerpt(STORM_DEMO, "// 3. the server works through its queue", "else retries +=", STORM_MAIN, "retry"),
    "expect": STORM_EXPECT_RETRY}},
  {"h": "Out of the storm: a retry budget and dropping expired work", "body": S4, "figure": FIG4,
   "refs": [{"title": "Bronson et al.: Metastable Failures in Distributed Systems (HotOS 2021)", "url": "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf", "kind": "read"}],
   "try": {"title": "Pull the service out of the storm", "minutes": 4,
    "steps": ["Run the demo with `-Pargs=budget`. Read the attempts column during the trigger.",
              "Run it with `-Pargs=shed`. Read the goodput column from t = 11 s to t = 16 s.",
              "Write why the budget run needs until t = 34 s."],
    "code": excerpt(STORM_DEMO, "while (capAcc >= 1.0 && queue.isNotEmpty())", "if (queue.isEmpty()) capAcc", STORM_MAIN, "budget"),
    "expect": STORM_EXPECT_FIX + "\n\nThe budget run needs until t = 34 s. The backlog of 2,377 attempts at t = 14 s goes through the server first, and each of them is too late."}},
  {"h": "Most outages start with a change: people, post-mortems and practice", "body": S5, "figure": FIG5,
   "refs": [{"title": "AWS: Summary of the Amazon S3 service disruption, 28 February 2017", "url": "https://aws.amazon.com/message/41926/", "kind": "read"},
            {"title": "Google SRE book: Introduction", "url": "https://sre.google/sre-book/introduction/", "kind": "read"},
            {"title": "Principles of Chaos Engineering", "url": "https://principlesofchaos.org/", "kind": "read"},
            {"title": "Netflix: Chaos Monkey", "url": "https://netflix.github.io/chaosmonkey/", "kind": "docs"}],
   "try": {"title": "Make three post-mortem lines blameless", "minutes": 4,
    "steps": ["Read the three lines: \"A developer ran the database change against the live system by mistake.\"",
              "\"The engineer on duty was slow to respond.\" \"The testers did not test the error handler.\"",
              "Rewrite each line, so that it says what the system allowed. Invent the details that you need.",
              "For each line, write one action that changes a tool, an alert or a test."],
    "expect": "Your details can be different. A model answer:\n\n1. \"The script read its target database from a setting, and the setting pointed at the live database. Nothing asked for a confirmation.\" Action: the script refuses the live database without an extra option, and prints its target first.\n2. \"The first alert went to a group chat at 02:10. The alert that wakes the engineer on duty went out at 02:31.\" Action: page on the burn rate of the payments SLO, not on a fixed error count.\n3. \"No test made the upload fail, so the empty handler never ran.\" Action: a test that makes the upload fail and expects the job to fail.\n\nEach action changes the system. None of them says \"be more careful\"."}}
 ],
 "analogy": "Picture a coffee counter. The barista makes drinks in the order of the slips on the rail. A customer who waits 3 minutes gives up and orders again, and the first slip stays on the rail. Then the coffee machine is slow for 5 minutes, the slips pile up, and soon the barista makes drinks for people who left.\n\nThe barista is the server, the rail is its queue, 3 minutes is the timeout, and the new order is a retry. A barista who throws away slips older than 3 minutes drops expired work. The picture breaks in one place: a customer orders again one time and goes home, and a program retries 4 times and never gets tired.",
 "in_your_world": "Count the layers of your code that retry. A client library that retries 3 times, under service code that retries 3 times, sends up to 9 attempts for one request. Retry at one layer only, and only for requests with an idempotency key. Search your payout and billing jobs for an empty `catch` block or a `catch` that only logs. In an incident review, ask what the system allowed, and write an action that changes a tool, an alert or a test.",
 "mistake": "The usual mistake is to add exponential backoff and call the client safe. Backoff spreads the retries over time, and their number stays the same. In the lab, backoff still sent 3,207 attempts in the second t = 59 s, against a capacity of 1,000. The fix: give retries a budget of about 10% of the requests, and let the server drop each request after its deadline.",
 "compare": {
  "title": "Five retry rules on one trigger",
  "head": ["Rule", "Attempts a second at t = 12 s", "Goodput at t = 12 s", "Recovered"],
  "rows": [["Retry up to 4 times at once", "3,200", "0", "never"],
           ["Backoff with jitter, 4 attempts", "3,228", "0", "never"],
           ["No retries", "800", "0", "t = 24 s"],
           ["10% retry budget", "880", "0", "t = 34 s"],
           ["Retry up to 4, the server drops expired attempts", "2,000", "400", "t = 15 s"]],
  "note": "From `RetryStormDemo` on the test Mac. During the trigger the server can finish 400 a second. Only the run that drops expired attempts spends those 400 on clients that still wait. \"Recovered\" is the first second from which goodput stays at 95% of the new requests."
 },
 "worked": {
  "title": "The chance to lose data that two disks keep",
  "steps": [
   {"say": "Change the yearly failure rate to a rate per hour, lambda. A year has 8,760 hours.", "lang": "text",
    "code": "lambda = -ln(1 - 0.0136) / 8,760 = 1.563e-6 failures per disk per hour"},
   {"say": "A pair loses its data when one disk fails, at 2 x lambda an hour. The other disk must then fail before the repair of R = 24 hours ends, at about lambda x R.", "lang": "text",
    "code": "loss rate = 2 x lambda x (lambda x R)\n          = 2 x 1.563e-6 x (1.563e-6 x 24)\n          = 1.17e-10 per hour\n          x 8,760 hours = 1.03e-6 per year"},
   {"say": "Scale to the fleet: 10,000 disks as 5,000 independent pairs. Find the chance that at least one pair loses its data this year.", "lang": "text",
    "code": "1 - (1 - 1.03e-6)^5,000 = 0.0051, about 1 year in 200"},
   {"say": "Change one input at a time. R comes in one time, so a week of repair multiplies the risk by 7. A third copy multiplies it by about 1.5 x lambda x R, about 1 in 18,000.", "lang": "text",
    "code": "repair 168 h:  7.19e-6 per pair, 3.53% for the fleet\nthree copies:  3 x lambda^3 x R^2 x 8,760 = 5.78e-11 per year"},
   {"say": "Write down what the formula assumes: independent failures. Two disks of one batch, or of one rack, fail together far more often. So put the copies in different racks and zones.", "lang": "text",
    "code": "assumption: disk failures are independent\nreality:    same batch, same rack, same firmware bug -> failures together"}
  ]
 },
 "lab": {
  "title": "Tip a service into a retry storm, then pull it out",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l03/RetryStorm.kt", f"{lab}/main/kotlin/sfz/found/l03/DiskOdds.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 14 tests ran and 10 failed with `NotImplementedError`.",
   "Read `simulateStorm` in `RetryStorm.kt`. Find the line that sends a retry and the line that serves an expired attempt.",
   "Write `RetryBudget.onRequest` and `allowRetry` from their KDoc. Run the tests: the budget tests pass.",
   "In `DiskOdds.kt`, write the four functions from their KDoc. `ratePerHour` is given.",
   "Run the tests until all 14 pass. The last `DiskOddsTest` checks your formula against a simulation."
  ],
  "hints": [
   "`onRequest`: `tokens = minOf(maxTokens, tokens + ratio)`.",
   "`allowRetry`: return false when `attempt >= maxAttempts` or `tokens < 1.0`. Else subtract 1.0 and return true.",
   "`lossChancePerYear`: with `val lambda = ratePerHour(afr)`, return `copies * lambda.pow(copies) * repairHours.pow(copies - 1) * HOURS_PER_YEAR`."
  ],
  "done_when": "All 14 tests in `RetryStormTest` and `DiskOddsTest` pass."
 },
 "drill": {
  "title": "The storm and the odds, from memory",
  "minutes": 4,
  "prompt": "Close the lesson, and answer. (1) Say what a metastable failure is, in one sentence. (2) Say why backoff alone did not save the server in the lab. (3) Name the two fixes that did. (4) Give the expected yearly failures of 10,000 disks at an AFR of 1.36%. (5) Give the yearly chance that a pair loses its data, as a formula.",
  "answer": {"lang": "text", "src": "(1) A trigger puts the system in a bad state, and its own behaviour\n    (here, retries) keeps it there after the trigger is gone.\n(2) Backoff spreads the retries over time, but each attempt still times out,\n    so each request is still 4 attempts: about 3,200 a second against 1,000.\n(3) A retry budget (retries add at most 10% load), and a server that drops\n    attempts after their deadline, so its capacity goes to clients that wait.\n(4) 10,000 x 0.0136 = 136 a year, one each 2 or 3 days.\n(5) 2 x lambda x (lambda x R) per hour x 8,760, with lambda about AFR / 8,760\n    and R the repair time in hours: about 1 in a million for a 24 h repair.\n"}
 },
 "recap": [
  "A fault is one part that does not work, and a failure is a service that misses its promise.",
  "Disk faults are routine in a fleet, and copies in different racks with a fast repair make data loss rare.",
  "A bug or a bad settings file hits each copy at once, so roll out in stages and test each error handler.",
  "Retries can turn 5 slow seconds into a metastable failure: in the lab, goodput was still 0 at t = 59 s.",
  "A retry budget caps the extra load, and dropping expired work gives each answer to a client that waits; backoff alone only spreads the retries.",
  "Most outages start with a change, so fix what the system allowed, write blameless post-mortems, and cause faults on purpose."
 ],
 "quiz": [
  {"q": "A database keeps each piece of data on 3 disks in 3 racks. Which event is the most likely to lose data?",
   "options": ["Three disks fail independently within one repair window", "A new version writes wrong data on each computer",
               "One disk fails while a second one is in repair", "One memory error that ECC cannot correct"],
   "answer": 1,
   "why": "Three independent failures in one 24-hour window are about 5.78e-11 a year for one piece of data. A bug runs on each computer and writes the same wrong data to the three copies, so the copies do not help. With one disk in repair and a second one dead, the third copy still holds the data."},
  {"q": "One copy of the payment program answers its health check with \"yes\" from a separate thread, and its payment path is stuck. The lesson on latency measured payments at the load balancer. What is this, and what finds it?",
   "options": ["A crash; a health check each second finds it", "A gray failure; judge health by real payments at the load balancer",
               "A metastable failure; a retry budget ends it", "A hardware fault; a new computer ends it"],
   "answer": 1, "from": "found-02",
   "why": "The checker sees a healthy part, and the users see a broken one: a gray failure, with differential observability. A faster check asks the same healthy thread more often. The errors and the latency of real payments at the load balancer show what the users see."},
  {"q": "A server runs at 85% of its capacity. During a slowdown of 3 seconds, its clients time out and retry up to 3 times. After the slowdown, goodput stays near 0. Which change helps most?",
   "options": ["A retry budget, and a server that drops expired requests", "A client timeout of 2 s in place of 200 ms",
               "Exponential backoff with jitter, with 3 retries", "More retries, so that requests get through at last"],
   "answer": 0,
   "why": "The retries and the work for clients that left keep the server down. A budget caps the extra load, and dropping expired requests makes each answer useful: in the lab, that run recovered when the trigger ended. A longer timeout only moves the point where the same loop starts. Backoff spreads the retries and does not reduce them."},
  {"q": "A company runs 500 disks with an AFR of 2%. How many disk failures must it plan for this year?",
   "options": ["About 1", "None, at 2%", "About 50", "About 10"],
   "answer": 3,
   "why": "Expected failures are disks x AFR: 500 x 0.02 = 10. The 2% is the rate of one disk. The chance that no disk fails is 0.98^500, about 0.004%."},
  {"q": "An engineer typed one wrong input, and the command removed too many servers. Which action of the post-mortem helps most?",
   "options": ["Tell each engineer to check commands twice", "Train the engineer again",
               "The tool removes capacity slowly and keeps a minimum", "Two engineers approve each command"],
   "answer": 2,
   "why": "AWS did this after the S3 outage of 2017: the tool itself limits the damage of one input. A reminder and a training depend on people who never slip. A second approver can miss the same wrong input, and it does not limit the damage when one gets through."}
 ],
 "terms": [
  {"term": "Fault", "plain": "One part that does not work as it must: a disk, a computer, a bug, a slow dependency."},
  {"term": "Failure", "plain": "The whole service misses its promise to the users, its SLO."},
  {"term": "Single point of failure", "plain": "A part whose fault alone is a failure of the whole service."},
  {"term": "Annualized failure rate (AFR)", "plain": "The share of a kind of part, such as drives, that fails in one year."},
  {"term": "Gray failure", "plain": "A part that looks healthy to its failure detector while its users see it broken."},
  {"term": "Metastable failure", "plain": "A bad state that a trigger starts and that the system itself keeps after the trigger is gone."},
  {"term": "Retry budget", "plain": "A cap on retries as a share of the requests, so that retries add only a little load."},
  {"term": "Blameless post-mortem", "plain": "A written review of an incident that asks what the system allowed, not who is to blame."}
 ],
 "explain_back": {
  "prompt": "The owner of a small payments company says: \"We keep three copies of everything, so we are safe.\" Explain what three copies protect against, and what they do not.",
  "answer": "Three copies protect against faults that hit one part at a time: a disk, a computer, or a building if the copies are in different zones. With a fast repair, the loss of all three to separate hardware faults is very rare. They do not protect against faults that hit the three at once. A bug or a bad settings file reaches each copy, wrong data on one copy goes to the others, and a retry storm overloads all of them. So we also need staged rollouts, checks of each input, tested error handlers, a retry budget, and backups that a bad write cannot change."
 },
 "deeper": {
  "minutes": 10,
  "body": "Counting at scale. In the second quarter of 2026, Backblaze counted 1,498 drive failures. A quarter has about 91 days, so that is about 16 failures a day.\n\nThe outages of 2025 in more detail. At AWS, DynamoDB errors ended at 2:40 AM Pacific time. EC2 had full recovery only at 1:50 PM on 20 October, so one service held others down for hours. At Cloudflare, a query on a ClickHouse cluster built the feature file every five minutes, each run made a new file from the bad query. The full reports are in the sources of part 3.\n\nRetries multiply across layers. A request often goes through several layers of code, and each layer can retry. Three layers that each try 3 times send up to 27 attempts for one request. Retry at one layer only, and only for requests that are safe to repeat. A circuit breaker in a client goes further. After many failures in a row, it stops calls to the dependency for a set time.\n\nThe metastable failure in the wild. Huang and others give two kinds of trigger (a load spike and a capacity drop) and two kinds of amplification. The lab has a capacity drop with retry amplification. Their paper reproduces each kind in small test programs."
 },
 "sources": [
  {"title": "Backblaze Drive Stats for 2025", "url": "https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/"},
  {"title": "Yuan et al.: Simple Testing Can Prevent Most Critical Failures (OSDI 2014)", "url": "https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf"},
  {"title": "Bronson et al.: Metastable Failures in Distributed Systems (HotOS 2021)", "url": "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf"},
  {"title": "Huang et al.: Metastable Failures in the Wild (OSDI 2022)", "url": "https://www.usenix.org/system/files/osdi22-huang-lexiang.pdf"},
  {"title": "AWS: Summary of the Amazon S3 service disruption in the Northern Virginia (US-EAST-1) Region", "url": "https://aws.amazon.com/message/41926/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found03_stage.py)
from found03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/found-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
