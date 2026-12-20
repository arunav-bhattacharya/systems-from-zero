# shard-08 DynamoDB under the hood: partitions, routers and capacity (format 2)

Generator: `brief/gen/shard08.py`. Record: `content/lessons/shard-08.json`. No stage.

## What changed

- 5 parts, as before; headings shortened to 40 characters. Part 2 "Each partition has a ceiling" is index 1 and keeps
  the video `dynamodb-partitions`.
- New keys: `format`, `before` (model-02, shard-03, repl-01), `analogy`, `in_your_world`, `mistake`. Removed:
  `opening`, `closing`, `flashcards`. `compare` is now a table (MongoDB vs DynamoDB).
- Shorter (the request was to fix length): about 1,700 words of prose, from about 2,600. Point-in-time recovery details,
  global tables (MREC, MRSC), the Terraform listing and the history of GAC tokens are out.
- Analogy: the "box office" is now the supermarket aisle of model-01, model-02 and store-04 (rule 7: the known picture
  of a partition key). One shelf stacker for each aisle = the partition ceiling.
- Lab: same file, 11 tests; no lab code, test, solution or demo changed. Steps 6 -> 5; the experiment step (400,000
  units, four keys) is out because its output was not run; it moved to Go deeper as a suggestion without a number.
- Minutes: 65, an estimate: prose 13, try boxes 21, lab 15, quiz 5, drill 5, video 5.8, worked and compare 2.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One write | A write is confirmed once a quorum has it | Sequence | Q4: app, router, leader, peer in turns; the order (route, log, quorum, OK) is the point |
| 2 Ceiling | Past 1,000 per partition, each partition splits | Chart (bars) | Q1: four shares from the paper, against the ceiling 1,000 |
| 3 Capacity | One partition is over its share, the table is not | Chart (bars) | Q1: four partition rates against a share of 100 |
| 4 After the write | The index and the stream get the write after the OK | Sequence | Q4: the OK comes before the index and the stream; order is the point |
| 5 Create | (none) | no figure | Six settings with the same three properties: a table |

No isometric scene: real DynamoDB has no place the learner can see, and the parts are about order and numbers.
figshot: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max), DynamoDB Local 3.3.2 (image amazon/dynamodb-local:3.3.2), AWS CLI 2.39.6

`docker compose -p shard-08 -f env/dynamodb.yml -f <scratch>/port08.yml` with `ports: !override ["55930:8000"]` for
the CLI boxes. The demo hard-codes `localhost:8000`, so it ran with the file's own port (8000 was free); `down -v` at
the end. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-shard-05/s08/`.

| Fact | Result |
|---|---|
| create-table 12,000 / 3,200 | ACTIVE at once, rcu 12000, wcu 3200 |
| Costs | small put 1.0; strong get 1.0; eventual get 0.5; 1.5 KB put 2.0; 5 KB put 5.0; 5 KB strong get 2.0 |
| LocalNeverThrottlesDemo, 3 runs | 1,000 writes in 0.6, 0.4, 0.4 s (1,729 / 2,471 / 2,690 a second); 1,000.0 units; throttled 0 |
| Mode switch on Local | PAY_PER_REQUEST (rcu 0), back to PROVISIONED, lower to 100/50 with decreases 0 |
| GSI and stream | put and update cost table 1.0, index 1.0 each; consistent query on GSI: `ValidationException ... Consistent reads are not supported on global secondary indexes`; records `INSERT None AUTHORIZED`, `MODIFY AUTHORIZED SETTLED` |
| Payments create-table | ACTIVE, PAY_PER_REQUEST, max 24000/8000, warm null, indexes byPayment and byMerchant, stream NEW_AND_OLD_IMAGES, protected true |
| TTL / PITR / delete | TTL enabled; `UnknownOperationException` for UpdateContinuousBackups; DeleteTable refused by deletion protection |
| Lab | solution 11/11 pass; stubs 11 completed, 11 failed |

## Lines with a source and no run (real DynamoDB cannot run here)

- Paper (Elhemali and others, USENIX ATC 2022, read now): request routers, metadata service and MemDS; replicas in
  several AZs; Multi-Paxos, leader lease, only the leader writes; write acknowledged once a quorum persists the log
  record; eventual reads from any replica; three split causes; 3,200 -> 4 x 800, 3,600 -> 900, 6,000 -> 8 x 750,
  5,000 -> 8 partitions (the paper prints 675; 5,000/8 = 625, the lab uses 625); single item and sequential range
  cannot be helped by a split; burst up to 300 s; adaptive capacity removed over 99.99% of skew throttling; GAC with
  a central service and router token buckets; on-demand up to double the previous peak.
- AWS docs (read now): hash picks the partition; 3,000 RCU / 1,000 WCU per partition; capacity units (1 KB, 4 KB,
  half); burst five minutes; adaptive capacity can isolate a busy item; on-demand 4,000 writes / 12,000 reads for a new
  table, double the previous peak, throttling past double within 30 minutes, pre-warm; per-table quota 40,000; maximum
  throughput setting; four throttling reasons (KeyRange in both modes, ProvisionedThroughputExceeded); Local ignores
  provisioned throughput and has no partitions; GSIs updated asynchronously, table writes throttled by a slow GSI;
  Streams 24 hours, exactly once, per-item order; TTL deletes within a few days, no write units, service deletions.

## Removed claims

| Claim | Reason |
|---|---|
| A partition holds about 10 GB | not in the paper or the docs pages read; the text says the lab model uses 10 GB |
| Exactly three replicas, one per AZ | the paper and docs say "multiple" |
| Throttle answers HTTP 400 and changes nothing | not in the pages read |
| SDK retries a few times with back-off | not run here (the demo turns retries off) |
| B-tree on SSD, IAM caching in routers | cut for length; the paper supports B-tree, not needed |
| PITR 1 to 35 days, restore from S3 logs; global tables MREC/MRSC (GA June 2025) | cut for length; no source read now |
| Warm throughput cannot be lowered and costs money | no source read |
| Hot key experiment: 400,000 units still throttle 5,000; four keys drop to 0 | not run |

## Spoken lines of the video `dynamodb-partitions` that the new text no longer supports

1. "and holds about 10 GB": no source read now.
2. "When a partition nears 10 GB, it splits in two": the size is not sourced.
3. "It answers with HTTP 400 ... and changes nothing": not in the pages read.
4. "the AWS SDK, retries a few times, waiting longer before each try": not run, not sourced now.
5. "Picture a concert hall's box office ...": the lesson now uses the supermarket aisle (rule 7).
6. "Table write provisioned throughput exceeded": the docs name the reason `TableWriteProvisionedThroughputExceeded`
   under ProvisionedThroughputExceeded; the line is right in meaning, the text uses the docs' wording.
The paper example (3,200 / 3,600 / 6,000 / 5,000 -> 625), the 1,000 ceiling, the 40,000 quota and "Zero" for Local agree.

## Checks

- `python3 site/validate.py content/lessons/shard-08.json`: 0 errors, 1 warning (info).
- `figshot.cjs shard-08`: 0 problems.

## Not tested

- Anything on real DynamoDB (no AWS call was made): throttling, burst, adaptive capacity, on-demand growth, PITR.
- The demo against the port file (it hard-codes 8000).
- The lab stubs filled step by step; the page in the site build.
