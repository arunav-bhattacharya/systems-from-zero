"""Lesson shard-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/shard08.py

The running example: the payments and ledger tables, on DynamoDB Local 3.3.2 (labs/env/dynamodb.yml) and in the lab
model PartitionModel.kt. Real DynamoDB cannot run here: each fact about it comes from the paper of Elhemali and others
(USENIX ATC 2022) or from the AWS docs, read now, and the text says so. See brief/retrofit/shard-08.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
DOC = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/"
PAPER = "https://www.usenix.org/system/files/atc22-elhemali.pdf"
E = "--endpoint-url http://localhost:8000"


def kt(path):
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


DEMO = f"{lab}/demo/kotlin/sfz/shard/l08/demo/LocalNeverThrottlesDemo.kt"
SOLUTION = f"{lab}/solution/kotlin/sfz/shard/l08/PartitionModel.kt"

# ------------------------------------------------------------------ part 1
S0 = """A write to DynamoDB goes to a request router, which finds the partition of the key. The leader replica of that partition answers once a quorum of replicas has the write on disk. You never see these machines: AWS runs them. This part follows the paper of Elhemali and others (USENIX ATC 2022), read now.

1. The request router checks who sent the request, then looks up the partition of the key. It reads the routing data from a metadata service. The paper calls the in-memory store of that data MemDS.
2. DynamoDB hashes the partition key, such as `ACCT#A-1001`, and each partition owns one unbroken range of the hash values. The AWS docs say the same: the output of the hash function picks the partition.
3. Each partition has replicas in different Availability Zones, separate data centres in one Region. The replicas form a replication group that elects a leader with Multi-Paxos.
4. Only the leader takes writes. It writes a log record, sends it to its peers, and acknowledges the write once a quorum stores it on disk.
5. A strongly consistent read goes to the leader. An eventually consistent read, the default, can go to any replica, so it can miss a write that just finished.

A capacity unit is the price of one request. The AWS docs define them. One write unit pays for each 1 KB written. One read unit pays for a strong read of up to 4 KB, and half a unit for an eventual read.

DynamoDB Local reports the same units. On the test Mac, a small item cost 1.0 to write, 1.0 to read strongly and 0.5 to read eventually. An item of about 1.5 KB cost 2.0 to write. An item of about 5 KB cost 5.0 to write and 2.0 to read strongly.

Next action: run the box, and guess the cost of each read before you look."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: the app, a request router, the leader replica of the partition and a peer replica. "
        "The app sends PutItem. The router checks the caller, hashes the key and sends the write to the leader. The leader "
        "writes a log record and sends it to its peer. The peer persists it and acknowledges. With a quorum, the leader "
        "answers the router, and the router answers the app.",
        [("app", "sky"), ("router", "stone"), (("leader replica", "leader"), "lilac"), (("peer replica", "peer"), "lilac")],
        [("call", 0, 1, ("PutItem ACCT#A-1001", "PutItem")),
         ("note", 1, ("check caller, hash key", "hash key"), "stone"),
         ("call", 1, 2, ("write to its partition", "write")),
         ("call", 2, 3, ("log record", "log")),
         ("reply", 3, 2, ("persisted", "on disk")),
         ("note", 2, ("quorum: acknowledge", "quorum"), "acc"),
         ("reply", 2, 1, "OK"),
         ("reply", 1, 0, ("OK, 1.0 write unit", "OK"))], wide=wide)

FIG0 = figure(
    "A write is confirmed once a quorum has it",
    "One `PutItem`, from the top to the bottom. The leader stands for the replication group of the partition.",
    fig0(True), fig0(False),
    "The order comes from the paper of Elhemali and others; the group has more peers than the one drawn. The 1.0 unit is the cost that DynamoDB Local reported.")

TRY0 = sh("in a new terminal, from the labs folder", f"""
docker compose -f env/dynamodb.yml up -d
export AWS_ACCESS_KEY_ID=sfz AWS_SECRET_ACCESS_KEY=sfz AWS_REGION=us-east-1 AWS_PAGER=""
aws dynamodb create-table {E} \\
  --table-name ledger \\
  --attribute-definitions AttributeName=pk,AttributeType=S AttributeName=sk,AttributeType=S \\
  --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \\
  --billing-mode PROVISIONED \\
  --provisioned-throughput ReadCapacityUnits=12000,WriteCapacityUnits=3200 \\
  --query 'TableDescription.{{status: TableStatus, rcu: ProvisionedThroughput.ReadCapacityUnits, wcu: ProvisionedThroughput.WriteCapacityUnits}}'
aws dynamodb put-item {E} --table-name ledger \\
  --item '{{"pk": {{"S": "ACCT#A-1001"}}, "sk": {{"S": "LEDGER#2026-11-07T10:15:03.120Z#pay-81723"}}, "amountMinor": {{"N": "-4250"}}}}' \\
  --return-consumed-capacity TOTAL --query 'ConsumedCapacity.CapacityUnits'
aws dynamodb get-item {E} --table-name ledger \\
  --key '{{"pk": {{"S": "ACCT#A-1001"}}, "sk": {{"S": "LEDGER#2026-11-07T10:15:03.120Z#pay-81723"}}}}' \\
  --consistent-read --return-consumed-capacity TOTAL --query '[Item.amountMinor.N, ConsumedCapacity.CapacityUnits]' --output text
aws dynamodb get-item {E} --table-name ledger \\
  --key '{{"pk": {{"S": "ACCT#A-1001"}}, "sk": {{"S": "LEDGER#2026-11-07T10:15:03.120Z#pay-81723"}}}}' \\
  --no-consistent-read --return-consumed-capacity TOTAL --query '[Item.amountMinor.N, ConsumedCapacity.CapacityUnits]' --output text
""")

# ------------------------------------------------------------------ part 2 (the video "dynamodb-partitions" sits here)
S1 = """Each partition serves at most 3,000 read units and 1,000 write units a second, so a table with more capacity has more partitions. The AWS docs give that ceiling. A partition splits in two, and it never merges.

The paper names three causes of a split:

1. Provisioned capacity. A new table gets enough partitions for its units, and each partition gets an equal share.
2. Size. A partition that grows too big splits in two. The paper and the docs read now give no size; the lab model uses 10 GB.
3. Traffic. A partition that stays busy splits for consumption, at a point that the paper says it chooses from the keys it saw.

The paper gives the example of the first cause. 3,200 write units need 4 partitions of 800. At 3,600, each share becomes 900. At 6,000, a share of 1,500 passes the ceiling, so each partition splits: 8 of 750. Back at 5,000, the table keeps 8 partitions, at 625 each. The paper prints 675 there; 5,000 divided by 8 is 625, and the lab uses 625.

A split cannot help two patterns, and the paper names both: one item that takes the traffic, and a key range written in order. The running total of the shop `M-0042` is one item. At 1,500 updates a second, about 500 a second are refused, however much capacity the table has.

That refusal is a throttle. The AWS docs list four reasons. A reason with `KeyRangeThroughputExceeded`, such as `TableWriteKeyRangeThroughputExceeded`, means a hot partition, and it occurs in both capacity modes. A reason with `ProvisionedThroughputExceeded` means the table or index used its provisioned units. More capacity fixes only the second.

DynamoDB Local cannot show any of this. The AWS docs say that it ignores provisioned throughput, and it has no partitions.

Next action: run the demo of the box, and guess how many of the 1,000 writes are throttled."""

SPLIT = [("3,200 WCU: 4 of", 800, "800", "lilac"), ("3,600 WCU: 4 of", 900, "900", "lilac"),
         ("6,000 WCU: 8 of", 750, "750", "lilac"), ("5,000 WCU: 8 of", 625, "625", "lilac")]
def fig1(wide):
    return bars(SPLIT, 1000, "Bars of the write units of each partition: 3,200 units give 4 partitions of 800; 3,600 give 4 of 900; "
                "6,000 give 8 of 750 after a split; 5,000 keep 8 partitions of 625. The ceiling of a partition is 1,000.",
                2, wide=wide, ref=(1000, "ceiling 1,000"))

FIG1 = figure(
    "Past 1,000 per partition, each partition splits",
    "The share of each partition as the provisioned write units change, in the example of the paper.",
    fig1(True), fig1(False),
    "From the paper of Elhemali and others; the lab test `the paper's example` checks each number. The paper prints 675 for the last row.")

TRY1 = {"lang": "kotlin", "title": "LocalNeverThrottlesDemo.kt", "src": read(DEMO), "file": DEMO,
        "run": "./gradlew :nosql:demo -Pmain=sfz.shard.l08.demo.LocalNeverThrottlesDemoKt"}

# ------------------------------------------------------------------ part 3
S2 = """Choose on-demand when you cannot forecast the traffic, and provisioned when the traffic is steady and you want the lower price. In both modes, the partition ceiling stays.

In provisioned mode, you set the read and write units of the table. The AWS docs give an example of uneven traffic: 400 write units over 4 partitions, 100 each. The fourth partition gets 150 writes a second, and the others 50. In the first design, the fourth partition refused 50 a second, and the table used less than its 400.

Three fixes came in order, from the paper and the docs:

1. Burst capacity. The docs say that DynamoDB keeps up to 300 seconds of unused capacity. A partition that ran at 50 of its 100 for five minutes saved 15,000 units, enough for 150 a second for 300 more seconds.
2. Adaptive capacity. A hot partition gets the unused units of the table, inside the total of the table and the partition maximum. The paper says that it removed over 99.99% of the throttling from skewed access. The docs add that it can move a busy item to a partition of its own.
3. Global admission control. The paper says that a central service tracks the tokens of each table, and each router keeps a local bucket.

In on-demand mode, you set nothing and pay for each request. The docs say that a new table takes up to 4,000 writes and 12,000 reads a second. After that, it takes up to double the previous peak at once. Past double within 30 minutes, you can be throttled. The default quota is 40,000 units of each for each table, and you can set a lower maximum.

DynamoDB Local accepts each setting and enforces none. On the test Mac, it switched a table to on-demand and back to provisioned at once, and it lowered the units with 0 decreases counted.

Next action: run the box, and guess what Local does with the switch."""

UNEVEN = [("partition 1", 50, "50", "lilac"), ("partition 2", 50, "50", "lilac"),
          ("partition 3", 50, "50", "lilac"), ("partition 4", 150, "150 asked", "lilac")]
def fig2(wide):
    return bars(UNEVEN, 200, "Bars of the writes a second that each of four partitions gets: 50, 50, 50 and 150. Each partition "
                "has a share of 100 of the 400 write units, so the fourth one is over its share while the table is under its total.",
                3, wide=wide, ref=(100, "share 100"))

FIG2 = figure(
    "One partition over its share, not the table",
    "Writes a second on each partition of a table with 400 write units, 100 for each partition.",
    fig2(True), fig2(False),
    "The example of the AWS docs. The lab test `without adaptive capacity` gives 50 throttled on partition 4; with adaptive capacity, 0.")

TRY2 = sh("in the same terminal", f"""
aws dynamodb create-table {E} --table-name caps \\
  --attribute-definitions AttributeName=pk,AttributeType=S --key-schema AttributeName=pk,KeyType=HASH \\
  --billing-mode PROVISIONED --provisioned-throughput ReadCapacityUnits=1200,WriteCapacityUnits=400 \\
  --query 'TableDescription.ProvisionedThroughput.{{rcu: ReadCapacityUnits, wcu: WriteCapacityUnits}}'
aws dynamodb update-table {E} --table-name caps --billing-mode PAY_PER_REQUEST \\
  --query 'TableDescription.{{mode: BillingModeSummary.BillingMode, rcu: ProvisionedThroughput.ReadCapacityUnits}}'
aws dynamodb update-table {E} --table-name caps --billing-mode PROVISIONED \\
  --provisioned-throughput ReadCapacityUnits=1200,WriteCapacityUnits=400 \\
  --query 'TableDescription.BillingModeSummary.BillingMode'
aws dynamodb update-table {E} --table-name caps \\
  --provisioned-throughput ReadCapacityUnits=100,WriteCapacityUnits=50 \\
  --query 'TableDescription.ProvisionedThroughput.{{rcu: ReadCapacityUnits, wcu: WriteCapacityUnits, decreases: NumberOfDecreasesToday}}'
""")

# ------------------------------------------------------------------ part 4
S3 = """A global secondary index and a stream get each write after the partition confirms it. So an index can lag, and a slow index can throttle the table.

A global secondary index (GSI) is a second copy of the items, arranged by another attribute, such as `paymentId`. It has partitions and ceilings of its own. The AWS docs say that DynamoDB updates it asynchronously, so it answers only eventually consistent reads. On the test Mac, a query on the index with `--consistent-read` failed with `Consistent reads are not supported on global secondary indexes`.

Each index that holds an item costs a write when the item changes. On the test Mac, the insert of a payment cost 1.0 unit on the table and 1.0 on the index `byPayment`. Its update to SETTLED cost the same.

The docs also warn about back-pressure. If a GSI has too little write capacity, the writes to the table are throttled. A hot index key does the same: `merchantId` with `M-0042`, or `status` with three values.

DynamoDB Streams is the change log of a table. The docs say that it keeps each change for up to 24 hours, and each record appears exactly once. The records of one item come in the order of its changes. On the test Mac, the stream gave `INSERT` with no old status and `AUTHORIZED` new, then `MODIFY` from `AUTHORIZED` to `SETTLED`.

TTL deletes items after the time in an attribute that you name. The docs say that the deletes come within a few days, cost no write units, and reach the stream as service deletions. Until then, a read still sees the item.

Next action: run the box, and guess the cost of the update on the index."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: the app, the table partition, the GSI byPayment and the stream. The app writes a payment. "
        "The partition confirms it to the app. After that, the partition sends the change to the index and a record to the "
        "stream. A consistent read on the index fails.",
        [("app", "sky"), (("table partition", "table"), "lilac"), (("GSI byPayment", "GSI"), "lilac"), ("stream", "stone")],
        [("call", 0, 1, ("PutItem pay-81723", "PutItem")),
         ("reply", 1, 0, ("OK: table 1.0, index 1.0", "OK")),
         ("call*", 1, 2, ("later: update the index", "later")),
         ("call", 1, 3, ("INSERT record", "INSERT")),
         ("call", 0, 2, ("consistent read", "consistent")),
         ("reply", 2, 0, ("not supported", "refused"))], wide=wide)

FIG3 = figure(
    "Index and stream get the write after the OK",
    "One write and the copies that follow it, from the top to the bottom.",
    fig3(True), fig3(False),
    "The costs and the refusal come from DynamoDB Local on the test Mac. That the index update is asynchronous comes from the AWS docs on GSIs.")

TRY3 = sh("in the same terminal", f"""
aws dynamodb create-table {E} --table-name pay-demo \\
  --attribute-definitions AttributeName=pk,AttributeType=S AttributeName=sk,AttributeType=S AttributeName=paymentId,AttributeType=S \\
  --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \\
  --billing-mode PAY_PER_REQUEST \\
  --global-secondary-indexes 'IndexName=byPayment,KeySchema=[{{AttributeName=paymentId,KeyType=HASH}}],Projection={{ProjectionType=ALL}}' \\
  --stream-specification StreamEnabled=true,StreamViewType=NEW_AND_OLD_IMAGES \\
  --query 'TableDescription.TableStatus'
aws dynamodb put-item {E} --table-name pay-demo \\
  --item '{{"pk": {{"S": "ACCT#A-1001"}}, "sk": {{"S": "PAY#2026-11-07T10:15:03.120Z#pay-81723"}}, "paymentId": {{"S": "pay-81723"}}, "status": {{"S": "AUTHORIZED"}}}}' \\
  --return-consumed-capacity INDEXES --query 'ConsumedCapacity.{{table: Table.CapacityUnits, index: GlobalSecondaryIndexes.byPayment.CapacityUnits}}'
aws dynamodb update-item {E} --table-name pay-demo \\
  --key '{{"pk": {{"S": "ACCT#A-1001"}}, "sk": {{"S": "PAY#2026-11-07T10:15:03.120Z#pay-81723"}}}}' \\
  --update-expression 'SET #s = :settled' --expression-attribute-names '{{"#s": "status"}}' \\
  --expression-attribute-values '{{":settled": {{"S": "SETTLED"}}}}' \\
  --return-consumed-capacity INDEXES --query 'ConsumedCapacity.{{table: Table.CapacityUnits, index: GlobalSecondaryIndexes.byPayment.CapacityUnits}}'
aws dynamodb query {E} --table-name pay-demo --index-name byPayment \\
  --key-condition-expression 'paymentId = :p' --expression-attribute-values '{{":p": {{"S": "pay-81723"}}}}' \\
  --query 'Items[].status.S' --output text
aws dynamodb query {E} --table-name pay-demo --index-name byPayment \\
  --key-condition-expression 'paymentId = :p' --expression-attribute-values '{{":p": {{"S": "pay-81723"}}}}' \\
  --consistent-read
ARN=$(aws dynamodb describe-table {E} --table-name pay-demo --query Table.LatestStreamArn --output text)
SHARD=$(aws dynamodbstreams describe-stream {E} --stream-arn "$ARN" --query 'StreamDescription.Shards[0].ShardId' --output text)
IT=$(aws dynamodbstreams get-shard-iterator {E} --stream-arn "$ARN" --shard-id "$SHARD" --shard-iterator-type TRIM_HORIZON --query ShardIterator --output text)
aws dynamodbstreams get-records {E} --shard-iterator "$IT" \\
  --query 'Records[].[eventName, dynamodb.OldImage.status.S, dynamodb.NewImage.status.S]' --output text
""")

# ------------------------------------------------------------------ part 5
S4 = """Create the payments table with on-demand capacity, a cap on its throughput, two indexes, a stream and deletion protection. Then turn on TTL and point-in-time recovery with calls of their own.

| Setting | Value | Why |
|---|---|---|
| `--key-schema` | `pk` HASH, `sk` RANGE | `pk` spreads the accounts over partitions, `sk` orders the items of one account |
| `--billing-mode` | `PAY_PER_REQUEST` | on-demand: the busiest day is many times the quietest night |
| `--on-demand-throughput` | 24,000 reads, 8,000 writes | a cap, so a runaway retry loop is throttled, not billed |
| `--global-secondary-indexes` | `byPayment`, `byMerchant` | lookups without the account; each costs a write per item |
| `--stream-specification` | `NEW_AND_OLD_IMAGES` | another program can copy each change |
| `--deletion-protection-enabled` | on | `delete-table` fails until someone turns it off |

Only the key attributes are declared. Each other attribute is up to each item.

The box adds `--warm-throughput`, the load that a new table can take at once. The AWS docs on on-demand mode advise to pre-warm a table before a big jump. On the test Mac, DynamoDB Local accepted the setting and returned `warm: null`: it does not keep it.

DynamoDB Local also shows two limits of a laptop test. `update-time-to-live` worked. `update-continuous-backups`, the call for point-in-time recovery, failed with `UnknownOperationException`. The last command proves deletion protection: `delete-table` failed with `Resource cannot be deleted as it is currently protected against deletion`.

Keep these settings in a file of your infrastructure tool, such as Terraform, so that a review sees each change.

Next action: run the box, and guess which of the three last calls fail on Local."""

TRY4 = sh("in the same terminal", f"""
aws dynamodb create-table {E} \\
  --table-name payments \\
  --attribute-definitions \\
      AttributeName=pk,AttributeType=S AttributeName=sk,AttributeType=S \\
      AttributeName=paymentId,AttributeType=S AttributeName=merchantId,AttributeType=S \\
      AttributeName=status,AttributeType=S AttributeName=createdAt,AttributeType=S \\
  --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \\
  --billing-mode PAY_PER_REQUEST \\
  --on-demand-throughput MaxReadRequestUnits=24000,MaxWriteRequestUnits=8000 \\
  --warm-throughput ReadUnitsPerSecond=24000,WriteUnitsPerSecond=8000 \\
  --global-secondary-indexes '[
      {{"IndexName": "byPayment", "Projection": {{"ProjectionType": "ALL"}},
       "KeySchema": [{{"AttributeName": "paymentId", "KeyType": "HASH"}}, {{"AttributeName": "sk", "KeyType": "RANGE"}}]}},
      {{"IndexName": "byMerchant", "Projection": {{"ProjectionType": "ALL"}},
       "KeySchema": [{{"AttributeName": "merchantId", "KeyType": "HASH"}},
                     {{"AttributeName": "status", "KeyType": "RANGE"}}, {{"AttributeName": "createdAt", "KeyType": "RANGE"}}]}}]' \\
  --stream-specification StreamEnabled=true,StreamViewType=NEW_AND_OLD_IMAGES \\
  --deletion-protection-enabled \\
  --query 'TableDescription.{{status: TableStatus, billing: BillingModeSummary.BillingMode, max: OnDemandThroughput, warm: WarmThroughput, indexes: GlobalSecondaryIndexes[].IndexName, stream: StreamSpecification.StreamViewType, protected: DeletionProtectionEnabled}}'
aws dynamodb update-time-to-live {E} --table-name payments \\
  --time-to-live-specification Enabled=true,AttributeName=expiresAt
aws dynamodb update-continuous-backups {E} --table-name payments \\
  --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true,RecoveryPeriodInDays=35
aws dynamodb delete-table {E} --table-name payments
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "shard-08",
 "format": 2,
 "title": "DynamoDB under the hood: partitions, routers and capacity",
 "minutes": 65,
 "goal": "By the end, you can follow one DynamoDB write from a router to a quorum of replicas. You can explain the ceiling of a partition and its splits, and read a throttling reason. You can choose a capacity mode and set up a payments table.",
 "before": [
  {"id": "model-02", "idea": "A DynamoDB item has a partition key that picks its partition and a sort key that orders the items of one partition."},
  {"id": "shard-03", "idea": "A hash of the key picks a range, and one hot key stays on one node, however many nodes there are."},
  {"id": "repl-01", "idea": "A leader takes the writes and confirms each one when a majority has it."}
 ],
 "warmup": {
  "q": "A payments table may take 40,000 writes a second and uses 6,000. The running total of one shop gets 1,500 updates a second. What happens?",
  "options": ["Each update succeeds, because the table has room", "About 500 a second are throttled",
              "DynamoDB splits the item over two partitions", "The updates queue and all succeed later"],
  "answer": 1,
  "why": "One item lives in one partition, and a partition serves at most 1,000 write units a second, as the AWS docs say. The lab test `one hot key throttles above 1,000 WCU` gives 5,000 throttled in ten seconds, in both modes."
 },
 "sections": [
  {"h": "One write: router, leader, quorum", "body": S0, "figure": FIG0,
   "refs": [{"title": "Elhemali and others: Amazon DynamoDB (USENIX ATC 2022)", "url": PAPER, "kind": "read"},
            {"title": "AWS: Partitions and data distribution", "url": DOC + "HowItWorks.Partitions.html", "kind": "docs"},
            {"title": "AWS: Read and write operations", "url": DOC + "read-write-operations.html", "kind": "docs"}],
   "try": {"title": "Read the cost of each request", "minutes": 5,
    "steps": ["From the `labs` folder, start DynamoDB Local: `docker compose -f env/dynamodb.yml up -d`.",
              "Open a new terminal, so that your real AWS settings stay untouched.",
              "Run the box. Each command names `--endpoint-url http://localhost:8000`, so nothing goes to AWS.",
              "Guess the cost of each read before you look."],
    "code": TRY0,
    "expect": "```text\n{\n    \"status\": \"ACTIVE\",\n    \"rcu\": 12000,\n    \"wcu\": 3200\n}\n1.0\n-4250\t1.0\n-4250\t0.5\n```\n\nThe write cost 1.0 unit, the strong read 1.0 and the eventually consistent read 0.5. Local creates the table at once with any numbers: it ignores provisioned throughput."}},
  {"h": "Each partition has a ceiling", "body": S1, "figure": FIG1,
   "refs": [{"title": "AWS: Partition key design", "url": DOC + "bp-partition-key-design.html", "kind": "docs"},
            {"title": "AWS: Troubleshooting throttling", "url": DOC + "TroubleshootingThrottling.html", "kind": "docs"},
            {"title": "AWS: DynamoDB Local usage notes", "url": DOC + "DynamoDBLocal.UsageNotes.html", "kind": "docs"}],
   "try": {"title": "Overload a table of 1 write unit", "minutes": 4,
    "steps": ["With DynamoDB Local still on, read `LocalNeverThrottlesDemo.kt`. It turns off the retries of the SDK.",
              "Guess how many of the 1,000 writes from eight threads are throttled.",
              "Run it from the `labs` folder: `./gradlew :nosql:demo -Pmain=sfz.shard.l08.demo.LocalNeverThrottlesDemoKt`."],
    "code": TRY1,
    "expect": "```text\nprovisioned: 1 RCU, 1 WCU\nwrote 1,000 items in 0.6 s, about 1,729 a second\nwrite units consumed: 1,000.0\nthrottled: 0\n```\n\nThree runs on the test Mac took 0.6, 0.4 and 0.4 seconds; the rate depends on your machine, the 0 does not. The AWS docs describe real DynamoDB: it admits the provisioned rate plus saved burst, and throttles the rest. To test how your code handles a throttle, use the lab model."}},
  {"h": "Provisioned or on-demand capacity", "body": S2, "figure": FIG2,
   "refs": [{"title": "AWS: Burst and adaptive capacity", "url": DOC + "burst-adaptive-capacity.html", "kind": "docs"},
            {"title": "AWS: On-demand capacity mode", "url": DOC + "on-demand-capacity-mode.html", "kind": "docs"},
            {"title": "AWS: Service quotas", "url": DOC + "ServiceQuotas.html", "kind": "docs"}],
   "try": {"title": "Switch the capacity mode on Local", "minutes": 3,
    "steps": ["Run the box. It creates a table of 400 write units, switches it to on-demand and back, then lowers it.",
              "Guess what Local counts as decreases."],
    "code": TRY2,
    "expect": "```text\n{\n    \"rcu\": 1200,\n    \"wcu\": 400\n}\n{\n    \"mode\": \"PAY_PER_REQUEST\",\n    \"rcu\": 0\n}\n\"PROVISIONED\"\n{\n    \"rcu\": 100,\n    \"wcu\": 50,\n    \"decreases\": 0\n}\n```\n\nLocal accepts each change and enforces none of them. On real DynamoDB, check the limits on mode switches and decreases in the AWS docs before you plan them."}},
  {"h": "Indexes and streams follow the write", "body": S3, "figure": FIG3,
   "refs": [{"title": "AWS: Global secondary indexes", "url": DOC + "GSI.html", "kind": "docs"},
            {"title": "AWS: DynamoDB Streams", "url": DOC + "Streams.html", "kind": "docs"},
            {"title": "AWS: Time to Live", "url": DOC + "TTL.html", "kind": "docs"}],
   "try": {"title": "Count the index writes, read the stream", "minutes": 5,
    "steps": ["Run the box. It makes a table with the index `byPayment` and a stream.",
              "Guess the cost of the update on the index.",
              "Read the error of the consistent query, then the two stream records."],
    "code": TRY3,
    "expect": "```text\n\"ACTIVE\"\n{\n    \"table\": 1.0,\n    \"index\": 1.0\n}\n{\n    \"table\": 1.0,\n    \"index\": 1.0\n}\nSETTLED\n\naws: [ERROR]: An error occurred (ValidationException) when calling the Query operation: Consistent reads are not supported on global secondary indexes\nINSERT\tNone\tAUTHORIZED\nMODIFY\tAUTHORIZED\tSETTLED\n```\n\nThe update changed `status`, an attribute that the index projects, so the index paid a write too."}},
  {"h": "Create the payments table", "body": S4,
   "no_figure": "Six settings with the same three properties (name, value, reason): the part gives them as a table.",
   "refs": [{"title": "AWS CLI: create-table", "url": "https://docs.aws.amazon.com/cli/latest/reference/dynamodb/create-table.html", "kind": "docs"},
            {"title": "AWS: On-demand capacity mode", "url": DOC + "on-demand-capacity-mode.html", "kind": "docs"}],
   "try": {"title": "Run the real create-table on Local", "minutes": 4,
    "steps": ["Run the box. Guess which of the last three calls fail.",
              "Read the reply of `create-table`, setting by setting.",
              "Stop Local when you are done: `docker compose -f env/dynamodb.yml down -v`."],
    "code": TRY4,
    "expect": "```text\n{\n    \"status\": \"ACTIVE\",\n    \"billing\": \"PAY_PER_REQUEST\",\n    \"max\": {\n        \"MaxReadRequestUnits\": 24000,\n        \"MaxWriteRequestUnits\": 8000\n    },\n    \"warm\": null,\n    \"indexes\": [\n        \"byPayment\",\n        \"byMerchant\"\n    ],\n    \"stream\": \"NEW_AND_OLD_IMAGES\",\n    \"protected\": true\n}\n{\n    \"TimeToLiveSpecification\": {\n        \"Enabled\": true,\n        \"AttributeName\": \"expiresAt\"\n    }\n}\n\naws: [ERROR]: An error occurred (UnknownOperationException) when calling the UpdateContinuousBackups operation: An unknown operation was requested.\n\naws: [ERROR]: An error occurred (ValidationException) when calling the DeleteTable operation: Resource cannot be deleted as it is currently protected against deletion. Disable deletion protection first.\n```"}}
 ],
 "analogy": "Picture the supermarket aisles of the lessons on data modelling: the partition key picks the aisle, and the sort key orders the shelf. DynamoDB gives each aisle one shelf stacker who can serve so many customers a second. A crowded aisle gets cut in two, with a stacker for each half. One product that everybody wants stays on one shelf in one aisle, and its queue stays long. The picture breaks at the copies: each aisle of DynamoDB exists in several buildings at once.",
 "in_your_world": "You meet this when a DynamoDB table throttles during a sale while its CloudWatch graph shows spare capacity. Read the throttling reason in the exception first. A `KeyRange` reason needs a better key, such as a counter spread over several items. A `ProvisionedThroughputExceeded` reason needs more units or on-demand mode.",
 "mistake": "The usual mistake is to raise the capacity of the table for a hot partition. The table gets more units, and the one hot item still has 1,000 write units a second. Read the reason before you change the capacity, and spread a hot item over several keys.",
 "compare": {
  "title": "The same jobs in a MongoDB sharded cluster and in DynamoDB",
  "head": ["Job", "MongoDB sharded cluster", "DynamoDB"],
  "rows": [
   ["Find the shard of a key", "`mongos` reads the map from the config servers", "a request router reads the partition map"],
   ["Split data", "chunks split; the balancer moves ranges", "partitions split for capacity, size or traffic; never merge"],
   ["Copies", "each shard is a replica set", "each partition is a replication group with Multi-Paxos"],
   ["Hot key", "a jumbo chunk that cannot move", "one partition at its ceiling of 1,000 write units"],
   ["Who runs it", "you", "AWS; you choose the key and the capacity"]
  ],
  "note": "The MongoDB column comes from Running MongoDB: replica sets, sharding and the balancer; the DynamoDB column from the paper and the AWS docs."
 },
 "worked": {
  "title": "Size a provisioned table by hand",
  "steps": [
   {"say": "Take 3,200 write units and 12,000 read units. Count the partitions for each, at 1,000 and 3,000 for each partition.", "lang": "text",
    "code": "writes: ceil(3,200 / 1,000) = 4\nreads:  ceil(12,000 / 3,000) = 4\npartitions = max(4, 4) = 4"},
   {"say": "Raise the writes to 6,000. A share of 1,500 passes the ceiling, so each partition splits in two.", "lang": "text",
    "code": "6,000 / 4 = 1,500 > 1,000  ->  8 partitions of 750"},
   {"say": "Lower the writes to 5,000. Partitions never merge, so the table keeps 8.", "lang": "text",
    "code": "5,000 / 8 = 625 for each partition"}
  ]
 },
 "lab": {
  "title": "Build a model of partitions and capacity",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/shard/l08/PartitionModel.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.shard.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 11 failed.",
   "Write `Partitions.forNewTable` and `Partitions.afterSplits`. The three tests of partition counts pass, with the example of the paper.",
   "Write `ProvisionedTable.serve` in the order of its comment: share, adaptive capacity, burst, save, throttle.",
   "Write `OnDemandTable.serve`. The on-demand tests pass: a new table admits 4,000 of 6,000 writes.",
   "Run the tests again. On the test Mac, the solution passed all 11."
  ],
  "hints": [
   "`afterSplits` doubles the current count until it is at least the count needed.",
   "In `serve`, add up the demand of each partition with `partitionOf` before you admit anything.",
   "Adaptive capacity gives the unused units of the table to partitions that want more, lowest partition number first."
  ],
  "done_when": "All 11 tests in `PartitionModelTest` pass."
 },
 "drill": {
  "title": "Write ProvisionedTable.serve from memory",
  "minutes": 5,
  "prompt": "Close the lab and write `ProvisionedTable.serve`. Admit each partition up to its share. Lend the unused units of the table, then spend burst. Save what each partition left unused, and throttle the rest. Then compare with the answer.",
  "answer": kt(SOLUTION)
 },
 "recap": [
  "A request router finds the partition of a key, and the leader of its replication group confirms a write once a quorum has it.",
  "A write unit pays for 1 KB written, and a read unit for a strong read of up to 4 KB, or two eventual reads.",
  "Each partition serves at most 1,000 write units and 3,000 read units a second; partitions split and never merge.",
  "One hot item stays in one partition, so a `KeyRange` throttle needs a better key, not more capacity.",
  "Burst, adaptive capacity and on-demand mode lend spare capacity, inside the partition ceiling.",
  "A GSI and a stream get each write after the OK, so an index lags and a slow index throttles the table."
 ],
 "quiz": [
  {"q": "A provisioned table is created at 3,200 write units, raised to 6,000, then lowered to 5,000. How many partitions does it have, and what is the share of each?",
   "options": ["4 partitions of 1,250", "5 partitions of 1,000", "8 partitions of 625", "6 partitions of about 833"],
   "answer": 2,
   "why": "At 6,000, a share of 1,500 passes the ceiling of 1,000, so the 4 partitions split into 8. Partitions never merge, so at 5,000 each of the 8 gets 625."},
  {"q": "A table throttles writes with the reason `TableWriteKeyRangeThroughputExceeded`, while it uses a third of its units. What helps?",
   "options": ["Spread the hot item over several keys", "Double the provisioned write units",
               "Switch to on-demand mode", "Turn off adaptive capacity"],
   "answer": 0,
   "why": "A `KeyRange` reason means one partition passed its own limit, in both capacity modes, as the AWS docs say. More units for the table do not raise the ceiling of one partition."},
  {"q": "In the lab, a table of 1 write unit on DynamoDB Local gets 1,000 writes from eight threads. How many are throttled?",
   "options": ["About 999", "About 700, after the burst", "0", "1,000"],
   "answer": 2,
   "why": "The AWS docs say that DynamoDB Local ignores provisioned throughput. On the test Mac, three runs gave 0 throttled each time."},
  {"q": "An on-demand table has a previous peak of 10,000 writes a second. A launch sends 50,000 a second at once. What occurs?",
   "options": ["All 50,000 are admitted", "Up to about 20,000 at once, and throttles above that",
               "Exactly 4,000, as for a new table", "The table refuses each write until the next day"],
   "answer": 1,
   "why": "The AWS docs say that on-demand mode takes up to double the previous peak at once. Past double within 30 minutes, you can be throttled. Pre-warm the table before a known launch."},
  {"q": "In Running MongoDB, a shop with a fifth of all payments made a jumbo chunk. What is the same limit in DynamoDB?",
   "options": ["A partition of more than 10 GB", "One item at the ceiling of one partition",
               "A GSI with too few units", "A stream shard that is full"],
   "answer": 1,
   "why": "In both systems, the documents or items with one key value stay in one place. MongoDB cannot move the chunk; DynamoDB cannot split the item, so it stays at 1,000 write units a second.",
   "from": "shard-07"}
 ],
 "terms": [
  {"term": "Partition", "plain": "One range of the hash values of the partition key, stored and served as a unit, with replicas in several Availability Zones."},
  {"term": "Request router", "plain": "The front service that checks the caller, finds the partition of the key and sends the request to it."},
  {"term": "Write unit (WCU)", "plain": "The price of one write of up to 1 KB."},
  {"term": "Read unit (RCU)", "plain": "The price of one strongly consistent read of up to 4 KB, or two eventually consistent reads."},
  {"term": "Throttle", "plain": "A refusal of a request because a partition, an index or the table has no capacity left."},
  {"term": "Adaptive capacity", "plain": "DynamoDB lends the unused units of a table to a busy partition, up to the partition maximum."},
  {"term": "On-demand mode", "plain": "A capacity mode with nothing to set: you pay for each request, and the table takes up to double its previous peak at once."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The table has 40,000 write units and we use 6,000, so the throttles must be a bug in DynamoDB.\" Explain what you check and why.",
  "answer": "I read the throttling reason in the exception. A `KeyRange` reason means one partition is at its own ceiling of 1,000 write units a second. One item, such as the running total of one shop, always lives in one partition, so the spare units of the table cannot reach it. The fix is a better key: spread that item over several keys. Only a `ProvisionedThroughputExceeded` reason asks for more units."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read sections 3 and 4 of the paper of Elhemali and others: the architecture, then the journey from provisioned to on-demand tables. Then read the AWS page on GSI write throttling and back-pressure.\n\nIn the lab, change the hot key test: spread `MERCH#M-0042#TOTAL` over four keys, and count the throttled writes."
 },
 "sources": [
  {"title": "Elhemali and others: Amazon DynamoDB: A Scalable, Predictably Performant, and Fully Managed NoSQL Database Service (USENIX ATC 2022)", "url": PAPER},
  {"title": "AWS: Partition key design", "url": DOC + "bp-partition-key-design.html"},
  {"title": "AWS: Burst and adaptive capacity", "url": DOC + "burst-adaptive-capacity.html"},
  {"title": "AWS: On-demand capacity mode", "url": DOC + "on-demand-capacity-mode.html"},
  {"title": "AWS: Troubleshooting throttling", "url": DOC + "TroubleshootingThrottling.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/shard08_stage.py)
from shard08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/shard-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
