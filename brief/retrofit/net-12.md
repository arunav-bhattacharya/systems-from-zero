# net-12 Production networking: load balancers, timeouts, retries and pools (format 2)

Generator: `brief/gen/net12.py`. Record: `content/lessons/net-12.json`. Old record: format 1, 4 sections, opening,
closing, flashcards. Test Mac: Apple M2 Max; lab box and lab network (Ubuntu 24.04, OpenJDK 25.0.5.1, curl 8.5.0).
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09/` (lb12.txt, t12.txt, idle12.txt). Runs used
`-p net-12`; the network was taken down with `down -v`.

## What changed

- 4 parts, same order (256, 283, 300, 290 words). Part 3 (index 2) keeps the subject of the video `lb-retries`.
- Part title 3 changed from "they're" to "they are": the checker refuses a contraction. The words are otherwise
  the same. `videos/scripts/lb-retries.md` still has the old form (not edited: not my file).
- New keys: `format`, `before` (net-07, net-11), `analogy`, `in_your_world`, `mistake`, a figure per part. Removed:
  `opening`, `closing`, `flashcards`. Worked example: read the reset timeline. Drill: sort five failures.
- Lab: same task, files and 17 tests; 5 steps, 5 hints shortened. No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,129 words in parts (9), boxes (15), lab (15), quiz 5, drill 5, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Load balancer | Through a balancer, a request rides two connections, and the backend sees the balancer | Sequence | Turns between three parties in order; the header is added on the second hop |
| 2 Timeouts | A body that trickles in passed both 1-second timeouts and took 10.2 s | Chart (bars) | Q1: four measured times to compare |
| 3 Retries | Without jitter, 1,000 retries hit one 10 ms slot where 100 fit | Chart (bars) | Q1: two measured counts against the capacity |
| 4 Idle timers | The balancer forgot the idle connection first, so the next POST met a reset | Sequence | Order in time decides the failure (2 s, 7 s, 9 s) |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs net-12`: 0 problems; light and dark looked at
(the first try of figure 3 had a dashed mark across the phone labels; it is now a third bar).

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| Solution 17 pass (3 + 6 + 8) | 0 failures | `./gradlew -q :net:solutionTest --tests 'sfz.net.l12.*'` |
| Backends log 10.10.2.2 for both kinds; only L7 adds `X-Forwarded-For: 10.10.1.10`; forged entry first; L7 keeps 2 backend connections | 3 runs, same | box of part 1 on `env/net.yml` |
| Four calls: 1.0 s, 1.0 s, 10.2 s (200, 20 bytes), 2.0 s | 3 runs, same | `Timeouts.java` |
| No jitter 400/1000, 5,400 requests, busiest 1,000; full jitter 1000/1000 by 1,128 ms, 4,194 requests, busiest 155 | 2 runs, same md5 | `Jitter.java` |
| POST reset at 9 s; GET retried by JDK on a new port; POST with 4 s pool fine; 2 RST in capture | 3 runs, same | box of part 4 |
| `tcp_keepalive_time` 7200, `tcp_syn_retries` 6 | lab box | `sysctl` |

Sources read in this session: RFC 9110 9.2.1 and 9.2.2 (safe and idempotent methods); AWS NLB page (350 s for TCP
flows, quote "the client receives a TCP RST packet"); AWS ALB X-Forwarded-For page (appends the client address);
JDK 25 java.net.http module (`jdk.httpclient.keepalive.timeout`, default 30); Google SRE book, Handling Overload
(retry budget below 10%, retry only in the layer just above). 134.9 s connect comes from net-07 as written.

## Removed claims

- AWS ALB "one connection with the client and one connection with a target" quote (not read again; the run shows it).
- ALB idle timeout 60 s; NAT gateways 350 s; AWS advice idle client < LB < backend (not read).
- Apache HttpClient "connection request timeout"; JDK HttpClient HTTP/1.1 pool has no size limit (not read).
- JDK HttpServer `sun.net.httpserver.idleInterval` 30 s (read, but cut for length).
- RFC 7239 and PROXY protocol stay as names only (Go deeper); "140 ms for TCP + TLS at 70 ms".

## Spoken lines of the old video `lb-retries`

No number is wrong: 400, 600, 5,400, 155, about 1.1 s, 27 and 10 percent all match the new runs or sources. Two
pictures differ from the course picture for retries (the coffee counter of found-03):

1. "Think of booking a table by phone." (retry safety)
2. "It's like a radio call-in show where everyone who hears the busy tone redials after exactly ten seconds."
3. "Many careful teams do exactly that." No source.

## Analogy

The coffee counter of "Faults, failures and the people who run systems": the course already uses it for queue,
timeout and retry, so a retry storm is the same picture with 1,000 customers. Rule 7: same picture for the same idea.
The old front-desk picture (mail room, receptionist) for L4/L7 is gone.

## Not tested

- Health checks, draining, PROXY protocol (Go deeper, no run). Real AWS balancers. The stubs (17 failing) were not
  run again after the redo. Commands without `-p net-12`. The page in the site build.
