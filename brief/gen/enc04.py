"""Lesson enc-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/enc04.py

The running example: checkout calls the payment service to charge `pay-1` (40.00 EUR, 4000 cents), and the payment
service calls the issuer. Each number and each output in the text comes from a run on the test Mac (Apple M2 Max,
JDK 25.0.5, grpc-java 1.85.1) or from a source that the text names. See brief/retrofit/enc-04.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/flow/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew -q :flow:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/enc/l04/demo"
COST, VERSIONS, DEADLINE, BALANCING, DUPES, POLICY = (f"{D}/{n}.kt" for n in (
    "CallCostDemo", "VersionsDemo", "DeadlineDemo", "BalancingDemo", "RetryDuplicatesDemo", "RetryPolicyDemo"))
STORE_SOLUTION = f"{lab}/solution/kotlin/sfz/enc/l04/IdempotencyStore.kt"
WALDO = "https://doc.akka.io/docs/misc/smli_tr-94-29.pdf"
GRPC_DEADLINES = "https://grpc.io/docs/guides/deadlines/"
GRPC_CODES = "https://grpc.io/docs/guides/status-codes/"
GRPC_HTTP2 = "https://github.com/grpc/grpc/blob/master/doc/PROTOCOL-HTTP2.md"
STRIPE_IDEM = "https://docs.stripe.com/api/idempotent_requests"
STRIPE_VERS = "https://docs.stripe.com/api/versioning"

OUT = {
 "cost": "local function call              about 1.1 ns per call\ngRPC, in-process transport       median     9.92 us   p99    28.25 us\ngRPC, HTTP/2 over 127.0.0.1      median    69.46 us   p99   124.63 us",
 "versions": "built once, at the newest version:\n  {\"id\":\"ch_77\",\"status\":\"requires_capture\",\"amount\":{\"value\":4000,\"currency\":\"eur\"},\"risk_score\":12}\nacct_old, pinned to 2025-06-15:\n  {\"id\":\"ch_77\",\"status\":\"authorized\",\"risk_score\":12,\"amount\":4000,\"currency\":\"eur\"}\nacct_mid, pinned to 2025-11-20:\n  {\"id\":\"ch_77\",\"status\":\"requires_capture\",\"risk_score\":12,\"amount\":4000,\"currency\":\"eur\"}\nacct_new, pinned to 2026-05-01:\n  {\"id\":\"ch_77\",\"status\":\"requires_capture\",\"amount\":{\"value\":4000,\"currency\":\"eur\"},\"risk_score\":12}",
 "deadline": "   0 ms  checkout calls payments with a 300 ms deadline\n   2 ms  payments got pay-1, 298 ms left\n 124 ms  issuer   got pay-1, 176 ms left\n 305 ms  checkout gets DEADLINE_EXCEEDED\n 306 ms  payments issuer call ended: DEADLINE_EXCEEDED\n 315 ms  issuer   sees the call cancelled, stops",
 "balancing": "one channel through the L4 proxy       replica-1=300  replica-2=0  replica-3=0\nthree channels through the L4 proxy    replica-1=100  replica-2=100  replica-3=100\none channel, client-side round_robin   replica-1=100  replica-2=100  replica-3=100",
 "dupes": "client                      charges  duplicates  reported failed\nno retry                       1000           0              313\nretry no key                   1313         313                0\nretry new key each time        1313         313                0\nretry one key                  1000           0                0",
 "policy": "pay-0 -> ch_2\npay-1 -> ch_4\npay-2 -> ch_6\npay-3 -> ch_8\npay-4 -> ch_10\nrequests that arrived: 10, cards charged: 10 for 5 payments",
}

# ------------------------------------------------------------------ part 1
S0 = """Treat each call to another service as a call that can end with no answer. A local call returns or throws. A remote call can also time out, and then the caller does not know if the work occurred.

First, the cost. `CallCostDemo` times one small function, `authorize`, in three ways. On the test Mac, in three runs:

1. A direct call took about 1.1 ns.
2. A gRPC call inside the same process, with no network, took a median of 9.9 to 11.8 µs.
3. A gRPC call over HTTP/2 to 127.0.0.1 took a median of 69 to 74 µs.

So the call over the loopback cost about 60,000 times the direct call, before any real network. The times change with the load of the computer.

The running example of this lesson is a bookshop. Its program `checkout` asks the payment service to charge the card: `payments.charge("pay-1", 4000)`, in cents. In the code, it looks like any other call.

In 1994, Jim Waldo, Geoff Wyant, Ann Wollrath and Sam Kendall wrote "A Note on Distributed Computing". They named the differences between a local call and a remote one: latency, memory access, partial failure and concurrency. They wrote that the latency differs by four to five orders of magnitude.

Partial failure costs money. Checkout sends `Charge(pay-1, 4000)` and waits 300 ms. No reply comes. Three things can be true:

1. The request was lost, and nothing occurred.
2. The card was charged, and the reply was lost.
3. The payment service still works on it.

To checkout, the three look the same: a timeout. A longer wait does not decide it. A lookup ("did pay-1 go through?") is a remote call too, and it can answer "no" while the first charge still runs.

Keep this picture for the lesson: a request goes out, work occurs, a reply comes back, and each of the three can go missing.

Next action: run the box, and guess the ratio of the loopback call to the direct call before it prints."""

COSTS = [("Direct call", 0.0011, "1.1 ns", "stone"), ("gRPC in-process", 9.92, "9.9 µs", "sky"),
         ("gRPC over 127.0.0.1", 69.46, "69.5 µs", "sky")]
L0 = ("Bar chart of the time of one call to authorize, in microseconds: a direct call 1.1 nanoseconds, a gRPC call "
      "inside the process 9.9 microseconds, a gRPC call over HTTP/2 to 127.0.0.1 69.5 microseconds, the median of one run.")
FIG0 = figure(
    "A gRPC call over the loopback costs about 60,000 times a direct call",
    "The time of one call to `authorize`, in microseconds. The direct call is too short to show as a bar.",
    bars(COSTS, 75, L0, 2), bars(COSTS, 75, L0, 2, wide=False),
    "`CallCostDemo` on the test Mac, the medians of one run. Three runs gave 9.9 to 11.8 µs and 69 to 74 µs.")

# ------------------------------------------------------------------ part 2
S1 = """Write the contract of an API in a file, and change it only in ways that old clients survive. REST names things with URLs and acts on them with the few methods of HTTP.

A payments API in the REST style:

```text
POST /v1/charges                  create a charge
GET  /v1/charges/ch_77            read charge ch_77
POST /v1/charges/ch_77/refunds    refund it
```

Each line is an HTTP request: a method, a path, headers, and frequently a JSON body. The reply starts with a status code, such as `201 Created`. HTTP already says which methods are idempotent: doing one two times has the effect of doing it one time. GET, PUT and DELETE are idempotent. POST is not, as the lesson on production networking showed.

The paths, fields and codes are the contract. OpenAPI writes it in a JSON or YAML file. Tools make client code from the file, and a CI step can compare the new file with the last release and stop a breaking change.

What breaks follows from the order of deploys. The server goes first, then the clients, and a client of another company can stay old for years. So requests need backward compatibility, and replies need forward compatibility. These are the rules of the lesson on schemas that evolve. A new optional request field, or a new reply field, is safe when clients ignore names that they do not know. A removed, renamed or retyped field breaks someone.

When a break is necessary, the API needs versions. One way is `/v1/` and `/v2/` in the path. Stripe dates its versions instead. Each account has a default API version, and a `Stripe-Version` header overrides it for one request. Since the release 2024-09-30.acacia, Stripe ships a monthly version with no breaking changes, and a major release with breaking changes twice a year.

`VersionsDemo` shows one way to serve old versions from one code path. The server builds the reply in the newest shape. Then it undoes each breaking change that is newer than the pin of the caller, newest first. On the test Mac, the account pinned to 2025-06-15 got `"status":"authorized"` and a plain `"amount":4000`.

Next action: run the box, and guess which change the server undoes for the account pinned to 2025-11-20."""

STEPS1 = [(("Newest shape", "Newest shape"), ("amount object", "status requires_capture, amount object"), "sky"),
          (("Undo 2026-04-01", "Undo 2026-04-01"), ("plain amount", "amount becomes a plain 4000"), "stone"),
          (("Undo 2025-10-01", "Undo 2025-10-01"), ("old status", "status becomes authorized"), "stone"),
          (("Pin 2025-06-15", "Reply for pin 2025-06-15"), ("old shape", "the shape the client knows"), "acc")]
L1 = ("Flow of one reply: the server builds it in the newest shape, undoes the change of 2026-04-01 so the amount is a "
      "plain number, undoes the change of 2025-10-01 so the status is authorized, and sends that to the account pinned "
      "to 2025-06-15.")
FIG1 = figure(
    "The server builds each reply one time and undoes the changes that are newer than the pin",
    "One reply on its way to the account pinned to 2025-06-15, from left to right.",
    flow(L1, STEPS1), flow(L1, STEPS1, wide=False),
    "`VersionsDemo` on the test Mac. The demo is a model: Stripe documents its version header and release plan, not its code.")

# ------------------------------------------------------------------ part 3 (the video "grpc-deadlines" sits here)
S2 = """Give each gRPC call a deadline. gRPC sets none by default. grpc-java passes the time that is left to each call that the server makes.

gRPC starts from a contract, a `.proto` file:

```text
service Charges {
  rpc Charge(ChargeRequest) returns (ChargeReply);
}

message ChargeRequest {
  string payment_id = 1;
  int64 amount_cents = 2;
  string idempotency_key = 3;
}
```

A generator makes a client stub and a server base class from it. The messages are Protobuf, so they change by the rules of the lesson on schemas that evolve.

The gRPC protocol document gives the wire form. A call is an HTTP/2 POST to the path `/Service/Method`. Each message is 1 flag byte, a 4-byte length and the Protobuf bytes. The status comes last, as `grpc-status` in the trailers, also when it is `OK`.

The gRPC guide on deadlines says that gRPC does not set a deadline by default. A call with a lost reply can wait without end, and it holds a thread all that time. The client sets the deadline on the call, for example `withDeadlineAfter(300, MILLISECONDS)`.

The deadline travels as time that is left, in the header `grpc-timeout` (for example `300m`), not as a time on a clock. The guide says that this protects against clock skew. Java and Go pass the deadline on by default, and C++ needs a setting. When the time runs out, the client gets `DEADLINE_EXCEEDED`, and the server cancels its side of the call.

`DeadlineDemo` sends one deadline through three services. Checkout calls payments with 300 ms. Payments works for 120 ms and calls the issuer with no deadline of its own. The issuer needs 500 ms. On the test Mac, in three runs, the issuer got the call with 173 to 176 ms left. Checkout got `DEADLINE_EXCEEDED` at 305 to 307 ms, and the issuer saw the cancel and stopped by 309 to 315 ms.

gRPC has 17 status codes. The guide calls `UNAVAILABLE` most likely transient, so a retry with backoff can help. `DEADLINE_EXCEEDED` says only that the time ran out: the card can be charged. `INVALID_ARGUMENT` and `FAILED_PRECONDITION` come back the same on each try.

Next action: run the box, and guess how much time the issuer sees left."""

SEQ2 = lambda wide: sequence(
    "Sequence of one charge with a deadline: checkout calls payments with 300 ms. Payments works 120 ms and calls the "
    "issuer, which gets the call with about 176 ms left. At about 305 ms checkout gets DEADLINE_EXCEEDED, and the issuer "
    "sees the call cancelled and stops.",
    [("Checkout", "sky"), ("Payments", "mint"), ("Issuer", "stone")],
    [("call", 0, 1, ("Charge, deadline 300 ms", "300 ms")),
     ("note", 1, ("works 120 ms", "works 120 ms"), "stone"),
     ("call", 1, 2, ("Authorize, 176 ms left", "176 ms left")),
     ("reply*", 1, 0, ("DEADLINE_EXCEEDED, 305 ms", "DEADLINE_EXCEEDED")),
     ("note", 2, ("cancelled, stops", "stops"), "stone")], wide=wide)
FIG2 = figure(
    "The issuer gets the time that is left, and stops when checkout gives up",
    "One call down a chain of three services, from the top to the bottom, with the times of one run.",
    SEQ2(True), SEQ2(False),
    "`DeadlineDemo` on the test Mac (grpc-java 1.85.1, in-process transport). Payments set no deadline of its own.")

# ------------------------------------------------------------------ part 4
S3 = """Balance gRPC calls per call, not per connection. A gRPC channel sends each call over one HTTP/2 connection. A load balancer that picks a backend per connection then sends each call to one replica.

The payment service runs as three replicas. A load balancer is one address that passes work to the replicas behind it. The lesson on production networking drew the line between two kinds:

1. An L4 balancer picks a backend when a TCP connection opens, then copies bytes and reads none.
2. An L7 balancer reads each request and picks a backend for each one.

With HTTP/1.1, a client pool of many connections spreads over many backends, so the difference is small. gRPC makes it large. A channel opens one HTTP/2 connection, and each call is a stream on it.

`BalancingDemo` starts three replicas on 127.0.0.1, a small L4 proxy, and 300 calls. On the test Mac:

1. One channel through the L4 proxy: 300, 0 and 0 calls.
2. Three channels through the proxy: 100 each, because each channel opened its own connection.
3. One channel with the grpc-java policy `round_robin`: 100 each.

The fixes:

1. An L7 proxy that balances each HTTP/2 stream, such as Envoy, or a service mesh with one proxy next to each program.
2. Balancing in the client, as `round_robin` does. The client must know the address of each replica.
3. A limit on the age of a connection on the server (`maxConnectionAge` in grpc-java), so that clients connect again and spread.

Fix 2 needs service discovery: how a client learns the addresses. DNS can give several addresses. But each copy of a DNS answer stays until it expires, so a dead address stays in use for a time. A registry such as etcd, ZooKeeper or Consul keeps the list of live replicas, and each replica sends it a heartbeat. A mesh hides the question from your code, and adds a proxy to each request.

Next action: run the box, and write the three counts of each line before it prints."""


def lanes(rr):
    def draw(s, x, y):
        s.card(x + 100, y + 4, 120, 40, "Checkout", "sky")
        if rr:
            s.card(x + 60, y + 70, 200, 40, "round_robin", "stone")
        else:
            s.card(x + 60, y + 70, 200, 40, "L4 proxy", "stone")
        s.line(x + 160, y + 48, x + 160, y + 64, "ln", True)
        xs = [x + 4, x + 112, x + 220]
        counts = ["100", "100", "100"] if rr else ["300", "0", "0"]
        for k, cx in enumerate(xs):
            hue = "acc" if (not rr and k == 0) else "mint"
            s.card(cx, y + 150, 96, 46, f"replica {k + 1}", hue, sub=f"{counts[k]} calls")
            if rr or k == 0:
                s.line(x + 160 + (k - 1) * 50, y + 114, cx + 48, y + 144, "ln", True)
    return draw


L3 = ("Two versions of 300 calls to three replicas. Through an L4 proxy, the one connection of the channel goes to "
      "replica 1, which gets all 300 calls, and replicas 2 and 3 get none. With client-side round_robin, each replica "
      "gets 100 calls.")
V3 = [("One channel, L4 proxy", lanes(False)), ("One channel, round_robin", lanes(True))]
FIG3 = figure(
    "Through an L4 proxy, one gRPC channel sends all 300 calls to one replica",
    "300 calls of one channel to three replicas, two ways. A card is a program, and its number is calls served.",
    compare(L3, 206, *V3), compare(L3, 206, *V3, wide=False),
    "`BalancingDemo` on the test Mac. Three channels through the same proxy also gave 100 each.")

# ------------------------------------------------------------------ part 5
S4 = """Retry a charge only with an idempotency key: one key for each payment, made before the first attempt, and sent with each attempt. The server claims the key before the work, and it replays the stored result for each repeat.

Back to the timeout. `RetryDuplicatesDemo` sends 1,000 payments, and for 30% of them the first reply is lost after the card was charged. A seeded random picks them, so each run gives the same numbers. On the test Mac:

1. No retry: 313 payments reported as failed, but each card was charged.
2. Retry with no key: 1,313 charges, so 313 cards were charged two times.
3. Retry with a new key on each attempt: the same 313 duplicates.
4. Retry with one key for each payment: 1,000 charges, 0 duplicates, 0 failures.

gRPC can also retry by itself with a retry policy in the service config. `RetryPolicyDemo` loses every second reply with `UNAVAILABLE`. On the test Mac, 5 payments sent 10 requests, and 10 cards were charged. The policy repeats the call. It does not make the call safe to repeat.

The key is usually a UUID. The server must claim it in one atomic step, for example `putIfAbsent`, before it charges. A key that it stores after the work lets two attempts both charge. That is the usual case: a retry after a timeout comes while the first attempt still runs. The lesson on rate limiting and idempotency keys built such a store in Redis.

The Stripe API reference gives a well-known set of rules:

1. The client makes the key, up to 255 characters.
2. After the work starts, Stripe saves the status code and body of the first request, also a `500` error, and replays them.
3. Keys can be removed after they are at least 24 hours old. A later retry is a new request.
4. A key with different parameters gives an error.
5. A request that fails validation, or that runs together with another request with the key, is not saved. You can retry it.

A key stops at one service. When the payment service calls the issuer, it sends a key of its own, made from the key of the client. In gRPC, put the key in the request message, as field 3 of `ChargeRequest`. Then it is part of the contract, and no proxy drops it.

Next action: run the box, and write the duplicates of each row before it prints."""

CHG = [("No retry", 1000, "1,000", "stone"), ("Retry, no key", 1313, "1,313", "stone"),
       ("Retry, new key each time", 1313, "1,313", "stone"), ("Retry, one key", 1000, "1,000", "mint")]
L4 = ("Bar chart of card charges for 1,000 payments with 30% of first replies lost: no retry 1,000 charges but 313 "
      "reported failed; retry with no key 1,313; retry with a new key each time 1,313; retry with one key per payment "
      "1,000. The dashed mark is the 1,000 payments.")
FIG4 = figure(
    "Only one key for each payment keeps 1,000 payments at 1,000 charges",
    "Card charges for 1,000 payments, by the kind of client. The mark is one charge for each payment.",
    bars(CHG, 1400, L4, 3, ref=(1000, "1,000 payments")), bars(CHG, 1400, L4, 3, wide=False, ref=(1000, "1,000 payments")),
    "`RetryDuplicatesDemo` on the test Mac, seeded, the same in each run. \"No retry\" also reported 313 charged "
    "payments as failed.")

# ------------------------------------------------------------------ the record
L = {
 "id": "enc-04",
 "format": 2,
 "title": "Calling other services: REST, RPC and gRPC",
 "minutes": 60,
 "goal": "Call another service so that a lost reply costs no money: a contract, a deadline, balanced calls and a retry with a key.",
 "before": [
  {"id": "enc-02", "idea": "Protobuf messages change by field numbers, and old readers skip a number that they do not know."},
  {"id": "found-03", "idea": "A client that times out and orders again adds work, and a retry can repeat work that already occurred."}
 ],
 "warmup": {
  "q": "Checkout calls payments with a 300 ms deadline. Payments works 120 ms, then calls the issuer and sets no deadline of its own. With grpc-java, what does the issuer see?",
  "options": ["No deadline, so it works until it ends", "A deadline of 300 ms, the same as checkout", "About 176 ms left", "An error, because payments set no deadline"],
  "answer": 2,
  "why": "grpc-java passes the time that is left on to each call that the server makes. On the test Mac, `DeadlineDemo` printed `issuer got pay-1, 176 ms left`."
 },
 "sections": [
  {"h": "A call to another computer can end in a way a local call cannot", "body": S0, "figure": FIG0,
   "refs": [{"title": "Waldo, Wyant, Wollrath and Kendall: A Note on Distributed Computing (1994)", "url": WALDO, "kind": "read"}],
   "try": {"title": "Time a local call against a remote one", "minutes": 4,
    "steps": ["Read `CallCostDemo.kt`: a direct call, gRPC in the process, and gRPC over 127.0.0.1.",
              "Guess the ratio of the loopback call to the direct call: 10, 1,000 or 100,000.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(COST, "sfz.enc.l04.demo.CallCostDemoKt"),
    "expect": "```text\n" + OUT["cost"] + "\n```\n\nOne run on the test Mac. Three runs gave medians of 9.9 to 11.8 µs and 69 to 74 µs. Your times are different."}},
  {"h": "REST: a few verbs on named things, and a contract you can check", "body": S1, "figure": FIG1,
   "refs": [{"title": "Stripe API reference: Versioning", "url": STRIPE_VERS, "kind": "docs"}],
   "try": {"title": "Serve three pinned versions from one reply", "minutes": 3,
    "steps": ["Read `VersionsDemo.kt`: two breaking changes, newest first, each with a function that undoes it.",
              "Write the reply for the account pinned to 2025-11-20.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(VERSIONS, "sfz.enc.l04.demo.VersionsDemoKt"),
    "expect": "```text\n" + OUT["versions"] + "\n```\n\nThe account pinned to 2025-11-20 keeps the new status and gets the plain amount: only the change of 2026-04-01 is newer than its pin."}},
  {"h": "gRPC: a contract file, binary messages and a deadline on each call", "body": S2, "figure": FIG2,
   "refs": [{"title": "gRPC guide: Deadlines", "url": GRPC_DEADLINES, "kind": "docs"},
            {"title": "gRPC over HTTP2 (protocol)", "url": GRPC_HTTP2, "kind": "docs"},
            {"title": "gRPC guide: Status codes", "url": GRPC_CODES, "kind": "docs"}],
   "try": {"title": "Follow one deadline through two services", "minutes": 4,
    "steps": ["Read `DeadlineDemo.kt`: checkout, payments and the issuer in one process.",
              "Guess the time that the issuer sees left, and who gives up first.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(DEADLINE, "sfz.enc.l04.demo.DeadlineDemoKt"),
    "expect": "```text\n" + OUT["deadline"] + "\n```\n\nOne run on the test Mac. Payments set no deadline, and the issuer still got the time that was left and stopped at the cancel."}},
  {"h": "Spreading calls over copies: one connection, one backend", "body": S3, "figure": FIG3,
   "try": {"title": "300 calls, three replicas, three ways", "minutes": 4,
    "steps": ["Read `BalancingDemo.kt`: three replicas, an L4 proxy, and a lookup that gives all three addresses.",
              "Write the three counts of each line.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(BALANCING, "sfz.enc.l04.demo.BalancingDemoKt"),
    "expect": "```text\n" + OUT["balancing"] + "\n```\n\nThe L4 proxy balanced connections, and one channel has one connection."}},
  {"h": "A retry is safe only with an idempotency key", "body": S4, "figure": FIG4,
   "refs": [{"title": "Stripe API reference: Idempotent requests", "url": STRIPE_IDEM, "kind": "docs"}],
   "try": {"title": "Count duplicate charges for four kinds of client", "minutes": 3,
    "steps": ["Read `RetryDuplicatesDemo.kt`: one server and four kinds of client.",
              "Write the duplicates of each row.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(DUPES, "sfz.enc.l04.demo.RetryDuplicatesDemoKt"),
    "expect": "```text\n" + OUT["dupes"] + "\n```\n\nA new key on each attempt is as bad as no key. One key for each payment gave 0 duplicates and 0 failures."}}
 ],
 "analogy": "Picture the coffee counter again. A customer orders, waits, hears nothing, and orders again, so the barista makes two coffees and charges two times. Now the customer keeps the slip number from the first order and says \"slip 7F\" at the second try. The barista finds 7F and gives the same receipt: the slip number is the key, and the rail is the key store. The picture breaks on memory. A barista can see that two orders look the same, but a server knows a repeat only by the key, while it keeps it.",
 "in_your_world": "You meet this in each service that calls another: a payment provider, a fraud check, an internal gRPC service. Search for gRPC stubs with no `withDeadlineAfter`, and for retry loops around POST or `Charge` calls with no key. Check the balancer in front of each gRPC service. An L4 balancer sends the calls of one long-lived channel to one replica.",
 "mistake": "The usual mistake is to make the idempotency key inside the retry loop, so that each attempt gets a new key. The server then sees each attempt as a new payment. In `RetryDuplicatesDemo` that client charged 313 cards two times, the same as no key. Make the key one time for each payment, before the first attempt, and send it with each attempt.",
 "worked": {
  "title": "Turn on the retries of gRPC, and see why the key still matters",
  "steps": [
   {"say": "gRPC can retry for you. Write the policy in the service config of the channel: the method, the attempts in all, the backoff, and the codes to retry. Retry only `UNAVAILABLE`.", "lang": "kotlin",
    "code": "val serviceConfig = mapOf(\n    \"methodConfig\" to listOf(\n        mapOf(\n            \"name\" to listOf(mapOf(\"service\" to \"payments.v1.Charges\", \"method\" to \"Charge\")),\n            \"retryPolicy\" to mapOf(\n                \"maxAttempts\" to 4.0, // the JSON numbers of a service config are doubles\n                \"initialBackoff\" to \"0.05s\",\n                \"maxBackoff\" to \"1s\",\n                \"backoffMultiplier\" to 2.0,\n                \"retryableStatusCodes\" to listOf(\"UNAVAILABLE\"),\n            ),\n        ),\n    ),\n)"},
   {"say": "Give the config to the channel, and turn retries on.", "lang": "kotlin",
    "code": "val channel = NettyChannelBuilder.forAddress(\"127.0.0.1\", port).usePlaintext()\n    .defaultServiceConfig(serviceConfig)\n    .enableRetry()\n    .build()"},
   {"say": "Run `RetryPolicyDemo`. Its server charges the card and then loses every second reply. Each payment succeeds, and each card is charged two times.", "lang": "text",
    "code": OUT["policy"]},
   {"say": "So the policy repeats the call, and the key makes the repeat safe. Put the key in the request, and keep the policy for `UNAVAILABLE`."}
  ]
 },
 "lab": {
  "title": "A gRPC client that retries safely, and the key store that makes it safe",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/enc/l04/IdempotencyStore.kt", f"{lab}/main/kotlin/sfz/enc/l04/ChargeClient.kt",
            f"{lab}/main/kotlin/sfz/enc/l04/ChargeRpc.kt", f"{lab}/main/kotlin/sfz/enc/l04/ChargeServer.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 failed. They use the in-process transport, with no Docker.",
   "Read `ChargeRpc.kt` and `ChargeServer.kt`. They are complete.",
   "In `IdempotencyStore.kt`, write `once`: claim the key with `putIfAbsent`, and run the work only if your claim won.",
   "In `ChargeClient.kt`, write `charge`: one key, a new deadline for each attempt, and retries for `RETRYABLE` codes only.",
   "Run all 11 tests. The last test expects 10 duplicates of 30 payments without the store, and none with it."
  ],
  "hints": [
   "`putIfAbsent` returns null to one caller only, and that caller does the work. Each other caller calls `entry.result.join()`.",
   "Make the key before the loop. The lost-reply test checks that the server saw one key only.",
   "If the slow-reply test takes one full second, the deadline is not set: pass `CallOptions.DEFAULT.withDeadlineAfter(...)`."
  ],
  "done_when": "All 11 tests in `IdempotencyStoreTest` and `ChargeClientTest` pass."
 },
 "drill": {
  "title": "Write the key store from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `once(key, fingerprint, work)`: claim the key before the work, replay the stored result for a repeat, and refuse a key with a different fingerprint. Then check: can two callers with the same key both run the work?",
  "answer": kt(STORE_SOLUTION)
 },
 "recap": [
  "A remote call can end with no answer, and then the caller does not know if the work occurred.",
  "A REST or gRPC contract changes only in ways that old clients survive, and a break needs a version.",
  "gRPC sets no deadline by default, and grpc-java passes the time that is left down the call chain.",
  "An L4 balancer sends each call of one gRPC channel to one replica, so balance per call or in the client.",
  "A retry is safe only with one idempotency key for each operation, claimed by the server before the work."
 ],
 "quiz": [
  {"q": "Checkout gets `DEADLINE_EXCEEDED` for `pay-1`. What does it know about the charge?",
   "options": ["The card was not charged", "The card was charged", "Nothing: the charge occurred or not", "The issuer refused the charge"],
   "answer": 2,
   "why": "The status says only that the time ran out. The request can be lost, the reply can be lost, or the work can still run. That is partial failure, and only a retry with a key makes the next step safe."},
  {"q": "A team puts an L4 load balancer in front of three gRPC replicas. One checkout instance with one channel sends 300 calls. What occurs?",
   "options": ["Each replica gets about 100 calls", "One replica gets the 300 calls", "The balancer rejects HTTP/2", "The calls fail over to the next replica"],
   "answer": 1,
   "why": "A channel has one HTTP/2 connection, and an L4 balancer picks a backend per connection. `BalancingDemo` gave 300, 0 and 0. `round_robin` in the client gave 100 each."},
  {"q": "A client retries a charge after a timeout, and makes a new UUID for each attempt. What does the server do with the retry?",
   "options": ["It replays the first result", "It charges the card again", "It refuses the retry", "It waits for the first attempt"],
   "answer": 1,
   "why": "A new key is a new operation for the server. In `RetryDuplicatesDemo` that client charged 313 cards two times, the same as a client with no key."},
  {"q": "Why must the server claim the key before it charges, and not store it after the charge?",
   "options": ["A claim before the work is faster", "A retry after a timeout can arrive while the first attempt still runs", "Stripe needs the key in the header", "The key must not be in the database"],
   "answer": 1,
   "why": "With a store after the work, two attempts can both find no key and both charge. An atomic claim such as `putIfAbsent` gives the work to one caller only."},
  {"q": "The lesson on schemas that evolve said that old readers skip a Protobuf field that they do not know. Which change to `ChargeRequest` is safe for old servers?",
   "options": ["Change field 2 from `int64` to `string`", "Add `string idempotency_key = 3`", "Give number 2 to a new field", "Rename the message"],
   "answer": 1,
   "why": "A new field with a new number is skipped by old code, and new code reads it. A new type or a reused number makes old code read wrong bytes.",
   "from": "enc-02"}
 ],
 "terms": [
  {"term": "Partial failure", "plain": "One part of a remote call fails and the caller cannot tell which: the request, the work or the reply."},
  {"term": "Deadline", "plain": "The time after which a gRPC client stops waiting. It travels to the server as time that is left."},
  {"term": "Idempotent", "plain": "An operation that has the same effect when you do it one time or two times."},
  {"term": "Idempotency key", "plain": "A value that the client makes for one operation and sends with each attempt, so the server can find a repeat."},
  {"term": "L4 and L7 balancer", "plain": "L4 picks a backend for each TCP connection. L7 reads each request and picks a backend for each one."},
  {"term": "Service discovery", "plain": "How a client learns the addresses of the live replicas of a service: DNS, a registry or a mesh."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We turned on gRPC retries for `Charge`, so lost replies are handled.\" Explain why that is not enough, and what you add.",
  "answer": "A lost reply can come after the card was charged. A retry then charges again: `RetryPolicyDemo` charged 10 cards for 5 payments. I add an idempotency key to `ChargeRequest`, made one time for each payment before the first attempt, and the server claims the key before it charges and replays the stored result. I also set a deadline on each call."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read \"A Note on Distributed Computing\" in full. It is short, and each argument applies to a generated gRPC stub that code calls in a loop as if it were local.\n\nThe gRPC protocol document gives each header of a call, also the units of `grpc-timeout` from hours to nanoseconds. The gRPC guide on deadlines says that a server must stop the work that it started when a call is cancelled. So a long task checks for the cancel.\n\nThe Stripe reference on idempotent requests also describes API v2, where a retry finishes failed work when it can."
 },
 "sources": [
  {"title": "Waldo, Wyant, Wollrath and Kendall: A Note on Distributed Computing (Sun Labs TR-94-29, 1994)", "url": WALDO},
  {"title": "gRPC guide: Deadlines", "url": GRPC_DEADLINES},
  {"title": "gRPC guide: Status codes", "url": GRPC_CODES},
  {"title": "Stripe API reference: Idempotent requests", "url": STRIPE_IDEM},
  {"title": "Stripe API reference: Versioning", "url": STRIPE_VERS}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/enc04_stage.py)
from enc04_stage import STAGE
L["stage"] = STAGE
dest = ROOT / "content/lessons/enc-04.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
