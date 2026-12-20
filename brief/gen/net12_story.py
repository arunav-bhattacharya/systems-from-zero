#!/usr/bin/env python3
"""The story video of net-12, "Production networking: load balancers, timeouts, retries and pools": writes
content/story/net-12.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/net12_stage.py): the
same coffee counter, the same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop, in the morning. A host takes each order and hands it to one of two baristas.
- The people: Ivy, a regular customer (your payments app, the client); Omar, the host (the load balancer); Leo, a barista (a backend), with a second barista.
- The stake: each morning, the first order of Ivy fails, and nobody knows why.
- Steps 1 to 3 (part 1): Omar gives two baristas one address and stops orders to a sick one (health checks, DNS copies stay); each order rides two connections; L4 and L7; the backends log 10.10.2.2; only L7 adds X-Forwarded-For, and a forged entry comes first.
- Steps 4 to 6 (part 2): one call waits for four things; with no limit, 134.9 s; two 1-second clocks stop a silent address and a slow barista (1.0 s); a coffee that trickles in passes both clocks (10.2 s, 200); a stopwatch for the whole call (orTimeout, 2.0 s).
- Steps 7 to 11 (part 3): Ivy cannot tell if a POST went through; RFC 9110 and the order number as an idempotency key; three kinds of failure; 1,000 customers reorder in step (400 served, 5,400 orders); full jitter (1,000 by 1,128 ms, 4,194 orders); 3 layers of 3 tries make 27; a retry budget below 10%.
- Steps 12 to 14 (part 4): the open line (a pooled connection) and three kinds of keepalive; each hop forgets by its own clock (JDK 30 s, AWS NLB 350 s); a sequence diagram of the 5-second balancer and the reset at 9 s; the three runs of Caller.java.
- Steps 15 and 16: how to do it on your own computer; the return.
- The first fix that fails: one timeout and a fixed reorder. The coffee that trickles in passes both 1-second clocks, and 1,000 customers who reorder at the same moments leave 600 with no coffee.
- The turn: a deadline on the whole call, a random wait before a safe reorder at one layer under a budget, and a pool that closes a quiet line before the balancer forgets it.
- The real thing: Lb.java and its output, Timeouts.java and its four times, RetryPolicy.kt (isIdempotent, mayRetry, backoffMs, RetryBudget), Jitter.java output, ConnectionPool.acquire, Caller.java output and the reset in tcpdump, in code panels.
- The cost or the limit: a balancer hides the address of the client (and the header can be forged); a retry of a POST can charge two times; retries multiply by layers; a short pool pays a new handshake more often.
- The return: the next morning, the first order goes through. In your code, look for the idle timeout of your HTTP client pool, and compare it with each balancer on the path; then keep only one place that retries.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net12_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09")
LESSON = json.loads((ROOT / "content/lessons/net-12.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


_lab = LESSON["lab"]
SRC = {
    "retry": (LAB / "solution/kotlin/sfz/net/l12/RetryPolicy.kt").read_text(),
    "pool": (LAB / "solution/kotlin/sfz/net/l12/ConnectionPool.kt").read_text(),
    "idle": (LAB / "test/kotlin/sfz/net/l12/IdleMismatchTest.kt").read_text(),
    "timeouts": (LAB / "demo/java/sfz/net/l12/demo/Timeouts.java").read_text(),
    "lb": (LAB / "demo/java/sfz/net/l12/demo/Lb.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + "\n".join([_lab["run"], *_lab["files"], *_lab["steps"], _lab["done_when"]])).replace("`", ""),
}
for f in ("lb12", "t12", "idle12"):
    if (RUN / f"{f}.txt").exists():   # the raw measured output, when this computer still has it
        SRC["run_" + f] = (RUN / f"{f}.txt").read_text()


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


IO, CO, OL, O2 = "io", "co", "ol", "o2"
BASE = ["omar", "leo", "b2", "ivy", "clock", "bucket"]
START = {"clock": {"ringing": False}, "bucket": {"fill": 0.6}, "leo": {"bad": False}, "b2": {"bad": False, "sleep": False}}
HIDE_C = {CO: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the order rail of the counter (the slips of the orders, each with its number: the idempotency key), and a
# stopwatch for the whole call (the deadline). The alarm clock stays the picture of one timeout.
things["rail"] = {"kind": "Rail", "at": [-9, -9], "phone": None, "name": "Order rail", "tag": "over",
                  "opts": {"orders": [], "slots": 6}}
things["watch"] = {"kind": "Stopwatch", "at": [9, 9], "phone": None, "name": "Deadline",
                   "opts": {"value": 0.0}}

SEQ_IDLE = seq(["Ivy", "Omar", "Leo"], [
    {"from": "Ivy", "to": "Omar", "label": "POST at 0 s"},
    {"from": "Omar", "to": "Leo", "label": "POST"},
    {"from": "Ivy", "to": "Omar", "label": "POST at 2 s"},
    {"from": "Omar", "to": "Leo", "label": "POST"},
    {"from": "Omar", "to": "Omar", "label": "7 s: forget the line"},
    {"from": "Ivy", "to": "Omar", "label": "POST at 9 s"},
    {"from": "Omar", "to": "Ivy", "label": "RST", "kind": "reply"},
    {"from": "Ivy", "to": "Ivy", "label": "Connection reset"},
], label="The balancer forgets the quiet connection at 7 s, so the POST at 9 s meets a reset")

STORY = {
    "slug": "net-12", "lesson": "net-12", "section": 0,
    "title": "The first order of the morning: balancers, timeouts, retries and pools",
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
        # ================= part 1: a load balancer, two connections
        {"part": 0, "title": "Each morning, the first order of Ivy fails",
         "chips": ["One host, two baristas", "A load balancer: one address", "Health checks stop a sick backend"],
         "show": BASE, "set": START, "links": HIDE_C,
         "beats": [
             {"say": "Each morning at your coffee shop, the first order of Ivy fails. Nobody knows why.",
              "mark": ["ivy"], "notes": [["top", "the first order fails", "danger"]]},
             {"say": "Ivy is your payments app. She orders a payment check, and a barista makes it.",
              "mark": ["ivy"], "move": [[IO, "req", 0]], "notes": [["right", "Ivy: your payments app", "sand"]]},
             {"say": "Omar, the host, takes each order and hands it to Leo or to the second barista.",
              "mark": ["omar"], "move": [[IO, "req", 0], [OL, "req", 800]]},
             {"say": "In the code, Omar is a load balancer: one address for many servers. Leo is one backend server.",
              "mark": ["omar"], "notes": [["top", "Omar: the load balancer", "sand"]]},
             {"say": "Why not give Ivy the two baristas through DNS? Each copy of a DNS answer stays until its TTL ends.",
              "voice": "Why not give Ivy the two baristas through D N S? Each copy of a D N S answer stays until its T T L ends.",
              "mark": ["b2"]},
             {"say": "So a dead barista stays in use. Omar stops orders to a barista that fails its health checks.",
              "mark": ["b2"], "set": {"b2": {"bad": True, "sleep": True}},
              "notes": [["right", "a failed health check", "danger"]]},
         ]},
        {"part": 0, "title": "Each order rides two connections, and Leo sees Omar",
         "chips": ["L4: picks a backend per connection", "L7: reads each HTTP request", "Backends log 10.10.2.2"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Lb.java, two kinds, run 1", "lines": cut("box1 run_lb12",
             "java $D/Lb.java l4 8080 ...",
             "java $D/Lb.java l7 8090 ...",
             "ledger-a GET /authorize from 10.10.2.2...",
             "ledger-b GET /authorize from 10.10.2.2...")},
         "beats": [
             {"say": "Look at one order up close. Ivy hands it to Omar, and Omar hands it to Leo.",
              "mark": ["omar"], "move": [[IO, "req", 0], [OL, "req", 800]]},
             {"say": "So each order rides two TCP connections: one from Ivy to Omar, and one from Omar to Leo.",
              "voice": "So each order rides two T C P connections: one from Ivy to Omar, and one from Omar to Leo.",
              "mark": ["ivy", "leo"], "move": [[IO, "req", 0], [OL, "req", 800]],
              "notes": [["top", "two connections per order", "plain"]]},
             {"say": "An L4 balancer picks a barista when a connection opens. Then it copies bytes and reads none of them.",
              "voice": "A layer four balancer picks a barista when a connection opens. Then it copies bytes and reads none of them.",
              "mark": ["omar"], "line": [0], "notes": [["top", "L4: one pick per connection", "plain"]]},
             {"say": "An L7 balancer ends the connection of Ivy, reads each order, and picks a barista for each one.",
              "voice": "A layer seven balancer ends the connection of Ivy, reads each order, and picks a barista for each one.",
              "mark": ["omar"], "line": [1], "notes": [["top", "L7: one pick per request", "plain"]]},
             {"say": "In the lab, both backends logged each request from 10.10.2.2, the balancer. They never saw Ivy at 10.10.1.10.",
              "voice": "In the lab, both backends logged each request from the address of the balancer. They never saw the address of Ivy.",
              "mark": ["leo"], "line": [2, 3], "move": [[OL, "req", 0]],
              "notes": [["left", "Leo logs 10.10.2.2", "plain"]]},
             {"say": "An L4 balancer spreads connections, not requests. A pool of four long-lived connections reaches at most four backends.",
              "voice": "A layer four balancer spreads connections, not requests. A pool of four long-lived connections reaches at most four backends.",
              "mark": ["omar"], "notes": [["top", "L4 spreads connections", "sand"]]},
         ]},
        {"part": 0, "title": "Only an L7 balancer writes down the address",
         "chips": ["`X-Forwarded-For` from the L7 balancer", "A client can send its own", "Trust it from the right"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of the box, L7", "lines": cut("box1 run_lb12 lb",
             "...X-Forwarded-For: (none)",
             "...X-Forwarded-For: 10.10.1.10",
             "curl -s -H 'X-Forwarded-For: 203.0.113.7'...",
             "X-Forwarded-For: 203.0.113.7, 10.10.1.10",
             "// append, never replace")},
         "beats": [
             {"say": "So how does Leo learn who ordered? Only the L7 balancer reads the order, so only it adds a line.",
              "voice": "So how does Leo learn who ordered? Only the layer seven balancer reads the order, so only it adds a line.",
              "mark": ["omar"], "line": [0, 1]},
             {"say": "The line is the header `X-Forwarded-For`, with the address of Ivy, 10.10.1.10.",
              "voice": "The line is the header X forwarded for, with the address of Ivy.",
              "mark": ["leo"], "line": [1], "move": [[OL, "req", 0]],
              "notes": [["left", "X-Forwarded-For: 10.10.1.10", "plain"]]},
             {"say": "But a customer can write that line too. In the lab, curl sent its own header with 203.0.113.7.",
              "voice": "But a customer can write that line too. In the lab, curl sent its own header with a forged address.",
              "mark": ["ivy"], "line": [2], "move": [[IO, "req", 0]]},
             {"say": "The balancer added the real address at the end, so the forged one came first.",
              "mark": ["leo"], "line": [3, 4], "notes": [["left", "the forged entry came first", "danger"]]},
             {"say": "So trust only the entries that your own proxies added, counted from the right. Now, how long does Ivy wait?",
              "mark": ["ivy"], "notes": [["top", "trust it from the right", "mint"]]},
         ]},
        # ================= part 2: timeouts and a deadline
        {"part": 1, "title": "One call waits for four things in a row",
         "chips": ["Pool, handshakes, headers, body", "No limit: 134.9 s for a connect", "A limit from the p99"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "The four waits of one call", "lines": cut("text",
             "1. a free connection from the pool;",
             "2. DNS, and the TCP and TLS handshakes;",
             "3. the headers of the answer...",
             "4. the body of the answer...")},
         "beats": [
             {"say": "Ivy waits at the counter, but for how long? With no limit, a call waits as long as the kernel does.",
              "mark": ["ivy"]},
             {"say": "An earlier test measured a connect to a port that drops packets: 134.9 seconds.",
              "voice": "An earlier test measured a connect to a port that drops packets: one hundred thirty-four point nine seconds.",
              "mark": ["ivy"], "notes": [["right", "no limit: 134.9 s", "danger"]]},
             {"say": "One call waits for four things, one after the other. First, a free connection from the pool.",
              "mark": ["ivy"], "line": [0]},
             {"say": "Then DNS, and the TCP and TLS handshakes.",
              "voice": "Then D N S, and the T C P and T L S handshakes.",
              "mark": ["omar"], "line": [1], "move": [[IO, "req", 0, "back"]]},
             {"say": "Then the headers of the answer, which is the work of the bank. Last, the body, which can arrive in pieces.",
              "mark": ["leo"], "line": [2, 3], "move": [[OL, "req", 0], [OL, "back", 900, "back"]]},
             {"say": "A connect that takes more than a few round trips does not succeed. So its timeout can be short.",
              "mark": ["clock"], "line": [1]},
             {"say": "The answer limit comes from the p99 of the bank. Ninety-nine answers in 100 beat that time.",
              "voice": "The answer limit comes from the P ninety-nine of the bank. Ninety-nine answers in one hundred beat that time.",
              "mark": ["clock"], "line": [2], "notes": [["top", "answer limit: from the p99", "plain"]]},
         ]},
        {"part": 1, "title": "Two clocks of one second stop a silent call",
         "chips": ["`connectTimeout` and `timeout`, 1 s each", "Silent address: 1.0 s", "A 3 s barista: 1.0 s"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Timeouts.java and its output", "lines": cut("timeouts box2",
             "HttpClient.newBuilder()",
             "  .connectTimeout(Duration.ofSeconds(1))",
             "Duration requestTimeout =",
             "  Duration.ofSeconds(1);",
             "1. connect to a silent address",
             "   1.0 s  HttpConnectTimeoutException...",
             "2. a server that takes 3 s to answer",
             "   1.0 s  HttpTimeoutException...")},
         "beats": [
             {"say": "In the lab, Ivy sets two clocks of 1 second. In the code, they are `connectTimeout` and the request `timeout`.",
              "voice": "In the lab, Ivy sets two clocks of one second. In the code, they are the connect timeout and the request timeout.",
              "mark": ["clock"], "line": [0, 1, 2, 3], "notes": [["top", "two clocks: 1 s each", "plain"]]},
             {"say": "The lab program makes four calls with the Java HTTP client. Guess each time first.",
              "voice": "The lab program makes four calls with the Java H T T P client. Guess each time first.",
              "mark": ["ivy"]},
             {"say": "First, a connect to an address that never answers. The connect clock rang after 1.0 second.",
              "voice": "First, a connect to an address that never answers. The connect clock rang after one second.",
              "mark": ["clock"], "line": [4, 5], "set": {"clock": {"ringing": True}},
              "move": [[IO, "req", 0]], "notes": [["right", "silent address: 1.0 s", "plain"]]},
             {"say": "Second, a barista who waits 3 seconds before the answer. The request clock rang after 1.0 second too.",
              "voice": "Second, a barista who waits three seconds before the answer. The request clock rang after one second too.",
              "mark": ["leo"], "line": [6, 7], "set": {"clock": {"ringing": True}, "leo": {"sleep": True}},
              "move": [[IO, "req", 0], [OL, "req", 700]], "notes": [["left", "slow barista: 1.0 s", "plain"]]},
             {"say": "Each kind of wait gives its own exception. So far, the two clocks do their job.",
              "mark": ["clock"], "line": [5, 7]},
         ]},
        {"part": 1, "title": "A coffee that trickles in passes both clocks",
         "chips": ["Headers, then 1 byte each 500 ms", "10.2 s, and a 200", "`orTimeout(2, SECONDS)`: 2.0 s"],
         "show": BASE + ["watch"], "set": START, "links": HIDE_C,
         "code": {"title": "Timeouts.java and its output", "lines": cut("timeouts box2",
             "3. a body that trickles in",
             "  10.2 s  200, 20 bytes of body",
             "client.sendAsync(",
             "  .orTimeout(2, TimeUnit.SECONDS).get());",
             "4. the same, with a 2 s deadline",
             "   2.0 s  TimeoutException: null")},
         "beats": [
             {"say": "Third, Leo shows the cup at once, then pours one drop each 500 ms. What time do you expect?",
              "voice": "Third, Leo shows the cup at once, then pours one drop each half second. What time do you expect?",
              "mark": ["leo"], "line": [0], "move": [[OL, "slow", 0, "back"], [IO, "slow", 1400, "back"]]},
             {"say": "No clock rang. The call took 10.2 seconds and returned 200, a success.",
              "voice": "No clock rang. The call took ten point two seconds and returned two hundred, a success.",
              "mark": ["ivy"], "line": [0, 1], "notes": [["right", "10.2 s, then 200", "danger"]]},
             {"say": "The request timeout stops at the headers, so nothing limited the body. The call succeeded, ten times later than each limit.",
              "mark": ["clock"], "line": [1]},
             {"say": "Fourth, Ivy adds a stopwatch for the whole call. In the code, that is a deadline: `orTimeout`, two seconds.",
              "voice": "Fourth, Ivy adds a stopwatch for the whole call. In the code, that is a deadline: or timeout, two seconds.",
              "mark": ["watch"], "line": [2, 3], "set": {"watch": {"value": 0.5}},
              "notes": [["right", "the deadline: whole call", "sand"]]},
             {"say": "The deadline stopped the call after 2.0 seconds, with a `TimeoutException`.",
              "voice": "The deadline stopped the call after two seconds, with a timeout exception.",
              "mark": ["watch"], "line": [4, 5], "set": {"watch": {"value": 0.99}},
              "notes": [["right", "deadline: 2.0 s", "mint"]]},
             {"say": "When your service calls another one, pass on the time that is left. And when a clock rings, Ivy orders again.",
              "mark": ["ivy"], "set": {"watch": {"value": 0.99}}},
         ]},
        # ================= part 3: retries
        {"part": 2, "title": "Ivy cannot tell if her order went through",
         "chips": ["`POST /authorize` timed out", "RFC 9110: idempotent methods", "An idempotency key makes POST safe"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": []}), "links": HIDE_C,
         "code": {"title": "RetryPolicy.kt", "lines": cut("retry",
             "private val idempotentMethods = setOf(",
             "  \"GET\", \"HEAD\", \"OPTIONS\", \"TRACE\",",
             "  \"PUT\", \"DELETE\")",
             "fun isIdempotent(request: Request)...",
             "  request.method.uppercase() in ...",
             "  (request.method.uppercase() == \"POST\"",
             "   && request.idempotencyKey != null)")},
         "beats": [
             {"say": "Ivy sends a payment check, `POST /authorize`. Her clock rings after the order went out.",
              "voice": "Ivy sends a payment check, post slash authorize. Her clock rings after the order went out.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}, "move": [[IO, "req", 0], [OL, "req", 700]]},
             {"say": "Ivy cannot tell if the bank approved it. If she orders again, the card can pay two times.",
              "mark": ["ivy"], "notes": [["right", "a second POST pays twice", "danger"]]},
             {"say": "RFC 9110 calls a method idempotent when two equal requests have the effect of one.",
              "voice": "R F C nine thousand one hundred ten calls a method idempotent when two equal requests have the effect of one.",
              "mark": ["ivy"], "line": [0], "notes": [["top", "idempotent: two act as one", "plain"]]},
             {"say": "It names GET, PUT, DELETE, HEAD, OPTIONS and TRACE. It does not name POST.",
              "voice": "It names get, put, delete, head, options and trace. It does not name post.",
              "mark": ["ivy"], "line": [1, 2]},
             {"say": "So Ivy writes a number on each order slip. In the code, that number is an idempotency key, and a second POST with it is safe.",
              "voice": "So Ivy writes a number on each order slip. In the code, that number is an idempotency key, and a second post with it is safe.",
              "mark": ["rail"], "line": [3, 5, 6], "set": {"rail": {"orders": ["7"]}},
              "notes": [["left", "the slip number: idempotency key", "sand"]]},
         ]},
        {"part": 2, "title": "Three kinds of failure get three answers",
         "chips": ["Refused: the request never left", "Reset: only an idempotent retry", "A 400 or 500: no retry"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": ["7"]}), "links": HIDE_C,
         "code": {"title": "RetryPolicy.kt, mayRetry", "lines": cut("retry",
             "when (outcome) {",
             "Outcome.ConnectRefused,",
             "  Outcome.ConnectTimeout -> true",
             "  // nothing was sent",
             "Outcome.Reset, Outcome.ReadTimeout ->",
             "  isIdempotent(request)",
             "  // it may have been acted on",
             "is Outcome.Status ->...")},
         "beats": [
             {"say": "Now sort the failures by what they tell Ivy.",
              "mark": ["ivy"], "line": [0]},
             {"say": "Connection refused, or a connect timeout: the order never left. So Ivy orders again.",
              "mark": ["omar"], "line": [1, 2, 3], "move": [[IO, "req", 0]],
              "notes": [["right", "never left: retry", "mint"]]},
             {"say": "A reset or a read timeout: the order can be at the bank already. So retry only an idempotent request.",
              "mark": ["rail"], "line": [4, 5, 6], "notes": [["left", "maybe done: idempotent only", "plain"]]},
             {"say": "An answer such as 400 or 500: the same order gets the same answer. So do not retry.",
              "voice": "An answer such as four hundred or five hundred: the same order gets the same answer. So do not retry.",
              "mark": ["leo"], "line": [7], "notes": [["left", "an answer: no retry", "danger"]]},
             {"say": "In the lab, this choice is `mayRetry`, in `RetryPolicy.kt`.",
              "voice": "In the lab, this choice is may retry, in retry policy dot K T.",
              "mark": ["ivy"], "line": [0, 7]},
         ]},
        {"part": 2, "title": "One thousand customers reorder at the same moments",
         "chips": ["The bank is down for 250 ms", "Then 100 answers in each 10 ms", "No jitter: 400 of 1,000"],
         "show": BASE + ["watch", "rail", "crowd"], "set": dict(START, rail={"orders": []}, crowd={"people": 8}),
         "links": {},
         "code": {"title": "Output of Jitter.java", "lines": cut("box3",
             "no jitter: wait min(1 s, 100 ms x 2^n)",
             "     ms  arrived  answered",
             "      0     1000         0",
             "    300     1000       100",
             "    700      900       100",
             "   1500      800       100",
             "answered 400 of 1000 clients...",
             "...5400 requests in all...")},
         "beats": [
             {"say": "Now picture 1,000 customers whose orders failed at the same moment. The barista is down for 250 ms.",
              "voice": "Now picture one thousand customers whose orders failed at the same moment. The barista is down for two hundred fifty milliseconds.",
              "mark": ["crowd"], "set": {"leo": {"bad": True}}, "move": [[CO, "req", 0]],
              "notes": [["left", "1,000 failed orders", "plain"]]},
             {"say": "After that, Leo makes 100 coffees in each 10 ms.",
              "voice": "After that, Leo makes one hundred coffees in each ten milliseconds.",
              "mark": ["leo"], "notes": [["left", "100 answers each 10 ms", "plain"]]},
             {"say": "Each customer reorders after 100, 200, 400 and 800 ms, for six attempts. Each wait is 1 second at most.",
              "voice": "Each customer reorders after one hundred, two hundred, four hundred and eight hundred milliseconds, for six attempts. Each wait is one second at most.",
              "mark": ["crowd"], "line": [0]},
             {"say": "Make a guess: how many customers get coffee?",
              "mark": ["crowd"]},
             {"say": "Each customer computes the same waits, so each round lands in one 10 ms slot. The rail fills at once.",
              "voice": "Each customer computes the same waits, so each round lands in a single slot of ten milliseconds. The rail fills at once.",
              "mark": ["rail"], "line": [1, 2, 3, 4, 5],
              "set": {"rail": {"orders": [{"n": "1", "kind": "late"}, {"n": "2", "kind": "late"}, {"n": "3", "kind": "late"},
                                          {"n": "4", "kind": "late"}, {"n": "5", "kind": "late"}, {"n": "6", "kind": "late"}]}},
              "move": [[CO, "kill", 0], [CO, "kill", 120], [CO, "kill", 240]]},
             {"say": "Only 400 customers got coffee, with 5,400 orders in all. Six hundred got none.",
              "voice": "Only four hundred customers got coffee, with five thousand four hundred orders in all. Six hundred got none.",
              "mark": ["crowd"], "line": [6, 7],
              "set": {"rail": {"orders": [{"n": "1", "kind": "late"}, {"n": "2", "kind": "late"}, {"n": "3", "kind": "late"},
                                          {"n": "4", "kind": "late"}, {"n": "5", "kind": "late"}, {"n": "6", "kind": "late"}]}},
              "notes": [["left", "400 of 1,000 served", "danger"]]},
         ]},
        {"part": 2, "title": "Random waits serve all one thousand customers",
         "chips": ["Full jitter: random below the ceiling", "1,000 of 1,000 by 1,128 ms", "4,194 orders, busiest 155"],
         "show": BASE + ["watch", "rail", "crowd"], "set": dict(START, rail={"orders": []}, crowd={"people": 8}),
         "links": {},
         "code": {"title": "RetryPolicy.kt and Jitter.java", "lines": cut("retry box3",
             "fun backoffMs(retry: Int): Long {",
             "  val ceiling = min(capMs, baseMs shl ...",
             "  // 100, 200, 400 ... capped",
             "  return (random() * ceiling).toLong()",
             "  // full jitter: anywhere below",
             "answered 1000 of 1000 clients...",
             "the last at 1128 ms; 4194 requests in all",
             "busiest 10 ms: 155 retries")},
         "beats": [
             {"say": "Now each customer waits a random time below the same ceiling. That random wait is jitter.",
              "mark": ["crowd"], "line": [3, 4], "notes": [["top", "jitter: a random wait", "sand"]]},
             {"say": "In the code, `backoffMs` doubles the ceiling, and full jitter picks a time anywhere below it.",
              "voice": "In the code, back off M S doubles the ceiling, and full jitter picks a time anywhere below it.",
              "mark": ["crowd"], "line": [0, 1, 2, 3]},
             {"say": "The slips now arrive a few at a time.",
              "mark": ["rail"], "set": {"rail": {"orders": ["1", "2"]}},
              "move": [[CO, "kill", 0], [CO, "back", 700, "back"], [CO, "kill", 1400], [CO, "back", 2100, "back"]]},
             {"say": "All 1,000 customers got coffee, the last at 1,128 ms.",
              "voice": "All one thousand customers got coffee, the last at one thousand one hundred twenty-eight milliseconds.",
              "mark": ["crowd"], "line": [5, 6], "set": {"rail": {"orders": ["1", "2"]}},
              "notes": [["left", "1,000 of 1,000 served", "mint"]]},
             {"say": "It took only 4,194 orders. The busiest 10 ms held 155 retries, not 1,000.",
              "voice": "It took only four thousand one hundred ninety-four orders. The busiest ten milliseconds held one hundred fifty-five retries, not one thousand.",
              "mark": ["rail"], "line": [6, 7], "set": {"rail": {"orders": ["1", "2"]}}},
         ]},
        {"part": 2, "title": "Three layers of three tries make 27 orders",
         "chips": ["Retry at one layer only", "A retry budget: below 10%", "An empty bucket says no"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": ["7"]}), "links": HIDE_C,
         "code": {"title": "RetryPolicy.kt, RetryBudget", "lines": cut("retry",
             "private val ratio: Double = 0.1",
             "fun onRequest() {",
             "  left = min(maxTokens, left + ratio)",
             "fun tryRetry(): Boolean {",
             "  if (left < 1.0 - 1e-9) return false",
             "  // the storm stops here",
             "  left = maxOf(0.0, left - 1.0)")},
         "beats": [
             {"say": "Retries also multiply. Three layers that each try three times make 27 requests at the bottom.",
              "voice": "Retries also multiply. Three layers that each try three times make twenty-seven requests at the bottom.",
              "mark": ["ivy", "omar", "leo"], "notes": [["top", "3 layers: 27 requests", "danger"]]},
             {"say": "The Google SRE book says: retry only in the layer just above the failure.",
              "voice": "The Google S R E book says: retry only in the layer just above the failure.",
              "mark": ["omar"], "notes": [["top", "retry at one layer", "mint"]]},
             {"say": "It also gives a retry budget. Retries are allowed only while they stay below 10% of the requests.",
              "voice": "It also gives a retry budget. Retries are allowed only while they stay below ten percent of the requests.",
              "mark": ["bucket"], "notes": [["left", "the budget: below 10%", "sand"]]},
             {"say": "In the code, the bucket is a `RetryBudget`. Each request adds a tenth of a token, and each retry takes one token.",
              "voice": "In the code, the bucket is a retry budget. Each request adds a tenth of a token, and each retry takes one token.",
              "mark": ["bucket"], "line": [0, 1, 2, 6]},
             {"say": "When the bucket is empty, `tryRetry` says no, and the storm stops there.",
              "voice": "When the bucket is empty, try retry says no, and the storm stops there.",
              "mark": ["bucket"], "line": [3, 4, 5], "set": {"bucket": {"fill": 0}}},
             {"say": "But the first order of the morning still fails, and a retry does not help a POST.",
              "voice": "But the first order of the morning still fails, and a retry does not help a post.",
              "mark": ["ivy"], "set": {"bucket": {"fill": 0}}},
         ]},
        # ================= part 4: the idle line
        {"part": 3, "title": "Ivy keeps her line to Omar open",
         "chips": ["A pooled connection", "Three kinds of keepalive", "JDK 30 s, AWS NLB 350 s"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": ["7"]}), "links": HIDE_C,
         "code": {"title": "ConnectionPool.kt, acquire", "lines": cut("pool",
             "fun acquire(): Lease {",
             "val stale = now - since >= idleTimeoutMs ||",
             "  now - openedAt.getValue(c.id) >= ...",
             "  if (stale) close(c)",
             "idleSince.removeLastOrNull()?.let ...",
             "  // LIFO: the warmest one")},
         "beats": [
             {"say": "Back to the first order of the morning. Ivy keeps her line to Omar open between orders.",
              "mark": ["ivy"], "move": [[IO, "req", 0, "back"], [IO, "back", 900]]},
             {"say": "In the code, that line is a pooled connection. Only the first request pays the handshakes.",
              "mark": ["ivy"], "notes": [["right", "a pooled connection", "sand"]]},
             {"say": "Do not mix up three kinds of keepalive. HTTP keep-alive is the reuse of one connection for many requests.",
              "voice": "Do not mix up three kinds of keepalive. H T T P keep-alive is the reuse of one connection for many requests.",
              "mark": ["ivy"], "notes": [["top", "keep-alive: reuse", "plain"]]},
             {"say": "TCP keepalive sends empty probes. In the lab box, the first probe goes after 7,200 seconds of silence.",
              "voice": "T C P keepalive sends empty probes. In the lab box, the first probe goes after seven thousand two hundred seconds of silence.",
              "mark": ["ivy"], "notes": [["top", "TCP keepalive: 7,200 s", "plain"]]},
             {"say": "A protocol ping, such as the PING frame of HTTP/2, works inside the protocol.",
              "voice": "A protocol ping, such as the ping frame of H T T P two, works inside the protocol.",
              "mark": ["omar"], "notes": [["top", "a PING frame", "plain"]]},
             {"say": "Each hop forgets quiet lines by its own clock. The JDK client keeps them 30 seconds by default.",
              "voice": "Each hop forgets quiet lines by its own clock. The J D K client keeps them thirty seconds by default.",
              "mark": ["ivy"], "notes": [["right", "JDK pool: 30 s", "plain"]]},
             {"say": "AWS documents 350 seconds for its network load balancer. Then the client gets a TCP reset.",
              "voice": "A W S documents three hundred fifty seconds for its network load balancer. Then the client gets a T C P reset.",
              "mark": ["omar"], "notes": [["top", "AWS NLB: 350 s", "plain"]]},
             {"say": "In the lab pool, `acquire` throws out each idle connection past its idle time or its maximum lifetime.",
              "voice": "In the lab pool, acquire throws out each idle connection past its idle time or its maximum lifetime.",
              "mark": ["ivy"], "line": [0, 1, 2, 3]},
         ]},
        {"part": 3, "title": "Omar forgets the quiet line, and the order fails",
         "chips": ["The balancer forgets after 5 s", "POST at 9 s: a reset", "Leo never sees it"],
         "flat": {"svg": SEQ_IDLE},
         "beats": [
             {"say": "Here is the order in time. In the lab, Ivy orders at zero seconds and at two seconds, on one connection.",
              "n": 4, "hi": ["m0", "m1", "m2", "m3"]},
             {"say": "Leo answers both, and then the line stays quiet. At seven seconds, Omar forgets it and tells Ivy nothing.",
              "n": 5, "hi": ["m4"]},
             {"say": "At nine seconds, Ivy sends a POST on the old line. Omar answers with a reset.",
              "voice": "At nine seconds, Ivy sends a post on the old line. Omar answers with a reset.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Ivy gets `Connection reset`, and Leo never sees the order. Her pool still took the line for a good one.",
              "voice": "Ivy gets a connection reset, and Leo never sees the order. Her pool still took the line for a good one.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "So the failure comes only after a quiet time, never under load. That is the first order of each morning.",
              "n": 8, "hi": ["m4"]},
         ]},
        {"part": 3, "title": "A pool shorter than the balancer stops the reset",
         "chips": ["POST, 30 s pool: reset", "GET: sent again, 200", "POST, 4 s pool: 200"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": ["7"]}), "links": HIDE_C,
         "code": {"title": "Output of Caller.java", "lines": cut("box4 run_idle12",
             "pool idle timeout: 30 (the default) s",
             "t= 2.0 s  POST  200 ...",
             "t= 9.0 s  POST  failed: IOException...",
             "...(SocketException: Connection reset)",
             "t= 9.0 s  GET  200 ...",
             "pool idle timeout: 4 s",
             "t= 9.0 s  POST  200 ...",
             "Flags [R.], seq 200318140 ...")},
         "beats": [
             {"say": "The lab ran `Caller.java` three ways against that balancer. First, a POST with the default pool of 30 seconds.",
              "voice": "The lab ran caller dot java three ways against that balancer. First, a post with the default pool of thirty seconds.",
              "mark": ["ivy"], "line": [0, 1], "move": [[IO, "req", 0], [OL, "req", 700]]},
             {"say": "The call at 9 seconds failed with `Connection reset`. tcpdump saw the reset flag, R.",
              "voice": "The call at nine seconds failed with a connection reset. T C P dump saw the reset flag.",
              "mark": ["omar"], "line": [2, 3, 7], "move": [[IO, "empty", 0]],
              "notes": [["right", "POST at 9 s: reset", "danger"]]},
             {"say": "Second, a GET. The JDK sent it again on a new connection after the reset, and it returned 200.",
              "voice": "Second, a get. The J D K sent it again on a new connection after the reset, and it returned two hundred.",
              "mark": ["ivy"], "line": [4], "move": [[IO, "empty", 0], [IO, "req", 900], [OL, "req", 1500]]},
             {"say": "Third, a POST with a 4-second pool. The pool closed the line first, so the call opened a new one and returned 200.",
              "voice": "Third, a post with a four-second pool. The pool closed the line first, so the call opened a new one and returned two hundred.",
              "mark": ["ivy"], "line": [5, 6], "move": [[IO, "req", 0], [OL, "req", 700], [OL, "back", 1400, "back"], [IO, "back", 2100, "back"]],
              "notes": [["right", "4 s pool: 200", "mint"]]},
             {"say": "So keep the pool idle timeout below the balancer, and the balancer below the backend.",
              "mark": ["omar"], "notes": [["top", "pool < balancer < backend", "mint"]]},
             {"say": "Add a maximum lifetime too, so that the pool also follows changes in DNS.",
              "voice": "Add a maximum lifetime too, so that the pool also follows changes in D N S.",
              "mark": ["ivy"], "notes": [["top", "and a maximum lifetime", "plain"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "17 tests fail, then pass", "A pool against a 350 s balancer"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box2 box3 box4 idle",
             "docker compose -f env/labbox.yml run --rm box",
             "java /labs/net/src/demo/java/sfz/net/l12/demo/Timeouts.java",
             "java /labs/net/src/demo/java/sfz/net/l12/demo/Jitter.java",
             "java -Djdk.httpclient.keepalive.timeout=4 $D/Caller.java ...",
             "./gradlew :net:test --tests 'sfz.net.l12.*'",
             "labs/net/src/main/kotlin/sfz/net/l12/RetryPolicy.kt",
             "labs/net/src/main/kotlin/sfz/net/l12/ConnectionPool.kt",
             "FakeLb(idleTimeoutMs = 350_000, clock = clock)",
             "val c = caller(poolIdleMs = 600_000)",
             "Run the tests until all 17 pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, open the lab box with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, open the lab box with Docker.",
              "line": [0]},
             {"say": "Run `Timeouts.java` and `Jitter.java`, and write your guesses first.",
              "voice": "Run the timeouts program and the jitter program, and write your guesses first.",
              "line": [1, 2]},
             {"say": "Run `Caller.java` with a 4-second pool, and compare it with the default pool.",
              "voice": "Run caller dot java with a four-second pool, and compare it with the default pool.",
              "line": [3]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 17 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all seventeen tests failed at first.",
              "line": [4]},
             {"say": "Write `RetryPolicy.kt` and `ConnectionPool.kt`. `IdleMismatchTest` puts a 600-second pool against a 350-second balancer.",
              "voice": "Write the retry policy and the connection pool. The idle mismatch test puts a six-hundred-second pool against a balancer of three hundred fifty seconds.",
              "line": [5, 6, 7, 8]},
             {"say": "Run the tests until all 17 pass.",
              "voice": "Run the tests until all seventeen pass.",
              "line": [9]},
         ]},
        {"part": 3, "title": "The next morning, the first order goes through",
         "chips": ["Pool below balancer below backend", "One deadline per call", "One layer retries, with jitter"],
         "show": BASE + ["watch", "rail"], "set": dict(START, rail={"orders": ["7"]}, watch={"value": 0.3}),
         "links": HIDE_C,
         "code": {"title": "ConnectionPool.kt and Caller.java", "lines": cut("pool box4",
             "private val idleTimeoutMs: Long,",
             "private val maxLifetimeMs: Long,",
             "-Djdk.httpclient.keepalive.timeout=4")},
         "beats": [
             {"say": "The next morning, Ivy closes her quiet line at four seconds, before Omar forgets it at five.",
              "mark": ["ivy"], "line": [2], "notes": [["right", "pool closes before balancer", "mint"]]},
             {"say": "Her first order goes through, with one deadline for the whole call.",
              "mark": ["watch"], "move": [[IO, "req", 0], [OL, "req", 700], [OL, "back", 1400, "back"], [IO, "back", 2100, "back"]],
              "notes": [["top", "the first order succeeds", "mint"]]},
             {"say": "A failed order goes again only if it is safe, after a random wait, at one layer, under a budget.",
              "mark": ["rail", "bucket"]},
             {"say": "In your code, look for the idle timeout of your HTTP client pool. Is it below each balancer on the path?",
              "voice": "In your code, look for the idle timeout of your H T T P client pool. Is it below each balancer on the path?",
              "mark": ["ivy"], "line": [0, 1], "notes": [["top", "your pool below your balancer?", "sand"]]},
             {"say": "Then look for each place that retries, and keep only one.",
              "mark": ["omar"], "notes": [["top", "one place that retries", "sand"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "ping", "ceiling"}:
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
    out = ROOT / "content/story/net-12.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
