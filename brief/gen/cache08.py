"""Lesson cache-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/cache08.py

The running example: card 7 (`rl:card:7`), at most 5 attempts a minute against card testing, and one payment with the
idempotency key `k-7f3a`. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max,
Redis 8.10.3 in Docker) or from a source that the text names. The runs are listed in brief/retrofit/cache-08.md. This
lesson is a pairs lesson: each Java sample has its Kotlin twin. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

read = lambda p: (ROOT / p).read_text()
D = "labs/redis/src/demo/"
WIN_J, WIN_K = D + "java/sfz/cache/l08/demo/WindowDemo.java", D + "kotlin/sfz/cache/l08/demo/WindowDemo.kt"
TB_J, TB_K = D + "java/sfz/cache/l08/demo/TokenBucketDemo.java", D + "kotlin/sfz/cache/l08/demo/TokenBucketDemo.kt"
CF = "https://blog.cloudflare.com/counting-things-a-lot-of-different-things/"
GCRA = "https://brandur.org/rate-limiting"
STRIPE = "https://docs.stripe.com/api/idempotent_requests"
IETF = "https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/"
INCREX = "https://redis.io/docs/latest/commands/increx/"
SET = "https://redis.io/docs/latest/commands/set/"


def cli(title, src):
    """The redis-cli lines of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "text", "title": title, "src": src.strip() + "\n"}


def span(path, start, stop):
    """The lines of a lab file from the first line that contains `start` to the next line that contains `stop`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i, len(lines)) if stop in lines[k])
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


def demo(pj, pk, main):
    return {"lang": "java", "title": pj.rsplit("/", 1)[1], "src": read(pj), "file": pj,
            "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l08.demo.{main}",
            "alt": {"lang": "kotlin", "title": pk.rsplit("/", 1)[1], "src": read(pk), "file": pk,
                    "run": f"./gradlew :redis:demo -Pmain=sfz.cache.l08.demo.{main}Kt"}}


# ------------------------------------------------------------------ part 1
S0 = """Count the attempts of each card in Redis, and set the count and its deadline in one command. Two commands can stop halfway, and then the counter never ends.

The example is card testing: a thief tries one stolen card number with many security codes, until one passes. The rule is at most 5 attempts for each card in a minute. A rule that caps how often something may occur is a rate limit.

A counter in the memory of each server fails behind a load balancer. With 20 servers, each allows 5, so the card gets 100 attempts. The count must be shared. `INCR rl:card:7` adds 1 to the key and returns the new value. Redis runs one command at a time, so 20 servers never lose an increment.

The count must also start again each minute. That is a fixed window. The plain way is two commands: `INCR`, and if the result is 1, `EXPIRE rl:card:7 60`.

What if the server dies between the two commands? On the test Mac, the box played it. After the first `INCR`, `TTL` printed `-1`: a key with no deadline. The next attempts got 2 and 3, so none of them set the TTL. The counter never resets, and after the fifth attempt the card is refused for good, thief or owner.

Make it one command. Two ways:

1. A Lua script with `INCR` and `EXPIRE`, sent with `EVAL`. Redis runs a script as one command. In the box, `TTL` printed 60 right after it.
2. `INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX`, a command of Redis 8.8. It adds 1 unless the result passes 5, and sets the TTL in the same command. `ENX` sets the TTL only if the key has none, so a busy card does not stretch its own window.

`INCREX` returns two numbers: the new value and the amount that it added. In the box, the sixth call returned `5` and `0`: refused.

Each limiter of this lesson works this way. The server asks Redis one question, and Redis answers and records the answer in one command, with a deadline on the record.

Next action: start Redis, and run the first six lines of the box."""


def leak(two):
    def draw(s, x, y):
        if two:
            s.card(x + 10, y, 140, 46, "INCR: 1", "sky", sub="one command")
            s.card(x + 170, y, 140, 46, "crash", "stone", sub="no EXPIRE sent")
            s.card(x + 70, y + 90, 180, 46, "count 1, TTL -1", "acc", sub="never resets")
            s.line(x + 150, y + 23, x + 166, y + 23, "ln", True)
            s.line(x + 240, y + 50, x + 195, y + 84, "ln", True)
        else:
            s.card(x + 10, y, 300, 46, "INCREX ... EX 60 ENX", "sky", sub="count and TTL together")
            s.card(x + 70, y + 90, 180, 46, "count 1, TTL 60", "mint", sub="resets after 60 s")
            s.line(x + 160, y + 50, x + 160, y + 84, "ln", True)
    return draw


L0 = ("Two versions of the first attempt of a minute. With INCR and then EXPIRE, the server crashes after INCR, so the "
      "key holds 1 with TTL -1 and never resets. With INCREX and EX 60 ENX, one command sets the count and the TTL of 60.")
V0 = [("INCR, then EXPIRE", leak(True)), ("One command", leak(False))]
FIG0 = figure(
    "A crash after INCR leaves the key with no TTL",
    "The key `rl:card:7` after the first attempt of a minute, in two versions.",
    compare(L0, 140, *V0), compare(L0, 140, *V0, wide=False),
    "Box 1 on the test Mac: `TTL` printed -1 after the lone INCR, and 60 after the script and after INCREX.")

TRY0 = cli("at the redis-cli prompt", """
DEL rl:card:7
INCR rl:card:7
TTL rl:card:7
INCR rl:card:7
INCR rl:card:7
TTL rl:card:7
DEL rl:card:7
EVAL "local n = redis.call('INCR', KEYS[1]) if n == 1 then redis.call('EXPIRE', KEYS[1], ARGV[1]) end return n" 1 rl:card:7 60
TTL rl:card:7
DEL rl:card:7
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
INCREX rl:card:7 BYINT 1 UBOUND 5 EX 60 ENX
TTL rl:card:7
""")

# ------------------------------------------------------------------ part 2
S1 = """Keep the time of each attempt in a sorted set, and count only the attempts of the last 60 seconds. A fixed window lets twice the limit through where two minutes meet.

Five attempts at 0:59.0 to 0:59.4 fill minute 0. Five more at 1:00.0 to 1:00.4 fill minute 1, which starts empty. The rule said 5 a minute, and the card got 10 in 1.4 seconds. On the test Mac, `WindowDemo` sent these ten attempts with a fixed clock. The fixed window let in 10, and the sliding window let in 5.

A sliding window counts back 60 seconds from now. It needs the time of each recent attempt, so the record is a log. A Redis sorted set keeps members in order of a number, the score. Each member is one attempt with a random id, and its score is the time in milliseconds. For an attempt at `now`:

1. `ZREMRANGEBYSCORE rl:card:7 -inf <now - 60000>` drops the attempts that are 60 seconds old or older.
2. `ZCARD rl:card:7` counts the rest.
3. If fewer than 5 are left, `ZADD` the attempt and `PEXPIRE` the key for 60 seconds. If not, refuse it and record nothing.

Sent as separate commands, these steps are check-then-act. Two servers both read 4, both add, and 6 attempts get in. The demo sent 32 attempts at the same instant from 32 threads. In nine runs, the separate commands let in 5 to 22. The same steps in one Lua script let in exactly 5 in each run. The lab's `SlidingWindowLimiter` is that script.

The price is memory: one member for each attempt that got in. When that is too much, the sliding window counter estimates the count from two fixed windows. Cloudflare gives an example: a limit of 50, 42 requests last minute, and 18 in the 15 seconds of this minute. The estimate is 42 × 45/60 + 18 = 49.5. On 400 million requests, Cloudflare measured 0.003% of requests wrongly allowed or limited. That is a number from its post, not from a run here.

Next action: run `WindowDemo` from the box two times, and compare the third line."""


def windows(fixed):
    def draw(s, x, y):
        if fixed:
            s.card(x + 10, y, 140, 46, "minute 0: 5", "lilac", sub="0:59.0 to 0:59.4")
            s.card(x + 170, y, 140, 46, "minute 1: 5", "lilac", sub="1:00.0 to 1:00.4")
            s.card(x + 70, y + 90, 180, 46, "10 let in", "acc", sub="in 1.4 seconds")
            s.line(x + 80, y + 50, x + 125, y + 84, "ln", True)
            s.line(x + 240, y + 50, x + 195, y + 84, "ln", True)
        else:
            s.card(x + 10, y, 300, 46, "last 60 s: 5", "lilac", sub="counted back from now")
            s.card(x + 70, y + 90, 180, 46, "5 let in", "mint", sub="5 refused")
            s.line(x + 160, y + 50, x + 160, y + 84, "ln", True)
    return draw


L1 = ("Two versions of ten attempts within 1.4 seconds across a minute boundary. The fixed window counts 5 in minute 0 "
      "and 5 in minute 1, which started empty, so it lets in 10. The sliding window counts the last 60 seconds from now, "
      "so it lets in 5 and refuses 5.")
V1 = [("Fixed window", windows(True)), ("Sliding window", windows(False))]
FIG1 = figure(
    "A fixed window let in 10 attempts in 1.4 seconds",
    "The same ten attempts of card 7 against a limit of 5 a minute, with each kind of window.",
    compare(L1, 140, *V1), compare(L1, 140, *V1, wide=False),
    "`WindowDemo` on the test Mac, with a fixed clock: `admitted 10 of 10` and `admitted 5 of 10`, the same in each run.")

# ------------------------------------------------------------------ part 3 (the video "token-bucket" sits here)
S2 = """Use a token bucket when a client may send a burst and then a steady rate. GCRA gives the same answers with one number in place of two.

Some honest programs send in bursts. A shop sends the refunds of the hour at once: 40 requests in one second, and nothing in between. A limit of 5 a minute refuses most of the burst. A limit of 40 a second lets a broken program send 40 each second, forever. The rule that you want is a burst of 10, then 2 a second.

Picture a jar of tokens on the coffee counter. It holds at most 10 tokens and gains one token every 500 ms. Each request takes a token, or it is refused when the jar is empty. A quiet client finds a full jar and spends 10 at once. After that, it gets one request for each new token.

No timer drops the tokens. The bucket is a Redis hash with two fields: `tokens`, the number left after the last request, and `ts`, the time of the last top-up. On each request, one Lua script does the work:

1. It computes the tokens earned since `ts`, and adds them, to 10 at most.
2. It takes one token, or refuses the request.
3. It writes `tokens` and `ts`, and sets a TTL of 5 seconds: the time to fill an empty jar.

GCRA, the generic cell rate algorithm, comes from ATM networks. It keeps one time: the theoretical arrival time (TAT), when the next request is due at the allowed rate. Each request that gets in moves the TAT 500 ms later. A request is refused if it moves the TAT more than 10 intervals past now.

On the test Mac, `TokenBucketDemo` sent the same requests to both, with a fixed clock. Each let in 10 of a burst of 15, then 10 of 20 requests sent every 250 ms. After 5 quiet seconds, each let in 10 of 15. The two agreed on each request.

Which limit for which job? A fixed window with `INCREX` suits a rough limit against abuse. The sliding log suits a small exact limit, such as attempts for each card. A token bucket or GCRA suits a cap on the calls of a client program.

Next action: before you run the demo, write the three counts that you expect."""


def fig2(wide):
    return flow("Flow in four stages of one token bucket with 10 tokens and one new token every 500 ms. It starts full with 10 "
                "tokens. A burst of 15 lets in 10. Requests every 250 ms let in 1 of 2. After 5 quiet seconds it is full again.",
                [("Full jar", "10 tokens", "butter"),
                 ("Burst of 15", "10 let in", "acc"),
                 (("Every 250 ms", "One every 250 ms"), ("1 in 2 let in", "10 of 20 let in"), "lilac"),
                 (("5 s quiet", "5 quiet seconds"), "full again", "butter")], wide=wide)


FIG2 = figure(
    "The jar allows a burst of 10, then 2 a second",
    "The state of one token bucket, from left to right: 10 tokens at most, one new token every 500 ms.",
    fig2(True), fig2(False),
    "`TokenBucketDemo` on the test Mac. GCRA gave the same answer to each of the 50 requests.")

# ------------------------------------------------------------------ part 4
S3 = """Give each payment an idempotency key, and claim the key in Redis before the charge with `SET ... NX GET`. A retry then finds the claim and does not charge again.

The checkout program sends a payment, and the server asks the bank. The bank takes 120 ms, and the checkout program waits only 100 ms. So it sends the payment again, and a second server charges the card again. A client that times out cannot tell if its request or only the answer was lost.

Picture the coffee counter. A customer who hears nothing orders again. The slip number from the first order is the key: the barista finds that number on the rail and makes no second coffee. In a program, the client makes one random value for each payment, usually a UUID, and sends it with each attempt in the header `Idempotency-Key`. The server stores its first answer under the key, and answers each retry with the stored answer.

Stripe works this way. Its docs say that it saves the status code and the body of the first answer, and removes a key after at least 24 hours. The IETF draft for the header is at version 09, and it is not an RFC yet.

A plain `GET`, then the charge, then a `SET`, fails in the timeout case. The retry arrives while the first attempt still waits for the bank. Both GETs find nothing, and both servers charge.

Claim the key first, in one command: `SET idem:k-7f3a <pending> NX GET PX 30000`. `NX` stores the value only if the key does not exist, so one attempt wins. `GET` returns the value that was there before, or nil. So the winner gets nil, and each loser sees the claim.

The value says PENDING while the first attempt works. When the charge returns, the server writes DONE and the answer, with a TTL of 24 hours. A retry that finds PENDING gets `409 Conflict`. A retry that finds DONE gets the stored answer. On the test Mac, the box showed the three cases: nil, then the PENDING of `t-1`, then the DONE answer with 86400 seconds left.

Next action: run the box, and write which HTTP status each `SET` gives the client."""


def fig3(wide):
    return sequence(
        "Sequence with four parties. Attempt 1 sends SET NX GET to Redis and gets nil, so it owns the key and calls the "
        "bank. The client times out and attempt 2 sends the same SET NX GET, and Redis returns the PENDING value, so "
        "attempt 2 answers 409. Attempt 1 writes DONE with the answer.",
        [(("Attempt 1", "Try 1"), "sky"), (("Attempt 2", "Try 2"), "sky"), ("Redis", "butter"), ("Bank", "stone")],
        [("call", 0, 2, ("SET k NX GET PX 30000", "SET NX GET")), ("reply", 2, 0, "nil"),
         ("call", 0, 3, ("charge, 120 ms", "charge")),
         ("call", 1, 2, ("SET k NX GET PX 30000", "SET NX GET")), ("reply*", 2, 1, ("P|h-4f1c|t-1", "PENDING")),
         ("note", 1, ("answer 409", "409"), "stone"),
         ("reply", 3, 0, "approved"), ("call", 0, 2, ("SET k DONE PX 86400000", "SET DONE"))],
        wide=wide)


FIG3 = figure(
    "The retry finds the claim, so it does not charge",
    "Two attempts of one payment with the key `k-7f3a`, from the top to the bottom. The client timed out after 100 ms.",
    fig3(True), fig3(False),
    "Box 4 on the test Mac: the first SET returned nil, the second returned `\"P|h-4f1c|t-1\"`. The bank is not run.")

TRY3 = cli("at the redis-cli prompt", """
DEL idem:k-7f3a
SET idem:k-7f3a P|h-4f1c|t-1 NX GET PX 30000
SET idem:k-7f3a P|h-4f1c|t-2 NX GET PX 30000
PTTL idem:k-7f3a
SET idem:k-7f3a 'D|h-4f1c|{"payment":"p-981","status":"approved"}' XX PX 86400000
SET idem:k-7f3a P|h-4f1c|t-3 NX GET PX 30000
TTL idem:k-7f3a
""")

# ------------------------------------------------------------------ part 5
S4 = """Store three things in the claim: the state, a fingerprint of the request, and a random token of the attempt. Write DONE only if the key still holds your own PENDING.

Three faults show why each part is there:

1. A client bug sends a 40.00 payment with the key of yesterday's 12.50 payment. Without a fingerprint, the server replays "approved, 12.50", and nothing charges the 40.00. So the claim stores a hash of the request body. A different hash gets `422 Unprocessable Content`, as the IETF draft says.
2. A server dies while its claim says PENDING. Without a deadline, each retry gets 409 forever. So PENDING has its own TTL, 30 seconds here, longer than the slowest charge.
3. That TTL makes a third fault. Attempt 1 is slow, and its PENDING expires. Attempt 2 claims the key. Then attempt 1 comes back with a decline and writes DONE over the claim of attempt 2.

The token fixes the third fault. PENDING is `P|<hash>|<token>`, and the finish is a compare-and-set: `SET key <done> IFEQ <my pending> PX 86400000`. `IFEQ` writes only if the current value equals the given value. It exists since Redis 8.4.

On the test Mac, the last box played the third fault. The late `SET ... IFEQ P|h-4f1c|t-1` of attempt 1 returned `(nil)`: refused. The finish of attempt 2 returned `OK`. Then a request with the same key and the hash `h-9b20` got the stored DONE with `h-4f1c`, so the server answers 422. The lab's `IdempotencyStore` is this record.

One gap stays open. A server charges the card and dies before DONE, so its PENDING expires and the next retry charges again. Redis cannot know that the charge occurred. Only the system that moved the money knows. So send the same key to the payment provider, if it accepts one, as Stripe does. Or write the record in the same database transaction as the payment.

These records live only in the memory of Redis. A lost rate limit lets a thief start again, and a lost key lets a retry charge twice. The lesson "Persistence and replication" asks what Redis keeps after a restart.

Next action: run the last box, and find the reply that refuses the late decline."""


def anatomy(wide):
    lab = ("The PENDING value P|h-4f1c|t-1 in three parts: the state P, the fingerprint h-4f1c, which is a hash of the "
           "request body, and the token t-1 of the attempt that owns the claim.")
    parts = [("P", "stone", 80, "state", "P or D"),
             ("h-4f1c", "lilac", 150, "fingerprint", "hash of the body"),
             ("t-1", "acc", 150, "owner token", "one attempt")]
    if wide:
        s = Svg(700, 150, lab)
        s.text(350, 18, "the value of idem:k-7f3a", "cap mute")
        x = 130
        for i, (t, hue, w, a, b) in enumerate(parts):
            s.card(x, 34, w, 44, t, hue, "code")
            s.text(x + w / 2, 104, a, "lbl")
            s.text(x + w / 2, 124, b, "cap sm mute")
            if i < 2:
                s.text(x + w + 15, 61, "|", "code")
            x += w + 30
        return s.svg()
    s = Svg(340, 196, lab)
    s.text(170, 16, "the value of idem:k-7f3a", "cap mute")
    for i, (t, hue, w, a, b) in enumerate(parts):
        y = 28 + i * 56
        s.card(40, y, 130, 44, t, hue, "code")
        s.text(186, y + 19, a, "lbl", "start")
        s.text(186, y + 36, b, "cap sm mute", "start")
    return s.svg()


FIG4 = figure(
    "The claim holds a state, a hash and an owner",
    "The PENDING value of attempt 1, as box 4 stores it. The `|` joins the parts. DONE puts the answer in place of the token.",
    anatomy(True), anatomy(False),
    "The format of the lab's `IdempotencyStore`. Only the attempt with token `t-1` can turn this value into DONE.")

TRY4 = cli("at the redis-cli prompt", """
DEL idem:k-9c01
SET idem:k-9c01 P|h-4f1c|t-1 NX GET PX 30000
DEL idem:k-9c01
SET idem:k-9c01 P|h-4f1c|t-2 NX GET PX 30000
SET idem:k-9c01 'D|h-4f1c|{"status":"declined"}' IFEQ P|h-4f1c|t-1 PX 86400000
SET idem:k-9c01 'D|h-4f1c|{"status":"approved"}' IFEQ P|h-4f1c|t-2 PX 86400000
SET idem:k-9c01 P|h-9b20|t-3 NX GET PX 30000
""")

# ------------------------------------------------------------------ code from the lab
CMP_J = span(WIN_J, "static boolean fixed(", "    }") + "\n" + span(WIN_J, "static boolean slidingWithoutScript(", "    }")
lk = read(WIN_K).splitlines()


def kfun(name):
    i = next(k for k, l in enumerate(lk) if l.startswith(f"private fun {name}("))
    j = next(k for k in range(i, len(lk)) if lk[k] == "}")
    return "\n".join(lk[i:j + 1]) + "\n"


CMP_K = kfun("fixed") + "\n" + kfun("slidingWithoutScript")
DRILL_J = span(WIN_J, "static final String SLIDING", "\"\"\";") + "\n" + span(WIN_J, "static boolean sliding(", "    }")
DRILL_K = span(WIN_K, "private val SLIDING", "trimIndent()") + "\n" + span(WIN_K, "private fun sliding(", "== 1L")
TB = span(TB_K, "local capacity", "return allowed").splitlines()
TB_STATE, TB_EARN, TB_TAKE = "\n".join(TB[0:8]), "\n".join(TB[8:13]), "\n".join(TB[13:])

# ------------------------------------------------------------------ the record
L = {
 "id": "cache-08",
 "format": 2,
 "title": "Rate limiting and idempotency keys",
 "minutes": 60,
 "goal": "By the end, you can build a rate limit in Redis that a crashed server cannot break, and choose a window or a token bucket. You can also build the record that turns a payment sent twice into one charge.",
 "before": [
  {"id": "cache-02", "idea": "Redis runs each command on one thread, so a command never stops halfway for another client."},
  {"id": "cache-05", "idea": "A key with a TTL deletes itself when its time ends, and `TTL` prints -1 for a key with no deadline."}
 ],
 "warmup": {
  "q": "A server sends `INCR rl:card:7`, which returns 1, and then crashes before it sends `EXPIRE rl:card:7 60`. Later attempts send only `INCR`. What does `TTL rl:card:7` print after three attempts?",
  "options": ["`60`, because Redis adds a default TTL", "`-1`, because no command set a TTL", "`-2`, because Redis deleted the key", "`57`, because the next INCR sets it"],
  "answer": 1,
  "why": "On the test Mac, `TTL` printed -1 after the lone INCR, and again after two more INCRs. Only the attempt that saw 1 sets the TTL in this code, and that server died. The key never resets, so the card is refused for good after its fifth attempt."
 },
 "sections": [
  {"h": "One counter per card, with a deadline", "body": S0, "figure": FIG0,
   "refs": [{"title": "INCREX (Redis docs)", "url": INCREX, "kind": "docs"}],
   "try": {"title": "Leak a counter, then fix it two ways", "minutes": 3,
    "steps": ["From `labs`, start Redis: `docker compose -f env/redis.yml up -d --wait`.",
              "Open its prompt: `docker compose -f env/redis.yml exec redis redis-cli`.",
              "Run the first six lines. The server died after its INCR, so nobody sends EXPIRE.",
              "Run the script, then INCREX six times. Write the sixth reply before you send it."],
    "code": TRY0,
    "expect": "```text\n(integer) 0\n(integer) 1\n(integer) -1\n(integer) 2\n(integer) 3\n(integer) -1\n(integer) 1\n(integer) 1\n(integer) 60\n(integer) 1\n1) (integer) 1\n2) (integer) 1\n```\n\nThe next INCREX calls print 2, 3, 4 and 5, each with `2) (integer) 1`. The sixth prints `1) (integer) 5` and `2) (integer) 0`: refused. The last TTL prints 60, or 59 if a second passed. The first DEL prints 1 if an earlier run left the key."}},
  {"h": "A sliding window of the last 60 s", "body": S1, "figure": FIG1,
   "refs": [{"title": "Cloudflare: How we built rate limiting capable of scaling to millions of domains (2017)", "url": CF, "kind": "read"}],
   "try": {"title": "Cross a minute, then race 32 threads", "minutes": 3,
    "steps": ["Keep Redis from part 1. From `labs`, run the Java or the Kotlin command of the box.",
              "The demo uses port 6379. To use another port, set `REDIS_PORT` before the command.",
              "Write the first two counts that you expect. Then run the demo two times."],
    "code": demo(WIN_J, WIN_K, "WindowDemo"),
    "expect": "One Java run on the test Mac:\n\n```text\nLimit: 5 per card per minute. Ten requests within 1.4 s, across a minute boundary:\n  fixed window, INCREX per minute    admitted 10 of 10\n  sliding window, one Lua script     admitted  5 of 10\n32 requests for card:8 at the same instant, from 32 threads:\n  sliding window, ZCARD then ZADD    admitted  6 of 32\n  sliding window, one Lua script     admitted  5 of 32\n```\n\nOnly the third line changes. In nine runs (Java and Kotlin), it gave 5, 6, 9, 13, 13, 15, 17, 17 and 22. It is never below 5, because each thread that reads fewer than 5 adds itself."}},
  {"h": "A token bucket, or GCRA", "body": S2, "figure": FIG2,
   "refs": [{"title": "Brandur Leach: Rate limiting, cells, and GCRA", "url": GCRA, "kind": "read"}],
   "try": {"title": "Spend a burst, then live on the rate", "minutes": 3,
    "steps": ["From `labs`, run the Java or the Kotlin command of the box. Its clock is fixed, so each run is the same.",
              "Write the three counts of the token bucket that you expect.",
              "Read the two state lines: what does each limiter keep in Redis?"],
    "code": demo(TB_J, TB_K, "TokenBucketDemo"),
    "expect": "```text\ntoken bucket  burst of 15 at t = 0: 10   every 250 ms for 5 s: 10 of 20 .+.+.+.+.+.+.+.+.+.+   burst after 5 quiet s: 10\nGCRA          burst of 15 at t = 0: 10   every 250 ms for 5 s: 10 of 20 .+.+.+.+.+.+.+.+.+.+   burst after 5 quiet s: 10\ntoken bucket state: {tokens=0, ts=1762500010000}, PTTL 4973 ms\nGCRA state:         1762500015000, PTTL 4995 ms\n```\n\nThe bucket keeps two numbers in a hash, and GCRA keeps one time. Each PTTL is just under 5 seconds, the time to fill an empty jar. The PTTL values can change by some milliseconds between runs."}},
  {"h": "The idempotency key", "body": S3, "figure": FIG3,
   "refs": [{"title": "Idempotent requests (Stripe API docs)", "url": STRIPE, "kind": "docs"},
            {"title": "The Idempotency-Key HTTP header field (IETF draft 09)", "url": IETF, "kind": "docs"},
            {"title": "SET (Redis docs)", "url": SET, "kind": "docs"}],
   "try": {"title": "Claim a key, then replay the answer", "minutes": 3,
    "steps": ["At the redis-cli prompt, run the DEL and the first two SETs. The second is the retry.",
              "Run PTTL, then the `XX` SET, which finishes the first attempt.",
              "Run the third attempt and the TTL. Write the HTTP status that the client gets."],
    "code": TRY3,
    "expect": "```text\n(integer) 0\n(nil)\n\"P|h-4f1c|t-1\"\n(integer) 30000\nOK\n\"D|h-4f1c|{\\\"payment\\\":\\\"p-981\\\",\\\"status\\\":\\\"approved\\\"}\"\n(integer) 86400\n```\n\nThe first SET claims the key. The retry sees PENDING with the same fingerprint, so it gets 409. The third attempt sees DONE, so it gets the stored answer. PTTL can be some milliseconds under 30000."}},
  {"h": "Fingerprint, deadline and owner", "body": S4, "figure": FIG4,
   "refs": [{"title": "The Idempotency-Key HTTP header field (IETF draft 09)", "url": IETF, "kind": "docs"},
            {"title": "SET, the IFEQ option (Redis docs)", "url": SET, "kind": "docs"}],
   "try": {"title": "Refuse a late attempt and a reused key", "minutes": 3,
    "steps": ["Run the first three lines. The second DEL plays the 30 s PENDING TTL that ran out.",
              "Run the claim of `t-2`, then the late decline of `t-1` and the approval of `t-2`.",
              "Run the last line: the same key with the fingerprint `h-9b20`."],
    "code": TRY4,
    "expect": "```text\n(integer) 0\n(nil)\n(integer) 1\n(nil)\n(nil)\nOK\n\"D|h-4f1c|{\\\"status\\\":\\\"approved\\\"}\"\n```\n\nThe late decline of `t-1` returns nil: the key holds the PENDING of `t-2`. The approval of `t-2` returns OK. The last request has the fingerprint `h-9b20`, and the record has `h-4f1c`, so the server answers 422."}}
 ],
 "analogy": "Picture the coffee counter with slips on a rail. The barista keeps a tally card for each customer card and bins it at the end of the minute: a fixed window. A jar of 10 tokens on the counter gains one token every 500 ms, and each order takes one: a token bucket. A customer who hears nothing orders again with the same slip number, and the barista gives the same receipt: the idempotency key. The picture breaks at the rail: the barista remembers a slip all day, and Redis forgets a key when its TTL ends.",
 "in_your_world": "You meet these records in each payment API and each public endpoint. Search your code for an `incr` followed by an `expire`, and make it one command. Check what your payment client sends as `Idempotency-Key`: it must be one value for each payment, the same on each retry. A new UUID for each attempt makes each retry look new.",
 "mistake": "The usual mistake is to check and then act in two commands: `GET` the key, charge, then `SET` it, or `ZCARD` and then `ZADD`. Two attempts at the same moment both pass the check. Claim or count in one command (`SET ... NX GET`, a Lua script, `INCREX`). Then add the fingerprint, the PENDING TTL and the owner token to the claim.",
 "compare": {
  "title": "Two limiters of WindowDemo, in Java and Kotlin",
  "java": {"title": "WindowDemo.java", "src": CMP_J},
  "kotlin": {"title": "WindowDemo.kt", "src": CMP_K},
  "note": "The two versions send the same commands. `fixed` sends one INCREX, and the second number of its reply is the amount that it added. `slidingWithoutScript` sends four commands, so another thread can run between ZCARD and ZADD: in the demo it let in 5 to 22 of 32. Kotlin takes the reply of `increx` apart with `val (_, applied)`."
 },
 "worked": {
  "title": "A token bucket in one Lua script",
  "steps": [
   {"say": "Read the state. A bucket is a hash with `tokens` and `ts`. `HMGET` reads both. A bucket that nobody used yet starts full.", "lang": "text", "code": TB_STATE},
   {"say": "Add the tokens earned since `ts`, to 10 at most. Move `ts` forward only by whole tokens, so the part of a token not earned yet stays.", "lang": "text", "code": TB_EARN},
   {"say": "Take one token if there is one. Write the state, and let Redis forget the key after the time that fills an empty jar: 10 × 500 ms.", "lang": "text", "code": TB_TAKE},
   {"say": "Replay with small numbers. At t = 0, a burst takes all 10 tokens. At t = 250 ms, nothing is earned. At t = 500 ms, one token is earned and taken.", "lang": "text",
    "code": "t = 0      tokens 10 -> 0   10 let in, 5 refused\nt = 250    earned 0         refused\nt = 500    earned 1 -> 0    let in\nt = 10000  earned 10 -> 10  a burst of 15 lets in 10"}
  ]
 },
 "lab": {
  "title": "A sliding window in Lua and an idempotency store",
  "minutes": 15,
  "needs": ["Docker"],
  "files": ["labs/redis/src/main/java/sfz/cache/l08/SlidingWindowLimiter.java", "labs/redis/src/main/kotlin/sfz/cache/l08/IdempotencyStore.kt"],
  "run": "./gradlew :redis:test --tests 'sfz.cache.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 failed: 7 in `SlidingWindowLimiterTest` and 7 in `IdempotencyStoreTest`.",
   "In `SlidingWindowLimiter.java`, write `SCRIPT` from its comment, then `tryAcquire` with `redis.eval`.",
   "Read the test `thirty-two callers at the same instant are admitted exactly five times`. Only one script passes it each time.",
   "In `IdempotencyStore.kt`, write `begin` with one `SET ... NX GET PX`, then `complete` with `SET ... IFEQ`.",
   "Run all 14 tests. The test of a stale attempt checks the owner token."
  ],
  "hints": [
   "Pass a new `UUID.randomUUID().toString()` as the member: two attempts in the same millisecond must count as two.",
   "`redis.setGet(prefix + key, value, SetParams.setParams().nx().px(pendingTtl.toMillis()))` returns null when it stored your value.",
   "`previous.split(\"|\", limit = 3)` keeps each `|` of the stored answer in the third part."
  ],
  "done_when": "All 14 tests in `sfz.cache.l08` pass."
 },
 "drill": {
  "title": "The sliding window from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the Lua script of a sliding window: drop old members, count, add, set the TTL. Then write the call that runs it with a random member. Compare with the answer. Why must the member be random?",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A limit must check and record in one command: INCR and EXPIRE as two commands can leave a counter with no deadline.",
  "A fixed window lets twice the limit through at a minute boundary; a sliding window in one script counts the last 60 s exactly.",
  "A token bucket keeps two numbers and allows a burst, then a steady rate; GCRA gives the same answers with one time.",
  "An idempotency key is claimed with `SET ... NX GET` before the charge, and a retry gets 409 or the stored answer.",
  "The claim holds a fingerprint, a short PENDING TTL and an owner token, and the payment provider or the database closes the last gap."
 ],
 "quiz": [
  {"q": "A token bucket holds 10 tokens and gains one every 500 ms. A client is quiet for 10 minutes and then sends 30 requests at once. How many get in?",
   "options": ["30, because it earned 1,200 tokens", "10, because the jar holds 10 at most", "2, because the rate is 2 a second", "None, because its key expired"],
   "answer": 1,
   "why": "Tokens stop at the size of the jar. An expired key is a new, full bucket, not an empty one. The demo let in 10 of 15 after 5 quiet seconds."},
  {"q": "A client pays 12.50 with key `k-7f3a` and gets `approved`. A bug then sends a 40.00 payment with the same key. The record stores a fingerprint of the body. What must the client get?",
   "options": ["The stored 12.50 answer, because the key matches", "A new charge of 40.00", "422, because the key belongs to another request", "409, because the key is busy"],
   "answer": 2,
   "why": "A different fingerprint means a different request, so the IETF draft asks for 422. A replay tells the client that 40.00 was approved when nothing was charged. 409 is for a key whose first attempt still runs."},
  {"q": "A limit of 100 a minute uses a sliding window counter. Last minute had 80 requests. This minute began 45 seconds ago and has 30. What is the estimate?",
   "options": ["110, so refuse", "30, so allow", "80, so allow", "50, so allow"],
   "answer": 3,
   "why": "15 seconds of last minute are still in the window: 80 × 15/60 = 20, plus 30 is 50. This is the formula of the Cloudflare example."},
  {"q": "Two servers each run `ZREMRANGEBYSCORE`, `ZCARD` and `ZADD` as separate commands for one card with a limit of 5. What can occur?",
   "options": ["More than 5 get in, because both read the count before either adds", "Exactly 5 get in, because Redis runs one command at a time",
               "Fewer than 5 get in, because one ZADD erases the other", "Redis refuses the second ZCARD"],
   "answer": 0,
   "why": "Each command is atomic, and the sequence is not. In the demo, 32 threads let in 5 to 22 with separate commands, and exactly 5 with one script.",
   "from": "cache-02"},
  {"q": "A server claims a key, charges the card, and dies before it writes DONE. The PENDING TTL is 30 s. The client retries after one minute. What occurs?",
   "options": ["The retry gets 409", "The retry claims the key and can charge again", "The retry gets the stored answer", "Redis keeps the PENDING until the server returns"],
   "answer": 1,
   "why": "The PENDING expired, so the next claim wins and charges. Redis cannot know that the first charge occurred. Send the same key to the payment provider, or write the record in the payment transaction."}
 ],
 "terms": [
  {"term": "Rate limit", "plain": "A rule that caps how often something may occur, such as 5 attempts for each card in a minute."},
  {"term": "Fixed window", "plain": "A counter that starts again every N seconds. Up to twice the limit gets through where two windows meet."},
  {"term": "Sliding window", "plain": "A count of the requests of the last N seconds, from a log of their times."},
  {"term": "Token bucket", "plain": "Up to C tokens, refilled at a fixed rate; each request takes one. It allows a burst of C, then the rate."},
  {"term": "GCRA", "plain": "The generic cell rate algorithm: a token bucket kept as one time, the theoretical arrival time."},
  {"term": "Idempotency key", "plain": "A value that the client sends with each attempt of one request, so the server can find a retry."},
  {"term": "Owner token", "plain": "A random value in the PENDING record that names the one attempt that may finish it."}
 ],
 "explain_back": {
  "prompt": "A teammate proposes: `GET idem:<key>`, charge if nothing is there, then `SET idem:<key> <answer> EX 86400`. Explain what goes wrong and what the record needs.",
  "answer": "A retry often arrives while the first attempt still waits for the bank. Both GETs find nothing, and both servers charge. So claim the key before the charge with `SET ... NX GET PX 30000`: one attempt wins, and the others see the claim. The claim needs a fingerprint of the body for 422, a short PENDING TTL for a crashed server, and an owner token so that only the owner writes DONE with IFEQ. A charge followed by a crash before DONE still needs the key at the payment provider."
 },
 "deeper": {
  "minutes": 10,
  "body": "Where the limit runs: a limit in Redis costs one network round trip for each request. A limit that only protects your own service can run inside each server, with the total divided by the number of servers. A business rule, such as attempts for each card, needs the shared count.\n\nThe key of a consumer: a program that reads payments from Kafka can use the payment id as its key. A workflow engine such as Temporal can use the workflow id and the step id. A new UUID for each attempt is the classic mistake.\n\nThe status code: the lab stores only the body of the answer. Stripe saves the status code and the body, so a replay of a refusal gives the same refusal."
 },
 "sources": [
  {"title": "INCREX and SET (Redis docs)", "url": INCREX},
  {"title": "Cloudflare: How we built rate limiting capable of scaling to millions of domains (2017)", "url": CF},
  {"title": "Brandur Leach: Rate limiting, cells, and GCRA", "url": GCRA},
  {"title": "Idempotent requests (Stripe API docs)", "url": STRIPE},
  {"title": "The Idempotency-Key HTTP header field (IETF draft 09)", "url": IETF}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/cache08_stage.py), added by another agent
from cache08_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/cache-08.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
