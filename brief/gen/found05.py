"""Lesson found-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found05.py

The running example: the nightly payout job (the settlement batch of the lab) that adds up 1,000,000 card payments
for 5,000 merchants, on one thread or on a simulated shared-nothing cluster in virtual time
(labs/sim/src/main/kotlin/sfz/found/l05/Settlement.kt). Each number in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs and the sources are listed in brief/retrofit/found-05.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def fun(path, name):
    """One top-level Kotlin function of a lab file, with its KDoc, read from disk."""
    src = read(path)
    m = re.search(rf"(/\*\*(?:(?!\*/).)*\*/\n)?fun {name}\b.*?\n}}\n", src, re.S)
    return m.group(0)


SCALING_DEMO = f"{lab}/demo/kotlin/sfz/found/l05/demo/ScalingDemo.kt"
QUORUM_DEMO = f"{lab}/demo/kotlin/sfz/found/l05/demo/QuorumDemo.kt"
SETTLEMENT = f"{lab}/main/kotlin/sfz/found/l05/Settlement.kt"
SCALING_SOLUTION = f"{lab}/solution/kotlin/sfz/found/l05/Scaling.kt"
AURORA = "https://web.stanford.edu/class/cs245/readings/aurora.pdf"
COST_PAPER = "https://www.usenix.org/system/files/conference/hotos15/hotos15-paper-mcsherry.pdf"

# ------------------------------------------------------------------ part 1
S0 = """Measure the job at a few worker counts before you add more. On the test Mac, the simulated payout job got faster up to 48 workers, and then it got slower.

The job adds up one day of card payments for each merchant: 1,000,000 payments for 5,000 merchants. The lab calls it the settlement batch. A worker is one thread, or one machine, that does a share of the job.

The first idea is a bigger machine with more cores. Engineers call that scaling up. All workers share the memory of the one machine, so they can share one table of totals behind a lock. AWS sells one machine with 1,920 vCPUs and 32 TB of memory.

More cores do not give the same factor of speed. Some work runs on one worker only. In the lab, the coordinator starts the job in 20 ms and saves the result in 5 ms. Nothing else runs in those 25 ms.

Amdahl's law gives the limit. If a share σ of the work is serial, N workers give a speed-up of at most 1 / (σ + (1 − σ) / N). With σ = 2.5%, 40 workers give about 20 times, and no number of workers gives more than 40 times.

Amdahl's law has a second gap. Workers must also agree with each other. In the payout job, each worker sends partial totals to each other worker. That swap is the shuffle, and its cost grows with the pairs of workers, N(N − 1). Four workers make 12 pairs, and 40 workers make 1,560.

The Universal Scalability Law (USL) adds that cost:

```text
C(N) = N / (1 + α(N − 1) + βN(N − 1))
```

C(N) is the work of N workers against one worker. The term α is contention: the wait for a thing that only one worker can use at a time. The term β is coherency: the cost of each pair of workers that keeps in step. With β above 0, the curve peaks at √((1 − α) / β) workers and then falls.

The lab fits the USL to its runs: α 0.0294, β 0.000472, a peak at 45 workers. The best run was 48 workers.

Next action: run the demo of the box, and write your guess for 128 workers first."""

SPEED = [("1 worker", 1.0, "1.0", "stone"), ("8 workers", 6.5, "6.5", "stone"), ("16 workers", 10.3, "10.3", "stone"),
         ("48 workers", 13.9, "13.9", "mint"), ("64 workers", 13.5, "13.5", "stone"), ("128 workers", 10.3, "10.3", "stone")]
L0 = ("Bar chart of the speed-up of the simulated payout job over one worker: 1 worker 1.0, 8 workers 6.5, 16 workers "
      "10.3, 48 workers 13.9, the best, 64 workers 13.5, 128 workers 10.3.")
FIG0 = figure(
    "The payout job is fastest at 48 workers, and 128 workers are slower than 64",
    "The speed-up of the simulated job over one worker, for six worker counts.",
    bars(SPEED, 15, L0, 3), bars(SPEED, 15, L0, 3, wide=False),
    "Runs of `ScalingDemo` on the test Mac, in virtual time: three runs gave the same numbers. The USL fit puts the peak at 45 workers.")

# ------------------------------------------------------------------ part 2
S1 = """Choose what the machines share: the memory, the disk or nothing. The thing that they share is the place where they wait.

When one machine is not enough, you add machines. Engineers call that scaling out. A group of machines that work as one system is a cluster, and each machine is a node.

- Shared memory is the one big machine of the part above. The workers keep in step cheaply. If the machine breaks, the job stops.
- Shared disk gives each node its own processors and memory, and all nodes use one storage system.
- Shared nothing gives each node its own processors, memory and disk. The nodes work together only with messages over the network.

Oracle RAC is the best-known shared-disk database. Its docs say that all data files and redo log files must be on shared disks, so that each instance can use them. Two instances must not change one block at the same time. So a global cache service tracks each block. Cache Fusion sends a block from the memory of one instance to another over a private network. A busy block that moves between nodes is the β of shared disk.

In shared nothing, the data is split into partitions, and each partition belongs to one node. The lab's payout job works this way. Each worker adds up its own slice of the payments. Then the shuffle sends each partial total to the worker that owns that merchant.

Shared nothing has two prices. Some code must know where each piece of data lives. And each exchange between nodes is a network message, which can be lost, late or sent twice. A node that loses a message cannot tell if the other side acted on it. The track "Faults, time and truth" opens that problem.

Real systems mix the three. Each node of a shared-nothing cluster is a shared-memory computer inside.

Next action: open `Settlement.kt`, and find the line where each worker pays for each other worker."""


def nodes(shared_disk):
    def draw(s, x, y):
        for i, cx in enumerate((x + 56, x + 160, x + 264)):
            s.card(cx - 46, y + 8, 92, 46, f"node {i + 1}", "mint", sub="CPU, RAM" if shared_disk else "own disk")
        if shared_disk:
            s.card(x + 60, y + 100, 200, 46, "shared storage", "acc", sub="all data files")
            for a, b in ((x + 56, x + 110), (x + 160, x + 160), (x + 264, x + 210)):
                s.line(a, y + 58, b, y + 95, "ln", True)
        else:
            s.card(x + 60, y + 100, 200, 46, "network", "stone", sub="messages only")
            for a, b in ((x + 56, x + 110), (x + 160, x + 160), (x + 264, x + 210)):
                s.line(a, y + 58, b, y + 95, "ln", True)
    return draw


L1 = ("Two versions of a cluster of three nodes. In shared disk, each node has CPU and RAM, and each node reads and writes "
      "one shared storage system with all data files. In shared nothing, each node has its own disk, and the nodes only "
      "send messages over the network.")
V1 = [("Shared disk", nodes(True)), ("Shared nothing", nodes(False))]
FIG1 = figure(
    "In shared disk, each node writes to one storage; in shared nothing, nodes only send messages",
    "The same three nodes in two designs. An arrow is a read, a write or a message.",
    compare(L1, 150, *V1), compare(L1, 150, *V1, wide=False),
    "Shared disk as the Oracle RAC docs describe it. Shared nothing as the lab's `runOnCluster` runs it.")

# ------------------------------------------------------------------ part 3 (the video "storage-compute" sits here)
S2 = """Keep the durable copy on storage machines, apart from the database computer. Then a lost computer loses only a cache.

Why not the disk of the rented computer? AWS calls that disk an instance store. Its docs say that the data does not persist when the instance stops, hibernates or terminates. A network disk such as Amazon EBS survives, but each read and each write becomes a network call.

A database writes each change twice. First it appends a record to its write-ahead log. This course pictures that log as the database's notebook on disk. Later it writes the changed pages of its tables. Add a mirror in a second availability zone, and each transaction sends many writes over the network.

The Aurora paper (SIGMOD 2017) measured it. Both systems ran a SysBench write-only test for 30 minutes on an r3.8xlarge instance:

- Mirrored MySQL: 780,000 transactions, 7.4 I/Os each.
- Aurora: 27,378,000 transactions, 0.95 I/Os each. That is 35 times the transactions.

The paper says it in one heading: the log is the database. The instance sends only the notebook lines, the redo log records, to a fleet of storage machines. The storage machines build the pages from those records. So pages do not cross the network on a write.

Aurora cuts the data into 10 GB segments. Each segment has 6 copies, 2 in each of 3 availability zones. A write counts when 4 copies have it, and a read needs 3. These numbers are quorums: how many copies must answer before an operation counts.

The paper names the result. Aurora can lose a full zone and still write, and it can lose a zone plus one more node and still read. The quorum demo of the box checks each case. The paper also says that a 10 GB segment can be repaired in 10 seconds on a 10 Gbps link.

So ask this of each system: where is the durable copy, and what is only a cache? In Aurora, the six copies are durable, and the memory of the instance is a cache.

Next action: run the quorum demo, and count the cases where three lost copies still allow a write."""


def stores(aurora):
    def draw(s, x, y):
        s.card(x + 70, y + 8, 180, 46, "database instance", "sky", sub="Aurora" if aurora else "MySQL")
        if aurora:
            s.line(x + 160, y + 58, x + 160, y + 72, "ln")
            s.text(x + 160, y + 88, "log records only", "cap")
            s.line(x + 160, y + 94, x + 160, y + 105, "ln", True)
            s.card(x + 10, y + 110, 300, 46, "storage fleet", "acc", sub="6 copies in 3 zones")
            s.text(x + 160, y + 182, "0.95 I/Os a transaction", "cap mute")
        else:
            s.line(x + 130, y + 58, x + 80, y + 105, "ln", True)
            s.line(x + 190, y + 58, x + 240, y + 105, "ln", True)
            s.text(x + 160, y + 92, "log and pages", "cap")
            s.card(x + 10, y + 110, 140, 46, "EBS volume", "lilac", sub="zone 1")
            s.card(x + 170, y + 110, 140, 46, "EBS mirror", "lilac", sub="zone 2")
            s.text(x + 160, y + 182, "7.4 I/Os a transaction", "cap mute")
    return draw


L2 = ("Two versions of one database. Mirrored MySQL sends log records and pages to an EBS volume in zone 1 and a mirror "
      "in zone 2: 7.4 I/Os a transaction. Aurora sends only log records to a storage fleet with 6 copies in 3 zones: "
      "0.95 I/Os a transaction.")
V2 = [("Mirrored MySQL", stores(False)), ("Aurora", stores(True))]
FIG2 = figure(
    "Aurora sends only log records, and the storage machines build the pages",
    "What crosses the network on a write, in the two systems of the Aurora test.",
    compare(L2, 192, *V2), compare(L2, 192, *V2, wide=False),
    "Table 1 of the Aurora paper (SIGMOD 2017): a 30-minute SysBench write-only test. Not measured on the test Mac.")

# ------------------------------------------------------------------ part 4
S3 = """Use serverless for light work that comes in bursts, and keep steady, heavy work on machines that you rent by the hour.

Serverless is also called functions as a service. You give a cloud provider a function: code that handles one request. You never choose a machine. The provider starts copies of the function when requests arrive, and it bills for the time that they run. With no requests, the bill is zero.

The price comes as limits and as a wait. The first request to a new copy waits while the provider starts it. That wait is a cold start. AWS Lambda calls the start the INIT phase.

Two facts from AWS, not measured on the test Mac:

- AWS bills the INIT phase for each kind of function since August 2025. Before that, the INIT phase of ZIP functions with managed runtimes was free.
- In an analysis of production Lambda workloads, cold starts occurred in under 1% of invocations.

Steady work can cost more on serverless. The Prime Video team moved one monitoring service from AWS Step Functions and Lambda into one program. The team wrote that the move cut the infrastructure cost by over 90%. Their reasons were a charge for each state transition and many calls to S3 for video frames. That is one service, so it does not prove a rule for all services.

The payout job runs one time each night, for minutes, on a known amount of data. That is steady work. A webhook from a card company that comes 20 times an hour is bursty work.

Next action: read the three jobs of the box, and mark each one steady or bursty."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: request 1 goes from the caller to the provider. No copy of the function is free, so "
        "the provider starts one, a cold start, and the copy answers. Request 2 goes to the same copy, which answers at once.",
        [("Caller", "sky"), (("Provider", "Provider"), "stone"), (("Function copy", "Copy"), "mint")],
        [("call", 0, 1, "request 1"), ("call", 1, 2, ("start a copy", "start")),
         ("note", 2, "cold start", "acc", ("INIT phase, billed", "INIT, billed")),
         ("reply", 2, 0, "answer 1"), ("call", 0, 1, "request 2"), ("call", 1, 2, ("same copy", "same")),
         ("reply", 2, 0, "answer 2")], wide=wide)


FIG3 = figure(
    "The first request to a new copy waits for its start; the next request does not",
    "Two requests to one serverless function, from the top to the bottom.",
    fig3(True), fig3(False),
    "The INIT phase and its billing as the AWS Compute Blog describes them. Not measured on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """Split one application into services when many teams must release without waiting for each other. Do not split it to make it fast.

A microservice is a small program that owns one job, one API and one database. One team runs it. The API is the list of requests that the service accepts. A service can release a new version at any time, if its API stays the same.

Why one database for each service? If two services read the same tables, the layout of those tables is part of the API of both. A change of one column then needs a release of both services at the same time.

The split moves work from the code to the operations:

1. A test of one service needs the services that it calls.
2. Each service needs its own releases, its own monitoring and a person on call.
3. A change of an API can break its callers, and the break shows late.
4. One transaction cannot cover the databases of two services.

Point 4 is the problem of the lesson on atomic commit across machines. A payment that debits a wallet in one service and credits a café in another service can stop between the two steps. The track "Transactions" opens two-phase commit and the saga for that case.

For a payments company with twelve teams, the split lets each team move alone. For three teams, it adds many programs to run and gives little back. Speed comes from independence, and partitions of one database also give independence.

Next action: count the teams that change your largest service, and write the number."""


def owners(split):
    def draw(s, x, y):
        s.card(x + 10, y + 8, 120, 46, "payments", "sky", sub="service")
        s.card(x + 190, y + 8, 120, 46, "payouts", "sky", sub="service")
        if split:
            s.card(x + 135, y + 14, 50, 34, "API", "acc")
            s.line(x + 132, y + 31, x + 136, y + 31, "ln")
            s.card(x + 10, y + 100, 120, 46, "payments DB", "lilac")
            s.card(x + 190, y + 100, 120, 46, "payouts DB", "lilac")
            s.line(x + 70, y + 58, x + 70, y + 95, "ln", True)
            s.line(x + 250, y + 58, x + 250, y + 95, "ln", True)
        else:
            s.card(x + 80, y + 100, 160, 46, "one database", "lilac", sub="shared tables")
            s.line(x + 70, y + 58, x + 120, y + 95, "ln", True)
            s.line(x + 250, y + 58, x + 200, y + 95, "ln", True)
    return draw


L4 = ("Two versions of two services, payments and payouts. In the first, both services read and write one database with "
      "shared tables. In the second, each service has its own database, and payments reaches payout data only through "
      "the API of payouts.")
V4 = [("One shared database", owners(False)), ("One database each", owners(True))]
FIG4 = figure(
    "Each service owns its database, and other services reach its data only through its API",
    "Two services in two designs. An arrow is a read or a write.",
    compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
    "With shared tables, the table layout is part of the API of both services.")

# ------------------------------------------------------------------ part 6
S5 = """Time one good program on one thread before you build a cluster. A cluster is worth its cost only when it beats that time.

A speed-up curve compares a system with itself. It does not say if you need the system. McSherry, Isard and Murray (HotOS 2015) gave a measure that does: COST, the Configuration that Outperforms a Single Thread. It is the hardware that a system needs before it beats one good single-threaded program.

They ran graph problems on one thread of a 2014 laptop, on the Twitter graph: 41,652,230 nodes and 1,468,365,182 edges. Not measured on the test Mac:

- Connected components: Spark took 1,784 s and GraphX took 251 s, each on 128 cores. Union-find on one thread took 15 s.
- PageRank, 20 rounds: GraphX took 419 s on 128 cores, and one thread took 300 s from an SSD.

Why so slow? A framework pays for each record and for each round of coordination. It also pushes you to methods that split well, and those can do much more work.

On the test Mac, the plain loop added up the 1,000,000 payments in 100.0 ms on one thread. The cluster pays 1,000 ns for each payment in place of 100 ns, plus the startup and the shuffle. It needs 16 workers to beat the loop, at 99.7 ms. Its best is 73.7 ms at 48 workers. With a shuffle of 2 ms for each pair, no cluster size wins. All of these are virtual times, the same on each computer.

There are good reasons to spread out: data that does not fit one machine, the loss of a zone, users on many continents. Each reason pays the α, the β and the lost messages of this lesson.

Next action: run the demo with a startup of 200 ms, and read its COST line."""

COST_ROWS = [("one thread", 100.0, "100.0 ms", "sky"), ("8 workers", 157.9, "157.9 ms", "stone"),
             ("16 workers", 99.7, "99.7 ms", "mint"), ("48 workers", 73.7, "73.7 ms", "stone"),
             ("128 workers", 99.4, "99.4 ms", "stone")]
L5 = ("Bar chart of the time of the payout job: one thread 100.0 ms, 8 workers 157.9 ms, 16 workers 99.7 ms, the first "
      "cluster size that beats one thread, 48 workers 73.7 ms, 128 workers 99.4 ms.")
FIG5 = figure(
    "The cluster needs 16 workers to beat one plain loop",
    "The time of the payout job in virtual milliseconds. The dashed mark is the time of one thread.",
    bars(COST_ROWS, 160, L5, 2, ref=(100.0, "one thread: 100.0 ms")),
    bars(COST_ROWS, 160, L5, 2, wide=False, ref=(100.0, "one thread: 100.0 ms")),
    "`ScalingDemo` on the test Mac, default costs. The COST line of the demo says 16 workers.")

EXPECT0 = """Default costs, three runs, the same output each time (trimmed):

```text
one thread, plain loop: 100.0 ms

workers   time (ms)   payments/s   speed-up
      1      1025.0      975,610        1.0
      8       157.9    6,334,125        6.5
     48        73.7   13,563,276       13.9
     64        76.2   13,122,843       13.5
    128        99.4   10,058,440       10.3

USL fit: alpha 0.0294  beta 0.000472  peak at 45 workers
measured best: 48 workers, 73.7 ms
```

With `0 20`, the fit prints `beta -0.000015`, zero within the error of the fit, and 128 workers reach a speed-up of 28.5. With `2 20`, β is 0.001936 and the peak moves to 22 workers. The clock is virtual, so your numbers are the same."""

EXPECT2 = """```text
lost  cases  writes ok  reads ok
   0      1          1         1
   1      6          6         6
   2     15         15        15
   3     20          0        20
   4     15          0         0

zone a fails                 alive 4  writes yes  reads yes
zone a fails, then c2 dies   alive 3  writes no   reads yes
zones a and b fail           alive 2  writes no   reads no

every read quorum overlaps every write quorum: true   (4 + 3 > 6 is true)
every two write quorums overlap:               true   (4 + 4 > 6 is true)
```

The rows for 5 and 6 lost copies are all zeros. With `WRITE_QUORUM = 3`, the row for 3 lost copies prints `20 20`, and the two checks print `false`. Two writes can each get 3 different copies, so two writes that disagree can both succeed."""

EXPECT5 = """```text
USL fit: alpha 0.1744  beta 0.000402  peak at 45 workers
measured best: 48 workers, 253.7 ms
COST: unbounded, no number of workers beats one thread
```

The startup is serial, so α goes from 0.0294 to 0.1744. Each run takes at least 200 ms, and one thread takes 100.0 ms. With the default costs, the last line is `COST: 16 workers to beat one thread (99.7 ms)`."""

L = {
 "id": "found-05",
 "format": 2,
 "title": "Growing past one machine: shared-nothing, shared-disk and the cloud",
 "minutes": 65,
 "goal": "By the end, you can measure where more workers stop helping a job, and say what the machines of a cluster share. You can also find the durable copy of a cloud database, and check if a job needs more than one machine.",
 "before": [
  {"id": "found-04", "idea": "Load parameters such as rates and counts per key describe the work, and they do not say how many machines it needs."},
  {"id": "found-03", "idea": "Copies in different places, with a fast repair, make data loss rare, but one fault can take all machines of a zone."}
 ],
 "warmup": {
  "q": "The payout job takes 1,025 ms on one worker. For 25 ms of it, the coordinator works alone. The other 1,000 ms splits evenly over any number of workers. How long does the job take on 1,000 workers?",
  "options": ["About 1 ms", "About 26 ms", "About 512 ms", "Longer than on one worker"],
  "answer": 1,
  "why": "The 1,000 ms that splits becomes 1 ms. The 25 ms of the coordinator does not shrink, so the total is 26 ms, about 39 times faster. No number of workers beats 1,025 / 25 = 41 times. That limit is Amdahl's law. The job gets slower with more workers only when the workers must also keep in step, and this question has no such cost."
 },
 "sections": [
  {"h": "A bigger machine, and the part of the job that does not split", "body": S0, "figure": FIG0,
   "refs": [{"title": "AWS News Blog: Amazon EC2 High Memory U7inh instance on HPE Server", "url": "https://aws.amazon.com/blogs/aws/new-amazon-ec2-high-memory-u7inh-instance-on-hpe-server-for-large-in-memory-databases/", "kind": "read"}],
   "try": {"title": "Find the peak, then remove the shuffle", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before the table prints, guess: is 128 workers faster than 64?",
              "Run it again with `-Pargs='0 20'` at the end. That makes the shuffle free. Read β.",
              "Run it with `-Pargs='2 20'`, a shuffle four times as slow for each pair. Read the peak."],
    "code": kt(SCALING_DEMO, "sfz.found.l05.demo.ScalingDemoKt"),
    "expect": EXPECT0}},
  {"h": "More machines: share the memory, the disk or nothing", "body": S1, "figure": FIG1,
   "refs": [{"title": "Oracle Database 19c: Introduction to Oracle RAC", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/19/racad/introduction-to-oracle-rac.html", "kind": "docs"}],
   "try": {"title": "Find the cost of each pair of workers", "minutes": 3,
    "steps": ["Open `Settlement.kt`, and find the shuffle in `runOnCluster`.",
              "Write the connection time of the slowest worker for 48 and for 128 workers. Each pair costs 0.5 ms.",
              "Compare the growth with the time of the full run in the table of the box above."],
    "expect": "Each worker pays `(workers - 1) * perPeerMs`: 47 × 0.5 = 23.5 ms at 48 workers, and 127 × 0.5 = 63.5 ms at 128 workers. The connections alone grow by 40 ms. The full run went from 73.7 ms to 99.4 ms, because the map phase also gets shorter. In a shared-nothing cluster, the pairs talk over the network, so this cost is the β of the fit."}},
  {"h": "The cloud brings back the shared disk: storage apart from compute", "body": S2, "figure": FIG2,
   "refs": [{"title": "Verbitski et al.: Amazon Aurora (SIGMOD 2017)", "url": AURORA, "kind": "read"},
            {"title": "AWS: Data persistence for Amazon EC2 instance store volumes", "url": "https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-store-lifetime.html", "kind": "docs"}],
   "try": {"title": "Check Aurora's quorums by trying each case", "minutes": 4,
    "steps": ["Run the demo from the `labs` folder with the command of the box.",
              "Before it prints, guess: of 20 ways to lose three copies, how many still allow a write?",
              "Change `WRITE_QUORUM` to 3, and run the demo again.",
              "Read the two overlap checks, and change `WRITE_QUORUM` back to 4."],
    "code": kt(QUORUM_DEMO, "sfz.found.l05.demo.QuorumDemoKt"),
    "expect": EXPECT2}},
  {"h": "Renting by the request: serverless and the cold start", "body": S3, "figure": FIG3,
   "refs": [{"title": "AWS Compute Blog: AWS Lambda standardizes billing for INIT Phase", "url": "https://aws.amazon.com/blogs/compute/aws-lambda-standardizes-billing-for-init-phase/", "kind": "read"},
            {"title": "DevClass: the Prime Video monitoring service case study", "url": "https://devclass.com/2023/05/05/reduce-costs-by-90-by-moving-from-microservices-to-monolith-amazon-internal-case-study-raises-eyebrows/", "kind": "read"}],
   "try": {"title": "Mark three jobs steady or bursty", "minutes": 3,
    "steps": ["Job 1: the nightly payout job, 1,000,000 payments, each night.",
              "Job 2: a webhook from a card company, about 20 calls an hour, at random times.",
              "Job 3: a fraud score for each payment, all day. For each job, choose serverless or a rented machine."],
    "expect": "Job 1 is steady and heavy: a rented machine, or one container that starts each night. Job 2 is light and bursty: serverless fits, and a cold start on some calls does not hurt a webhook. Job 3 is steady and on the path of each payment: a rented machine. A cold start adds time to a payment, and a person waits for it."}},
  {"h": "Splitting the program: microservices and the teams that own them", "body": S4, "figure": FIG4},
  {"h": "When one machine is enough: the COST of a cluster", "body": S5, "figure": FIG5,
   "refs": [{"title": "McSherry, Isard and Murray: Scalability! But at what COST? (HotOS 2015)", "url": COST_PAPER, "kind": "read"}],
   "try": {"title": "Find the COST, then break it", "minutes": 3,
    "steps": ["Read the last line of the default run of the first box: the COST of the cluster.",
              "Guess the COST with a startup of 200 ms in place of 20 ms.",
              "Run the demo of the first box with `-Pargs='0.5 200'` at the end, and read the last three lines."],
    "expect": EXPECT5}}
 ],
 "analogy": "Anna and Ben, two cashiers, share one paper tally and one pen in one shop. That is one machine with shared memory, and the wait for the pen is α. Open three more shops, each with its own tally, and at closing each shop phones each other shop to swap the totals of its merchants. The calls grow with each pair of shops: that is β. The picture breaks at a lost call. A cashier hears the dead line, but a node that loses a message cannot tell if the other side acted on it.",
 "in_your_world": "You meet this when a slow batch job gets more threads, a bigger pod or more Spark executors. Run `sysctl -n hw.ncpu` on a Mac or `nproc` on Linux to see the workers of one machine: the test Mac printed 12. A cloud database can keep storage apart from compute. Then ask where the durable copy is, and how many copies must answer a write.",
 "mistake": "The usual mistake is to add workers without a measured curve. The job gets slower, because the workers wait on one shared thing. That thing is a lock on a busy row, one database, or a shuffle between each pair of workers. Measure the work at four or five worker counts, fit the USL, and read α and β. A large α means a serial step to shrink. A large β means a thing that each worker keeps in step, so stop sharing it.",
 "compare": {
  "title": "One thread against a cluster, for the same nightly payout job",
  "a": {"label": "One thread", "lang": "kotlin", "title": "runOnOneThread: 1,000,000 payments in 100.0 ms",
        "src": fun(SETTLEMENT, "runOnOneThread")},
  "b": {"label": "Simulated cluster", "lang": "text", "title": "runOnCluster: each phase is as slow as its slowest worker",
        "src": "startup        20 ms              serial (alpha)\nmap            1,000 ns x payments / N\nshuffle        0.5 ms x (N - 1)   each pair connects (beta)\n               + 500 ns per partial sum sent or received\ncommit         5 ms               serial (alpha)\n\nN = 16: 99.7 ms   N = 48: 73.7 ms   N = 128: 99.4 ms"},
  "note": "Both compute the same totals, and the demo checks that. The loop has no startup, no shuffle and no framework cost for each payment, so the cluster needs 16 workers to catch up. The startup and the commit are the serial share, α. The shuffle, paid for each pair of workers, is the β that makes 128 workers slower than 48."
 },
 "worked": {
  "title": "Fit the USL to four measurements by hand",
  "steps": [
   {"say": "Take four rows of the demo: the payments per second for each number of workers N. Divide each by the one-worker number to get C.", "lang": "text",
    "code": "N    payments/s     C = X(N) / X(1)\n1       975,610      1.000\n8     6,334,125      6.492\n32   13,090,547     13.418\n64   13,122,843     13.451"},
   {"say": "Turn the curve into a straight line. For each N above 1, compute x = N − 1 and z = (N / C − 1) / (N − 1). If the USL holds, z = (α + β) + βx.", "lang": "text",
    "code": "N = 8    x = 7    z = (8 / 6.492 - 1) / 7     = 0.03317\nN = 32   x = 31   z = (32 / 13.418 - 1) / 31  = 0.04467\nN = 64   x = 63   z = (64 / 13.451 - 1) / 63  = 0.05965"},
   {"say": "Fit the line by least squares. The slope is β. The intercept, at x = 0, is α + β.", "lang": "text",
    "code": "slope     = 0.000473      -> beta  = 0.000473\nintercept = 0.02992       -> alpha = 0.02992 - 0.000473 = 0.02945"},
   {"say": "Predict the peak, and check the fit at a worker count that you did not use. The fit gives 13.57 million payments a second at 48 workers, and the demo measured 13.56 million.", "lang": "kotlin",
    "code": "peak = sqrt((1 - alpha) / beta) = sqrt(0.97055 / 0.000473) ≈ 45 workers\n\nfun usl(n: Int, alpha: Double, beta: Double) =\n    n / (1.0 + alpha * (n - 1) + beta * n * (n - 1.0))\n975_610 * usl(48, 0.02945, 0.000473)    // ≈ 13.57 million/s"}
  ]
 },
 "lab": {
  "title": "Fit the scaling curve, then find the COST",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l05/Scaling.kt", f"{lab}/main/kotlin/sfz/found/l05/Settlement.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 7 tests failed with `NotImplementedError`.",
   "Read `Settlement.kt`. It is finished: the payout job on one thread and on a simulated shared-nothing cluster.",
   "In `Scaling.kt`, write `amdahl`, `usl` and `uslPeak`. The KDoc of each function gives its formula.",
   "Write `fitUsl`. Its KDoc gives the points of the straight line and the least-squares fit.",
   "Write `cost`, and run the tests until all 7 pass."
  ],
  "hints": [
   "Least squares: slope = Σ(x − x̄)(z − z̄) / Σ(x − x̄)², and intercept = z̄ − slope × x̄. Then β = slope and α = intercept − slope.",
   "`uslPeak` returns `Double.POSITIVE_INFINITY` when β is 0 or less. With no coherency cost, the curve does not turn down.",
   "`cost` is `(1..maxWorkers).firstOrNull { clusterSeconds(it) < singleThreadSeconds }`. The same time does not count as a win."
  ],
  "done_when": "All 7 tests in `ScalingTest` pass."
 },
 "drill": {
  "title": "Fit the USL from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `fitUsl(measured: Map<Int, Double>): UslFit`. It takes the work per second for each number of workers, N = 1 included, and returns α, β and the one-worker number. Write the straight line that you fit before you write the code. Then compare with the answer.",
  "answer": {"lang": "kotlin", "title": "Scaling.kt (reference answer)", "src": fun(SCALING_SOLUTION, "fitUsl"), "file": SCALING_SOLUTION}
 },
 "recap": [
  "A bigger machine shares its memory, and Amdahl's law caps its speed-up at one over the serial share.",
  "The USL adds the cost of each pair of workers, so the work peaks and then falls: at 48 workers in the lab.",
  "Shared disk puts one storage system behind all nodes, and shared nothing gives each node its own disk and only messages.",
  "Aurora keeps the durable copy as 6 copies in 3 zones and sends only log records, so the instance holds only a cache.",
  "Serverless bills by the request and adds a cold start, and it suits bursty work better than steady work.",
  "Microservices let teams release alone, and a cluster must beat one good thread before it is worth its cost."
 ],
 "quiz": [
  {"q": "Measurements of a job fit the USL with α = 0.02 and β = 0.0002. At about how many workers does the work per second peak?",
   "options": ["Around 4,900 workers", "Around 50 workers", "Around 70 workers", "It does not peak; it climbs toward 50 times"],
   "answer": 2,
   "why": "The peak is at √((1 − α) / β) = √(0.98 / 0.0002) = √4,900 = 70 workers. 4,900 forgets the square root. A curve that does not peak is Amdahl's law, the USL with β = 0. Any β above 0 turns the curve down in the end."},
  {"q": "Oracle RAC runs one database on three machines with shared data files. Two machines keep changing the block with the balance of a busy shop. Where does that cost show?",
   "options": ["Nowhere: each machine keeps its own copy of the block on its own disk",
               "In messages between the machines, which move the block from one buffer cache to another",
               "In the network between the card readers and the database",
               "In the redo log, which each machine writes to its own disk"],
   "answer": 1,
   "why": "RAC is shared disk. The global cache service tracks each block, and Cache Fusion sends the block over the private network from the instance that changed it. A busy block that moves between machines is the coherency cost, β. \"Each machine keeps its own copy\" describes shared nothing."},
  {"q": "Aurora keeps 6 copies of each 10 GB segment, 2 in each of 3 zones. A write needs 4 copies and a read needs 3. Zone b goes down, and then one copy in zone c fails. What still works?",
   "options": ["Reads and writes, because three copies are still healthy", "Neither, and the last writes are lost",
               "Writes, but not reads", "Reads, but not writes, until a copy is repaired"],
   "answer": 3,
   "why": "Three healthy copies are enough for a read (3) and not for a write (4). The quorum demo printed `alive 3  writes no   reads yes` for this case. No saved write is lost: each write reached 4 copies, and any 3 copies include one of them, because 3 + 4 > 6."},
  {"q": "A framework scales perfectly from 16 to 512 cores, and it finishes a job in 10 s on 512 cores. One good thread does the job in 60 s. What is the COST of the framework for this job?",
   "options": ["86 cores", "512 cores", "6 cores", "1 core, because it scales perfectly"],
   "answer": 0,
   "why": "Perfect scaling gives 10 s × 512 / N = 5,120 / N seconds. That beats 60 s when N is above 85.3. So the COST is 86 cores. 512 is only the largest size measured. 60 / 10 = 6 compares the times and forgets the hardware."},
  {"q": "Why does Aurora put 2 copies in each of 3 zones, and not 3 copies in each of 2 zones?",
   "options": ["Three zones cost less than two zones",
               "A zone fails as a unit; with 2, 2 and 2, a lost zone leaves 4 copies, enough to write",
               "Disks in different zones fail at different rates",
               "A read must come from three different zones"],
   "answer": 1,
   "why": "One fault can take all machines of a zone. With 3 and 3, a lost zone leaves 3 copies, one short of the write quorum. With 2, 2 and 2, a lost zone leaves 4, so writes continue, and a zone plus one more copy still leaves 3 for reads.",
   "from": "found-03"}
 ],
 "terms": [
  {"term": "Scaling up and scaling out", "plain": "More work with a bigger machine, or with more machines."},
  {"term": "Amdahl's law", "plain": "The speed-up of N workers is at most 1 / (σ + (1 − σ) / N), where σ is the serial share."},
  {"term": "Universal Scalability Law", "plain": "A formula for the work of N workers that charges for waiting (α) and for keeping in step (β)."},
  {"term": "Shared-disk design", "plain": "Nodes with their own processors and memory that read and write one storage system."},
  {"term": "Shared-nothing design", "plain": "Nodes with their own processors, memory and disks that work together only with messages."},
  {"term": "Quorum", "plain": "How many copies must answer before a read or a write counts."},
  {"term": "Cold start", "plain": "The wait while a serverless provider starts a new copy of a function."},
  {"term": "COST", "plain": "The hardware that a system needs before it beats one good single-threaded program."}
 ],
 "explain_back": {
  "prompt": "A friend wants to move the nightly payout job from one big computer to 64 computers \"so that it scales\". Explain what you measure first, and why more computers can make the job slower.",
  "answer": "First I time one good thread on the same data, because the cluster must beat that time: that is its COST. Then I measure the cluster at a few sizes and fit the USL. α is the serial part, such as the startup, and it caps the speed-up. β is the cost of each pair of computers that keeps in step, such as a shuffle, so past √((1 − α) / β) computers each new computer makes the job slower."
 },
 "deeper": {
  "minutes": 5,
  "body": "Kafka has an accepted proposal, KIP-1150, for diskless topics. The data of such a topic goes to object storage, and the disks of the brokers keep metadata and a cache. The KIP names the reason: AWS charges $0.02 per GiB for traffic between availability zones, and a normal Kafka topic copies each byte between zones.\n\nThe COST paper also reads published numbers for other systems. By its reading, GraphLab needed 512 cores to beat one thread at PageRank, and GraphX never did.\n\nThe Aurora paper explains why it wants small segments. A 10 GB segment repairs in 10 seconds on a 10 Gbps link, so the window for a second failure is short. The quorum demo prints 8 s for the same arithmetic, before network and disk overheads."
 },
 "sources": [
  {"title": "Verbitski et al.: Amazon Aurora: Design Considerations for High Throughput Cloud-Native Relational Databases (SIGMOD 2017)", "url": AURORA},
  {"title": "McSherry, Isard and Murray: Scalability! But at what COST? (HotOS 2015)", "url": COST_PAPER},
  {"title": "Oracle Database 19c: Introduction to Oracle RAC", "url": "https://docs.oracle.com/en/database/oracle/oracle-database/19/racad/introduction-to-oracle-rac.html"},
  {"title": "AWS Compute Blog: AWS Lambda standardizes billing for INIT Phase", "url": "https://aws.amazon.com/blogs/compute/aws-lambda-standardizes-billing-for-init-phase/"},
  {"title": "KIP-1150: Diskless Topics", "url": "https://cwiki.apache.org/confluence/display/KAFKA/KIP-1150:+Diskless+Topics"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found05_stage.py)
from found05_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/found-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
