# found-06 Systems people can live with: operability, simplicity and change (format 2)

Generator: `brief/gen/found06.py`. Record: `content/lessons/found-06.json`. Not a concept lesson (`content/concept.json`
"other"): same format 2 text, no stage, no story video. Old record (format 1): 5 sections, book voice, opening and
closing, a 5-frame stepper, an aside, flashcards. Old copy:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-found-05/found-06.old.json`.

## What changed

- 5 parts (the same 5 subjects in the same order), 1,678 words of prose (317, 378, 317, 332, 334). Each part starts with
  the action or the answer and ends with one "Next action:" line.
- Running example: the payments app with an SLO of 99.9% over 30 days, and its nightly payout job.
- New keys: `format`, `before` (found-02, found-03), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper (its numbers are now in the text, measured again), the aside.
- `compare` is now a table of the four incidents through the naive alarm and the burn-rate rules (each cell from a
  demo run). The old PromQL pair is out: no Prometheus ran on the test Mac.
- New try box in part 3 (sort five items into essential and accidental). Parts 1, 2, 4, 5 keep their boxes, rewritten.
- Analogy: the smoke alarm that rings for toast stays (an alert that pages). It is the first picture of an alert in the
  course, so later lessons can reuse it for alerting. The house pictures of the old text (plumbing, renovation, renting a
  flat) are out, so one picture stands for one idea.
- Lab task: the same files and the same 8 tests, 5 steps, 3 hints (was 4). No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,678 words at 130 a minute (13), try boxes (19), lab 5 steps (15), quiz and guess (6),
  drill (4). No video. Rounded to 55.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Operability | After the fix, the tool itself refuses to go below the minimum capacity | Compare | Q1, Q2 no; Q3: the same tool before and after; the path stops at a check in one version |
| 2 Burn rates | A 10-minute blip spends 0.14% of the budget, and a 3-day leak spends 35% | Chart (bars) | Q1: four budget shares to compare |
| 3 Simplicity | Three own checks against repeats are accidental; one shared check keeps only the essential part | Compare | Q3: three services in two versions, arrows to three checks or to one |
| 4 Evolvability | Only the last step of expand and contract has no undo | Flow | Q1 to Q4 no; Q5: one column change goes through five stages |
| 5 Rent or own | For a steady load, owning the storage costs a third of five years of S3 | Chart (bars) | Q1: three five-year totals |

No isometric scene: Q6 is not the first "yes" of any part. `figshot.cjs found-06`: 0 problems; wide and phone, light and
dark, looked at (the first draft had a line through a label in fig 1 and a hidden accent on a 0.14% bar; both fixed).

## Measured facts (test Mac: Apple M2 Max, OpenJDK 25.0.5)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-05/run/` (`l06-*`, `burn-*`).

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 8 tests | BUILD SUCCESSFUL | `./gradlew :sim:solutionTest --tests 'sfz.found.l06.*'` |
| Stubs fail 8 tests | 8 tests completed, 8 failed | `./gradlew :sim:test --tests 'sfz.found.l06.*'` |
| 2% for 100 min: 4.63%; naive 0 to 109; fast burn 43 (2.04%) to 101 | same in 3 runs | BurnRateDemo, default |
| Outage 10 min: 23.15%; fast and naive 0, medium 2, ticket 4; naive clears 19 | as in text | `-Pargs='100 10'` |
| Blip 0.6% 10 min: 0.14%; naive 1 to 18 only | as in text | `-Pargs='0.6 10'` |
| Leak 0.35% 3 days: 35.00%; naive from 2; ticket at 1234 (10.01%); no page | as in text | `-Pargs='0.35 4320'` (not a box command; used for part 2 and the compare table) |
| 1-hour window alone over the line until minute 116 | 43 to 116 | python3 replica of the demo's window ratio |
| 0.999³ ≈ 0.997; burn rate 5, 6 days; drill 21.6 min, 20, 1.39%; 37signals 7.5, 2.5, 3.5 | arithmetic | python3 |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| S3, 28 Feb 2017, US-EAST-1: wrong input removed many more servers; index and placement subsystems restarted; 9:37 AM to 1:54 PM PST; tool now removes slowly and refuses to go below minimum capacity | AWS summary 41926 |
| Workbook table (1 h/5 min 14.4 2%; 6 h/30 min 6 5%; 3 d/6 h 1 10%); short window 1/12 of the long one; short window ends the alert soon after errors stop | Google SRE Workbook ch. 5 |
| Google Cloud, 12 June 2025: blank fields, replicated globally within seconds, crash loop in each region, no error handling and no feature flag; fixes: flags off by default, incremental replication; code shipped 29 May 2025 | Google Cloud incident report |
| Brooks 1986; Luu: the line moves, accidental complexity dominates his work | danluu.com/essential-complexity |
| 37signals: S3 just under $1.5M a year; ~$1.5M hardware, 18 PB in two data centres; support under $1M over five years; almost $5M saved over five years | DHH, "It's five grand a day to miss our S3 exit" |
| About 5 PB of unique objects moved in less than 10 days | 37signals dev blog, "Moving mountains of data off S3" |

## Changed facts

- 37signals: the old text gave running costs under $200,000 a year, a saving of $1.3M a year and a $250,000 fee waiver
  (The Register, not read: it redirects to a paywall gate). The new text gives the founder's figures: support under $1M
  over five years, almost $5M saved over five years. The five-year owning total is now $2.5M (old: $2.5M from
  1.5 + 5 × 0.2; same total, other parts).
- S3 2017: "about four hours" is now the AWS times, 9:37 AM to 1:54 PM PST.

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| GDPR right to erasure and deletion from logs, backups and models | Source not read; not a subject of the title |
| AWS charges for traffic between zones, so Kafka pays per byte (bridge to found-05) | Kept in found-05 with the KIP-1150 source |
| Aside "Why not promise 100%?" (99.99% is 4.32 minutes) | Cut with the aside |
| Go deeper: quiet services (one failure spends 13.9%), latency SLOs, SLO of dependencies | Cut for length; the dependency case is quiz 1 |
| The list of six operability properties | Cut to four, each in one line |

## Old video

found-06 has no video in `content/videos.json`, and none is planned (not a concept lesson). No spoken line to list.

## Checks

- `python3 site/validate.py content/lessons/found-06.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs found-06 <scratch>`: 0 problems.

## Not tested

- The source facts (S3 2017, Google Cloud 2025, 37signals); no run can check them. The page in the site build (not run).
