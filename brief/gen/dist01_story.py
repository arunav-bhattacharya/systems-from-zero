#!/usr/bin/env python3
"""The story video of dist-01, "Partial failure: networks that lose, delay and duplicate": writes content/story/dist-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist01_stage.py): the same coffee counter,
the same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop at the morning rush. Order slips go to Leo, and the slips that he handled hang on a rail behind him.
- The people: Ivy, the customer (in the code, the card reader of the shop, the client), and Leo, the barista (the card issuer, the server).
- The stake: Ivy orders a latte, pay-1 for 12.50, waits 2,000 ms, and nothing comes. If she calls it failed and orders again, she pays twice in 4 of the 6 worlds.
- Steps 1 to 3 (part 1): the silence; three places and two states (a sequence diagram); SilenceDemo prints unknown at 2000 ms in each world, and the card was charged in four.
- Steps 4 and 5 (part 2): lost slips are routine: Microsoft 40.8 failed links a day, Chubby 61 outages in 700 days; Alquraan: 136 partition failures, 80% catastrophic, 90% silent, 88% need a one-node cut.
- Steps 6 and 7 (part 3): a cut can go one way: the Broadcom card (a sequence diagram), Cloudflare in 2020; AuditDemo oneway gives about 300 silent payments, and 0, all or half of them charged.
- Steps 8 to 10 (part 4): the first fix: order again and trust the line (TCP); the ACK comes from the kernel (a sequence diagram and the ss output with 600 bytes in Recv-Q); 15 tries, 924.6 s, and a new connection is a new order.
- Steps 11 to 13 (part 5): three tries with no slip number charged 175 cards twice; slip 17 gets the first latte (PaymentServer.onRequest); one key for each payment, made before the first try (PaymentClient.attempt), 190 copies and 0 with the key.
- Steps 14 to 15 (part 6): a slip can wait in any queue (switch, host, hypervisor, TCP); DelayDemo: p99 2,329 ms, 100 ms leaves 35 unknown and each charged; no timeout is long enough.
- Step 16: how to do it on your own computer. Step 17: the return.
- The first fix that fails: order again, and trust TCP. The ACK comes from the kernel, and three tries with no key charged 175 cards twice.
- The turn: Ivy keeps the slip number and says "slip 17" with each try. Leo finds slip 17 on the rail and gives the first latte: the idempotency key.
- The real thing: SilenceDemo, AuditDemo and DelayDemo output, the ss output of the lab box, PaymentServer.onRequest and PaymentClient.attempt of the lab, in code panels.
- The cost or the limit: a key makes a retry safe, but 37 payments lost each answer and stay unknown; no timeout tells slow from gone, so a later job settles each unknown payment.
- The return: the next morning, Ivy waits, says "slip 17", and pays one time. In your code, look for the catch of a timeout that says "failed", and for the place where the key is made.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist01_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-01"   # the raw output of the demos on the test Mac (from the retrofit run)
LESSON = json.loads((ROOT / "content/lessons/dist-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "pay": (LAB / "solution/kotlin/sfz/dist/l01/Payments.kt").read_text(),
    "box1": _try_text(0), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4), "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "compare": LESSON["compare"]["b"]["src"],
    "task": "cd labs",
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def _flat(s):
    return re.sub(r"\s+", " ", s)


def cut(where, *lines):
    """A panel: each line is cut from one of the sources `where`. Runs of spaces count as one space (the column
    padding of an output), and " ... " in a line joins two pieces of the same source line."""
    keys = where.split()
    srclines = [_flat(l) for k in keys for l in SRC.get(k, "").splitlines()]
    for l in lines:
        core = l.strip()
        core = core[2:] if core.startswith("# ") else core
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        parts = [_flat(p.strip()) for p in core.split(" ... ") if p.strip()]
        if parts and not any(all(p in sl for p in parts) for sl in srclines):
            if not (len(parts) == 1 and any(parts[0] in _flat(SRC.get(k, "")) for k in keys)):
                raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


I_L, L_M, L_R = "il", "lm", "lr"
BASE = ["ivy", "leo", "machine", "rail", "clock"]
START = {"machine": {"cups": 0}, "rail": {"orders": []}, "leo": {"sleep": False, "bad": False}, "clock": {"ringing": False}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the tray of Leo's kernel (bytes that came in and wait for the program), and a belt of slips that
# wait in a queue on the way
things["tray"] = {"kind": "LetterTray", "at": [9, 1], "phone": None, "name": "Leo's kernel", "opts": {"letters": 0}}
things["belt"] = {"kind": "Conveyor", "at": [-5, 0], "phone": None, "name": "A queue", "tag": "over", "opts": {"cells": 3, "axis": "U", "items": []}}

SEQ_SIX = seq(["Ivy", "The line", "Leo", "Ivy's clock"], [
    {"from": "Ivy", "to": "The line", "label": "pay-1, 12.50"},
    {"from": "The line", "to": "The line", "label": "lost, or in a queue"},
    {"from": "The line", "to": "Leo", "label": "pay-1"},
    {"from": "Leo", "to": "Leo", "label": "crashed, or paused"},
    {"from": "Leo", "to": "The line", "label": "A00001", "kind": "reply"},
    {"from": "The line", "to": "The line", "label": "lost, or slow"},
    {"from": "Ivy's clock", "to": "Ivy", "label": "2,000 ms: unknown", "kind": "reply"},
], label="Three places for a lost request, with two states at each place")

SEQ_CARD = seq(["Standby", "Main node", "Clients"], [
    {"from": "Clients", "to": "Main node", "label": "request"},
    {"from": "Main node", "to": "Main node", "label": "the card drops it"},
    {"from": "Main node", "to": "Standby", "label": "heartbeat", "kind": "async"},
    {"from": "Main node", "to": "Standby", "label": "heartbeat", "kind": "async"},
    {"from": "Standby", "to": "Standby", "label": "main is up: wait"},
], label="A one-way cut: the card drops each packet that comes in, and still sends")

SEQ_TCP = seq(["Leo", "Leo's kernel", "Ivy"], [
    {"from": "Ivy", "to": "Leo's kernel", "label": "600 bytes"},
    {"from": "Leo's kernel", "to": "Ivy", "label": "ACK", "kind": "reply"},
    {"from": "Leo", "to": "Leo", "label": "never reads"},
    {"from": "Leo", "to": "Leo", "label": "the program ends"},
    {"from": "Leo's kernel", "to": "Ivy", "label": "reset", "kind": "reply"},
], label="The kernel acknowledges bytes that no program read")

STORY = {
    "slug": "dist-01", "lesson": "dist-01", "section": 0,
    "title": "No answer is not no: partial failure and the slip number",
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
        # ================= part 1: silence has six causes
        {"part": 0, "title": "Ivy waits two seconds, and nothing comes",
         "chips": ["A remote call", "`pay-1`, 12.50, 2,000 ms", "No answer, no error"],
         "show": ["ivy", "leo", "machine", "rail"], "set": START,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Ivy orders a latte from Leo, the barista.",
              "mark": ["ivy"], "move": [[I_L, "req", 0]], "notes": [["top", "one latte: 12.50", "sand"]]},
             {"say": "In the code, Ivy is the card reader of the shop. Leo is the card issuer, the bank of the customer.",
              "mark": ["leo"], "notes": [["top", "Ivy: shop, Leo: issuer", "sand"]]},
             {"say": "Ivy asks Leo to charge `pay-1`, 12.50. She waits 2,000 ms, and nothing comes back.",
              "voice": "Ivy asks Leo to charge pay one, twelve point five zero. She waits two thousand milliseconds, and nothing comes back.",
              "mark": ["clock"], "add": ["clock"], "set": {"clock": {"ringing": True}}, "move": [[I_L, "empty", 0]],
              "notes": [["top", "2,000 ms of silence", "danger"]]},
             {"say": "Inside one program, a call returns, throws, or the whole program dies. A call to another machine has a fourth result: silence.",
              "mark": ["ivy", "leo"]},
             {"say": "Make a guess: did Leo charge the card?",
              "mark": ["machine"]},
         ]},
        {"part": 0, "title": "Three places, two states, and one view",
         "chips": ["On the way, at Leo, on the way back", "Lost or late at each place", "Six worlds look the same"],
         "flat": {"svg": SEQ_SIX},
         "beats": [
             {"say": "The slip is in one of three places. On the way to Leo, it is lost, or it waits in a queue.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "At Leo, the program crashed before the charge, or it is paused and charges later.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "A pause stops the whole program, for example a long garbage collection.",
              "n": 4, "hi": ["m3"]},
             {"say": "On the way back, the card is charged and the answer is lost, or the answer is slow.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Six worlds, and Ivy sees the same thing in each: silence for 2,000 ms.",
              "voice": "Six worlds, and Ivy sees the same thing in each: silence for two thousand milliseconds.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 0, "title": "The card was charged in four of six worlds",
         "chips": ["`SilenceDemo`", "`unknown at 2000 ms` in each row", "\"Failed\" asks Ivy to pay again"],
         "show": ["ivy", "leo", "machine", "rail", "clock"], "set": dict(START, clock={"ringing": True}),
         "code": {"title": "Output of SilenceDemo", "lines": cut("run_silence box1",
             "the request is lost ... never",
             "the request waits ... once at 5050 ms",
             "the issuer has crashed ... never",
             "the issuer is paused ... once at 5050 ms",
             "the reply is lost ... once at 51 ms",
             "the reply waits ... once at 51 ms")},
         "beats": [
             {"say": "The lab plays the six worlds with `SilenceDemo`. In each world, the shop decides `unknown at 2000 ms`.",
              "voice": "The lab plays the six worlds with the silence demo. In each world, the shop decides: unknown, at two thousand milliseconds.",
              "mark": ["ivy"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "At the issuer, a lost request and a crash charged nothing.",
              "mark": ["leo"], "line": [0, 2], "set": {"leo": {"bad": True}}},
             {"say": "A lost or slow reply charged the card at 51 ms. A queue or a pause charged it at 5,050 ms.",
              "voice": "A lost or slow reply charged the card at fifty-one milliseconds. A queue or a pause charged it at five thousand fifty milliseconds.",
              "mark": ["machine"], "line": [1, 3, 4, 5], "set": {"machine": {"cups": 1}},
              "notes": [["top", "charged in 4 worlds", "danger"]]},
             {"say": "That last charge comes 3 seconds after the shop gave up. So a timeout gives the shop one fact: how long it waited.",
              "voice": "That last charge comes three seconds after the shop gave up. So a timeout gives the shop one fact: how long it waited.",
              "mark": ["clock"], "line": [1, 3]},
             {"say": "If the screen says payment failed, Ivy pays again, and in four worlds she pays twice. That is partial failure.",
              "mark": ["ivy"], "set": {"machine": {"cups": 2}}, "notes": [["top", "partial failure: result unknown", "sand"]]},
         ]},
        # ================= part 2: network faults are routine
        {"part": 1, "title": "Lost slips are routine in each datacenter",
         "chips": ["Faults each day, at any size", "40.8 failed links a day", "Plan for them as normal"],
         "show": ["ivy", "leo", "machine", "rail", "bin", "clock"], "set": dict(START, bin={"ticket": "1"}),
         "code": {"title": "The Network Is Reliable (2014)", "lines": cut("text",
             "about 5.2 failed devices",
             "and 40.8 failed links each day",
             "The median failure lost about 59,000 packets",
             "Chubby had 61 outages in 700 days",
             "Of the 9 outages over 30 seconds,",
             "4 came from network maintenance")},
         "beats": [
             {"say": "Is a lost slip rare? Bailis and Kingsbury collected public reports of network faults, and the answer is no.",
              "mark": ["bin"], "move": [[I_L, "empty", 0]]},
             {"say": "In the datacenters of Microsoft, a study counted about 40.8 failed links each day.",
              "voice": "In the datacenters of Microsoft, a study counted about forty point eight failed links each day.",
              "mark": ["bin"], "line": [0, 1, 2], "notes": [["top", "40.8 failed links a day", "plain"]]},
             {"say": "At Google, the lock service Chubby had 61 outages in 700 days. Four of the nine long ones came from network maintenance.",
              "voice": "At Google, the lock service Chubby had sixty-one outages in seven hundred days. Four of the nine long ones came from network maintenance.",
              "mark": ["leo"], "line": [3, 4, 5]},
             {"say": "In the code, a slip is a packet. When some machines cannot reach some others, that is a network partition.",
              "mark": ["ivy", "leo"], "links": {I_L: "dashed"}, "notes": [["top", "a cut: a network partition", "sand"]]},
             {"say": "And what does a partition do to software that passed its tests?",
              "mark": ["leo"], "links": {I_L: "dashed"}},
         ]},
        {"part": 1, "title": "Most partition failures give the client no error",
         "chips": ["136 failures in 25 systems", "One node cut: 88%", "90% silent, 80% catastrophic"],
         "show": ["ivy", "leo", "machine", "rail", "bin", "clock"], "set": dict(START, bin={"ticket": "1"}),
         "links": {I_L: "dashed"},
         "code": {"title": "Alquraan and others (OSDI 2018)", "lines": cut("text",
             "136 failures from network partitions",
             "80% were catastrophic",
             "90% were silent",
             "21% left damage that stayed",
             "Leader election was in 40% of the failures",
             "In 88% of the failures, a cut of one node",
             "62% occurred each time")},
         "beats": [
             {"say": "Alquraan and colleagues studied 136 failures from network partitions in 25 widely used systems.",
              "voice": "Alquraan and colleagues studied one hundred thirty-six failures from network partitions, in twenty-five widely used systems.",
              "mark": ["leo"], "line": [0]},
             {"say": "80% were catastrophic, such as data loss and broken locks. 90% were silent: the client got no error.",
              "voice": "Eighty percent were catastrophic, such as data loss and broken locks. Ninety percent were silent: the client got no error.",
              "mark": ["ivy"], "line": [1, 2], "notes": [["top", "90% silent: no error", "danger"]]},
             {"say": "21% left damage after the network healed. Leader election was in 40% of them.",
              "voice": "Twenty-one percent left damage after the network healed. Leader election was in forty percent of them.",
              "mark": ["rail"], "line": [3, 4]},
             {"say": "In 88%, a cut of one node was enough, and 62% occurred each time.",
              "voice": "In eighty-eight percent, a cut of one node was enough, and sixty-two percent occurred each time.",
              "mark": ["leo"], "line": [5, 6], "notes": [["top", "test: cut one node off", "mint"]]},
             {"say": "So a small test finds most of them: cut one node off, and run reads and writes. But a cut can also go one way.",
              "mark": ["leo"]},
         ]},
        # ================= part 3: one-way and partial cuts
        {"part": 2, "title": "A cut can go one way only",
         "chips": ["A partial partition: 29%", "A card that only sends", "Five hours down"],
         "flat": {"svg": SEQ_CARD},
         "beats": [
             {"say": "A partial partition is a cut where A reaches B, B reaches C, and A does not reach C.",
              "n": 0},
             {"say": "The nodes then disagree about which node is up. In the study, 29% of the failures needed a partial partition.",
              "voice": "The nodes then disagree about which node is up. In the study, twenty-nine percent of the failures needed a partial partition.",
              "n": 0},
             {"say": "One network card, the Broadcom BCM5709, dropped each packet that came in.",
              "voice": "One network card, a Broadcom model, dropped each packet that came in.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "But it still sent, so the standby got each heartbeat and never took over. The service was down for five hours.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "In 2020, a switch at Cloudflare dropped some packets. Its etcd cluster had no leader for six hours and 33 minutes.",
              "voice": "In twenty twenty, a switch at Cloudflare dropped some packets. Its E T C D cluster had no leader for six hours and thirty-three minutes.",
              "n": 5},
         ]},
        {"part": 2, "title": "Same silence: zero, all, or half charged",
         "chips": ["`AuditDemo oneway`, 1,000 payments", "277 unknown, 0 charged; 303, all charged", "The shop cannot tell which"],
         "show": ["ivy", "leo", "machine", "rail", "bin", "clock"], "set": dict(START, bin={"ticket": "1"}),
         "code": {"title": "Output of AuditDemo oneway", "lines": cut("run_audit box3",
             "   unknown   unknown, charged",
             "requests lost ... 277 0",
             "replies lost ... 303 303",
             "both directions lost ... 251 122")},
         "beats": [
             {"say": "Now a one-way cut at the counter. `AuditDemo` sends 1,000 payments and compares the beliefs of the shop with the charges.",
              "voice": "Now a one-way cut at the counter. The audit demo sends one thousand payments, and compares the beliefs of the shop with the charges.",
              "mark": ["ivy"], "line": [0]},
             {"say": "First, only slips to Leo get lost, at a rate of 0.3. 277 stay unknown, and none are charged.",
              "voice": "First, only slips to Leo get lost, at a rate of zero point three. Two hundred seventy-seven stay unknown, and none are charged.",
              "mark": ["bin"], "line": [1], "move": [[I_L, "empty", 0]], "notes": [["top", "requests lost: 0 charged", "plain"]]},
             {"say": "Then only the answers get lost. 303 stay unknown, and all 303 are charged.",
              "voice": "Then only the answers get lost. Three hundred three stay unknown, and all three hundred three are charged.",
              "mark": ["machine"], "line": [2], "set": {"machine": {"cups": 2}},
              "move": [[I_L, "req", 0], [L_M, "req", 500], [I_L, "empty", 1100, "back"]],
              "notes": [["top", "replies lost: all charged", "danger"]]},
             {"say": "Lose each way at 0.15, and 122 of the 251 unknown are charged.",
              "voice": "Lose each way at zero point one five, and one hundred twenty-two of the two hundred fifty-one unknown are charged.",
              "mark": ["ivy", "leo"], "line": [3], "move": [[I_L, "empty", 0], [I_L, "empty", 700, "back"]]},
             {"say": "Each time, the shop sees about 300 silent payments. The truth is none, all, or half, and nothing that the shop measures tells which.",
              "voice": "Each time, the shop sees about three hundred silent payments. The truth is none, all, or half, and nothing that the shop measures tells which.",
              "mark": ["ivy"], "notes": [["top", "same view, three truths", "danger"]]},
         ]},
        # ================= part 4: what TCP promises
        {"part": 3, "title": "First fix: order again, and trust the line",
         "chips": ["TCP: bytes in order, one time", "Each byte gets an ACK", "The ACK is not Leo's answer"],
         "show": BASE + ["tray"], "set": START,
         "beats": [
             {"say": "Ivy tries a first fix. She orders again, and she trusts the line under the counter to deliver.",
              "mark": ["ivy"], "move": [[I_L, "req", 0]], "notes": [["top", "first fix: trust the line", "sand"]]},
             {"say": "In the code, that line is TCP. It numbers each byte, and the receiver sends an acknowledgment, an ACK, for the bytes that it holds.",
              "voice": "In the code, that line is T C P. It numbers each byte, and the receiver sends an acknowledgment, an ack, for the bytes that it holds.",
              "mark": ["ivy", "leo"], "move": [[I_L, "req", 0], [I_L, "ping", 800, "back"]]},
             {"say": "The sender sends again each byte with no ACK. So TCP gets the bytes there in order, one time.",
              "voice": "The sender sends again each byte with no ack. So T C P gets the bytes there in order, one time.",
              "mark": ["ivy"], "move": [[I_L, "req", 0], [I_L, "ping", 800, "back"]]},
             {"say": "But the ACK does not come from Leo. It comes from the kernel of his machine, the tray beside his desk.",
              "voice": "But the ack does not come from Leo. It comes from the kernel of his machine, the tray beside his desk.",
              "mark": ["tray"], "set": {"tray": {"letters": 1}}, "notes": [["top", "the ACK: from the kernel", "danger"]]},
         ]},
        {"part": 3, "title": "The kernel says yes to bytes nobody read",
         "chips": ["A server that never reads", "`Recv-Q` 600, client 0", "`Connection reset by peer`"],
         "flat": {"svg": SEQ_TCP},
         "code": {"title": "Output in the lab box", "lines": cut("run_ack box4",
             "Recv-Q Send-Q Local Address:Port",
             "600    0          127.0.0.1:9000",
             "0      0          127.0.0.1:55326",
             "error: [Errno 104] Connection reset by peer")},
         "beats": [
             {"say": "The lab box, a Linux container, shows it. A client sends 600 bytes to a server that never reads them.",
              "voice": "The lab box, a Linux container, shows it. A client sends six hundred bytes to a server that never reads them.",
              "n": 1, "hi": ["m0"]},
             {"say": "The kernel of the server sends the ACK, and the client waits for an answer.",
              "voice": "The kernel of the server sends the ack, and the client waits for an answer.",
              "n": 2, "hi": ["m1"]},
             {"say": "The tool `ss` showed 600 bytes in the receive queue of the server. The client had 0 bytes that waited.",
              "voice": "The tool S S showed six hundred bytes in the receive queue of the server. The client had zero bytes that waited.",
              "n": 3, "hi": ["m2"], "line": [0, 1, 2]},
             {"say": "Then the server program ended, and the client got connection reset by peer.",
              "n": 5, "hi": ["m3", "m4"], "line": [3]},
             {"say": "The program can crash before it reads the request, or after the charge and before the answer. The ACK tells Ivy neither.",
              "voice": "The program can crash before it reads the request, or after the charge and before the answer. The ack tells Ivy neither.",
              "n": 5, "hi": ["p:Leo"]},
         ]},
        {"part": 3, "title": "TCP gives up late; a new line is new",
         "chips": ["`net.ipv4.tcp_retries2 = 15`", "At least 924.6 s before the error", "A retry on a new connection is new"],
         "show": BASE + ["tray"], "set": dict(START, tray={"letters": 1}),
         "code": {"title": "TCP: three limits", "lines": cut("text box4",
             "1. The ACK comes from the kernel.",
             "2. TCP gives up late,",
             "net.ipv4.tcp_retries2 = 15",
             "at least 924.6 seconds before the error",
             "3. TCP drops copies only inside",
             "one connection.")},
         "beats": [
             {"say": "TCP also gives up late. Linux sends again 15 times by default, at least 924.6 seconds before the error.",
              "voice": "T C P also gives up late. Linux sends again fifteen times by default, at least nine hundred twenty-four point six seconds before the error.",
              "mark": ["clock"], "line": [1, 2, 3], "notes": [["top", "15 tries, then an error", "plain"]]},
             {"say": "And TCP drops copies only inside one connection. A retry on a new connection is a new order, for TCP and for Leo.",
              "voice": "And T C P drops copies only inside one connection. A retry on a new connection is a new order, for T C P and for Leo.",
              "mark": ["leo"], "line": [4, 5], "move": [[I_L, "req", 0], [L_M, "req", 600]], "set": {"machine": {"cups": 2}}},
             {"say": "So the shop needs the same three parts as TCP, one level up.",
              "mark": ["rail"]},
             {"say": "It needs an id for each payment, and an answer that only Leo sends. And Leo must remember the ids that he handled.",
              "mark": ["rail"], "notes": [["top", "id, answer, memory", "mint"]]},
         ]},
        # ================= part 5: one key makes retries safe
        {"part": 4, "title": "Three tries with no slip number charge twice",
         "chips": ["`AuditDemo retries`, 20% lost", "One try: 344 unknown", "Three tries: 175 cards twice"],
         "show": BASE, "set": START,
         "code": {"title": "Output of AuditDemo retries", "lines": cut("run_audit box5",
             "unknown   unknown, charged  double-charged",
             "1 attempt, no key check ... 344 162 0",
             "3 attempts, no key check ... 45 37 175",
             "3 attempts, key checked ... 44 37 0")},
         "beats": [
             {"say": "Now the demo loses 20% of the slips in each direction. With one try, 344 payments stay unknown.",
              "voice": "Now the demo loses twenty percent of the slips in each direction. With one try, three hundred forty-four payments stay unknown.",
              "mark": ["ivy"], "line": [0, 1], "move": [[I_L, "empty", 0]]},
             {"say": "With three tries and no check at Leo, only 45 stay unknown. Guess the price.",
              "voice": "With three tries and no check at Leo, only forty-five stay unknown. Guess the price.",
              "mark": ["ivy"], "line": [2], "move": [[I_L, "req", 0], [I_L, "req", 500], [I_L, "req", 1000]]},
             {"say": "The three tries charged 175 cards twice, with 195 extra charges. The first fix fails.",
              "voice": "The three tries charged one hundred seventy-five cards twice, with one hundred ninety-five extra charges. The first fix fails.",
              "mark": ["machine"], "line": [2], "set": {"machine": {"cups": 2}},
              "notes": [["top", "175 cards charged twice", "danger"]]},
             {"say": "Then the same three tries, with a key check at Leo: no card is charged twice.",
              "mark": ["rail"], "line": [3], "notes": [["top", "key checked: 0 twice", "mint"]]},
         ]},
        {"part": 4, "title": "Say slip 17 again, and get the first latte",
         "chips": ["`PaymentServer.onRequest`", "A known key: the same code", "A key in work: no answer"],
         "show": BASE, "set": dict(START, rail={"orders": ["17"]}, machine={"cups": 1}),
         "code": {"title": "Payments.kt", "lines": cut("pay",
             "val known = codes[request.key]",
             "known != null -> reply(from, request.key,...",
             "request.key in working -> Unit",
             "working += request.key",
             "charge(request) { code ->",
             "codes[request.key] = code",
             "reply(from, request.key, code)")},
         "beats": [
             {"say": "So Ivy keeps her slip number. She orders again and says slip 17.",
              "voice": "So Ivy keeps her slip number. She orders again and says slip seventeen.",
              "mark": ["ivy"], "move": [[I_L, "msg", 0]], "notes": [["top", "one slip, each try", "sand"]]},
             {"say": "Leo finds slip 17 on the rail and gives her the first latte. The slip number is the idempotency key.",
              "voice": "Leo finds slip seventeen on the rail and gives her the first latte. The slip number is the idempotency key.",
              "mark": ["rail"], "move": [[L_R, "req", 0], [L_R, "back", 600, "back"], [I_L, "back", 1200, "back"]],
              "notes": [["top", "slip 17: the first answer", "mint"]]},
             {"say": "Idempotent means that two runs have the effect of one run.",
              "mark": ["rail"]},
             {"say": "In the code, Leo looks up the key. A known key gets the stored code back, with no second charge.",
              "voice": "In the code, Leo looks up the key. A known key gets the stored code back, with no second charge.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "A key that is still in work gets no answer, because the first answer comes. A new key is charged, stored, then answered.",
              "mark": ["machine"], "line": [2, 3, 4, 5, 6]},
         ]},
        {"part": 4, "title": "Make one key for each payment, before any try",
         "chips": ["`PaymentClient.attempt`", "Copies: 190 twice, 0 with the key", "A new key for each try is no key"],
         "show": BASE, "set": dict(START, rail={"orders": ["17"]}, machine={"cups": 1}),
         "code": {"title": "Payments.kt", "lines": cut("pay",
             "p.attempts++",
             "net.send(name, server,",
             "  AuthRequest(key, p.amount, p.attempts))",
             "sim.after(timeoutMs) {",
             "if (key in outcomes) return@after",
             "if (p.attempts < maxAttempts) attempt(key)",
             "else outcomes[key] = Outcome.Unknown(...")},
         "beats": [
             {"say": "On the shop side, each try sends the same key and starts a timer.",
              "mark": ["ivy"], "line": [0, 1, 2, 3], "move": [[I_L, "msg", 0]]},
             {"say": "When the last timer ends, the payment is unknown, not declined.",
              "mark": ["clock"], "line": [4, 5, 6], "set": {"clock": {"ringing": True}}},
             {"say": "Copies come from other places too, such as a load balancer or a queue. With 20% of packets sent twice, Leo charged 190 cards twice with no check.",
              "voice": "Copies come from other places too, such as a load balancer or a queue. With twenty percent of packets sent twice, Leo charged one hundred ninety cards twice with no check.",
              "mark": ["machine"], "notes": [["top", "copies: 190 twice, key: 0", "plain"]]},
             {"say": "The usual mistake is a new key for each try, such as a UUID in the loop. It protects nothing.",
              "voice": "The usual mistake is a new key for each try, such as a U U I D in the loop. It protects nothing.",
              "mark": ["ivy"], "notes": [["top", "new key each try: none", "danger"]]},
             {"say": "Make the key with the order, and store it before the first send. Leo writes the key in the same transaction as the charge.",
              "mark": ["rail"], "notes": [["top", "key and charge: one transaction", "mint"]]},
         ]},
        # ================= part 6: no timeout is long enough
        {"part": 5, "title": "A slip can wait in any queue",
         "chips": ["Queues in switches, hosts and TCP", "A timeout of 2d + r needs a d", "Real networks give no d"],
         "show": ["ivy", "leo", "machine", "rail", "clock", "belt"], "set": dict(START, rail={"orders": ["17"]}, belt={"items": ["peach", "peach", "sky"]}),
         "links": {I_L: "hide"},
         "beats": [
             {"say": "But 37 payments lost each answer and stay unknown. So how long must Ivy wait?",
              "voice": "But thirty-seven payments lost each answer and stay unknown. So how long must Ivy wait?",
              "mark": ["clock"]},
             {"say": "If each message crosses within d, and Leo answers within r, a timeout of two d plus r is exact. Real networks give no d.",
              "mark": ["clock"], "notes": [["top", "2d + r needs d", "plain"]]},
             {"say": "On the way, a slip waits in a queue, like this belt. In a switch, many machines send to one port, and a full queue drops the next packet.",
              "mark": ["belt"], "notes": [["top", "a queue in a switch", "plain"]]},
             {"say": "It also waits when each thread of Leo is busy. In a cloud, the hypervisor can give his processor to another customer.",
              "mark": ["leo"], "set": {"leo": {"sleep": True}}},
             {"say": "And TCP sends a lost packet again after 200 ms at least. So TCP turns a loss into a delay.",
              "voice": "And T C P sends a lost packet again after two hundred milliseconds at least. So T C P turns a loss into a delay.",
              "mark": ["belt"], "notes": [["top", "tcp_rto_min: 200 ms", "plain"]]},
         ]},
        {"part": 5, "title": "No timeout tells slow from gone",
         "chips": ["`DelayDemo`: nothing lost", "p99 2,329 ms, max 3,053 ms", "100 ms: 35 unknown, all charged"],
         "show": BASE, "set": dict(START, rail={"orders": ["17"]}),
         "code": {"title": "Output of DelayDemo", "lines": cut("run_delay box6",
             "p50 56 ms, p90 59 ms, p99 2329 ms,",
             "p99.9 2944 ms, max 3053 ms",
             "timeout     approved   unknown",
             "100 ms           965        35",
             "1000 ms          977        23",
             "5000 ms         1000         0")},
         "beats": [
             {"say": "Queues absorb the bursts of data, so each sender can share each link. The price is a delay with no fixed upper limit.",
              "mark": ["ivy", "leo"], "move": [[I_L, "slow", 0]]},
             {"say": "`DelayDemo` loses nothing, and 2% of packets wait up to 3,000 ms. Guess the p99 of a round trip.",
              "voice": "The delay demo loses nothing, and two percent of packets wait up to three thousand milliseconds. Guess the P ninety-nine of a round trip.",
              "mark": ["clock"], "move": [[I_L, "slow", 0], [I_L, "back", 600, "back"]]},
             {"say": "The p50 was 56 ms. The p99 was 2,329 ms, and the maximum 3,053 ms.",
              "voice": "The P fifty was fifty-six milliseconds. The P ninety-nine was two thousand three hundred twenty-nine, and the maximum was three thousand fifty-three.",
              "mark": ["clock"], "line": [0, 1]},
             {"say": "A 100 ms timeout left 35 payments unknown, and each of the 35 was charged.",
              "voice": "A timeout of one hundred milliseconds left thirty-five payments unknown, and each of the thirty-five was charged.",
              "mark": ["machine"], "line": [2, 3], "set": {"machine": {"cups": 2}},
              "notes": [["top", "35 unknown, all charged", "danger"]]},
             {"say": "Only 5,000 ms left none, because the model stops at 3,000. A real network has no cap, so call each silent payment unknown.",
              "voice": "Only five thousand milliseconds left none, because the model stops at three thousand. A real network has no cap, so call each silent payment unknown.",
              "mark": ["clock"], "line": [5], "notes": [["top", "a timeout means unknown", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["JDK and Gradle", "13 tests fail, then pass", "Virtual time: the same output"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task box1 box3 box5 box6 text run_stub",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.dist.l01.demo.SilenceDemoKt",
             "./gradlew :sim:demo -Pmain=sfz.dist.l01.demo.AuditDemoKt",
             "  -Pargs='retries'",
             "./gradlew :sim:demo -Pmain=sfz.dist.l01.demo.DelayDemoKt",
             "./gradlew :sim:test --tests 'sfz.dist.l01.*'",
             "13 tests completed, 13 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l01/Payments.kt",
             "# Write audit in Payments.kt (exercise 3).",
             "# Write PaymentServer.onRequest (exercise 1)",
             "# Write PaymentClient.authorize and onReply (exercise 2)",
             "# Run the tests until all 13 pass")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the three demos with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the three demos with Gradle.",
              "line": [0, 1, 2, 3, 4]},
             {"say": "The demos run in virtual time, so each run prints the same lines as on the test Mac.",
              "line": [1, 2, 3, 4]},
             {"say": "Then run the lab tests. On the test Mac, all 13 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all thirteen tests failed at first.",
              "line": [5, 6]},
             {"say": "In `Payments.kt`, write `audit` and the `onRequest` of the issuer. Then write `authorize` and `onReply` of the shop.",
              "voice": "In payments dot K T, write audit and the on request of the issuer. Then write authorize and on reply of the shop.",
              "line": [7, 8, 9, 10]},
             {"say": "Run the tests until all 13 pass, with the jqwik properties that try hundreds of seeds.",
              "voice": "Run the tests until all thirteen pass, with the J Q wick properties that try hundreds of seeds.",
              "line": [11]},
         ]},
        {"part": 5, "title": "The next morning, Ivy says slip 17",
         "chips": ["Unknown, not failed", "One key for each payment", "A timeout that says failed"],
         "show": BASE, "set": dict(START, rail={"orders": ["17"]}, machine={"cups": 1}),
         "code": {"title": "PaymentService.kt (a sketch)", "lines": cut("compare",
             "val key = order.paymentKey",
             "repeat(3) {",
             "  try {",
             "    return Status.Approved(issuer...",
             "  } catch (e: HttpTimeoutException) {",
             "    // unknown: the same key makes the next",
             "  }",
             "return Status.Pending")},
         "beats": [
             {"say": "The next morning, Ivy orders and waits. Silence again, so she says slip 17, and she pays one time.",
              "voice": "The next morning, Ivy orders and waits. Silence again, so she says slip seventeen, and she pays one time.",
              "mark": ["ivy"], "move": [[I_L, "msg", 0], [I_L, "back", 900, "back"]],
              "notes": [["top", "one latte, one charge", "mint"]]},
             {"say": "In your code, look for the catch of a timeout. If it returns failed for a call that moves money, that is the bug.",
              "mark": ["clock"], "line": [4], "notes": [["top", "which timeout says failed?", "sand"]]},
             {"say": "The fix takes the key of the order, and sends it with each of three tries.",
              "mark": ["ivy"], "line": [0, 1, 2, 3]},
             {"say": "After three timeouts, the payment waits as unknown. A later job settles it with the same key.",
              "mark": ["rail"], "line": [7], "notes": [["top", "a later job settles it", "mint"]]},
             {"say": "No answer is not no. Keep it as unknown, and keep the slip number.",
              "mark": ["rail"]},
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
            if re.search(r"\boh\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: 'oh' for zero")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string"}:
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
    out = ROOT / "content/story/dist-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
