# dist-06 Ordering without a shared clock: logical clocks and IDs (format 2)

Generator: `brief/gen/dist06.py`. Record: `content/lessons/dist-06.json`. Old record (format 1): 5 sections, about 2,700
words of prose, a stepper, an aside, an SVG figure, opening, closing, flashcards.

## What changed

- 5 parts, 1,836 words of prose (350, 333, 399, 367, 387), same order and subjects. Part 2 (index 1) keeps the subject of
  the video `logical-clocks` (Lamport timestamps).
- Running example kept: `pay-81723` (auth on A, capture on B, A 40 ms ahead), the hold on `M-0042` and payout `P-9`.
- New keys: `format`, `before` (dist-03, dist-01), `analogy`, `in_your_world`, `mistake`, one figure per part. Removed:
  `opening`, `closing`, `flashcards`, the aside, the stepper (now the Lamport sequence), the old 5-row bit-layout SVG
  (now one Snowflake anatomy).
- Worked example is new: the Lamport stamps of rows 0 to 6 of `LamportDemo` by hand (the old one used a PostgreSQL 18
  `uuidv7()` output that I did not run again).
- Lab: same files, 19 tests; 5 steps (the old 6th step, an experiment, cut). No lab code, test or solution changed.
- Try box 5 no longer asks the learner to edit `real - 80` to `real - 20` (that run was not made); it asks for a prediction.
- Minutes: 60, an estimate: 1,836 words at 130 a minute (14), try boxes (16), lab 5 steps (15), quiz 5, drill 5,
  video 5.5. Rounded to 60.

## Analogy

A group chat where each phone stamps with its own clock, then each message carries one more than the highest number read
(Lamport). It breaks for news that arrives by a phone call (the webhook path of part 5). Chosen because the video
`logical-clocks` already uses the same chat, so the page and the video tell one picture; no earlier lesson uses a chat
for another idea.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Wall clocks | More skew, more messages that arrive before they leave | Chart (bars) | Q1: six measured counts to compare |
| 2 Lamport | A receive jumps past the stamp of its message | Sequence | Q4: three nodes in turns; the stamp of a receive depends on the message before it |
| 3 HLC | The HLC counter stays at 0 while the skew is small | Chart (bars) | Q1: five measured shares |
| 4 IDs | A Snowflake id puts the clock in its top bits | Anatomy | Q2: one piece of data and its parts. Q1 no (bit counts are labels, not a comparison) |
| 5 No message | The payout gets a lower stamp than the hold | Sequence | Q4: merchants shard, shop server, payouts shard in turns; the order of the hold and the payout is the point |

No isometric scene: Q6 is never the first yes. `figshot.cjs dist-06`: 0 problems; light and dark pictures looked at, wide and phone.

## Measured facts (test Mac: Apple M2 Max; seeded simulations, one run each gives the same output)

Raw output in `/private/tmp/claude-501/s/683815132202/scratchpad/w-dist-05/run/06_*.txt`.

| Fact | Result |
|---|---|
| CausalityDemo | 0/1954, 17, 56, 153, 322, 657 of 1950 backwards; Lamport and HLC 0 at each skew (same as old) |
| LamportDemo | the 10-row table, 20 concurrent pairs, three pairs against real time (same as old) |
| HlcDemo | c=0 90.2, 90.3, 89.4, 80.6, 53.5%; max c 3, 3, 3, 10, 19; l - wall max 0, 0, 4, 25, 88 ms (same as old) |
| SnowflakeDemo | naive 3 distinct of 6; fixed 6 of 6; capture sorts first with clocks 40 ms apart (same as old) |
| ExternalOrderDemo | HLC (1000,0) vs (950,0); Lamport (501,0) vs (301,1); oracle 1, 2; failover next 1001 (same as old) |
| UuidDemo | five Kotlin UUIDv7 in 2 ms, counter 774f, 7750, 7751, 7752, increasing: true |
| Lab, reference answer | 19 tests, 0 failures (CausalityPropertyTest 5, HybridTest 6, LamportTest 4, SnowflakeTest 4) |
| Lab, stubs | 19 tests completed, 19 failed |

Facts from sources read in this session (Not measured):

| Fact | Source |
|---|---|
| Lamport, July 1978 | the paper PDF (pdftotext) |
| HLC: Kulkarni, Demirbas, Madeppa, Avva, Leone; naive l = max(l+1, l.m+1, pt) drifts unbounded; 48-bit l and 16-bit c; WAN 4 regions, 3 ms NTP offset, c=0 about 95%; out-of-bounds messages ignored and an alarm raised | the tech report PDF (pdftotext) |
| UUIDv4 122 random bits; RFC 9562 May 2024; UUIDv7 48-bit unix_ts_ms; three monotonic methods | RFC 9562 |
| PostgreSQL 18 `uuidv7()` adds a sub-millisecond timestamp | PostgreSQL 18 docs |
| Kotlin `Uuid.generateV7()` strictly monotonic within one application lifetime, nothing across processes | Kotlin stdlib docs |
| Snowflake: 41/10/12 bits; refuses ids until time passes the last; k-sorted, 1 s promised, tens of ms aimed | Snowflake README (2010 tag) |
| TiDB TSO 46 bits physical, 18 bits logical, from PD | TiDB docs |
| CockroachDB max offset 500 ms; node shuts down out of sync with half of the others by 80% | CockroachDB operational FAQs |
| MongoDB causally consistent sessions carry cluster time; a session can be advanced to another's | MongoDB docs |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| HLC paper EC2: c=0 for 65.6% at 9 ms, 91.2% at 3 ms | The PDF text tables did not confirm these numbers (the 4-node table reads 83.90% and 83.66%); only the WAN 95% stays |
| YugabyteDB shuts down a server more than 500 ms off | Blog read says nodes must be within 500 ms, not the shutdown rule; cut |
| CockroachDB and YugabyteDB stamp transactions with an HLC; MongoDB's 2019 paper calls its clock an HLC | No source read now; cut |
| TiDB oracle saves a mark ahead so a failover never reuses a number | The TiDB page did not say it; the text keeps only the demo's oracle |
| A PostgreSQL sequence with `CACHE 20` interleaves ids | Not run; cut |
| PostgreSQL 18 uuidv7 output in the worked example | Not run again; worked example replaced |
| Kotlin `generateV7` "still experimental"; JDK 26 `UUID.ofEpochMillis` | Not in the sources read; cut |
| ULID layout | Not read now; cut |

## Spoken lines of the old video `logical-clocks` (videos/captions/LogicalClocks.vtt)

No line is wrong about Lamport clocks, and no line names a key or a date beyond 1978. Lines that the text no longer
supports or that differ:

1. "But NTP ... can easily leave 40 milliseconds between two servers." The text gives no number for NTP (no source read now).
2. "Capture and the ledger are busy ... the ledger counts 1, 2, 3 ... the receive becomes ... 6." The lesson figure uses a
   ledger at 0 and a receive of 5; both follow the same rules, but the numbers differ.
3. "Sort all eleven stamps by counter, then by node number" The page has no eleven-stamp example.

## Checks

- `python3 site/validate.py content/lessons/dist-06.json`: 0 errors, 1 warning (the info line).
- `figshot.cjs dist-06`: 0 problems.
- `./gradlew :sim:solutionTest --tests 'sfz.dist.l06.*'`: 19 passed.

## Not tested

- Which tests pass after each lab step alone.
- The HLC with `real - 20` (old try step) was not run.
