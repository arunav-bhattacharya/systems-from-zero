"""Lesson dist-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/dist02.py

The running example: the payments machine of the course sends one heartbeat each second to a watcher, which hands its
work to a standby when it suspects the machine. Two links from the lab: a calm LAN (1 to 5 ms) and a jittery WAN
(30 to 830 ms), labs/sim/src/main/kotlin/sfz/dist/l02/Heartbeats.kt. Each number and each output in the text comes from
a run on the test Mac (Apple M2 Max) or from a source that the text names. See brief/retrofit/dist-02.md.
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


D = f"{lab}/demo/kotlin/sfz/dist/l02/demo"
SOL = f"{lab}/solution/kotlin/sfz/dist/l02/Detectors.kt"
DET = "sfz.dist.l02.demo.DetectorDemoKt"
BAILIS = "https://aphyr.com/posts/288-the-network-is-reliable"
RFC = "https://www.rfc-editor.org/rfc/rfc6298"
PHI = "https://dspace.jaist.ac.jp/dspace/handle/10119/4784"
SWIM = "https://www.cs.cornell.edu/projects/Quicksilver/public_pdfs/SWIM.pdf"
LIFE = "https://www.hashicorp.com/en/blog/making-gossip-more-robust-with-lifeguard"
MEMBER = "https://github.com/hashicorp/memberlist/blob/master/config.go"
CASS = "https://github.com/apache/cassandra/blob/cassandra-5.0/src/java/org/apache/cassandra/gms/FailureDetector.java"
GRAY = "https://pages.cs.wisc.edu/~ra/Classes/739-sp20/papers/grayfailure-hotos17.pdf"
AWS = "https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks"

# ------------------------------------------------------------------ part 1 (the video "failure-detection" sits here)
S0 = """A failure detector suspects a machine after T ms of silence. A short T raises false alarms on a slow link, and a long T leaves a dead machine alone for T. Pick T from measured gaps.

The example of this lesson is the payments machine. It sends a heartbeat, a small "I am alive" message, each second. A watcher hands the work to a standby when it suspects the machine. The watcher sees only messages, so it measures silence: the time since the last heartbeat.

Both errors cost money:

- A long T: payments go to a dead machine for T seconds before the failover starts.
- A short T: a false alarm. The standby takes the work while the first machine still does it, which is the double charge of the lesson on partial failure.

A real case: Bailis and Kingsbury report an Elasticsearch cluster that split in two on about 1 start in 10. Its discovery messages sometimes took longer than 3 seconds. A timeout of 15 seconds fixed it.

The lab has two links. On the calm link, each heartbeat takes 1 to 5 ms. On the jittery link, between two regions, each heartbeat takes 30 to 830 ms. So a gap between two heartbeats is 1,000 ms plus the difference of two delays, up to 1,800 ms.

`DetectorDemo` runs 300 seconds of heartbeats and then kills the machine. On the test Mac:

- 1,500 ms on the calm link: no false alarm, and the crash was noticed in 1,509 ms.
- 1,500 ms on the jittery link: 15 false alarms, on a machine that never failed.
- 3,000 ms: no false alarm on either link, and 3,009 ms on the calm link, twice the time that it needs.

One number cannot suit both links. So measure the gaps over days, and put T past the gaps that a healthy machine gives.

Next action: run the box, and predict the false alarms of the 1,500 ms timeout first."""

FX = [("Fixed 1,500 ms", 2219, "2,219 ms, 15 alarms"), ("Fixed 3,000 ms", 3719, "3,719 ms, 0 alarms"),
      ("Fixed 6,000 ms", 6719, "6,719 ms, 0 alarms")]
L0 = ("Bars: on the jittery link, the time to notice a crash and the false alarms in 300 seconds. 1,500 ms: 2,219 ms and "
      "15 false alarms. 3,000 ms: 3,719 ms and none. 6,000 ms: 6,719 ms and none.")
FIG0 = figure(
    "Fast on the jittery link costs 15 false alarms",
    "Time from the crash to the suspicion on the jittery link, for three fixed timeouts, with the false alarms of 300 seconds.",
    bars([(a, v, t, "sky") for a, v, t in FX], 6719, L0, 0),
    bars([(a, v, t, "sky") for a, v, t in FX], 6719, L0, 0, wide=False),
    "Run of `DetectorDemo` on the test Mac. The time adds the delay of the last heartbeat, about 700 ms on this link.")

# ------------------------------------------------------------------ part 2
S1 = """Let the timeout learn what normal looks like. TCP does it for its retransmission timer, and the phi accrual detector does it for heartbeats.

RFC 6298 gives the rule of TCP. It keeps a smoothed round-trip time and a smoothed variation. Each new measurement moves the time by 1/8 of the difference, and the variation by 1/4. The timeout is the time plus 4 times the variation. A steady path gets a tight timeout, and a jumpy path a loose one.

The phi accrual detector of Hayashibara and colleagues (2004) gives a level of suspicion, phi, in place of yes or no. It keeps a window of recent gaps between heartbeats, with their mean and variance. The lab keeps 1,000 gaps. Then it asks: if the machine is healthy, how likely is a silence this long? Phi is that chance as a count of zeros:

- phi 1 is a chance of 1 in 10;
- phi 2 is 1 in 100;
- phi 8 is 1 in 100 million.

The detector suspects the machine when phi passes a threshold. Cassandra uses 8 by default. The paper and the lab use a bell curve for the gaps, and a floor of 100 ms for the standard deviation. The lab test `phi crosses 8 about 5_6 standard deviations past the mean` passed on the test Mac: with gaps of exactly 1,000 ms, the detector suspects after 1,555 to 1,565 ms of silence.

On the test Mac, phi > 8 raised no false alarm on either link. It noticed the crash in 1,569 ms on the calm link and in 3,449 ms on the jittery link. Each link got its own wait from its own history. The fixed 3,000 ms timeout needed 3,009 ms and 3,719 ms.

Cassandra uses a simpler form that reads only the mean gap. Its source code drops gaps longer than twice the gossip interval, so one long gap does not change the history.

Next action: read the phi rows of the box output, and compare them with the fixed rows."""

PH = [("Phi > 8, calm link", "Phi 8, calm", 1569, "1,569 ms"), ("Fixed 3 s, calm link", "Fixed 3 s, calm", 3009, "3,009 ms"),
      ("Phi > 8, jittery link", "Phi 8, jittery", 3449, "3,449 ms"), ("Fixed 3 s, jittery link", "Fixed 3 s, jittery", 3719, "3,719 ms")]
L1 = ("Bars: time to notice a crash, with no false alarm in each case. Phi above 8 on the calm link: 1,569 ms. Fixed 3 s "
      "on the calm link: 3,009 ms. Phi on the jittery link: 3,449 ms. Fixed 3 s on the jittery link: 3,719 ms.")
FIG1 = figure(
    "Phi: 1.6 s on a calm link, 3.4 s on jitter",
    "Time from the crash to the suspicion, for phi > 8 and a fixed 3,000 ms timeout. None of the four raised a false alarm.",
    bars([(a, v, t, "sky") for a, _, v, t in PH], 3719, L1, 0),
    bars([(b, v, t, "sky") for _, b, v, t in PH], 3719, L1, 0, wide=False),
    "Run of `DetectorDemo` on the test Mac, 300 seconds of heartbeats, then a crash.")

# ------------------------------------------------------------------ part 3
S2 = """A paused machine and a dead machine send the same thing: nothing. So each detector that notices a crash in less than 4 seconds also suspects a 4-second pause.

A pause stops the whole program, also the thread that sends heartbeats. A long garbage collection does it, and so does a frozen virtual machine. The lesson on process pauses measures them.

`DetectorDemo pause` freezes the machine for 4 seconds at 199 s, and kills it at 300 s. On the calm link of the test Mac:

- The fixed 1,500 ms and 3,000 ms timeouts each raised 1 false alarm.
- Phi > 8 and phi > 12 each raised 1 false alarm, and suspected the live machine for 2,440 ms and 2,300 ms.
- Only the fixed 6,000 ms timeout stayed quiet, and it needed 6,009 ms for the real crash.

This is not bad tuning. The only way to never suspect a 4-second pause is to never suspect a machine before 4 seconds.

The pause also leaves a trace. The gap of about 4,000 ms stays in the window of 1,000 gaps, and it raises the standard deviation. So phi > 8 needed 1,999 ms for the crash at 300 s, in place of 1,569 ms. That is why Cassandra drops long gaps from its history.

So a detector only suspects. Build the system so that a wrong suspicion costs time and never data. A machine that wakes from a pause continues its work, maybe still sure that it is the leader. The lesson on leases and fencing tokens stops its late writes.

Next action: run the box with `pause`, and find the one detector with no false alarm."""

PZ = [("Fixed 1,500 ms", 2500, "2,500 ms"), ("Phi > 8", 2440, "2,440 ms"), ("Phi > 12", 2300, "2,300 ms"),
      ("Fixed 3,000 ms", 1000, "1,000 ms"), ("Fixed 6,000 ms", 0, "0 ms")]
L2 = ("Bars: time that each detector suspected the live machine during a 4-second pause on the calm link. Fixed 1,500 ms: "
      "2,500 ms. Phi above 8: 2,440 ms. Phi above 12: 2,300 ms. Fixed 3,000 ms: 1,000 ms. Fixed 6,000 ms: 0.")
FIG2 = figure(
    "A 4 s pause: each detector under 4 s suspects it",
    "Time that each detector suspected the live machine, on the calm link, with one 4-second pause at 199 s.",
    bars([(a, v, t, "peach") for a, v, t in PZ], 2500, L2, 1),
    bars([(a, v, t, "peach") for a, v, t in PZ], 2500, L2, 1, wide=False),
    "Run of `DetectorDemo` with `pause` on the test Mac. Each detector except the 6,000 ms timeout raised one false alarm.")

# ------------------------------------------------------------------ part 4
S3 = """In a large group, let each member ping one random member, and ask k other members to check before it suspects. That protocol is SWIM.

If each of n machines sends heartbeats to each other machine, that is n × (n − 1) messages a second. And each verdict rests on one path. If only the link from A to B is broken, A suspects B, and each other member reaches B.

SWIM (Das, Gupta and Motivala, 2002) works in protocol periods. In each period:

1. A member pings one random member, the target.
2. If no ack comes in time, it sends a ping-req to k other members, and they ping the target.
3. If none of them gets an ack, the member marks the target suspect, not dead.
4. The news spreads by gossip on the pings and acks that members send anyway.
5. The target refutes the suspicion with a higher incarnation number, a counter that only it can raise. With no refutation in time, the target is declared dead.

The paper says that the size of the group does not change two things. They are the expected time to the first detection and the load of each member.

HashiCorp memberlist uses SWIM. Its LAN defaults, from its source code: a probe each second, 500 ms to wait for an ack, and 3 indirect checks.

Lifeguard (HashiCorp, 2017) found that many false alarms came from the accuser. A member with no free processor time misses acks that did arrive. So a member keeps a score of its own health. When the score is bad, it probes less often, up to 8 seconds between probes in memberlist. HashiCorp reported more than 50 times fewer false alarms. Cassandra has a guard of the same kind: after a local pause of more than 5,000 ms, it marks no node down.

Not measured: each SWIM and Lifeguard fact here comes from the sources, read for this lesson.

Next action: read the figure, and name the message that saves B from a false alarm."""

def fig3(wide):
    return sequence(
        "Sequence: member A pings B and gets no ack in 500 ms. A sends a ping-req to C, and C pings B, with no ack. A marks B "
        "suspect and gossips it. B hears the rumour and answers alive with incarnation 2, which beats the suspicion.",
        [(("Member A", "A"), "sky"), (("Helper C", "C"), "sky"), (("Target B", "B"), "mint")],
        [("call", 0, 2, "ping"), ("note", 0, ("no ack in 500 ms", "no ack"), ""),
         ("call", 0, 1, ("ping-req B", "ping-req")), ("call", 1, 2, "ping"), ("note", 1, "no ack", ""),
         ("note", 0, ("B is suspect, gossip it", "B suspect"), ""),
         ("reply*", 2, 0, ("alive, incarnation 2", "alive, inc. 2"))], wide=wide)


FIG3 = figure(
    "SWIM checks through others before it suspects",
    "One protocol period of member A, from the top to the bottom. The suspicion of B ends with its higher incarnation number.",
    fig3(True), fig3(False),
    "Not measured. Source: Das, Gupta and Motivala, SWIM (DSN 2002), and the memberlist LAN defaults.")

# ------------------------------------------------------------------ part 5
S4 = """A gray failure is a part that passes its health checks and fails at its real work. A redundant network with many paths can make it more likely to hurt.

Huang and colleagues at Microsoft (HotOS 2017) wrote that gray failure is behind most incidents of their cloud systems. Their key idea is differential observability: the part that suffers sees the failure, and the part that decides to act does not. In one of their cases, a driver bug broke the network inside some virtual machines. The failure detector got the heartbeats of those machines through a host agent, over a local channel. It saw nothing wrong until users reported the problem.

Their numbers for a network with many core switches:

- When a core switch crashes, traffic goes around it.
- When a core switch drops some packets and stays up, traffic still goes through it.
- A request that fans out to m back-end servers touches a given switch of n with the chance 1 − ((n − 1)/n)^m.

A fanned-out request is as slow as its slowest part. So one gray switch slows almost each large request, and more switches give more chances that one of them is gray.

`GrayDemo` computes the formula. On the test Mac, with 16 core switches, one request touched the gray switch with 6.3%. With a fan-out of 10 it was 47.6%, and with a fan-out of 100 it was 99.8%. With 64 switches and a fan-out of 100, it was 79.3%.

So judge health by what customers see. A synthetic payment through the full path each few seconds sees what a customer sees. A proxy with outlier detection watches the real answers of each copy, and stops sending to a copy whose requests fail.

Next action: run the box, and read the row for 64 switches."""

FO = [("Fan-out 1", 6.3, "6.3%"), ("Fan-out 10", 47.6, "47.6%"), ("Fan-out 100", 99.8, "99.8%"), ("Fan-out 1,000", 100.0, "100.0%")]
L4 = ("Bars: the chance that one request touches the one gray switch of 16. Fan-out 1: 6.3%. Fan-out 10: 47.6%. "
      "Fan-out 100: 99.8%. Fan-out 1,000: 100%.")
FIG4 = figure(
    "Fan-out 100: 99.8% touch the gray switch",
    "The chance that one request crosses the one gray switch of 16 core switches, for four fan-outs, in percent.",
    bars([(a, v, t, "stone") for a, v, t in FO], 100, L4, 2),
    bars([(a, v, t, "stone") for a, v, t in FO], 100, L4, 2, wide=False),
    "Run of `GrayDemo` on the test Mac. The formula comes from Huang and colleagues, HotOS 2017, section 2.1.")

# ------------------------------------------------------------------ part 6
S5 = """Give each copy two checks. A shallow liveness check asks if the program runs: if not, restart it. A deep readiness check asks if it can do a payment: if not, stop the traffic to it and leave it running.

Part 2 of `GrayDemo` runs a payments program with 20 database connections, 100 requests a second. From 20 s to 50 s, each connection is stuck behind a lock. Each second, two checks test the program. On the test Mac:

- Users served: 100% before 20 s, 0% from 20 s to 50 s, 100% after.
- The shallow check reported 10 of 10 in each 10-second window, also while no user got an answer.
- The deep check, which borrows a connection like a payment does, reported 0 of 10 from 20 s to 50 s.

The deep check has its own risk. When the shared database is slow, each copy fails its deep check at the same moment. A load balancer that removes all copies turns a slow database into a full outage. The AWS article on health checks says that its load balancers fail open. When all servers fail the check at once, traffic goes to all of them.

Two rules follow:

1. Wire the deep check to readiness only. A deep check wired to liveness restarts each copy at once when the database is slow, and the new copies load it more.
2. Kubernetes names the two checks liveness and readiness.

Next action: find the health check of one service of yours, and write which question it answers."""

def check(deep):
    def draw(s, x, y):
        s.card(x + 0, y, 76, 40, "Check", "sky")
        s.card(x + 112, y, 96, 40, "Program", "mint")
        s.card(x + 244, y, 76, 40, "Pool", "acc" if deep else "lilac")
        s.line(x + 78, y + 20, x + 106, y + 20, "ln", True)
        if deep:
            s.line(x + 210, y + 20, x + 238, y + 20, "ln", True)
            s.text(x + 160, y + 72, "0 of 10: not ready", "cap mute")
        else:
            s.text(x + 160, y + 72, "10 of 10: alive", "cap mute")
        s.text(x + 282, y + 56, "20 stuck", "cap sm mute")
    return draw


L5 = ("Two versions of one check. The shallow check reaches the program and stops: 10 of 10, alive. The deep check goes "
      "on to the pool of 20 stuck connections: 0 of 10, not ready.")
V5 = [("Shallow: liveness", check(False)), ("Deep: readiness", check(True))]
FIG5 = figure(
    "The shallow check stops before the stuck pool",
    "Where each check goes, from 20 s to 50 s of the run. An arrow is the path of the check.",
    compare(L5, 84, *V5), compare(L5, 84, *V5, wide=False),
    "Run of `GrayDemo` on the test Mac: users served 0% from 20 s to 50 s, while the shallow check said 10 of 10.")

# ------------------------------------------------------------------ the record
L = {
 "id": "dist-02",
 "format": 2,
 "title": "Detecting failure: timeouts, heartbeats and gray failure",
 "minutes": 65,
 "goal": "By the end, you can pick a timeout from measured gaps and say what it costs, and build a phi accrual detector. You can also say how SWIM checks before it suspects, and find a gray failure that each health check misses.",
 "before": [
  {"id": "dist-01", "idea": "A request with no reply has an unknown result, and no timeout tells a slow machine from a dead one."},
  {"id": "found-02", "idea": "A percentile, such as the p99, gives the value that 99 of 100 measurements beat."}
 ],
 "warmup": {
  "q": "A machine sends a heartbeat each second over a link where each heartbeat takes 30 to 830 ms. A watcher suspects it after 1,500 ms of silence. The machine never fails. How many false alarms in 300 seconds?",
  "options": ["None, because 1,500 ms is longer than each delay", "One, at the start of the run",
              "15, because a gap can reach 1,800 ms", "300, one for each heartbeat"],
  "answer": 2,
  "why": "A gap is 1,000 ms plus the difference of two delays, so it can reach 1,800 ms. On the test Mac, `DetectorDemo` counted 15 false alarms in 300 seconds. The delay of one heartbeat is not the gap between two heartbeats."
 },
 "sections": [
  {"h": "A timeout trades speed for false alarms", "body": S0, "figure": FIG0,
   "refs": [{"title": "Bailis and Kingsbury: The Network Is Reliable (the Elasticsearch case)", "url": BAILIS, "kind": "read"}],
   "try": {"title": "Fixed timeouts on two links", "minutes": 4,
    "steps": ["Predict the false alarms of a 1,500 ms timeout on the jittery link in 300 seconds.",
              "From the `labs` folder, run the demo. Read only the rows that start with `fixed`.",
              "Compare the detection of the 3,000 ms timeout on the two links."],
    "code": kt(f"{D}/DetectorDemo.kt", DET),
    "expect": "```text\nThe node dies at 300 s\n\ncalm LAN: each heartbeat takes 1 to 5 ms\ndetector          false alarms  suspected while alive   detection\nfixed 1,500 ms               0                   0 ms     1509 ms\nfixed 3,000 ms               0                   0 ms     3009 ms\nfixed 6,000 ms               0                   0 ms     6009 ms\nphi > 8                      0                   0 ms     1569 ms\nphi > 12                     0                   0 ms     1709 ms\n\njittery WAN: each heartbeat takes 30 to 830 ms\ndetector          false alarms  suspected while alive   detection\nfixed 1,500 ms              15                1540 ms     2219 ms\nfixed 3,000 ms               0                   0 ms     3719 ms\nfixed 6,000 ms               0                   0 ms     6719 ms\nphi > 8                      0                   0 ms     3449 ms\nphi > 12                     0                   0 ms     3889 ms\n```\n\nThe 3,000 ms timeout needs 3,009 ms on the calm link and 3,719 ms on the jittery link. The timer starts when the last heartbeat arrives, so the delay of that heartbeat adds to the detection. The demo runs in virtual time with a fixed seed, so each run prints the same lines."}},
  {"h": "A timeout that learns: phi accrual", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 6298: Computing TCP's Retransmission Timer", "url": RFC, "kind": "docs"},
            {"title": "Hayashibara and colleagues: The phi accrual failure detector (2004)", "url": PHI, "kind": "read"}],
   "try": {"title": "Phi on two links", "minutes": 3,
    "steps": ["Before you look, predict which link gives phi > 8 the longer wait.",
              "Read the four `phi` rows of the output of the box above.",
              "Compare `phi > 12` with `phi > 8` on each link."],
    "code": kt(f"{D}/DetectorDemo.kt", DET),
    "expect": "Phi > 8 noticed the crash in 1,569 ms on the calm link and in 3,449 ms on the jittery link, with no false alarm. Phi > 12 needed 1,709 ms and 3,889 ms. A higher threshold waits longer and gives fewer false alarms."}},
  {"h": "A pause looks like a crash", "body": S2, "figure": FIG2,
   "try": {"title": "A 4-second pause", "minutes": 4,
    "steps": ["Predict which detectors raise a false alarm when the machine freezes for 4 seconds.",
              "From the `labs` folder, run the demo with `pause`.",
              "Compare the detection of `phi > 8` on the calm link with the run without a pause."],
    "code": kt(f"{D}/DetectorDemo.kt", DET, "pause"),
    "expect": "```text\nThe node freezes for 4 s at 199 s, then dies at 300 s\n\ncalm LAN: each heartbeat takes 1 to 5 ms\ndetector          false alarms  suspected while alive   detection\nfixed 1,500 ms               1                2500 ms     1509 ms\nfixed 3,000 ms               1                1000 ms     3009 ms\nfixed 6,000 ms               0                   0 ms     6009 ms\nphi > 8                      1                2440 ms     1999 ms\nphi > 12                     1                2300 ms     2239 ms\n\njittery WAN: each heartbeat takes 30 to 830 ms\ndetector          false alarms  suspected while alive   detection\nfixed 1,500 ms              16                4070 ms     2109 ms\nfixed 3,000 ms               1                1030 ms     3609 ms\nfixed 6,000 ms               0                   0 ms     6609 ms\nphi > 8                      1                1380 ms     3619 ms\nphi > 12                     1                 960 ms     4129 ms\n```\n\nOnly the 6,000 ms timeout has no false alarm. Phi > 8 on the calm link now needs 1,999 ms, in place of 1,569 ms, because the long gap is in its window."}},
  {"h": "SWIM asks others before it accuses", "body": S3, "figure": FIG3,
   "refs": [{"title": "Das, Gupta and Motivala: SWIM (DSN 2002)", "url": SWIM, "kind": "read"},
            {"title": "HashiCorp: Making gossip more robust with Lifeguard", "url": LIFE, "kind": "read"},
            {"title": "memberlist: config.go (DefaultLANConfig)", "url": MEMBER, "kind": "docs"}],
   "try": {"title": "Trace one SWIM period", "minutes": 3,
    "steps": ["On paper, draw five members A to E. Only the link from A to B is broken.",
              "Trace one period of A with k = 3: who pings whom, and who gets an ack.",
              "Write the result for B. Then write it for a heartbeat detector on A alone."],
    "expect": "No output: this box is on paper. A pings B and gets no ack. A sends a ping-req to C, D and E, each of them pings B, and B acks them. They pass the acks to A, so B is not suspect. A heartbeat detector on A alone suspects B, because it has only the one broken path."}},
  {"h": "Gray failure: checks say fine", "body": S4, "figure": FIG4,
   "refs": [{"title": "Huang and colleagues: Gray Failure (HotOS 2017)", "url": GRAY, "kind": "read"}],
   "try": {"title": "Fan-out and one gray switch", "minutes": 3,
    "steps": ["Predict the share of requests with a fan-out of 100 that touch one gray switch of 64.",
              "From the `labs` folder, run the demo. Read part 1 of the output.",
              "Find the fan-out where 16 switches pass 90%."],
    "code": kt(f"{D}/GrayDemo.kt", "sfz.dist.l02.demo.GrayDemoKt"),
    "expect": "```text\nChance that one request touches the one gray switch\nswitches    fan-out 1         10        100      1,000\n4               25.0%      94.4%     100.0%     100.0%\n16               6.3%      47.6%      99.8%     100.0%\n64               1.6%      14.6%      79.3%     100.0%\n```\n\nWith 64 switches and a fan-out of 100, 79.3% of the requests cross the gray switch. With 16 switches, the share passes 90% between a fan-out of 10 and 100."}},
  {"h": "Shallow and deep health checks", "body": S5, "figure": FIG5,
   "refs": [{"title": "AWS: Implementing health checks", "url": AWS, "kind": "read"}],
   "try": {"title": "A health check that lies", "minutes": 3,
    "steps": ["Run the demo of the box above again, and read part 2 of the output.",
              "Find the windows where users get 0% and the shallow check says 10 of 10.",
              "Write what a deep check wired to liveness does when the database is slow."],
    "code": kt(f"{D}/GrayDemo.kt", "sfz.dist.l02.demo.GrayDemoKt"),
    "expect": "```text\nA payments service, 100 requests a second; all 20 database connections stuck from 20 s to 50 s\nseconds        users served   shallow check (live)   deep check (ready)\n0-10                   100%                 10 of 10               10 of 10\n10-20                  100%                 10 of 10               10 of 10\n20-30                    0%                 10 of 10                0 of 10\n30-40                    0%                 10 of 10                0 of 10\n40-50                    0%                 10 of 10                0 of 10\n50-60                  100%                 10 of 10               10 of 10\n60-70                  100%                 10 of 10               10 of 10\n```\n\nFrom 20 s to 50 s, users get nothing and the shallow check stays green. A deep check wired to liveness restarts each copy when the database is slow."}}
 ],
 "analogy": "A friend hikes alone and promised to text \"all good\" each half hour. The text is the heartbeat, you on the sofa are the watcher, and the rescue team is the standby. On a city walk she is never late, so 35 minutes of silence worries you. In the mountains she is often 40 minutes late, so you give her more time: that is phi. The picture breaks after a false alarm. A friend whom rescue finds is glad, and a paused machine continues its work as if it still owns it.",
 "in_your_world": "You meet failure detectors in each cluster that elects a leader or moves work. Kafka, etcd, Cassandra and Consul have one, and so has your load balancer. Look up the timeout of one of them, and compare it with the p99.9 of the gaps that you measure. In Kubernetes, check that a liveness probe does not call the database.",
 "mistake": "The usual mistake is a timeout set from the p99 of the network delay, with no room for pauses of the machine itself. The delay of one message is not the gap between two heartbeats, and a long garbage collection stops the heartbeat thread too. Set the timeout from the gaps that you measure on the real machines, and make a false alarm cost time, not data.",
 "compare": {
  "title": "A shallow check and a deep check",
  "a": {"label": "Shallow: is the program up?", "lang": "kotlin", "title": "AliveCheck.kt (a sketch)",
        "src": "// liveness: answered by the web server thread,\n// so it stays green while each database connection is stuck\nfun alive(): Boolean = true"},
  "b": {"label": "Deep: can it do a payment?", "lang": "kotlin", "title": "ReadyCheck.kt (a sketch)",
        "src": "// readiness: borrows a connection from the pool, as a payment does\nfun ready(pool: DataSource): Boolean =\n    try {\n        pool.connection.use { c -> c.isValid(1) }      // 1 second for the database\n    } catch (e: SQLException) {\n        false\n    }"},
  "note": "The left check cannot see a stuck pool. The right check can, because it needs the same pooled connection as a payment. That is also its risk: a slow database makes each copy not ready at once. Let the deep check stop traffic to a copy, and never restart one."
 },
 "worked": {
  "title": "Phi by hand, on a calm link",
  "steps": [
   {"say": "Take ten gaps of exactly 1,000 ms. The mean is 1,000 ms, and the standard deviation is 0, so the floor of 100 ms applies.", "lang": "text",
    "code": "gaps:   1000 1000 1000 1000 1000 1000 1000 1000 1000 1000\nmean:   1000 ms\nstdDev: 0 ms -> floor 100 ms"},
   {"say": "A silence as long as the mean occurs half the time on a bell curve, so phi is minus the log of one half.", "lang": "text",
    "code": "silence 1000 ms: P = 0.5  -> phi = -log10(0.5) = 0.30"},
   {"say": "A silence 5 standard deviations past the mean is rare. The lab test `phi follows the bell curve past the mean` checks both values, and it passed on the test Mac.", "lang": "text",
    "code": "silence 1500 ms: 5 deviations late -> phi = 6.54\nsilence 1600 ms: 6 deviations late -> phi = 9.01   (past 8: suspect)"}
  ]
 },
 "lab": {
  "title": "Fixed timeouts against phi accrual, and the gray switch",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/dist/l02/Detectors.kt", f"{lab}/main/kotlin/sfz/dist/l02/GrayFailure.kt",
            f"{lab}/main/kotlin/sfz/dist/l02/Heartbeats.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 17 tests ran and 17 failed. `Heartbeats.kt` is given.",
   "Write `FixedTimeoutDetector` (exercise 1). Suspect only when the silence is strictly longer than the timeout. Run the tests: 5 pass.",
   "Write `PhiAccrualDetector.heartbeat` and `phi` (exercise 2). Keep the last `windowSize` gaps, and use the population standard deviation with its floor.",
   "Write `chanceToTouchGray` (exercise 3), one line.",
   "Run the tests until all 17 pass. Then read `ScenarioTest`: it states the claims of this lesson as numbers."
  ],
  "hints": [
   "`last?.let { nowMs - it > timeoutMs } ?: false` is the full body of `suspects`.",
   "Population variance is the mean of the squares minus the square of the mean. Floor it at 0.0 before `sqrt`.",
   "`1.0 - (1.0 - 1.0 / paths).pow(fanOut)` is the chance that some sub-request crosses the gray path."
  ],
  "done_when": "All 17 tests in `sfz.dist.l02` pass."
 },
 "drill": {
  "title": "Phi from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `phi(nowMs)` from the running sums of the gaps, with the floor on the standard deviation. Then compare your code with the answer.",
  "answer": block(SOL, "override fun phi(") if "override fun phi(" in read(SOL) else block(SOL, "fun phi(")
 },
 "recap": [
  "A fixed timeout trades the time to notice a crash for false alarms, and on the jittery link 1,500 ms gave 15 false alarms.",
  "Phi accrual learns the gaps of each link: 1.6 s on the calm link and 3.4 s on the jittery one, with no false alarm.",
  "A pause and a crash look the same, so each detector faster than the pause suspects it, and a suspicion must never cost data.",
  "SWIM pings one random member and asks k others before it suspects, and Lifeguard makes the accuser check its own health.",
  "A gray failure passes its health checks, and a request with a large fan-out almost always crosses the one gray switch.",
  "A shallow check answers liveness and a deep check answers readiness, and a deep check must never restart a copy."
 ],
 "quiz": [
  {"q": "The detector suspects the issuer machine, so the shop sends `pay-77` again to the standby. The first machine was only paused. What can happen to `pay-77`?",
   "options": ["Nothing, because the suspicion proves that it was not handled", "It is lost, because a suspected machine drops its requests",
               "The standby refuses it, because TCP sees the copy", "It is charged twice, unless both machines check one key store"],
   "answer": 3,
   "why": "A suspicion is not proof. The paused machine still holds `pay-77` and charges it when it wakes, and the standby charges it too. The idempotency key stops the double charge only if both machines check keys in one shared store, in the same transaction as the charge.",
   "from": "dist-01"},
  {"q": "A phi detector has seen 1,000 gaps of almost exactly 1,000 ms. Its floor for the standard deviation is 100 ms, and its threshold is 8. After about how much silence does it suspect the machine?",
   "options": ["About 1,000 ms, the mean gap", "About 1,560 ms", "About 8,000 ms, the threshold in seconds", "Never, because the deviation is zero"],
   "answer": 1,
   "why": "Phi passes 8 about 5.6 standard deviations past the mean. The floor makes the deviation 100 ms, so 1,000 + 5.6 × 100 is about 1,560 ms. The lab test found 1,555 to 1,565 ms."},
  {"q": "Your service has garbage collection pauses of up to 3 seconds. The cluster suspects a member after 2 seconds of silence. What occurs?",
   "options": ["The cluster suspects members during long pauses", "Nothing, because the network delay is under 2 seconds",
               "The member sends heartbeats from a separate thread", "The member tells the cluster about its pause first"],
   "answer": 0,
   "why": "A pause stops each thread of the program, also the heartbeat thread. For 3 seconds the member sends what a dead member sends: nothing. Each detector faster than the pause suspects it."},
  {"q": "In SWIM, member A gets no ack from B, but C, D and E each get an ack from B. What is the state of B after the period?",
   "options": ["Suspect, because A got no ack", "Dead, because one member got no ack",
               "Alive, because an indirect ping got an ack", "Unknown until B raises its incarnation"],
   "answer": 2,
   "why": "A asks k other members to ping the target before it suspects. An ack through any of them clears B. That is how SWIM avoids a false alarm when only the link from A to B is broken."},
  {"q": "All copies of a service fail their deep health check at the same moment, because the shared database is slow. The load balancer removes each failed copy. What is the result?",
   "options": ["The load is spread over the copies that pass", "A slow database becomes a full outage",
               "The database gets faster with no traffic, and all is well", "The shallow check takes over, and nothing changes"],
   "answer": 1,
   "why": "With each copy removed, no request gets an answer. The AWS article on health checks says that its load balancers fail open for this case. When all servers fail the check, traffic goes to all of them."}
 ],
 "terms": [
  {"term": "Heartbeat", "plain": "A small message that a machine sends at a fixed interval, so that its silence can be measured."},
  {"term": "Failure detector", "plain": "A program that decides when to suspect another machine, from how long it was silent."},
  {"term": "False alarm", "plain": "A detector suspects a machine that is alive, only slow or paused."},
  {"term": "Phi accrual detector", "plain": "A detector that gives a level of suspicion from how unusual the silence is, given the recent gaps."},
  {"term": "SWIM", "plain": "Random pings, indirect pings through k members, suspicion before death, and a refutation with an incarnation number."},
  {"term": "Incarnation number", "plain": "A counter that only a member can raise about itself, to beat an older suspicion."},
  {"term": "Gray failure", "plain": "A part that passes its health checks and fails at its real work."},
  {"term": "Differential observability", "plain": "The users of a part see its failure, and the detector that watches it does not."}
 ],
 "explain_back": {
  "prompt": "A colleague wants the failover of the payments database after 1 second of silence, \"so customers never wait\". Explain what that costs, and what you suggest.",
  "answer": "A timeout detects silence, not death. With 1 second, each slow heartbeat and each long pause of the database machine becomes a false alarm, and the standby takes the work while the first machine still does it. I suggest that we measure the gaps between heartbeats over days and set the timeout past them, or use phi accrual. Then the failover must make a wrong suspicion cost time and never data, for example with fencing tokens. We also add a synthetic payment, so that we see what customers see."
 },
 "deeper": {
  "minutes": 10,
  "body": "Lifeguard also changes the suspicion timeout. It starts long and shrinks as more members confirm the suspicion on their own. The suspected member hears about it at once, on the next probe. The HashiCorp post gives the effect of each change.\n\nThe Cassandra failure detector reads only the mean gap: its source code divides the silence by the mean and multiplies by 1 / ln 10. It is more patient on a calm link than the bell curve of the lab."
 },
 "sources": [
  {"title": "Hayashibara, Défago, Yared and Katayama: The phi accrual failure detector (2004)", "url": PHI},
  {"title": "Das, Gupta and Motivala: SWIM (DSN 2002)", "url": SWIM},
  {"title": "HashiCorp: Making gossip more robust with Lifeguard", "url": LIFE},
  {"title": "Huang and colleagues: Gray Failure, the Achilles' heel of cloud-scale systems (HotOS 2017)", "url": GRAY},
  {"title": "RFC 6298: Computing TCP's Retransmission Timer", "url": RFC}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/dist02_stage.py), added by another agent
from dist02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/dist-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
