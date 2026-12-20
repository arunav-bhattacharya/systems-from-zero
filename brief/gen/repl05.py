"""Lesson repl-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl05.py

The running example: the open card holds of the shop M-0042, written in two regions, `eu` (Frankfurt) and `us`
(Virginia), and the card payment pay-81723 in three regions. The data of the lab (labs/sim/src/main/kotlin/sfz/repl/l05)
and of the try boxes (PostgreSQL 18.7 servers in Docker, joined by logical replication). Each number and each output in
the text comes from a run on the test Mac or from a source that the text names. The runs are listed in
brief/retrofit/repl-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, bars, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def sh(title, src):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def kt_fun(path, name):
    """One top-level function of a Kotlin file, with its KDoc, read from disk."""
    lines = read(path).splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith(f"fun {name}("))
    while start > 0 and lines[start - 1].strip().startswith(("/**", "*", "*/")):
        start -= 1
    end = start
    while end < len(lines) and lines[end].strip() not in ("}",) and not (end > start and lines[end] == ""):
        end += 1
    body = "\n".join(lines[start:end + (1 if end < len(lines) and lines[end] == "}" else 0)])
    return {"lang": "kotlin", "title": f"{name} (the answer)", "src": body.rstrip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/repl/l05/demo"
SOL = f"{lab}/solution/kotlin/sfz/repl/l05/Conflicts.kt"
PG = "https://www.postgresql.org/docs/18/"
DDB = "https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/"

# ------------------------------------------------------------------ part 1
S0 = """Put a leader in each region when the users are far from one leader. Each leader confirms its own writes at once, and two regions can then change the same row.

The example is the shop M-0042 and its open card holds. A hold sets an amount aside on a card until the payment goes through. A card reader in Frankfurt adds a hold. With one leader in Virginia, the write crosses the Atlantic and back.

`FirstConflictDemo` puts numbers on it, with a one-way delay of 35 ms. The client in Frankfurt gets its OK after 70 ms. A transaction of four statements that each wait for an answer waits 280 ms. These are the numbers of the model, not a measured network.

So each region gets a leader: `eu` in Frankfurt and `us` in Virginia. Each leader confirms the writes of its own clients in 1 ms in the model. Each leader also sends its log of row changes to the other leader, and applies the log of the other leader as a follower does. That design is multi-leader replication.

The copy to the other region comes after the OK, so it is asynchronous. A leader that waits for the other region pays the 70 ms again, and a broken link then stops the writes in both regions.

Now the cost. At 0 ms, `eu` adds the hold `h-eu` and confirms it. At 10 ms, `us` adds `h-us` to its own copy and confirms it. Neither leader saw the write of the other. That is a write conflict: one row, with a write in each log that the other leader did not see.

The box makes the same conflict in two real PostgreSQL 18 servers. On the test Mac, after the link came back, `eu` read `{h-us}` and `us` read `{h-eu}`. Each server applied the change of the other over its own, so the two copies swapped. Each client got an OK, and no copy has both holds.

Next action: write the holds that you expect on each server after the link comes back, and then run the box."""

FIG0 = figure(
    "Two leaders confirm two holds, and one is lost",
    "The messages between the two leaders, from the top to the bottom. Times are in the model of `FirstConflictDemo`.",
    sequence(
        "Sequence with two leaders. eu commits hold h-eu at 0 ms and us commits hold h-us at 10 ms; each client gets OK. "
        "Then each leader sends its change to the other. us gets h-eu at 35 ms and eu gets h-us at 45 ms. Neither write saw "
        "the other, and last write wins keeps only h-us.",
        [("eu leader", "lilac"), ("us leader", "lilac")],
        [("note", 0, "0 ms: commits h-eu, OK", "mint"), ("note", 1, "10 ms: commits h-us, OK", "mint"),
         ("call", 0, 1, "h-eu arrives at 35 ms"), ("call", 1, 0, "h-us arrives at 45 ms"),
         ("note", 0, "last write wins keeps h-us", "acc", "h-eu is lost")]),
    sequence(
        "Sequence with two leaders. eu commits h-eu at 0 ms and us commits h-us at 10 ms. us gets h-eu at 35 ms and eu "
        "gets h-us at 45 ms. Last write wins keeps only h-us.",
        [("eu", "lilac"), ("us", "lilac")],
        [("note", 0, "0 ms: h-eu, OK", "mint"), ("note", 1, "10 ms: h-us, OK", "mint"),
         ("call", 0, 1, "h-eu at 35 ms"), ("call", 1, 0, "h-us at 45 ms"),
         ("note", 0, "keeps h-us", "acc", "h-eu is lost")], wide=False),
    "Output of `FirstConflictDemo` on the test Mac. The two PostgreSQL servers of the box swapped the holds in place of a choice.")

TRY0 = sh("two leaders in Docker", r"""
# two PostgreSQL 18 leaders, eu and us, on one Docker network
docker network create sfz-mm
for r in eu us; do
  docker run -d --name sfz-$r --network sfz-mm -e POSTGRES_PASSWORD=sfz \
    postgres:18 -c wal_level=logical -c track_commit_timestamp=on
done
sleep 6
for r in eu us; do
  docker exec sfz-$r psql -U postgres \
    -c "CREATE TABLE merchant_holds (merchant_id text PRIMARY KEY, holds text[] NOT NULL);" \
    -c "CREATE PUBLICATION holds_pub FOR TABLE merchant_holds;"
done
# each leader subscribes to the other, and asks only for changes that were written there
docker exec sfz-eu psql -U postgres -c "CREATE SUBSCRIPTION eu_from_us CONNECTION 'host=sfz-us user=postgres password=sfz' PUBLICATION holds_pub WITH (origin = none, copy_data = false);"
docker exec sfz-us psql -U postgres -c "CREATE SUBSCRIPTION us_from_eu CONNECTION 'host=sfz-eu user=postgres password=sfz' PUBLICATION holds_pub WITH (origin = none, copy_data = false);"
docker exec sfz-eu psql -U postgres -c "INSERT INTO merchant_holds VALUES ('M-0042', '{}');"

# cut the link, add one hold in each region, then heal the link
docker exec sfz-eu psql -U postgres -c "ALTER SUBSCRIPTION eu_from_us DISABLE;"
docker exec sfz-us psql -U postgres -c "ALTER SUBSCRIPTION us_from_eu DISABLE;"
docker exec sfz-eu psql -U postgres -c "UPDATE merchant_holds SET holds = array_append(holds, 'h-eu') WHERE merchant_id = 'M-0042';"
docker exec sfz-us psql -U postgres -c "UPDATE merchant_holds SET holds = array_append(holds, 'h-us') WHERE merchant_id = 'M-0042';"
docker exec sfz-eu psql -U postgres -c "ALTER SUBSCRIPTION eu_from_us ENABLE;"
docker exec sfz-us psql -U postgres -c "ALTER SUBSCRIPTION us_from_eu ENABLE;"
sleep 3
for r in eu us; do docker exec sfz-$r psql -U postgres -tAc "SELECT '$r', holds FROM merchant_holds;"; done
docker logs sfz-eu 2>&1 | grep conflict=
""")

# ------------------------------------------------------------------ part 2 (the video "multi-leader" sits here)
S1 = """Send each change straight to each other leader, and tag each change with its origin. A later change can still overtake an earlier one on a faster link.

With two leaders, each sends its log to the other. With three or more, the shape of the links is the topology. Three shapes are common:

1. A circle: each leader forwards to the next one, so a change hops round.
2. A star: one hub gets each change and forwards it to the others.
3. All to all: each leader sends to each other leader.

Forwarding makes a loop. If `us` forwards each change that it applies, the change of `eu` comes back to `eu`. So each change carries its origin: the leader where it was first written. In PostgreSQL, a subscription with `origin = none` asks only for changes with no origin, the local writes of that server. The boxes use it, so two servers can subscribe to each other.

A circle and a star stop when one node stops, so all to all is the usual choice. Its weakness: two links have two speeds.

The example is the payment pay-81723. The bank sets the money aside, and the payment is AUTHORIZED. Later the money moves, and it is CAPTURED.

In `OvertakeDemo`, `eu` inserts the payment at 0 ms. `us` gets the insert at 40 ms, and captures the payment at 45 ms. The link from `eu` to `ap` takes 150 ms, and the link from `us` to `ap` takes 30 ms. So `ap` gets the UPDATE at 75 ms, for a row that it does not have.

PostgreSQL 18 skips such an update: its docs list it as the conflict `update_missing`. The box pauses the link from `eu` to `ap` in three real servers. On the test Mac, `eu` and `us` read CAPTURED and `ap` read AUTHORIZED, for good. The log of `ap` said `conflict=update_missing`.

Timestamps do not fix it. In the demo, the clock of `us` runs 60 ms behind, so the capture gets the stamp -15, and each region keeps the insert. What works is to carry what each change saw. The capture says "I saw change 1 of `eu`", and `ap` holds it until it has that change. Then all three regions read CAPTURED.

Next action: guess what `ap` reads at the end, and then run the box."""

def fig1(wide):
    return sequence(
        "Sequence with three leaders. eu sends the INSERT AUTHORIZED to us, which gets it at 40 ms. us sends UPDATE CAPTURED "
        "at 45 ms to ap, which gets it at 75 ms and skips it, because it has no row. The INSERT from eu reaches ap at 150 ms, "
        "so ap reads AUTHORIZED and the others read CAPTURED.",
        [("eu", "lilac"), ("us", "lilac"), ("ap", "lilac")],
        [("call", 0, 1, ("INSERT AUTHORIZED, 40 ms", "INSERT, 40 ms")),
         ("note", 1, ("45 ms: UPDATE CAPTURED", "45 ms: CAPTURED"), "sky"),
         ("call", 1, 2, ("UPDATE, at 75 ms", "UPDATE, 75 ms")),
         ("note", 2, ("no row: update skipped", "no row: skip"), "acc"),
         ("call", 0, 2, ("INSERT AUTHORIZED, at 150 ms", "INSERT, 150 ms")),
         ("note", 2, ("reads AUTHORIZED for good", "AUTHORIZED"), "stone")], wide=wide)

FIG1 = figure(
    "The capture overtakes the insert; ap skips it",
    "The messages of the payment pay-81723 between three leaders, from the top to the bottom, with the delays of `OvertakeDemo`.",
    fig1(True), fig1(False),
    "Delays of the demo model. The three PostgreSQL 18 servers of the box gave the same end state, with `conflict=update_missing` in the log of `ap`.")

TRY1 = sh("a third leader, ap", r"""
# keep sfz-eu and sfz-us from the box above, and add ap
docker run -d --name sfz-ap --network sfz-mm -e POSTGRES_PASSWORD=sfz \
  postgres:18 -c wal_level=logical -c track_commit_timestamp=on
sleep 6
for r in eu us ap; do
  docker exec sfz-$r psql -U postgres \
    -c "CREATE TABLE payments (id text PRIMARY KEY, status text NOT NULL);" \
    -c "CREATE PUBLICATION pay_pub FOR TABLE payments;"
done
# all to all: each leader subscribes to each other leader
for a in eu us ap; do for b in eu us ap; do
  [ $a = $b ] || docker exec sfz-$a psql -U postgres -c "CREATE SUBSCRIPTION pay_${a}_from_$b CONNECTION 'host=sfz-$b user=postgres password=sfz' PUBLICATION pay_pub WITH (origin = none, copy_data = false);"
done; done

# make the link from eu to ap slow: pause it
docker exec sfz-ap psql -U postgres -c "ALTER SUBSCRIPTION pay_ap_from_eu DISABLE;"
docker exec sfz-eu psql -U postgres -c "INSERT INTO payments VALUES ('pay-81723', 'AUTHORIZED');"
sleep 1
docker exec sfz-us psql -U postgres -c "UPDATE payments SET status = 'CAPTURED' WHERE id = 'pay-81723';"
sleep 2
docker exec sfz-ap psql -U postgres -c "ALTER SUBSCRIPTION pay_ap_from_eu ENABLE;"
sleep 3
for r in eu us ap; do docker exec sfz-$r psql -U postgres -tAc "SELECT '$r', status FROM payments;"; done
docker logs sfz-ap 2>&1 | grep conflict=
""")

# ------------------------------------------------------------------ part 3
S2 = """Give each row a home region, and send each write of that row to its home leader. Then one leader orders the writes of the row, and nothing conflicts.

M-0042 has its home in `eu`. A reader in Virginia that adds a hold to M-0042 writes to the `eu` leader, and pays the round trip. Most shops sell near their home, so most writes stay local and fast.

The rule breaks when the home moves. `eu` fails and `us` takes the writes of M-0042, or the shop moves its business. During that change, two leaders write the same rows. Move a home only after the old leader stops writing it.

Some rules must see each write. A unique key is one, and a balance that must stay at 0 or above is another. Each leader checks the rule against its own copy, and both copies can pass.

The box shows the unique key. During a cut, `eu` and `us` each insert a row for the new shop M-0077. Each insert succeeds, and each client gets an OK. When the link comes back, PostgreSQL 18 reports `conflict=insert_exists` on both servers. On the test Mac, each apply worker stopped with an error and started again 5 seconds later, with the same error. Each later change in that link waits behind the bad insert until a person fixes it.

Ids need the same care. Two leaders that count from one sequence give the same number twice. Give each region its own range, or use random ids, such as UUIDs.

A balance has no fix of this kind. Two regions each approve 600 against a balance of 1,000, and each region is right about its own copy. Keep both, and the rule breaks. Drop one, and a confirmed payment disappears. Such a write must go to one place that orders it: the home leader of the account.

Next action: run the box, and read the error in the log of `us`."""

def panel(home):
    def draw(s, x, y):
        s.card(x + 10, y + 6, 130, 40, "eu leader", "acc" if home else "lilac")
        s.card(x + 180, y + 6, 130, 40, "us leader", "stone" if home else "lilac")
        s.card(x + 10, y + 108, 130, 40, "Frankfurt app", "sky")
        s.card(x + 180, y + 108, 130, 40, "Virginia app", "sky")
        s.line(x + 75, y + 104, x + 75, y + 52, "ln", True)
        if home:
            s.line(x + 230, y + 104, x + 112, y + 52, "ln", True)
            s.text(x + 160, y + 172, "one writer for M-0042", "cap mute")
        else:
            s.line(x + 245, y + 104, x + 245, y + 52, "ln", True)
            s.text(x + 160, y + 172, "two writers: a conflict", "cap mute")
    return draw

L2 = ("Two versions of two writes to the holds of M-0042. With no home region, the Frankfurt client writes to the eu "
      "leader and the Virginia client writes to the us leader, so two leaders write one row. With eu as the home of M-0042, "
      "both clients write to the eu leader, so one leader orders the writes.")
FIG2 = figure(
    "A home region gives each row one writer",
    "Where two clients send a write to the holds of M-0042. An arrow is one write.",
    compare(L2, 184, ("No home region", panel(False)), ("Home region eu", panel(True))),
    compare(L2, 184, ("No home region", panel(False)), ("Home region eu", panel(True)), wide=False),
    "The Virginia client pays one round trip to `eu`. The rule breaks while the home moves to another region.")

TRY2 = sh("two inserts of one key", r"""
# keep sfz-eu and sfz-us from the first box
docker exec sfz-eu psql -U postgres -c "ALTER SUBSCRIPTION eu_from_us DISABLE;"
docker exec sfz-us psql -U postgres -c "ALTER SUBSCRIPTION us_from_eu DISABLE;"
docker exec sfz-eu psql -U postgres -c "INSERT INTO merchant_holds VALUES ('M-0077', '{h-eu}');"
docker exec sfz-us psql -U postgres -c "INSERT INTO merchant_holds VALUES ('M-0077', '{h-us}');"
docker exec sfz-eu psql -U postgres -c "ALTER SUBSCRIPTION eu_from_us ENABLE;"
docker exec sfz-us psql -U postgres -c "ALTER SUBSCRIPTION us_from_eu ENABLE;"
sleep 8
docker exec sfz-us psql -U postgres -c "SELECT subname, apply_error_count, confl_insert_exists FROM pg_stat_subscription_stats WHERE subname = 'us_from_eu';"
docker logs sfz-us 2>&1 | grep -A2 conflict=insert_exists | head -3

# remove the three servers and the network
docker rm -f sfz-eu sfz-us sfz-ap
docker network rm sfz-mm
""")

# ------------------------------------------------------------------ part 4
S3 = """Last write wins keeps the version with the higher timestamp and drops the other one with no error. Keep both versions when each confirmed write must survive.

Last write wins is the usual default. Each change carries a timestamp, and each leader keeps the higher one, so the leaders agree. DynamoDB global tables do this for each item in their default mode. The loss grows with traffic: the more often two regions write one row within the copy delay, the more writes disappear.

The lab measures it. `ContentionDemo` runs two regions that add holds to M-0042 by read, add, write back. Each write reaches the other region 20 to 80 ms later. With seed 42, 600 confirmed writes lost this share of their holds:

| Mean gap between writes in a region | Lost with last write wins | Lost with the detector |
|---|---|---|
| 5,000 ms | 6 (1.0%) | 0 |
| 300 ms | 75 (12.5%) | 0 |
| 50 ms | 231 (38.5%) | 0 |
| 10 ms | 330 (55.0%) | 0 |

The seeds 7 and 1 gave 0.7% and 0.8% at 5,000 ms and 51.0% and 46.7% at 10 ms. The model has no clock skew. A skewed clock adds loss: the lab test with a clock 200 ms behind loses a write that saw each earlier write.

The other way is to keep both. Each write records the ids of the writes that its leader knew, its `seen` set. A leader that gets a write it cannot order against its own keeps both versions, called siblings. The reader merges them. Holds are only added, so the union of all siblings is a correct merge, and the detector lost 0 holds at each rate.

The price shows in the lab test: one write carried more than 590 ids. The lesson on version vectors keeps one counter for each leader in place of each id. A delete is harder, because a union brings a removed item back. CRDTs, in the same lesson, fix that.

Two writes are concurrent when neither leader saw the other write, also when the clocks say that they were an hour apart.

Next action: run `ContentionDemo` with two seeds, and compare the loss at 300 ms."""

ROWS = [("5,000 ms apart", 1.0, "1.0%", "peach"), ("1,000 ms apart", 3.8, "3.8%", "peach"),
        ("300 ms apart", 12.5, "12.5%", "peach"), ("100 ms apart", 26.3, "26.3%", "peach"),
        ("50 ms apart", 38.5, "38.5%", "peach"), ("10 ms apart", 55.0, "55.0%", "peach")]
L3 = ("Bars: the share of 600 confirmed holds that last write wins lost, by the mean gap between writes in each region. "
      "5,000 ms: 1.0%. 1,000 ms: 3.8%. 300 ms: 12.5%. 100 ms: 26.3%. 50 ms: 38.5%. 10 ms: 55.0%. The detector lost none.")
FIG3 = figure(
    "Last write wins loses more as writes come closer",
    "The share of 600 confirmed holds that last write wins lost, by the mean gap between writes in each region.",
    bars(ROWS, 60, L3, 2), bars(ROWS, 60, L3, 2, wide=False),
    "`ContentionDemo` on the test Mac, seed 42, copy delay 20 to 80 ms. The detector lost 0 holds at each gap.")

# ------------------------------------------------------------------ part 5
S4 = """Ask two questions of a multi-region product. How many places take a write for one row? Does a write wait for another region?

| | A write waits for another region | A write does not wait |
|---|---|---|
| One writer for each row | CockroachDB | Aurora Global Database |
| Many writers for each row | DynamoDB MRSC, MySQL Group Replication | DynamoDB MREC, PostgreSQL logical replication both ways |

Aurora Global Database has one primary region that takes writes and up to 10 read-only secondary regions. The AWS guide says that the copy has "latency typically under a second". A planned switchover loses no data.

CockroachDB copies each range of rows with Raft. Its docs say that the leaseholder is "the only node that can serve reads or propose writes". A table `REGIONAL BY ROW` keeps the home region of each row in a hidden `crdb_region` column: the home region of this lesson, inside the database.

DynamoDB global tables choose a mode, and the mode cannot change in place. MREC, the default, copies "typically within a second or less", and the last writer wins for the whole item. A conditional write checks only the local copy, and a transaction is atomic only in its own Region. MRSC copies each write to at least one other Region before it returns. It needs exactly three Regions, and it has no TTL, no local secondary indexes and no transactions. A write to an item that another Region changes fails with `ReplicatedWriteConflictException`.

MySQL Group Replication takes writes on up to 9 servers in multi-primary mode. When two transactions change one row, the transaction that the group orders first commits, and the manual calls this "a distributed first commit wins rule".

The box runs a toy model of the two DynamoDB modes, from the rules of the docs. One checkout has one idempotency key and a retry in the other Region. MREC charged the card 2 times, and MRSC 1 time. The timings are made up.

For money, give each row one writer at a time: a home region, or a product that waits for agreement. Keep last write wins for data where a lost write costs nothing, such as the display name of a shop.

Next action: write the two answers for the database of your own service."""

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-05",
 "format": 2,
 "title": "Many leaders: geo-distribution and write conflicts",
 "minutes": 70,
 "goal": "By the end, you can make two PostgreSQL leaders conflict and read the conflict in the log. You can also choose a home region, last write wins or siblings for a row. Then you can sort multi-region products by who writes a row.",
 "before": [
  {"id": "repl-01", "idea": "A leader takes each write, puts it in order in its log, and sends the log to its followers."},
  {"id": "repl-02", "idea": "A logical log sends the changed rows, so another server can apply them to its own copy."}
 ],
 "warmup": {
  "q": "Two PostgreSQL 18 leaders copy each other with logical replication. During a cut, `eu` adds the hold `h-eu` to one row and `us` adds `h-us` to the same row. The link comes back. What does each server read?",
  "options": ["Each server reads both holds, because PostgreSQL merges the two arrays",
              "Each server reads the hold of the other server",
              "The two servers read `h-us`, because its commit was later",
              "Replication stops with an error until a person fixes the row"],
  "answer": 1,
  "why": "On the test Mac, `eu` read `{h-us}` and `us` read `{h-eu}`. PostgreSQL 18 applies the remote update over the local row, and logs `conflict=update_origin_differs`. Each server did the same thing, so the two copies swapped."
 },
 "sections": [
  {"h": "A leader in each region", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Logical replication conflicts", "url": PG + "logical-replication-conflicts.html", "kind": "docs"}],
   "try": {"title": "Make two leaders conflict", "minutes": 6,
    "steps": ["Start Docker. Run the first part of the box: two servers, one table, two subscriptions.",
              "Write the holds that you expect on each server after the cut.",
              "Run the second part of the box: the cut, one hold in each region, the heal.",
              "Read the two rows and the conflict line of the log."],
    "code": TRY0,
    "expect": "Each server reads the hold of the other:\n\n```text\neu|{h-us}\nus|{h-eu}\n```\n\nThe log of `eu` has `LOG:  conflict detected on relation \"public.merchant_holds\": conflict=update_origin_differs`. Its DETAIL line shows the local row `{h-eu}` and the remote row `{h-us}`. Your times and transaction numbers can be different."}},
  {"h": "How logs travel, and the overtake", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: CREATE SUBSCRIPTION (origin)", "url": PG + "sql-createsubscription.html", "kind": "docs"}],
   "try": {"title": "Let the capture overtake the insert", "minutes": 5,
    "steps": ["Keep the two servers of the box above. Run the setup of `ap` and of the six subscriptions.",
              "Guess what `ap` reads at the end.",
              "Run the rest of the box: the pause, the insert, the capture, the resume.",
              "Read the three rows and the log of `ap`."],
    "code": TRY1,
    "expect": "```text\neu|CAPTURED\nus|CAPTURED\nap|AUTHORIZED\n```\n\nThe log of `ap` has `LOG:  conflict detected on relation \"public.payments\": conflict=update_missing` and `DETAIL:  Could not find the row to be updated.` No message is left to repair the row. To see the model with the three rules (skip, timestamps, hold), run `./gradlew :sim:demo -Pmain=sfz.repl.l05.demo.OvertakeDemoKt`."}},
  {"h": "Avoid conflicts with a home region", "body": S2, "figure": FIG2,
   "try": {"title": "Insert one key in two regions", "minutes": 4,
    "steps": ["Keep `sfz-eu` and `sfz-us`. Run the cut and the two inserts of M-0077.",
              "Heal the link, wait 8 seconds, and read the statistics of the subscription.",
              "Read the error in the log, then remove the servers."],
    "code": TRY2,
    "expect": "```text\n subname    | apply_error_count | confl_insert_exists\n------------+-------------------+---------------------\n us_from_eu |                 2 |                   2\n```\n\nThe log says `ERROR:  conflict detected on relation \"public.merchant_holds\": conflict=insert_exists`, with `Key (merchant_id)=(M-0077)`. The worker tries again each 5 seconds, so your counts can be higher. `eu` keeps `{h-eu}` and `us` keeps `{h-us}`."}},
  {"h": "Last write wins, or keep both", "body": S3, "figure": FIG3,
   "refs": [{"title": "DynamoDB: Multi-Region eventual consistency (MREC)", "url": DDB + "global-tables-mrec.html", "kind": "docs"}],
   "try": {"title": "Count the lost holds", "minutes": 3,
    "steps": ["Read the KDoc of `ContentionDemo.kt`.",
              "Run it from the `labs` folder with the command of the box.",
              "Run it again with `-Pargs='7'`, and compare the line for 300 ms."],
    "code": kt(f"{D}/ContentionDemo.kt", "sfz.repl.l05.demo.ContentionDemoKt"),
    "expect": "```text\n600 acknowledged writes (300 per region), lag 20 to 80 ms, seed 42\nmean gap between writes   last write wins lost   detector lost\n     5,000 ms per region       6  ( 1.0%)             0\n     1,000 ms per region      23  ( 3.8%)             0\n       300 ms per region      75  (12.5%)             0\n       100 ms per region     158  (26.3%)             0\n        50 ms per region     231  (38.5%)             0\n        10 ms per region     330  (55.0%)             0\n```\n\nWith seed 7, the line for 300 ms says 73 (12.2%). The same seed always gives the same numbers."}},
  {"h": "Multi-region products: who writes a row", "body": S4,
   "no_figure": "Five products with the same two properties are a table, and the part gives that table.",
   "refs": [{"title": "DynamoDB: Multi-Region strong consistency (MRSC)", "url": DDB + "global-tables-mrsc.html", "kind": "docs"},
            {"title": "Using Amazon Aurora Global Database", "url": "https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html", "kind": "docs"},
            {"title": "CockroachDB: Replication layer", "url": "https://docs.cockroachlabs.com/docs/stable/architecture/replication-layer", "kind": "docs"},
            {"title": "CockroachDB: Table localities", "url": "https://docs.cockroachlabs.com/docs/stable/table-localities", "kind": "docs"},
            {"title": "MySQL 8.4: Group Replication summary", "url": "https://dev.mysql.com/doc/refman/8.4/en/group-replication-summary.html", "kind": "docs"}],
   "try": {"title": "Retry one checkout in two modes", "minutes": 3,
    "steps": ["Read `IdempotencyDemo.kt`: a toy model of the rules of MREC and MRSC.",
              "Guess how many times each mode charges the card.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/IdempotencyDemo.kt", "sfz.repl.l05.demo.IdempotencyDemoKt"),
    "expect": "```text\n-- MREC (eventual): the condition is checked against the local Region's copy --\nt=0    eu condition passes, card charged (charge #1)\nt=200  us condition passes, card charged (charge #2)\nt=900  both copies converge on one item: us-result\ncharges: 2 for one checkout\n\n-- MRSC (strong): writes replicate synchronously; a racing write fails --\nt=0    eu condition passes, card charged (charge #1), write returns at t=250\nt=200  us ReplicatedWriteConflictException: item is being modified in another Region\nt=300  us ConditionalCheckFailed: replay the stored result\ncharges: 1 for one checkout\n```\n\nThe model has no network and no SDK. It shows the rules, not the speed of DynamoDB."}}
 ],
 "analogy": "Two branches of one café each keep a copy of the café notebook, and each branch is a leader. A branch writes a new line in its own copy at once. Later it phones its new lines to the other branch: the call carries the log. Two branches that change the same line before either call have a conflict. The picture breaks at the merge: a person who reads two notebooks sees both lines, but a database writes one line over the other.",
 "in_your_world": "You meet multi-leader replication in a service with users on two continents, in DynamoDB global tables, and in each app that works offline. Ask which region owns each row before you turn on a second writer. An idempotency key in a table with last write wins and local condition checks can let one retry charge a card two times. In PostgreSQL, watch `pg_stat_subscription_stats`: a count above 0 in a `confl_` column is a conflict that the server settled without your code.",
 "mistake": "The usual mistake is to treat two leaders that copy each other as one database in two places. Each leader checks its unique keys and its balance rules against its own copy. So two regions can each approve a write that breaks the rule. No error comes back to either client. Send each write that a rule guards to the home leader of that row, or to a product that waits for agreement.",
 "worked": {
  "title": "Order four writes by what they saw",
  "steps": [
   {"say": "Write the four writes of M-0042 with their `seen` sets. The timestamps are the clocks of the regions.", "lang": "text",
    "code": "eu:1   ts 0       seen {}\nus:1   ts 3600000 seen {}\neu:2   ts 5000    seen {eu:1}\nus:2   ts 5001    seen {eu:1, eu:2, us:1}"},
   {"say": "Apply the rule of `order` to each pair: an id in the `seen` set of the other write means BEFORE. No id on either side means CONCURRENT.", "lang": "text",
    "code": "eu:1 and us:1   neither id in the other set   CONCURRENT  (an hour apart by the clock)\neu:2 and us:2   eu:2 in seen of us:2          BEFORE      (1 ms apart, no conflict)\neu:1 and eu:2   eu:1 in seen of eu:2          BEFORE"},
   {"say": "Apply each write to a region with the detector. A concurrent pair stays as two siblings, and a write that saw both siblings replaces them.", "lang": "text",
    "code": "[eu:1]          + us:1  -> [eu:1, us:1]   conflict\n[eu:1, us:1]    + us:2  -> [us:2]         us:2 saw both\nread [us:2]     -> the holds of us:2, which include each earlier hold"}
  ]
 },
 "lab": {
  "title": "Two regions, last write wins, and a conflict detector",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l05/Conflicts.kt", f"{lab}/main/kotlin/sfz/repl/l05/Regions.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 11 tests failed.",
   "Read `Regions.kt`, which is given. `simulate` runs the regions on a virtual clock, with a random delay for each message.",
   "In `Conflicts.kt`, write `lastWriteWins` from its KDoc: the higher timestamp wins, and the region name breaks a tie.",
   "Write `order` from the `seen` sets alone. Do not read the timestamps.",
   "Write `applyDetecting` from its KDoc. Run the tests: all 11 pass, also the jqwik property with 2 to 4 regions."
  ],
  "hints": [
   "`compareValuesBy(a, b, Write::timestamp, Write::region)` compares by timestamp, then by region name.",
   "`order` is a `when` with four branches: SAME first, then `a.id in b.seen`, then `b.id in a.seen`, then CONCURRENT.",
   "In `applyDetecting`, keep `current.filter { order(it, incoming) == Order.CONCURRENT }`, and add `incoming` at the end."
  ],
  "done_when": "All 11 tests in `ConflictsTest` pass."
 },
 "drill": {
  "title": "Write the order of two writes",
  "minutes": 5,
  "prompt": "Close the lab. Write `order(a, b)` from memory: SAME, BEFORE, AFTER or CONCURRENT, from the ids and the `seen` sets only. Then compare it with the answer.",
  "answer": kt_fun(SOL, "order")
 },
 "recap": [
  "A leader in each region confirms local writes at once, and two regions can then change one row: a write conflict.",
  "Each change carries its origin, so all-to-all links do not loop, and a later change can still overtake an earlier one.",
  "A home region gives each row one writer; a unique key or a balance rule needs that one writer.",
  "Last write wins drops a confirmed write with no error, more as writes come closer; siblings keep both and the reader merges.",
  "Sort a multi-region product by how many places write one row and whether a write waits for another region."
 ],
 "quiz": [
  {"q": "A team adds a second PostgreSQL leader in Singapore with logical replication both ways. Payment ids come from one sequence on each server. What occurs?",
   "options": ["Each server gives new ids in its own range", "PostgreSQL merges the two sequences into one",
               "Two servers give the same id, and the insert conflicts", "Logical replication sends each nextval to the other server"],
   "answer": 2,
   "why": "Each server counts from its own copy of the sequence, so both give the next number. When the rows meet, PostgreSQL 18 reports `insert_exists` and the apply worker stops with an error. Give each region its own range, or use random ids."},
  {"q": "A subscription is made without `origin = none`, on two servers that subscribe to each other. What is the risk?",
   "options": ["A change comes back to the server that wrote it", "The subscription copies no data at all",
               "Each update is skipped as `update_missing`", "The two servers need a third server as a hub"],
   "answer": 0,
   "why": "The default `origin = any` sends each change, also the changes that the server got from the other server. So a change of `eu` goes to `us` and back. `origin = none` asks only for local writes, as the PostgreSQL 18 docs of CREATE SUBSCRIPTION say."},
  {"q": "A DynamoDB global table in MREC stores idempotency keys. A checkout times out in one Region and the client retries the same key in another Region 200 ms later. What can occur?",
   "options": ["The second put fails with `ReplicatedWriteConflictException`", "DynamoDB rejects the retry because the key is global",
               "The retry waits until the first Region copies the key", "Both conditional puts pass, and the card is charged two times"],
   "answer": 3,
   "why": "In MREC, a conditional write checks only the local copy, and the copy to the other Region is asynchronous. The toy model of the docs charged 2 times. `ReplicatedWriteConflictException` belongs to MRSC."},
  {"q": "With last write wins, the clock of `eu` runs 200 ms behind. `us` writes, and `eu` writes 100 ms later after it saw the write of `us`. What does the lab test show?",
   "options": ["The write of `eu` wins, because it saw the write of `us`", "The write of `eu` is lost, although it saw each earlier write",
               "The two writes stay as siblings", "The regions end with two different values"],
   "answer": 1,
   "why": "The write of `eu` carries the stamp -100 and the write of `us` carries 0, so last write wins keeps the older write. The detector orders by `seen` and keeps the write of `eu`. The regions agree in both cases.",
   "from": "repl-03"},
  {"q": "Two regions each approve a payment of 600 against one account with a balance of 1,000, during the copy delay. Which fix keeps the rule?",
   "options": ["Keep both writes as siblings, and merge them on read", "Let the last write win, so one payment stays",
               "Send each write of the account to its home region", "Copy the writes faster between the regions"],
   "answer": 2,
   "why": "A merge keeps both payments and breaks the rule. Last write wins drops a payment that the customer was told was approved. A faster copy makes the window small, not zero. Only one place that orders each write of the account keeps the rule."}
 ],
 "terms": [
  {"term": "Multi-leader replication", "plain": "Two or more leaders that each take writes and apply the logs of the others."},
  {"term": "Write conflict", "plain": "One row with a write in each of two logs, where neither leader saw the other write."},
  {"term": "Topology", "plain": "The shape of the links between leaders: a circle, a star, or all to all."},
  {"term": "Origin", "plain": "The leader where a change was first written; a leader does not send back a change of another origin."},
  {"term": "Home region", "plain": "The one region whose leader takes each write of a row."},
  {"term": "Last write wins", "plain": "Keep the version with the higher timestamp, and drop the other one with no error."},
  {"term": "Siblings", "plain": "Two concurrent versions of one row that a leader keeps until a reader merges them."}
 ],
 "explain_back": {
  "prompt": "A teammate wants a second PostgreSQL leader in Frankfurt, with logical replication both ways, for the payments table. Explain what the second leader gives, what can go wrong, and what you suggest.",
  "answer": "The second leader confirms the writes of European clients without the round trip to Virginia. Each leader checks its own copy, so two regions can change one payment row, and PostgreSQL then applies the remote change over the local one, which can swap the two copies. Two inserts of one key stop replication with an error until a person fixes them. I suggest a home region for each account, with each write of the account sent to its home leader, and last write wins only for data such as display names."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the PostgreSQL 18 page on logical replication conflicts. It lists each kind of conflict and the action of the apply worker. `insert_exists` gives an error, `update_origin_differs` applies the remote change, and `update_missing` is a skip. The two `origin_differs` kinds need `track_commit_timestamp` on the subscriber.\n\nThe lesson on local-first software puts a leader on each device, so a laptop on a train is a region that is two hours behind. The lesson on concurrent writes replaces the `seen` sets of the lab with version vectors, and adds CRDTs for data with deletes."
 },
 "sources": [
  {"title": "PostgreSQL 18: Logical replication conflicts", "url": PG + "logical-replication-conflicts.html"},
  {"title": "PostgreSQL 18: CREATE SUBSCRIPTION", "url": PG + "sql-createsubscription.html"},
  {"title": "DynamoDB: How global tables work", "url": DDB + "V2globaltables_HowItWorks.html"},
  {"title": "Using Amazon Aurora Global Database", "url": "https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database.html"},
  {"title": "MySQL 8.4: Group Replication limitations", "url": "https://dev.mysql.com/doc/refman/8.4/en/group-replication-limitations.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/repl05_stage.py)
from repl05_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/repl-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
