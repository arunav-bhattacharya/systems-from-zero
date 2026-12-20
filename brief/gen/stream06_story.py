#!/usr/bin/env python3
"""The story video of stream-06, "Stream joins and complex event processing": writes content/story/stream-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream06_stage.py): the same counter of the
coffee-shop app, the same people and the same objects, and it plays alone.

The plan:
- The place: the counter of your coffee-shop app. Each card payment gives two slips, a hold and later a charge, and each order needs the tier of its regular for the cashback.
- The people: Anna joins the slips and the receipts (one task). Ben opens a second counter (a second task). Mira is a regular, silver from 09:00 and gold from 10:00.
- The stake: a slip that waits forever fills the tray; a late receipt of Mira gets the wrong cashback, and a rerun gives another answer; an order on the wrong counter finds no tier; a stolen card goes through.
- Steps 1 to 4 (part 1): two slips per payment; a database join runs one time, a stream never ends; a window of 10 minutes with 1 minute of grace in stream time; a sequence diagram of the seven arrivals; p-2 comes out as NOT CAPTURED only when the hold of p-4 moves stream time; the output of WindowJoinDemo and its three join stores.
- Steps 5 to 8 (part 2): the whiteboard says gold for an order of 09:30; the output of TierJoinDemo for A1, A2 and B; the notebook with a dated line for each change is a versioned table; 7 days of history; withGracePeriod for a late table update, and o-9 that still waits.
- Steps 9 and 10 (part 3): a card check needs card to account to tier; a foreign-key join of two tables keeps a live view; acct-1 becomes gold and two rows change; a tombstone for a delete; 40 cards give 40 updates.
- Steps 11 to 13 (part 4): Ben joins only his own partition number; co-partitioned; murmur2; the output of CoPartitionDemo: 0.0%, 67.1%, 50.1%, 66.9%; Kafka Streams checks the count, not the partitioner; murmur2_random, a repartition, a foreign-key join or a GlobalKTable.
- Steps 14 and 15 (part 5): one sticky note per card, a state machine; card-1 matches, card-3 and card-4 do not; the output of CepDemo; FlinkCEP next, followedBy and within; a longer window costs memory and delay.
- Step 16: how to do it on your computer: the lab tests, the two files, the demos.
- Step 17: the return.
- The first fix that fails: read the whiteboard, the tier as it is now. It gives gold for an order of 09:30, and a rerun in another order gives silver.
- The turn: read the notebook by the door, with a dated line for each change (a versioned table); keep a window for the slips; give both counters the same rule for the regulars; keep one small note for each card.
- The real thing: WindowJoinDemo, TierJoinDemo, TierEnrichment, ViewJoinDemo, CoPartitioning, CepDemo and their real output, in code panels.
- The cost or the limit: a left result waits for a later record; 7 days of history; versions do not fix late table updates; 40 updates for 40 cards; a partitioner that Kafka cannot check; a GlobalKTable has no versions; a longer pattern window costs memory and delay.
- The return: the next morning each hold has its line, and Mira gets silver in each rerun. In your code, look for a join with a KTable where the result is money, and for the partitioner of each producer that is not in Java.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream06_stage import STAGE, T_A, A_P, A_N, A_B, B_V, T_B, ANNA, BEN, MIRA   # noqa: E402
from flat import seq                                                              # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/stream-06"
LESSON = json.loads((ROOT / "content/lessons/stream-06.json").read_text())


def _box(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), t.get("expect", ""), *[x.replace("`", "") for x in t.get("steps", [])]])


DEMO = LAB / "demo/kotlin/sfz/stream/l06/demo"
SRC = {
    "tier": (LAB / "solution/kotlin/sfz/stream/l06/TierEnrichment.kt").read_text(),
    "copart": (LAB / "solution/kotlin/sfz/stream/l06/CoPartitioning.kt").read_text(),
    "wjoin": (DEMO / "WindowJoinDemo.kt").read_text(),
    "tjoin": (DEMO / "TierJoinDemo.kt").read_text(),
    "vjoin": (DEMO / "ViewJoinDemo.kt").read_text(),
    "cep": (DEMO / "CepDemo.kt").read_text(),
    "box0": _box(0), "box1": _box(1), "box2": _box(2), "box3": _box(3), "box4": _box(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`.
    A "..." in the middle cuts out a piece: the parts are in one line of one source, in order."""
    keys = where.split()

    def found(parts, text):
        for row in text.splitlines():
            at = 0
            for p in parts:
                at = row.find(p, at)
                if at < 0:
                    break
                at += len(p)
            else:
                return True
        return False

    for l in lines:
        parts = [p.strip() for p in l.strip().split("...") if p.strip()]
        if parts and not any(found(parts, SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BASE = ["anna", "board", "page", "till", "pin"]
NOVIEW = {B_V: "hide", T_B: "hide"}
START = {"pin": {"letters": 0}, "board": {"rows": ["Mira", "silver"]}, "page": MIRA}

things = json.loads(json.dumps(STAGE["things"]))
things["note"]["at"] = [9, -9]   # one cell nearer than in the stage: its name tag stays above the caption band

SEQ_WIN = seq(["Holds", "Anna", "Charges", "Lines"], [
    {"from": "Holds", "to": "Anna", "label": "1 hold p-1 10:00"},
    {"from": "Holds", "to": "Anna", "label": "2 hold p-2 10:01"},
    {"from": "Charges", "to": "Anna", "label": "3 charge p-1 10:04"},
    {"from": "Anna", "to": "Lines", "label": "p-1 captured"},
    {"from": "Charges", "to": "Anna", "label": "4 charge p-3 10:05"},
    {"from": "Holds", "to": "Anna", "label": "5 hold p-3 10:03"},
    {"from": "Holds", "to": "Anna", "label": "6 hold p-4 10:20"},
    {"from": "Anna", "to": "Lines", "label": "p-2 NOT CAPTURED"},
], label="A left join with a window: the charge of p-3 waits, and the hold of p-4 closes the window of p-2")

STORY = {
    "slug": "stream-06", "lesson": "stream-06", "section": 0,
    "title": "Slips, tiers and a dated notebook: stream joins and patterns",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a stream join keeps a window
        {"part": 0, "title": "Each payment gives two slips, at two times",
         "chips": ["Topics `authorizations` and `captures`", "One line for each payment", "A charge can come first"],
         "show": BASE, "set": dict(START, pin={"letters": 0}), "links": NOVIEW,
         "beats": [
             {"say": "This is the counter of your coffee-shop app. Each card payment gives two slips at two times.",
              "mark": ["till"], "move": [[T_A, "req", 0], [T_A, "req", 900]]},
             {"say": "The hold asks the bank to keep the money. The charge moves it later.",
              "mark": ["pin"], "set": {"pin": {"letters": 2}}, "move": [[A_P, "req", 0]],
              "notes": [["top", "hold and charge: two slips", "sand"]]},
             {"say": "In the code, the holds are the topic `authorizations`, and the charges are the topic `captures`. Both have the payment id as key.",
              "voice": "In the code, the holds are the topic authorizations, and the charges are the topic captures. Both have the payment I D as key.",
              "mark": ["till"], "notes": [["left", "key: the payment id", "plain"]]},
             {"say": "Anna wants one line for each payment: charged, or never charged.",
              "mark": ["anna"], "notes": [["top", "Anna: one line per payment", "sand"]]},
             {"say": "In a database, that is a left join that runs one time. But a stream never ends, so when is a payment never charged?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "Each slip waits ten minutes for its pair",
         "chips": ["`JoinWindows.ofTimeDifferenceAndGrace`", "10 minutes, 1 minute of grace", "A tray kept forever grows"],
         "show": BASE, "set": dict(START, pin={"letters": 2}), "links": NOVIEW,
         "code": {"title": "WindowJoinDemo.kt", "lines": cut("wjoin",
             "builder.stream(\"authorizations\", ...)",
             "  .leftJoin(",
             "    captures,",
             "    ... \"$auth NOT CAPTURED\" ...",
             "    JoinWindows.ofTimeDifferenceAndGrace(",
             "      Duration.ofMinutes(10),",
             "      Duration.ofMinutes(1)),",
             "  .to(\"auth-outcomes\", ...)")},
         "beats": [
             {"say": "A charge can come in four minutes, in three days, or never. It can even come before its hold.",
              "mark": ["till"], "move": [[T_A, "req", 0]]},
             {"say": "Anna keeps each slip in the tray until its pair comes. A tray kept forever is correct, but it grows without end.",
              "mark": ["pin"], "set": {"pin": {"letters": 3}}, "notes": [["left", "the tray: the join store", "sand"]]},
             {"say": "So each slip waits ten minutes for its pair, and one more minute of grace. That wait is a window.",
              "mark": ["pin"], "line": [4, 5, 6], "notes": [["top", "a window: 10 minutes", "plain"]]},
             {"say": "In the code, that is a left join of the two streams with a join window.",
              "mark": ["anna"], "line": [0, 1, 2, 3]},
             {"say": "The window counts in stream time: the largest timestamp that the join saw. The wall clock does not count.",
              "mark": ["anna"], "notes": [["top", "stream time, not wall clock", "plain"]]},
         ]},
        {"part": 0, "title": "A later hold closes the window of p-2",
         "chips": ["Seven arrivals, in this order", "`p-3`: the charge waits", "`p-2` comes out at arrival 6"],
         "flat": {"svg": SEQ_WIN},
         "beats": [
             {"say": "The hold of `p-1` comes at ten o'clock, and its charge at four minutes past ten. They pair.",
              "voice": "The hold of P one comes at ten o'clock, and its charge at four minutes past ten. They pair.",
              "n": 4, "hi": ["m0", "m2", "m3"]},
             {"say": "The charge of `p-3` comes first, at five past ten. It waits in the tray.",
              "voice": "The charge of P three comes first, at five past ten. It waits in the tray.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then its hold of three minutes past ten comes, and `p-3` gets its line.",
              "voice": "Then its hold of three minutes past ten comes, and P three gets its line.",
              "n": 6, "hi": ["m5"]},
             {"say": "The hold of `p-2` came at one minute past ten, with no charge. Make a guess: when does its line come out?",
              "voice": "The hold of P two came at one minute past ten, with no charge. Make a guess: when does its line come out?",
              "n": 6, "hi": ["m1"]},
             {"say": "Only at arrival six. The hold of `p-4` at twenty past ten moves stream time past the window of `p-2`.",
              "voice": "Only at arrival six. The hold of P four at twenty past ten moves stream time past the window of P two.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 0, "title": "The never-charged line comes late, on purpose",
         "chips": ["Left results after the grace", "Three join stores", "Generated store names"],
         "flat": {"code": {"title": "Output of WindowJoinDemo", "lines": cut("box0 run_WindowJoinDemo",
             "join state: [KSTREAM-JOINTHIS-0000000004-store, ...",
             "1. auth    p-1 at 10:00  ->  (nothing yet)",
             "2. auth    p-2 at 10:01  ->  (nothing yet)",
             "3. capture p-1 at 10:04  ->  p-1: auth@10:00 captured @10:04",
             "4. capture p-3 at 10:05  ->  (nothing yet)",
             "5. auth    p-3 at 10:03  ->  p-3: auth@10:03 captured @10:05",
             "6. auth    p-4 at 10:20  ->  p-2: auth@10:01 NOT CAPTURED",
             "7. capture p-4 at 10:22  ->  p-4: auth@10:20 captured @10:22")}},
         "beats": [
             {"say": "Here is the real run of `WindowJoinDemo`, in a test driver with no broker.",
              "voice": "Here is the real run of window join demo, in a test driver with no broker.",
              "line": [1, 2, 3]},
             {"say": "Arrival 4 gave nothing yet, and arrival 5 gave the line of `p-3`.",
              "voice": "Arrival four gave nothing yet, and arrival five gave the line of P three.",
              "line": [4, 5]},
             {"say": "Arrival 6 gave `p-2 NOT CAPTURED`. The left join answers what an inner join cannot: which payments were never charged.",
              "voice": "Arrival six gave P two, not captured. The left join answers what an inner join cannot: which payments were never charged.",
              "line": [6]},
             {"say": "The Kafka docs say that left results come after the grace period. So the answer comes late on purpose, and it waits for a later record.",
              "line": [6, 7]},
             {"say": "The demo also printed three join stores, all with generated names. Each one is a tray on the disk of the task.",
              "line": [0]},
         ]},
        # ================= part 2: join with the table as it was
        {"part": 1, "title": "The whiteboard gives gold for an order of 09:30",
         "chips": ["A plain `KTable` of tiers", "`o-1` at 09:30, read after 10:00", "The newest row wins"],
         "show": BASE, "set": START, "links": NOVIEW,
         "beats": [
             {"say": "Each order also needs the tier of its regular, because the tier sets the cashback.",
              "mark": ["till"], "move": [[T_A, "req", 0]]},
             {"say": "Mira is a regular. She is silver from nine o'clock and gold from ten o'clock.",
              "mark": ["board"], "notes": [["right", "Mira: silver, then gold", "sand"]]},
             {"say": "The whiteboard has one line for her: the tier as it is now. In the code, the whiteboard is a plain `KTable`.",
              "voice": "The whiteboard has one line for her: the tier as it is now. In the code, the whiteboard is a plain K table.",
              "mark": ["board"], "notes": [["top", "the whiteboard: a plain table", "sand"]]},
             {"say": "Her order `o-1` is stamped half past nine, so it must get silver. But it arrives after the upgrade.",
              "voice": "Her order O one is stamped half past nine, so it must get silver. But it arrives after the upgrade.",
              "mark": ["till"], "set": {"board": {"rows": ["Mira", "gold"]}}, "move": [[T_A, "req", 0]],
              "notes": [["left", "o-1, stamped 09:30", "plain"]]},
             {"say": "Anna reads the board, and the board says gold. The first fix fails: the tier as it is now.",
              "mark": ["board"], "set": {"board": {"rows": ["Mira", "!gold"]}}, "move": [[A_B, "back", 0, "back"]],
              "notes": [["right", "plain table: o-1=gold", "danger"]]},
         ]},
        {"part": 1, "title": "Three arrival orders, and one cell differs",
         "chips": ["`TierJoinDemo`: three joins", "A2: plain gold, versioned silver", "A rerun gives another tier"],
         "flat": {"code": {"title": "Output of TierJoinDemo", "lines": cut("box1 run_TierJoinDemo",
             "scenario ... unversioned ... versioned ... versioned+grace",
             "A1 o-1 (09:30) arrives before the upgrade",
             "A1 ... o-1=silver ... o-1=silver ... o-1=silver",
             "A2 o-1 (09:30) arrives after the upgrade",
             "A2 ... o-1=gold ... o-1=silver ... o-1=silver",
             "B  upgrade (10:00) arrives after o-2 (10:02)",
             "B ... o-2=silver ... o-2=silver ... o-2=gold")}},
         "beats": [
             {"say": "`TierJoinDemo` sends the same records in three arrival orders to three joins. Make a guess: in A2, which joins give gold?",
              "voice": "Tier join demo sends the same records in three arrival orders to three joins. Make a guess: in A two, which joins give gold?",
              "line": [0]},
             {"say": "In A1, the order comes before the upgrade, and each join gave silver.",
              "voice": "In A one, the order comes before the upgrade, and each join gave silver.",
              "line": [1, 2]},
             {"say": "In A2, the order comes after the upgrade. The plain table gave gold, and the versioned table gave silver.",
              "voice": "In A two, the order comes after the upgrade. The plain table gave gold, and the versioned table gave silver.",
              "line": [3, 4]},
             {"say": "A2 is the bug. A rebuild from the same topics can read the partitions in another order, so the same order gets another tier.",
              "voice": "A two is the bug. A rebuild from the same topics can read the partitions in another order, so the same order gets another tier.",
              "line": [4]},
             {"say": "So the join with a plain table is not deterministic. Case B is a late tier change, and only the join with a grace gave gold.",
              "line": [5, 6]},
         ]},
        {"part": 1, "title": "The dated notebook gives the tier of its time",
         "chips": ["`persistentVersionedKeyValueStore`", "History: 7 days", "Older orders get `null`"],
         "show": BASE, "set": dict(START, board={"rows": ["Mira", "gold"]}), "links": NOVIEW,
         "callout": ["insight", "Rule", "Join each order with the tier of its own time, not the newest tier."],
         "code": {"title": "TierEnrichment.kt", "lines": cut("tier",
             "val tiers = builder.table(",
             "  TIERS, Consumed.with(...),",
             "  Materialized.`as`<String, String>(",
             "    Stores.persistentVersionedKeyValueStore(",
             "      STORE, HISTORY))",
             "builder.stream(ORDERS, ...)",
             "  .leftJoin(tiers, joiner, ...)",
             "val HISTORY: Duration = Duration.ofDays(7)")},
         "beats": [
             {"say": "So Anna reads the notebook by the door. It has a dated line for each change: silver from nine, gold from ten.",
              "mark": ["page"], "move": [[A_N, "back", 0, "back"]], "notes": [["left", "the notebook: dated lines", "sand"]]},
             {"say": "Its line for half past nine says silver. So `o-1` gets silver, in each arrival order.",
              "voice": "Its line for half past nine says silver. So O one gets silver, in each arrival order.",
              "mark": ["page"], "notes": [["left", "versioned table: o-1=silver", "mint"]]},
             {"say": "In the code, the notebook is a versioned table. It keeps each value of a key with its timestamp.",
              "mark": ["page"], "line": [0, 1, 2, 3, 4]},
             {"say": "The join takes the newest version with a timestamp at or before the order. That is the tier in force at the time of the order.",
              "mark": ["page"], "line": [5, 6]},
             {"say": "The notebook keeps seven days of lines. An older order gets no tier in a left join, and an inner join drops it.",
              "mark": ["page"], "line": [7], "notes": [["top", "older than 7 days: null", "danger"]]},
         ]},
        {"part": 1, "title": "A grace period waits for late tier changes",
         "chips": ["`Joined.withGracePeriod(...)`", "Case B: only the grace gave gold", "`o-9` still waits"],
         "show": BASE, "set": dict(START, board={"rows": ["Mira", "gold"]}), "links": NOVIEW,
         "code": {"title": "TierJoinDemo.kt", "lines": cut("tjoin",
             "var joined = Joined.with(...)",
             "if (grace != null) joined =",
             "  joined.withGracePeriod(grace)",
             "// hold each order this long ...",
             "builder.stream(\"orders\", consumed)",
             "  .leftJoin(tiers, ..., joined)")},
         "beats": [
             {"say": "Versions fix late orders. They do not fix late tier changes, as in case B.",
              "mark": ["page"], "notes": [["top", "versions fix late orders only", "danger"]]},
             {"say": "So Anna can hold each order for a few minutes before she reads the notebook. Then a late line can still count.",
              "mark": ["anna"], "line": [1, 2, 3]},
             {"say": "In the code, that is a grace period on the join. In case B, it gave gold for the order of two minutes past ten.",
              "mark": ["anna"], "line": [0, 1, 2, 5]},
             {"say": "The cost is time: order `o-9` of half past ten had no line yet in the grace column. It still waited for stream time to move.",
              "voice": "The cost is time: order O nine of half past ten had no line yet in the grace column. It still waited for stream time to move.",
              "mark": ["till"], "notes": [["right", "o-9: still waits", "plain"]]},
             {"say": "Now a card check needs a lookup of two tables.",
              "mark": ["anna"]},
         ]},
        # ================= part 3: two tables join into a live view
        {"part": 2, "title": "Two tables join into a live view",
         "chips": ["A foreign-key join", "Cards: card to account", "No co-partitioning needed"],
         "show": BASE + ["view"], "set": dict(START, board={"rows": ["acct-1", "silver"]}, view={"rows": ["card-1", "card-2"]}),
         "links": {T_B: "hide"},
         "code": {"title": "ViewJoinDemo.kt", "lines": cut("vjoin",
             "val tiers =",
             "  builder.table(\"account-tiers\", consumed)",
             "builder.table(\"cards\", consumed)",
             "  .join(tiers,",
             "    Function<...> { account -> account },",
             "    ValueJoiner<...> { account, tier ->",
             "  .toStream()",
             "  .to(\"card-tiers\", ...)")},
         "beats": [
             {"say": "A card check wants one lookup: from the card to the tier of its account.",
              "mark": ["view"], "notes": [["top", "card to account to tier", "plain"]]},
             {"say": "One team keeps the cards, from card to account. Another team keeps the tiers, from account to tier.",
              "mark": ["board"], "line": [0, 1, 2]},
             {"say": "A view in a database can refresh the full join on a schedule, and it is old in between. Here, each change corrects the view at once.",
              "mark": ["view"], "move": [[B_V, "write", 0]], "notes": [["top", "the view keeps up", "mint"]]},
             {"say": "The account sits inside the value of each card. So the join takes a function that reads the account out of the card.",
              "mark": ["view"], "line": [3, 4]},
             {"say": "In the code, that is a foreign-key join. It needs no co-partitioning, because Kafka Streams moves the changes through internal topics.",
              "mark": ["view"], "line": [3, 4, 5], "notes": [["left", "a foreign-key join", "plain"]]},
         ]},
        {"part": 2, "title": "One tier change updates each card",
         "chips": ["`acct-1` becomes gold: 2 rows", "A delete gives a tombstone", "40 cards give 40 updates"],
         "flat": {"code": {"title": "Output of ViewJoinDemo", "lines": cut("box2 run_ViewJoinDemo",
             "cards: card-1, card-2 on acct-1",
             "  ... card-1 -> acct-1 silver, card-2 -> acct-1 silver",
             "tier: acct-1 becomes gold",
             "  ... card-1 -> acct-1 gold, card-2 -> acct-1 gold",
             "card: card-2 is deleted",
             "  ... card-2 -> (deleted)",
             "tier: acct-1 is deleted",
             "  ... card-1 -> (deleted), card-3 -> (deleted)")}},
         "beats": [
             {"say": "`ViewJoinDemo` prints each change of the view. Make a guess: how many rows change when `acct-1` becomes gold?",
              "voice": "View join demo prints each change of the view. Make a guess: how many rows change when account one becomes gold?",
              "line": [0, 1]},
             {"say": "Two rows: `card-1` and `card-2`. One change on the side of the tiers reaches each card of the account.",
              "voice": "Two rows: card one and card two. One change on the side of the tiers reaches each card of the account.",
              "line": [2, 3]},
             {"say": "A deleted card gives a deleted row. A deleted account deleted two rows: `card-1` and `card-3`.",
              "voice": "A deleted card gives a deleted row. A deleted account deleted two rows: card one and card three.",
              "line": [4, 5, 6, 7]},
             {"say": "A deleted row comes out as a tombstone: a record with a key and no value. A compacted topic then removes the key.",
              "line": [5, 7]},
             {"say": "That spread is the cost: forty cards give forty updates. Two hundred thousand shops in one category give two hundred thousand.",
              "line": [3]},
         ]},
        # ================= part 4: same partition, or no match
        {"part": 3, "title": "Ben sees only his own partition number",
         "chips": ["One task, one partition number", "Same count, same partitioner", "Java: murmur2, modulo the count"],
         "show": BASE + ["ben"], "set": START, "links": {B_V: "hide"},
         "beats": [
             {"say": "The shop gets busy, and Ben opens a second counter. In the code, each counter is a task.",
              "mark": ["ben"], "move": [[T_B, "req", 0]], "notes": [["right", "Ben: a second task", "sand"]]},
             {"say": "Each task joins one partition number of each topic, and it sees nothing else.",
              "mark": ["ben"], "notes": [["top", "one partition number each", "plain"]]},
             {"say": "So an order meets the tier of its regular only if the two records have the same partition number.",
              "mark": ["till"], "move": [[T_A, "req", 0]]},
             {"say": "Two topics with the same partition count and the same partitioner are co-partitioned.",
              "mark": ["anna", "ben"], "notes": [["top", "co-partitioned topics", "mint"]]},
             {"say": "The Java producer hashes the key with murmur two, modulo the partition count. What if one side uses another count or another rule?",
              "mark": ["till"]},
         ]},
        {"part": 3, "title": "Another partitioner misses 66.9%, with no error",
         "chips": ["`CoPartitionDemo`: 10,000 keys", "Kafka checks the count", "It cannot check the partitioner"],
         "callout": ["warn", "Rule", "Kafka Streams checks the partition count. It cannot check the partitioner."],
         "flat": {"code": {"title": "Output of CoPartitionDemo", "lines": cut("copart box3 run_CoPartitionDemo",
             "fun partitionFor(key: String, partitions: Int): Int =",
             "  Utils.toPositive(Utils.murmur2(...)) % partitions",
             "orders 3, tiers 3, both Java producers ... (0.0%)",
             "orders 3, tiers 2, both Java producers ... (67.1%)",
             "orders 6, tiers grown from 6 to 12 ... (50.1%)",
             "orders 3 (Java), tiers 3 (librdkafka default) ... (66.9%)")}},
         "beats": [
             {"say": "`CoPartitionDemo` places ten thousand keys with two rules, and it counts the keys on another partition number. Make a guess for each case.",
              "voice": "Co partition demo places ten thousand keys with two rules, and it counts the keys on another partition number. Make a guess for each case.",
              "line": [0, 1]},
             {"say": "Three and three partitions with two Java producers: zero percent. Three and two partitions: sixty-seven point one percent.",
              "line": [2, 3]},
             {"say": "Six partitions grown to twelve: fifty point one percent. Kafka Streams sees the different counts in these two cases, and it stops at start.",
              "line": [3, 4]},
             {"say": "Now three and three partitions, but one side uses the default of librdkafka, a C library. Sixty-six point nine percent miss.",
              "voice": "Now three and three partitions, but one side uses the default of lib R D Kafka, a C library. Sixty-six point nine percent miss.",
              "line": [5]},
             {"say": "That case starts with no error, and two orders in three find no tier.",
              "line": [5]},
         ]},
        {"part": 3, "title": "Same rule, or a table in each counter",
         "chips": ["`murmur2_random` in each client", "A repartition or a foreign key", "`GlobalKTable`: no versions"],
         "show": BASE + ["ben"], "set": START, "links": {B_V: "hide"},
         "code": {"title": "TierEnrichment.kt, buildGlobal", "lines": cut("tier",
             "val tiers = builder.globalTable(",
             "  TIERS, Consumed.with(...),",
             "  Materialized.`as`<...>(STORE),",
             "builder.stream(ORDERS, ...)",
             "  .leftJoin(tiers,",
             "    ... { customer, _ -> customer }, joiner)")},
         "beats": [
             {"say": "The first way out: give each till the same rule. Set `murmur2_random` in each Go, Python or C producer.",
              "voice": "The first way out: give each till the same rule. Set murmur two random in each Go, Python or C producer.",
              "mark": ["till"], "notes": [["right", "murmur2_random: Java compatible", "mint"]]},
             {"say": "Or repartition one side to the right count, for one more write and read of each record. For two tables, use a foreign-key join.",
              "mark": ["anna", "ben"]},
             {"say": "Or give each counter its own full copy of a small table. In the code, that is a `GlobalKTable`.",
              "voice": "Or give each counter its own full copy of a small table. In the code, that is a global K table.",
              "mark": ["board"], "line": [0, 1, 2]},
             {"say": "Its joins need no co-partitioning, because each instance holds the full table. The join looks up the row by the key of the order.",
              "mark": ["ben"], "line": [3, 4, 5]},
             {"say": "But a global table has no versions, so the fix for late orders is not there. Then a stolen card comes in.",
              "mark": ["page"], "notes": [["top", "global table: no versions", "danger"]]},
         ]},
        # ================= part 5: store the pattern, stream the events
        {"part": 4, "title": "One sticky note for each card",
         "chips": ["A state machine for each card", "0 to 3 declines", "Older than 2 minutes: dropped"],
         "show": BASE + ["note"], "set": dict(START, board={"rows": ["Mira", "gold"]}, note={"total": "0"}), "links": NOVIEW,
         "code": {"title": "CepDemo.kt", "lines": cut("cep",
             "if (declines.isNotEmpty() && ...",
             "  ... > within) declines.clear()",
             "if (!e.approved) {",
             "  declines += e.at",
             "  return null",
             "val match = if (declines.size == 3)",
             "  \"MATCH ${e.card}: ...\" else null",
             "declines.clear()")},
         "beats": [
             {"say": "A fraudster tries small payments with a stolen card until one is approved. So three declines and then an approval, within two minutes, mean an alarm.",
              "mark": ["till"], "move": [[T_A, "req", 0]], "notes": [["top", "3 declines, then approved", "plain"]]},
             {"say": "Anna keeps one sticky note for each card. Each decline adds one to the note.",
              "mark": ["note"], "set": {"note": {"total": "1"}}, "line": [2, 3, 4], "notes": [["right", "the note: one card", "sand"]]},
             {"say": "An approval with three declines on the note is a match. An approval with fewer declines sets the note back to zero.",
              "mark": ["note"], "set": {"note": {"total": "3"}}, "line": [5, 6, 7]},
             {"say": "A decline older than two minutes drops off the note.",
              "mark": ["note"], "line": [0, 1]},
             {"say": "In the code, the note is a small state machine for each card. The pattern stays, and the events flow past it: complex event processing.",
              "mark": ["note"], "notes": [["left", "complex event processing", "plain"]]},
         ]},
        {"part": 4, "title": "Card 1 matches, and card 4 comes too late",
         "chips": ["`CepDemo`: 12 results", "`card-1`: `MATCH`", "A longer window costs memory"],
         "flat": {"code": {"title": "Output of CepDemo", "lines": cut("box4 run_CepDemo",
             "10:00:00 card-1  declined state 1 declines",
             "10:00:20 card-1  declined state 2 declines",
             "10:00:41 card-1  declined state 3 declines",
             "10:00:50 card-1  approved state 0 declines MATCH ...",
             "10:01:20 card-3  approved state 0 declines",
             "10:01:40 card-4  declined state 1 declines",
             "10:02:40 card-4  declined state 3 declines",
             "10:04:10 card-4  approved state 0 declines")}},
         "beats": [
             {"say": "`CepDemo` fed twelve results for four cards. `card-1` had three declines, and an approval at fifty seconds past ten.",
              "voice": "C E P demo fed twelve results for four cards. Card one had three declines, and an approval at fifty seconds past ten.",
              "line": [0, 1, 2, 3]},
             {"say": "That was a match. `card-3` had only two declines and an approval: no match.",
              "voice": "That was a match. Card three had only two declines and an approval: no match.",
              "line": [3, 4]},
             {"say": "`card-4` also had three declines and an approval. Make a guess: is it a match?",
              "voice": "Card four also had three declines and an approval. Make a guess: is it a match?",
              "line": [5, 6, 7]},
             {"say": "No. The approval came two and a half minutes after the first decline, so the partial match was gone.",
              "line": [7]},
             {"say": "In FlinkCEP, the pattern library of Flink, `next` wants the very next event. A longer window costs memory and delay.",
              "voice": "In Flink C E P, the pattern library of Flink, next wants the very next event. A longer window costs memory and delay.",
              "line": []},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Kafka", "10 of 11 tests fail, then pass", "Two files to write"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box0 box1 box2 box3 box4 run_stub",
             "./gradlew :kafka:test --tests 'sfz.stream.l06.*'",
             "11 tests completed, 10 failed",
             "labs/kafka/src/main/kotlin/sfz/stream/l06/TierEnrichment.kt",
             "labs/kafka/src/main/kotlin/sfz/stream/l06/CoPartitioning.kt",
             "./gradlew :kafka:test --tests 'sfz.stream.l06.*'",
             "./gradlew :kafka:demo -Pmain=...WindowJoinDemoKt",
             "./gradlew :kafka:demo -Pmain=...TierJoinDemoKt",
             "./gradlew :kafka:demo -Pmain=...CepDemoKt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of the lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of the lab with Gradle.",
              "line": [0]},
             {"say": "On the test Mac, 10 of the 11 tests failed at first. They need no Kafka.",
              "voice": "On the test Mac, ten of the eleven tests failed at first. They need no Kafka.",
              "line": [1]},
             {"say": "In `TierEnrichment.kt`, keep the tiers in a versioned store. Then write the join with a global table.",
              "voice": "In tier enrichment dot K T, keep the tiers in a versioned store. Then write the join with a global table.",
              "line": [2]},
             {"say": "In `CoPartitioning.kt`, write the partition of a key, the share of misses and the start check. Then all 11 tests pass.",
              "voice": "In co partitioning dot K T, write the partition of a key, the share of misses and the start check. Then all eleven tests pass.",
              "line": [3, 4]},
             {"say": "Last, run the demos with the demo task of Gradle, and compare the output with the video.",
              "line": [5, 6, 7]},
         ]},
        {"part": 4, "title": "Each hold has its line, and Mira gets silver",
         "chips": ["A versioned table for money", "The partitioner of each producer", "A state machine for a pattern"],
         "show": BASE, "set": dict(START, board={"rows": ["Mira", "gold"]}, pin={"letters": 1}), "links": NOVIEW,
         "beats": [
             {"say": "The next morning, each hold has its line within its window, and the tray stays small.",
              "mark": ["pin"], "move": [[A_P, "req", 0]]},
             {"say": "Mira gets silver for her order of half past nine, in each rerun.",
              "mark": ["page"], "move": [[A_N, "back", 0, "back"]], "notes": [["left", "o-1=silver in each rerun", "mint"]]},
             {"say": "In your code, look for a join with a `KTable` where the result is money. Ask what happens when you rebuild the output.",
              "voice": "In your code, look for a join with a K table where the result is money. Ask what happens when you rebuild the output.",
              "mark": ["board"], "notes": [["top", "which join reads the board?", "mint"]]},
             {"say": "Then check the partitioner of each producer that is not in Java.",
              "mark": ["till"]},
             {"say": "For a pattern such as many failed logins, use a pattern library or a small state machine for each key.",
              "mark": ["anna"]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "tumbling", "warning", "processing", "partitioning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if len(re.split(r"(?<=[.!?])\s+", bt["say"].strip())) != len(re.split(r"(?<=[.!?])\s+", t.strip())):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have a different number of sentences")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/stream-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
