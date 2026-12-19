#!/usr/bin/env python3
"""The story video of txn-06, "Serial execution: Redis MULTI, WATCH and Lua": writes content/story/txn-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/txn06_stage.py): the same post office, the
same clerk, the same two windows and the same card, and it plays alone.

The plan:
- The place: the post office of Redis. Your payments app keeps the prepaid card balance:7 there, with 100 on it.
- The people: Rosa, the one clerk (the one thread of Redis). Two copies of your app, pod A and pod B, stand at two windows; they have no names.
- The stake: a coffee for 30 at pod A and fuel for 50 at pod B, at the same moment. The card must end at 20, but it pays 80 and goes down by only 50.
- Steps 1 to 3 (part 1): one clerk, one form at a time, so no form needs a lock; the H-Store case (disk, interactive clients, stored procedures); redis-benchmark: one waiting window gets about 25,000 answers a second, the thread runs millions.
- Steps 4 to 6 (part 2): two forms from one pod are two transactions; Rosa serves pod B between the GET and the SET; a lost update in redis-cli; DECRBY loses nothing but has no floor (-10).
- Steps 7 to 10 (part 3): MULTI hands over a stack of forms; a stack cannot decide (QUEUED) and does not roll back (EXECABORT for a bad form); WATCH marks the card, and EXEC answers nil; the check-and-set loop of WatchTransfer.java; IFEQ and INCREX for one key.
- Steps 11 to 13 (part 4): a Lua script is an instruction sheet that Rosa follows to its end; EVAL with KEYS and ARGV; 207,684 to 230,415 transfers a second; a script stops each window; EVALSHA, NOSCRIPT after SCRIPT FLUSH, and the reload in ScriptedLedger.kt; functions since 7.0.
- Steps 14 and 15 (part 5): a pipeline fills the wait (1,617 ms against 8.6 ms), and it is not a transaction; Redis Cluster: 16,384 hash slots, CROSSSLOT, a hash tag.
- Steps 16 and 17: how to do it on your computer; the return.
- The first fix that fails: one form (DECRBY) loses nothing, but it cannot check the balance first: the third debit takes the card to -10. Then a stack of forms (MULTI/EXEC): a GET in the stack answers only QUEUED, so pod A cannot decide from it.
- The turn: WATCH marks the card, and EXEC runs nothing if anybody wrote it (check-and-set). Better: a Lua script, so the read, the test and the write are one command on the one thread.
- The real thing: the redis-cli boxes (GET and SET, DECRBY, MULTI/EXEC, WATCH and nil, EVALSHA and NOSCRIPT, CROSSSLOT), WatchTransfer.transfer and ScriptedLedger.transfer of the lab, redis-benchmark and PipelineDemo output, in code panels.
- The cost or the limit: a batch does not roll back; a WATCH clash costs one more round; a long script stops each window; one waiting window leaves the thread idle; one thread is one core, and the keys of one transaction must share a slot.
- The return: back at the windows, the coffee and the fuel both pay, and the card shows 20. In your code, look for a GET followed by a SET of the same key.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from txn06_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-05/run")   # the txn-06 runs (bench06, pipe06, sol06, stub06) sit here
LESSON = json.loads((ROOT / "content/lessons/txn-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + (c.get("alt", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "watch": (LAB / "solution/java/sfz/txn/l06/WatchTransfer.java").read_text(),
    "ledger": (LAB / "solution/kotlin/sfz/txn/l06/ScriptedLedger.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join(LESSON["lab"]["steps"]) + "\n" + "\n".join(LESSON["lab"]["files"])
             + "\n" + LESSON["sections"][4]["try"]["code"].get("run", "")).replace("`", ""),
    "task": "cd labs && ./gradlew :redis:test --tests 'sfz.txn.l06.*'",
}
if RUN.exists():
    for f in RUN.glob("*06.txt"):
        SRC["run_" + f.stem] = f.read_text()
RUNS = " ".join(k for k in SRC if k.startswith("run_"))


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A, B = "a", "b"
BASE = ["rosa", "pa", "pb", "card"]
C100 = {"card": {"total": "100"}}

things = json.loads(json.dumps(STAGE["things"]))
# the watch list stands clear of the counter, so the mark on it shows (the stage puts it behind the counter); it takes the free place of the stack, in front
things["watch"]["at"] = [4, -4]
things["watch"].pop("tag", None)

SEQ_RACE = seq(["Pod A", "Rosa", "Pod B"], [
    {"from": "Pod A", "to": "Rosa", "label": "GET balance:7"},
    {"from": "Rosa", "to": "Pod A", "label": "100", "kind": "reply"},
    {"from": "Pod B", "to": "Rosa", "label": "GET balance:7"},
    {"from": "Rosa", "to": "Pod B", "label": "100", "kind": "reply"},
    {"from": "Pod A", "to": "Rosa", "label": "SET balance:7 70"},
    {"from": "Pod B", "to": "Rosa", "label": "SET balance:7 50"},
], label="Each form runs alone, but the two pods take turns between their forms")

STORY = {
    "slug": "txn-06", "lesson": "txn-06", "section": 0,
    "title": "One clerk, two windows, one card: serial execution in Redis",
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
        # ================= part 1: one thread, one transaction at a time, no locks
        {"part": 0, "title": "One clerk, two windows, and one card pays twice",
         "chips": ["Redis: one thread", "`balance:7` holds 100", "Two debits at one moment"],
         "show": BASE, "set": C100,
         "beats": [
             {"say": "Your payments app keeps its balances at a post office. One clerk, Rosa, serves each window in turn.",
              "mark": ["rosa"], "notes": [["top", "one clerk, many windows", "sand"]]},
             {"say": "Your app runs as two copies, pod A and pod B, so payments go on when one machine fails.",
              "mark": ["pa", "pb"], "notes": [["left", "pod A", "sand"], ["right", "pod B", "sand"]]},
             {"say": "In the code, the post office is Redis, Rosa is its one thread, and each form is one command.",
              "mark": ["rosa"], "move": [[A, "req", 0], [A, "back", 1100, "back"]],
              "notes": [["top", "Rosa: the one thread", "sand"]]},
             {"say": "The prepaid card `balance:7` holds 100. A coffee for 30 comes to pod A, and fuel for 50 comes to pod B.",
              "voice": "The prepaid card, balance seven, holds one hundred. A coffee for thirty comes to pod A, and fuel for fifty comes to pod B.",
              "mark": ["card"], "notes": [["top", "balance:7 holds 100", "sand"]]},
             {"say": "Both pay at the same moment, so the card must end at 20. Make a guess: does it?",
              "voice": "Both pay at the same moment, so the card must end at twenty. Make a guess: does it?",
              "mark": ["card"], "move": [[A, "req", 0], [B, "req", 300]]},
         ]},
        {"part": 0, "title": "One form at a time needs no lock",
         "chips": ["Serial execution", "`io_threads_active:0`", "The thread must never wait"],
         "show": BASE, "set": C100,
         "code": {"title": "INFO on the test Mac", "lines": cut("text",
             "io_threads_active:0")},
         "beats": [
             {"say": "Rosa finishes one form before she takes the next. So two forms never mix, and no form needs a lock.",
              "mark": ["rosa"], "move": [[A, "req", 0], [A, "back", 900, "back"], [B, "req", 1500], [B, "back", 2400, "back"]]},
             {"say": "That is serial execution: run each transaction to its end, on one thread. Each result equals a one-at-a-time order.",
              "mark": ["rosa"], "notes": [["top", "serial execution: no locks", "mint"]]},
             {"say": "On the test Mac, `INFO` gave `io_threads_active:0`. So in Redis, each command is a transaction of its own.",
              "voice": "On the test Mac, the info command gave I O threads active zero. So in Redis, each command is a transaction of its own.",
              "mark": ["rosa"], "line": [0]},
             {"say": "Classic databases did not work this way. Data lived on disk, and the program sent one statement, thought, and sent the next.",
              "mark": ["pa"], "notes": [["left", "a window that thinks", "danger"]]},
             {"say": "The H-Store paper made the case for the change. With the data in memory, its one-thread sites ran 70,416 order transactions a second, against 850.",
              "voice": "The H store paper made the case for the change. With the data in memory, its one-thread sites ran about seventy thousand order transactions a second, against eight hundred fifty.",
              "mark": ["rosa"], "notes": [["top", "70,416 against 850", "plain"]]},
         ]},
        {"part": 0, "title": "A window that waits leaves Rosa idle",
         "chips": ["`redis-benchmark`, three runs", "1 client: 24,420 to 25,445 a second", "The thread waits for the client"],
         "show": BASE, "set": C100,
         "code": {"title": "redis-benchmark on the test Mac", "lines": cut("box1 " + RUNS,
             "redis-benchmark -q -t set -n 20000 -c 1",
             "SET: 24420.02 requests per second...",
             "SET: 229357.80 requests per second...",
             "SET: 2242152.50 requests per second...",
             "EVAL local b = ... 2 acct:a acct:b 1:...",
             "  216919.73 requests per second...")},
         "beats": [
             {"say": "The condition is strict. Each transaction must arrive complete, and Rosa must never wait for a window in the middle.",
              "mark": ["rosa"]},
             {"say": "What does one window that waits for each answer get? On the test Mac, 24,420 to 25,445 forms a second.",
              "voice": "What does one window that waits for each answer get? On the test Mac, about twenty-five thousand forms a second.",
              "mark": ["pa"], "line": [0, 1], "move": [[A, "req", 0], [A, "back", 700, "back"]],
              "notes": [["left", "1 window: about 25,000", "plain"]]},
             {"say": "Each request took a median of 0.039 milliseconds, almost all of it a round trip. So Rosa had little to do.",
              "voice": "Each request took a median of zero point zero three nine milliseconds, almost all of it a round trip. So Rosa had little to do.",
              "mark": ["rosa"], "line": [1]},
             {"say": "Fifty windows got 224,467 to 233,645. Fifty windows with 16 forms at a time got 2.23 to 2.28 million.",
              "voice": "Fifty windows got about two hundred thirty thousand. Fifty windows with sixteen forms at a time got about two point two million.",
              "mark": ["pb"], "line": [2, 3], "notes": [["right", "the thread: millions", "mint"]]},
             {"say": "And fifty windows that each ran a full transfer as one script got 207,684 to 230,415 a second.",
              "voice": "And fifty windows that each ran a full transfer as one script got over two hundred thousand a second.",
              "mark": ["script"], "add": ["script"], "line": [4, 5]},
         ]},
        # ================= part 2: two commands are two transactions
        {"part": 1, "title": "Rosa serves pod B between GET and SET",
         "chips": ["`get`, then `set`, from two pods", "Both GETs read 100", "The last SET wins"],
         "show": BASE, "set": C100,
         "code": {"title": "two redis-cli prompts", "lines": cut("box2",
             "SET balance:7 100",
             "GET balance:7",
             "GET balance:7",
             "SET balance:7 70",
             "SET balance:7 50",
             "GET balance:7",
             "\"50\"")},
         "beats": [
             {"say": "Each pod sends a GET form, checks the balance, and then sends a SET form.",
              "voice": "Each pod sends a get form, checks the balance, and then sends a set form.",
              "mark": ["pa", "pb"]},
             {"say": "Rosa answers the GET of pod A with 100. Then she serves pod B, and its GET also reads 100.",
              "voice": "Rosa answers the get of pod A with one hundred. Then she serves pod B, and its get also reads one hundred.",
              "mark": ["rosa"], "line": [1, 2],
              "move": [[A, "req", 0], [A, "back", 800, "back"], [B, "req", 1400], [B, "back", 2200, "back"]]},
             {"say": "Pod A writes 70. Then pod B writes 50, on top of it.",
              "voice": "Pod A writes seventy. Then pod B writes fifty, on top of it.",
              "mark": ["card"], "line": [3, 4], "set": {"card": {"total": "50"}},
              "move": [[A, "req", 0], [B, "req", 1200]]},
             {"say": "Rosa runs each form to its end. But nothing keeps the next form of pod A behind its last one.",
              "mark": ["rosa"], "line": [5, 6], "notes": [["top", "two forms: two transactions", "danger"]]},
         ]},
        {"part": 1, "title": "The order of the four forms loses 30",
         "chips": ["GET, GET, SET, SET", "Each form alone is safe", "The order is the bug"],
         "flat": {"svg": SEQ_RACE},
         "code": {"title": "two redis-cli prompts", "lines": cut("box2",
             "GET balance:7",
             "GET balance:7",
             "SET balance:7 70",
             "SET balance:7 50")},
         "beats": [
             {"say": "Here is the order on one line. Pod A reads 100, and then pod B reads 100 too.",
              "voice": "Here is the order on one line. Pod A reads one hundred, and then pod B reads one hundred too.",
              "n": 4, "hi": ["m0", "m1", "m2", "m3"], "line": [0, 1]},
             {"say": "Pod A writes 70. Pod B writes 50, from its old read, and the 70 is gone.",
              "voice": "Pod A writes seventy. Pod B writes fifty, from its old read, and the seventy is gone.",
              "n": 6, "hi": ["m4", "m5"], "line": [2, 3]},
             {"say": "Rosa ran each form alone. The bug is the order of the forms, not one form.",
              "n": 6},
         ]},
        {"part": 1, "title": "The card paid 80, but dropped only 50",
         "chips": ["A read, a check, a write", "The card shows 50", "No lock stops it"],
         "show": BASE, "set": {"card": {"total": "50"}},
         "code": {"title": "the debit of each pod, Kotlin", "lines": cut("text",
             "val balance = redis.get(\"balance:7\")",
             "  !!.toLong()",
             "if (balance >= amount) redis.set(",
             "  \"balance:7\", (balance - amount)",
             "  .toString())")},
         "beats": [
             {"say": "The card paid 80, but the balance went down by only 50. That is a lost update.",
              "voice": "The card paid eighty, but the balance went down by only fifty. That is a lost update.",
              "mark": ["card"], "notes": [["top", "paid 80, dropped 50", "danger"]]},
             {"say": "Here is the code of each pod. The client `redis` is a Jedis client, and `get` and `set` send one command each.",
              "voice": "Here is the code of each pod. The redis object is a Jedis client, and get and set send one command each.",
              "mark": ["pa"], "line": [0, 1, 2, 3, 4]},
             {"say": "The pod reads the balance, decides in its own memory, and writes the result.",
              "mark": ["pa"], "line": [0, 2]},
             {"say": "Between the two commands, Redis serves other clients. No lock stops the second pod.",
              "mark": ["pb"], "move": [[B, "req", 0]], "notes": [["right", "no lock in between", "danger"]]},
         ]},
        {"part": 1, "title": "One form loses nothing, but it has no floor",
         "chips": ["`DECRBY balance:7 30`", "70, 20, then -10", "No check before the write"],
         "show": BASE, "set": C100,
         "code": {"title": "one redis-cli prompt", "lines": cut("box2",
             "SET balance:7 100",
             "DECRBY balance:7 30",
             "DECRBY balance:7 50",
             "DECRBY balance:7 30",
             "(integer) 70",
             "(integer) 20",
             "(integer) -10")},
         "beats": [
             {"say": "A first fix: one form that reads and writes. `DECRBY` takes an amount off the key inside one command.",
              "voice": "A first fix: one form that reads and writes. Decrement by takes an amount off the key inside one command.",
              "mark": ["card"], "line": [1]},
             {"say": "From 100, three debits answered 70, 20 and -10. No debit was lost.",
              "voice": "From one hundred, three debits answered seventy, twenty and minus ten. No debit was lost.",
              "mark": ["card"], "line": [1, 2, 3, 4, 5, 6], "set": {"card": {"total": "-10"}},
              "move": [[A, "req", 0], [B, "req", 500], [A, "req", 1000]]},
             {"say": "But the third debit took the card below zero. `DECRBY` has no floor, and a check needs the value before the write.",
              "voice": "But the third debit took the card below zero. Decrement by has no floor, and a check needs the value before the write.",
              "mark": ["card"], "line": [6], "notes": [["top", "DECRBY has no floor: -10", "danger"]]},
             {"say": "So the decision needs a read, a test and a write, with nothing in between. Can a stack of forms do that?",
              "mark": ["rosa"], "notes": [["top", "read, test, write together", "mint"]]},
         ]},
        # ================= part 3: MULTI/EXEC and WATCH
        {"part": 2, "title": "A stack of forms runs in one go",
         "chips": ["`MULTI` ... `EXEC`", "Each command answers QUEUED", "Nobody runs in the middle"],
         "show": BASE + ["stack"], "set": {"card": {"total": "100"}},
         "code": {"title": "a transfer as one batch", "lines": cut("text",
             "MULTI",
             "DECRBY acct:a 3000",
             "INCRBY acct:b 3000",
             "EXEC")},
         "beats": [
             {"say": "Pod A hands Rosa a stack of forms. The first form, `MULTI`, starts the batch.",
              "voice": "Pod A hands Rosa a stack of forms. The first form, multi, starts the batch.",
              "mark": ["stack"], "line": [0], "move": [[A, "req", 0]]},
             {"say": "Each form after it answers `QUEUED` and does not run.",
              "voice": "Each form after it answers queued and does not run.",
              "mark": ["stack"], "line": [1, 2], "move": [[A, "req", 0], [A, "back", 600, "back"], [A, "req", 1000], [A, "back", 1600, "back"]]},
             {"say": "At `EXEC`, Rosa does the full stack in one go. The docs say that other clients never run in the middle.",
              "voice": "At exec, Rosa does the full stack in one go. The docs say that other clients never run in the middle.",
              "mark": ["rosa"], "line": [3], "move": [[A, "req", 0], [A, "back", 900, "back"]],
              "notes": [["top", "EXEC: the stack at once", "mint"]]},
             {"say": "A transfer fits well: take 3000 from `acct:a`, and add 3000 to `acct:b`.",
              "voice": "A transfer fits well: take three thousand from account A, and add three thousand to account B.",
              "mark": ["stack"], "line": [1, 2]},
         ]},
        {"part": 2, "title": "A stack cannot decide and does not roll back",
         "chips": ["A GET in MULTI answers QUEUED", "A failed command does not undo the others", "EXECABORT runs nothing"],
         "show": BASE + ["stack"], "set": {"card": {"total": "100"}},
         "code": {"title": "terminal 1, two batches", "lines": cut("box3",
             "MULTI",
             "DECRBY acct:a 3000",
             "INCR acct:note",
             "INCRBY acct:b 3000",
             "1) (integer) 7000",
             "2) (error) ERR value is not an integer",
             "3) (integer) 3000",
             "(error) EXECABORT Transaction discarded...")},
         "beats": [
             {"say": "But a GET in the stack also answers only `QUEUED`. Its value comes back after `EXEC`, too late to decide.",
              "voice": "But a get in the stack also answers only queued. Its value comes back after exec, too late to decide.",
              "mark": ["pa"], "move": [[A, "back", 0, "back"]], "notes": [["left", "GET in MULTI: QUEUED", "danger"]]},
             {"say": "And a stack does not roll back. In the box, an `INCR` on the text `hello` failed inside the batch.",
              "voice": "And a stack does not roll back. In the box, an increment on the text hello failed inside the batch.",
              "mark": ["stack"], "line": [0, 1, 2, 3]},
             {"say": "The debit and the credit around it still ran. The docs say it plainly: Redis does not support rollbacks.",
              "mark": ["stack"], "line": [4, 5, 6], "notes": [["top", "no rollback", "danger"]]},
             {"say": "A form with a wrong number of arguments fails at once. Then `EXEC` answers `EXECABORT`, and nothing runs.",
              "voice": "A form with a wrong number of arguments fails at once. Then exec answers exec abort, and nothing runs.",
              "mark": ["rosa"], "line": [7]},
             {"say": "So how can pod A decide from a read, and still be safe?",
              "mark": ["pa"]},
         ]},
        {"part": 2, "title": "WATCH turns a clash into nil",
         "chips": ["`WATCH balance:7`", "EXEC answers nil if the key changed", "Nothing ran: 2000, not -1000"],
         "show": BASE + ["watch"], "set": {"card": {"total": "10000"}},
         "code": {"title": "terminal 1, with WATCH", "lines": cut("box3",
             "SET balance:7 10000",
             "WATCH balance:7",
             "GET balance:7",
             "MULTI",
             "DECRBY balance:7 3000",
             "EXEC",
             "(nil)",
             "\"2000\"")},
         "beats": [
             {"say": "Pod A asks Rosa to `WATCH` the card. She marks the name of pod A if anybody writes the card.",
              "voice": "Pod A asks Rosa to watch the card. She marks the name of pod A if anybody writes the card.",
              "mark": ["watch"], "line": [1], "move": [[A, "req", 0]], "notes": [["top", "WATCH: a mark, no lock", "sand"]]},
             {"say": "Pod A reads 10000 and decides that a debit of 3000 fits.",
              "voice": "Pod A reads ten thousand and decides that a debit of three thousand fits.",
              "mark": ["pa"], "line": [2], "move": [[A, "back", 0, "back"]]},
             {"say": "Then pod B takes 8000 with `DECRBY`, and the card shows 2000. Rosa marks the watch list.",
              "voice": "Then pod B takes eight thousand with decrement by, and the card shows two thousand. Rosa marks the watch list.",
              "mark": ["pb"], "set": {"card": {"total": "2000"}, "watch": {"rows": [{"mark": "bad"}, {}, {}]}},
              "move": [[B, "req", 0]], "notes": [["right", "pod B: 8000 off", "plain"]]},
             {"say": "Pod A sends `MULTI`, the debit and `EXEC`. The answer is nil: nothing ran.",
              "voice": "Pod A sends multi, the debit and exec. The answer is nil: nothing ran.",
              "mark": ["pa"], "line": [3, 4, 5, 6], "move": [[A, "req", 0], [A, "back", 900, "back"]],
              "notes": [["left", "EXEC: (nil)", "mint"]]},
             {"say": "So the card shows 2000, not -1000. The docs count an expiry and an eviction as writes too.",
              "voice": "So the card shows two thousand, not minus one thousand. The docs count an expiry and an eviction as writes too.",
              "mark": ["card"], "line": [7], "notes": [["top", "2000, not -1000", "mint"]]},
         ]},
        {"part": 2, "title": "On nil, read again and decide again",
         "chips": ["`WatchTransfer.transfer`", "Check-and-set: optimistic", "A clash costs one more round"],
         "callout": ["insight", "Rule", "On nil, read again and decide again."],
         "show": BASE + ["watch"], "set": {"card": {"total": "2000"}, "watch": {"rows": [{"mark": "bad"}, {}, {}]}},
         "code": {"title": "WatchTransfer.java", "lines": cut("watch",
             "tx.watch(from);",
             "long balance = parse(tx.get(from).get());",
             "if (balance < amount) {",
             "tx.multi();",
             "tx.decrBy(from, amount);",
             "tx.incrBy(to, amount);",
             "if (tx.exec() != null) return new Result(...")},
         "beats": [
             {"say": "On nil, pod A reads again and decides again. This loop is check-and-set.",
              "mark": ["pa"], "move": [[A, "req", 0], [A, "back", 700, "back"]], "notes": [["top", "check-and-set", "sand"]]},
             {"say": "It is optimistic. Nobody waits, and a clash costs one more round of commands.",
              "mark": ["rosa"]},
             {"say": "In the lab, you write it in Java. Watch the source key, read it, and return if the money is short.",
              "mark": ["pa"], "line": [0, 1, 2]},
             {"say": "Then queue the debit and the credit, and send `EXEC`. A null answer sends the loop round again.",
              "voice": "Then queue the debit and the credit, and send exec. A null answer sends the loop round again.",
              "mark": ["pa"], "line": [3, 4, 5, 6]},
             {"say": "For one key, Redis 8.4 and 8.8 do the check in one command. `INCREX` with `LBOUND 0` applied nothing below zero.",
              "voice": "For one key, Redis eight point four and eight point eight do the check in one command. Increment ex, with a lower bound of zero, applied nothing below zero.",
              "mark": ["card"], "notes": [["top", "INCREX ... LBOUND 0", "mint"]]},
         ]},
        # ================= part 4: a Lua script
        {"part": 3, "title": "A script is a sheet that Rosa follows through",
         "chips": ["`EVAL` with KEYS and ARGV", "One command, no retry", "The stored procedure of Redis"],
         "show": BASE + ["script"], "set": C100,
         "code": {"title": "ScriptedLedger.kt, the TRANSFER script", "lines": cut("ledger",
             "local balance = tonumber(...",
             "  redis.call('GET', KEYS[1]) or '0')",
             "local amount = tonumber(ARGV[1])",
             "if balance < amount then",
             "    return 0",
             "redis.call('DECRBY', KEYS[1], amount)",
             "redis.call('INCRBY', KEYS[2], amount)",
             "return 1")},
         "beats": [
             {"say": "A better way hands Rosa the whole decision on one instruction sheet. In the code, the sheet is a Lua script.",
              "mark": ["script"], "notes": [["top", "the sheet: a Lua script", "sand"]]},
             {"say": "`EVAL` takes the source, the number of keys, the keys, and the other arguments. Inside, they are `KEYS` and `ARGV`.",
              "voice": "Eval takes the source, the number of keys, the keys, and the other arguments. Inside, they are keys and arg V.",
              "mark": ["script"], "line": [0, 1, 2]},
             {"say": "The script reads the balance and returns 0 if the money is short.",
              "voice": "The script reads the balance and returns zero if the money is short.",
              "mark": ["script"], "line": [3, 4]},
             {"say": "Else it moves the amount and returns 1. Nothing comes in between, so nothing needs a retry.",
              "voice": "Else it moves the amount and returns one. Nothing comes in between, so nothing needs a retry.",
              "mark": ["rosa"], "line": [5, 6, 7], "move": [[A, "req", 0], [A, "back", 1200, "back"]],
              "notes": [["top", "read, test, write: one command", "mint"]]},
             {"say": "A script is the stored procedure of Redis. On the test Mac, it ran 207,684 to 230,415 transfers a second.",
              "voice": "A script is the stored procedure of Redis. On the test Mac, it ran over two hundred thousand transfers a second.",
              "mark": ["script"], "notes": [["left", "207,684 to 230,415 a second", "plain"]]},
         ]},
        {"part": 3, "title": "While Rosa follows a sheet, every window waits",
         "chips": ["`SCRIPT LOAD` and `EVALSHA`", "A script blocks all activity", "NOSCRIPT after a restart"],
         "show": BASE + ["script"], "set": C100,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "\"3ccbfe4f9ff6e5e06c85208eb88919f00da7b626\"",
             "EVALSHA 3ccbfe4f9ff6e5e06c85208eb88919f...",
             "(integer) 1",
             "(integer) 0",
             "SCRIPT FLUSH",
             "(error) NOSCRIPT No matching script...")},
         "beats": [
             {"say": "The docs give the price: a script blocks all server activity while it runs. So keep each sheet short.",
              "mark": ["pb"], "move": [[B, "req", 0]], "notes": [["right", "pod B waits", "danger"]]},
             {"say": "Pass each key in `KEYS`, and build no key name inside the script. Then Redis Cluster can find the machine.",
              "voice": "Pass each key in keys, and build no key name inside the script. Then Redis Cluster can find the machine.",
              "mark": ["script"]},
             {"say": "Clients do not send the source each time. `SCRIPT LOAD` stores it and prints its SHA1 digest.",
              "voice": "Clients do not send the source each time. Script load stores it and prints its S H A one digest.",
              "mark": ["script"], "line": [0]},
             {"say": "`EVALSHA` sends only the digest. The first call moved 3000 and returned 1, and the second asked for 9000 and returned 0.",
              "voice": "Eval sha sends only the digest. The first call moved three thousand and returned one, and the second asked for nine thousand and returned zero.",
              "mark": ["rosa"], "line": [1, 2, 3], "move": [[A, "req", 0], [A, "back", 900, "back"]]},
             {"say": "But Rosa forgets each sheet at a restart, a failover or `SCRIPT FLUSH`. Then the same call failed with `NOSCRIPT`.",
              "voice": "But Rosa forgets each sheet at a restart, a failover or a script flush. Then the same call failed with no script.",
              "mark": ["pa"], "line": [4, 5], "notes": [["left", "NOSCRIPT", "danger"]]},
         ]},
        {"part": 3, "title": "The client loads the sheet again and retries",
         "chips": ["`ScriptedLedger.transfer`", "Catch NOSCRIPT, load, retry", "Functions are saved with the data"],
         "show": BASE + ["script"], "set": C100,
         "code": {"title": "ScriptedLedger.kt", "lines": cut("ledger",
             "val result = try {",
             "  redis.evalsha(sha ?: load(), keys, args)",
             "} catch (e: JedisNoScriptException) {",
             "  redis.evalsha(load(), keys, args)",
             "}",
             "return result == 1L",
             "private fun load(): String =",
             "  redis.scriptLoad(TRANSFER).also {...")},
         "beats": [
             {"say": "So a client must catch `NOSCRIPT`, load the script again, and retry. The lab does that in Kotlin.",
              "voice": "So a client must catch no script, load the script again, and retry. The lab does that in Kotlin.",
              "mark": ["pa"], "line": [0, 1, 2, 3, 4]},
             {"say": "Only the forty characters of the digest go over the wire. The answer 1 means that the money moved.",
              "voice": "Only the forty characters of the digest go over the wire. The answer one means that the money moved.",
              "mark": ["script"], "line": [1, 5]},
             {"say": "The function `load` sends `SCRIPT LOAD` and keeps the new digest.",
              "voice": "The function load sends script load and keeps the new digest.",
              "mark": ["script"], "line": [6, 7], "move": [[A, "req", 0], [A, "back", 900, "back"]]},
             {"say": "Redis 7.0 added functions. The docs say that functions are saved with the data and copied to replicas.",
              "voice": "Redis seven added functions. The docs say that functions are saved with the data and copied to replicas.",
              "mark": ["rosa"], "notes": [["top", "FUNCTION LOAD: saved", "plain"]]},
             {"say": "On the test Mac, `FCALL transfer` returned 1. But one clerk still has limits.",
              "voice": "On the test Mac, F call transfer returned one. But one clerk still has limits.",
              "mark": ["rosa"]},
         ]},
        # ================= part 5: the two limits
        {"part": 4, "title": "A pipeline fills the wait, but it decides nothing",
         "chips": ["`PipelineDemo`: 5,000 SETs", "1,617 ms one by one, 8.6 ms piped", "Clients run between piped commands"],
         "callout": ["warn", "Rule", "A pipeline is not a transaction: keep a decision in a script."],
         "show": BASE + ["stack"], "set": C100,
         "code": {"title": "PipelineDemo.kt and its output", "lines": cut("box5 " + RUNS,
             "jedis.pipelined().use { pipe ->",
             "  repeat(N) { pipe.set(\"acct:$it\", \"100\") }",
             "  pipe.sync()",
             "one by one                       1639.2 ms",
             "one Jedis pipeline                  8.6 ms",
             "Lettuce async, one connection     192.6 ms")},
         "beats": [
             {"say": "Rosa has two limits. A window that waits for each answer leaves her idle, and she is only one clerk.",
              "mark": ["rosa"]},
             {"say": "A pipeline sends many forms with no wait for each answer. Then it reads all the answers.",
              "mark": ["stack"], "line": [0, 1, 2], "move": [[A, "req", 0], [A, "req", 150], [A, "req", 300], [A, "back", 1100, "back"]]},
             {"say": "For 5,000 SETs, one by one took 1,617 to 1,766 milliseconds. One Jedis pipeline took 8.6 to 9.4.",
              "voice": "For five thousand sets, one by one took about one point six seconds. One Jedis pipeline took about nine milliseconds.",
              "mark": ["pa"], "line": [3, 4], "notes": [["left", "one by one: 1,617 ms", "danger"], ["right", "a pipeline: 8.6 ms", "mint"]]},
             {"say": "But a pipeline is not a transaction. Other clients can run between its commands, and a write cannot use the answer of a read.",
              "mark": ["pb"], "move": [[B, "req", 0]]},
             {"say": "Rosa keeps the answers in memory until she sends them. So the docs suggest batches of about 10,000 commands.",
              "voice": "Rosa keeps the answers in memory until she sends them. So the docs suggest batches of about ten thousand commands.",
              "mark": ["stack"]},
         ]},
        {"part": 4, "title": "More clerks need the keys in one slot",
         "chips": ["Redis Cluster: 16,384 hash slots", "`CROSSSLOT` across two slots", "A hash tag fixes the slot"],
         "show": BASE + ["slots"], "set": C100,
         "code": {"title": "a one-node cluster", "lines": cut("text",
             "CRC16(key) mod 16384",
             "MSET acct:a 1 acct:b 2",
             "CROSSSLOT Keys in request don't hash...",
             "MSET {acct}:a 1 {acct}:b 2")},
         "beats": [
             {"say": "One clerk is one processor core. More speed needs more clerks, each with a part of the data.",
              "mark": ["slots"]},
             {"say": "Redis Cluster splits the keys into 16,384 hash slots. The slot of a key is its CRC16 hash, mod 16384.",
              "voice": "Redis Cluster splits the keys into sixteen thousand three hundred eighty-four hash slots. The slot of a key comes from a hash of its name.",
              "mark": ["slots"], "line": [0], "notes": [["top", "16,384 hash slots", "sand"]]},
             {"say": "A command with many keys works only when all its keys are in one slot. `acct:a` and `acct:b` were in slots 15785 and 3530.",
              "voice": "A command with many keys works only when all its keys are in one slot. The two account keys were in two different slots.",
              "mark": ["slots"], "line": [1, 2], "notes": [["top", "CROSSSLOT: two slots", "danger"]]},
             {"say": "A hash tag fixes the slot, because only the part in braces counts. Both keys then went to slot 3383.",
              "voice": "A hash tag fixes the slot, because only the part in braces counts. Both keys then went to slot three thousand three hundred eighty-three.",
              "mark": ["slots"], "line": [3], "notes": [["top", "{acct}: one slot", "mint"]]},
             {"say": "A transfer between two slots on two machines needs the machines to agree. That takes a protocol of its own.",
              "mark": ["rosa"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "11 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box5 " + RUNS,
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "./gradlew :redis:test --tests 'sfz.txn.l06.*'",
             "11 tests completed, 11 failed",
             "redis/src/main/java/sfz/txn/l06/WatchTransfer.java",
             "redis/src/main/kotlin/sfz/txn/l06/ScriptedLedger.kt",
             "./gradlew :redis:test --tests 'sfz.txn.l06.*'",
             "...a change to the watched balance aborts EXEC...",
             "...transfers keep working after the script cache...",
             "./gradlew :redis:demo -Pmain=sfz.txn.l06.demo.PipelineDemo",
             "one Jedis pipeline                  8.6 ms")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker.",
              "line": [0, 1]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [2, 3]},
             {"say": "Write the check-and-set loop in `WatchTransfer.java`. Then write the script and its reload in `ScriptedLedger.kt`.",
              "voice": "Write the check-and-set loop in watch transfer dot java. Then write the script and its reload in scripted ledger dot K T.",
              "line": [4, 5]},
             {"say": "Run the tests again. With the reference answer, all 11 passed, the retry after a clash and the reload too.",
              "voice": "Run the tests again. With the reference answer, all eleven passed, the retry after a clash and the reload too.",
              "line": [6, 7, 8]},
             {"say": "Last, run `PipelineDemo` with the demo task of Gradle, and compare its first two lines.",
              "voice": "Last, run the pipeline demo with the demo task of Gradle, and compare its first two lines.",
              "line": [9, 10]},
         ]},
        {"part": 4, "title": "Back at the windows, the card shows 20",
         "chips": ["A script for a decision", "A pipeline only for speed", "A GET, then a SET of one key"],
         "show": BASE + ["script"], "set": C100,
         "code": {"title": "the smallest safe tool", "lines": cut("box3 box4 text",
             "INCREX balance:7 BYINT -3000 LBOUND 0",
             "EVALSHA 3ccbfe4f9ff6e5e06c85208eb88919f...",
             "MSET {acct}:a 1 {acct}:b 2")},
         "beats": [
             {"say": "Back at the windows, both pods send the script. Rosa follows each sheet to its end.",
              "mark": ["script"], "move": [[A, "req", 0], [A, "back", 900, "back"], [B, "req", 1300], [B, "back", 2200, "back"]]},
             {"say": "The coffee and the fuel both pay, and the card shows 20.",
              "voice": "The coffee and the fuel both pay, and the card shows twenty.",
              "mark": ["card"], "set": {"card": {"total": "20"}}, "notes": [["top", "both pay: the card: 20", "mint"]]},
             {"say": "Remember the usual mistake: `MULTI` and `EXEC` are not a database transaction. A failed command does not undo the others.",
              "voice": "Remember the usual mistake: multi and exec are not a database transaction. A failed command does not undo the others.",
              "mark": ["rosa"]},
             {"say": "In your code, look for a GET followed by a SET of the same key. For one key, use `INCREX` with a floor.",
              "voice": "In your code, look for a get followed by a set of the same key. For one key, use increment ex with a floor.",
              "mark": ["pa"], "line": [0], "notes": [["top", "a GET, then a SET?", "sand"]]},
             {"say": "For two keys, use a short script with `EVALSHA`, and give its keys one hash tag on a cluster.",
              "voice": "For two keys, use a short script with eval sha, and give its keys one hash tag on a cluster.",
              "mark": ["script"], "line": [1, 2]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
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
    out = ROOT / "content/story/txn-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
