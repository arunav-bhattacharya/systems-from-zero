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
- Numbers of step 13: 02:55:18, 02:55:20, 02:55:27. Forgotten at 02:55:25.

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
