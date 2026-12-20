"""Lesson dist-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist03.py

The running example: two copies of the payments program, pod-a and pod-b, write the status of one payment
(captured, refunded, settled, chargeback) to a store that keeps the write with the highest stamp. pod-b's clock is
15 ms behind. The data of the lab: labs/sim/src/main/kotlin/sfz/dist/l03/. Each number and each output in the text
comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. See brief/retrofit/dist-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main, args=None: f"./gradlew -q :sim:demo -Pmain={main}" + (f" -Pargs='{args}'" if args else "")


def kt(path, main=None, args=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main, args)
    return c


def block(path, first):
    """One function of a lab file, from the line that contains `first` to its closing brace, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    ind = len(lines[a]) - len(lines[a].lstrip())
    b = next(i for i in range(a + 1, len(lines)) if lines[i] == " " * ind + "}")
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
            "src": "\n".join(l[ind:] for l in lines[a:b + 1]) + "\n", "file": path}


D = f"{lab}/demo/kotlin/sfz/dist/l03/demo"
SOL = f"{lab}/solution/kotlin/sfz/dist/l03/Registers.kt"
JDK = "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/System.html"
CFLEAP = "https://blog.cloudflare.com/how-and-why-the-leap-second-affected-cloudflare-dns/"
GO19 = "https://go.dev/doc/go1.9"
SPANNER = "https://www.usenix.org/system/files/conference/osdi12/osdi12-final-16.pdf"
JEPSEN = "https://aphyr.com/posts/294-call-me-maybe-cassandra"
EC2TIME = "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/set-time.html"
CLOCKBOUND = "https://github.com/aws/clock-bound"
CRDB = "https://docs.cockroachlabs.com/docs/stable/cockroach-start"
DRIVER = "https://docs.datastax.com/en/developer/java-driver/4.17/manual/core/query_timestamps/index.html"
TIMENS = "https://man7.org/linux/man-pages/man7/time_namespaces.7.html"

# ------------------------------------------------------------------ part 1
S0 = """Measure a duration with the monotonic clock, `System.nanoTime()`. Use the wall clock, `System.currentTimeMillis()`, only for a point in time that another machine must read.

The two clocks answer two questions. The JDK 25 docs say:

- `currentTimeMillis()` gives the milliseconds since midnight, 1 January 1970, UTC. It answers "what time is it?".
- `nanoTime()` counts from an arbitrary origin, and it "can only be used to measure elapsed time". Its values mean something only inside one JVM.

The wall clock tries to match real time, so it gets corrected, and a correction can be a step. NTP can step it, a person can set it, and a leap second can repeat a second. Subtract two wall-clock readings across a step back, and the duration is wrong, and it can be negative.

That took down part of the Cloudflare DNS on 1 January 2017. Its Go code timed round trips with `time.Now()`. A leap second stepped the clock back, a round trip came out negative, and the average went negative. The code passed it to `rand.Int63n()`, which panics on a negative number. At the peak, about 0.2% of DNS queries were affected. Go 1.9 later made each `time.Time` carry a monotonic reading, so a duration between two times is safe.

`WallClockDemo` replays the bug in Kotlin. On the test Mac, three runs gave the same lines. A round trip timed with a wall clock that steps back one second read -982 ms, and `Random.nextLong(-982)` threw `IllegalArgumentException`. The same trip from `nanoTime` read 18 ms. On this Mac, `nanoTime` moved in steps of 41 ns, and `currentTimeMillis` in steps of 1 ms.

So a timeout, a deadline and a latency use `nanoTime()` or Kotlin's `TimeSource.Monotonic`. A time that you store or send uses the wall clock, and the rest of this lesson is about how wrong it can be.

Next action: run the box, and find the line that throws."""

def timing(wall):
    def draw(s, x, y):
        s.line(x + 10, y + 20, x + 310, y + 20, "axis")
        s.card(x + 0, y + 4, 70, 32, "start", "sky")
        s.card(x + 250, y + 4, 70, 32, "end", "sky")
        if wall:
            s.card(x + 105, y + 4, 110, 32, "step: -1 s", "acc")
            s.text(x + 160, y + 64, "end - start = -982 ms", "lbl")
        else:
            s.card(x + 105, y + 4, 110, 32, "no step", "")
            s.text(x + 160, y + 64, "end - start = 18 ms", "lbl")
    return draw


L0 = ("Two versions of one round trip. With the wall clock, a step back of one second falls between the start and the end, "
      "and the duration reads minus 982 ms. With nanoTime, the clock has no step, and the duration reads 18 ms.")
V0 = [("Wall clock", timing(True)), ("nanoTime", timing(False))]
FIG0 = figure(
    "A step back of 1 s makes an 18 ms trip -982 ms",
    "One round trip timed with two clocks. The wall clock gets a step back of one second in the middle.",
    compare(L0, 76, *V0), compare(L0, 76, *V0, wide=False),
    "Run of `WallClockDemo` on the test Mac, three runs with the same result.")

# ------------------------------------------------------------------ part 2
S1 = """Each wall clock drifts, and NTP pulls it back. So two machines always disagree by some amount, the clock skew. An honest clock gives that amount as an error bound.

A clock is a quartz crystal and a counter. A crystal runs a little fast or slow. The rate is in parts per million (ppm): 1 ppm is 1 µs each second, about 86 ms a day. The Spanner paper assumes a drift of 200 µs each second for its clocks.

`DriftDemo` runs one clock 150 ppm fast and one 120 ppm slow, and syncs them at four intervals. On the test Mac:

- never synced: 23,328 ms apart after one day;
- synced each hour: 970 ms;
- each 64 s: 16 ms;
- each 30 s: 7 ms.

NTP does the sync. A machine asks a time server for the time, and assumes that the trip there took as long as the trip back. A queue on one direction breaks that assumption, and NTP cannot see it. The lesson on partial failure showed how common such queues are.

So the honest answer is an interval. The Spanner paper calls the half-width ε. Its daemon polls each 30 seconds, and ε is a sawtooth from about 1 to 7 ms, 4 ms most of the time. `DriftDemo` prints the same sawtooth: 1 ms at each sync, plus 200 ppm of assumed drift since. AWS ClockBound reports the bound of an EC2 machine as two times, earliest and latest, with the true time between them.

To test a skewed clock, give the code a different `java.time.Clock`. Containers on one machine share one kernel, so they share one wall clock. The Linux docs say that a time namespace can shift the monotonic and boot clocks, and not `CLOCK_REALTIME`. The box shows it.

Next action: run `DriftDemo`, then the container commands of the box."""

DR = [("Never synced", 23328, "23,328 ms"), ("Synced each hour", 970, "970 ms"), ("Synced each 64 s", 16, "16 ms"),
      ("Synced each 30 s", 7, "7 ms")]
L1 = ("Bars: the largest gap between a clock 150 ppm fast and one 120 ppm slow over one day. Never synced: 23,328 ms. "
      "Each hour: 970 ms. Each 64 s: 16 ms. Each 30 s: 7 ms.")
FIG1 = figure(
    "With no sync, two clocks part by 23 s a day",
    "The largest skew in one day between a clock 150 ppm fast and a clock 120 ppm slow, for four sync intervals.",
    bars([(a, v, t, "butter") for a, v, t in DR], 23328, L1, 0),
    bars([(a, v, t, "butter") for a, v, t in DR], 23328, L1, 0, wide=False),
    "Run of `DriftDemo` on the test Mac. The two bars at the bottom are 16 ms and 7 ms, too short to see on this scale.")

NS = r"""
docker compose -f env/labbox.yml run --rm -T box cat /proc/sys/kernel/random/boot_id
docker compose -f env/labbox.yml run --rm -T box-priv cat /proc/sys/kernel/random/boot_id
docker compose -f env/labbox.yml run --rm -T box date -s '2026-01-01'
docker compose -f env/labbox.yml run --rm -T box-priv bash -c 'cut -d" " -f1 /proc/uptime; date -u +%T; unshare -T --boottime=86400 --monotonic=86400 bash -c "cut -d\" \" -f1 /proc/uptime; date -u +%T"'
"""

# ------------------------------------------------------------------ part 3 (the video "clock-skew" sits here)
S2 = """Last write wins (LWW) keeps the write with the highest stamp. If the stamps come from two clocks, a write that came second in real time can lose, and the store still says OK.

The lesson on concurrent writes met LWW. This part asks where the stamps come from. The Cassandra Java driver docs say that, by default, the driver makes the timestamp of each write on the client.

Two copies of the payments program, pod-a and pod-b, write the status of one payment. pod-b's clock is 15 ms behind. Each write follows a read of the write before it. `LwwDemo` printed this trace on the test Mac:

1. pod-a writes `captured`, stamped 10:00:00.002. The store keeps it.
2. pod-b reads `captured` and writes `refunded` 6 ms later. Its stamp is 09:59:59.993, so the store keeps `captured`, drops the refund, and says OK.
3. pod-a writes `settled`, stamped 10:00:00.014. Kept.
4. pod-b writes `chargeback`, stamped 10:00:00.005. Dropped, with an OK.

Four writes, four OKs, and two writes are gone. No log line reports it. pod-b keeps losing until its clock passes the highest stamp of pod-a.

The skew does not need to be large. It must only be larger than the gap between two causally related writes, where the second writer saw the first write. Here the gap is 6 ms. With `-Pargs='5'`, the trace lost nothing: 5 ms is less than the gap.

Next action: run the box, then run it again with `-Pargs='5'`."""

def fig2(wide):
    return sequence(
        "Sequence: pod-a writes captured with stamp 10:00:00.002 and gets OK. pod-b reads captured, then writes refunded "
        "6 ms later with stamp 09:59:59.993 from its slow clock. The store keeps captured, drops the refund and answers OK.",
        [("pod-a", "sky"), ("Store", "lilac"), (("pod-b, 15 ms slow", "pod-b"), "sky")],
        [("call", 0, 1, ("captured, stamp .002", "captured .002")), ("reply", 1, 0, "OK"),
         ("call", 2, 1, "read"), ("reply", 1, 2, "captured"),
         ("call", 2, 1, ("refunded, stamp 09:59:59.993", "refunded .993")),
         ("note", 1, ("keeps captured", "keeps captured"), "acc", ("drops the refund", "drops refund")),
         ("reply", 1, 2, "OK")], wide=wide)


FIG2 = figure(
    "The refund gets an OK and is dropped",
    "The first two writes of the trace, from the top to the bottom. The stamp of each write comes from the clock of its writer.",
    fig2(True), fig2(False),
    "Run of `LwwDemo` on the test Mac. The store is 1 ms away from each pod.")

# ------------------------------------------------------------------ part 4
S3 = """A skew of a few milliseconds loses a share of confirmed writes. So never let the clocks of two machines decide which write wins.

`LwwDemo` also runs 1,000 writes that alternate between the pods, with 0 to 50 ms of think time between them. On the test Mac:

- 5 ms of skew: 0% lost;
- 10 ms: 4.2%;
- 20 ms: 13.8%;
- 100 ms or more: 50.0%.

Why does it stop at 50%? At that skew, each pod-b write that follows a pod-a write is lost, and each pod-a write survives. The store said OK to all 1,000 writes in each row.

Kingsbury tested Cassandra in 2013 with Jepsen. Writers updated one value at QUORUM, behind a perfect lock, so only one writer wrote at a time. Cassandra lost 285 acknowledged writes, a rate of about 28%. Not measured: the number is from the post, and the post does not name the cause.

Better clocks make the window smaller, and they do not close it. The fixes stop comparing stamps from two machines:

1. Write rows that never change, one row for each status change under a unique key, and read them all.
2. Use a conditional write that applies only if the current value is the one that you read. The lesson on transactions in NoSQL shows it.
3. Make the order explicit with version vectors, or with a logical clock that orders events and reads no clock.

Next action: run the box, and find the skew where the loss starts."""

LW = [("5 ms", 0.0, "0.0%"), ("10 ms", 4.2, "4.2%"), ("20 ms", 13.8, "13.8%"), ("50 ms", 42.8, "42.8%"),
      ("100 ms", 50.0, "50.0%"), ("1,000 ms", 50.0, "50.0%")]
L3 = ("Bars: confirmed writes lost of 1,000, for each skew of pod-b. 5 ms: 0%. 10 ms: 4.2%. 20 ms: 13.8%. 50 ms: 42.8%. "
      "100 ms: 50%. 1,000 ms: 50%.")
FIG3 = figure(
    "20 ms of skew lost 13.8% of confirmed writes",
    "Share of 1,000 confirmed writes that the store dropped, for six skews of pod-b, in percent.",
    bars([(a, v, t, "lilac") for a, v, t in LW], 50, L3, 2),
    bars([(a, v, t, "lilac") for a, v, t in LW], 50, L3, 2, wide=False),
    "Run of `LwwDemo` on the test Mac, with 0 to 50 ms of think time between writes. The simulation has a fixed seed.")

# ------------------------------------------------------------------ part 5
S4 = """To order writes by real time, stamp each write with the latest possible time. Then wait until the earliest possible time is past the stamp. That is commit wait.

Spanner, the database of Google, does it with TrueTime. `TT.now()` returns an interval, earliest and latest, that holds the true time while the clock stays within its assumptions. The Spanner paper gives the two rules:

1. The leader gives the commit a stamp no less than `TT.now().latest`.
2. Clients cannot see the commit until the earliest time is past the stamp. The paper says that the expected wait is at least 2ε.

Why does it work? After the wait, the stamp is in the past on each honest clock. A transaction that starts later, on any machine, reads a `latest` past the stamp, so it gets a larger stamp. The order of the stamps now matches the order in real time.

The lab builds the same thing in `Writer.writeWithCommitWait`. A writer reads `clock.bounds().latest` one time, before it sends. After the OK of the store, it checks `earliest` each millisecond, and it calls `done` when `earliest` is past the stamp.

The lab test `commit wait keeps every causally later write` passed on the test Mac. The property test of the lab tries 200 random offsets, bounds, think times and seeds with honest bounds, and it found no lost write.

The price is the wait, and the wait grows with ε. With the 4 ms of the paper, it is several milliseconds for each commit. The next part measures it.

Next action: read `writeWithCommitWait` in the drill answer, and find the line that waits."""

def fig4(wide):
    return sequence(
        "Sequence: pod-b asks its clock for bounds and stamps the write with latest. It sends the write to the store and gets "
        "OK. Then it asks the clock each millisecond, and only when earliest is past the stamp does it report done.",
        [("pod-b", "sky"), ("Clock", "butter"), ("Store", "lilac")],
        [("call", 0, 1, "bounds()"), ("reply", 1, 0, ("earliest, latest", "earliest, latest")),
         ("note", 0, ("stamp = latest", "stamp = latest"), ""),
         ("call", 0, 2, ("write, stamp", "write")), ("reply", 2, 0, "OK"),
         ("call", 0, 1, ("bounds() each 1 ms", "each 1 ms")),
         ("note", 0, ("earliest > stamp: done", "then done"), "acc")], wide=wide)


FIG4 = figure(
    "Commit wait: the OK comes, then the wait",
    "The steps of one write with commit wait, from the top to the bottom.",
    fig4(True), fig4(False),
    "The order of `writeWithCommitWait` in the lab, after the two rules of the Spanner paper (OSDI 2012), section 4.1.2.")

# ------------------------------------------------------------------ part 6
S5 = """Commit wait costs about twice the bound, and it is safe only while the bound is honest. So check the bound, and stop a machine when its clock breaks the promise.

`CommitWaitDemo` runs the same chain of writes with commit wait. Both copies sync each second. On the test Mac:

- 4 ms behind, with a bound of 4 ms: 0 lost, and pod-b waited 9.0 ms on average.
- 20 ms behind, bound 20 ms: 0 lost, 41.0 ms.
- 250 ms behind, bound 250 ms: 0 lost, 501.0 ms.
- 20 ms behind, with a bound that claims 5 ms: 71 of 1,000 confirmed writes lost, with a wait of 11.0 ms.

pod-a waited 3.0 ms in each row. Its clock is exact, and it cannot know that, so it waits out its own bound of 1 ms plus the drift since its sync.

The bound is a promise. CockroachDB states one too: a maximum offset between the clocks of its nodes, 500 ms by default. Its docs say that if observed offsets exceed it, servers crash, to limit the risk of inconsistent reads.

Leap seconds are a known way to break clocks. The AWS docs say that its Time Sync Service smears a leap second over time. The PTP hardware clock of AWS adds the leap second, so AWS does not recommend mixing the two kinds of source during a leap second. The same page says that the CGPM decided to stop leap seconds by 2035 at the latest.

Next action: run the box, and compare the last row with the 20 ms row above it."""

CW = [("4 ms behind, bound 4", "4 behind, bound 4", 9.0, "9.0 ms, 0 lost"),
      ("7 ms behind, bound 7", "7 behind, bound 7", 15.0, "15.0 ms, 0 lost"),
      ("20 ms behind, bound 20", "20 behind, bound 20", 41.0, "41.0 ms, 0 lost"),
      ("20 ms behind, claims 5", "20 behind, claims 5", 11.0, "11.0 ms, 71 lost")]
L5 = ("Bars: the average wait of pod-b with commit wait, and the writes lost of 1,000. 4 ms behind with a bound of 4: "
      "9 ms, none lost. 7 and 7: 15 ms, none. 20 and 20: 41 ms, none. 20 ms behind with a bound that claims 5: 11 ms, 71 lost.")
FIG5 = figure(
    "A bound that lies waits 11 ms and loses 71",
    "The average wait of pod-b with commit wait, and the confirmed writes lost of 1,000, for four clocks.",
    bars([(a, v, t, "butter") for a, _, v, t in CW], 41, L5, 3),
    bars([(b, v, t, "butter") for _, b, v, t in CW], 41, L5, 3, wide=False),
    "Run of `CommitWaitDemo` on the test Mac. Each bound adds about 1 ms of drift since the last sync.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-03",
 "format": 2,
 "title": "Clocks you can't trust: wall clocks, monotonic clocks and NTP",
 "minutes": 60,
 "goal": "By the end, you can pick the right clock for a duration and for a stamp. You can say how far a synced clock can be off. You can also show how last write wins drops confirmed writes, and how commit wait uses an error bound.",
 "before": [
  {"id": "repl-08", "idea": "Last write wins keeps the write with the highest timestamp and drops the other write."},
  {"id": "dist-02", "idea": "A failure detector measures silence, and a pause looks the same as a crash."}
 ],
 "warmup": {
  "q": "pod-a saves `captured`. 6 ms later, pod-b reads `captured` and saves `refunded`. The store keeps the write with the highest stamp, and pod-b's clock is 15 ms behind. What does the next read return?",
  "options": ["`refunded`, because it was saved last", "`captured`, because the refund has the older stamp",
              "An error, because the store sees a conflict", "Either one, at random"],
  "answer": 1,
  "why": "pod-b wrote 6 ms later in real time, and its clock is 15 ms behind, so its stamp is 9 ms older. On the test Mac, `LwwDemo` showed it: the store kept `captured`, dropped the refund, and said OK to both writes."
 },
 "sections": [
  {"h": "Two clocks for two jobs", "body": S0, "figure": FIG0,
   "refs": [{"title": "JDK 25: java.lang.System", "url": JDK, "kind": "docs"},
            {"title": "Cloudflare: How and why the leap second affected Cloudflare DNS", "url": CFLEAP, "kind": "read"}],
   "try": {"title": "A duration that goes negative", "minutes": 3,
    "steps": ["Predict the smallest step of `currentTimeMillis` and of `nanoTime` on your computer.",
              "From the `labs` folder, run the demo.",
              "Find the line where `Random.nextLong` throws, and the value that it got."],
    "code": kt(f"{D}/WallClockDemo.kt", "sfz.dist.l03.demo.WallClockDemoKt"),
    "expect": "```text\ncurrentTimeMillis: smallest step 1 ms (over 50 changes)\nnanoTime:          smallest step 41 ns (over a million reads)\nnanoTime now:      375253134267416 (an arbitrary origin: compare it only with this JVM's own readings)\n\nround trip from the wall clock: -982 ms\nround trip from nanoTime:       18 ms\nRandom.nextLong(-982) with the wall clock value: IllegalArgumentException: Random range is empty: [0, -982).\nRandom.nextLong(18) with the nanoTime value: 4\n```\n\nThe wall-clock trip is the real 18 ms minus the step of 1,000 ms. On other computers the step of `nanoTime` can be smaller, and the `nanoTime now` value is different on each run."}},
  {"h": "Clocks drift, and NTP pulls them back", "body": S1, "figure": FIG1,
   "refs": [{"title": "Corbett and colleagues: Spanner (OSDI 2012)", "url": SPANNER, "kind": "read"},
            {"title": "AWS ClockBound", "url": CLOCKBOUND, "kind": "docs"},
            {"title": "Linux man page: time_namespaces(7)", "url": TIMENS, "kind": "docs"}],
   "try": {"title": "Containers share one wall clock", "minutes": 4,
    "steps": ["From the `labs` folder, run the first two commands. Compare the two boot ids.",
              "Predict if the third command can set the date in a container. Run it.",
              "Run the fourth command. Find the number that moves by one day."],
    "code": {"lang": "bash", "title": "from the labs folder", "src": NS.strip() + "\n"},
    "expect": "```text\n4b8fbafa-240d-4d60-842b-a60ac9b39e7b\n4b8fbafa-240d-4d60-842b-a60ac9b39e7b\nThu Jan  1 12:00:00 AM UTC 2026\ndate: cannot set date: Operation not permitted\n3673.11\n14:53:54\n90073.11\n14:53:54\n```\n\nThe two containers print the same boot id: one kernel, one wall clock. `date -s` is refused. In the new time namespace, the uptime moves by 86,400 seconds, and the wall clock shows the same second. The lines of Compose are not shown. Your boot id and times are different."}},
  {"h": "Last write wins drops the refund", "body": S2, "figure": FIG2,
   "refs": [{"title": "DataStax Java driver 4.17: query timestamps", "url": DRIVER, "kind": "docs"}],
   "try": {"title": "Lose a refund to a slow clock", "minutes": 3,
    "steps": ["Predict which of the four writes of the trace the store keeps.",
              "From the `labs` folder, run the demo. Read the trace at the top.",
              "Run it again with `-Pargs='5'`, and compare the last column."],
    "code": kt(f"{D}/LwwDemo.kt", "sfz.dist.l03.demo.LwwDemoKt"),
    "expect": "```text\npod-b's clock is 15 ms behind. Each write follows a read of the one before it.\nround  writer  value       true time      stamp          after the OK, a read returns\n1      pod-a   captured    10:00:00.002   10:00:00.002   captured\n2      pod-b   refunded    10:00:00.008   09:59:59.993   captured   <- lost\n3      pod-a   settled     10:00:00.014   10:00:00.014   settled\n4      pod-b   chargeback  10:00:00.020   10:00:00.005   settled   <- lost\n```\n\nWith `-Pargs='5'`, the stamps of pod-b are 10:00:00.003 and 10:00:00.015, and each read returns the write before it: nothing is lost."}},
  {"h": "A small skew loses many writes", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kingsbury: Call me maybe: Cassandra (2013)", "url": JEPSEN, "kind": "read"}],
   "try": {"title": "How much skew loses how much", "minutes": 3,
    "steps": ["Predict the share of confirmed writes lost with 20 ms of skew, and with 1 second.",
              "Run the demo of the box above again, and read the table under the trace.",
              "Find the reason that the loss stops at 50%."],
    "code": kt(f"{D}/LwwDemo.kt", "sfz.dist.l03.demo.LwwDemoKt"),
    "expect": "```text\n1,000 writes alternating between the pods, 0 to 50 ms of think time between them\npod-b behind   acknowledged     lost\n0 ms                   1000     0.0%\n5 ms                   1000     0.0%\n10 ms                  1000     4.2%\n20 ms                  1000    13.8%\n50 ms                  1000    42.8%\n100 ms                 1000    50.0%\n1000 ms                1000    50.0%\n```\n\nThe store acknowledged each write. Past 100 ms, each pod-b write that follows a pod-a write is lost, and each pod-a write survives: half of the writes."}},
  {"h": "Commit wait: wait out the error", "body": S4, "figure": FIG4,
   "refs": [{"title": "Corbett and colleagues: Spanner (OSDI 2012), section 4.1.2", "url": SPANNER, "kind": "read"}],
   "try": {"title": "Trace commit wait by hand", "minutes": 3,
    "steps": ["Take a bound of 4 ms and a true time of 10:00:00.100. The clock reads exactly the true time.",
              "Write the interval, the stamp, and the earliest time that is past the stamp.",
              "Write the wait in milliseconds, if the OK of the store comes at once."],
    "expect": "The interval is 10:00:00.096 to 10:00:00.104, so the stamp is 10:00:00.104. The earliest time passes .104 when the true time passes .108, so the wait is about 8 ms: twice the bound. No output: this box is on paper."}},
  {"h": "A clock bound is a promise", "body": S5, "figure": FIG5,
   "refs": [{"title": "CockroachDB: cockroach start (--max-offset)", "url": CRDB, "kind": "docs"},
            {"title": "AWS: Precision clock and time synchronization on your EC2 instance", "url": EC2TIME, "kind": "docs"}],
   "try": {"title": "The price of commit wait", "minutes": 3,
    "steps": ["Predict the average wait of pod-b when its clock is 20 ms behind with an honest bound of 20 ms.",
              "From the `labs` folder, run the demo.",
              "Compare the row with the bound that claims 5 ms with the row above it."],
    "code": kt(f"{D}/CommitWaitDemo.kt", "sfz.dist.l03.demo.CommitWaitDemoKt"),
    "expect": "```text\npod-b's clock                          lost  pod-a waits (avg)  pod-b waits (avg)\n1 ms behind, bound 1 ms                   0             3.0 ms             3.0 ms\n4 ms behind, bound 4 ms                   0             3.0 ms             9.0 ms\n7 ms behind, bound 7 ms                   0             3.0 ms            15.0 ms\n20 ms behind, bound 20 ms                 0             3.0 ms            41.0 ms\n250 ms behind, bound 250 ms               0             3.0 ms           501.0 ms\n20 ms behind, bound claims 5 ms          71             3.0 ms            11.0 ms\n```\n\nWith honest bounds, nothing is lost, and the wait is about twice the bound. With a bound that lies, the wait is too short, and 71 confirmed writes are lost."}}
 ],
 "analogy": "Picture a shop with two tills that print the time on each receipt, and till B runs 15 seconds slow. A customer buys a jacket at till A and returns it at till B ten seconds later. In the evening the owner keeps only the latest receipt for each item. By the printed times the return came first, so the books say that the jacket was never returned. Commit wait is a till that prints the latest time it can be, and holds each receipt until that time is past. The picture breaks on the size: a person notices 15 seconds, and nobody reads a few milliseconds.",
 "in_your_world": "Search your code for `currentTimeMillis()` and `Instant.now()` next to a subtraction: each one is a duration on the wall clock. In Cassandra or ScyllaDB, each update of one cell from two services is last write wins with client clocks. Check that your machines run chrony or the time service of your cloud, and alert on its offset.",
 "mistake": "The usual mistake is to order events from two machines by their wall-clock stamps, for example to keep the latest status of a payment. A skew larger than the gap between two causal writes drops the second write, and the store says OK. Keep each status change as its own row, use a conditional write, or use a logical clock.",
 "compare": {
  "title": "Timing an issuer call",
  "a": {"label": "Wall clock: wrong across a step", "lang": "kotlin", "title": "IssuerTimer.kt (a sketch)",
        "src": "val start = System.currentTimeMillis()\nval code = issuer.authorize(key, amount)\nval tookMs = System.currentTimeMillis() - start        // a step in between: wrong, maybe negative\nlatency.record(tookMs)"},
  "b": {"label": "Monotonic clock: always a duration", "lang": "kotlin", "title": "IssuerTimer.kt (a sketch)",
        "src": "val mark = TimeSource.Monotonic.markNow()             // reads System.nanoTime() on the JVM\nval code = issuer.authorize(key, amount)\nval took = mark.elapsedNow()                          // a Duration, never negative\nlatency.record(took.inWholeMilliseconds)"},
  "note": "Both read a clock two times and subtract. The left version reads the wall clock, which a step can move in either direction between the reads. The right version reads the monotonic clock. Log the wall-clock time next to the result, as the moment of the call."
 },
 "worked": {
  "title": "The error bound of a clock, by hand",
  "steps": [
   {"say": "Take the settings of the Spanner paper. The bound is 1 ms at each sync, the sync comes each 30 seconds, and the drift is 200 ppm.", "lang": "text",
    "code": "bound at sync: 1 ms\ndrift:         200 ppm = 200 us each second\npoll:          30 s"},
   {"say": "Add the drift since the sync to the bound, and round up, because a bound must never be too small.", "lang": "text",
    "code": " 0 s after the sync: 1 + 0     = 1 ms\n15 s after the sync: 1 + 3     = 4 ms\n30 s after the sync: 1 + 6     = 7 ms, then the next sync: 1 ms"},
   {"say": "The lab test `with a 30-second poll the error bound is a sawtooth from 1 to 7 ms` checks these values, and it passed on the test Mac.", "lang": "text",
    "code": "interval = [reading - bound, reading + bound]\n15 s after the sync, reading 10:00:15.000 -> [10:00:14.996, 10:00:15.004]"}
  ]
 },
 "lab": {
  "title": "Drifting clocks, a register that loses writes, and commit wait",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l03/Clocks.kt", f"{lab}/main/kotlin/sfz/dist/l03/Registers.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 16 tests ran and 16 failed. `Sim` and `causalChain` are given.",
   "Write `DriftingClock.millis`, `errorBoundMs` and `bounds` (exercise 1). Run the tests: the 8 tests of `ClockTest` pass.",
   "Write `LwwRegister.apply` (exercise 2): the higher stamp wins, and a tie goes to the larger writer name. Run the tests: 13 pass.",
   "Write `Writer.writeWithCommitWait` (exercise 3).",
   "Run the tests until all 16 pass, with the property test of 200 random clocks."
  ],
  "hints": [
   "`millis`: `sim.now + offsetAtSync + (sim.now - syncedAt) * driftPpm / 1_000_000`.",
   "`errorBoundMs`: `Math.ceilDiv(a, b)` rounds a positive division up.",
   "In `writeWithCommitWait`, read `clock.bounds().latest` one time, before you send. In the OK callback, a local `fun check()` calls `done` or schedules itself with `sim.after(1)`."
  ],
  "done_when": "All 16 tests in `sfz.dist.l03` pass."
 },
 "drill": {
  "title": "Commit wait from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `writeWithCommitWait(value, done)` from `clock.bounds()`, `store.write(write, ack)` and `sim.after(ms, action)`. Then compare your code with the answer.",
  "answer": block(SOL, "fun writeWithCommitWait(")
 },
 "recap": [
  "The monotonic clock measures a duration, and a step of the wall clock turned an 18 ms trip into -982 ms.",
  "Clocks drift and NTP pulls them back, so two machines always have a skew, and an honest clock reports a bound.",
  "Last write wins with client clocks dropped a refund that came 6 ms later, because its clock was 15 ms behind.",
  "A skew larger than the gap between causal writes lost 13.8% of confirmed writes at 20 ms, and the store said OK each time.",
  "Commit wait stamps a write with the latest time and waits until the earliest time passes it, so stamps follow real time.",
  "Commit wait costs about twice the bound, and a bound that lies lost 71 of 1,000 writes."
 ],
 "quiz": [
  {"q": "A heartbeat watcher computes the silence of each machine as `System.currentTimeMillis() - lastSeen`. NTP steps the clock of the watcher forward by 3 seconds. What occurs?",
   "options": ["Nothing, because each silence grows by the same amount", "The phi values drop, so the watcher waits longer",
               "Each machine looks 3 s quieter, and a short timeout suspects all", "The heartbeats carry their own stamps, so the step cancels"],
   "answer": 2,
   "why": "The silence comes from the wall clock of the watcher, so each silence jumps by 3 seconds at once. A detector with a timeout under 3 seconds suspects the whole group. Measure the silence with `nanoTime()`, and the step does not show.",
   "from": "dist-02"},
  {"q": "Which use of `System.nanoTime()` is correct?",
   "options": ["Stamping a payment so another service can order it", "Checking a 2-second deadline inside one running program",
               "Comparing when two machines got the same message", "Saving the creation time of a payment in a database"],
   "answer": 1,
   "why": "The JDK docs say that `nanoTime` can only measure elapsed time, and that its values mean something only inside one JVM. A deadline inside one program is elapsed time. The other three need a time that another machine or a later run can read."},
  {"q": "Two services update the status of one payment in Cassandra, each with its own clock. The clocks are 30 ms apart, and a status change often follows the other service's write within 10 ms. What do you expect?",
   "options": ["Some confirmed writes are dropped with no error", "Cassandra rejects the write with the older stamp",
               "The writes are merged into one status", "Nothing, because 30 ms is a small skew"],
   "answer": 0,
   "why": "The skew is larger than the gap between causal writes, so the later write can carry the older stamp and lose. The store still says OK. In the lab, 20 ms of skew lost 13.8% of the writes."},
  {"q": "A node of a database with commit wait has an error bound of 4 ms. About how long does each commit wait after it gets its stamp?",
   "options": ["0 ms, because the stamp is already in the past", "About 4 ms, the bound", "About 8 ms, twice the bound", "About 30 s, the poll interval"],
   "answer": 2,
   "why": "The stamp is `latest`, up to one bound past the true time. The wait ends when `earliest`, one bound before the reading, passes the stamp. That is about 2ε, as the Spanner paper says."},
  {"q": "A machine has a clock 20 ms behind, and its error bound claims 5 ms. It uses commit wait. What occurs?",
   "options": ["Commit wait still protects each write", "The machine waits 20 ms, because it measures its offset",
               "Some confirmed writes are lost, because the wait is too short", "The store rejects its writes"],
   "answer": 2,
   "why": "Commit wait is only as good as the bound. In `CommitWaitDemo`, this clock lost 71 of 1,000 confirmed writes. That is why CockroachDB servers crash when the observed offset exceeds the maximum offset."}
 ],
 "terms": [
  {"term": "Wall clock", "plain": "The time of day, kept near UTC by corrections that can make it step."},
  {"term": "Monotonic clock", "plain": "A counter that only moves forward, for durations on one machine."},
  {"term": "Clock skew", "plain": "The difference between the clocks of two machines at the same moment."},
  {"term": "Drift", "plain": "How much faster or slower a clock runs than true time, in parts per million."},
  {"term": "Last write wins", "plain": "Of two writes to one item, keep the one with the highest stamp and drop the other."},
  {"term": "Clock error bound", "plain": "The most that a clock can be off; reported as the interval earliest to latest."},
  {"term": "Commit wait", "plain": "Wait until the earliest possible time passes the stamp of a commit before it shows."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our servers run NTP, so the clocks agree. We can keep the status with the latest timestamp.\" Explain what can go wrong, and what you suggest.",
  "answer": "NTP keeps a clock near the time of its server, but each clock still has a skew of some milliseconds, and the sync assumes equal trips in both directions. If one service writes a status a few milliseconds after it reads the other service's status, a skew larger than that gap gives the later write the older stamp. The store keeps the old status and says OK to both. I suggest one row for each status change, or a conditional write. If we need order by real time, we need a clock with a bound and commit wait, and a check that stops a node when its clock breaks the bound."
 },
 "deeper": {
  "minutes": 10,
  "body": "ClockBound computes its bound from the NTP data of chrony: the absolute offset, plus the root dispersion, plus half of the root delay. Its README gives the formula.\n\nThe lesson on logical clocks orders events with no physical clock. The lesson on process pauses shows that a program can stop between the reading of a clock and the use of the reading."
 },
 "sources": [
  {"title": "Corbett and colleagues: Spanner, Google's globally distributed database (OSDI 2012)", "url": SPANNER},
  {"title": "Cloudflare: How and why the leap second affected Cloudflare DNS (2017)", "url": CFLEAP},
  {"title": "Kingsbury: Call me maybe: Cassandra (2013)", "url": JEPSEN},
  {"title": "JDK 25: java.lang.System", "url": JDK},
  {"title": "AWS: Precision clock and time synchronization on your EC2 instance", "url": EC2TIME}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/dist03_stage.py), added by another agent
from dist03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
