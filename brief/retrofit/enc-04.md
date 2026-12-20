# enc-04 Calling other services: REST, RPC and gRPC (format 2)

Generator: `brief/gen/enc04.py`. Record: `content/lessons/enc-04.json`. No stage.

## What changed

- 5 parts (the old 5 sections, same order), 1,785 words of prose (337, 354, 344, 340, 410). Each starts with the
  answer and ends with one "Next action:" line. Removed: `opening`, `closing`, `flashcards`, the stepper, the asides.
- Part 3 (index 2) keeps the subject of the video `grpc-deadlines`.
- Analogy: the coffee counter of found-03 (a customer who orders again = a retry), now with the slip number as the
  idempotency key. It is the picture this course already uses for retries, and it does what the key does. The old
  lesson used a phone order; the video keeps its phone hold picture for the deadline.
- No lab code, test, solution or demo changed. Minutes: 60, an estimate: prose 13.7, boxes 18, lab 15, quiz 6, drill 4,
  video 5.2 = 62.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Cost and partial failure | A gRPC call over the loopback costs about 60,000 times a direct call | Chart (bars) | Q1: three measured times to compare |
| 2 REST and versions | The server builds each reply one time and undoes the changes that are newer than the pin | Flow | Q5: one reply through stages. Q3 no: more than two versions in a chain |
| 3 gRPC deadline | The issuer gets the time that is left, and stops when checkout gives up | Sequence | Q4: three services in turns; the order (call, pass on, expire, cancel) matters |
| 4 Balancing | Through an L4 proxy, one gRPC channel sends all 300 calls to one replica | Compare | Q3: the same 300 calls two ways; the arrows go to one replica or to three. Q1 no: the point is the path, the counts are labels |
| 5 Idempotency key | Only one key for each payment keeps 1,000 payments at 1,000 charges | Chart (bars) | Q1: four measured counts against the 1,000 mark |

`node site/figshot.cjs enc-04`: 0 problems. Light and dark pictures looked at.

## Measured facts (test Mac: Apple M2 Max, JDK 25.0.5, grpc-java 1.85.1)

| Fact | Result | Command |
|---|---|---|
| Solution: 11 tests pass | ChargeClient 6, IdempotencyStore 5, 0 failures | `./gradlew -q :flow:solutionTest --tests 'sfz.enc.l04.*'` |
| Stubs: 11 of 11 fail | 11 completed, 11 failed | `./gradlew -q :flow:test --tests 'sfz.enc.l04.*'` |
| Direct 1.1 ns; in-process median 9.92, 10.00, 11.79 µs; loopback median 69.46, 73.54, 70.75 µs | three runs | `CallCostDemoKt` |
| Pinned replies (2025-06-15 authorized + plain amount; 2025-11-20 plain amount) | as in the text | `VersionsDemoKt` |
| Deadline: payments 298/299 ms left; issuer 176/173/173 ms left at 124/127/127 ms; checkout DEADLINE_EXCEEDED at 305/307/305 ms; issuer stops at 315/310/309 ms | three runs | `DeadlineDemoKt` |
| 300/0/0; 100 x3; 100 x3 | as in the text | `BalancingDemoKt` |
| 1000/0/313; 1313/313/0; 1313/313/0; 1000/0/0 | seeded | `RetryDuplicatesDemoKt` |
| 10 requests, 10 charges for 5 payments | as in the text | `RetryPolicyDemoKt` |

Facts from sources read in this session, no run: Waldo et al. 1994 (four areas, four to five orders of magnitude;
`pdftotext` of TR-94-29); gRPC deadlines guide (no default deadline, Java and Go propagate, C++ opt-in, elapsed time
deducted, clock skew, server cancels); gRPC status codes guide (17 codes, UNAVAILABLE transient, the others); gRPC
PROTOCOL-HTTP2 (POST, `/Service/Method`, 1 + 4 byte prefix, `grpc-timeout` with unit `m`, status in trailers); Stripe
idempotent requests (255 characters, saved status and body with 500, 24 hours, parameter check, not saved cases, POST);
Stripe versioning (account default version, `Stripe-Version` header, monthly releases and two major releases a year from
2024-09-30.acacia).

Dropped (no run, no source read now): Birrell and Nelson 1984; Fielding's thesis of 2000; OpenAPI 3.2.0 and 3.2.1 dates;
"pinned at the first request" (the Stripe page says "default version"); 70 ms between continents and a few hundred µs in
a data centre; the HTTP/2 stream fields of `WatchBatch`; the Kubernetes headless service, the fallacies of distributed
computing (old "deeper"); the issuer key `k-7f/issuer` example (kept as a rule, no example).

## Video `grpc-deadlines` (section 2): spoken lines with numbers that the runs no longer give

- "At 311, checkout gets deadline exceeded." Three runs: 305, 307, 305 ms.
- "And at 321, the issuer sees its call cancelled, and stops." Three runs: 315, 310, 309 ms.
- The other numbers agree (299 ms left, issuer at 127 ms with 173 ms left; one run had 124 and 176).

## Not tested

The `.proto` of part 3 was not compiled; the lab builds its descriptors in code. Envoy, a mesh, DNS and registries
were not run.
