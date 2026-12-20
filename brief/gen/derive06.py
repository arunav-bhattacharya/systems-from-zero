"""Lesson derive-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive06.py

The running example: the payments company and its customers. A fraud model flags card payments, an automated rule holds
payouts, and one customer, `cust-017`, asks to be erased from an event log that never changes (labs/sim, package
sfz.derive.l06). The Kafka box ran on Apache Kafka 4.4.0 (env/kafka.yml). The law parts give facts only with a source
that was read for this redo, and they are not legal advice. The runs and the sources are listed in
brief/retrofit/derive-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/derive/l06/demo/"
KEYS_SOLUTION = f"{lab}/solution/kotlin/sfz/derive/l06/Keys.kt"
PROPUBLICA = "https://www.propublica.org/article/machine-bias-risk-assessments-in-criminal-sentencing"
UBER = "https://edpb.europa.eu/news/dutch-dpa-fines-uber-eur-824-990-000-for-unlawful-automated-decision-making-and-insufficient_en"
EDPB = "https://www.edpb.europa.eu/system/files/2026-02/edpb_cef-report_2025_right-to-erasure_en.pdf"
ORRICK = "https://www.orrick.com/en/Insights/2026/07/EU-AI-Act-Update-Digital-Omnibus-Finalizes-8-Compliance-Changes"
GDPR = "https://gdpr-info.eu/"
KAFKA = "https://kafka.apache.org/44/configuration/topic-configs/"

# ------------------------------------------------------------------ part 1
S0 = """Measure the error rate of a model for each group, because a model that never sees the group can still treat two groups differently. An input that stands in for the group carries it in.

A model learns a rule from past records, and the records hold past decisions, not the truth. ProPublica followed more than 7,000 people arrested in Broward County, Florida, who had a COMPAS risk score. Take the people with no new crime within two years. Of them, 44.9% of Black defendants had a higher-risk label, against 23.5% of white defendants. Not measured; source: ProPublica, 2016.

The fairness demo builds the same mechanism with a fraud model. It is invented to show one mechanism: 20,000 card payments, 30% from neighbourhood B, and real fraud at 1% in each group. The model flags the riskiest 5%. Model A adds a postcode risk score to a behaviour score. The postcode score comes from past investigations, which checked the postcodes of B more often. Model B uses behaviour only.

On the test Mac, with the same output in three runs:

- Model A flagged 2.3% of the honest customers in A, and 8.3% of the honest customers in B.
- Model B flagged 4.0% and 4.3%.
- Model A caught 186 of 211 frauds, and model B caught 188.

A flag on an honest payment is a false positive. Neither model sees the group, and model A still sends 3.6 times as many false alarms to honest customers in B. The postcode is a proxy: an input that stands in for something else.

You see the gap only if you know the group of each customer for the check. That group is itself sensitive data, so keep it apart from the model and limit who reads it.

A model also changes the data of the next model. More flags in one area bring more investigations there, more recorded fraud there, and a higher postcode score. That is a feedback loop.

Next action: run the fairness demo, and predict which model treats the two groups differently."""

def fig0(wide):
    rows = [(("model A, group A", "A: group A"), 2.3, "2.3%", "stone"), (("model A, group B", "A: group B"), 8.3, "8.3%", "stone"),
            (("model B, group A", "B: group A"), 4.0, "4.0%", "mint"), (("model B, group B", "B: group B"), 4.3, "4.3%", "mint")]
    rows = [(n[0] if wide else n[1], v, t, h) for n, v, t, h in rows]
    return bars(rows, 9, "Bars: the false-positive rate of honest customers. Model A, with the postcode score, flags 2.3% in "
                "group A and 8.3% in group B. Model B, behaviour only, flags 4.0% and 4.3%.", 1, wide=wide)

FIG0 = figure(
    "The postcode model flags honest B customers most",
    "The share of honest customers that each model flags, by group, in percent.",
    fig0(True), fig0(False),
    "`FairnessDemo` on the test Mac, fixed seed, the same output in three runs. The data is invented to show the mechanism.")

# ------------------------------------------------------------------ part 2
S1 = """Record each automated decision with its inputs, and give the person a way to reach somebody who can overturn it. A decision that software makes still needs a person who answers for it.

The GDPR is the EU law on personal data. Its Article 22(1) gives a person the right not to be subject to a decision based solely on automated processing. That covers decisions with legal or similarly significant effects. Where such a decision is allowed, Article 22(3) asks for safeguards. The person can get human intervention, give their own point of view and contest the decision. Not measured; source: the GDPR text.

The Dutch data protection authority fined Uber €824,990,000. It found that Uber made fully automated decisions about drivers from 2018 to 2022. Accounts were deactivated for suspected fraud or low ratings, drivers lost income, and Uber did not inform them enough. Uber appealed, and there is no final court decision. Not measured; source: EDPB news, 8 October 2026.

For a data system, the safeguards become three pieces of work:

1. A decision record: the inputs, the model version, the score, the reason and the request ID of each decision.
2. A review queue, staffed by people who can overturn a decision.
3. A contest path: the person sees why, contests the decision and corrects the data that it used.

The record is the same tool as the audit of the lesson "Trust, but verify: audits, checksums and silent corruption". A reviewer who has the inputs and the model version can rebuild the decision and see if a wrong input caused it. A reviewer with only the final score can only guess.

Next action: write the fields of a decision record for an automatic hold on the payout of a shop."""

def fig1(wide):
    return sequence(
        "Sequence: the model holds the payout of a shop and writes inputs, model version and reason to the decision log. The "
        "shop contests. The reviewer reads the record from the log, finds a wrong input and releases the payout.",
        [("Model", "mint"), (("Decision log", "Log"), "lilac"), ("Reviewer", "sky"), ("Shop", "peach")],
        [("call", 0, 3, ("hold payout", "hold")), ("call", 0, 1, ("inputs, version, reason", "record")),
         ("call", 3, 2, "contest"), ("call", 2, 1, ("read the record", "read")), ("reply", 1, 2, ("inputs, v7", "inputs")),
         ("note", 2, ("a wrong input", "wrong input"), "acc", ("overturn", "overturn")),
         ("call", 2, 3, ("payout released", "released"))], wide=wide)

FIG1 = figure(
    "A reviewer overturns a hold from its record",
    "The messages of one contested decision, from the top to the bottom.",
    fig1(True), fig1(False),
    "The three safeguards of GDPR Article 22(3) as calls. Without the record, the reviewer has only the score.")

# ------------------------------------------------------------------ part 3
S2 = """Collect only the fields that a purpose needs, and give each dataset a date when it goes. Data that you do not keep cannot leak, and nobody can sell it.

A payments company sees each purchase: the pharmacy, the clinic, the bar, the donation. Card data can show the health, the religion and the debts of a person, and nobody typed those words. Privacy is the right of the person to decide what to show, to whom and for what. A record of behaviour that the company uses for another purpose moves that decision from the person to the holder of the data.

Consent is the obvious answer, and it is weaker than it looks. Under the GDPR, it is one of six lawful bases in Article 6(1). A fraud check usually rests on a legal duty or on legitimate interests. Article 7(3) says that consent must be as easy to withdraw as to give. Few people can know what a dataset will be joined with later, and data about one person also tells about their contacts. Not measured; source: the GDPR text.

Article 5(1) of the GDPR gives the rules that shrink the problem:

1. Purpose limitation: use data only for the purposes that you collected it for.
2. Data minimisation: keep only data that is "adequate, relevant and limited to what is necessary".
3. Storage limitation: keep data that names a person no longer than the purpose needs.

In a data system, that means three habits. Store a total when a feature needs only a total. Give each dataset a retention period. Replace names and card numbers with a stand-in key where the analysis does not need to know who a person is.

A stand-in key is not anonymous. Recital 26 of the GDPR counts pseudonymised data that can be linked back to a person as information about that person. So the totals under a customer key are still personal data, and they still need a retention period and an erasure path.

Next action: do the box below, and cross out each field that the feature does not need."""

def fields(minimal):
    def draw(s, x, y):
        if minimal:
            items = [("customer key", "lilac"), ("month", "lilac"), ("category", "lilac"), ("total", "acc")]
        else:
            items = [("card number", "peach"), ("name, email", "peach"), ("GPS, device", "peach"), ("basket items", "peach")]
        for i, (t, h) in enumerate(items):
            s.card(x + 4 + (i % 2) * 162, y + 4 + (i // 2) * 52, 150, 40, t, h)
        s.text(x + 160, y + 128, "13 months, then delete" if minimal else "kept with no end date", "cap mute")
    return draw

L2 = ("Two versions of the data that one spending feature keeps. Left: each raw payment event with card number, name and "
      "email, GPS and device, and basket items, kept with no end date. Right: a customer key, the month, the category and "
      "a total, kept 13 months and then deleted.")
V2 = [("Raw events, kept", fields(False)), ("What the feature needs", fields(True))]
FIG2 = figure(
    "A feature needs 4 fields, not each event",
    "The fields that a monthly-spending feature keeps, before and after data minimisation.",
    compare(L2, 140, *V2), compare(L2, 140, *V2, wide=False),
    "The fields of the box below. The 13 months are an example choice: a year against the year before.")

# ------------------------------------------------------------------ part 4
S3 = """Read the dates of each law from a source of this year, and take each decision to a lawyer. This part is not legal advice: laws differ between countries, and courts read them in different ways.

Article 17(1) of the GDPR gives a person the right to have their personal data erased "without undue delay". Article 17(3) has exceptions, such as data that a law requires the company to keep. A payments company keeps its financial records for that reason. Not measured; source: the GDPR text.

The European Data Protection Board (EDPB) checked erasure in practice. Its report, adopted on 10 February 2026, has these findings:

- 32 supervisory authorities took part, and 764 controllers answered.
- The overall level of compliance was "average".
- Half of the authorities that answered raised concerns about personal data in backups.
- Some controllers used weak anonymisation in place of deletion.
- Where a backup cannot be edited, organisations must keep track of erasure requests and apply them on restored systems.

Not measured; source: the EDPB report.

The EU AI Act is the EU law on AI. A later law, the Digital Omnibus, moved its high-risk dates back. Not measured; source: Orrick, July 2026:

| Rule | What it asks | Applies from |
|---|---|---|
| Annex III high-risk uses, such as hiring and credit scoring | high-risk duties, among them logging and human oversight | 2 December 2027 |
| Annex I, AI in regulated products | the same duties | 2 August 2028 |
| Article 50(2), marking of AI-made content | systems on the market before 2 August 2026 get until 2 December 2026 | 2 December 2026 |

A text from 2024 or 2025 that gives August 2026 for hiring or credit systems is out of date.

Most of these rules need two pieces of engineering. You must know where each copy of the data of a person lives, and you must be able to remove it.

Next action: do the box below, and name the rule and the date for each feature."""

# ------------------------------------------------------------------ part 5
S4 = """List each copy of a customer's data, and write how a delete reaches it and when. A delete of one row in the system of record reaches none of the other copies.

The system of record is one copy. The others each have their own way out:

1. A Kafka topic with time retention deletes whole segments after `retention.ms`, 604,800,000 ms (7 days) by default.
2. A compacted topic keeps the newest value for each key. A tombstone, a record with a null value, removes older values of its own key only.
3. An LSM store hides a value behind a tombstone at once. The old bytes go when compaction reaches each level.
4. An Iceberg table keeps old snapshots for time travel until `expire_snapshots` removes them.
5. A backup keeps the data until it expires, or until a restore applies the erasure record.

The box creates a compacted topic on Apache Kafka 4.4.0 and reads its settings. On the test Mac, `segment.ms` was 604800000 (7 days), `max.compaction.lag.ms` was 9223372036854775807, and `delete.retention.ms` was 86400000 (1 day). The largest long value means that compaction is never forced.

Then the box writes `cust-017:ana@example.com` and a tombstone for `cust-017`. A consumer that read from the start got both records: the email after the tombstone was still there. The cleaner never compacts the active segment, and that segment closes only after 7 days on a quiet topic. So the email stays readable for days, with no deadline.

The event `OrderPlaced` keyed by order number is worse. A tombstone for `cust-017` has a different key, so compaction never removes a name inside such an event. The lesson "Partitions and segments on disk: retention and compaction" shows how the cleaner works.

To set a deadline, set `segment.ms` and `max.compaction.lag.ms` on each compacted topic with personal data to the erasure time that you promise. Keep personal data out of events keyed by anything else.

Next action: run the box, and read the two records that the consumer prints."""

def fig4(wide):
    return flow("Flow in four stages: the tombstone is written to the active segment, which the cleaner never compacts. The "
                "segment closes after segment.ms, 7 days. The cleaner then runs when it wants, because max.compaction.lag.ms "
                "is never. Only then does the old email go.",
                [(("Tombstone in", "Tombstone written"), ("cust-017, null", "cust-017, null"), "peach"),
                 (("Active segment", "Active segment"), ("never compacted", "never compacted"), "acc"),
                 (("Segment closes", "Segment closes"), ("after 7 days", "after segment.ms, 7 days"), "lilac"),
                 (("Cleaner runs", "Cleaner runs"), ("no forced time", "max.compaction.lag.ms: never"), "stone")], wide=wide)

FIG4 = figure(
    "A tombstone waits days in the active segment",
    "The way of one tombstone through a compacted topic with the default settings, from left to right.",
    fig4(True), fig4(False),
    "Defaults read on Apache Kafka 4.4.0 on the test Mac. Until the cleaner runs, a consumer still reads the old email.")

KAFKA_BOX = {"lang": "bash", "title": "inside the Kafka container", "src": """cd /opt/kafka/bin
./kafka-topics.sh --bootstrap-server localhost:9092 --create --topic customer-profile --config cleanup.policy=compact
./kafka-configs.sh --bootstrap-server localhost:9092 --entity-type topics --entity-name customer-profile --describe --all | tr ' ' '\\n' | grep -E '^(segment|max.compaction|delete.retention)'
printf 'cust-017:ana@example.com\\ncust-017:NULL\\n' | ./kafka-console-producer.sh --bootstrap-server localhost:9092 --topic customer-profile --reader-property parse.key=true --reader-property key.separator=: --reader-property null.marker=NULL
./kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic customer-profile --from-beginning --formatter-property print.key=true --max-messages 2
"""}

# ------------------------------------------------------------------ part 6
S5 = """Encrypt the personal fields of each customer with a key of that customer alone, and delete the key to erase the customer. Each copy of the events, in each place, becomes unreadable at once, and the log still replays.

This is crypto-shredding. The lab keeps 1,000 payment events of 50 customers in an event log that never changes. Each event encrypts the name and the email with AES-GCM and the key of its customer. The key store is separate, with backups of its own.

The shred demo erases `cust-017`. On the test Mac, with the same output in three runs:

1. Before the erase, 24 of the 24 events of `cust-017` decrypted.
2. After the key was forgotten, 0 of 24 decrypted. The replayed view showed `[erased]` for the name and the email, and each merchant total stayed the same.
3. A restore of last night's key backup brought all 24 back.
4. A restore that applied the erasure ledger again kept 0 of 24.

The ledger is the record of erasure requests that the EDPB report asks for. It lists the erased customers, apart from the keys and their backups. Each restore applies it again.

Is a deleted key an erasure in law? This redo found no source that settles it. The encrypted bytes still exist. The customer key, the amounts and the times stay readable. They can still identify a person if somebody can link the customer key back.

So use crypto-shredding as a strong measure that makes erasure fast across copies that you cannot edit, and add the rest:

1. Keep personal data out of events. Store a reference to a store that you can delete from.
2. Key the topics that hold personal data by person, with a forced compaction time.
3. Expire old table snapshots on a schedule.
4. Scan each store for the identifiers of the person, and keep the result as proof.

Next action: run the shred demo, and predict the four `decryptable` numbers."""

def fig5(wide):
    return sequence(
        "Sequence: the erasure job tells the key store to forget cust-017 and records cust-017 in the ledger. A replay finds 0 "
        "of 24 events readable. A restore of last night's key backup without the ledger makes 24 of 24 readable again. A "
        "restore that applies the ledger forgets the key again, so 0 of 24.",
        [(("Erasure job", "Erasure"), "sky"), (("Key store", "Keys"), "butter"), (("Erasure ledger", "Ledger"), "lilac"),
         (("Event log", "Log"), "lilac")],
        [("call", 0, 1, ("forget cust-017", "forget")), ("call", 0, 2, ("record cust-017", "record")),
         ("note", 3, ("0 of 24 readable", "0 of 24"), "mint"),
         ("call", 0, 1, ("restore backup", "restore")), ("note", 3, ("24 of 24 again", "24 of 24"), "acc", ("customer is back", "back")),
         ("call", 1, 2, ("read the ledger", "read")), ("note", 1, ("forget again", "forget"), "stone"),
         ("note", 3, ("0 of 24", "0 of 24"), "mint")], wide=wide)

FIG5 = figure(
    "A key restore brings an erased customer back",
    "The steps of the shred demo for `cust-017`, from the top to the bottom.",
    fig5(True), fig5(False),
    "`ShredDemo` on the test Mac, three runs with the same output. The ledger lives apart from the keys and their backups.")


def solution_restore():
    src = read(KEYS_SOLUTION)
    start = src.index("    fun forget")
    end = src.index("    }\n", src.index("    fun restore")) + 6
    return src[start:end].rstrip() + "\n"


# ------------------------------------------------------------------ the record
L = {
 "id": "derive-06",
 "format": 2,
 "title": "Doing the right thing: bias, privacy, consent and the law",
 "minutes": 60,
 "goal": "By the end, you can measure the errors of a model for each group. You can give an automated decision a record and a person who can overturn it. You can keep less personal data, and erase one customer from logs that never change.",
 "before": [
  {"id": "derive-05", "idea": "A log that never changes lets a job rebuild each view, so the log is the record and each view is a copy."},
  {"id": "msg-03", "idea": "A compacted topic keeps the newest value for each key, and a tombstone removes older values of its own key."}
 ],
 "warmup": {
  "q": "A fraud model never sees the neighbourhood of a customer. It uses a behaviour score and a postcode risk score from past investigations, which checked neighbourhood B more often. Fraud is 1% in each group. What occurs to honest customers?",
  "options": ["Each group gets the same share of false alarms, because the model has no group column",
              "Honest customers in B get about 3.6 times as many false alarms as in A",
              "Honest customers in A get more false alarms, because A is the larger group",
              "Nobody gets a false alarm, because the fraud rates are equal"],
  "answer": 1,
  "why": "On the test Mac, the fairness demo flagged 8.3% of the honest customers in B and 2.3% in A. The postcode score carries the history of the investigations, so it stands in for the group. Removing a column does not remove what other inputs know."
 },
 "sections": [
  {"h": "A model repeats its past records", "body": S0, "figure": FIG0,
   "refs": [{"title": "ProPublica: Machine Bias (2016)", "url": PROPUBLICA, "kind": "read"}],
   "try": {"title": "A model that never sees the group", "minutes": 4,
    "steps": ["Read `FairnessDemo.kt`: 20,000 payments, fraud at 1% in each group, the riskiest 5% flagged.",
              "Predict which model treats honest customers in A and B differently.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Compare `caught` for the two models: what does the postcode buy?"],
    "code": kt(D + "FairnessDemo.kt", "sfz.derive.l06.demo.FairnessDemoKt"),
    "expect": "```text\n-- model A: postcode risk + behaviour (no group column)\n   group  payments  fraud  caught  false alarms  false-positive rate\n   A         14068    149     127           325                 2.3%\n   B          5932     62      59           489                 8.3%\n-- model B: behaviour only\n   group  payments  fraud  caught  false alarms  false-positive rate\n   A         14068    149     133           560                 4.0%\n   B          5932     62      55           252                 4.3%\n```\n\nModel A catches 186 frauds and model B 188, so the postcode buys nothing here, and it costs the honest customers of B. You see this only with the group of each payment in the check."}},
  {"h": "Someone answers for each decision", "body": S1, "figure": FIG1,
   "refs": [{"title": "GDPR Article 22", "url": GDPR + "art-22-gdpr/", "kind": "docs"},
            {"title": "EDPB: Dutch DPA fines Uber EUR 824,990,000", "url": UBER, "kind": "read"}],
   "try": {"title": "Design a decision record", "minutes": 3,
    "steps": ["An automatic rule holds the payout of a shop when a fraud score is above a cut-off.",
              "Write the fields of the decision record that a reviewer needs to rebuild the decision.",
              "Write what the shop sees, and how it contests the hold."],
    "expect": "One good record holds the request ID, the shop ID, the time and the model version. It also holds the input values, the score, the cut-off, the reasons and the action. Add the reviewer and the outcome when somebody reviews it. The shop sees that a rule held the payout, the main reasons, and a link to contest it with its own evidence. A reviewer with the inputs and the model version can rebuild the score and see if one input was wrong."}},
  {"h": "Collect less, and keep it shorter", "body": S2, "figure": FIG2,
   "refs": [{"title": "GDPR Article 5", "url": GDPR + "art-5-gdpr/", "kind": "docs"},
            {"title": "GDPR Recital 26", "url": GDPR + "recitals/no-26/", "kind": "docs"}],
   "try": {"title": "Keep only what one feature needs", "minutes": 3,
    "steps": ["A feature shows each customer their monthly spending by category.",
              "The event has card number, name, email, IP, device, GPS, shop ID, category code, amount, currency, time and basket.",
              "Cross out each field that the feature does not need, and write what you store in place of the events.",
              "Write a retention period for what you store."],
    "expect": "Keep a customer key (not the card number or the email), the category code, the amount, the currency and the month. Store one running total for each customer key, month and category, in place of each event. The totals are still personal data, so give them a retention period, such as 13 months for a year against the year before. Delete them when the customer leaves. Basket items for a later feature are a new purpose, with a decision of their own."}},
  {"h": "What the law asks of systems", "body": S3, "no_figure": "The rules are a table with the same three properties (rule, what it asks, date), and the EDPB findings are a list. A drawing adds no relation that the table does not show.",
   "refs": [{"title": "EDPB: Coordinated enforcement action 2025 on the right to erasure (report, February 2026)", "url": EDPB, "kind": "read"},
            {"title": "Orrick: EU AI Act update, the Digital Omnibus (July 2026)", "url": ORRICK, "kind": "read"},
            {"title": "GDPR Article 17", "url": GDPR + "art-17-gdpr/", "kind": "docs"}],
   "try": {"title": "Match three features to the rules", "minutes": 3,
    "steps": ["The company runs in the EU. Feature 1 freezes the accounts of shops that a model scores as fraud.",
              "Feature 2 adds AI-made images to payment receipts. Feature 3 ranks job applicants for its own jobs.",
              "For each feature, name the rules of this part and the date that matters. Take the result to a lawyer."],
    "expect": "1. GDPR Article 22, if individuals run the shops. A fully automated freeze with significant effects needs a person who can review it and a way to contest it.\n\n2. EU AI Act Article 50(2), the marking of AI-made content. A system on the market before 2 August 2026 has until 2 December 2026.\n\n3. EU AI Act Annex III, hiring: the high-risk duties apply from 2 December 2027, not from August 2026. GDPR Article 22 applies too if no person makes the decision."}},
  {"h": "Each copy keeps data its own way", "body": S4, "figure": FIG4,
   "refs": [{"title": "Apache Kafka 4.4: topic configuration", "url": KAFKA, "kind": "docs"}],
   "try": {"title": "A tombstone that hides nothing yet", "minutes": 4,
    "steps": ["From the `labs` folder, start Kafka: `docker compose -f env/kafka.yml up -d --wait`.",
              "Open a shell: `docker compose -f env/kafka.yml exec kafka bash`.",
              "Run the box. Predict how many records the consumer prints for `cust-017`.",
              "Stop Kafka and delete its data: `docker compose -f env/kafka.yml down -v`."],
    "code": KAFKA_BOX,
    "expect": "```text\nCreated topic customer-profile.\ndelete.retention.ms=86400000\nmax.compaction.lag.ms=9223372036854775807\nsegment.bytes=1073741824\nsegment.index.bytes=10485760\nsegment.jitter.ms=0\nsegment.ms=604800000\ncust-017\tana@example.com\ncust-017\tnull\nProcessed a total of 2 messages\n```\n\nThe consumer also prints a line about the consumer rebalance protocol; it is not shown. The email is still readable after its tombstone, because the active segment is never compacted."}},
  {"h": "Crypto-shred the copies you cannot edit", "body": S5, "figure": FIG5,
   "try": {"title": "Erase one customer from the log", "minutes": 4,
    "steps": ["Read `ShredDemo.kt`: 1,000 events of 50 customers, one key for each customer.",
              "Predict the four `decryptable` numbers for `cust-017`.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Pick the output line that you show an auditor as proof of erasure."],
    "code": kt(D + "ShredDemo.kt", "sfz.derive.l06.demo.ShredDemoKt"),
    "expect": "```text\n1000 events, 8 merchants; cust-017 has 24 events\nplaintext emails found in the raw log: 0\n\nbefore: decryptable 24 of 24, row CustomerView(name=Customer 17, email=zz-plain-17@example.com, payments=24, totalCents=241487)\nafter:  decryptable 0 of 24, row CustomerView(name=[erased], email=[erased], payments=24, totalCents=241487)\nevents still in the log: 1000; merchant totals unchanged: true\n\nrestore the backup, no ledger:   decryptable 24 of 24\nrestore the backup, with ledger: decryptable 0 of 24\n```\n\nThe proof line is `decryptable 0 of 24` after the restore with the ledger. An auditor still asks about the readable fields: the payments count and the total still belong to a customer key."}}
 ],
 "analogy": "Picture the café notebook, where nobody rubs a line out. Each customer's name in it is written in a code. The key card for that code sits in a key box at the desk, one card for each customer. To forget a customer, the owner shreds the card. Each line of that customer stays in the notebook, and in each photocopy of it, but nobody can read the name.\n\nThe owner also keeps a copy of the key box in the safe. A copy from last night still holds the shredded card, so a restore brings the customer back. The fix is a list of the shredded cards, which the owner shreds again after each restore. The picture breaks at the law: no source settles if a shredded card counts as erasure.",
 "in_your_world": "Start with a data map of one service: each place that holds a customer's data, and which copy comes from which. Include topics, caches, search, log lines and backups. For each copy, write how a delete reaches it and when. Look for compacted topics with the default `max.compaction.lag.ms`, tables that never expire snapshots, and emails in log lines. For one automated decision, such as a payout hold, log its inputs and model version with the request ID. Measure its errors for each group that you may measure.",
 "mistake": "The usual mistake is to delete the customer's row and call it erasure. The same data stays in each event of the log, in each topic, cache, index, table snapshot and backup. Map each copy, and give each one a deadline. Use crypto-shredding for the copies that you cannot edit, with an erasure ledger that each restore applies.",
 "worked": {
  "title": "Erasure time for one customer, copy by copy",
  "steps": [
   {"say": "The request comes in. The erasure job deletes the rows of `cust-017` in the system of record, forgets the key and writes a tombstone to the compacted topic.", "lang": "text",
    "code": "t = 0   DELETE FROM customers WHERE id = 'cust-017'\n        forget the key of cust-017, record cust-017 in the ledger\n        produce(\"customer-profile\", key = \"cust-017\", value = null)"},
   {"say": "The compacted topic, with the defaults that the box read: the tombstone waits in the active segment, and nothing forces the cleaner.", "lang": "text",
    "code": "segment.ms            = 604800000             (7 days)\nmax.compaction.lag.ms = 9223372036854775807   (never forced)\nworst case: readable for days, with no deadline"},
   {"say": "Set the two settings to the deadline that you promise. The tombstone then stays for `delete.retention.ms`, so each reader has one day to see it.", "lang": "text",
    "code": "segment.ms            = 86400000    (1 day)\nmax.compaction.lag.ms = 172800000   (2 days)\ndelete.retention.ms   = 86400000    (1 day, the default)"},
   {"say": "The encrypted events are unreadable as soon as the key is gone. The slowest copy sets the erasure time, so work on that copy first.", "lang": "text",
    "code": "event log (key forgotten)     at once\ncustomer-profile topic        within about 3 days, after the change\nbackups of the key store      at the next restore, through the ledger"}
  ]
 },
 "lab": {
  "title": "Crypto-shred a customer from an event log that never changes",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/derive/l06/Gcm.kt", f"{lab}/main/kotlin/sfz/derive/l06/Keys.kt",
            f"{lab}/main/kotlin/sfz/derive/l06/Projection.kt", f"{lab}/main/kotlin/sfz/derive/l06/Events.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 9 tests ran and 9 failed: the store needs encryption from the start. `Events.kt` is given.",
   "In `Gcm.kt`, write `seal` and `open` with `AES/GCM/NoPadding`, a 128-bit tag, and the customer ID as associated data.",
   "In `Keys.kt`, write `forget` and `restore`. Read the test `restoring last night's key backup brings the erased customer back` first.",
   "In `Projection.kt`, write `rebuild` and `decryptable`. A customer with no key shows as `[erased]`. A record that fails its tag check with its key present throws.",
   "Run the tests: 9 pass. Explain why the damaged record must fail loudly and not show `[erased]`."
  ],
  "hints": [
   "`seal`: `Cipher.getInstance(\"AES/GCM/NoPadding\")`, then `init(Cipher.ENCRYPT_MODE, key, GCMParameterSpec(TAG_BITS, iv))`, `updateAAD(aad)` and `doFinal(plaintext)`. `open` uses `DECRYPT_MODE`.",
   "`forget`: `keys.remove(subject)?.fill(0)`.",
   "`restore`: clear the map, put in a copy of each key of the backup, then call `forget` for each subject of the ledger."
  ],
  "done_when": "All 9 tests in `CryptoShredTest` pass."
 },
 "drill": {
  "title": "Write forget and restore",
  "minutes": 5,
  "prompt": "Close the lab. Write `forget` and `restore` of the key store from memory. A restore puts back the keys of the backup and then forgets each customer in the erasure ledger. Then compare your code with the answer.",
  "answer": {"lang": "kotlin", "title": "Keys.kt (the answer)", "src": solution_restore(), "file": KEYS_SOLUTION}
 },
 "recap": [
  "A model that never sees the group can still treat groups differently through a proxy, so measure its error rate for each group.",
  "An automated decision needs a record of its inputs, a person who can overturn it, and a way for the person to contest it.",
  "Collect only what a purpose needs, give each dataset an end date, and treat data under a stand-in key as personal data.",
  "The GDPR asks for erasure without undue delay, and the EDPB asks for erasure records on restore. The AI Act high-risk dates moved to 2027 and 2028.",
  "Each copy keeps data its own way, and a compacted Kafka topic with the defaults keeps an erased email readable for days.",
  "Crypto-shredding makes each copy of the events unreadable at once, and each restore must apply the erasure ledger again."
 ],
 "quiz": [
  {"q": "A credit-limit model no longer reads nationality. A check finds that it wrongly declines one nationality two times as often as others. What is the most likely cause?",
   "options": ["A bug: the column is still read somewhere",
               "Other inputs, such as the postcode, stand in for nationality",
               "Chance: without the column, the model treats each group the same",
               "The check is wrong, because overall accuracy is the same for each group"],
   "answer": 1,
   "why": "A removed column does not remove the information when other inputs carry it, and a model learns what predicts past outcomes, proxies included. In the fairness demo, the postcode score gave the honest customers of B 8.3% false alarms against 2.3% in A."},
  {"q": "A service declines new shops automatically when a score is below a cut-off, with no person involved. Under GDPR Article 22, which change matters most for shops run by individuals?",
   "options": ["A higher cut-off, so that fewer shops are declined",
               "A weekly retrain of the model",
               "A person who can review the decision, and a way for the shop to contest it",
               "Encryption of the model inputs"],
   "answer": 2,
   "why": "Article 22(3) asks for human intervention, the point of view of the person and a way to contest. A different cut-off or a newer model is still fully automated. The Uber fine was for automated deactivations with too little information to the drivers."},
  {"q": "An erasure job writes a tombstone for `cust-017` to a compacted topic with the default settings. A consumer reads the topic from the start one hour later. What does it get?",
   "options": ["Only the tombstone", "Nothing for `cust-017`", "The old value and then the tombstone", "An error, because the key is erased"],
   "answer": 2,
   "from": "msg-03",
   "why": "The cleaner never compacts the active segment, and that segment closes after `segment.ms`, 7 days by default. `max.compaction.lag.ms` is never by default. In the box, the consumer printed `ana@example.com` and then `null`."},
  {"q": "A team crypto-shreds `cust-017` and later restores the key store from last night's backup, with no other step. What does a replay show?",
   "options": ["`[erased]`, because the events were shredded",
               "All 24 events of `cust-017` readable again",
               "An error for each event of `cust-017`",
               "Half of the events, from before the backup"],
   "answer": 1,
   "why": "The backup still holds the key. In the shred demo, the restore without the ledger gave 24 of 24, and the restore that applied the erasure ledger gave 0 of 24. The EDPB report asks organisations to apply erasure requests on restored systems."},
  {"q": "A team replaces names with a stand-in customer key and calls the totals \"anonymous\". The key table still exists. What does the GDPR say about the totals?",
   "options": ["They are anonymous, so the GDPR does not apply",
               "They are personal data, because the key can link them back to a person",
               "They are personal data only if they hold an email",
               "They become anonymous after 13 months"],
   "answer": 1,
   "why": "Recital 26 counts pseudonymised data that can be linked to a person with more information as information about that person. So the totals still need a purpose, a retention period and an erasure path."}
 ],
 "terms": [
  {"term": "Proxy", "plain": "An input that stands in for something else, such as a postcode that stands in for a group."},
  {"term": "False positive", "plain": "A flag on a case that was fine, such as a fraud flag on an honest payment."},
  {"term": "Feedback loop", "plain": "A model whose decisions change the data that trains the next model."},
  {"term": "Data minimisation", "plain": "Keep only the data that a purpose needs."},
  {"term": "Pseudonymisation", "plain": "Replace names and numbers with a stand-in key. The data stays personal data while the key can be linked back."},
  {"term": "Crypto-shredding", "plain": "Encrypt the data of each person with their own key, and delete the key to make each copy unreadable."},
  {"term": "Erasure ledger", "plain": "The list of erased people, kept apart from the keys, that each restore applies again."}
 ],
 "explain_back": {
  "prompt": "A product engineer says: \"We keep everything in an event log so that we can replay it. Erasure is a problem for the lawyers, and we delete the customer's row anyway.\" Explain why erasure is an engineering problem here, and what you build.",
  "answer": "The row is one copy. The same person is in each event of the log, which we keep on purpose, and in each copy built from it: topics, the search index, caches, table snapshots and backups. Each copy has its own way out and its own deadline, so erasure is a dataflow problem. I start with a data map of each copy. I encrypt the personal fields of each event with a key for each customer, so that a deleted key makes each copy unreadable and the replay still works for totals. Topics with personal data get a key by customer and a forced compaction time. The key store gets short backups and an erasure ledger that each restore applies. Then a scan shows that the person is gone. A lawyer decides what we must keep, and whether a deleted key is enough in our case."
 },
 "deeper": {
  "minutes": 10,
  "body": "Fairness has no single number. A score can be equally predictive for two groups and still give them different error rates when their base rates differ. A team must choose which errors matter, say so, and measure them for each group.\n\nErasure costs work, so design it early. Keep the data of one customer in one partition or under one key from the start. An erasure path added to a system that keeps everything is far harder.\n\nA fine is not final until the courts are done. Uber appealed the Dutch decision, and the EDPB news of 8 October 2026 says that there is no final court decision yet."
 },
 "sources": [
  {"title": "EDPB: Coordinated enforcement action 2025 on the right to erasure (report, February 2026)", "url": EDPB},
  {"title": "EDPB: Dutch DPA fines Uber EUR 824,990,000 for unlawful automated decision-making", "url": UBER},
  {"title": "ProPublica: Machine Bias (2016)", "url": PROPUBLICA},
  {"title": "Orrick: EU AI Act update, the Digital Omnibus finalizes 8 compliance changes (July 2026)", "url": ORRICK},
  {"title": "GDPR text (gdpr-info.eu)", "url": GDPR}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/derive06_stage.py)
from derive06_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/derive-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
