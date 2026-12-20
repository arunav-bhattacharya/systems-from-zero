# model-04 retrofit (format 2)

DynamoDB single-table design and transactions. Title, id and part headings kept; heading 4 now says "does not" (lessoncheck refuses the contraction). Generator: `brief/gen/model04.py`. Minutes 65 (estimate: 3,365 words at 130/min, try 15, lab 15, quiz 5, drill 4, guess 1; no video).

## Parts and figures
1. Single-table design. Anatomy of the A-1001 collection, the BETWEEN run in the accent. Claim: PROFILE sorts after the newest payment, so one backward Query reads the screen. Kind: anatomy (named parts in a fixed key order, no events). Not isometric: a key layout, not a place.
2. GSIs. Bars of items held (13 / 9 / 7). Claim: an index holds only items with its key attributes. Kind: bars (one count across three stores). The copy picture is already model-02's compare figure, so not repeated.
3. Transactions. Sequence (order matters, as the brief asks): app -> DynamoDB -> items, debit check fails, TransactionCanceled, nothing written. Claim: one false condition cancels all five writes.
4. Cost and promises. Bars 5 vs 10 write units. Claim: a five-item transaction costs 10 units. Numbers are docs arithmetic, said in the caption (DynamoDB Local reports 2.0 per transaction).

## Runs (Apple M2 Max, DynamoDB Local 3.3.2, project model-04, port 55715, `down -v` done)
- AccountScreenDemo, IndexDemo, TransferDemo, ClientTokenDemo: outputs as printed in the try boxes (raw in scratch m04/).
- Raw requests: 100 actions OK; 101 -> "Member must have length less than or equal to 100"; same item twice -> "Transaction request cannot include multiple operations on one item"; cancelled 5-put transaction -> reasons [None x4, ConditionalCheckFailed]; GSI ConsistentRead -> "Consistent reads are not supported on global secondary indexes"; ConsumedCapacity 2.0 for 5 and for 100 puts.
- Lab l04: solutionTest 9/9 pass, 3 runs; stubs 8 of 9 fail with NotImplementedError, the given test passes.

## Sources read now (no run)
- Transactions docs: 100 actions, one account and Region, 4 MB; two underlying writes per item, also when cancelled; serializable vs read-committed list; SDK does not retry a cancelled transaction; TransactionConflict; client token 10 minutes and IdempotentParameterMismatch; GSIs and Streams get changes gradually; global tables only in the calling Region; BatchWriteItem can partly succeed; keep transactions small.
- GSI docs: 4+4 multi-attribute keys, left to right, no skip; sparse; asynchronous; one index write per indexed item.
- DeBrie: pre-join; "machine code" quote (he cites Forrest Brazeal); two cases against (new apps, GraphQL).

## Changes
- Worked example is now the three measured transfers and the solution's `when` (copied from the solution file). The old worked example (claim + payment in one transaction, code with no run) is reduced to two sentences in part 3 and a quiz question.
- Compare is now five requests vs one transaction (the PostgreSQL side had no run).
- Analogy: the filing cabinet drawer is the course's undo log, so it is dropped. Now the supermarket of model-01/02 (aisle = collection, stand by the door = GSI) plus its checkout: a declined card voids the basket = all or nothing. Breaks at cost.
- Dropped: "November 2025" date and the What's New source (the GSI docs carry the 4+4 rule now); the Dynamo vs DynamoDB aside (in model-01); flashcards and opening/closing (not in format 2); "availability zones / partition split" pointer (now only names the shard lesson).

## Lab
`l04/demo/DemoTable.kt` reads `DYNAMODB_ENDPOINT` (default `http://localhost:8000`). Tests and solutions unchanged.

## Video
None for model-04 in content/videos.json.

## Not tested
Real AWS: transaction cost (10 WCU), conflicts under load, GSI lag, Streams order, 4 MB limit. DynamoDB Local does not model them.
