# Notes: dist-05 "He took the lock of somebody else"

Film: "He took the lock of somebody else", 28 steps. Page: `brief/gen/dist05.py`, 8 parts. Person: Paula, owner of canteens. Developer: Tom.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- Why two servers start the same job: each one has the same timer, so that the job also runs when one is down. Step 3 says it.
- The other servers ask for the lock again each second. So the next one takes over when the holder dies. For this, the job must write "done" before it deletes the lock, and the next one looks at it.
- Server three really gets the lock at second 40. But in the real night it finds "done", so it has no work: this was luck. Only if server one ends with an error, server three begins too. Measured: 3,900 customers get three letters, and 100 get two.
- All customers get two letters, and not only some: server two begins with customer 1. Paula is customer 1500: second 15 and second 45.
- Why 40 seconds: the limit was chosen when the job needed 15. 4,000 customers with 100 in a second are 40.
- The stop is 60 seconds, from second 22. With the helper, the lock ends at second 50. Server one sends 100 letters after the stop, before it looks at the sign of its helper.
- The number is checked in the row of the job ("up to customer 2,300"). This row is written again and again, so a late write can turn it back. The row and the invoices are in one transaction.
- New: a new holder first writes its number into the row, and only then reads how far the job is. In the other order, 100 customers got two letters (`order.log`).
- New: the number does not help a letter. So a key for each letter, and the state "open".
- New: when Redis dies, the count is lost too. Two holders get the same number, and the database lets both write.
- New: a rule and no lock (steps 20 and 21). This is the cure, and the last advice of the film.
- New: a lock in PostgreSQL with its two sides (step 22), the monitor (step 23), the repair of November (step 26).
- The comparison is the meeting room, also in the panel and its cure. The key board of the hotel is gone, because "key" has another meaning here.
- "Make it longer" is now "thirty seconds again", and the watchdog is "the helper".
- The interactive box of the story is not made. The boxes 2 to 7 of the page do the same with real servers.

## For the drawer
- Paula is `cu9-hall`, a letter in both hands. Tom is `tom-office`. He was in net-01 and dist-01 as another person: here he is the developer.
- One word, one thing: "lock" (only the entry in Redis; in step 22 the one of the database), "entry" (in Redis, never "key"), "limit" (the time of the lock), "mark" (the random text), "number" (33 and 34 only), "key" (only the key of a letter or a payment), "helper", "job", "row", "rule", "open", "sent", "done", "stop" (the program stands still), "dies". Not used: pod, worker, token, expire, release, renew.
- Names are always server one, server two, server three. Each one keeps its colour and its place: one on the left, two in the middle, three on the right.
- The picture of the film is the line of time with the lanes lock, server one, server two (and three). Draw it one time as a part. Steps 5, 6, 7, 10, 11, 12, 14 and 16 use it.
- Who has the lock, second by second:
  - Step 5: one 0 to 30 (dead since 22), two from 30.
  - Steps 6 and 7: one 0 to 30, two 30 to 40, then three for a moment. Two works until 70 with no lock.
  - Step 7, the test: one fails at 39, three has the lock 39 to 69. Two works until 70, three until 79.
  - Step 11: another test, where the job of server one ends at second 30. 6f1e 0 to 30, 9c22 from 30, and nobody after the DEL. With the script, 9c22 stays.
  - Step 10: 6f1e 0 to 30, 9c22 30 to 60. One gets 0 at 40.
  - Step 12: 6f1e 0 to 40, new at 10, 20, 30 and 40. In the small second picture: no answer to the message of 20 (at 25), a yes at 26 (`silent.log`).
  - Step 14: one 0 to 50 (last message at 20), two 50 to 90. One stands still from 22 to 82.
  - Step 16: 33 from 0 to 50, 34 from 50 to 67. Two takes the lock at 50, writes 34 into the row, reads "up to 2,300", and begins with customer 2,301. One comes back at 82 and gets UPDATE 0.
- Colours: blue = the explained thing, green = right, red = two at work, a wrong lock or a double letter, grey = a dead or stopped server. UPDATE 0 and a zero of a script are no fault: yellow or ink, never red.
- Step 4: "done" is written before the DEL.
- Step 9 and 28: the door of the room shows the highest code. 33 and 34 in step 9, 41 and 42 in step 28.
- The invoices of Paula: 1500 from server one (this one counts, and she paid it) and 5500 from server two (cancelled). The same in the steps 1 and 26.
- The rule on the screen always has its last line, WHERE state <> 'cancelled' (steps 20 and 26). Without it, the cancelled rows block it.
- Step 19: each of the five has a clock of its own, because one clock can jump.
- Consoles: "the real server one, log" in the steps 2 and 7; "a test, server one" in all others; "a copy of the real database" in step 26.
- Logs: steps 2, 6, 7 `night.log`. Steps 4, 5, 10, 11, 15 `lock.log`. Steps 5, 10, 12, 13, 14, 16 `repairs.log` 1 to 8. Step 17 and 21 `rule.log` 5. Step 12 `silent.log`. Step 16 `order.log` 2. Step 18 `redis.log` 2. Step 20 `rule.log` 2 and 3. Step 22 `database.log`. Step 26 `repair.log`.
- The marks in `repairs.log` are different in each run. The film shows 6f1e and 9c22 as in `lock.log`.
- Step 28 is an example in the form of step 16.
- Typed commands: SET with NX (step 4), SET with PX (step 5), the UPDATE (step 16), the rule (step 20). All others appear.

## Check of the words
The writer read the script one time as a beginner and one time as an engineer, with the logs beside it. Then a fresh reader: 23 findings, all worked through (1 January 2027).

## Measured
On the Mac (Apple M2 Max), Redis 8.10.3, PostgreSQL 18.7 and Python 3.14 in Docker, 1 January 2027. Scripts and logs are in `brief/runs/dist-05/`. `all.sh` runs all of them, and `down.sh` takes all away.

| Fact | Log |
|---|---|
| The night: one 0 to 40, two 30 to 70, `DEL` answers 1, three gets the lock at 40 and finds "done". 8,000 letters | `night.log`, 1 |
| Server one ends with an error: three servers, 3,900 customers with three letters | `night.log`, 2 |
| NX, no limit (-1), a limit, the wrong `DEL`, the script, `DELEX`, the count | `lock.log` |
| No limit and a dead server: the others ask for 150 seconds | `repairs.log`, 1 |
| A limit and a dead server: two begins at second 30 | `repairs.log`, 2 |
| The mark: answer 0, three waits. Still two letters each | `repairs.log`, 3 |
| The helper: messages at 10, 20, 30, 40, one letter each | `repairs.log`, 4 |
| A stop of 60 seconds with the helper: two begins at 50, one sends 100 letters after the stop. 2,400 customers with two letters | `repairs.log`, 5 |
| The same with the number: 33 gets UPDATE 0, one letter each | `repairs.log`, 6 |
| A dead server with the number: the next one goes on | `repairs.log`, 7 |
| The next holder reads first and writes its number later: the customers 2,301 to 2,400 get two letters. Number first: one letter each | `order.log` |
| One message of the helper with no answer: it asks again at second 26, and the job goes on | `silent.log` |
| Redis gives no answer for 40 seconds: the job stops | `repairs.log`, 8 |
| Redis is killed, or its copy takes over: no lock, and the number 33 again | `redis.log` |
| No lock and no rule: 12,000 letters. No lock and the rule: 4,000 | `rule.log`, 1, 2 |
| A crash before the letter, and after it: one letter each in the end | `rule.log`, 5 |
| The lock of PostgreSQL: a dead program, a stop, an ended connection, 7,200 seconds | `database.log` |
| 4,000 pairs: none paid 1,360, one paid 2,500, both paid 140 (example). Repair, two runs, the rule | `repair.log` |
| The helper of Redisson | `demos.log` |
| The boxes of the page, in one console, in zsh, in bash, and in the order 1, 6, 7, 2, 3, 5, 4, 8 | `boxes.log`, `boxes-bash.log`, `boxes-order.log` |
| The lab tests with the solution: 13 of 13. Without it: 13 of 13 fail | `tests.log` |

`night.log` and `repairs.log` ran with the real 30 and 40 seconds, `rule.log`, `repair.log` and the boxes ten times quicker.

Calculated: 4,000 : 100 = 40 s; 20 + 30 = 50; customer 1500 at second 15 and 30 + 15 = 45.

Examples: Fernpay, Paula, 310 dollars, the 15 and 28 seconds of earlier months, ten past two, who paid, step 28.

## From documentation, not measured
| Fact | Source |
|---|---|
| A copy can take over with no lock; Redlock with five; a higher number is asked for; the clock of the computer | [Redis, distributed locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/) |
| Against Redlock: clocks, network, stops, no number that grows | [Martin Kleppmann, 2016](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) |
| For Redlock: clocks with about the same speed, a last look at the time | [Salvatore Sanfilippo, 2016](https://antirez.com/news/101) |
| Redisson: 30 seconds, `RedLock` deprecated, `RFencedLock` | [Redisson](https://redisson.pro/docs/data-and-services/locks-and-synchronizers/) |
| Locks of etcd 3.4.3: two holders, about 18% of the changes lost | [Jepsen, 2020](https://jepsen.io/analyses/etcd-3.4.3), from the older page |

## To run
- Redlock with five Redis programs.
- A real failover with Sentinel. The test makes the copy the leader by hand.
- A computer that loses its power while it has a lock in PostgreSQL.
- A pool in transaction mode with an advisory lock.
- The voice of the film and of the diagram.

## Added to the lab
`labs/env/night.yml` and `labs/env/night/`: three servers, Redis with a copy, and a database that also plays the print company. It uses `labs/env/pay/pg.py`.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| server, log, job with a timer | known from found-02 and dist-01, one sentence | 2, 3 | 1 |
| Redis, entry with a name and a value (key) | known from cache-06, one sentence | 4 | 2 |
| lock in Redis with NX | known from cache-06, built up again | 4 | 2 |
| limit in the same command (lease) | new | 5, 6 | 2 |
| mark in the lock (lock token) | new | 10 | 3 |
| look and delete in one script | known from cache-08, built up in short | 11 | 3 |
| helper (watchdog) | new | 12, 13 | 4 |
| no yes means stop | new | 13 | 4 |
| stop of the full program | the full topic is dist-04, built up in short | 14 | 5 |
| number for each holder (fencing token) | the full topic is dist-04, built up in short | 15, 16 | 5 |
| transaction | known from txn-01, half a sentence | 16 | 5 |
| UPDATE 0 is no error | known from txn-02 | 16 | 5 |
| key for a piece of work | known from dist-01, one sentence | 17, 21 | 6 |
| copy that takes over | known from repl-01, one sentence | 18 | 6 |
| five in place of one (Redlock) | new | 19 | 6 |
| double work or double money | new | 20 | 7 |
| unique rule | known from sql-09, one sentence | 20 | 7 |
| save as open, then send | known from dist-01, built up in short | 21 | 7 |
| lock in PostgreSQL that ends with the connection | new | 22 | 7 |
| monitor for a job that did not run | new | 23 | 8 |
