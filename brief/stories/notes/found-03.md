# Notes: found-03 "When help keeps it down"

Film: "When help keeps it down", 27 steps. Page: `brief/gen/found03.py`, 7 parts. Developer: Max. The guest of the restaurant has no name.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The hour: Friday, 21:00 to 23:00, and not two in the night. A payment app has 800 payments in a second when the restaurants are full.
- The fault: server 2 of two gets a new version and is gone for 30 seconds. One server alone can do 500, and 800 come in. So the same fault is harmless on Monday (400) and a failure on Friday.
- The timeout is 2 seconds, and not 200 ms: a phone over a mobile network. So the four groups of a second are easy to count: now, 2, 4 and 6 seconds ago.
- Why two hours: the same phones do not go on for two hours. Each one gives up after 8 seconds. But each second brings 800 new guests with four requests each. Measured: zero good answers after two simulated hours.
- How it ends: to empty the queue and start both servers again helps for three seconds (measured, 2,909 good answers). Then Max lets in one of four new payments, the others get a clear no and send no retry, and the queue is empty after about four minutes (measured).
- The storm needs one rule: a retry costs the server as much work as a new payment, also if the payment is already made. The film says it in step 12. Measured: at a tenth of this work the storm stays, at a twentieth it ends at second 163, and with a free look at second 77.
- "Nobody can pay" became "no phone shows the word paid": the servers still make most of the payments, far too late (427,243 of 480,000 in ten minutes). So the review also gives money back.
- The budget alone is slow: good again from second 117, 77 seconds after the fault, because 11,000 old requests wait. No retry at all is quicker (second 77). Only with "throw old requests away" all is good when the fault ends.
- "Throw away" alone is enough in the demo, because a look is free there. If a look costs half of a payment, the storm stays, and with the budget it ends. So both.
- The budget lives in the front program, which all requests go through. In real life this is a load balancer or a gateway. A phone alone cannot count for the group.
- A pause before a retry: the number of requests stays (3,194 in second 100). What it is good for is measured too: the line is cut for one second, 776 payments not paid or all paid.
- The radio quiz: one caller gets through and wins, and the line stays busy when the prize is gone. "Nobody gets through" was not true for a phone line. Where it stops: a busy line says no at once and has no more work.
- "A budget is one redial in ten calls" is out of the comparison. It does not work for one person, and this is the point of step 18.
- "Annualized failure rate" is a small text on the page (decision of the owner). "A bug on all servers" is one sentence in step 8 and a row on the page.
- Out of the lesson: three outages of 2025, gray failure (dist-02 has it), chaos engineering, the chances with 2 and 3 copies (still in the lab and its demo).
- The interactive box of the story is not made.

## For the drawer
- In the lesson diagram, the front program stands only in the parts 5 and 6, and no line goes from the guest to it: the line would run under the queue.
- Max is `max-office`. It is night in the steps 1, 2, 16 and 27. Step 23 is Monday, by day.
- One stage from step 5 to 22: phones on the left, front program (a gate), queue, server 1 above server 2, and the graph of good answers under them.
- One word, one thing: "payment" (one thing that a guest pays), "request" (each message of a phone, also a retry), "retry" (only a request that is sent again), "answer", "good answer" (the phone still waits), "late", "fault" (one part), "failure" (the app), "gives up" (the phone stops its wait), "throw away" (the server, an old request), "jar" and "coin" (the budget), "second" (only time; servers are "server one" and "server two"). Not used in the voice: try, error, load, attempt, drop, token.
- "down" is used only for servers and the drive in the steps 7 and 8, and in the title.
- Two clocks: the evening (21:00, 21:20, 23:00) and the seconds of the test (0 to 199, the fault from 10 to 40). Never both in one picture, except the stamp 21:00:12 in step 20.
- Consoles say "a simulation on his laptop". The tables are shortened: say so in the title of the console.
- The guest of step 2, 14 and 27 is the same person. In step 14: 23 dollars, payment 7001.
- The state at the end of each step:

| Steps | Requests in a second | Waiting | Good answers in a second | Servers |
|---|---|---|---|---|
| 1, 2 (evening after 21:01) | 3,200 | 50,000 (not told yet) | 0 | both work, 100% busy |
| 5 | 800 | 0 | 800 | both, 1,000 together |
| 6 Monday | 400 | 0 | 400 | server 1 only |
| 6 Friday | 800 | grows | falls | server 1 only |
| 11, second 13 | 800 | 1,200 | 500, but the newest request will be late | server 1 only |
| 12, 13, second 20 | 3,200 | 12,093 | 0 | server 1 only |
| 13, 14, second 40 to 199 | 3,200 | 50,000 | 0 | both |
| 16, second 130, 131, 132, 133 | 3,200, 3,198, 1,020, 3,199 | 2,203, 4,401, 4,421, 6,620 | 1,000, 1,000, 909, 0 | both, after a new start |
| 16, one of four | 800 | 200 less each second | 0, then 200, then 800 when all come again | both |
| 17 pause, second 100 | 3,194 | 50,000 | 0 | both |
| 19 budget, second 39, 60, 100, 120 | 880, 880, 880, 800 | 10,982, 8,462, 3,662, 930 | 0, 0, 0, 1,000 | one, then both |
| 20 both cures, second 20 | 880 | 1,761 | 500 | server 1 only |
| 20 both cures, second 40, 60 | 800, 800 | 1,560, 0 | 1,000, 800 | both |
| 27 | 800, 880, 800 | as in step 20 | 800, 500, 1,000 for some seconds, 800 | server 2 only, then both |

- In step 27, server 1 is the one that stops. The third server of step 24 is not there yet ("next month").

- Typed commands: RetryStormDemo with `retry` (step 13) and `budget` (step 19). All others appear.

## Measured
On the Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027. Scripts and logs are in `brief/runs/found-03/`. All are simulations, and no real app.

| Fact | Log |
|---|---|
| The evening with each rule (retry, none, pause, budget, skip, both, restart, quarter), three times each, always the same | `demos.log`, RetryStormDemo |
| Two hours: 0 good answers. 250 payments as the edge (240 ends, 260 does not) | `demos.log`, NightDemo 1 and 4 |
| A fault of 5 seconds heals with and without a pause, one of 6 seconds never | `demos.log`, NightDemo 5 |
| The price of a look at an old request | `demos.log`, NightDemo 6 |
| Budget of 5 to 50 percent: from 25 percent on, never good again | `demos.log`, NightDemo 7 |
| Monday with 400, and a third server: all answers good in the fault | `demos.log`, NightDemo 8 |
| 15,000 of 24,000 good answers in the fault with "throw away", 2,669 without | `demos.log`, NightDemo 9 |
| The line cut for one second: 776 not paid, or none with a pause | `demos.log`, NightDemo 10 |
| The price of a repeat of a payment that is already made, 0 to 1 | `demos.log`, NightDemo 12 |
| The full evening in one run: 0 good answers from 21:01 to 23:00, except 2,909 after the new start; all good after 23:05 | `demos.log`, NightDemo 13 |
| Payments made too late in ten minutes | `demos.log`, NightDemo 11 |
| Two servers and one drive, one million days: 94 and 1,075 | `demos.log`, TwoServersDemo |
| The boxes of the page, two times in one console, in zsh and bash; each box alone in a new terminal, and in a wrong folder | `boxes.log`, `boxes-bash.log`, `guards.log` |
| The lab tests with the solution: 14 of 14. Without it: 10 of 14 fail | `tests.log` |

Calculated: 800 x 4 = 3,200; 1,200 / 500 = 2.4; 50,000 / 1,000 = 50; 1,000 / 4 = 250; 50,000 / 200 = 250 seconds; 800 / 10 = 80; (11,000 - 2,000) / 120 = 75; 3,200 / 2 = 1,600; 1 in 10,000; 136 disks.

Examples: all persons, Fernpay, the evening and its numbers.

## From documentation, not measured
| Fact | Source |
|---|---|
| 1.36% of 344,196 disks in 2025 | [Backblaze](https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/), read on 1 January 2027 |
| Retries under 10% of the requests of a client | [SRE book, Handling Overload](https://sre.google/sre-book/handling-overload/), read on 1 January 2027 |
| No work after the limit of the client; let in much less to end a storm; 64 requests from one click | [SRE book, Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/), read on 1 January 2027 |
| Envoy: a retry budget is 20% if you set no number | [Envoy](https://www.envoyproxy.io/docs/envoy/latest/api-v3/config/cluster/v3/circuit_breaker.proto), read on 1 January 2027 |
| Amazon S3, 28 February 2017 | [AWS](https://aws.amazon.com/message/41926/), read on 1 January 2027 |
| 22 metastable failures, retries in more than half; 92% of the worst failures with a wrong reaction to an error | the two papers of OSDI 2022 and 2014, taken from the old page, not read again |

## To run
- The same storm with two real programs and a real network.
- Traffic that goes up and down by chance. The simulation has 800 in each second.
- The budget with two front programs (calculated only).
- The voice of the film and of the diagram.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| server, request, answer | found-02, one sentence each | 5 | 1 |
| queue | found-02, one sentence | 5, 11 | 1, 4 |
| key (payment number) | found-01, one sentence | 10 | 3 |
| response time, p99 | found-02, page only | none | 3 |
| on call | new, one sentence | 2 | none |
| front program (load balancer) | new, one sentence; the full topic is net-12 | 5, 18 | 5 |
| fault and failure | new | 6 | 2 |
| redundancy | new | 7 | 2 |
| single point of failure | new | 8 | 2 |
| annualized failure rate | new, page only | none | 2 |
| timeout | new | 9 | 3 |
| retry | new | 10 | 3 |
| good answer, goodput | new | 13, 14 | 1, 4 |
| retry storm (metastable failure) | new | 15 | 4 |
| let in fewer payments | new | 16 | 4 |
| exponential backoff and jitter | new | 17 | 5 |
| retry budget | new | 18, 19 | 5 |
| throw old requests away | new | 20, 21 | 6 |
| blameless review | new | 23, 24 | 7 |

## Check
2027-01-01, on the Mac: all slides again with the real word times. The record is closed.
