#!/usr/bin/env python3
"""The story video of enc-04, "Calling other services: REST, RPC and gRPC": writes content/story/enc-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/enc04_stage.py): the same coffee counter,
the same people and the same objects, and it plays alone.

The plan:
- The place: a coffee counter at the morning rush. Omar orders, and Leo, the barista, takes his card to the card bank. Each is on another computer.
- The people: Omar is the customer (the program checkout of a bookshop), Leo is the barista (the payment service), and the bank is the card issuer. Behind Leo, three coffee machines are the copies of the payment service.
- The stake: Omar hears nothing, orders again, and pays two times, or he waits without end.
- Steps 1 to 3 (part 1): one order is a call to another computer; a call over the loopback costs about 60,000 direct calls (CallCostDemo); a timeout hides three different outcomes; partial failure (Waldo, 1994).
- Steps 4 to 6 (part 2): the menu is the contract (REST: POST, GET, 201 Created; idempotent methods); the server changes first and old clients stay for years (OpenAPI, a check in CI, safe and breaking changes); Stripe dates its versions, and VersionsDemo builds one reply and undoes the changes newer than the pin.
- Steps 7 to 10 (part 3): gRPC starts from a .proto file and sends binary messages over HTTP/2; no deadline by default; withDeadlineAfter and the header grpc-timeout carry the time that is left; a sequence diagram of DeadlineDemo (176 ms left at the issuer, DEADLINE_EXCEEDED at 305 to 307 ms, the cancel); 17 status codes, and which ones a retry can help.
- Steps 11 and 12 (part 4): three copies behind an L4 balancer; one channel is one connection, so 300, 0 and 0 calls (BalancingDemo); balance each call: an L7 proxy or round_robin in the client (100 each); service discovery with DNS or a registry.
- Steps 13 to 19 (part 5): retries with no key or a new key on each try give 313 duplicates of 1,000; the retry policy of gRPC charges 10 cards for 5 payments; slip 7F: one key for each payment, made before the first try; the server claims the key before the work (a sequence diagram and IdempotencyStore.once); the rules and limits of a key (Stripe: 255 characters, 24 hours, one service); how to do it; the return.
- The first fix that fails: order again after the wait (a retry). With no key, or with a new key on each try, 313 cards pay two times. The retry policy of gRPC repeats the call and charges again.
- The turn: Omar keeps the slip number of the first order and says it at each try. Leo claims the slip on the rail before he makes the coffee, and gives the same receipt to each repeat.
- The real thing: the outputs of CallCostDemo, VersionsDemo, DeadlineDemo, BalancingDemo and RetryDuplicatesDemo, the .proto of the lesson, ChargeClient.charge and IdempotencyStore.once of the lab, in code panels.
- The cost or the limit: the time of a remote call; the picture breaks on memory (Stripe can remove a key after 24 hours); a key with other parameters gives an error; a key stops at one service; a client that balances must know the address of each copy.
- The return: the next morning the reply is lost again, Omar says "slip 7F", and he pays one time. In your code, look for gRPC stubs with no withDeadlineAfter, for retry loops around POST or Charge with no key, and for an L4 balancer in front of a gRPC service.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from enc04_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/flow/src"
LESSON = json.loads((ROOT / "content/lessons/enc-04.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "client": (LAB / "solution/kotlin/sfz/enc/l04/ChargeClient.kt").read_text(),
    "store": (LAB / "solution/kotlin/sfz/enc/l04/IdempotencyStore.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "worked": "\n".join(s.get("code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the measured runs of the lab, as the note of the lesson gives them
    "note": (ROOT / "brief/retrofit/enc-04.md").read_text(),
    "task": "cd labs && " + LESSON["lab"]["run"],
}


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


O_L, L_B, L_R = "ol", "lb", "lr"
L_1, L_2, L_3 = "l1", "l2", "l3"
BASE = ["omar", "leo", "bank"]
RAIL0 = {"rail": {"orders": [], "slots": 6}}
PROTO = {"menu": {"title": ".proto", "rows": ["Charge", "payment_id", "key = 3"]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the receipt that Leo gives back (the stored reply that a repeat gets again)
things["receipt"] = {"kind": "Receipt", "at": [-9, -7], "phone": None, "name": "Receipt",
                     "opts": {"lines": 3, "total": "40.00"}}
slots = dict(STAGE["slots"])
slots["left"] = {"wide": [-218, -72], "phone": [0, 98]}
slots["right"] = {"wide": [218, -72], "phone": [0, 129]}

SEQ_DEADLINE = seq(["Checkout", "Payments", "Issuer"], [
    {"from": "Checkout", "to": "Payments", "label": "Charge, 300m"},
    {"from": "Payments", "to": "Payments", "label": "120 ms of work"},
    {"from": "Payments", "to": "Issuer", "label": "Authorize, 176 ms left"},
    {"from": "Issuer", "to": "Issuer", "label": "500 ms"},
    {"from": "Payments", "to": "Checkout", "label": "DEADLINE_EXCEEDED", "kind": "reply"},
    {"from": "Payments", "to": "Issuer", "label": "cancel", "kind": "async"},
    {"from": "Issuer", "to": "Issuer", "label": "stops"},
], label="One deadline through three services: the issuer gets the time that is left, and stops at the cancel")

SEQ_CLAIM = seq(["Try 1", "Try 2", "Key store", "Bank"], [
    {"from": "Try 1", "to": "Key store", "label": "putIfAbsent(7F)"},
    {"from": "Key store", "to": "Try 1", "label": "null: you won", "kind": "reply"},
    {"from": "Try 1", "to": "Bank", "label": "charge"},
    {"from": "Try 2", "to": "Key store", "label": "putIfAbsent(7F)"},
    {"from": "Key store", "to": "Try 2", "label": "taken: wait", "kind": "reply"},
    {"from": "Bank", "to": "Try 1", "label": "ch_1", "kind": "reply"},
    {"from": "Key store", "to": "Try 2", "label": "ch_1, a replay", "kind": "reply"},
], label="Two tries with one key: the first claims the key and charges, the second waits and gets the same charge")

STORY = {
    "slug": "enc-04", "lesson": "enc-04", "section": 0,
    "title": "One slip number, one charge: calls to other services",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a remote call costs more and can end with no answer
        {"part": 0, "title": "Omar orders a coffee, and Leo charges his card",
         "chips": ["`payments.charge(\"pay-1\", 4000)`", "One order, three computers", "A lost reply"],
         "show": BASE,
         "beats": [
             {"say": "It is the morning rush at a coffee counter. Omar orders a coffee, and Leo, the barista, takes his card.",
              "mark": ["omar"], "move": [[O_L, "req", 0]]},
             {"say": "Leo asks the card bank for the money. The bank says yes, and Leo gives Omar his coffee.",
              "mark": ["bank"], "move": [[L_B, "req", 0], [L_B, "back", 1200, "back"], [O_L, "back", 2200, "back"]]},
             {"say": "In the code, Omar is checkout, the program of a bookshop. Leo is the payment service, and the bank is the card issuer.",
              "mark": ["leo"], "notes": [["top", "checkout calls payments", "sand"]]},
             {"say": "Each of the three runs on a different computer. So one order is a call to another service.",
              "mark": ["omar", "leo"]},
             {"say": "Today, no reply comes to Omar, and he orders again. Leo charges his card two times.",
              "mark": ["bank"], "move": [[O_L, "empty", 0, "back"], [O_L, "req", 900], [L_B, "req", 1500]],
              "notes": [["top", "two charges, one coffee", "danger"]]},
         ]},
        {"part": 0, "title": "A call to another computer costs 60,000 local calls",
         "chips": ["`CallCostDemo`, three ways", "Direct 1.1 ns, loopback 69 to 74 µs", "Each call costs time"],
         "show": BASE,
         "code": {"title": "Output of CallCostDemo", "lines": cut("box0",
             "local function call",
             "  about 1.1 ns per call",
             "gRPC, in-process transport",
             "  median     9.92 us",
             "gRPC, HTTP/2 over 127.0.0.1",
             "  median    69.46 us")},
         "beats": [
             {"say": "First, the cost. In the code, the order looks like a local call: `payments.charge`, for 4000 cents.",
              "voice": "First, the cost. In the code, the order looks like a local call: payments dot charge, for four thousand cents.",
              "mark": ["omar"], "notes": [["top", "payments.charge(\"pay-1\", 4000)", "plain"]]},
             {"say": "`CallCostDemo` times one small function in three ways. Make a guess: how much slower is a call over the network?",
              "voice": "Call cost demo times one small function in three ways. Make a guess: how much slower is a call over the network?",
              "mark": ["leo"]},
             {"say": "A direct call took about 1.1 ns. A gRPC call inside the same process took 9.9 to 11.8 µs.",
              "voice": "A direct call took about one point one nanoseconds. A g R P C call inside the same process took nine point nine to eleven point eight microseconds.",
              "mark": ["leo"], "line": [0, 1, 2, 3]},
             {"say": "Over HTTP/2 to 127.0.0.1, the median was 69 to 74 µs. That is about 60,000 times the direct call.",
              "voice": "Over H T T P two to the loopback address, the median was sixty-nine to seventy-four microseconds. That is about sixty thousand times the direct call.",
              "mark": ["leo"], "line": [4, 5], "move": [[O_L, "req", 0], [O_L, "back", 900, "back"]],
              "notes": [["top", "about 60,000 times slower", "danger"]]},
             {"say": "And that is before any real network. The times change with the load of the computer.",
              "mark": ["omar"]},
         ]},
        {"part": 0, "title": "No reply can mean three different things",
         "chips": ["A wait of 300 ms", "Lost, charged, or still at work", "A timeout hides which one"],
         "show": BASE + ["clock"],
         "code": {"title": "The lesson", "lines": cut("text",
             "payments.charge(\"pay-1\", 4000)",
             "1. The request was lost,",
             "2. The card was charged,",
             "   and the reply was lost.",
             "3. The payment service still works on it.")},
         "beats": [
             {"say": "Now Omar waits 300 ms, and no reply comes.",
              "voice": "Now Omar waits three hundred milliseconds, and no reply comes.",
              "mark": ["clock"], "line": [0], "move": [[O_L, "empty", 0]], "notes": [["top", "no reply in 300 ms", "plain"]]},
             {"say": "Maybe the order was lost, and nothing occurred. Maybe Leo charged the card, and the reply was lost.",
              "mark": ["leo"], "line": [1, 2, 3], "move": [[O_L, "empty", 0, "back"]]},
             {"say": "Or the bank still works on it. To Omar, the three look the same: a timeout.",
              "mark": ["bank"], "line": [4], "move": [[L_B, "req", 0]], "notes": [["top", "three causes, one timeout", "danger"]]},
             {"say": "A longer wait does not decide it. A lookup is a remote call too, and it can say no while the charge still runs.",
              "mark": ["omar"]},
             {"say": "In 1994, Jim Waldo and three others listed four differences of a remote call. One is partial failure: part of the work fails, and the caller cannot see which part.",
              "voice": "In nineteen ninety-four, Jim Waldo and three others listed four differences of a remote call. One is partial failure: part of the work fails, and the caller cannot see which part.",
              "mark": ["leo"], "notes": [["top", "partial failure", "sand"]]},
         ]},
        # ================= part 2: REST and a contract that old clients survive
        {"part": 1, "title": "The menu is the contract between Omar and Leo",
         "chips": ["`POST /v1/charges`, `201 Created`", "GET, PUT, DELETE are idempotent", "A second POST charges again"],
         "show": BASE + ["menu"],
         "code": {"title": "A payments API in REST", "lines": cut("text",
             "POST /v1/charges",
             "GET  /v1/charges/ch_77",
             "POST /v1/charges/ch_77/refunds",
             "201 Created",
             "GET, PUT and DELETE are idempotent.",
             "POST is not,")},
         "beats": [
             {"say": "So how do Omar and Leo agree on an order? They read one menu, and in the code, the menu is the contract of the API.",
              "voice": "So how do Omar and Leo agree on an order? They read one menu, and in the code, the menu is the contract of the A P I.",
              "mark": ["menu"], "notes": [["top", "menu: the contract", "sand"]]},
             {"say": "In REST, a URL names a thing, and a few HTTP methods act on it. `POST /v1/charges` creates a charge.",
              "voice": "In rest, a U R L names a thing, and a few H T T P methods act on it. Post to slash V one slash charges creates a charge.",
              "mark": ["menu"], "line": [0], "move": [[O_L, "req", 0]]},
             {"say": "GET reads one charge, and a POST to its refunds refunds it. The reply starts with a status code, such as `201 Created`.",
              "voice": "Get reads one charge, and a post to its refunds refunds it. The reply starts with a status code, such as created.",
              "mark": ["leo"], "line": [1, 2, 3], "move": [[O_L, "back", 0, "back"]]},
             {"say": "GET, PUT and DELETE are idempotent: two calls have the effect of one. POST is not, so a second POST makes a second charge.",
              "voice": "Get, put and delete are idempotent: two calls have the effect of one. Post is not, so a second post makes a second charge.",
              "mark": ["bank"], "line": [4, 5], "move": [[O_L, "req", 0], [O_L, "req", 600], [L_B, "req", 1200]],
              "notes": [["top", "second POST: second charge", "danger"]]},
             {"say": "So the menu must stay true for each customer. But what happens when Leo changes it?",
              "mark": ["menu"]},
         ]},
        {"part": 1, "title": "Leo changes first, and old customers stay for years",
         "chips": ["An OpenAPI file, checked in CI", "New optional fields are safe", "A removed field breaks someone"],
         "show": BASE + ["menu"],
         "beats": [
             {"say": "The menu is an OpenAPI file. Tools make client code from it.",
              "voice": "The menu is an Open A P I file. Tools make client code from it.",
              "mark": ["menu"], "set": {"menu": {"title": "OpenAPI", "rows": ["POST", "GET", "refunds"]}}},
             {"say": "A CI step compares the new file with the last release, and it stops a change that breaks.",
              "voice": "A C I step compares the new file with the last release, and it stops a change that breaks.",
              "mark": ["menu"], "set": {"menu": {"mark": "ok"}}},
             {"say": "Leo changes first, and the customers follow. A customer of another company can stay old for years.",
              "mark": ["omar"], "notes": [["left", "an old customer", "plain"]]},
             {"say": "So a new optional field is safe, when clients ignore the names that they do not know.",
              "mark": ["menu"], "notes": [["top", "new optional field: safe", "mint"]]},
             {"say": "A removed, renamed or retyped field breaks someone. Then the API needs a new version.",
              "voice": "A removed, renamed or retyped field breaks someone. Then the A P I needs a new version.",
              "mark": ["omar"], "set": {"menu": {"mark": "bad"}}, "notes": [["top", "removed field: breaks", "danger"]]},
         ]},
        {"part": 1, "title": "Stripe serves old versions from one new reply",
         "chips": ["A `Stripe-Version` header", "Build new, then undo to the pin", "Each pin is a promise to keep"],
         "show": BASE + ["menu"],
         "code": {"title": "VersionsDemo", "lines": cut("box1",
             "built once, at the newest version:",
             "\"status\":\"requires_capture\",",
             "\"amount\":{\"value\":4000,...",
             "changes.filter { it.version > pinned }",
             "  .forEach { it.undo(r) }",
             "acct_old, pinned to 2025-06-15:",
             "{\"id\":\"ch_77\",\"status\":\"authorized\",",
             "...\"amount\":4000,\"currency\":\"eur\"}")},
         "beats": [
             {"say": "One way is `/v1/` and `/v2/` in the path. Stripe dates its versions instead.",
              "voice": "One way is V one and V two in the path. Stripe dates its versions instead.",
              "mark": ["menu"]},
             {"say": "Each account has a default version, and the header `Stripe-Version` changes it for one request.",
              "voice": "Each account has a default version, and the Stripe version header changes it for one request.",
              "mark": ["omar"], "move": [[O_L, "req", 0]]},
             {"say": "`VersionsDemo` builds each reply one time, in the newest shape.",
              "voice": "Versions demo builds each reply one time, in the newest shape.",
              "mark": ["leo"], "line": [0, 1, 2]},
             {"say": "Then it undoes each change that breaks old clients and is newer than the pin of the caller.",
              "mark": ["leo"], "line": [3, 4]},
             {"say": "The account pinned to 2025-06-15 got the old status, `authorized`, and a plain amount of 4000.",
              "voice": "The account pinned to June fifteen, twenty twenty-five, got the old status, authorized, and a plain amount of four thousand.",
              "mark": ["omar"], "line": [5, 6, 7], "move": [[O_L, "back", 0, "back"]],
              "notes": [["top", "pin 2025-06-15: \"amount\":4000", "mint"]]},
         ]},
        # ================= part 3: gRPC, the wire and the deadline
        {"part": 2, "title": "gRPC starts from a contract file and binary messages",
         "chips": ["A `.proto` file, a stub", "HTTP/2 POST to `/Service/Method`", "Protobuf rules for each change"],
         "show": BASE + ["menu"], "set": PROTO,
         "code": {"title": "The .proto of the lesson", "lines": cut("text",
             "service Charges {",
             "  rpc Charge(ChargeRequest)",
             "    returns (ChargeReply);",
             "}",
             "message ChargeRequest {",
             "  string payment_id = 1;",
             "  int64 amount_cents = 2;",
             "  string idempotency_key = 3;")},
         "beats": [
             {"say": "Many services inside one company use gRPC in place of REST. The menu is then a `.proto` file.",
              "voice": "Many services inside one company use g R P C in place of rest. The menu is then a proto file.",
              "mark": ["menu"], "line": [0, 1, 2]},
             {"say": "It names the call `Charge` and its messages. A generator makes a client stub and a server base class from it.",
              "voice": "It names the call charge and its messages. A generator makes a client stub and a server base class from it.",
              "mark": ["menu"], "line": [4, 5, 6]},
             {"say": "The messages are Protobuf, so they change by the rules of schemas that evolve. Field 3 carries a key, and it comes back later.",
              "voice": "The messages are Protobuf, so they change by the rules of schemas that evolve. Field three carries a key, and it comes back later.",
              "mark": ["menu"], "line": [7]},
             {"say": "On the wire, a call is an HTTP/2 POST to `/Service/Method`. Each message is 1 flag byte, a 4-byte length and the Protobuf bytes.",
              "voice": "On the wire, a call is an H T T P two post to the service and method path. Each message is one flag byte, a four byte length and the Protobuf bytes.",
              "mark": ["leo"], "move": [[O_L, "req", 0]]},
             {"say": "The status comes last, in the trailers, also when it is `OK`. But how long does Omar wait for it?",
              "voice": "The status comes last, in the trailers, also when it is O K. But how long does Omar wait for it?",
              "mark": ["omar"], "move": [[O_L, "back", 0, "back"]]},
         ]},
        {"part": 2, "title": "gRPC sets no deadline unless the caller sets one",
         "chips": ["`withDeadlineAfter(300, MILLISECONDS)`", "`grpc-timeout: 300m`, the time left", "No deadline: a wait without end"],
         "show": BASE + ["clock"],
         "code": {"title": "DeadlineDemo.kt", "lines": cut("box2 text",
             "call(toPayments, charge, \"pay-1\",",
             "  CallOptions.DEFAULT",
             "  .withDeadlineAfter(300,",
             "    TimeUnit.MILLISECONDS))",
             "header grpc-timeout (for example 300m)",
             "not as a time on a clock.",
             "Java and Go pass the deadline on")},
         "beats": [
             {"say": "Back at the counter, a gRPC call has no deadline by default. With a lost reply, it waits without end and holds a thread.",
              "voice": "Back at the counter, a g R P C call has no deadline by default. With a lost reply, it waits without end and holds a thread.",
              "mark": ["omar"], "move": [[O_L, "empty", 0]], "notes": [["top", "no deadline by default", "danger"]]},
             {"say": "So Omar gives Leo 300 ms: `withDeadlineAfter`, on the options of the call.",
              "voice": "So Omar gives Leo three hundred milliseconds: with deadline after, on the options of the call.",
              "mark": ["clock"], "line": [0, 1, 2, 3], "notes": [["top", "300 ms for this call", "plain"]]},
             {"say": "The deadline travels as the time that is left, in the header `grpc-timeout`, such as `300m`.",
              "voice": "The deadline travels as the time left, in the g R P C timeout header, such as three hundred M.",
              "mark": ["clock"], "line": [4], "move": [[O_L, "req", 0]], "notes": [["top", "grpc-timeout: 300m", "plain"]]},
             {"say": "It is not a time on a clock, because the clocks of two computers can differ.",
              "mark": ["clock"], "line": [5]},
             {"say": "Java and Go pass the time that is left on to the next call by themselves. C++ needs a setting.",
              "voice": "Java and Go pass the time that is left on to the next call by themselves. C plus plus needs a setting.",
              "mark": ["bank"], "line": [6], "move": [[L_B, "req", 0]]},
         ]},
        {"part": 2, "title": "The issuer gets only the time that is left",
         "chips": ["`DeadlineDemo`: three services", "176 ms left at the issuer", "Checkout gives up at 305 ms"],
         "flat": {"svg": SEQ_DEADLINE},
         "code": {"title": "Output of DeadlineDemo", "lines": cut("box2",
             "   2 ms  payments got pay-1, 298 ms left",
             " 124 ms  issuer   got pay-1, 176 ms left",
             " 305 ms  checkout gets DEADLINE_EXCEEDED",
             " 315 ms  issuer   sees the call cancelled,",
             "    stops")},
         "beats": [
             {"say": "Here is one deadline through three services, from `DeadlineDemo`. Checkout calls payments with 300 milliseconds.",
              "voice": "Here is one deadline through three services, from deadline demo. Checkout calls payments with three hundred milliseconds.",
              "n": 1, "hi": ["m0"], "line": [0]},
             {"say": "Payments works for 120 ms, and then it calls the issuer. It sets no deadline of its own.",
              "voice": "Payments works for one hundred twenty milliseconds, and then it calls the issuer. It sets no deadline of its own.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Still, the issuer got the call with 173 to 176 ms left.",
              "voice": "Still, the issuer got the call with one hundred seventy-three to one hundred seventy-six milliseconds left.",
              "n": 3, "hi": ["m2"], "line": [1]},
             {"say": "The issuer needs 500 ms. At 305 to 307 ms, checkout got `DEADLINE_EXCEEDED`: the time ran out.",
              "voice": "The issuer needs five hundred milliseconds. At three hundred five to three hundred seven milliseconds, checkout got an error: the time ran out.",
              "n": 5, "hi": ["m3", "m4"], "line": [2]},
             {"say": "The issuer saw the cancel and stopped by 309 to 315 ms. Nobody works for a customer who left.",
              "voice": "The issuer saw the cancel and stopped by three hundred nine to three hundred fifteen milliseconds. Nobody works for a customer who left.",
              "n": 7, "hi": ["m5", "m6"], "line": [3, 4]},
         ]},
        {"part": 2, "title": "A deadline error says nothing about the card",
         "chips": ["17 status codes", "Retry `UNAVAILABLE` with a wait", "`DEADLINE_EXCEEDED`: maybe charged"],
         "show": BASE + ["clock"], "set": {"clock": {"ringing": True}},
         "code": {"title": "ChargeClient.kt", "lines": cut("client",
             "val RETRYABLE: Set<Status.Code> = setOf(",
             "  Status.Code.UNAVAILABLE,",
             "  Status.Code.DEADLINE_EXCEEDED)",
             "if (e.status.code !in RETRYABLE ||",
             "    attempt >= maxAttempts) throw e",
             "Thread.sleep(Random.nextLong(0,",
             "  ceiling + 1)) // full jitter")},
         "beats": [
             {"say": "gRPC has 17 status codes. Each code tells the caller if a second try can help.",
              "voice": "g R P C has seventeen status codes. Each code tells the caller if a second try can help.",
              "mark": ["leo"]},
             {"say": "`UNAVAILABLE` is most likely a short fault, so a retry after a wait can help.",
              "voice": "An unavailable error is most likely a short fault, so a retry after a wait can help.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "`INVALID_ARGUMENT` and `FAILED_PRECONDITION` come back the same on each try. The lab client does not retry them.",
              "voice": "A bad argument error, or a failed precondition, comes back the same on each try. The lab client does not retry them.",
              "mark": ["omar"], "line": [3, 4]},
             {"say": "`DEADLINE_EXCEEDED` says only that the time ran out. The card can be charged.",
              "voice": "A deadline error says only that the time ran out. The card can be charged.",
              "mark": ["bank"], "line": [2], "notes": [["top", "the card can be charged", "danger"]]},
             {"say": "The lab client retries that error too, after a random wait. That retry is safe only with a key.",
              "mark": ["omar"], "line": [5, 6], "move": [[O_L, "req", 0]]},
         ]},
        # ================= part 4: one connection, one backend
        {"part": 3, "title": "Three copies of Leo, and one gets every order",
         "chips": ["One channel, one HTTP/2 connection", "An L4 balancer picks per connection", "300 calls go to one copy"],
         "show": ["omar", "leo", "m1", "m2", "m3"],
         "code": {"title": "BalancingDemo.kt", "lines": cut("box3",
             "while (!socket.isClosed) {",
             "  val backend = Socket(\"127.0.0.1\",",
             "    backends[next.getAndIncrement() %",
             "      backends.size])",
             "pipe(client, backend); pipe(backend, client)",
             "one channel through the L4 proxy",
             " replica-1=300  replica-2=0  replica-3=0")},
         "beats": [
             {"say": "The counter gets busy, so the payment service runs as three copies: three coffee machines behind Leo.",
              "mark": ["m2"], "notes": [["top", "three copies of payments", "sand"]]},
             {"say": "In the code, a load balancer is one address that passes work to the copies behind it. Here, Leo is the balancer.",
              "mark": ["leo"]},
             {"say": "An L4 balancer picks a copy when a TCP connection opens. Then it copies bytes and reads none.",
              "voice": "An L four balancer picks a copy when a T C P connection opens. Then it copies bytes and reads none.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4], "move": [[O_L, "req", 0], [L_1, "req", 600]]},
             {"say": "A gRPC channel opens one HTTP/2 connection, and each call is a stream. Make a guess: where do 300 calls go?",
              "voice": "A g R P C channel opens one H T T P two connection, and each call is a stream. Make a guess: where do three hundred calls go?",
              "mark": ["omar"], "move": [[O_L, "req", 0], [O_L, "req", 300], [O_L, "req", 600]]},
             {"say": "In `BalancingDemo`, copy 1 got all 300 calls, and the other two copies got 0.",
              "voice": "In the demo, copy one got all three hundred calls, and the other two copies got none.",
              "mark": ["m1"], "line": [5, 6], "move": [[L_1, "req", 0], [L_1, "req", 300], [L_1, "req", 600]],
              "notes": [["top", "300, 0, 0", "danger"]]},
         ]},
        {"part": 3, "title": "Balance each call, not each connection",
         "chips": ["An L7 proxy, or `round_robin`", "100 calls on each copy", "The client must know each address"],
         "show": ["omar", "leo", "m1", "m2", "m3"],
         "code": {"title": "BalancingDemo", "lines": cut("box3",
             "three channels through the L4 proxy",
             "replica-1=100  replica-2=100  replica-3=100",
             "val rr = NettyChannelBuilder",
             "  .forTarget(\"static:///charges\")",
             "  .defaultLoadBalancingPolicy(\"round_robin\")",
             "  .usePlaintext().build()",
             "one channel, client-side round_robin",
             "replica-1=100  replica-2=100  replica-3=100")},
         "beats": [
             {"say": "Three channels through the same balancer gave 100 calls to each copy, because each channel opened its own connection.",
              "voice": "Three channels through the same balancer gave one hundred calls to each copy, because each channel opened its own connection.",
              "mark": ["m2"], "line": [0, 1], "move": [[L_1, "req", 0], [L_2, "req", 300], [L_3, "req", 600]]},
             {"say": "The fix is to balance each call, not each connection. An L7 balancer, such as Envoy, reads each request and picks a copy for it.",
              "voice": "The fix is to balance each call, not each connection. An L seven balancer, such as Envoy, reads each request and picks a copy for it.",
              "mark": ["leo"], "notes": [["top", "balance each call", "mint"]]},
             {"say": "Or the client balances by itself. With the policy `round_robin`, one channel gave 100 calls to each copy.",
              "voice": "Or the client balances by itself. With the policy round robin, one channel gave one hundred calls to each copy.",
              "mark": ["m3"], "line": [2, 3, 4, 5, 6, 7], "move": [[L_1, "req", 0], [L_2, "req", 300], [L_3, "req", 600]],
              "notes": [["top", "round_robin: 100, 100, 100", "mint"]]},
             {"say": "But then the client must know the address of each copy. A cached DNS answer can keep a dead copy in use.",
              "voice": "But then the client must know the address of each copy. A cached D N S answer can keep a dead copy in use.",
              "mark": ["omar"]},
             {"say": "A registry such as etcd, ZooKeeper or Consul keeps the live list. Now each copy works, but what about the second order of Omar?",
              "voice": "A registry such as E T C D, ZooKeeper or Consul keeps the live list. Now each copy works, but what about the second order of Omar?",
              "mark": ["m1"]},
         ]},
        # ================= part 5: the idempotency key
        {"part": 4, "title": "Omar orders again, and 313 cards pay two times",
         "chips": ["`RetryDuplicatesDemo`: 1,000 payments", "30% lose the first reply", "No key, or a new key: 313 duplicates"],
         "show": BASE + ["clock"],
         "code": {"title": "RetryDuplicatesDemo", "lines": cut("text",
             "1. No retry: 313 payments reported...",
             "...as failed, but each card was charged.",
             "2. Retry with no key: 1,313 charges,",
             "so 313 cards were charged two times.",
             "3. Retry with a new key on each attempt:",
             "the same 313 duplicates.")},
         "beats": [
             {"say": "`RetryDuplicatesDemo` sends 1,000 payments. For 30% of them, the first reply is lost after the charge.",
              "voice": "The retry duplicates demo sends one thousand payments. For thirty percent of them, the first reply is lost after the charge.",
              "mark": ["bank"], "move": [[O_L, "req", 0], [L_B, "req", 500], [O_L, "empty", 1300, "back"]]},
             {"say": "With no retry, 313 payments came back as failed. But each of those cards was charged.",
              "voice": "With no retry, three hundred thirteen payments came back as failed. But each of those cards was charged.",
              "mark": ["omar"], "line": [0, 1], "notes": [["top", "313 failed, but charged", "danger"]]},
             {"say": "So Omar orders again. Make a guess: how many charges for 1,000 payments?",
              "voice": "So Omar orders again. Make a guess: how many charges for one thousand payments?",
              "mark": ["omar"], "move": [[O_L, "req", 0]]},
             {"say": "A retry with no key gave 1,313 charges: 313 cards paid two times.",
              "voice": "A retry with no key gave one thousand three hundred thirteen charges: three hundred thirteen cards paid two times.",
              "mark": ["bank"], "line": [2, 3], "move": [[L_B, "req", 0], [L_B, "req", 500]],
              "notes": [["top", "1,313 charges", "danger"]]},
             {"say": "A new key on each try gave the same 313 duplicates. Leo sees each try as a new payment.",
              "voice": "A new key on each try gave the same three hundred thirteen duplicates. Leo sees each try as a new payment.",
              "mark": ["leo"], "line": [4, 5], "notes": [["top", "new key each try: 313", "danger"]]},
         ]},
        {"part": 4, "title": "gRPC retries by itself, and still charges two times",
         "chips": ["A retry policy in the service config", "Retry only `UNAVAILABLE`", "5 payments, 10 charges"],
         "show": BASE,
         "code": {"title": "The retry policy of gRPC", "lines": cut("worked",
             "\"retryPolicy\" to mapOf(",
             "  \"maxAttempts\" to 4.0,",
             "  \"retryableStatusCodes\" to",
             "    listOf(\"UNAVAILABLE\"),",
             ".enableRetry()",
             "requests that arrived: 10,",
             "cards charged: 10 for 5 payments")},
         "beats": [
             {"say": "gRPC can also retry by itself, with a retry policy in the service config of the channel.",
              "voice": "g R P C can also retry by itself, with a retry policy in the service config of the channel.",
              "mark": ["omar"], "line": [0, 4]},
             {"say": "This policy retries only `UNAVAILABLE`, with 4 attempts in all.",
              "voice": "This policy retries only the unavailable error, with four attempts in all.",
              "mark": ["omar"], "line": [1, 2, 3]},
             {"say": "`RetryPolicyDemo` charges the card, and then it loses each second reply.",
              "voice": "Retry policy demo charges the card, and then it loses each second reply.",
              "mark": ["bank"], "move": [[O_L, "req", 0], [L_B, "req", 500], [O_L, "empty", 1200, "back"]]},
             {"say": "Each payment succeeded. But 5 payments sent 10 requests, and 10 cards were charged.",
              "voice": "Each payment succeeded. But five payments sent ten requests, and ten cards were charged.",
              "mark": ["bank"], "line": [5, 6], "move": [[O_L, "req", 0], [L_B, "req", 500]],
              "notes": [["top", "10 charges, 5 payments", "danger"]]},
             {"say": "The policy repeats the call, but it does not make the repeat safe. So what does?",
              "mark": ["leo"]},
         ]},
        {"part": 4, "title": "Slip 7F lets Omar order again and pay once",
         "chips": ["One key for each payment", "Made before the first try", "A key made in the loop fails"],
         "callout": ["warn", "Rule", "Retry a charge only with one key, made before the first try."],
         "show": BASE + ["rail"], "set": RAIL0,
         "code": {"title": "ChargeClient.kt", "lines": cut("client text",
             "fun charge(paymentId: String,",
             "val request = ChargeRequest(paymentId,",
             "  amountCents, newKey())",
             "while (true) {",
             "  ClientCalls.blockingUnaryCall(channel,",
             "    ChargeRpc.CHARGE, options, request)",
             "4. Retry with one key for each payment:",
             "1,000 charges, 0 duplicates, 0 failures.")},
         "beats": [
             {"say": "So Omar keeps the slip number of the first order. At the second try, he says \"slip 7F\".",
              "voice": "So Omar keeps the slip number of the first order. At the second try, he says slip seven F.",
              "mark": ["omar"], "set": {"rail": {"orders": ["7F"]}}, "move": [[O_L, "req", 0]]},
             {"say": "Leo finds 7F on the rail, and he gives the same receipt. The bank charges one time.",
              "voice": "Leo finds seven F on the rail, and he gives the same receipt. The bank charges one time.",
              "mark": ["rail"], "add": ["receipt"], "set": {"rail": {"orders": ["7F"]}},
              "move": [[L_R, "req", 0], [L_R, "back", 700, "back"], [O_L, "back", 1300, "back"]]},
             {"say": "In the code, the slip number is the idempotency key, and the rail is the key store.",
              "mark": ["rail"], "set": {"rail": {"orders": ["7F"]}}, "notes": [["top", "slip: the idempotency key", "sand"]]},
             {"say": "The key is usually a UUID. The client makes it one time for each payment, before the first try.",
              "voice": "The key is usually a U U I D. The client makes it one time for each payment, before the first try.",
              "mark": ["omar"], "line": [0, 1, 2], "set": {"rail": {"orders": ["7F"]}}},
             {"say": "Each retry carries the same key. With one key, the demo gave 1,000 charges, 0 duplicates and 0 failures.",
              "voice": "Each retry carries the same key. With one key, the demo gave one thousand charges, no duplicates and no failures.",
              "mark": ["bank"], "line": [3, 4, 5, 6, 7], "set": {"rail": {"orders": ["7F"]}},
              "notes": [["top", "1,000 charges, 0 duplicates", "mint"]]},
         ]},
        {"part": 4, "title": "Leo claims the slip before he makes the coffee",
         "chips": ["`putIfAbsent` before the charge", "A repeat waits for the first try", "A key saved after the work fails"],
         "flat": {"svg": SEQ_CLAIM},
         "code": {"title": "IdempotencyStore.kt", "lines": cut("store",
             "val first = entries.putIfAbsent(key, mine)",
             "if (first != null) {",
             "  return first.result.join() as T",
             "}",
             "val value = work()",
             "mine.result.complete(value)",
             "return value")},
         "beats": [
             {"say": "The usual case is harder. A retry after a timeout comes while the first try still runs.",
              "n": 0},
             {"say": "So the server claims the key in one atomic step, with `putIfAbsent`, before it charges.",
              "voice": "So the server claims the key in one atomic step, with put if absent, before it charges.",
              "n": 2, "hi": ["m0", "m1"], "line": [0]},
             {"say": "The first try wins the claim and charges the card. The second try finds the key taken, and it waits.",
              "n": 5, "hi": ["m2", "m3", "m4"], "line": [1, 2]},
             {"say": "When the charge returns, both tries get the same charge. In the lab test, eight requests with one key at once ran the work one time.",
              "n": 7, "hi": ["m5", "m6"], "line": [4, 5, 6]},
             {"say": "A store that saves the key after the work lets both tries charge. Claim first, then work.",
              "n": 7, "hi": ["m2", "m3"]},
         ]},
        {"part": 4, "title": "A key expires, and it stops at one service",
         "chips": ["Up to 255 characters", "Kept at least 24 hours", "A later retry charges again"],
         "show": BASE + ["rail", "menu"], "set": dict(RAIL0, **PROTO),
         "code": {"title": "The rules of Stripe", "lines": cut("text",
             "1. The client makes the key,",
             "up to 255 characters.",
             "saves the status code and body",
             "also a 500 error, and replays them.",
             "3. Keys can be removed after they are",
             "at least 24 hours old.",
             "4. A key with different parameters",
             "gives an error.")},
         "beats": [
             {"say": "Stripe gives a well-known set of rules. The client makes the key, up to 255 characters, and a key with new parameters gives an error.",
              "voice": "Stripe gives a well-known set of rules. The client makes the key, up to two hundred fifty-five characters, and a key with new parameters gives an error.",
              "mark": ["omar"], "line": [0, 1, 6, 7], "set": {"rail": {"orders": ["7F"]}}},
             {"say": "After the work starts, Stripe saves the first reply, also a `500` error, and it replays that reply.",
              "voice": "After the work starts, Stripe saves the first reply, also a server error, and it replays that reply.",
              "mark": ["rail"], "line": [2, 3], "set": {"rail": {"orders": ["7F"]}}},
             {"say": "Leo remembers each slip, but Stripe can remove a key after 24 hours. A later retry is then a new request.",
              "voice": "Leo remembers each slip, but Stripe can remove a key after twenty-four hours. A later retry is then a new request.",
              "mark": ["rail"], "line": [4, 5], "notes": [["top", "kept 24 hours, then gone", "danger"]]},
             {"say": "And a key stops at one service. Leo sends the bank a key of his own, made from the key of Omar.",
              "mark": ["bank"], "move": [[L_B, "req", 0]], "notes": [["right", "a new key per hop", "plain"]]},
             {"say": "In gRPC, put the key in field 3 of `ChargeRequest`. Then it is part of the contract, and no proxy drops it.",
              "voice": "In g R P C, put the key in field three of the charge request. Then it is part of the contract, and no proxy drops it.",
              "mark": ["menu"], "notes": [["top", "the key: field 3", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "11 tests fail, then pass", "Make the key before the loop"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box4",
             "cd labs",
             "./gradlew :flow:test --tests 'sfz.enc.l04.*'",
             "11 completed, 11 failed",
             "flow/src/main/kotlin/sfz/enc/l04/IdempotencyStore.kt",
             "flow/src/main/kotlin/sfz/enc/l04/ChargeClient.kt",
             "./gradlew :flow:test --tests 'sfz.enc.l04.*'",
             "ChargeClient 6, IdempotencyStore 5, 0 failures",
             "./gradlew -q :flow:demo",
             "  -Pmain=sfz.enc.l04.demo.RetryDuplicatesDemoKt",
             "retry new key each time        1313         313",
             "retry one key                  1000           0")}},
         "beats": [
             {"say": "Now do it on your own computer: from the `labs` folder, run the lab tests with Gradle. They need no Docker.",
              "voice": "Now do it on your own computer: from the labs folder, run the lab tests with Gradle. They need no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 11 tests failed at first. The last test expects 10 duplicates of 30 payments without the store.",
              "voice": "On the test Mac, all eleven tests failed at first. The last test expects ten duplicates of thirty payments without the store.",
              "line": [2]},
             {"say": "In `IdempotencyStore.kt`, write `once`: claim the key with `putIfAbsent` first.",
              "voice": "In the idempotency store file, write the function once: claim the key with put if absent first.",
              "line": [3]},
             {"say": "In `ChargeClient.kt`, write `charge`: one key, a deadline on each try, and retries for two codes only.",
              "voice": "In the charge client file, write charge: one key, a deadline on each try, and retries for two codes only.",
              "line": [4]},
             {"say": "With the reference answer, all 11 tests passed. Then run `RetryDuplicatesDemo`, and compare a new key on each try with one key.",
              "voice": "With the reference answer, all eleven tests passed. Then run the retry duplicates demo, and compare a new key on each try with one key.",
              "line": [5, 6, 7, 8, 9, 10]},
         ]},
        {"part": 4, "title": "The next morning, Omar orders again and pays once",
         "chips": ["A contract, a deadline, a key", "One coffee, one charge", "Which retry sends no key?"],
         "show": BASE + ["rail", "clock"], "set": RAIL0,
         "code": {"title": "In your code, look for", "lines": cut("text",
             "gRPC stubs with no withDeadlineAfter",
             "retry loops around POST or Charge calls",
             "with no key.",
             "An L4 balancer sends the calls of one",
             "long-lived channel to one replica.")},
         "beats": [
             {"say": "The next morning, the reply to Omar is lost again. He waits 300 ms, and then he says \"slip 7F\".",
              "voice": "The next morning, the reply to Omar is lost again. He waits three hundred milliseconds, and then he says slip seven F.",
              "mark": ["omar"], "set": {"rail": {"orders": ["7F"]}},
              "move": [[O_L, "req", 0], [O_L, "empty", 700, "back"], [O_L, "req", 1700]]},
             {"say": "Leo finds the slip and gives the same receipt. One coffee, one charge.",
              "mark": ["receipt"], "add": ["receipt"], "set": {"rail": {"orders": ["7F"]}},
              "move": [[L_R, "req", 0], [O_L, "back", 800, "back"]], "notes": [["top", "one coffee, one charge", "mint"]]},
             {"say": "The menu is the contract, the clock is the deadline, and the slip is the idempotency key.",
              "mark": ["clock"], "set": {"rail": {"orders": ["7F"]}}},
             {"say": "In your code, look for gRPC stubs with no `withDeadlineAfter`. Also look for retry loops around POST or `Charge` with no key.",
              "voice": "In your code, look for g R P C stubs with no deadline. Also look for retry loops around a post or a charge with no key.",
              "mark": ["omar"], "line": [0, 1, 2], "set": {"rail": {"orders": ["7F"]}},
              "notes": [["top", "which retry sends no key?", "mint"]]},
             {"say": "And check the balancer in front of each gRPC service. An L4 balancer sends one long-lived channel to one copy.",
              "voice": "And check the balancer in front of each g R P C service. An L four balancer sends one long-lived channel to one copy.",
              "mark": ["leo"], "line": [3, 4], "set": {"rail": {"orders": ["7F"]}}},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}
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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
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
    out = ROOT / "content/story/enc-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
