"""The seven parts of lesson found-03: one part for each chapter of the film (videos/films/found-03), with Max, the two servers of Fernpay, 800 payments in a second
and the same seconds. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Count the answers that help somebody, and not only the work of the servers. On this Friday, both servers worked all the time, and no guest saw the word "paid".

Max is a developer at Fernpay, an app to pay with the phone. These are the numbers that we use in all parts:

| Thing | Number |
|---|---|
| new payments on a Friday evening | 800 in a second |
| one server can do | 500 in a second |
| two servers can do | 1,000 in a second |
| a phone waits for its answer | 2 seconds |
| a phone asks again | up to 3 times |
| the queue has room for | 50,000 requests |

A request is one message from a phone, and a queue is the row of requests that wait for a server. We call an answer good if its phone still waits for it. A late answer comes when the phone gave up.

And this is the evening:

| Time | What happens |
|---|---|
| 21:00 | server 2 gets a new version, and is gone for 30 seconds |
| 21:20 | Max empties the queue, and starts both servers again. It helps for three seconds |
| 23:00 | Max lets only one of four new payments in. The others get a clear no. Four minutes later, the app works |

No part was broken after 21:01. The phones themselves kept the app on the ground, because each one asked again.

The box plays three minutes of this evening. It is a simulation: a small program that counts requests in place of real phones and servers. In its clock, the fault begins at second 10 and ends at second 40.

All logs of this lesson are in the folder `brief/runs/found-03` of the course. The lesson "What a data system is: the record and its copies" explains the terminal and the folder `labs`.

Next action: open a terminal in the folder `labs`, run the box, and look for the last second with a good answer."""

P1 = """A fault is one broken part. A failure is a broken promise of the full app. Plan so that the first does not become the second.

The promise of Fernpay: you press pay, and you see "paid" within two seconds. Now the same fault at two hours of the week, server 2 stops:

| | Come in | Server 1 can do | The guest sees | It is a |
|---|---|---|---|---|
| Monday, 10:00 | 400 | 500 | paid | fault |
| Friday, 21:00 | 800 | 500 | no answer | failure |

A second part for the same work is called redundancy. How much does it help? Say that each server is down on 1 day in 100:

```text
server 1 down: 10,000 / 100 = 100
both down:        100 / 100 =   1
```

So 1 in 100 becomes 1 in 10,000. This is true under two conditions.

- One server alone can do all the work. On Friday, it cannot. With three servers of 500, two are left, and 1,000 is enough for 800.
- They stop for different reasons. Both servers of Fernpay read the password of the bank from one drive. If this drive is down on 1 day in 1,000, this makes 10 more days in our 10,000. Both servers stop then.

A part that alone can stop everything is a single point of failure. Look for these:

| Part | Why it is easy to miss |
|---|---|
| a drive, a database, a list that all servers use | it stands behind the servers, and not beside them |
| the program before the servers | Fernpay runs two of it |
| a bug or a wrong setting | each server gets the same one, so more servers do not help |
| one person who alone knows a password | nobody draws a person into the map |

For a bug, the cure is time: bring a new version to one server first, look at it, and then go on with the others.

Next action: run the box. Before you read the output, guess how many of one million days have both servers down."""

ASIDE = {"title": "How often does a disk break?",
 "body": "\"Disks are reliable\" gives you no plan. A number does: the share of all disks that break in one year. Its name is annualized failure rate. A company with 344,196 disks reported 1.36% for 2025.\n\nWith 10,000 disks: 10,000 x 1.36 / 100 = 136 broken disks in a year. 365 / 136 = 2.7, so one breaks each two or three days. Then a broken disk is a normal job, and not an alarm in the night.\n\nWith 12 disks in one server, the chance to lose at least one in a year is 15%. The second half of the box calculates this."}

P2 = """Give each wait a timeout. Send the same request again after it, and let the retry have the same payment number.

When a request gets lost, the phone sees nothing. An answer that is only slow looks the same. So the phone needs a limit for its wait, the timeout. Fernpay takes two seconds.

How long must a timeout be? Look at the response times of your own server. Nearly all answers of a good day must come before it, so it is longer than p99.

After the timeout, the phone knows little:

| What happened | The phone sees | Is the money gone? |
|---|---|---|
| the request got lost | nothing | no |
| the request still waits in the queue | nothing | not yet |
| the answer got lost | nothing | yes |

So "no answer" never means "not paid". A retry is a request that is sent again. It is good for the first line, and dangerous for the last one, if the server takes the money again. The number of the payment makes it safe:

1. The phone makes the number one time, before the first request.
2. Each retry carries the same number.
3. Both servers use one list of paid numbers. A server saves the number and the payment in one step. Both need this list, as they need the drive, so the list needs a spare too.
4. If the number is in the list, the server moves no money. It only answers "paid" again.

The lesson "Partial failure: networks that lose, delay and duplicate" builds this, with all cases.

And if the last retry gets no answer? Then say it. The phone shows "We do not know it yet, please look again in a minute", and not "not paid". A program that hides the last error is worse: nobody repairs it. A study of five data systems looked at their worst failures. In 92% of them, the program had seen an error and then did the wrong thing with it.

The box shows such a program. It is a job that runs at night, and it sends the money of the day to five shops. The line to the bank breaks for one of them.

Next action: run the box, and find the two versions that say OK when one shop gets no money."""

P3 = """Count the requests, and not the payments. If each payment brings four requests, a fault of some seconds can become a failure with no end.

This is how the queue grows after server 2 stops:

```text
in:  800 in a second
out: 500 in a second
after 4 s: 4 x 300 = 1,200 wait
wait: 1,200 / 500 = 2.4 s
```

The phone waits only two seconds. So a request that comes in now gets its answer too late. About two seconds later, the first phones send retries. Some seconds later, these requests come in each second:

| Who | Requests |
|---|---|
| new payments | 800 |
| phones from 2 seconds ago | 800 |
| phones from 4 seconds ago | 800 |
| phones from 6 seconds ago | 800 |
| together | 3,200 |

Here, a retry costs the server as much work as a new payment, also if the payment is already made. In real life, the look into the list can be cheaper. Measured: at a tenth of a payment, the storm stays. At a twentieth, it ends by itself at second 163.

When server 2 comes back, both do 1,000 in a second. But the queue is full with 50,000, so a request waits 50 seconds. A request that finds the queue full gets lost, and its phone waits for nothing. The servers answer phones that gave up long ago. The number of good answers in a second is called goodput, and it is zero.

This state is a retry storm. The general name is metastable failure: a push brings a system into a bad state, and it stays there when the push is over. A study of 22 such failures in real companies found that retries kept more than half of them alive.

It costs more than time. In ten simulated minutes, 427,243 of 480,000 payments were made when the phone did not wait any more. These guests paid in cash, and then their money went too.

What helps in the middle of a storm?

| You do | Result in the simulation |
|---|---|
| wait, two hours | 0 good answers |
| empty the queue, and start both servers again | good for 3 seconds, then 0 |
| let in 200 of 800 payments for 5 minutes | the queue gets empty, and then all 800 are good |

The other 600 phones get a clear no at once: please try again in some minutes. They send no retry.

The edge is easy: 1,000 / 4 = 250. Below 250 new payments in a second, the servers win. So let in fewer, and wait until the queue is empty. Only then open again, best in small steps. If you open too early, the storm comes back: after two minutes with 200, it did.

Next action: run the box. It plays the last two rows."""

P4 = """Limit the retries for all phones together. A pause before each retry is good too, but it does not end this storm.

The pause first. The phone waits 1 second, then 2, then 4. Each pause is two times as long, and this is exponential backoff. A random part, the jitter, moves each phone a little, so that they do not all come in the same moment.

| Case | Retries at once | With a pause |
|---|---|---|
| the line is cut for 1 second, and each request gets a "no" at once | 776 payments not paid | all paid |
| our evening | never good again | never good again |

Why does it not help in our evening? Each payment still brings four requests, only later. And each second, 800 new phones come. If always the same few phones ask, a longer pause does make fewer requests in a second.

Now the budget. A phone cannot know how many others ask. The program before the servers sees all requests, and each request says "new" or "retry". This front program is often a load balancer. It keeps a jar:

1. Each new payment puts 0.1 of a coin into the jar. The jar holds ten coins at most.
2. Each retry takes one coin.
3. With less than one coin, the front program says "no, do not ask again" at once.

After this no, the phone shows: we do not know it yet. An older request of this payment can still wait in the queue.

```text
800 x 0.1 = 80 retries at most
800 + 80  = 880 requests
1,000 - 880 = 120 old ones less
```

The last line is for each second. After the fault, about 11,000 requests wait. An answer is good again when fewer than 2,000 wait: (11,000 - 2,000) / 120 = 75 seconds. Measured: the fault ends at second 40, and all is good from second 117.

Why ten percent, and not more? With 25 percent, 800 + 200 = 1,000, and nothing is left for the old ones. In the simulation, it never got good again.

Two front programs need no common jar. Each one sees 400 payments and lets in 40 retries, and this makes 80.

If a server calls another server, the budget is even easier: the one that calls has the jar. In a book of Google, each client sends retries only while they are under 10% of its requests. In the load balancer Envoy, a retry budget is 20% of the open requests if you set no number.

Next action: run the box, and compare the column `requests`."""

P5 = """Write the time on each request, and let the server throw away what nobody waits for. Then the servers work only for phones that are still there.

With the budget, the storm ends. But for 77 seconds after the fault, the servers still answer phones that gave up. So:

1. The front program writes the time of arrival on each request.
2. A server takes a request, and looks at this time first.
3. Older than two seconds: it throws the request away. It moves no money, and takes the next one.
4. If not, it looks for the payment number in the list, and then it works.

The result of all rules, on the same evening:

| Rule | Good answers in the fault | Good again from second |
|---|---|---|
| three retries at once | 0 | never |
| three retries, with a pause | 0 | never |
| no retry | 0 | 77 |
| budget of 10% | 0 | 117 |
| three retries, old ones thrown away | 500 in a second | 40 |
| budget, and old ones thrown away | 500 in a second | 40 |

In ten minutes, the budget alone still made 81,207 payments too late. With both cures, it was 0.

The column in the middle is for the steady state. In the first seconds of the fault, all rules give 500.

Throwing away is enough here, because a look is free in this simulation. In real life, a server must receive and read a request before it can throw it away.

What if a look costs half of the work of a payment? Then 3,200 looks are the work of 1,600 payments, and both servers can do 1,000. In the simulation, the storm stays. With the budget too, all is good from second 40. So take both.

Three details for your own code:

- The limit in the server must be a little shorter than the timeout of the phone, because the answer needs time on its way.
- Let one computer write the time and compare short distances only. The clock of a phone can be wrong by minutes.
- Look again before the next long step. If the phone is gone, do not begin the step.

In the fault, 300 of 800 payments in each second still get no answer in time. No rule for retries can change this. Only more servers can.

Next action: run the box. Look at the seconds 20 and 40."""

P6 = """After a failure, ask why it was possible. Then write down one repair for each answer, with a name and a date.

"Who stopped the server?" has a quick answer: a colleague, with a new version. It repairs nothing. Next time, a disk breaks or a program stops, and the same storm comes.

| Max asks | Answer | Repair | Who, until when |
|---|---|---|---|
| Why was one server too few? | 500 is less than 800 | a third server | the colleague, next month |
| Why did it grow? | retries had no limit | budget, and old requests thrown away | Max, until Friday |
| Why two hours? | no graph showed the requests | one graph: requests beside good answers | the team, until Friday |
| Who lost money? | payments made too late | find them, and pay back | the help desk, on Monday |

This is a blameless review. It is no kindness only: if people fear blame, they hide what they did, and then the team cannot find the cause. "Be more careful" is no repair, because it changes no program.

A real example. On 28 February 2017, an engineer of Amazon S3 typed one wrong input, and a tool removed too many servers. S3 keeps files for many websites, and it did not work in one region for about four hours. Amazon changed the tool: it now removes servers more slowly, and it stops before too few are left.

When is no retry right?

| Case | Why |
|---|---|
| the answer is a clear no, for example: not enough money | the next answer is the same |
| a request with no number of its own | it can run two times |
| the program behind you already sends retries | 3 requests x 3 requests = 9 |

One small script that calls one server needs no budget. Two or three retries with a pause are enough.

In the lab, the same storm has shorter times: a timeout of 200 ms, a fault of 5 seconds, and 400 in place of 500. There, a request and its retries are called attempts.

Next action: do the box. Then search for the word `retry` in your own code."""

ANALOGY = ("A radio station has one phone line, and the first caller wins a bicycle. A thousand listeners call at the same moment. All but one hear the busy sign, and press redial at once. The bicycle goes after one minute. The radio does not say it, so all still press redial. Now a woman wants to report an accident, and she cannot get through.\n\n"
           "So the line is the servers, the listeners are the phones of the guests, and redial is a retry. The bicycle is the fault: it only starts the storm.\n\n"
           "The picture stops here. A busy line says no at once, and has no more work with you. A server takes each request into its queue, and works on it also when nobody waits any more.")


def sections(figs, tries, refs):
    return [
        {"h": "Both servers work, and nobody sees \"paid\"", "q": "How can two healthy servers help nobody?", "next": "Is one broken server bad?",
         "steps": [1, 4], "body": P0, "figure": figs["busy"], "try": tries["evening"], "box": "analogy"},
        {"h": "A fault or a failure", "q": "When does one broken part stop the app?", "next": "What does one phone do?",
         "steps": [5, 8], "still": "6.96", "body": P1, "aside": ASIDE, "figure": figs["fault"], "refs": refs["disk"], "try": tries["spare"]},
        {"h": "A timeout, and one retry", "q": "What does a phone do when no answer comes?", "next": "And if all phones do this?",
         "steps": [9, 10], "still": "10.96", "body": P2, "figure": figs["retry"], "refs": refs["errors"], "try": tries["errors"]},
        {"h": "The storm", "q": "Why does the failure go on after the fault?", "next": "How do you limit the retries?",
         "steps": [11, 16], "still": "15.96", "body": P3, "figure": figs["late"], "refs": refs["storm"], "try": tries["storm"]},
        {"h": "A budget for retries", "q": "Who can count the retries of all phones?", "next": "What about the old requests?",
         "steps": [17, 19], "still": "18.96", "body": P4, "figure": figs["budget"], "refs": refs["budget"], "try": tries["budget"], "box": "mistake"},
        {"h": "Throw old requests away", "q": "How do the servers stop working for nobody?", "next": "What does the team learn?",
         "steps": [20, 22], "still": "20.96", "body": P5, "figure": figs["rules"], "refs": refs["old"], "try": tries["old"]},
        {"h": "Why was it possible?", "q": "What do you change after such an evening?", "next": "Build it in the lab",
         "steps": [23, 27], "still": "24.96", "body": P6, "figure": figs["why"], "refs": refs["review"], "try": tries["review"], "box": "world"},
    ]
