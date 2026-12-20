# model-03 retrofit (format 2)

Key-value stores and DynamoDB basics. Title and id kept. Generator: `brief/gen/model03.py`. Minutes 70 (estimate: 3,719 words at 130/min, try 15, lab 5 steps x 3, quiz 5, drill 5, guess 1; no video).

## Parts (headings 1-4 kept; part 5 new)
1. DynamoDB is a hash map of small sorted maps. Figure: anatomy of one item collection. Claim: one pk holds a small map sorted by sk. Kind: anatomy (things with a name and a place in a key, no order of events, no numbers to compare). Not isometric: a key layout, not a place.
2. From a Kotlin class to an item: the Enhanced Client. no_figure: code part; the Compare section shows raw vs mapped put.
3. Storing a payment once when it arrives twice. Figure: sequence (order matters: put, put, fail, consistent read). Claim: the second put fails, so one worker writes. Replaces the old stepper.
4. Query, not Scan. Figure: bars of items read (5 / 20 / 2,000). Claim: a Scan reads 2,000 items for 20 payments. Kind: bars (one quantity across choices).
5. What an item costs (new: size, consistency, partition ceiling). Figure: bars of capacity units (1 / 50 / 100 / 400). Kind: bars.

## Runs (Apple M2 Max, DynamoDB Local 3.3.2, project model-03, port 55714, `down -v` done)
- ItemCollectionDemo: META, PAY 80911, PAY 81723, REFUND ref-12; GetItem META customerId C-77, EUR.
- ConditionalPutDemo: plain put twice -> 9900; conditional again -> ConditionalCheckFailedException; time-based key -> 2 payments.
- QueryCostDemo: A 5/5 0.5 CU; B 4 returned/20 read 0.5 CU; C 20/2000 20.0 CU.
- Raw curl with ReturnConsumedCapacity: small put 1.0 WCU; 399 KiB put 400.0; eventual GetItem 50.0, strong 100.0 (ProjectionExpression pk did not lower it); 400 KiB put -> ValidationException "Item size has exceeded the maximum allowed size"; failed conditional put -> ConditionalCheckFailedException.
- jshell, JDK 25.0.5: `Instant.parse("2026-11-07T10:15:03Z").toString()` prints no millis; it compares greater than "...03.120Z".
- Lab l03: solutionTest 7/7 pass, 3 runs in a row; stubs fail 7/7 with NotImplementedError.

## Sources read now (no run)
- Condition checked on the item of the full key (pk+sk): DynamoDB condition expressions page.
- TTL deletes within a few days, no WCU, expired items readable, epoch seconds: TTL page.
- 3,000 RCU / 1,000 WCU per partition; 4 KB read unit, 1 KB write unit; 20 KB = 5 units, 600 reads: bp-partition-key-design.
- GSI only eventually consistent: GSI page.
- Query 1 MB page before filter, LastEvaluatedKey; filter costs the same: filter expression page.
- ReturnValuesOnConditionCheckFailure ALL_OLD, no RCU: PutItem API reference (deeper).

## Lab changes
Demos `QueryCostDemo.kt`, `ConditionalPutDemo.kt`, `ItemCollectionDemo.kt` (and `l04/demo/DemoTable.kt`) read `DYNAMODB_ENDPOINT`, default `http://localhost:8000`, so they run on a non-default port. Learner default unchanged. Tests and solutions unchanged.

## Dropped from the old lesson (no run, no source)
- Stonebraker/Pavlo remark.
- "2,000 payments/s gives 173 million claims a day" figure.
- Old cloakroom analogy: replaced by the coffee counter of found-03 (retries = customers who order again), the course picture for retries.

## Video
None for model-03 in content/videos.json (dynamodb-partitions belongs to shard-08). No spoken lines to check.

## Not tested
Real AWS DynamoDB (partition splits, throttling, TTL timing, GSI lag): DynamoDB Local has no partitions. The ceiling numbers are from the docs only.
