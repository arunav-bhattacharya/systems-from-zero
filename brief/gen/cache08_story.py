#!/usr/bin/env python3
"""The story video of cache-08, "Rate limiting and idempotency keys": writes content/story/cache-08.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache08_stage.py): the same coffee counter, the
same people and the same objects, and it plays alone.

The plan:
- The place: your coffee counter, where card payments come in, with the slip rail of the coffee counter (the slip number is the idempotency key).
- The people: Leo, the barista (one server), a thief with a stolen card (no name), and Omar, whose checkout program pays and refunds (the client).
- The stake: the thief tries code after code on one card, and a card that is refused for good locks out its owner. Later, Omar's card pays two times for one coffee.
- Steps 1 to 4 (part 1): card testing and the rule of five tries a minute; twenty servers each count to five, so the count lives in Redis (INCR); Leo faints between INCR and EXPIRE (TTL -1, the card refused for good); one command: a Lua script or INCREX.
- Steps 5 to 8 (part 2): ten tries in 1.4 seconds where two minutes meet; the sliding window in a sorted set; a sequence diagram of ZCARD then ZADD on two servers (5 to 22 of 32, one script exactly 5); the price in memory and the sliding window counter of Cloudflare.
- Steps 9 to 11 (part 3): Omar's 40 refunds in one second; the jar of 10 tokens, one token every 500 ms, as a hash with a script and no timer; GCRA with one time, the same answers, and which limit for which job.
- Steps 12 to 14 (part 4): a timeout of 100 ms against a bank of 120 ms charges two times; a sequence diagram of GET, charge, SET on two servers; the slip on the rail: SET NX GET, PENDING, DONE, 409 and the stored answer.
- Steps 15 to 17 (part 5): a reused key and the fingerprint (422); the PENDING TTL and the late decline that the owner token and SET IFEQ refuse; a charge, then a crash, and Redis cannot know.
- Step 18: how to do it on your own computer: Docker, redis-cli, the lab tests that fail and pass, the demos.
- Step 19: the return.
- The first fix that fails: two commands (INCR, then EXPIRE; ZCARD, then ZADD; GET, charge, then SET). A crash or a second server lands between them.
- The turn: Redis answers and records the answer in one command, with a deadline on the record: a script, INCREX, SET NX GET, SET IFEQ.
- The real thing: the redis-cli boxes, SlidingWindowLimiter.SCRIPT, the scripts of TokenBucketDemo, IdempotencyStore.begin and complete, and the output of WindowDemo, TokenBucketDemo and the lab tests, in code panels.
- The cost or the limit: a sliding log keeps one member for each try; a charge, then a crash before DONE, and the next retry charges again, because only the bank knows; the records live only in the memory of Redis.
- The return: the thief stops at five tries, and Omar pays once. In your code, look for an incr followed by an expire, and for a retry that sends a new key on each attempt.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache08_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = Path(__file__).parent / "runs" / "cache-08"
LESSON = json.loads((ROOT / "content/lessons/cache-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + (c.get("alt") or {}).get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "win": (LAB / "demo/java/sfz/cache/l08/demo/WindowDemo.java").read_text(),
    "tb": (LAB / "demo/java/sfz/cache/l08/demo/TokenBucketDemo.java").read_text(),
    "slw": (LAB / "solution/java/sfz/cache/l08/SlidingWindowLimiter.java").read_text(),
    "idem": (LAB / "solution/kotlin/sfz/cache/l08/IdempotencyStore.kt").read_text(),
    "tests": (LAB / "test/kotlin/sfz/cache/l08/IdempotencyStoreTest.kt").read_text()
             + (LAB / "test/kotlin/sfz/cache/l08/SlidingWindowLimiterTest.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join((s.get("try") or {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs && ./gradlew :redis:test --tests 'sfz.cache.l08.*'\n./gradlew :redis:solutionTest --tests 'sfz.cache.l08.*'",
}
MISSING = set()
for k in ("stubTest", "solutionTest"):    # the raw output of the lab tests on the test Mac, when this computer still has it
    f = RUN / f"{k}.txt"
    if f.exists():
        SRC["run_" + k] = f.read_text()
    else:
        MISSING.add("run_" + k)


def cut(where, *lines):
    """A panel: each line, without its indent, is in one of the sources `where`. A " ... " inside a line, or at either
    end, marks a cut: each piece between the cuts is in the source."""
    keys = where.split()
    if any(k in MISSING for k in keys):
        return list(lines)
    for l in lines:
        for core in l.strip().split("..."):
            core = core.strip()
            if core and not any(core in SRC.get(k, "") for k in keys):
                raise SystemExit(f"not in {where}: {l!r} (piece {core!r})")
    return list(lines)


T_L, O_L, L_T, L_J, L_R, L_B = "tl", "ol", "lt", "lj", "lr", "lb"
O_W = "ow"
things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the timer of Omar's checkout program, on the centre line at the back
things["timer"] = {"kind": "Stopwatch", "at": [-9, 9], "phone": None, "name": "Omar's timer", "tag": "over",
                   "opts": {"value": 0.3}}
links = dict(STAGE["links"])
links[O_W] = ["omar", "timer", {"heads": "end"}]

THIEF = ["leo", "thief", "bank", "rail", "tally", "glass"]
OMAR_J = ["leo", "omar", "bank", "rail", "jar", "glass"]
OMAR_R = ["leo", "omar", "bank", "rail", "glass"]
H_THIEF = {O_L: "hide", L_J: "hide", L_R: "hide", L_B: "hide", O_W: "hide"}
H_JAR = {T_L: "hide", L_T: "hide", L_R: "hide", L_B: "hide", O_W: "hide"}
H_RAIL = {T_L: "hide", L_T: "hide", L_J: "hide", O_W: "hide"}


def tally(t, m):
    return {"tally": {"total": t, "marks": m}}


SEQ_ZCARD = seq(["Leo", "Tally in Redis", "Second barista"], [
    {"from": "Leo", "to": "Tally in Redis", "label": "ZCARD"},
    {"from": "Tally in Redis", "to": "Leo", "label": "4", "kind": "reply"},
    {"from": "Second barista", "to": "Tally in Redis", "label": "ZCARD"},
    {"from": "Tally in Redis", "to": "Second barista", "label": "4", "kind": "reply"},
    {"from": "Leo", "to": "Tally in Redis", "label": "ZADD"},
    {"from": "Second barista", "to": "Tally in Redis", "label": "ZADD"},
    {"from": "Tally in Redis", "to": "Tally in Redis", "label": "6 tries let in"},
], label="Check, then act: two servers both count 4, both add, and 6 tries get in")

SEQ_CHARGE = seq(["Leo", "Rail in Redis", "Second barista", "Bank"], [
    {"from": "Leo", "to": "Rail in Redis", "label": "GET idem:k-7f3a"},
    {"from": "Rail in Redis", "to": "Leo", "label": "(nil)", "kind": "reply"},
    {"from": "Leo", "to": "Bank", "label": "charge"},
    {"from": "Second barista", "to": "Rail in Redis", "label": "GET idem:k-7f3a"},
    {"from": "Rail in Redis", "to": "Second barista", "label": "(nil)", "kind": "reply"},
    {"from": "Second barista", "to": "Bank", "label": "charge"},
    {"from": "Leo", "to": "Rail in Redis", "label": "SET DONE"},
], label="GET, charge, SET: the retry arrives while the first charge waits, and both servers charge")

STORY = {
    "slug": "cache-08", "lesson": "cache-08", "section": 0,
    "title": "One card, one jar, one slip: limits and idempotency keys in Redis",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: one counter for each card, with a deadline, in one command
        {"part": 0, "title": "A thief tries code after code on one card",
         "chips": ["Card testing", "At most 5 tries a card a minute", "A real owner locked out"],
         "show": ["leo", "thief", "bank", "rail", "tally"], "set": tally("0", 0), "links": H_THIEF,
         "beats": [
             {"say": "It is a busy morning at your coffee counter. Leo, the barista, takes card payments.",
              "mark": ["leo"], "notes": [["top", "your coffee counter", "sand"]]},
             {"say": "A thief has a stolen card number. He tries it with one security code after another, until one passes.",
              "mark": ["thief"], "move": [[T_L, "req", 0], [T_L, "req", 700], [T_L, "req", 1400]],
              "notes": [["left", "one card, many codes", "danger"]]},
             {"say": "Your rule allows 5 tries for each card in a minute. A rule that caps how often something occurs is a rate limit.",
              "voice": "Your rule allows five tries for each card in a minute. A rule that caps how often something occurs is a rate limit.",
              "mark": ["tally"], "notes": [["top", "rate limit: 5 a minute", "sand"]]},
             {"say": "So Leo keeps a tally card for card 7. Each try adds one stroke.",
              "voice": "So Leo keeps a tally card for card seven. Each try adds one stroke.",
              "mark": ["tally"], "set": tally("3", 3), "move": [[L_T, "write", 0]]},
             {"say": "Make a guess: what can go wrong with one tally card and one barista?",
              "mark": ["leo"]},
         ]},
        {"part": 0, "title": "Twenty baristas each count to five",
         "chips": ["`INCR rl:card:7`", "One shared count in Redis", "20 servers x 5 = 100 tries"],
         "show": ["leo", "thief", "bank", "rail", "tally"], "set": tally("1", 1), "links": H_THIEF,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "DEL rl:card:7",
             "INCR rl:card:7",
             "(integer) 0",
             "(integer) 1")},
         "beats": [
             {"say": "Your shop has 20 tills, and a load balancer sends each try to any of them.",
              "voice": "Your shop has twenty tills, and a load balancer sends each try to any of them.",
              "mark": ["thief"], "notes": [["top", "20 servers behind one balancer", "plain"]]},
             {"say": "If each barista keeps a separate tally, each allows 5. The card gets 100 tries.",
              "voice": "If each barista keeps a separate tally, each allows five. The card gets one hundred tries.",
              "mark": ["tally"], "notes": [["top", "20 x 5 = 100", "danger"]]},
             {"say": "In the code, each barista is one server, and the tally card is one key in Redis that all servers share.",
              "mark": ["tally"], "notes": [["right", "tally card: a Redis key", "sand"]]},
             {"say": "`INCR rl:card:7` adds 1 to the key and returns the new value.",
              "voice": "The increment command adds one to the key of card seven, and returns the new value.",
              "mark": ["tally"], "line": [1, 3], "move": [[L_T, "write", 0]]},
             {"say": "Redis runs one command at a time, so 20 servers never lose an increment.",
              "voice": "Redis runs one command at a time, so twenty servers never lose an increment.",
              "mark": ["tally"], "notes": [["right", "one command at a time", "mint"]]},
         ]},
        {"part": 0, "title": "Leo faints between the count and the deadline",
         "chips": ["`INCR`, then `EXPIRE rl:card:7 60`", "A crash between the two", "`TTL` is -1: no reset"],
         "show": THIEF, "set": tally("1", 1), "links": H_THIEF,
         "code": {"title": "redis-cli, a server dies after INCR", "lines": cut("box1",
             "INCR rl:card:7",
             "TTL rl:card:7",
             "INCR rl:card:7",
             "INCR rl:card:7",
             "TTL rl:card:7",
             "(integer) -1")},
         "beats": [
             {"say": "The count must also start again each minute. That is a fixed window.",
              "mark": ["glass"], "notes": [["top", "a fixed window: one minute", "sand"]]},
             {"say": "The plain way has two moves. Leo adds 1, and if the result is 1, he sets a deadline of 60 seconds.",
              "voice": "The plain way has two moves. Leo adds one, and if the result is one, he sets a deadline of sixty seconds.",
              "mark": ["leo"], "line": [0], "move": [[L_T, "write", 0]]},
             {"say": "Once, Leo faints between the two moves. In the code, the server dies after its `INCR`.",
              "voice": "Once, Leo faints between the two moves. In the code, the server dies after its increment.",
              "mark": ["leo"], "notes": [["right", "the server dies here", "danger"]]},
             {"say": "`TTL` prints -1: a key with no deadline. The next tries get 2 and 3, so none of them sets a deadline.",
              "voice": "The time to live prints minus one: a key with no deadline. The next tries get two and three, so none of them sets a deadline.",
              "mark": ["tally"], "line": [1, 2, 3, 4, 5], "set": tally("3", 3), "notes": [["top", "TTL: -1, no deadline", "danger"]]},
             {"say": "Nobody bins the tally. After the fifth try, the card is refused for good, thief or owner.",
              "mark": ["tally"], "set": tally("5", 5), "notes": [["top", "refused for good", "danger"]]},
         ]},
        {"part": 0, "title": "One command counts and sets the deadline",
         "chips": ["A Lua script, or `INCREX` of Redis 8.8", "`TTL` is 60 right after it", "The sixth call: `5`, `0`"],
         "show": THIEF, "set": tally("1", 1), "links": H_THIEF,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "EVAL \"local n = redis.call('INCR', ...",
             "TTL rl:card:7",
             "(integer) 60",
             "INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX",
             "1) (integer) 5",
             "2) (integer) 0")},
         "beats": [
             {"say": "The fix: Leo counts and sets the deadline in one move, so no faint can fall between them.",
              "mark": ["leo"], "add": ["glass"], "move": [[L_T, "write", 0]], "notes": [["top", "count and deadline: one move", "mint"]]},
             {"say": "The first way is a Lua script with `INCR` and `EXPIRE`, sent with `EVAL`. Redis runs a script as one command.",
              "voice": "The first way is a Lua script with the increment and the expire, sent with eval. Redis runs a script as one command.",
              "mark": ["tally"], "line": [0]},
             {"say": "In the test run, `TTL` printed 60 right after the script.",
              "voice": "In the test run, the time to live printed sixty right after the script.",
              "mark": ["glass"], "line": [1, 2], "notes": [["right", "TTL: 60", "mint"]]},
             {"say": "The second way is `INCREX`, new in Redis 8.8. It adds 1 unless the result passes 5, and sets the deadline in the same command.",
              "voice": "The second way is incr ex, new in Redis eight point eight. It adds one unless the result passes five, and sets the deadline in the same command.",
              "mark": ["tally"], "line": [3], "set": tally("5", 5)},
             {"say": "It returns the new value and the amount that it added. The sixth call returned 5 and 0: refused.",
              "voice": "It returns the new value and the amount that it added. The sixth call returned five and zero: refused.",
              "mark": ["thief"], "line": [4, 5], "notes": [["left", "sixth try: 5 and 0", "mint"]]},
         ]},
        # ================= part 2: the sliding window
        {"part": 1, "title": "Ten tries get in where two minutes meet",
         "chips": ["One counter for each minute", "10 tries in 1.4 s", "Twice the limit at the edge"],
         "show": THIEF, "set": tally("0", 0), "links": H_THIEF,
         "code": {"title": "Output of WindowDemo", "lines": cut("box2 win",
             "Limit: 5 per card per minute.",
             "Ten requests within 1.4 s, ...",
             "... across a minute boundary:",
             "fixed window, INCREX per minute",
             "      ... admitted 10 of 10",
             "sliding window, one Lua script",
             "      ... admitted  5 of 10")},
         "beats": [
             {"say": "Now the thief watches the clock. He tries 5 times just before the minute ends.",
              "voice": "Now the thief watches the clock. He tries five times just before the minute ends.",
              "mark": ["thief"], "set": tally("5", 5), "move": [[T_L, "req", 0], [T_L, "req", 400], [L_T, "write", 800]],
              "notes": [["left", "5 tries at 0:59", "plain"]]},
             {"say": "The new minute starts with an empty tally, so he tries 5 more times.",
              "voice": "The new minute starts with an empty tally, so he tries five more times.",
              "mark": ["tally"], "set": tally("5", 5), "move": [[T_L, "req", 0], [T_L, "req", 400], [L_T, "write", 800]],
              "notes": [["left", "5 more at 1:00", "plain"]]},
             {"say": "Make a guess: how many tries got in?",
              "mark": ["tally"]},
             {"say": "The rule said 5 a minute, and the card got 10 tries in 1.4 seconds.",
              "voice": "The rule said five a minute, and the card got ten tries in one point four seconds.",
              "mark": ["tally"], "line": [0, 1, 2, 3, 4], "set": tally("10", 10), "notes": [["top", "10 tries in 1.4 s", "danger"]]},
             {"say": "The demo sent these ten tries with a fixed clock. A count of the last 60 seconds let in only 5.",
              "voice": "The demo sent these ten tries with a fixed clock. A count of the last sixty seconds let in only five.",
              "mark": ["tally"], "line": [5, 6], "notes": [["right", "last 60 s: 5 in", "mint"]]},
         ]},
        {"part": 1, "title": "Leo writes the time of each try",
         "chips": ["A sorted set of times", "Trim, count, then add", "One member for each try"],
         "show": THIEF, "set": tally("4", 4), "links": H_THIEF,
         "code": {"title": "SlidingWindowLimiter.java", "lines": cut("slw",
             "redis.call('ZREMRANGEBYSCORE', KEYS[1],",
             "  '-inf', now - window)",
             "if redis.call('ZCARD', KEYS[1]) >= limit ...",
             "    return 0",
             "end",
             "redis.call('ZADD', KEYS[1], now, ARGV[4])",
             "redis.call('PEXPIRE', KEYS[1], window)",
             "return 1")},
         "beats": [
             {"say": "So Leo writes the time of each try on the card, and counts back 60 seconds from now. That is a sliding window.",
              "voice": "So Leo writes the time of each try on the card, and counts back sixty seconds from now. That is a sliding window.",
              "mark": ["tally"], "notes": [["top", "sliding window: 60 s back", "sand"]]},
             {"say": "In the code, the card is a sorted set. Each member is one try with a random id, and its score is the time in milliseconds.",
              "mark": ["tally"], "notes": [["right", "score: the time in ms", "plain"]]},
             {"say": "First, `ZREMRANGEBYSCORE` drops the tries that are 60 seconds old or older.",
              "voice": "First, Z rem range by score drops the tries that are sixty seconds old or older.",
              "mark": ["tally"], "line": [0, 1]},
             {"say": "Then `ZCARD` counts the rest. At 5 or more, the script refuses the try and records nothing.",
              "voice": "Then Z card counts the rest. At five or more, the script refuses the try and records nothing.",
              "mark": ["tally"], "line": [2, 3, 4]},
             {"say": "If fewer than 5 are left, `ZADD` adds the try, and `PEXPIRE` gives the key a deadline of 60 seconds.",
              "voice": "If fewer than five are left, Z add adds the try, and P expire gives the key a deadline of sixty seconds.",
              "mark": ["tally"], "line": [5, 6, 7], "set": tally("5", 5), "move": [[L_T, "write", 0]]},
         ]},
        {"part": 1, "title": "Two baristas both count four, and both add",
         "chips": ["`ZCARD`, then `ZADD`", "Both count 4, both add", "32 at once: 5 to 22 in"],
         "flat": {"svg": SEQ_ZCARD},
         "beats": [
             {"say": "Why one script? Picture a second barista at the next till, and Leo counts the tries of the card: 4.",
              "voice": "Why one script? Picture a second barista at the next till, and Leo counts the tries of the card: four.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Before Leo adds his try, the second barista counts too, and also gets 4.",
              "voice": "Before Leo adds his try, the second barista counts too, and also gets four.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Each one sees room for one more, so each one adds a try. Now 6 tries are in.",
              "voice": "Each one sees room for one more, so each one adds a try. Now six tries are in.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "This is check-then-act. The demo sent 32 tries at the same instant from 32 threads.",
              "voice": "This is check then act. The demo sent thirty-two tries at the same instant from thirty-two threads.",
              "n": 7, "hi": ["m0", "m4"]},
             {"say": "In nine runs, the separate commands let in 5 to 22. The one script let in exactly 5 in each run.",
              "voice": "In nine runs, the separate commands let in five to twenty-two. The one script let in exactly five in each run.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "An exact count costs one member per try",
         "chips": ["One member for each try", "Estimate from two windows", "0.003% wrong at Cloudflare"],
         "show": THIEF, "set": tally("5", 5), "links": H_THIEF,
         "code": {"title": "the sliding window counter", "lines": cut("text",
             "a limit of 50, 42 requests last minute,",
             "and 18 in the 15 seconds of this minute.",
             "The estimate is 42 × 45/60 + 18 = 49.5.")},
         "beats": [
             {"say": "The price is memory. The sorted set keeps one member for each try that got in.",
              "mark": ["tally"], "notes": [["top", "one member per try", "plain"]]},
             {"say": "When that is too much, the sliding window counter estimates the count from two fixed windows.",
              "mark": ["tally"]},
             {"say": "Cloudflare gives an example. The limit is 50, the last minute had 42, and the first 15 seconds of this minute had 18.",
              "voice": "Cloudflare gives an example. The limit is fifty, the last minute had forty-two, and the first fifteen seconds of this minute had eighteen.",
              "mark": ["tally"], "line": [0, 1]},
             {"say": "The estimate is 42 times 45 sixtieths, plus 18: 49.5.",
              "voice": "The estimate is forty-two times forty-five sixtieths, plus eighteen: forty-nine point five.",
              "mark": ["tally"], "line": [2], "notes": [["right", "estimate: 49.5 of 50", "plain"]]},
             {"say": "On 400 million requests, Cloudflare measured 0.003% wrongly allowed or limited. That number is from its post, not from a run here.",
              "voice": "On four hundred million requests, Cloudflare measured zero point zero zero three percent wrongly allowed or limited. That number is from its post, not from a run here.",
              "mark": ["leo"], "notes": [["top", "0.003% wrong", "plain"]]},
         ]},
        # ================= part 3: a token bucket, or GCRA
        {"part": 2, "title": "An honest shop sends its refunds at once",
         "chips": ["40 refunds in one second", "A burst of 10, then 2 a second", "5 a minute refuses most"],
         "show": OMAR_J, "set": {"jar": {"fill": 1, "drip": False}}, "links": H_JAR,
         "beats": [
             {"say": "Now meet Omar. His checkout program pays and refunds for a shop.",
              "mark": ["omar"], "notes": [["left", "Omar: the client program", "sand"]]},
             {"say": "Each hour, his shop sends all its refunds at once: 40 requests in one second, and nothing in between.",
              "voice": "Each hour, his shop sends all its refunds at once: forty requests in one second, and nothing in between.",
              "mark": ["omar"], "move": [[O_L, "req", 0], [O_L, "req", 250], [O_L, "req", 500], [O_L, "req", 750]],
              "notes": [["top", "40 refunds in one second", "plain"]]},
             {"say": "A limit of 5 a minute refuses most of them. A limit of 40 a second lets a broken program send 40 each second, forever.",
              "voice": "A limit of five a minute refuses most of them. A limit of forty a second lets a broken program send forty each second, forever.",
              "mark": ["leo"], "notes": [["top", "too strict, or too loose", "danger"]]},
             {"say": "The rule that you want is a burst of 10, then 2 a second.",
              "voice": "The rule that you want is a burst of ten, then two a second.",
              "mark": ["jar"], "notes": [["right", "burst 10, then 2/s", "mint"]]},
             {"say": "So Leo puts a jar on the counter. It holds at most 10 tokens and gains one token every 500 milliseconds.",
              "voice": "So Leo puts a jar on the counter. It holds at most ten tokens and gains one token every five hundred milliseconds.",
              "mark": ["jar"], "set": {"jar": {"fill": 1, "drip": True}}, "notes": [["right", "the jar: a token bucket", "sand"]]},
         ]},
        {"part": 2, "title": "No timer drops tokens into the jar",
         "chips": ["A hash of `tokens` and `ts`", "One script for each request", "TTL 5 s: an empty jar fills"],
         "show": OMAR_J, "set": {"jar": {"fill": 1, "drip": True}}, "links": H_JAR,
         "code": {"title": "TokenBucketDemo.java", "lines": cut("tb",
             "local b = redis.call('HMGET', KEYS[1],",
             "  'tokens', 'ts')",
             "local earned = math.floor((now - ts) ...",
             "tokens = math.min(capacity, tokens + earned)",
             "if tokens > 0 then",
             "    tokens = tokens - 1",
             "redis.call('HSET', KEYS[1], 'tokens', ...",
             "redis.call('PEXPIRE', KEYS[1], ...")},
         "beats": [
             {"say": "Each refund takes a token, or it is refused when the jar is empty. Omar spends 10 at once.",
              "voice": "Each refund takes a token, or it is refused when the jar is empty. Omar spends ten at once.",
              "mark": ["jar"], "set": {"jar": {"fill": 0, "drip": True}},
              "move": [[O_L, "req", 0], [L_J, "write", 300], [O_L, "req", 700], [L_J, "write", 1000]],
              "notes": [["top", "10 at once, then wait", "plain"]]},
             {"say": "After that, he gets one request for each new token. But in Redis, no timer drops the tokens in.",
              "mark": ["jar"], "set": {"jar": {"fill": 0.2, "drip": True}}},
             {"say": "In the code, the jar is a Redis hash with two fields: `tokens`, the number left, and `ts`, the time of the last top-up.",
              "voice": "In the code, the jar is a Redis hash with two fields: tokens, the number left, and T S, the time of the last top-up.",
              "mark": ["jar"], "line": [0, 1], "notes": [["right", "a hash: tokens and ts", "sand"]]},
             {"say": "On each request, one Lua script computes the tokens earned since `ts`, and adds them, to 10 at most.",
              "voice": "On each request, one Lua script computes the tokens earned since T S, and adds them, to ten at most.",
              "mark": ["jar"], "line": [2, 3]},
             {"say": "It takes one token or refuses. Then it writes both fields, with a deadline of 5 seconds: the time to fill an empty jar.",
              "voice": "It takes one token or refuses. Then it writes both fields, with a deadline of five seconds: the time to fill an empty jar.",
              "mark": ["glass"], "line": [4, 5, 6, 7], "notes": [["right", "TTL 5 s", "plain"]]},
         ]},
        {"part": 2, "title": "GCRA keeps one time and gives the same answers",
         "chips": ["One theoretical arrival time", "Both: 10, 10 of 20, 10", "A wrong limit refuses honest bursts"],
         "show": OMAR_J, "set": {"jar": {"fill": 0.5, "drip": True}}, "links": H_JAR,
         "code": {"title": "Output of TokenBucketDemo", "lines": cut("box3",
             "token bucket  burst of 15 at t = 0: 10",
             "  every 250 ms for 5 s: 10 of 20",
             "  burst after 5 quiet s: 10",
             "GCRA          burst of 15 at t = 0: 10",
             "token bucket state: {tokens=0, ...",
             "GCRA state:         1762500015000, ...")},
         "beats": [
             {"say": "GCRA, the generic cell rate algorithm, comes from ATM networks. It keeps one time in place of two numbers.",
              "voice": "G C R A, the generic cell rate algorithm, comes from A T M networks. It keeps one time in place of two numbers.",
              "mark": ["jar"], "line": [3, 5]},
             {"say": "That time is when the next request is due at the allowed rate. Each request that gets in moves it 500 milliseconds later.",
              "voice": "That time is when the next request is due at the allowed rate. Each request that gets in moves it five hundred milliseconds later.",
              "mark": ["jar"]},
             {"say": "A request is refused if it moves that time more than 10 intervals past now.",
              "voice": "A request is refused if it moves that time more than ten intervals past now.",
              "mark": ["leo"], "notes": [["top", "more than 10 ahead: refused", "plain"]]},
             {"say": "The demo sent the same requests to both. Each let in 10 of a burst of 15, then 10 of 20, then 10 after 5 quiet seconds.",
              "voice": "The demo sent the same requests to both. Each let in ten of a burst of fifteen, then ten of twenty, then ten after five quiet seconds.",
              "mark": ["jar"], "line": [0, 1, 2], "notes": [["right", "both agree on each request", "mint"]]},
             {"say": "Which limit for which job? A fixed window suits a rough limit against abuse, and the sliding window a small exact limit.",
              "mark": ["tally"]},
             {"say": "A token bucket or GCRA suits a cap on the calls of a client program. Then one day, a payment of Omar times out.",
              "voice": "A token bucket or G C R A suits a cap on the calls of a client program. Then one day, a payment of Omar times out.",
              "mark": ["omar"]},
         ]},
        # ================= part 4: the idempotency key
        {"part": 3, "title": "Omar's coffee is paid two times",
         "chips": ["The bank takes 120 ms", "Omar waits only 100 ms", "The retry charges again"],
         "show": OMAR_R + ["timer"], "set": {"rail": {"orders": [], "slots": 4}, "timer": {"value": 0.1}},
         "links": dict(H_RAIL, **{O_W: "solid", L_R: "hide"}),
         "beats": [
             {"say": "Omar pays for a coffee, and Leo asks the bank. The bank takes 120 milliseconds.",
              "voice": "Omar pays for a coffee, and Leo asks the bank. The bank takes one hundred twenty milliseconds.",
              "mark": ["bank"], "move": [[O_L, "req", 0], [L_B, "msg", 600]],
              "notes": [["right", "the bank: 120 ms", "plain"]]},
             {"say": "But Omar's program waits only 100 milliseconds. Its timer runs out first.",
              "voice": "But Omar's program waits only one hundred milliseconds. Its timer runs out first.",
              "mark": ["timer"], "set": {"timer": {"value": 0.95}}, "notes": [["left", "timeout after 100 ms", "danger"]]},
             {"say": "So it sends the payment again, and a second server charges the card again.",
              "mark": ["bank"], "set": {"timer": {"value": 0.95}}, "move": [[O_L, "req", 0], [L_B, "msg", 600]],
              "notes": [["right", "two charges, one coffee", "danger"]]},
             {"say": "A client that times out cannot tell if its request or only the answer was lost.",
              "mark": ["omar"], "set": {"timer": {"value": 0.95}}},
         ]},
        {"part": 3, "title": "A look first, then a charge, fails",
         "chips": ["`GET`, charge, then `SET`", "Both GETs find nothing", "Both servers charge"],
         "flat": {"svg": SEQ_CHARGE},
         "beats": [
             {"say": "A first fix: look for the payment first. Leo asks Redis for the key of the payment, and finds nothing.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Leo asks the bank to charge. The bank takes its 120 milliseconds.",
              "voice": "Leo asks the bank to charge. The bank takes its one hundred twenty milliseconds.",
              "n": 3, "hi": ["m2"]},
             {"say": "The retry arrives at the second barista while Leo still waits. His look finds nothing too.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "So the second barista charges the card again. Only then does Leo write that the payment is done.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The look and the write are two commands, and the retry lands between them.",
              "n": 7, "hi": ["m1", "m4"]},
         ]},
        {"part": 3, "title": "The slip number goes on the rail first",
         "chips": ["`SET idem:k-7f3a <pending> NX GET PX 30000`", "PENDING: 409; DONE: the stored answer", "No claim: both servers charge"],
         "show": OMAR_R, "set": {"rail": {"orders": [], "slots": 4}}, "links": H_RAIL,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "SET idem:k-7f3a P|h-4f1c|t-1 NX GET PX 30000",
             "(nil)",
             "SET idem:k-7f3a P|h-4f1c|t-2 NX GET PX 30000",
             "\"P|h-4f1c|t-1\"",
             "SET idem:k-7f3a 'D|h-4f1c|{...}' XX ...",
             "SET idem:k-7f3a P|h-4f1c|t-3 NX GET PX 30000",
             "\"D|h-4f1c|{\\\"payment\\\":\\\"p-981\\\",...",
             "(integer) 86400")},
         "beats": [
             {"say": "At a coffee counter, a customer who hears nothing orders again. The slip number of the first order stops a second coffee.",
              "mark": ["rail"], "notes": [["left", "the slip number", "sand"]]},
             {"say": "In the code, the slip number is the idempotency key. Omar's program makes one random value for each payment, usually a U U I D.",
              "voice": "In the code, the slip number is the idempotency key. Omar's program makes one random value for each payment, usually a U U I D.",
              "mark": ["omar"], "notes": [["top", "header: Idempotency-Key", "sand"]]},
             {"say": "Before the charge, Leo claims the key in one command: `SET` with `NX` and `GET`. `NX` stores the value only if the key does not exist.",
              "voice": "Before the charge, Leo claims the key in one command: set, with N X and get. N X stores the value only if the key does not exist.",
              "mark": ["rail"], "line": [0], "set": {"rail": {"orders": [{"n": ""}], "slots": 4}}, "move": [[L_R, "write", 0]]},
             {"say": "`GET` returns the value that was there before. The winner gets nil, and the slip says PENDING for 30 seconds.",
              "voice": "Get returns the value that was there before. The winner gets nil, and the slip says pending for thirty seconds.",
              "mark": ["rail"], "line": [1], "notes": [["left", "first claim: (nil)", "mint"]]},
             {"say": "The retry sees the PENDING slip and gets 409 Conflict. When the charge returns, Leo writes DONE and the answer, for 24 hours.",
              "voice": "The retry sees the pending slip and gets a conflict answer. When the charge returns, Leo writes done and the answer, for twenty-four hours.",
              "mark": ["rail"], "line": [2, 3, 4], "move": [[O_L, "req", 0], [L_R, "back", 500, "back"]]},
             {"say": "A third try finds DONE and gets the stored answer. Stripe works this way, and removes a key after at least 24 hours.",
              "voice": "A third try finds done and gets the stored answer. Stripe works this way, and removes a key after at least twenty-four hours.",
              "mark": ["omar"], "line": [5, 6, 7], "move": [[O_L, "back", 0, "back"]], "notes": [["left", "DONE: the same answer", "mint"]]},
         ]},
        # ================= part 5: fingerprint, deadline and owner
        {"part": 4, "title": "A reused key needs a fingerprint",
         "chips": ["`P|<hash>|<token>`", "Another hash: 422", "No TTL: 409 forever"],
         "show": OMAR_R, "set": {"rail": {"orders": [{"n": ""}], "slots": 4}}, "links": H_RAIL,
         "code": {"title": "IdempotencyStore.kt", "lines": cut("idem",
             "val previous = redis.setGet(prefix + key,",
             "  \"P|$requestHash|$token\",",
             "  SetParams.setParams().nx().px(...))",
             "  ?: return Begin.Started(token)",
             "hash != requestHash -> Begin.Mismatch",
             "state == \"D\" -> Begin.Replay(rest)",
             "else -> Begin.InProgress")},
         "beats": [
             {"say": "A bug in Omar's program sends a payment of 40.00 with the key of yesterday's payment of 12.50.",
              "voice": "A bug in Omar's program sends a payment of forty with the key of yesterday's payment of twelve point five zero.",
              "mark": ["omar"], "move": [[O_L, "req", 0]], "notes": [["left", "40.00 with an old key", "danger"]]},
             {"say": "With only the key, Leo replays the old answer: approved, 12.50. Nothing charges the 40.00.",
              "voice": "With only the key, Leo replays the old answer: approved, twelve point five zero. Nothing charges the forty.",
              "mark": ["rail"], "move": [[L_R, "back", 0, "back"]], "notes": [["top", "the wrong answer replayed", "danger"]]},
             {"say": "So the slip also holds a hash of the order, a fingerprint. A different hash gets 422, as the I E T F draft says.",
              "voice": "So the slip also holds a hash of the order, a fingerprint. A different hash gets an unprocessable answer, as the I E T F draft says.",
              "mark": ["rail"], "line": [0, 1, 4], "notes": [["left", "another hash: 422", "mint"]]},
             {"say": "And if a server dies while its slip says PENDING? Each retry gets 409, forever.",
              "voice": "And if a server dies while its slip says pending? Each retry gets a conflict answer, forever.",
              "mark": ["leo"], "line": [6]},
             {"say": "So PENDING has its own deadline, 30 seconds here, longer than the slowest charge.",
              "voice": "So pending has its own deadline, thirty seconds here, longer than the slowest charge.",
              "mark": ["glass"], "line": [2], "notes": [["right", "PENDING TTL: 30 s", "plain"]]},
         ]},
        {"part": 4, "title": "A late decline cannot finish another slip",
         "chips": ["`SET ... IFEQ <my pending>`", "The late `IFEQ` gets `(nil)`", "Redis 8.4 or newer"],
         "show": OMAR_R, "set": {"rail": {"orders": [{"n": ""}], "slots": 4}}, "links": H_RAIL,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box5",
             "SET idem:k-9c01 P|h-4f1c|t-2 NX GET PX 30000",
             "SET idem:k-9c01 'D|h-4f1c|{...declined\"}'",
             "  IFEQ P|h-4f1c|t-1 PX 86400000",
             "(nil)",
             "SET idem:k-9c01 'D|h-4f1c|{...approved\"}'",
             "  IFEQ P|h-4f1c|t-2 PX 86400000",
             "OK")},
         "beats": [
             {"say": "That deadline makes a new fault. The first try is slow, and its PENDING slip expires.",
              "voice": "That deadline makes a new fault. The first try is slow, and its pending slip expires.",
              "mark": ["glass"], "notes": [["top", "the first try is slow", "plain"]]},
             {"say": "The second try claims the key, and then the first try comes back with a decline. What does Leo write?",
              "mark": ["rail"], "line": [0], "move": [[L_R, "write", 0]]},
             {"say": "So the slip also names its owner: a random token for each try. PENDING is the state, the hash and the token.",
              "voice": "So the slip also names its owner: a random token for each try. Pending is the state, the hash and the token.",
              "mark": ["rail"], "notes": [["left", "P|h-4f1c|t-1: state, hash, owner", "sand"]]},
             {"say": "The finish is a compare-and-set. `IFEQ` writes only if the key still holds the PENDING of that try.",
              "voice": "The finish is a compare and set. If E Q writes only if the key still holds the pending value of that try.",
              "mark": ["rail"], "line": [1, 2]},
             {"say": "The late decline of the first try got nil: refused. The approval of the second try got OK.",
              "mark": ["rail"], "line": [3, 4, 5, 6], "notes": [["left", "late IFEQ: (nil)", "mint"]]},
         ]},
        {"part": 4, "title": "A charge, then a crash: Redis cannot know",
         "chips": ["Send the key to the bank", "Or one database transaction", "DONE never arrives: a new charge"],
         "show": OMAR_R, "set": {"rail": {"orders": [{"n": ""}], "slots": 4}}, "links": H_RAIL,
         "code": {"title": "IdempotencyStore.kt", "lines": cut("idem",
             "fun complete(key: String, ...",
             "val pending = \"P|$requestHash|$token\"",
             "val reply = redis.set(prefix + key,",
             "  \"D|$requestHash|$response\",",
             "  ...valueEq(pending)).px(...))",
             "return reply != null")},
         "beats": [
             {"say": "In the code, `complete` writes DONE only if the key still holds its own PENDING.",
              "voice": "In the code, the complete function writes done only if the key still holds its own pending value.",
              "mark": ["rail"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "One gap stays open. Leo charges the card and faints before DONE.",
              "voice": "One gap stays open. Leo charges the card and faints before done.",
              "mark": ["leo"], "move": [[L_B, "msg", 0]], "notes": [["right", "charged, then a crash", "danger"]]},
             {"say": "His PENDING slip expires, and the next retry charges again. Redis cannot know that the charge occurred.",
              "voice": "His pending slip expires, and the next retry charges again. Redis cannot know that the charge occurred.",
              "mark": ["bank"], "notes": [["top", "only the bank knows", "danger"]]},
             {"say": "So send the same key to the payment provider, if it accepts one, as Stripe does. Or write the record in the same database transaction as the payment.",
              "mark": ["bank"], "notes": [["top", "the key to the bank", "mint"]]},
             {"say": "And these slips live only in the memory of Redis. What Redis keeps after a restart is a question of its own.",
              "mark": ["rail"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, redis-cli and Gradle", "14 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("box1 box2 task text run_stubTest run_solutionTest win",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:test --tests 'sfz.cache.l08.*'",
             "14 tests completed, 14 failed",
             "redis/src/main/java/sfz/cache/l08/SlidingWindowLimiter.java",
             "redis/src/main/kotlin/sfz/cache/l08/IdempotencyStore.kt",
             "./gradlew :redis:solutionTest --tests 'sfz.cache.l08.*'",
             "... are admitted exactly five times(KeySpace) PASSED",
             "BUILD SUCCESSFUL in 4s",
             "./gradlew :redis:demo -Pmain=sfz.cache.l08.demo.WindowDemo")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open `redis-cli` for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open the Redis command line for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. On the test Mac, all 14 tests failed at first.",
              "voice": "Run the lab tests with Gradle. On the test Mac, all fourteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write the script of `SlidingWindowLimiter`, then `begin` and `complete` of `IdempotencyStore`.",
              "voice": "Write the script of the sliding window limiter, then the begin and complete functions of the idempotency store.",
              "line": [5, 6]},
             {"say": "The reference answer passed all 14 tests in 4 seconds, with the test of 32 callers at the same instant.",
              "voice": "The reference answer passed all fourteen tests in four seconds, with the test of thirty-two callers at the same instant.",
              "line": [7, 8, 9]},
             {"say": "Last, run `WindowDemo` with the demo task, and compare its third line in two runs.",
              "voice": "Last, run the window demo with the demo task, and compare its third line in two runs.",
              "line": [10]},
         ]},
        {"part": 4, "title": "Back at the counter, the limits hold",
         "chips": ["Count or claim in one command", "A deadline on each record", "A new key on each retry"],
         "show": ["leo", "thief", "bank", "rail", "tally", "glass"], "set": dict(tally("5", 5), rail={"orders": [{"n": ""}], "slots": 4}),
         "links": {O_L: "hide", L_J: "hide", L_B: "hide", O_W: "hide"},
         "code": {"title": "the mistake to look for", "lines": cut("text",
             "GET the key, charge, then SET it,",
             "or ZCARD and then ZADD.",
             "Claim or count in one command",
             "(SET ... NX GET, a Lua script, INCREX).")},
         "beats": [
             {"say": "The next morning, the thief comes back. After 5 tries, Leo refuses the card, and the tally ends with its minute.",
              "voice": "The next morning, the thief comes back. After five tries, Leo refuses the card, and the tally ends with its minute.",
              "mark": ["tally"], "move": [[T_L, "req", 0], [L_T, "write", 500]], "notes": [["top", "the thief stops at 5", "mint"]]},
             {"say": "Omar pays, his program retries with the same slip number, and his card pays once.",
              "mark": ["rail"], "add": ["omar"], "remove": ["thief"], "links": {T_L: "hide", L_T: "hide", O_L: "solid"},
              "move": [[O_L, "req", 0], [L_R, "back", 600, "back"]], "notes": [["left", "one charge per slip", "mint"]]},
             {"say": "Each fix had one shape. Redis answers and records the answer in one command, with a deadline on the record.",
              "mark": ["leo"], "line": [2, 3]},
             {"say": "In your code, look for an increment followed by an expire, or a look followed by a write. Make each one command.",
              "mark": ["tally"], "line": [0, 1], "notes": [["top", "two commands? make it one", "sand"]]},
             {"say": "And check what your payment client sends as its key. A new key on each try makes each retry look new.",
              "mark": ["omar"], "notes": [["top", "one key per payment", "sand"]]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "something", "sliding"}   # "sliding window": a technical noun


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
                if w.lower() not in ING_OK:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/cache-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
