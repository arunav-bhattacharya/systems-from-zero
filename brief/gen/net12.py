"""Lesson net-12, the page of the film "Load balancers and time limits" (brief/FILM.md). Run: python3 brief/gen/net12.py

The running example is the one of the film: an app, a load balancer and two ticket servers in Docker (labs/env/net/morning.sh).
Each output is from a run on Linux, 31 December 2026 (brief/runs/net-12), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import net12_figs as F
from net12_parts import ANALOGY, sections
from net12_stage import STAGE

lab = "labs/net/src"
RFC = "https://www.rfc-editor.org/rfc/"
AWS_NLB = "https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html"
AWS_XFF = "https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html"
JDK_HTTP = "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/module-summary.html"
SRE = "https://sre.google/sre-book/handling-overload/"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


TRIES = {
 "start": {"title": "One address, two names", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on.", "Run the box. All four requests go to the same address.", "Look at the first word of each answer."],
  "code": sh("terminal", """
bash env/net/morning.sh up
bash env/net/morning.sh balancer l4
app() { docker compose -f env/net.yml exec -T client "$@" < /dev/null; }
U=http://10.10.1.2:8080/ticket

for i in 1 2 3 4; do app curl -s $U; done
"""),
  "expect": "```text\nticket-a GET /ticket from 10.10.2.2:47282, X-Forwarded-For: (none)\nticket-b GET /ticket from 10.10.2.2:35906, X-Forwarded-For: (none)\nticket-a GET /ticket from 10.10.2.2:47290, X-Forwarded-For: (none)\nticket-b GET /ticket from 10.10.2.2:35922, X-Forwarded-For: (none)\n```\n\nEach answer says which server worked, and who called it. The last number of each address is a port, so yours is different. On Linux with Docker, the three computers can need one more setting: `sudo sysctl -w net.bridge.bridge-nf-call-iptables=0`."},
 "health": {"title": "Stop one server", "minutes": 4,
  "steps": ["In the same terminal, stop ticket-b and send four requests at once.", "Wait ten seconds, and send four more.", "Start ticket-b again, and read the log of the balancer."],
  "code": sh("terminal", """
bash env/net/morning.sh stop-b
for i in 1 2 3 4; do app curl -sS $U; done
sleep 10
for i in 1 2 3 4; do app curl -sS $U; done
bash env/net/morning.sh start-b
sleep 6; docker compose -f env/net.yml exec -T router grep health /tmp/lb.log < /dev/null
"""),
  "expect": "At first, each second request fails:\n\n```text\nticket-a GET /ticket from 10.10.2.2:33754, X-Forwarded-For: (none)\ncurl: (52) Empty reply from server\n```\n\nAfter ten seconds, all four answers come from ticket-a, and the log says why:\n\n```text\n02:57:22  lb: health check 10.10.2.20:8082: no answer, 1 of 2\n02:57:27  lb: health check 10.10.2.20:8082: no answer, 2 of 2, out of the list\n02:57:32  lb: health check 10.10.2.20:8082: answer 200, in the list again\n```"},
 "kinds": {"title": "Four requests through L4 and L7", "minutes": 4,
  "steps": ["`Caller.java` keeps one connection open and sends four requests. Guess the servers behind L4.", "Start an L7 balancer in place of the L4 one, and run the same program.", "Send a request with a false address in the header."],
  "code": sh("terminal", """
D=/labs/net/src/demo/java/sfz/net/l12/demo
app java $D/Caller.java $U GET 0,0.5,1,1.5
bash env/net/morning.sh balancer l7
app java $D/Caller.java $U GET 0,0.5,1,1.5
app curl -s -H 'X-Forwarded-For: 203.0.113.7' $U
"""),
  "expect": "Behind L4, four times `ticket-a` and the same port. Behind L7:\n\n```text\nt= 0.0 s  GET  200  ticket-a GET /ticket from 10.10.2.2:33734, X-Forwarded-For: 10.10.1.10\nt= 0.5 s  GET  200  ticket-b GET /ticket from 10.10.2.2:58068, X-Forwarded-For: 10.10.1.10\nt= 1.0 s  GET  200  ticket-a GET /ticket from 10.10.2.2:33734, X-Forwarded-For: 10.10.1.10\nt= 1.5 s  GET  200  ticket-b GET /ticket from 10.10.2.2:58068, X-Forwarded-For: 10.10.1.10\n```\n\nA time stands in front of each line. The ports 33734 and 58068 come back: the L7 balancer has open connections of its own. The false address comes first in the last answer, and the true one after it."},
 "night": {"title": "A night of seven seconds", "minutes": 4,
  "steps": ["Start a balancer that forgets a connection after 5 quiet seconds.", "Send three tickets with `POST`, at 0, 2 and 9 seconds. Guess the third line.", "Read the log of the balancer. Then run the same with `GET`."],
  "code": sh("terminal", """
bash env/net/morning.sh balancer l4 5
app java $D/Caller.java $U POST 0,2,9
docker compose -f env/net.yml exec -T router cat /tmp/lb.log < /dev/null
app java $D/Caller.java $U GET 0,2,9
"""),
  "expect": "```text\n02:57:39  t= 0.0 s  POST  200  ticket-a POST /ticket from 10.10.2.2:54240, ...\n02:57:41  t= 2.0 s  POST  200  ticket-a POST /ticket from 10.10.2.2:54240, ...\n02:57:48  t= 9.0 s  POST  failed: IOException: HTTP/1.1 header parser received no bytes (SocketException: Connection reset)\n\n02:57:46  lb: connection 1: idle for 5 s, forgotten (backend side closed, client not told)\n02:57:48  lb: connection 1: data after the idle timeout, sending a reset\n```\n\nWith `GET`, all three lines say 200. But the third one has a new port: the Java client got the reset and sent the request again."},
 "pool": {"title": "The pool closes first", "minutes": 3,
  "steps": ["The property `jdk.httpclient.keepalive.timeout` is the clock of the pool in the Java client. It is 30 seconds by default.", "Set it to 4 seconds, and send the same three tickets."],
  "code": sh("terminal", """
app java -Djdk.httpclient.keepalive.timeout=4 $D/Caller.java $U POST 0,2,9
docker compose -f env/net.yml exec -T router tail -2 /tmp/lb.log < /dev/null
"""),
  "expect": "```text\npool idle timeout: 4 s\nt= 0.0 s  POST  200  ticket-a POST /ticket from 10.10.2.2:55934, ...\nt= 2.0 s  POST  200  ticket-a POST /ticket from 10.10.2.2:55934, ...\nt= 9.0 s  POST  200  ticket-b POST /ticket from 10.10.2.2:39058, ...\n```\n\nThe third ticket has a new port, so it used a new connection. The log of the balancer shows this new connection, and no reset. It can also show `forgotten`, because the Java pool sometimes closes the old connection late. The names of the servers can be the other way round."},
 "limits": {"title": "Four calls, two limits", "minutes": 3,
  "steps": ["Each call has a limit of 1 second for the connection and 1 second for the answer. Guess the four times.", "Run the program. It takes about 15 seconds. `10.10.1.99` is an address with no computer."],
  "code": sh("terminal", """
app java $D/Timeouts.java 10.10.1.99
"""),
  "expect": "```text\n1. connect to a silent address           1.0 s  HttpConnectTimeoutException: HTTP connect timed out\n2. a server that takes 3 s to answer     1.0 s  HttpTimeoutException: request timed out\n3. a body that trickles in              10.0 s  200, 20 bytes of body\n4. the same, with a 2 s deadline         2.0 s  TimeoutException: null\n```\n\nLine 3 is the dangerous one. It is a success, and it is ten times later than each limit."},
 "jitter": {"title": "1,000 clients try again", "minutes": 4,
  "steps": ["The server is down for 250 ms. After that, it gives 100 answers in each 10 ms. Each client has 6 tries.", "Guess how many of the 1,000 clients get an answer with equal pauses, and how many with random pauses.", "Run the program, and stop the copy with the last line."],
  "code": sh("terminal", """
app java $D/Jitter.java
bash env/net/morning.sh down
"""),
  "expect": "The output is the same in each run, because the program starts from a fixed number. The important lines:\n\n```text\nno jitter: wait min(1 s, 100 ms x 2^n)\n  answered 400 of 1000 clients, the last at 2500 ms; 5400 requests in all; busiest 10 ms: 1000 retries\n\nfull jitter: wait random(0, min(1 s, 100 ms x 2^n))\n  answered 1000 of 1000 clients, the last at 1128 ms; 4194 requests in all; busiest 10 ms: 155 retries\n```\n\nWith equal pauses, all clients come back in the same moment, again and again. With random pauses, they spread out: at most 155 come in the same 10 ms."},
}
REFS = {
 "lb": [{"title": "AWS: Network Load Balancers", "url": AWS_NLB, "kind": "docs"}],
 "xff": [{"title": "AWS: HTTP headers and Application Load Balancers", "url": AWS_XFF, "kind": "docs"}],
 "nlb": [{"title": "AWS: Network Load Balancers, connection idle timeout", "url": AWS_NLB, "kind": "docs"}],
 "idem": [{"title": "RFC 9110: HTTP Semantics, section 9.2.2", "url": RFC + "rfc9110.html#name-idempotent-methods", "kind": "docs"},
          {"title": "JDK 25: java.net.http module properties", "url": JDK_HTTP, "kind": "docs"}],
 "limits": [{"title": "JDK 25: HttpRequest.Builder.timeout", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.net.http/java/net/http/HttpRequest.Builder.html", "kind": "docs"}],
 "sre": [{"title": "Google SRE book: Handling Overload", "url": SRE, "kind": "docs"}],
}
FIGS = {"hops": F.HOPS, "reset": F.RESET, "limits": F.LIMITS, "jitter": F.JITTER}

L = {
 "id": "net-12",
 "format": 2,
 "title": "Production networking: load balancers, timeouts, retries and pools",
 "film": "net-12",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "Each morning, the first ticket of the day fails, and the second try works. In the night, a computer on the way forgets the quiet connection, and it tells nobody.",
 "goal": "By the end, you can put a load balancer before two servers, and say what each side sees. You can also give each wait of a call its own limit, and put the clocks of a quiet connection in the right order.",
 "before": [
  {"id": "net-07", "idea": "A connection pool keeps open connections, so that the next request does not pay for the hello."},
  {"id": "found-03", "idea": "A timeout ends a wait, and a retry after a random pause is a second try that does not come together with all others."}
 ],
 "warmup": {
  "q": "The pool of an app keeps quiet connections for 10 minutes. The load balancer forgets them after 350 seconds, and it tells nobody. After 6 quiet minutes, what happens to the next `POST`?",
  "options": ["It works, because the pool checks each connection first", "It fails with a reset, and no server sees it",
              "It waits until the limit for a new connection", "The balancer answers with an HTTP error"],
  "answer": 1,
  "why": "For the pool, the connection is still good. The balancer does not know it any more, so it answers with a reset. Our box shows the same with 5 seconds."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet these clocks in each service that calls another one over HTTP, and also between a service and its database. Find the idle time of your pool, and the one of each balancer on the way. In Spring or Quarkus, the HTTP client has a limit for the connection and one for the answer. Look if one limit covers the full call too. Then count the places that try again, and keep only one.",
 "mistake": "The usual mistake is to answer the morning error with more tries. Each program in the row then tries three times, and a purchase without a number is sold two times. The error also stays in the system, only less visible. Close quiet connections in the pool first. After that, one second try, in one place, and only for requests that are safe.",
 "compare": {
  "title": "The same three tickets with two clocks in the pool",
  "a": {"label": "Pool 30 s, balancer 5 s", "lang": "text", "title": "the balancer is first",
        "src": "t= 0.0 s  POST  200  from port 54240\nt= 2.0 s  POST  200  from port 54240\nt= 9.0 s  POST  failed: Connection reset\n\nlb: connection 1: idle for 5 s, forgotten\nlb: connection 1: data after the idle timeout,\n    sending a reset\n"},
  "b": {"label": "Pool 4 s, balancer 5 s", "lang": "text", "title": "the pool is first",
        "src": "t= 0.0 s  POST  200  from port 55934\nt= 2.0 s  POST  200  from port 55934\nt= 9.0 s  POST  200  from port 39058\n\nafter 4 quiet seconds,\nthe pool does not use the connection again\n"},
  "note": "Both are from the boxes of this page, and the lines are cut. The only change is `-Djdk.httpclient.keepalive.timeout=4`. When the pool is first, the cost is one new hello. When the balancer is first, the next request fails."
 },
 "worked": {
  "title": "Read the log of the reset",
  "steps": [
   {"say": "Find the last good ticket on the connection. The server shows the same port for the first two tickets, so they used one connection.", "lang": "text",
    "code": "02:57:39  t= 0.0 s  POST  200  from 10.10.2.2:54240\n02:57:41  t= 2.0 s  POST  200  from 10.10.2.2:54240\n\nquiet from 02:57:41"},
   {"say": "Find the moment when the balancer forgot the connection: 5 quiet seconds after the last ticket.", "lang": "text",
    "code": "02:57:46  lb: connection 1: idle for 5 s, forgotten (backend side closed, client not told)\n\n02:57:41 + 5 s = 02:57:46, which is t = 7 s for the app"},
   {"say": "Read the next ticket. It goes out on the same connection two seconds later, and the answer is a reset.", "lang": "text",
    "code": "02:57:48  lb: connection 1: data after the idle timeout, sending a reset\n02:57:48  t= 9.0 s  POST  failed: ... (SocketException: Connection reset)\n\nclock of the pool: 30 s, clock of the balancer: 5 s"}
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
   "A token is the right to one second try. Each call adds 0.1 of a token, and each second try costs 1.",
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
  "prompt": "Close the lesson, and say for each failure if the app may send the request again. (1) `POST /ticket` with no number gets connection refused. (2) The same `POST` gets a reset after it was sent. (3) `GET /tickets/4711` gets no answer in time. (4) `PUT /seats/14` gets 400. (5) The same `POST` with a purchase number gets no answer in time.",
  "answer": {"lang": "text", "src": "1. yes: the request never left\n2. no: a server can have it, and POST is not idempotent\n3. yes: GET is idempotent; make a random pause first\n4. no: the same request gets the same 400\n5. yes: the number makes the POST safe to send again\n"}
 },
 "recap": [
  "A load balancer gives many servers one address. A health check takes a dead server out of its list.",
  "L4 shares connections and L7 shares requests. In our copy, the server sees the address of the balancer, and the L7 balancer adds the real one in `X-Forwarded-For`.",
  "Each wait needs its own limit, and the full call needs a deadline. Without it, a call with two limits of 1 second needed 10 seconds.",
  "The side that sends the next request closes a quiet connection first: pool, then balancer, then server.",
  "Send a request again only if it is idempotent, after a random pause, and in one place."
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
   "why": "Up to Java 25, the request timeout of the JDK client stops at the headers. In the lab, a 20-byte body that trickled in took 10.0 seconds with both 1-second timeouts. `orTimeout(2, SECONDS)` stopped the same call at 2.0 seconds."},
  {"q": "`POST /authorize` with no idempotency key gets a read timeout after the request went out. What does the app do?",
   "options": ["It retries at once", "It retries after a random pause", "It does not retry, and it finds out the result first",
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
  {"term": "Load balancer", "plain": "A computer with one address that gives each connection or request to one server of a list."},
  {"term": "Health check", "plain": "A small question that the balancer sends to each server at fixed times."},
  {"term": "L4 and L7", "plain": "A layer 4 balancer shares connections, and a layer 7 balancer reads and shares requests."},
  {"term": "X-Forwarded-For", "plain": "A header to which each proxy adds the address of its caller."},
  {"term": "Idle timeout", "plain": "The quiet time after which a side closes or forgets a connection."},
  {"term": "Deadline", "plain": "A limit for the full call, from the start to the last byte."},
  {"term": "Idempotent", "plain": "Two equal requests have the same effect as one."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The first ticket of the morning fails now and then, but never in our load tests. It is random.\" Explain what the lab showed, and what you change.",
  "answer": "It is not random. Our pool keeps quiet connections longer than the load balancer does. After a quiet time, the balancer forgot the connection. The next request on it got a reset before a server saw it. A load test keeps each connection busy, so it never shows this. In the lab, a POST failed this way. The Java client sent a GET again by itself. With a shorter clock in the pool, nothing failed. So I set the pool below the balancer, and I send only safe requests a second time."
 },
 "deeper": {
  "minutes": 8,
  "body": "Take a server out without a fault. Before a planned stop, the balancer sends no new requests to the server, and the open ones finish. The name for this is connection draining.\n\nAn L4 balancer cannot add a header. It can put a short block with the address of the caller in front of the bytes. This is the PROXY protocol, and the server must expect it.\n\nHTTP/2 uses one connection for many requests at the same time. Through an L4 balancer, all of them go to one server for the life of the connection. The lesson about HTTP/2 shows more of this.\n\nA pool can also limit the age of a connection, not only its quiet time. Then it finds new servers after a change in DNS. Many teams use some minutes for this."
 },
 "sources": [
  {"title": "RFC 9110: HTTP Semantics", "url": RFC + "rfc9110.html"},
  {"title": "AWS: Network Load Balancers", "url": AWS_NLB},
  {"title": "JDK 25: java.net.http module", "url": JDK_HTTP},
  {"title": "Google SRE book: Handling Overload", "url": SRE},
  {"title": "AWS: HTTP headers and Application Load Balancers", "url": AWS_XFF}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/net-12.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
