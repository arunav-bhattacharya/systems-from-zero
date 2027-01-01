# Notes: dist-01 "Did he pay or not?"

Film: "Did he pay or not?", 28 steps. Page: `brief/gen/dist01.py`, 8 parts. Person: Frank. Developer: Olivia.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The money is gone in four of the six cases, and not in three. When the phone gives up, it is gone in two of six. Six seconds later, in four. So a look into the table ("is it paid?") can say no, and be wrong later. This changes the cure: send the same request with the same key, and do not only ask.
- The reason for the fault: the app makes a new request for each tap, and nothing says that it is the same payment. Libraries that make a key for each call do not help a new tap. The film says it in steps 3 and 18, the page names the libraries.
- The money of Frank is in an account at Fernpay. So key, payment and money fit into one transaction of one database. A card of another bank needs more, and this has its own steps (22 and 23).
- The story had 656, 344 and 162 (20 of 100 lost). Now 10 of 100 get lost: 1,000 - 100 = 900, and 900 : 10 = 90. So 190 have no answer, and 90 of them are paid. Measured: 177 and 82. With a new try and no key, 75 pay two times, and with the key 0.
- The limit: the story had 2 of 100 and 1 of 1,000. Measured now: the server stops for four seconds, and about 200 good answers come later than half a second, and 55 to 61 later than three seconds.
- The cut in one direction is real (iptables in the network card of the server). The connection was open before. The phone gets no receipt, and the money is taken. A new connection does not open at all, because TCP needs both directions.
- New: one error is sure (connection refused). New: two requests at the same moment, the same key with another amount, a crash in the middle of the transaction.
- New: the job cancels an old payment. The bank writes the key as cancelled, so a late request is refused.
- New: step 21, Frank wants to pay cash. The app cancels first, in the server of Fernpay, and waits for the answer. Measured in both orders.
- New: step 12, a sure error speaks of one try only. An earlier try can still be on its way.
- New: step 25, the payments of the past, with a pair that is not a fault (two coffees).
- The comparison (steps 10 and 11) has 8% of the words.
- The interactive box of the story is not made. Box 2 of the page does the same in a real network.
- The old analogy (the coffee counter), the pictures of the old page and the old diagram are gone. The studies of Alquraan and of Bailis are in "deeper" now.

## For the drawer
- Frank is `cu10-airport`, in the hall, with his suitcase. His face is calm in both pictures, so let the screen show the trouble. Olivia is `olivia-office`.
- One word, one thing: "request" (phone to server), "answer" (server to phone), "receipt" (only TCP), "tap" (the finger), "try" (one request that goes out), "lost", "late", "limit" (for the wait), "case" (one of the six), "key", "payment" (a row), "open" (the mark in the table), "unknown" (the result), "job", "message" (only in steps 10 and 11, and two times a text to a person). "Goes off" is not used in the voice: case 3 "loses its power".
- Colours: blue = the request and the key, green = the answer and paid one time, red = lost, or paid two times, grey = a stopped or dark computer.
- The picture of the film is the line phone, network, server, table, always in this order from left to right. Draw it one time as a part, with the account of Frank beside the table. Steps 4 to 8, 13 to 15, 17 to 20 and 22 to 24 use it.
- Each case of steps 6, 7 and 8 begins with an empty table and 200 dollars.
- Each console has its name in the head: "the real server, log" (steps 2 and 28), "test on a laptop, ..." (all tests), "a copy of the real database" (step 25).
- Real day of Frank: 14:02:11 payment 8005, 14:02:31 payment 8006, account 200, 160, 120. The same numbers are in step 25. The tests on the laptop begin with payment 8001 each time.
- Step 28 is another day: key c05e, payment 9120. These two lines are an example in the form of the log of step 20.
- Step 5 to 9: `cases.log`. Step 12: `film.log`, 8. Step 13: `film.log`, 7. Step 14: `cut.log`. Step 15: `limit.log`, run 1. Step 16: `count.log`, the first block. Step 17: `film.log`, 1. Step 18: `film.log`, 9 (each run has another key; the film shows 7f3a). Step 19: `film.log`, 4. Step 20: `cases.log`, the two blocks at the end, and `film.log`, 2 and 3. Step 22: `bank.log`, 1. Step 23: `bank.log`, 2 to 4. Step 25: `repair.log`.
- Step 19: after the crash in the middle, the real number of the next payment is 8034, because PostgreSQL leaves out numbers after a crash. Show only the counts and the balance.
- Step 23: the clock of ten minutes is the story. In the test, the job cancels at once.
- Step 21: `cancel.log`, 1 and 2 (the cash), and `film.log`, 9 (the app). The gate opens only at the answer “cancelled”.
- Step 23, last sentence: `bank.log`, 5, key a4f7.
- No button to pay stands beside an unknown payment, in the steps 21 and 28. “Ask again” comes only after the tries.
- Step 22 uses the key 7f3a again. It is the payment of another person with a card, so show no portrait of Frank there.
- Typed commands: step 5 the `curl`, step 19 the `INSERT`, step 25 the search. All others appear.
- "Idempotency key" is spoken one time, in step 18. UUID, curl, ACK and names with an underscore are never spoken.

## Check of the words
The writer read the script as a beginner and as an engineer. Then a fresh reader: 30 points, all repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 and Python 3.14 in Docker, 1 January 2027. Scripts and logs are in `brief/runs/dist-01/`. `all.sh` runs all of them, and `down.sh` takes all away. After `count.log`, `limit.log` and `cut.log`, the server got the answer to cancel and the rule for the bill. These three logs were not made again.

| Fact | Log |
|---|---|
| The phone shows the same line (28) in all six cases, after 2,003 to 2,011 ms | `cases.log` |
| Paid after 2 s: 0, 0, 0, 0, 1, 1. Six seconds later: 0, 1, 0, 1, 1, 1 | `cases.log` |
| A new try with no key: 1, 2, 1, 2, 2, 2 payments. With the key: 1 each time | `cases.log` |
| One request that arrives two times: 2 payments, and with a key 1 | `film.log`, 1 |
| Two requests at the same time: 1.0 s and 0.7 s, the same answer, one payment | `film.log`, 2 |
| The same key with 45 dollars: refused | `film.log`, 3 |
| The database stops in the middle: 0 payments, 200 dollars, and the new try pays one time | `film.log`, 4 |
| A refusal stays with its key | `film.log`, 5 |
| 93 bytes with a receipt, not read by the program. Nothing is paid | `film.log`, 6, 7 |
| The app is closed and opened again: the same key, one payment | `film.log`, 9 |
| The way back is cut: 93 bytes without a receipt, no answer, and paid. A new connection does not open | `cut.log` |
| A stop of 4 s with 50 payments in a second: 191 to 196 answers later than 0.5 s, 55 to 61 later than 3 s | `limit.log` |
| 1,000 payments: 177 with no answer, 82 of them paid. 75 two times with no key, 0 with it | `count.log` |
| The other bank: open, the job, cancel, a late request, two jobs at the same time with 20 payments | `bank.log` |
| Cancel first, then a late request: `cancelled`, 200 dollars stay. Request first, then cancel: `paid`. During the work: `paid`. Also with the other bank | `cancel.log`, 1 to 7 |
| Too little money: `UPDATE 0`, and the row becomes `refused` | `cancel.log`, 8 |
| One bill from 20 phones with 20 keys: 1 payment and 19 refusals. A refused bill can be paid later. `ON CONFLICT (key)` alone gives an error for the bill | `cancel.log`, 9 to 11 |
| `curl` has the number 28 for two timeouts, with two texts | `cancel.log`, 12 |
| The search finds two pairs of nine payments. The money goes back one time in two runs | `repair.log` |
| The demos of the lab | `demos.log` |
| The boxes of the page, in one console | `boxes.log` |
| The lab tests with the solution: 13 of 13. Without it: 13 of 13 fail | `tests.log` |

Calculated: 3 x 2 = 6; 4 x 50 = 200; 100, 900, 90 and 190; 81; 4 x 2 + 1 + 2 + 4 = 15 s.

Examples: Fernpay, Frank, the taxi, the times of the day, the ten seconds of the old app, one minute and ten minutes of the job, the nine payments.

## From documentation, not measured
| Fact | Source |
|---|---|
| Linux sends again 15 times, and gives up after 924.6 s at least | [Linux kernel, IP sysctl](https://docs.kernel.org/networking/ip-sysctl.html) |
| A key is random, goes with each new try, and is removed after at least 24 hours (API v1). Other values with the same key are an error | [Stripe](https://docs.stripe.com/api/idempotent_requests) |
| A POST goes to the next server only with `non_idempotent` | [nginx](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_next_upstream) |
| 136 failures in 25 systems: 90% silent, 88% with one computer cut off | [Alquraan and colleagues](https://www.usenix.org/system/files/osdi18-alquraan.pdf), from the older page |
| Broken devices and links in a data center | [Bailis and Kingsbury](https://aphyr.com/posts/288-the-network-is-reliable), from the older page |
| The switch that worked only in part: node 1 did not reach node 3 well, and both reached node 2 | [Cloudflare](https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/) |

## To run
- A real phone that changes from the mobile network to a wifi. The old and the new address are known from net-07.
- A real proxy, a library or a queue that sends again. The test makes the copy itself.
- A real card network.
- The voice of the film and of the diagram. The page has the sound of the older diagram with 6 steps, and the new one has 8.

## Added to the lab
`labs/env/pay.yml` and `labs/env/pay/`: a phone, a network that you can break, a server, a database and another bank, with no library to install.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| request, answer, server | known from found-02, one sentence | 2 | 1 |
| log of a server | known from net-01 and found-02 | 2 | 1 |
| address of a phone, connection | known from net-01 and net-07 | 3 | 1 |
| timeout | known from found-03, one sentence | 5 | 1 |
| table, row | known from sql-01 | 5 | 1 |
| three places, lost or late: six cases | new | 4, 6, 7, 8, 9 | 2 |
| no answer is a third result (partial failure) | new | 9, 12 | 3 |
| errors that are sure | new | 12 | 3 |
| receipt of TCP | known from net-06, one sentence | 13 | 4 |
| kernel | known from os-01, half a sentence | 13 | 4 |
| what a receipt does not say | new | 13 | 4 |
| cut in one direction | new | 14 | 4 |
| no limit is right | new | 15 | 4 |
| copies with no second tap | new, the queue is from msg-01 and is named | 17 | 5 |
| idempotent request | known from net-12 | 26 | 8 |
| key for each payment (idempotency key) | known from net-12 and repl-03; the full topic is cache-08 | 18, 19, 20 | 6 |
| transaction | known from sql-10, one sentence | 19 | 6 |
| longer waits between the tries (backoff) | known from found-03, one sentence | 21 | 7 |
| open payment and its job | new | 22, 23 | 7 |
| cancel a key | new | 21, 23 | 7 |
| search for payments of the past | new here in short | 25 | 8 |
