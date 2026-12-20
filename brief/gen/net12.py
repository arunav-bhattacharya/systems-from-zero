"""Lesson net-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net12.py

The running example: the payments app of a café calls the bank, which runs on many machines behind a load balancer.
In the lab, the balancer is `Lb.java` and the bank machines are `Backend.java` (labs/net/src/demo/java/sfz/net/l12/demo).
Each number and each output comes from a run on the test Mac (Apple M2 Max; lab box and lab network: Ubuntu 24.04,
OpenJDK 25.0.5.1, curl 8.5.0) or from a source that the text names. The runs are listed in brief/retrofit/net-12.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import sequence, bars, figure

lab = "labs/net/src"
RFC = "https://www.rfc-editor.org/rfc/"
BOX = "docker compose -f env/labbox.yml run --rm box"
DEMO = f"{lab}/demo/java/sfz/net/l12/demo"
AWS_NLB = "https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html"
AWS_XFF = "https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html"
JDK_HTTP = "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/module-summary.html"
SRE = "https://sre.google/sre-book/handling-overload/"


def bash(title, src, file=None):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


# ------------------------------------------------------------------ part 1
S0 = """A load balancer gives many servers one address, and each request through it rides two TCP connections. So the backend sees the address of the balancer, not the address of the app.

DNS can also give several addresses. But each copy of a DNS answer stays until its TTL ends, so a dead machine stays in use. A balancer stops sending work to a backend that fails its health checks.

Balancers come in two kinds:

1. An L4 balancer picks a backend when a connection opens, then copies bytes both ways and reads none of them.
2. An L7 balancer ends the TCP connection and the TLS of the app, reads each HTTP request, and picks a backend for each one.

So an L4 balancer spreads connections, not requests. An app with a pool of four long-lived connections reaches at most four backends.

In the box below, `Lb.java` runs both kinds on the host router. In three runs, both backends logged each request from 10.10.2.2, the address of router. They never saw 10.10.1.10, the address of client. Only the L7 balancer reads HTTP, so only it added `X-Forwarded-For: 10.10.1.10`.

Read that header with care. A client can send its own, and the balancer adds to the end of it. In the box, a forged `203.0.113.7` arrived before the real address. AWS documents the same rule for its L7 balancer. So trust only the entries that your own proxies added, counted from the right.

Next action: run the box, and predict the address that each backend logs."""

SEQ0 = [("call", 0, 1, ("connection 1: GET /authorize", "GET /authorize")),
        ("note", 1, "reads the request", "stone"),
        ("call*", 1, 2, ("connection 2: GET + X-Forwarded-For: 10.10.1.10", "+ X-Forwarded-For")),
        ("note", 2, ("logs 10.10.2.2", "logs 10.10.2.2"), "stone"),
        ("reply", 2, 1, "200"), ("reply", 1, 0, "200")]
P0 = [(("app 10.10.1.10", "app"), "sky"), (("L7 balancer", "L7 LB"), "lilac"), ("ledger-a", "mint")]
L0 = ("Sequence of three parties. The app at 10.10.1.10 sends GET /authorize on connection 1 to the L7 balancer. "
      "The balancer reads it and sends it on connection 2 to ledger-a, with X-Forwarded-For: 10.10.1.10. "
      "ledger-a logs the address 10.10.2.2 of the balancer, and the answer 200 goes back on both connections.")
FIG0 = figure(
    "Through a balancer, a request rides two connections, and the backend sees the balancer",
    "One request through the L7 balancer of the box below.",
    sequence(L0, P0, SEQ0), sequence(L0, P0, SEQ0, wide=False),
    "From three runs on the lab network, in Linux on the test Mac. The L4 balancer gives the same address, with no header.")

TRY0 = bash("on the Mac, in the labs folder", """
docker compose -f env/net.yml up -d
n() { docker compose -f env/net.yml exec "$@"; }
D=/labs/net/src/demo/java/sfz/net/l12/demo
n -d server sh -c "java $D/Backend.java 8081 ledger-a > /tmp/a.log"
n -d server sh -c "java $D/Backend.java 8082 ledger-b > /tmp/b.log"
n -d router sh -c "java $D/Lb.java l4 8080 10.10.2.20:8081,10.10.2.20:8082 > /tmp/l4.log"
n -d router sh -c "java $D/Lb.java l7 8090 10.10.2.20:8081,10.10.2.20:8082 > /tmp/l7.log"
n router sh -c 'until grep -q L4 /tmp/l4.log 2>/dev/null && grep -q L7 /tmp/l7.log 2>/dev/null; do sleep 0.5; done'
n server sh -c 'until grep -q listening /tmp/a.log 2>/dev/null && grep -q listening /tmp/b.log 2>/dev/null; do sleep 0.5; done'
n client sh -c 'for i in 1 2; do curl -s http://10.10.1.2:8080/authorize; done'
n client sh -c 'for i in 1 2; do curl -s http://10.10.1.2:8090/authorize; done'
n client curl -s -H 'X-Forwarded-For: 203.0.113.7' http://10.10.1.2:8090/authorize
n router ss -tn
n router pkill java; n server pkill java
""", f"{DEMO}/Lb.java")

E0 = """From run 1 of three:

```text
ledger-a GET /authorize from 10.10.2.2:33598, X-Forwarded-For: (none)
ledger-b GET /authorize from 10.10.2.2:49292, X-Forwarded-For: (none)
ledger-a GET /authorize from 10.10.2.2:33604, X-Forwarded-For: 10.10.1.10
ledger-b GET /authorize from 10.10.2.2:49306, X-Forwarded-For: 10.10.1.10
ledger-a GET /authorize from 10.10.2.2:33604, X-Forwarded-For: 203.0.113.7, 10.10.1.10
State Recv-Q Send-Q      Local Address:Port         Peer Address:PortProcess
ESTAB 0      0      [::ffff:10.10.2.2]:49306 [::ffff:10.10.2.20]:8082
ESTAB 0      0      [::ffff:10.10.2.2]:33604 [::ffff:10.10.2.20]:8081
```

Both balancers took turns between the two backends. Only the L7 balancer added the header, after the forged entry. Its last request used port 33604 again, and `ss` shows its two backend connections still open. The L4 connections closed with the curl that opened them. Your ports can be different. When you are done: `docker compose -f env/net.yml down -v`."""

# ------------------------------------------------------------------ part 2
S1 = """Give each wait of a network call its own limit, and give the whole call a deadline. On the test Mac, a body that trickled in passed two 1-second timeouts and took 10.2 seconds.

With no limit, a call waits as long as the kernel does. The lesson "TCP connections: handshake, states and TIME_WAIT" measured 134.9 seconds for a connect to a port that drops packets.

One call waits for several things, one after the other:

1. a free connection from the pool;
2. DNS, and the TCP and TLS handshakes;
3. the headers of the answer, which is the work of the bank;
4. the body of the answer, which can arrive in pieces.

A connect that takes more than a few round trips does not succeed, so its timeout can be short. The limit for the answer comes from the p99 of the bank: the time that 99 answers in 100 beat.

The box below runs `Timeouts.java`: four calls with the JDK HttpClient, each with a 1-second `connectTimeout` and a 1-second request `timeout`. Three runs gave the same times:

1. A connect to an address with no answer stopped after 1.0 s.
2. A server that waits 3 s stopped after 1.0 s.
3. A server that sends its headers, then one byte each 500 ms, took 10.2 s and returned 200.
4. The same call with `orTimeout(2, SECONDS)` stopped after 2.0 s.

The request timeout stops at the headers, so nothing limited the body. Only the deadline on the whole call stopped it. When your service calls another one, pass on the time that is left.

Next action: run the box, and write your guess for each of the four times first."""

ROWS1 = [("1. silent address", 1000, "1.0 s", "sky"), ("2. server waits 3 s", 1000, "1.0 s", "sky"),
         ("3. body trickles in", 10200, "10.2 s", "sky"), ("4. same, 2 s deadline", 2000, "2.0 s", "mint")]
L1 = ("Bar chart of seconds for four calls, each with a 1-second connect timeout and a 1-second request timeout: "
      "silent address 1.0, server that waits 3 s 1.0, body that trickles in 10.2, the same with a 2-second "
      "deadline 2.0.")
FIG1 = figure(
    "A body that trickles in passed both 1-second timeouts and took 10.2 s",
    "Seconds for each call of `Timeouts.java`. Each call has a 1 s connect timeout and a 1 s request timeout.",
    bars(ROWS1, 11000, L1, 2), bars(ROWS1, 11000, L1, 2, wide=False),
    "Three runs in the lab box on the test Mac gave the same four times.")

TRY1 = bash("in the lab box", "java /labs/net/src/demo/java/sfz/net/l12/demo/Timeouts.java", f"{DEMO}/Timeouts.java")

E1 = """From one run (the other two were the same):

```text
1. connect to a silent address           1.0 s  HttpConnectTimeoutException: HTTP connect timed out
2. a server that takes 3 s to answer     1.0 s  HttpTimeoutException: request timed out
3. a body that trickles in              10.2 s  200, 20 bytes of body
4. the same, with a 2 s deadline         2.0 s  TimeoutException: null
```

Each kind of wait gives its own exception. Call 3 is the dangerous one: it succeeded, ten times later than any limit that you set. `null` is the message of the `TimeoutException` that `orTimeout` throws."""

# ------------------------------------------------------------------ part 3 (the video "lb-retries" sits here)
S2 = """Retry only a request that is safe to send again, wait a random time first, and retry at one layer. Without the random wait, 600 of 1,000 simulated clients got no answer.

Say `POST /authorize` times out after the request went out. The app does not know if the bank approved it. RFC 9110 calls a method idempotent when two identical requests have the same effect as one. It names PUT, DELETE, GET, HEAD, OPTIONS and TRACE, not POST. An idempotency key, a unique id for each payment, makes a POST safe.

Sort the failures by what they tell you:

1. Connection refused, or a connect timeout: the request never left, so retry.
2. A reset or a read timeout: the request can be at the bank already, so retry only an idempotent request.
3. An answer such as 400 or 500: the same request gets the same answer, so do not retry.

`Jitter.java` simulates 1,000 clients while the bank is down for 250 ms. After that, the bank answers 100 requests in each 10 ms. Each client waits 100, 200, 400 and 800 ms, at most 1 second, for 6 attempts.

With no jitter, each client computes the same waits. Each round lands in one 10 ms slot, and only 400 clients got an answer, with 5,400 requests. With full jitter, each client waits a random time below its ceiling. All 1,000 got an answer by 1,128 ms, with 4,194 requests.

Retries also multiply: three layers that each try 3 times make 27 requests at the bottom. The Google SRE book says to retry only in the layer just above the failure. Its retry budget allows retries only while they stay below 10% of the requests.

Next action: run the box, and guess how many clients get an answer with each policy."""

ROWS2 = [("no jitter", 1000, "1,000", "peach"), ("full jitter", 155, "155", "mint"), ("what the bank answers", 100, "100", "stone")]
L2 = ("Bar chart of the retries that arrive in the busiest 10 ms: 1,000 with no jitter and 155 with full jitter. A "
      "third bar shows the 100 requests that the bank answers in 10 ms.")
FIG2 = figure(
    "Without jitter, 1,000 retries hit one 10 ms slot where 100 fit",
    "Retries in the busiest 10 ms of the `Jitter.java` simulation, against what the bank answers in 10 ms.",
    bars(ROWS2, 1100, L2, 0), bars(ROWS2, 1100, L2, 0, wide=False),
    "A simulation with a fixed random seed, run in the lab box on the test Mac. Two runs gave the same output byte for byte.")

TRY2 = bash("in the lab box", "java /labs/net/src/demo/java/sfz/net/l12/demo/Jitter.java", f"{DEMO}/Jitter.java")

E2 = """The output is the same in each run, because the simulation uses a fixed random seed:

```text
no jitter: wait min(1 s, 100 ms x 2^n)
     ms  arrived  answered
      0     1000         0
    100     1000         0
    300     1000       100
    700      900       100
   1500      800       100
  answered 400 of 1000 clients, the last at 2500 ms; 5400 requests in all; busiest 10 ms: 1000 retries

full jitter: wait random(0, min(1 s, 100 ms x 2^n))
     ms  arrived  answered
      0     2269         0
    100      635         0
    200      488       198
    300      266       266
    400      260       260
    500      138       138
  ...
   1100        2         2
  answered 1000 of 1000 clients, the last at 1128 ms; 4194 requests in all; busiest 10 ms: 155 retries
```

With no jitter, each round fails together and comes back together. With full jitter, the retries spread out, and each client got an answer with fewer requests in all."""

# ------------------------------------------------------------------ part 4
S3 = """The first payment after a quiet time fails when the balancer forgets an idle connection before the pool of the app does. The fix: set the idle timeout of each client below the one of the next hop.

A pool keeps connections open between requests, so only the first request pays the handshakes. Do not mix up three kinds of keepalive:

1. HTTP keep-alive is the reuse of one connection for many requests.
2. TCP keepalive sends empty probes. In the lab box, the first probe goes after 7,200 seconds of silence.
3. A protocol ping, such as the PING frame of HTTP/2, works inside the protocol.

Each hop forgets idle connections by its own clock. The JDK HttpClient keeps them 30 s by default. AWS documents 350 seconds for its network load balancer, and then "the client receives a TCP RST packet".

In the box below, `Lb.java` forgets a connection after 5 seconds of silence. `Caller.java` plays the app, and calls at 0 s, 2 s and 9 s. In three runs:

1. As a POST with the default 30-second pool, the call at 9 s failed with `Connection reset`.
2. As a GET, the JDK sent the call again on a new connection after the reset, and it returned 200.
3. As a POST with a 4-second pool, the pool closed the connection first, and the call returned 200.

The bank never saw the failed POST. The failure comes only after a quiet time, never under load.

So keep the pool idle timeout below the balancer, and the balancer below the backend. Add a maximum lifetime, so that the pool also follows changes in DNS.

Next action: run the box, and predict the third call of each run."""

SEQ3 = [("call", 0, 1, "t=2.0 s: POST"), ("call", 1, 2, "POST"), ("reply", 2, 1, "200"), ("reply", 1, 0, "200"),
        ("note", 1, ("t=7 s: idle for 5 s, forgets it", "t=7 s: forgets it"), "stone"),
        ("call", 0, 1, ("t=9.0 s: POST on the same connection", "t=9 s: POST")),
        ("reply*", 1, 0, ("RST: Connection reset", "RST")),
        ("note", 2, ("never sees the POST", "never sees it"), "stone")]
P3 = [(("app, pool 30 s", "app"), "sky"), (("balancer, 5 s", "LB"), "lilac"), ("ledger-a", "mint")]
L3 = ("Sequence of three parties. At 2 s the app sends a POST through the balancer to ledger-a, and gets 200. At 7 s "
      "the balancer forgets the idle connection. At 9 s the app sends a POST on the same connection, and the balancer "
      "answers with a reset. ledger-a never sees that POST.")
FIG3 = figure(
    "The balancer forgot the idle connection first, so the next POST met a reset",
    "Run 1 of the box below, with the default pool of the JDK HttpClient.",
    sequence(L3, P3, SEQ3), sequence(L3, P3, SEQ3, wide=False),
    "From three runs in the lab box on the test Mac. Each run gave the same three results.")

TRY3 = bash("in the lab box", """
D=/labs/net/src/demo/java/sfz/net/l12/demo
java $D/Backend.java 8081 ledger-a > /tmp/b.log &
java $D/Lb.java l4 8080 127.0.0.1:8081 5 > /tmp/lb.log &
until grep -q listening /tmp/b.log 2>/dev/null && grep -q L4 /tmp/lb.log 2>/dev/null; do sleep 0.2; done
tcpdump -i lo -nn --immediate-mode -w /tmp/rst.pcap 'tcp port 8080 and tcp[tcpflags] & tcp-rst != 0' 2>/dev/null &
sleep 1
java $D/Caller.java http://127.0.0.1:8080/authorize POST 0,2,9
java $D/Caller.java http://127.0.0.1:8080/payments/42 GET 0,2,9
java -Djdk.httpclient.keepalive.timeout=4 $D/Caller.java http://127.0.0.1:8080/authorize POST 0,2,9
kill %3; wait %3 2>/dev/null
grep -E 'forgotten|reset' /tmp/lb.log
tcpdump -r /tmp/rst.pcap -nn 2>/dev/null
""", f"{DEMO}/Caller.java")

E3 = """From run 1 of three (the end of each backend line, and the tcpdump options, are cut):

```text
pool idle timeout: 30 (the default) s
03:27:57  t= 0.0 s  POST  200  ledger-a POST /authorize from 127.0.0.1:60986
03:27:59  t= 2.0 s  POST  200  ledger-a POST /authorize from 127.0.0.1:60986
03:28:06  t= 9.0 s  POST  failed: IOException: HTTP/1.1 header parser received no bytes (SocketException: Connection reset)
pool idle timeout: 30 (the default) s
03:28:07  t= 0.0 s  GET  200  ledger-a GET /payments/42 from 127.0.0.1:56742
03:28:09  t= 2.0 s  GET  200  ledger-a GET /payments/42 from 127.0.0.1:56742
03:28:16  t= 9.0 s  GET  200  ledger-a GET /payments/42 from 127.0.0.1:36698
pool idle timeout: 4 s
03:28:16  t= 0.0 s  POST  200  ledger-a POST /authorize from 127.0.0.1:36708
03:28:18  t= 2.0 s  POST  200  ledger-a POST /authorize from 127.0.0.1:36708
03:28:25  t= 9.0 s  POST  200  ledger-a POST /authorize from 127.0.0.1:55126
03:28:04  lb: connection 1: idle for 5 s, forgotten (backend side closed, client not told)
03:28:06  lb: connection 1: data after the idle timeout, sending a reset
03:28:14  lb: connection 2: idle for 5 s, forgotten (backend side closed, client not told)
03:28:16  lb: connection 2: data after the idle timeout, sending a reset
03:28:06.601527 IP 127.0.0.1.8080 > 127.0.0.1.33006: Flags [R.], seq 200318140, ack 2967864100, win 512, length 0
03:28:16.287086 IP 127.0.0.1.8080 > 127.0.0.1.37454: Flags [R.], seq 957286504, ack 381628697, win 512, length 0
```

The first two calls of each run share a connection: the backend logs the same port. The GET met the second reset, and the backend logged it from a new port, 36698. With a 4-second pool, no reset came at all. Your times and ports can be different."""

L = {
 "id": "net-12",
 "format": 2,
 "title": "Production networking: load balancers, timeouts, retries and pools",
 "minutes": 55,
 "goal": "By the end, you can say what a load balancer changes for the backend, and give each wait of a call its own limit. You can also say which failures to retry, and why the first call after a quiet time fails.",
 "before": [
  {"id": "net-07", "idea": "A refused connect fails at once, and a connect to a port that drops packets waits about two minutes."},
  {"id": "net-11", "idea": "One HTTP/1.1 connection carries many requests, one after the other, so a client can keep it in a pool."}
 ],
 "warmup": {
  "q": "The pool of the payments app keeps idle connections for 10 minutes. The load balancer in front of the bank forgets idle connections after 350 seconds, and tells nobody. After a quiet 6 minutes, what happens to the next POST?",
  "options": ["It works, because the pool checks each connection first", "It fails with a reset, and no bank machine sees it",
              "It waits until the connect timeout ends", "The balancer answers with an HTTP error"],
  "answer": 1,
  "why": "The pool still lists the connection as idle and good. The balancer has no record of it, so it answers with a TCP reset. AWS documents this for its network load balancer. In the lab, the same thing occurred with a 5-second balancer."
 },
 "sections": [
  {"h": "One address, many servers: a load balancer turns one request into two connections", "body": S0, "figure": FIG0,
   "refs": [{"title": "AWS: HTTP headers and Application Load Balancers", "url": AWS_XFF, "kind": "docs"},
            {"title": "RFC 7239: Forwarded HTTP Extension", "url": RFC + "rfc7239.html", "kind": "docs"}],
   "try": {"title": "Send requests through an L4 and an L7 balancer", "minutes": 5,
    "steps": ["From the `labs` folder, start the lab network: the first line of the box.",
              "Run the lines up to the two `until` lines. They start two backends and two balancers.",
              "Run the rest. Guess the address that each backend logs, and the header."],
    "code": TRY0, "expect": E0}},
  {"h": "How long to wait: one timeout is not enough", "body": S1, "figure": FIG1,
   "refs": [{"title": "JDK 25: HttpClient.Builder.connectTimeout", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpClient.Builder.html", "kind": "docs"},
            {"title": "JDK 25: HttpRequest.Builder.timeout", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html", "kind": "docs"}],
   "try": {"title": "Time four calls with two timeouts", "minutes": 3,
    "steps": [f"From the `labs` folder, open the lab box: `{BOX}`.",
              "Write your guess for each of the four calls.",
              "Run the box. It takes about 15 seconds."],
    "code": TRY1, "expect": E1}},
  {"h": "Trying again: retries help only when they are safe and spread out", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 9110: HTTP Semantics, section 9.2.2", "url": RFC + "rfc9110.html#name-idempotent-methods", "kind": "docs"},
            {"title": "Google SRE book: Handling Overload", "url": SRE, "kind": "docs"}],
   "try": {"title": "Simulate 1,000 clients that retry", "minutes": 3,
    "steps": ["In the lab box, read the top of `Jitter.java`: the bank, the clients and the two policies.",
              "Guess how many clients get an answer with each policy.",
              "Run the box, and compare the busiest 10 ms of each policy."],
    "code": TRY2, "expect": E2}},
  {"h": "Why the first payment of the morning fails: idle connections and their timers", "body": S3, "figure": FIG3,
   "refs": [{"title": "AWS: Network Load Balancers, connection idle timeout", "url": AWS_NLB, "kind": "docs"},
            {"title": "JDK 25: java.net.http module properties", "url": JDK_HTTP, "kind": "docs"}],
   "try": {"title": "Let a balancer forget an idle connection", "minutes": 4,
    "steps": ["In the lab box, run the first six lines. They start a backend, a balancer that forgets after 5 s, and tcpdump.",
              "Guess the result of the third call of each `Caller.java` run.",
              "Run the rest. It takes about 40 seconds."],
    "code": TRY3, "expect": E3}}
 ],
 "analogy": "Think of the coffee counter of the lesson \"Faults, failures and the people who run systems\". A customer who waits too long orders again, and the first slip stays on the rail. Now picture 1,000 customers whose orders failed at the same moment. If each one orders again after exactly 100 ms, all 1,000 slips land on the rail together, and the barista fails again. If each one waits a random time, the slips arrive a few at a time.\n\nThe customer is the client, a new order is a retry, and the random wait is jitter. The picture breaks in one place. A customer sees the first coffee arrive, but a client that timed out does not learn if its request was done.",
 "in_your_world": "You meet this in each service that calls another over HTTP. Find the idle timeout of your HTTP client pool, and compare it with the idle timeout of each balancer and proxy on the path. Find the timeouts of each call, and check that one deadline covers the whole call. Then find each place that retries, and keep only one.",
 "mistake": "The usual mistake is to retry each failed call at each layer, after a fixed wait. A POST that timed out can then charge a card two times, and the fixed waits keep the retries in step. In the lab, 1,000 clients with no jitter sent 5,400 requests, and 600 got no answer. The fix: retry only a safe request, with full jitter, in one layer, under a budget.",
 "compare": {
  "title": "The same three calls, with two pool idle timeouts",
  "a": {"label": "Pool keeps idle connections 30 s", "lang": "text", "title": "the balancer forgets after 5 s",
        "src": "t= 0.0 s  POST  200  from 127.0.0.1:60986\nt= 2.0 s  POST  200  from 127.0.0.1:60986   (same connection)\nt= 9.0 s  POST  failed: IOException: HTTP/1.1 header parser\n          received no bytes (Connection reset)\n\nlb: connection 1: idle for 5 s, forgotten\nlb: connection 1: data after the idle timeout, sending a reset\n"},
  "b": {"label": "Pool keeps idle connections 4 s", "lang": "text", "title": "the same balancer",
        "src": "t= 0.0 s  POST  200  from 127.0.0.1:36708\nt= 2.0 s  POST  200  from 127.0.0.1:36708   (same connection)\nt= 9.0 s  POST  200  from 127.0.0.1:55126   (a new connection)\n\nthe pool closed the idle connection at 6 s,\nbefore the balancer forgot it at 7 s\n"},
  "note": "Both come from run 1 of the box of the last part. The only change is `-Djdk.httpclient.keepalive.timeout=4`. When the client closes an idle connection first, the cost is one new handshake. When the balancer forgets it first, the next request on it fails."
 },
 "worked": {
  "title": "Read the timeline of the reset",
  "steps": [
   {"say": "Find the last good call on the connection. The backend logs the same port for the first two calls, so they share one connection.", "lang": "text",
    "code": "03:27:57  t= 0.0 s  POST  200  from 127.0.0.1:60986\n03:27:59  t= 2.0 s  POST  200  from 127.0.0.1:60986\n\nthe connection is idle from 03:27:59"},
   {"say": "Find the moment when the balancer forgot it: 5 seconds of silence after the last call.", "lang": "text",
    "code": "03:28:04  lb: connection 1: idle for 5 s, forgotten (backend side closed, client not told)\n\n03:27:59 + 5 s = 03:28:04, which is t = 7 s for the app"},
   {"say": "Read the next call. It goes out on the forgotten connection, 2 seconds later, and the balancer answers with a reset.", "lang": "text",
    "code": "03:28:06  lb: connection 1: data after the idle timeout, sending a reset\n03:28:06  t= 9.0 s  POST  failed: ... (SocketException: Connection reset)\n\nthe pool kept it for 30 s; the balancer for 5 s"}
  ]
 },
 "lab": {
  "title": "A retry policy and a connection pool against a load balancer that forgets",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l12/RetryPolicy.kt", f"{lab}/main/kotlin/sfz/net/l12/ConnectionPool.kt",
            f"{lab}/main/kotlin/sfz/net/l12/Caller.kt", f"{lab}/main/kotlin/sfz/net/l12/Http.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l12.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 17 failed. `Http.kt` and `Caller.kt` are complete.",
   "In `RetryPolicy.kt`, write `RetryBudget`, then `isIdempotent`, `mayRetry`, `backoffMs` and `decide`.",
   "In `ConnectionPool.kt`, write `acquire` and `release`.",
   "Read `IdleMismatchTest`: a pool that keeps idle connections 600 s meets a balancer that forgets at 350 s.",
   "Run the tests until all 17 pass."
  ],
  "hints": [
   "`baseMs shl (retry - 1)` doubles the ceiling. Cap the shift at 30, take `min(capMs, ...)`, and multiply by `random()`.",
   "In `decide`, check the attempts, then `mayRetry`, and only then `budget.tryRetry()`. A refused retry must not use a token.",
   "Ten additions of 0.1 make 0.9999999999999999, so compare the tokens with `1.0 - 1e-9`.",
   "In the pool, throw out idle connections past the idle timeout or the maximum lifetime, then reuse the newest idle one.",
   "A connection counts toward the maximum size when it is in use and when it is idle."
  ],
  "done_when": "All 17 tests in `RetryPolicyTest`, `ConnectionPoolTest` and `IdleMismatchTest` pass."
 },
 "drill": {
  "title": "Sort five failures by hand",
  "minutes": 5,
  "prompt": "Close the lesson, and say for each failure if the app may retry it: (1) `POST /authorize` with no key gets connection refused. (2) The same POST gets a reset after it was sent. (3) `GET /payments/42` gets a read timeout. (4) `PUT /cards/7` gets 400. (5) The same POST with an idempotency key gets a read timeout. Then compare with the answer.",
  "answer": {"lang": "text", "src": "1. yes: the request never left\n2. no: it can be at the bank, and POST is not idempotent\n3. yes: GET is idempotent; wait a random time first\n4. no: the same request gets the same 400\n5. yes: the key makes the POST safe to send again\n"}
 },
 "recap": [
  "A load balancer gives many servers one address, and the backend sees the balancer, so only an L7 balancer can add `X-Forwarded-For`.",
  "Each wait of a call gets its own limit, and only a deadline on the whole call stopped a body that trickled in.",
  "Retry only a request that is safe to send again, with full jitter, in one layer, under a budget.",
  "When the balancer forgets an idle connection before the pool does, the next request meets a reset."
 ],
 "quiz": [
  {"q": "The logs of the bank show each request from 10.0.3.17, the address of its L7 load balancer. Where is the address of the customer?",
   "options": ["Nowhere, because the balancer removes it", "In the `X-Forwarded-For` header, in the entry that the balancer added at the right",
               "In the source port of each request", "In the first entry of `X-Forwarded-For`, which the client wrote"],
   "answer": 1,
   "why": "Each request rides two connections, so the backend sees the balancer. An L7 balancer appends the address of its client to `X-Forwarded-For`. A client can write its own entries first, so trust the entries that your own proxies added, counted from the right."},
  {"q": "An app keeps 4 long-lived HTTP/1.1 connections to a bank behind an L4 load balancer with 8 backends. How is its traffic spread?",
   "options": ["Over all 8 backends, one request at a time", "Over at most 4 backends, one for each connection",
               "Over 1 backend", "Over 8 backends, because the balancer reads each request"],
   "answer": 1,
   "why": "An L4 balancer picks a backend when a connection opens, then copies bytes. It spreads connections, not requests. An L7 balancer reads each request, so it can spread requests."},
  {"q": "A server sends its headers at once, then one byte of body each 500 ms. The JDK `HttpRequest` has a 1-second timeout. What stops the call?",
   "options": ["The request timeout, after 1 second", "The connect timeout", "Only a deadline on the whole call, such as `orTimeout`",
               "TCP keepalive"],
   "answer": 2,
   "why": "The request timeout of the JDK client stops at the headers. In the lab, a 20-byte body that trickled in took 10.2 seconds with both 1-second timeouts. `orTimeout(2, SECONDS)` stopped the same call at 2.0 seconds."},
  {"q": "`POST /authorize` with no idempotency key gets a read timeout after the request went out. What does the app do?",
   "options": ["It retries at once", "It retries with full jitter", "It does not retry, and it finds out the result first",
               "It retries at each layer, so one of them succeeds"],
   "answer": 2,
   "why": "The request can be at the bank already, and POST is not idempotent, so a retry can charge the card two times. The app asks the bank for the state of the payment, or uses an idempotency key next time."},
  {"q": "A call fails within 1 ms with `ConnectException: Connection refused`. May the app retry it, also when it is a POST?",
   "options": ["Yes, because the request never left", "No, because POST is not idempotent",
               "Only after the connect timeout ends", "Only if the server sends a 503"],
   "answer": 0,
   "why": "A refused connect means that no program listened at the address, so the request was never sent. A retry cannot do the work two times. Wait a random time first, in case the server is in a restart.",
   "from": "net-07"}
 ],
 "terms": [
  {"term": "Load balancer", "plain": "One address that passes each connection or request on to a healthy backend."},
  {"term": "X-Forwarded-For", "plain": "A header to which each proxy adds the address of its client."},
  {"term": "Deadline", "plain": "A limit on the whole call, from the start to the last byte."},
  {"term": "Idempotent", "plain": "Two identical requests have the same effect as one."},
  {"term": "Full jitter", "plain": "A retry waits a random time between zero and its current ceiling."},
  {"term": "Idle timeout", "plain": "The time after which a hop forgets or closes a connection with no traffic."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The first payment of the morning fails now and then, but never in our load tests. It is random.\" Explain what the lab showed, and what you change.",
  "answer": "It is not random. Our pool keeps idle connections longer than the load balancer does. After a quiet time, the balancer forgot the connection, and the first request on it got a reset before any backend saw it. A load test keeps each connection busy, so it never shows this. In the lab, a POST failed this way, a GET was sent again by the JDK, and a pool with a shorter idle timeout had no failure. So I set the pool idle timeout below the balancer, add a maximum lifetime, and retry only safe requests."
 },
 "deeper": {
  "minutes": 10,
  "body": "Health checks and draining. A balancer sends a small request to each backend at fixed times, and stops sending work after some failures in a row. Before a backend goes away, the balancer drains it: no new requests, and the open ones finish.\n\nThe PROXY protocol. An L4 proxy cannot add a header, so it can put a short PROXY protocol header in front of the bytes. It carries the address of the client.\n\nThe lesson \"HTTP/1.1, HTTP/2 and HTTP/3 over QUIC\" showed that one HTTP/2 connection carries many requests. Through an L4 balancer, such a connection lands on one backend for its full life."
 },
 "sources": [
  {"title": "RFC 9110: HTTP Semantics", "url": RFC + "rfc9110.html"},
  {"title": "AWS: Network Load Balancers", "url": AWS_NLB},
  {"title": "JDK 25: java.net.http module", "url": JDK_HTTP},
  {"title": "Google SRE book: Handling Overload", "url": SRE},
  {"title": "AWS: HTTP headers and Application Load Balancers", "url": AWS_XFF}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/net12_stage.py)
from net12_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-12.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
