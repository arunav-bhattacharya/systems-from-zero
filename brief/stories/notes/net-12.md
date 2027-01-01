# Notes: net-12 "Load balancers and time limits"

Film: "The first call after a quiet night", 23 steps. Page: `brief/gen/net12.py`, 7 parts. Developer: Emma. Person: Emma.

## What changed against the story
- The lab copy is `labs/env/net/morning.sh` (app = `client`, balancer = `router`, two ticket servers on `server`).
- `Lb.java` has a health check now (`-Dhealth=5`), and it tells the client when a server dies. `Backend.java` has `/health`, with no log line. The tests of the lab do not use these files.
- The bad answer has 20 pieces, one each half second: 10.0 s. The story had ten pieces of 0.9 s, and nobody ran this.
- The balancer of the film sends a reset, as the Network Load Balancer of AWS. The page says that other computers can send nothing.
- `Timeouts.java` gets the address `10.10.1.99` (no computer there). Its default address gets an answer in the cloud.
- The runs here used Java 21. The page names the documents of Java 25. The numbers of `Jitter.java` are equal to those of the Mac.

## For the drawer
- Colours: clay = a dead connection, a reset or a limit that did not work. Green = open, or the right clock. Blue = the ticket request.
- The lamp at the pool is green in step 11 and 12, also when the connection is dead: this is the point of the film.
- The two clocks of step 16 and the line of step 20 use the same signs: pool, balancer, server.
- Typed commands: 6.1 (curl), 13.3 (Caller), 18.1 (Timeouts). All others appear.
- Numbers of step 13: 02:57:39, 02:57:41, 02:57:48. Forgotten at 02:57:46.

## Measured
In the cloud: Linux x86_64, Java 21, Docker, 31 December 2026 (the clock of the logs is UTC). Scripts and logs are in `brief/runs/net-12/`.

| Fact | Log |
|---|---|
| Four curls: a, b, a, b. Four requests on one connection: L4 a, a, a, a and L7 a, b, a, b | `film.log` 1 to 3 |
| ticket-b off: each second request gets an empty reply, and after two checks all four work | `film.log` 5 |
| Balancer 5 s, pool 30 s: the ticket at 9 s gets a reset. As GET, Java sends it again | `film.log` 6, 7 |
| Pool 4 s: three times 200. The Java pool can close the old connection late | `film.log` 8 |
| Four calls with two limits of 1 s: 1.0, 1.0, 10.0, and 2.0 s with a deadline | `film.log` 9 |
| The terminal boxes of the page, in one shell from the start to the end | `boxes.log` |
| The 17 lab tests with the solution | `tests.log` |

## From documentation
- AWS, Network Load Balancers: 350 s by default for TCP, and a reset for the client. RFC 9110 for idempotent methods. The Google SRE book for the 10% and the one layer.

## To run
- The voice of the diagram: the page has the sound of the older diagram with 4 steps, and the new one has 7.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| connection pool | known (net-07), one reminder | 10 | 4 |
| connection, hello, server, log | known (net-01) | 5, 9 | 1 |
| timeout, second try, random pause | known (found-03), one reminder each | 3, 14, 19 | 5, 6 |
| p99 | known (found-02), said as 99 of 100 | 17 | 6 |
| load balancer | new | 5, 6 | 2 |
| health check | new | 7 | 2 |
| layer 4 and layer 7 balancer | new | 8 | 3 |
| X-Forwarded-For | new | 9 | 3 |
| idle timeout of a balancer | known from the router (net-03), new for the balancer | 11 | 4 |
| reset | known (net-07), one reminder | 2, 12 | 4 |
| idempotent request | new | 14 | 5 |
| number for each purchase | owner is cache-08, here only the idea | 15 | 5 |
| limit for connection, answer, full call (deadline) | new | 17, 18 | 6 |
| order of the idle times | new | 16, 20 | 7 |

## Film
- Files: `scenes0.js` (opening: a telephone whose cable is cut behind a computer in the middle), `scenes1.js` (2 to 9), `scenes2.js` (10 to 16), `scenes3.js` (17 to 23), `parts.js` (helpers `KIT.tl`; `t.clk` is a clock card, `t.lamp` a lamp), `signs.txt` (50 signs).
- A fresh helper looked at all slides: 12 points, all repaired (the taxi call, "the pool is first" in place of "closes first", the lamp after the reset, two scales, and others).
- Emma is the developer (`emma-office`). In the taxi story, You is `cu12` and the office is `cu9`.
- "The pool is first" means: it does not use the old connection again. The Java pool can close it a little later, and the log shows it.

## Check
2026-12-31, on the Mac: all slides again with the real word times. The record is closed.
