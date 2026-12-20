# dist-01 Partial failure: networks that lose, delay and duplicate (format 2)

Generator: `brief/gen/dist01.py`. Record: `content/lessons/dist-01.json`. Old record (format 1): 4 sections, an
opening and a closing, a 7-frame stepper, flashcards. No stage (the task said: no stage lines).

## What changed

- 6 parts, 1,804 words of prose (315, 293, 291, 296, 305, 304). Each part starts with the answer and ends with one
  "Next action:" line. The old section 2 (networks fail) is two parts now: routine faults (studies) and one-way and
  partial cuts (with the `oneway` demo). The old section 3 is two parts: TCP and its limits, and the idempotency key.
- Part 1 (index 0) keeps the subject of the video `partial-failure`: six causes of silence, one view.
- One running example: `pay-1`, 12.50, from the café card reader (the shop) to the card issuer, the data of the lab.
- New: `format`, `before` (net-07, found-03), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the old switch-queue SVG.
- New try box in part 4: a TCP server that never reads, in the lab box, with `ss` (the old text had no run for the
  ACK claim). The try box of part 2 is on paper.
- Worked example: the data of `AuditTest` by hand. Drill answer: `PaymentServer.onRequest`, read from the solution file.
- The `compare` keeps two Kotlin sketches (marked "a sketch"), not lab code.
- Lab: same task, same files, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,804 words at 130 a minute (14), try boxes (23), lab 5 steps (15), quiz 5, drill 5,
  video 5.0. Total 67, rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 No reply has six causes | Six faults, and the shop sees one: unknown | Sequence | Q4: shop, network and issuer act in turns; where the request stops (on the way, at the issuer, on the way back) is the point. Q1 to Q3 no: no numbers to compare, no anatomy, not two versions |
| 2 Network faults are routine | 88% of partition failures need one node cut | Chart (bars) | Q1: six shares from Alquraan to compare |
| 3 One-way and partial cuts | Same silence: 0 or all 303 unknowns were charged | Chart (bars) | Q1: three numbers (0, 303, 122) from the `oneway` run |
| 4 What TCP promises | The kernel ACKs bytes that no program read | Sequence | Q4: shop, issuer kernel and issuer program in turns; the order bytes, ACK, no read, reset is the claim. Q1 to Q3 no |
| 5 One key makes retries safe | Three tries with no key charged 175 cards twice | Chart (bars) | Q1: five counts of the `retries` run. Q3 (with and without key) comes later in the order |
| 6 No timeout is long enough | At 100 ms, 35 charged payments stay unknown | Chart (bars) | Q1: six counts, one for each timeout |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs dist-01`: 0 problems. Light and dark,
wide and phone pictures looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-01/d1/`. The demos are seeded simulations in
virtual time: a second run printed the same bytes (md5 checked for `AuditDemo retries`), so no time range applies.

| Fact in the text | Result | Command |
|---|---|---|
| Six worlds, unknown at 2000 ms; charged never, 51 ms, 5,050 ms; with 3 attempts approved at 5051 ms, unknown at 6000 ms | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.dist.l01.demo.SilenceDemoKt` (and `-Pargs='3'`) |
| `oneway`: 277/0, 303/303, 251/122; `oneway 0.05`: 49/0, 53/53, 44/26 | as in the text | `AuditDemoKt -Pargs='oneway'`, `'oneway 0.05'` |
| `retries`: 344 unknown; 45 unknown, 175 double, 195 extra; key: 0; copies 190 and 0; 37 unknown but charged | as in the text | `AuditDemoKt -Pargs='retries'` |
| Delay: p50 56, p90 59, p99 2329, max 3053 ms; unknown 35, 34, 27, 23, 13, 0; `0.05 10000`: p99 9211, max 17764, 57 at 5,000 ms | as in the text | `DelayDemoKt`, `-Pargs='0.05 10000'` |
| Server socket `Recv-Q 600`, client `Send-Q 0`, then `Connection reset by peer` | two runs with `docker run`, one with `docker compose -p dist-01 -f env/labbox.yml run --rm -T box bash < ack.sh` | try box of part 4 |
| `net.ipv4.tcp_retries2 = 15`, kernel 6.12.76-linuxkit, Ubuntu 24.04.5 | as in the text | `sysctl` in `sfz-labbox:1` |
| Reference answer: 13 tests, 0 failures | AuditTest 2, PartialFailureTest 8, PartialFailurePropertyTest 3 | `./gradlew -q :sim:solutionTest --tests 'sfz.dist.l01.*'` |
| Stubs: 13 tests, 13 failed (lab step 1) | as in the text | `./gradlew :sim:test --tests 'sfz.dist.l01.*'` |
| Lab steps 2 and 3: after `audit` 2 pass; after `audit` and `onRequest` still 2 pass | 11 failed, then 11 failed | the solution bodies patched into a copy of the stub, then the stub restored (diff clean) |

Facts from sources read in this session (each marked as a source in the text):

| Fact | Source |
|---|---|
| Microsoft: 5.2 devices and 40.8 links a day, median 59,000 packets lost, redundancy only 43%; Chubby 61 outages in 700 days, 9 over 30 s, 4 from network maintenance; BCM5709 dropped inbound, not outbound, 5 hours down; GitHub 2012, 90 seconds blocked | Bailis and Kingsbury, aphyr.com/posts/288 |
| 136 failures, 25 systems; 80% catastrophic; 90% silent; 21% lasting; leader election 40%; 88% one node; 62% deterministic; 29% partial partition; NEAT, 32 failures in 7 systems | Alquraan et al., OSDI 2018 (`pdftotext` of the PDF) |
| Cloudflare, 2 November 2020: a switch in a partly working state dropped some packets; etcd had no leader and was read-only; API and dashboard 6 hours 33 minutes | Cloudflare blog |
| `tcp_retries2` default 15 gives at least 924.6 s; `tcp_rto_min` default 200 ms | docs.kernel.org, ip-sysctl |

## Changed facts against the old lesson

- Cloudflare: the old text said the switch "kept answering the checks that other switches sent it". The report says
  the switch did not answer pings; it kept LACP and BGP up and dropped some packets. The new text says only what the
  report says.
- Partial partitions: old 28.7% (a table value), now 29% (the introduction of the paper). Leader election: old 39.7%,
  now 40% (finding 4). Both numbers are in the paper.
- Data loss as the most common impact (26.6%) is cut for length.

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| The phone network reserved a circuit; special networks (InfiniBand, PFC, L4S) give bounded delay | No source read in this session; the text keeps packet switching as the cause of variable delay |
| Mail-order shops wrote order numbers on letters (old analogy) | Replaced by the coffee counter of the course (same idea: slip number = idempotency key) |
| Basics: what a network, a packet, a switch, a kernel, a database is | The reader is an experienced backend engineer |
| Alfatafta et al. (OSDI 2020) and Nifty | Not read in this session |
| "The end-to-end argument" bridge in Go deeper | Cut for length |

## Spoken lines of the old video

Video `partial-failure` (`videos/captions/PartialFailure.vtt`). Each number in it (2,000 ms, 5,000, 5,050, 51, 5,051,
four of the six worlds) agrees with the new runs. No line is wrong. Two lines use a picture that the lesson no longer
uses: "You text a friend: can you book us a table for Friday?" and "please book a table under the name Sam". The lesson
now uses the coffee counter (slip number = idempotency key). The owner decides if that matters.

## Checks

- `python3 site/validate.py content/lessons/dist-01.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs dist-01 <scratch>`: 0 problems.

## Not tested

- The page in the site build (not run, as the task says).
- The jqwik properties with other seeds than the test run.
- Lab step 4 alone (client written, nothing else).
