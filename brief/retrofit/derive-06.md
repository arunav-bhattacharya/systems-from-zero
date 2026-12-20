# derive-06, redo in format 2

Doing the right thing: bias, privacy, consent and the law. Generator `brief/gen/derive06.py`, record `content/lessons/derive-06.json`. No video. About 60 minutes (estimate: section prose / 130 + 21 try + 15 lab + 5 quiz + 5 drill).

## What changed

- Format 2: six parts, each starts with the action, each ends with "Next action:". The title subjects stay: bias (part 1, 2), privacy and consent (part 3), the law (part 4), and erasure (parts 5, 6).
- New part 5 with a Kafka box run on Apache Kafka 4.4.0: the compacted-topic defaults and a tombstone that still shows the old email.
- The law part keeps only facts with a source read for this redo, each marked "Not measured; source: ...".
- before: derive-05, msg-03.

## Analogy

The café notebook (the log of earlier lessons), with each customer's name in a code and one key card per customer in a key box. Shredding the card = crypto-shredding; the copy of the key box in the safe = the key backup; the list of shredded cards = the erasure ledger. Same notebook picture as the log, nearest to "erase from a log that never changes". It breaks at the law, and the text says so.

## Figures (first yes of choose-a-figure)

| Part | Kind | Claim | Reason |
|---|---|---|---|
| 1 | bars | The postcode model flags honest B customers most | one quantity across four categories |
| 2 | sequence | A reviewer overturns a hold from its record | messages between parties in time |
| 3 | compare | One spending feature needs four fields, not each event | two states of the same data |
| 4 | none | (table of rules and dates, list of findings) | a table with the same properties; a drawing adds no relation |
| 5 | flow | A tombstone waits days in the active segment | stages in order |
| 6 | sequence | A key restore brings an erased customer back | calls between job, key store, ledger and log in time |

Looked at wide and phone, light and dark (figshot): no overlap, one accent each.

## Measured on this Mac (Apple M2 Max)

- FairnessDemo, 3 runs, same output: model A false positives 2.3% (A) and 8.3% (B), caught 127+59; model B 4.0% and 4.3%, caught 133+55.
- ShredDemo, 3 runs, same output: 1000 events, 8 merchants, cust-017 24 events, 0 plaintext emails; decryptable 24, 0, 24 (restore without ledger), 0 (with ledger); totals unchanged.
- Kafka 4.4.0 (compose project derive-06, port 56580, `down -v` after): compacted topic defaults `segment.ms=604800000`, `max.compaction.lag.ms=9223372036854775807`, `delete.retention.ms=86400000`, `retention.ms=604800000`; a consumer from the start read `ana@example.com` and then `null` for cust-017.
- `:sim:solutionTest --tests 'sfz.derive.l06.*'`: CryptoShredTest 9 tests, 0 failures. Stub (`:sim:test`): 9 completed, 9 failed.

## Facts with a source and no run (read for this redo)

- ProPublica 2016: more than 7,000 people, Broward County; 44.9% vs 23.5% higher-risk among those with no new crime in two years.
- EDPB news, 8 October 2026: Dutch DPA fined Uber €824,990,000; fully automated deactivations 2018 to 2022; drivers not informed enough; Uber appealed, no final decision.
- GDPR (gdpr-info.eu): Art. 5(1)(b,c,e), Art. 6(1) six bases, Art. 7(3), Art. 17(1) and 17(3)(b), Art. 22(1) and 22(3), Recital 26.
- EDPB CEF report on erasure, adopted 10 February 2026: 32 SAs, 764 controllers, "average" compliance, half of the SAs concerned about backups, weak anonymisation, keep track of erasure requests and apply them on restored systems.
- Orrick, July 2026: AI Act Annex III from 2 December 2027, Annex I from 2 August 2028, Art. 50(2) grace to 2 December 2026 for systems on the market before 2 August 2026.
- Whether a deleted key counts as erasure: no source settles it; the text says so.

## Removed (not read again for this redo, so dropped)

- Obermeyer et al. 2019 (Optum care program).
- 23andMe: 13 million customers, sale in bankruptcy for $305 million.
- California: ADMT rules from 1 January 2027, the Delete Act and DROP.
- The EU Data Act.
- The "as of November 2026" recap line (replaced by dated, sourced facts).

## Lab

No change to tests or solutions. Lab text now says the stub fails 9 of 9 (measured).

## Checks

`python3 site/validate.py content/lessons/derive-06.json`: OK, 0 errors, 1 warning (read-time info). figshot: 5 figures, 0 problems.

## Not tested

Lab steps 2 to 4 were not written by hand against the stub; the pass count comes from the solution run. The Kafka box ran inside the container with the project ports, not on the default `env/kafka.yml` ports that the text gives.
