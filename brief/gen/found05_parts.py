"""The eight parts of lesson found-05: they follow the film (videos/films/found-05), with Alice, the payout job of Fernpay and the same numbers.
The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """When a bigger machine does not make a job faster, look at each core first, and not at the total.

A core is the place in a machine that calculates. A machine with four cores can do four things at the same moment, if the program gives it four things to do.

Alice is a developer at Fernpay. Her job of the night starts at 1:00, and the bank takes its list until 3:00:

| Machine | Price for one hour | The job takes | Ready at |
|---|---|---|---|
| 1 core | 5 cents | 4 hours | 5:00 |
| 4 cores | 20 cents | 3 hours | 4:00 |

These are the cores of a small copy of this job, on a machine with four cores:

| | Core 1 | Core 2 | Core 3 | Core 4 | Together |
|---|---|---|---|---|---|
| seconds 2 to 10 | {ONE} | {TWO} | {THREE} | {FOUR} | {ALL} |

One full core of four is 25% for the machine. An alarm for "too busy" stays silent, and an alarm for "broken" does too. So 25% on four cores, or 6% on sixteen, often means: one worker is at its limit.

On your computer, the program Activity Monitor (Mac) or `top` (Linux, then press the key 1) shows each core.

Next action: run the box. Watch your cores while it works."""

P1 = """Write down two things for each part of a job: how long it takes, and how many workers do it.

A worker does one thing after the other. In code, it is often called a thread. One worker can fill only one core.

The job of Alice is a batch job: it takes all payments of one day together, and no person waits for a single answer. What goes in is one file, and what comes out is one list for the bank. The bank takes this list only together with a report for each shop. A report shows the sum of the shop, with tables and pictures.

| | Part 1: check | Part 2: reports |
|---|---|---|
| how many | 960,000 payments | 4,800 shops |
| one takes | 10 milliseconds | 1 second |
| in one minute | 6,000 | 60 |
| all, with one worker | 160 minutes | 80 minutes |
| workers in the code | 1 | as many as cores |

Why was part 1 written with one worker? A loop over the lines of a file is the simplest program, and with 1,000 payments it took 10 seconds. The reports came later, and somebody gave each shop to the next free worker.

More cores do not change the "1" in the last line. Somebody must change the code.

One more case: a worker that waits. Here the check only calculates, so it fills a core. If a worker waits for an answer over the network, its core is free. Then one core can have many workers, and you do not need a bigger machine at all.

Next action: run the box. Here both parts have one worker. Which part is longer, and by how much?"""

P2 = """Calculate the time for more cores before you rent them. You need two numbers: the minutes of the part with one worker, and the minutes of the rest.

```text
time = one worker + rest / cores
160 + 80 / 4  = 180 minutes
160 + 80 / 16 = 165 minutes
```

The part that only one worker does is the serial part. It is the floor: with any number of cores, this job takes 160 minutes or more. It starts at 1:00, so it is never ready before 3:40.

The bill shows it too, with 5 cents for one core and one hour:

| Cores | Hours | Price of the night | Ready at |
|---|---|---|---|
| 1 | 4 | $0.20 | 5:00 |
| 4 | 3 | $0.60 | 4:00 |
| 16 | 2.75 | $2.20 | 3:45 |

Books write this rule for the speed-up. This is the old time divided by the new time. Here it is 240 / 180 = 1.33. The rule is called Amdahl's law:

```text
speed-up = 1 / (s + (1 - s) / N)
s = serial share, N = workers
```

Here s is 160 / 240, two thirds. With very many workers, the last piece goes away, and 1 / s is left: 1.5. So a job with a serial share of 5% can get 20 times as fast, and one with 50% only two times.

Two things can move the floor: a faster core, and a change of the program. More cores cannot.

Next action: run the box. It calculates five machines in one line. Then put in the numbers of your own job."""

P3 = """Cut the serial part into pieces, if no line needs the answer of the line before it.

| Work | Does line 2 need the answer of line 1? | Cut it? |
|---|---|---|
| check each payment | no | yes |
| add up the sales of a shop | no, if each worker has its own sum | yes |
| write the new balance after each line | yes | not in this simple way |

Three rules make the cut safe:

1. A line belongs to the piece where it begins. A cut at a number of characters often hits the middle of a line. The worker before the cut reads its last line to the end. The worker behind it first looks at the one character before the cut. If this is the end of a line, it skips nothing. If not, it skips the rest of this line.
2. Each worker has its own sums. If two workers read 100, and one writes 120 and the other one 130, then 20 are lost. In our test, two workers added 1 a million times each, to one sum. Between {LOSTMIN} and {LOSTMAX} of 2,000,000 additions were lost, each time another number. With only one core, the same test lost nothing in eight runs. So a small machine can hide this fault. The lesson "Lost updates: row locks, SKIP LOCKED and job queues" builds other cures.
3. One worker adds these sums at the end. This is serial, but small: 4 workers x 4,800 shops = 19,200 additions, under a millisecond.

Another way: one worker only reads, and gives packs of 1,000 lines to the others. Here this is as good, because to read the full file takes less than a second. If the file is so large that the reading itself is slow, cut the file.

Next action: run the box. Find the piece that ends in the middle of a line, and look who reads this line."""

P4 = """Compare three things after the cut: the time, the cores and the result.

The time of the full night, calculated with four full cores:

| | Before | After |
|---|---|---|
| checks | 160 | 160 / 4 = 40 |
| reports | 80 / 4 = 20 | 20 |
| together | 180 minutes | 60 minutes |
| ready at | 4:00 | 2:00 |
| price | 4 x 3 x 5 cents = 60 cents | 4 x 1 x 5 cents = 20 cents |

The old machine cost the same: one core for four hours. A cut does not make the work smaller. It only ends the wait.

The small night, measured with a real file. It is the middle of seven runs, on a cloud computer with four processors:

{TABLE}

Each number is the middle of its own seven, so checks and reports do not always add up to the last column.

Calculated with four workers, checks and reports together take 10.8 seconds before the cut and 3.6 after it. Measured, it is 12.8 and 6.2. So the real cut wins half of the time, and not two thirds.

With the speed of this rented machine, the big night is about 98 minutes: ready near 2:40, for about 33 cents. Measured against the night of three hours, it is 87 minutes (6.2 / 12.8 x 180). It is still in time.

Why? Alone, one worker needs about 11 seconds for the checks on this machine. Four equal programs at the same moment need about 17 seconds each. So the cores slow each other. One possible reason: a rented core is often only half of a real one. Measure on the machine that you will pay for.

You can also make more pieces than workers. A worker that is ready then takes the next free one. It helps when one piece has more work than the others.

The result must be the same, for each shop. A cut that loses a line gives no error, only a wrong sum. Keep a test for your own job: the old way with one worker, and the new way, on the same file.

Next action: run the box, and compare the last column with 1, 2 and 4 workers. It takes about a minute and a half."""

P5 = """Ask of each group of machines: what do they share? They wait at this place.

To take a bigger machine is to scale up. To take more machines is to scale out. Machines that do one job together are a cluster, and each one is a node.

| They share | Each node has | They wait |
|---|---|---|
| the memory (one big machine) | - | at the same sum |
| the disk | cores and memory | for the disk, and for each other at a change |
| nothing | cores, memory and a disk | for messages over the network |

Oracle RAC is a known database with a shared disk. Two nodes must not change the same piece of data at the same time. So they send the same piece of data to each other over the network.

With shared nothing, each shop lives on one node. Then a program must know where, and one very large shop makes its node late. The lesson "Splitting data: key ranges, hashes and tenants" builds this.

If the sums of one shop are on several nodes, they must meet. Each node finishes the sums of some shops. So each node sends sums to each other node:

```text
4 nodes:   4 x 3   = 12 ways
48 nodes:  48 x 47 = 2,256 ways
```

The box simulates a quicker job. It only adds up 1,000,000 payments, with no check. One talk takes 0.5 milliseconds:

| Nodes | Work, ms | Talks of one node, ms | Start, end, sums, ms | All, ms |
|---|---|---|---|---|
| 4 | 250 | 1.5 | about 29 | 280.3 |
| 48 | 20.8 | 23.5 | about 29 | 73.7 |
| 64 | 15.6 | 31.5 | about 29 | 76.2 |

This is a model with fixed times, so 48 is no number for your system. But the form is general: the work gets smaller, and the talk grows. The Universal Scalability Law adds this to Amdahl's law: α is the serial share, and β is the price of each pair. The lab builds it.

Next action: run the box. The second run has talks of 2 milliseconds. Guess first: where does it turn now?"""

P6 = """Plan for a node that stops: what is lost, and who does its work again?

Only the piece of this node must run again. This is a retry, as in the lesson on faults, and it needs two rules:

- **Full pieces only.** A piece counts when it is finished, and it counts one time. In the box, worker 3 stops after 100 of 238 lines. Half sums are the sums of a piece that is not ready. With them, 1,060 lines are counted, and 45 of 48 shops have a wrong sum.
- **One list, with its own number.** The list goes to the bank when all pieces and all reports are ready. If it is sent two times, the bank sees the same number and pays one time.

Who sees that a node stopped? One program gives out the pieces and asks each node again and again: do you still work? If this program stops, nobody gives out work. So it needs a spare too.

And the lines of this piece? If they were only on the disk of the lost node, nobody can read them again. The own disk of a rented machine is often gone when the machine stops: AWS says so for its "instance store".

So many systems keep the data apart from the cores: storage apart from compute. In Amazon Aurora, a database, each piece of data has six copies in three zones, two in each. A zone is one or more buildings with their own power.

| What is lost | Copies left | Write (needs 4) | Read (needs 3) |
|---|---|---|---|
| one zone | 4 | yes | yes |
| one zone and one more copy | 3 | no | yes |
| two zones | 2 | no | no |

Why 4 and 3? The lesson "Leaderless replication: quorums, hinted handoff and read repair" builds this rule.

This is a shared disk again, but the disk itself is a group of machines. The price is the same as before: each read and each write goes over the network. So the node keeps often used data in its memory, as a copy.

Next action: run the box. Read the two lines about half sums, and then the three lines about zones."""

P7 = """Begin with one good worker on one machine, and go up only when a number forces you.

| Your number | Take |
|---|---|
| one worker is ready in time | one worker |
| too slow, and the work can be cut | more workers, and a machine with more cores |
| the data does not fit on one machine, or the largest one is too slow | more machines |
| nobody can wait for a new start | a second machine that is ready |

Fernpay needs the second line. If its machine stops at 1:15, a new one can be ready before 3:00. This works only if the file is also on other machines, and if somebody or a program starts the new machine at once. After a later stop, it can be too late: then a second machine must be ready.

How large is "one machine"? AWS rents one with 1,920 vCPUs and 32 TB of memory. A vCPU is often half of a real core.

A cluster must first win against one good program. In the simulation, one loop on one core adds up 1,000,000 payments in 100.0 milliseconds. A node needs ten times longer for each payment, because each line goes through more programs. So 16 nodes need 99.7 milliseconds: as much as one good loop. The loop of the simulation has its numbers already in memory. The box also reads the file and takes each line apart, so it needs longer.

Three researchers measured this with real systems in 2015. They call it COST: how much hardware does a system need before it is faster than one good program on one core? In one of their tests, 128 cores needed 419 seconds, and one core of a laptop 300.

And look at the work itself. If a check takes 1 millisecond and not 10, part 1 takes 16 minutes with one worker. This is better than the cut into four pieces, which takes 40 minutes.

Next action: run the box. One worker reads and adds 960,000 payments, without the check."""

SERVERLESS = {"title": "Serverless",
 "body": "You give the cloud a function, and no machine. When a request comes, the cloud starts a machine for it, or takes one that is already there. You pay for the time of the requests. With no request, you pay nothing.\n\nThe first request after a pause waits longer, because a machine must start. This is called a cold start.\n\nIt fits work that comes rarely, or in short waves. It changes nothing for a serial part: one function with one loop is still one worker. And there is a limit: on AWS Lambda, a normal function can run for 30 minutes at most."}
MICRO = {"title": "Microservices",
 "body": "One program becomes several small ones, and each team can release its own. Each one has its own data, and the others ask it over the network.\n\nA call inside a program becomes a call over the network. So it can be slow, or fail, as in the lesson on faults.\n\nIt helps when many teams wait for each other at each release. It does not make the work faster. A job with a serial part is as slow in a small program as in a large one."}

ANALOGY = ("Ten friends move house for you. All can pack at the same time, each one in a room, so ten hours become one. But the house has one narrow staircase. To carry the boxes still takes five hours, and nine friends wait. With ten more friends you win half an hour.\n\n"
           "So the friends are the workers, the rooms are the part that can be cut, and the staircase is the serial part.\n\n"
           "The picture stops here. You cannot build a second staircase in one night. In a program, you often can. And friends get tired, but cores do not.")


def sections(figs, tries, refs, fill):
    for k in ("P0", "P3", "P4"): globals()[k] = globals()[k].format(**fill)
    return [
        {"h": "One core is full", "q": "Why does four times the machine save only one hour?", "next": "What is in this job?",
         "steps": [1, 4], "body": P0, "no_figure": "Four numbers for four cores are a table. The film shows the cores as a graph.", "try": tries["cores"], "box": "analogy"},
        {"h": "Two parts, and their workers", "q": "Which part takes how long, and who does it?", "next": "How much can more cores help?",
         "steps": [5, 9], "still": "9.96", "body": P1, "figure": figs["parts"], "try": tries["parts"]},
        {"h": "Calculate the floor", "q": "What is the best time that you can buy?", "next": "Can you make the serial part smaller?",
         "steps": [10, 12], "still": "12.96", "body": P2, "figure": figs["floor"], "try": tries["floor"]},
        {"h": "Cut the serial part", "q": "How do four workers read one file, with no wrong sum?", "next": "What does the night cost now?",
         "steps": [13, 15], "still": "14.96", "body": P3, "figure": figs["cut"], "try": tries["cut"], "box": "mistake"},
        {"h": "One hour, for the same money", "q": "How do you prove that the cut works?", "next": "And when one machine is too small?",
         "steps": [16, 17], "still": "16.96", "body": P4, "figure": figs["night"], "try": tries["table"]},
        {"h": "More machines", "q": "What can machines share, and when are more of them slower?", "next": "What if one of them stops?",
         "steps": [18, 21], "still": "19.96", "body": P5, "figure": figs["share"], "refs": refs["rac"], "try": tries["scale"]},
        {"h": "A machine stops", "q": "Who does its work again, and where is its data?", "next": "Do you need more than one machine?",
         "steps": [22, 23], "still": "23.96", "body": P6, "figure": figs["store"], "aside": SERVERLESS, "refs": refs["store"], "try": tries["stop"]},
        {"h": "One good worker first", "q": "When is one machine enough?", "next": "Fit the curve of a job in the lab",
         "steps": [24, 27], "still": "24.96", "body": P7, "no_figure": "Four cases with their choice are a table, and the map of all parts is in the film.", "aside": MICRO, "refs": refs["cost"], "try": tries["add"], "box": "world"},
    ]
