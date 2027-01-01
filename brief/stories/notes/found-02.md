# found-02 Latency, percentiles and the tail

## Measured
In the cloud: Linux x86_64, JDK 21, 31 December 2026. Scripts and logs are in `brief/runs/found-02/`. The demos are simulations with a fixed start of the random numbers, so the Mac gives the same numbers.

| Fact | Log |
|---|---|
| The log of 100 payments: average 209, p50 50, p99 8000. Two servers: 195 and 5, number 198 is 8000 | `day.log` |
| One worker with 10 ms of work: 20, 99, 903 ms at 50, 90, 99% busy | `film.log` |
| Ten servers: average of ten p99 values 113 ms, p99 of all 900 ms | `film.log` |
| Pause of 1.4 s: p99 9.02 ms (test waits), 1.28 s (test by the clock), slowest 1.40 s | `film.log` |
| 100 services: 63.2% slow pages. Second request after 15 ms: p99 30 ms, 1.0% more requests | `film.log` |
| The terminal boxes of the page, in one shell from the start to the end | `boxes.log` |
| The 19 lab tests with the solution | `tests.log` |

## From documentation
- Dynamo paper (2007), targets at the p99.9. wrk2 README, 1.27 s and 6.04 ms with a pause of 1.4 s. "The Tail at Scale" (2013), hedged requests.

## To run
- The voice of the diagram: the page has the sound of the older diagram with 5 steps, and the new one has 7.

## Changed against the plan
- A fresh reader found 18 points in the words; all are repaired (random work, 2,000 payments and 20 connections, why ten slow times do not show in the p99, and others).
- The speed test uses a small request (a balance), because a payment of 50 ms cannot have a p99 of 9 ms.
- 23 steps in place of 21. New steps: the family in the middle (p50 and p99 before the words), work and wait.
- The pause of the speed test is 1.4 seconds in all places, as in the run, and not two seconds with 200 customers.
- SLO and error budget went to found-06. They are out of the page, the quiz and the terms.
- The interactive box (the reader moves how busy the worker is) is not made. It needs a new kind of figure.

## For the drawer
- The dashboard says `209 ms` or `0.2 s`. Red or clay = slow or hides the truth, green = quick or true.
- One thing = one payment in steps 11, 12, 14: 100 small squares or bars, 2 of them clay.
- Step 9: show the lines 50, 90 and 99 of `film.log`, and say with "..." that other lines are out.
- The output of the demos has the words pod and leaf. The film says server and service.
- Typed commands: 2.5, 9.1. All others appear.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| log, record | known (found-01) | reminder in 2 | 1 |
| dashboard, average | new, one sentence each | 2, 3 | 1 |
| request, response, server | new | 5 | 2 |
| response time | new | 5 | 2 |
| work (service time) and wait | new | 6 | 2 |
| worker, queue | new | 7 | 2 |
| utilization | new | 8 | 3 |
| the wait explodes near 100% | new | 9, 10 | 3 |
| Little's law | new, page only | none | 3 |
| percentile, p50, p99 | new | 12 (prepared in 4) | 4 |
| percentiles do not average | new | 13 | 5 |
| histogram | new | 14 | 5 |
| load test | new | 15 | 6 |
| coordinated omission | new | 16, 17 | 6 |
| tail latency amplification | new, the name only on the page | 18 | 7 |
| hedged request | new | 19 | 7 |

## Film
- Files: `scenes0.js` (opening: a hill of payments with a long flat foot, a monitor of the office, the flag), `scenes1.js` (2 to 10), `scenes2.js` (11 to 17), `scenes3.js` (18 to 23), `parts.js` (terminal, houses, signs, arrows), `signs.txt` (47 signs).
- Drawn before the voice, with estimated word times. After `voice time`: `check empty scan`, look at all slides again, then `record`.
- A fresh helper looked at all slides: 14 points, all repaired (the grid of 100 services, the monitor of the team, the scale of step 7, and others).
- Sarah is `cu16` (place `cu3-market`), Helen is the developer.
- After a change of a text that has a sign: change `signs.txt` and run `cv.py <film> signs` before `build look`. If not, the page stops while it loads, with no error text.

## Check
2026-12-31, on the Mac: all slides again with the real word times. One label moved (3.1). The record is closed.
