#!/usr/bin/env python3
"""The story video of repl-06, "Local-first software and sync engines": writes content/story/repl-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl06_stage.py): the same restaurant, the
same two waiters, the same pads, kitchen rail and guests' table, and it plays alone.

The plan:
- The place: your dispute console for card disputes, told as a restaurant. Each support agent is a waiter with an order pad (the local copy), and the kitchen at the back is the server. The dispute is DSP-311.
- The people: Anna and Ben, two waiters (agent A and agent B) who serve the same dispute. The kitchen has no name.
- The stake: each click walks to the kitchen and shows after 150 ms. From 2 s to 12 s the train of Anna is in a tunnel, and three clicks spin for 5 s and then fail. Anna types them again.
- Steps 1 to 4 (part 1): the click that waits for the server; the tunnel and the three failed clicks; the pad shows each click in 16 ms and the queue is confirmed at 12,150 ms (SQLite, IndexedDB); a sync engine, local-first software (2019), one leader for each device, and the data must fit.
- Steps 5 to 10 (part 2): a mutation (addNote) runs at once on the pad and waits in a queue; Ben closes at 12 ms while Anna adds a note at 10 ms and a reason at 20 ms; the kitchen gives the close sync id 42, rejects the note, and gives the reason 43 (serverRun); a sequence diagram of the order; the rebase at 110 ms; Zero and PowerSync, and the cost: a guess until the server sees it.
- Steps 11 to 14 (part 3): two waiters type into one note, pay 40; the edit of Ben replayed as sent gives pay $4!0; transform moves the late insert from 6 to 7 (operational transformation) and the tie rule gives pay xy40; transformBoth, the order from a server, and one merge of 1 hour after a long split.
- Steps 15 to 18 (part 4): a serial number under each letter (1a to 6a, RGA, a text CRDT); 7a after 4a and 7b after 6a give pay $40! on both pads; the two rules (bigger id first, tombstones) in integrate; the cost: 17.0 bytes for each visible letter, Moby Dick in Automerge 2 and 3, and the limit: a fix of one typo can come two times.
- Step 19: how to do it on your computer: the demos, the lab tests, the two files, the measured result.
- Step 20: the return.
- The first fix that fails: the pad first and the kitchen later works for one value that wins, but for one shared note it fails: Anna replays the edit of Ben as sent and gets pay $4!0.
- The turn: move the position of a late edit (OT), or give each letter a permanent serial number and send "after this number" (a text CRDT). Both pads read pay $40!.
- The real thing: the output of OfflineDemo, RebaseDemo, OtDemo and RgaDemo, clientRun, serverRun and rebase of RebaseDemo, transform and transformBoth of Transform.kt, integrate and integrateDelete of RgaText.kt, a sequence diagram of server reconciliation, and the lab tests, in code panels.
- The cost or the limit: a change is a guess until the server sees it, and it can come back rejected; OT needs one order and a long split is slow; a CRDT keeps 17.0 bytes for each visible letter and promises agreement, not intent.
- The return: back at the restaurant, each click shows in 16 ms, the kitchen orders the choices, and the serial numbers merge the note. In your code, look for each business rule, and run it again in the server version of the mutation.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl06_stage import STAGE, pad, A_K, B_K, A_T, B_T   # noqa: E402
from flat import seq                                        # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/repl-06"
LESSON = json.loads((ROOT / "content/lessons/repl-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "offline": (LAB / "demo/kotlin/sfz/repl/l06/demo/OfflineDemo.kt").read_text(),
    "rebase": (LAB / "demo/kotlin/sfz/repl/l06/demo/RebaseDemo.kt").read_text(),
    "ot": (LAB / "demo/kotlin/sfz/repl/l06/demo/OtDemo.kt").read_text(),
    "rga": (LAB / "demo/kotlin/sfz/repl/l06/demo/RgaDemo.kt").read_text(),
    "transform": (LAB / "solution/kotlin/sfz/repl/l06/Transform.kt").read_text(),
    "rgatext": (LAB / "solution/kotlin/sfz/repl/l06/RgaText.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(_try_text(i) for i in range(len(LESSON["sections"])))
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the commands of this video: the lab task (lesson) and the reference run (measured, brief/gen/runs/repl-06)
    "task": "cd labs && ./gradlew :sim:test --tests 'sfz.repl.l06.*'\n"
            "./gradlew :sim:solutionTest --tests 'sfz.repl.l06.*'",
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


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


BASE = STAGE["steps"][0]["show"]
P0 = {"pa": pad("pay 40"), "pb": pad("pay 40"), "rail": {"orders": []}}
NO_TABLE = {A_T: "hide", B_T: "hide"}
NO_KITCHEN = {A_K: "hide", B_K: "hide"}
STOP = {"kind": "stop"}
R3 = ["42", STOP, "43"]

PARTIES = ["Anna", "Kitchen", "Ben"]
SEQ_SR = seq(PARTIES, [
    {"from": "Ben", "to": "Kitchen", "label": "close()"},
    {"from": "Kitchen", "to": "Kitchen", "label": "42: close"},
    {"from": "Anna", "to": "Kitchen", "label": "addNote"},
    {"from": "Kitchen", "to": "Kitchen", "label": "no: CLOSED"},
    {"from": "Anna", "to": "Kitchen", "label": "setReason"},
    {"from": "Kitchen", "to": "Kitchen", "label": "43: reason"},
    {"from": "Kitchen", "to": "Anna", "label": "42, 43; note rejected", "kind": "reply"},
    {"from": "Kitchen", "to": "Ben", "label": "42, 43", "kind": "reply"},
], label="Server reconciliation: the server orders the mutations, checks each one, then each app rebases")

SERVER_RUN = cut("rebase",
                 "private fun serverRun(d: Dispute, ...",
                 "  if (m.name == \"addNote\" &&",
                 "    d.status == \"CLOSED\") null",
                 "  else clientRun(d, m)")

STORY = {
    "slug": "repl-06", "lesson": "repl-06", "section": 0,
    "title": "A pad at each table, one kitchen, and letters with serial numbers",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a copy on the device
        {"part": 0, "title": "Each click walks to the kitchen and waits",
         "chips": ["Each click waits for the server", "150 ms for each click", "No network, no click"],
         "show": BASE, "set": P0, "links": NO_TABLE,
         "code": {"title": "Output of OfflineDemo", "lines": cut("run_OfflineDemo",
             "-- design 1: every click waits ...",
             "t=     0  open dispute DSP-311",
             "   ... on screen after 150 ms",
             "t=   800  set reason: not received",
             "   ... on screen after 150 ms")},
         "beats": [
             {"say": "Your support team works on card disputes. Picture it as a restaurant: Anna and Ben are two waiters.",
              "mark": ["anna", "ben"], "notes": [["left", "Anna: a waiter", "sand"], ["right", "Ben: a waiter", "sand"]]},
             {"say": "In the code, each waiter is a support agent, and the kitchen at the back is the server.",
              "mark": ["rail"], "notes": [["top", "the kitchen: the server", "sand"]]},
             {"say": "Anna opens the dispute DSP-311. Each click walks to the kitchen and back, and shows after 150 ms.",
              "voice": "Anna opens the dispute D S P three one one. Each click walks to the kitchen and back, and shows after one hundred fifty milliseconds.",
              "mark": ["anna"], "line": [1, 2], "move": [[A_K, "req", 0], [A_K, "back", 1400, "back"]],
              "notes": [["left", "150 ms for each click", "plain"]]},
             {"say": "Then she sets a reason. Again, the screen waits for the kitchen.",
              "mark": ["anna"], "line": [3, 4], "move": [[A_K, "req", 0], [A_K, "back", 1200, "back"]]},
         ]},
        {"part": 0, "title": "In the tunnel, three clicks fail",
         "chips": ["No network from 2 s to 12 s", "A spinner for 5 s, then an error", "Anna types three clicks again"],
         "show": BASE, "set": P0, "links": dict(NO_TABLE, **{A_K: "dashed"}),
         "code": {"title": "Output of OfflineDemo", "lines": cut("run_OfflineDemo",
             "t= 2,500  attach courier receipt",
             "  ... spinner for 5 s, then a network error",
             "t= 4,000  add note: customer called",
             "t= 9,000  set status: under review",
             "t=13,000  assign to team chargebacks",
             "  ... on screen after 150 ms")},
         "beats": [
             {"say": "Anna works on a laptop on a train. From 2 s to 12 s, the train is in a tunnel, and the network is gone.",
              "voice": "Anna works on a laptop on a train. From two seconds to twelve seconds, the train is in a tunnel, and the network is gone.",
              "mark": ["rail"], "notes": [["top", "no network for 10 s", "danger"]]},
             {"say": "Make a guess: what occurs to the three clicks in the tunnel?",
              "mark": ["anna"]},
             {"say": "Each click shows a spinner for 5 s, and then a network error.",
              "voice": "Each click shows a spinner for five seconds, and then a network error.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "notes": [["left", "a spinner, then an error", "danger"]]},
             {"say": "Anna must type the three clicks again. Only the click at 13 s, after the tunnel, works.",
              "voice": "Anna must type the three clicks again. Only the click at thirteen seconds, after the tunnel, works.",
              "mark": ["anna"], "line": [4, 5], "links": {A_K: "solid"}, "move": [[A_K, "req", 0], [A_K, "back", 1200, "back"]]},
         ]},
        {"part": 0, "title": "The pad shows each click in 16 ms",
         "chips": ["A local copy on the device", "16 ms, then a queue", "The queue waits for the network"],
         "show": BASE, "set": P0, "links": dict(NO_TABLE, **{A_K: "dashed"}),
         "code": {"title": "Output of OfflineDemo", "lines": cut("run_OfflineDemo",
             "-- design 2: local replica plus ...",
             "t= 2,500  attach courier receipt",
             "  ...after 16 ms, queued (1 waiting)",
             "t= 9,000  set status: under review",
             "  ...after 16 ms, queued (3 waiting)",
             "t=12,000  network back: 3 queued changes ...",
             "  ...uploaded, confirmed at t=12,150")},
         "beats": [
             {"say": "So Anna writes each click on her pad first. In the code, the pad is a local copy of the data.",
              "mark": ["pa"], "line": [0], "notes": [["left", "the pad: a local copy", "sand"]]},
             {"say": "Each click shows after 16 ms, one frame at 60 hertz. The screen never waits for the kitchen.",
              "voice": "Each click shows after sixteen milliseconds, one frame at sixty hertz. The screen never waits for the kitchen.",
              "mark": ["pa"], "line": [2], "notes": [["left", "16 ms: one frame", "mint"]]},
             {"say": "In the tunnel, the three clicks wait in a queue on the pad.",
              "mark": ["pa"], "line": [1, 2, 3, 4], "set": {"pa": pad("pay 40", "+ 3 clicks")},
              "notes": [["left", "3 clicks in a queue", "plain"]]},
             {"say": "At 12,000 ms, the network comes back. The kitchen confirms the three clicks at 12,150 ms.",
              "voice": "At twelve thousand milliseconds, the network comes back. The kitchen confirms the three clicks at twelve thousand one hundred fifty milliseconds.",
              "mark": ["rail"], "line": [5, 6], "links": {A_K: "solid"}, "set": {"pa": pad("pay 40", "+ 3 clicks")},
              "move": [[A_K, "req", 0], [A_K, "back", 1600, "back"]], "notes": [["top", "confirmed at 12,150 ms", "mint"]]},
             {"say": "On a phone, the local copy is often SQLite. In a browser, it is IndexedDB.",
              "voice": "On a phone, the local copy is often S Q Lite. In a browser, it is indexed D B.",
              "mark": ["pa"], "links": {A_K: "solid"}, "set": {"pa": pad("pay 40", "+ 3 clicks")},
              "notes": [["left", "SQLite or IndexedDB", "plain"]]},
         ]},
        {"part": 0, "title": "Each pad is now a leader",
         "chips": ["A sync engine: device and server", "Local-first software, 2019", "Two agents change one dispute"],
         "show": BASE, "set": P0, "links": NO_TABLE,
         "beats": [
             {"say": "A sync engine moves the changes. It is a library on the device and a service on the server.",
              "mark": ["rail"], "notes": [["top", "a sync engine", "sand"]]},
             {"say": "It sends local changes up, and the changes of other people down. Offline is then only a late sync.",
              "mark": ["rail"], "move": [[A_K, "req", 0], [B_K, "back", 1300, "back"]]},
             {"say": "Each device now takes writes. So this is multi-leader replication, with one leader for each device.",
              "mark": ["pa", "pb"], "notes": [["top", "one leader per device", "plain"]]},
             {"say": "In 2019, Martin Kleppmann and three colleagues called this style local-first software. Their first ideal is no spinners.",
              "voice": "In twenty nineteen, Martin Kleppmann and three colleagues called this style local-first software. Their first ideal is no spinners.",
              "mark": ["pa"], "notes": [["top", "local-first software", "sand"]]},
             {"say": "Two limits come with it. The data must fit on the device, and two agents can change one dispute.",
              "mark": ["pb"], "notes": [["right", "two writers, one dispute", "danger"]]},
         ]},
        # ================= part 2: the server orders the writes, then a rebase
        {"part": 1, "title": "Each click is a named mutation",
         "chips": ["`addNote(dispute, text)`", "Runs on the pad at once", "A guess until the kitchen answers"],
         "show": BASE, "set": P0, "links": NO_TABLE,
         "code": {"title": "RebaseDemo.kt, the client", "lines": cut("rebase",
             "\"addNote\" -> d.copy(notes = d.notes + m.arg)",
             "\"setReason\" -> d.copy(reason = m.arg)",
             "\"close\" -> d.copy(status = \"CLOSED\")",
             "fun click(t: Int, m: Mutation) {",
             "  pending += m",
             "val view get() = pending.fold(",
             "  confirmed, ::clientRun)")},
         "beats": [
             {"say": "Ben opens the same dispute on his laptop. Who decides the order of two writes that miss each other?",
              "mark": ["ben"], "move": [[B_K, "req", 0]]},
             {"say": "The kitchen decides. Each click goes to it as a mutation: a named action with arguments, such as `addNote`.",
              "voice": "The kitchen decides. Each click goes to it as a mutation: a named action with arguments, such as add note.",
              "mark": ["rail"], "line": [0, 1, 2], "notes": [["top", "a mutation: a named action", "sand"]]},
             {"say": "The pad runs the mutation at once, with no checks, and keeps it in a queue.",
              "mark": ["pa"], "line": [3, 4], "set": {"pa": pad("pay 40", "+ note")}},
             {"say": "The screen shows the queue on top of the last answer of the kitchen. Such a change is optimistic.",
              "mark": ["pa"], "line": [5, 6], "set": {"pa": pad("pay 40", "+ note")},
              "notes": [["left", "an optimistic change", "sand"]]},
         ]},
        {"part": 1, "title": "Ben closes, and Anna adds a note",
         "chips": ["Two agents, one dispute", "Note at 10 ms, close at 12 ms", "Each pad shows its own guess"],
         "show": BASE, "set": P0, "links": NO_TABLE,
         "code": {"title": "Output of RebaseDemo", "lines": cut("run_RebaseDemo",
             "t=10   agent A clicks addNote(customer ...",
             "  ...sees status=OPEN",
             "t=12   agent B clicks close()",
             "  ...sees status=CLOSED reason=- notes=[]",
             "t=20   agent A clicks setReason(not ...",
             "  ...(pending 2)")},
         "beats": [
             {"say": "At 10 ms, Anna adds a note: the customer called.",
              "voice": "At ten milliseconds, Anna adds a note: the customer called.",
              "mark": ["anna"], "line": [0, 1], "set": {"pa": pad("pay 40", "+ note")}, "move": [[A_K, "req", 0]]},
             {"say": "At 12 ms, Ben closes the dispute. Anna does not know.",
              "voice": "At twelve milliseconds, Ben closes the dispute. Anna does not know.",
              "mark": ["ben"], "line": [2, 3], "set": {"pa": pad("pay 40", "+ note"), "pb": pad("pay 40", "closed")},
              "move": [[B_K, "req", 0]], "notes": [["right", "closed at 12 ms", "plain"]]},
             {"say": "At 20 ms, Anna sets a reason. Her pad shows an open dispute with a note and a reason.",
              "voice": "At twenty milliseconds, Anna sets a reason. Her pad shows an open dispute with a note and a reason.",
              "mark": ["pa"], "line": [4, 5], "set": {"pa": pad("pay 40", "+ note", "+ reason"), "pb": pad("pay 40", "closed")},
              "move": [[A_K, "req", 0]], "notes": [["left", "2 changes in the queue", "plain"]]},
             {"say": "Make a guess: what does Anna see after the kitchen answers?",
              "mark": ["pa"], "set": {"pa": pad("pay 40", "+ note", "+ reason"), "pb": pad("pay 40", "closed")}},
         ]},
        {"part": 1, "title": "The kitchen says no to the note",
         "chips": ["`serverRun`: one rule more", "Close 42, note rejected, reason 43", "A closed dispute takes no note"],
         "show": BASE, "set": dict(P0, pa=pad("pay 40", "+ note", "+ reason"), pb=pad("pay 40", "closed")), "links": NO_TABLE,
         "code": {"title": "RebaseDemo.kt, the server", "lines": SERVER_RUN + cut("run_RebaseDemo",
             "...server applies b1 close as sync id 42",
             "...server rejects a1 addNote",
             "...server applies a2 setReason as sync id 43")},
         "beats": [
             {"say": "The close of Ben reaches the kitchen first. The kitchen pins it as ticket 42.",
              "voice": "The close of Ben reaches the kitchen first. The kitchen pins it as ticket forty-two.",
              "mark": ["rail"], "line": [4], "set": {"rail": {"orders": ["42"]}}, "move": [[B_K, "req", 0]],
              "notes": [["top", "ticket 42: the close", "plain"]]},
             {"say": "Then the note of Anna arrives. A closed dispute takes no note, so the kitchen says no.",
              "mark": ["rail"], "line": [5], "set": {"rail": {"orders": ["42", STOP]}}, "move": [[A_K, "req", 0]],
              "notes": [["top", "the note: rejected", "danger"]]},
             {"say": "The reason of Anna is fine, so it becomes ticket 43.",
              "voice": "The reason of Anna is fine, so it becomes ticket forty-three.",
              "mark": ["rail"], "line": [6], "set": {"rail": {"orders": R3}}, "move": [[A_K, "req", 0]],
              "notes": [["top", "ticket 43: the reason", "plain"]]},
             {"say": "In the code, each ticket number is a sync id. The kitchen version of a mutation has one rule more.",
              "mark": ["rail"], "line": [0, 1, 2, 3], "set": {"rail": {"orders": R3}},
              "notes": [["top", "ticket number: the sync id", "sand"]]},
         ]},
        {"part": 1, "title": "One place orders the writes, one by one",
         "chips": ["The server is the one leader", "Each check runs one time", "One place must see each write"],
         "flat": {"svg": SEQ_SR},
         "beats": [
             {"say": "Here is the order at the kitchen, from top to bottom. The close of Ben comes first, and it gets sync id 42.",
              "voice": "Here is the order at the kitchen, from top to bottom. The close of Ben comes first, and it gets sync id forty-two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The note of Anna comes next. The dispute is closed, so the kitchen rejects the note.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "The reason comes last, and it gets sync id 43.",
              "voice": "The reason comes last, and it gets sync id forty-three.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Then the kitchen sends its new state to the two pads.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "Nothing needed a merge: the rule ran one time, at one place in the order. This scheme is server reconciliation.",
              "n": 8, "hi": ["m1", "m3", "m5"]},
         ]},
        {"part": 1, "title": "At 110 ms, the pad rebases",
         "chips": ["Drop the guesses, take the server state", "The note comes off", "A rejected change comes off"],
         "show": BASE, "set": dict(P0, pa=pad("+ note", "+ reason", "damaged"), pb=pad("pay 40", "closed"), rail={"orders": R3}),
         "links": NO_TABLE,
         "code": {"title": "RebaseDemo.kt and its output", "lines": cut("rebase run_RebaseDemo",
             "fun rebase(t: Int, state: Dispute, ...",
             "  pending.removeAll { it.id in decided }",
             "  confirmed = state",
             "  syncId = id",
             "t=95   agent A clicks setReason(damaged)",
             "t=110  agent A a1 was rejected ...",
             "t=110  agent A rebases on sync id 43, ...",
             "  ...reason=damaged notes=[]")},
         "beats": [
             {"say": "At 95 ms, before the answer arrives, Anna sets a new reason: damaged.",
              "voice": "At ninety-five milliseconds, before the answer arrives, Anna sets a new reason: damaged.",
              "mark": ["pa"], "line": [4], "notes": [["left", "3 changes in the queue", "plain"]]},
             {"say": "At 110 ms, the answer reaches Anna. Her pad drops its guesses and takes the state of the kitchen.",
              "voice": "At one hundred ten milliseconds, the answer reaches Anna. Her pad drops its guesses and takes the state of the kitchen.",
              "mark": ["pa"], "line": [0, 1, 2, 3], "move": [[A_K, "back", 0, "back"], [B_K, "back", 200, "back"]]},
             {"say": "The note comes off the pad, and Anna sees why. Then the pad runs the reason damaged again.",
              "mark": ["pa"], "line": [5, 6, 7], "set": {"pa": pad("closed", "damaged")},
              "notes": [["left", "the note comes off", "mint"]]},
             {"say": "That second run is a rebase. A mutation that the kitchen rejects leaves the queue.",
              "mark": ["pa"], "set": {"pa": pad("closed", "damaged")}, "notes": [["left", "this is a rebase", "sand"]]},
         ]},
        {"part": 1, "title": "Real sync engines work the same way",
         "chips": ["Zero and PowerSync", "The server runs the rule", "Hours offline: hours of guesses"],
         "show": BASE, "set": dict(P0, pa=pad("closed", "damaged"), pb=pad("pay 40", "closed"), rail={"orders": R3}),
         "links": NO_TABLE,
         "beats": [
             {"say": "Real products work this way. In Zero, a mutator runs first on the client.",
              "mark": ["pa"], "notes": [["left", "Zero: client first", "plain"]]},
             {"say": "Then the server runs its own version, in a transaction against Postgres.",
              "mark": ["rail"], "move": [[A_K, "req", 0], [A_K, "back", 1300, "back"]], "notes": [["top", "then the server version", "plain"]]},
             {"say": "In PowerSync, a local write goes to SQLite and to an upload queue. Your function `uploadData` sends the queue to your server.",
              "voice": "In PowerSync, a local write goes to S Q Lite and to an upload queue. Your function upload data sends the queue to your server.",
              "mark": ["pb"], "move": [[B_K, "req", 0]], "notes": [["right", "PowerSync: an upload queue", "plain"]]},
             {"say": "The cost: a change is not final until the server sees it. Two hours offline are two hours of guesses.",
              "mark": ["pa"], "notes": [["left", "a guess until the kitchen", "danger"]]},
             {"say": "That suits a status or a reason, where one value must win. But now Anna and Ben type into one note.",
              "mark": ["anna", "ben"]},
         ]},
        # ================= part 3: operational transformation
        {"part": 2, "title": "Two waiters type into one note",
         "chips": ["Insert a character at a position", "`$` at 4, `!` at 6", "A whole version is wrong for text"],
         "show": BASE, "set": P0, "links": NO_KITCHEN,
         "code": {"title": "OtDemo.kt", "lines": cut("ot",
             "private data class OtIns(val index: Int, ...",
             "val base = \"pay 40\"",
             "val dollar = OtIns(4, '$', \"a\")",
             "val bang = OtIns(6, '!', \"b\")",
             "show(base, dollar, bang)",
             "show(base, bang, dollar)")},
         "beats": [
             {"say": "The dispute has a note: `pay 40`. Anna and Ben edit the note at the same time.",
              "voice": "The dispute has a note: pay forty. Anna and Ben edit the note at the same time.",
              "mark": ["pa", "pb"], "line": [1]},
             {"say": "A rebase keeps one whole mutation. But each agent expects that their own characters stay.",
              "mark": ["table"]},
             {"say": "So each edit travels as insert this character at this position. The first position is zero.",
              "mark": ["table"], "line": [0]},
             {"say": "Anna types a dollar sign at position 4. Ben types an exclamation mark at position 6.",
              "voice": "Anna types a dollar sign at position four. Ben types an exclamation mark at position six.",
              "mark": ["anna", "ben"], "line": [2, 3], "set": {"pa": pad("pay $40"), "pb": pad("pay 40!")},
              "move": [[A_T, "msg", 0], [B_T, "msg", 0]],
              "notes": [["left", "insert '$' at 4", "plain"], ["right", "insert '!' at 6", "plain"]]},
             {"say": "Each pad applies its own edit, then the edit of the other. Make a guess: what does Anna read?",
              "mark": ["pa"], "line": [4, 5], "set": {"pa": pad("pay $40"), "pb": pad("pay 40!")},
              "move": [[B_T, "msg", 0, "back"], [A_T, "msg", 0, "back"]]},
         ]},
        {"part": 2, "title": "Replayed as sent, the mark lands wrong",
         "chips": ["Replay `insert '!' at 6`", "Anna: `pay $4!0`", "Two pads, two notes"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40"), pb=pad("pay 40!")), "links": NO_KITCHEN,
         "code": {"title": "Output of OtDemo", "lines": cut("run_OtDemo",
             "site a: \"pay 40\" -> insert '$' at 4 ...",
             "    receives insert '!' at 6",
             "    replayed as sent:  \"pay $4!0\"",
             "site b: \"pay 40\" -> insert '!' at 6 ...",
             "    replayed as sent:  \"pay $40!\"")},
         "beats": [
             {"say": "Ben's pad reads `pay $40!`. That is correct.",
              "voice": "Ben's pad reads pay, dollar sign, forty, exclamation mark. That is correct.",
              "mark": ["pb"], "line": [3, 4], "set": {"pb": pad("pay $40!")}, "notes": [["right", "pay $40!", "mint"]]},
             {"say": "Anna replays the edit of Ben as sent, and her pad reads `pay $4!0`.",
              "voice": "Anna replays the edit of Ben as sent, and the exclamation mark lands between the four and the zero.",
              "mark": ["pa"], "line": [0, 1, 2], "set": {"pa": pad("pay $4!0"), "pb": pad("pay $40!")},
              "notes": [["left", "pay $4!0", "danger"], ["right", "pay $40!", "mint"]]},
             {"say": "Position 6 meant after the zero, in the text of Ben. On the pad of Anna, one character came in front of that place.",
              "voice": "Position six meant after the zero, in the text of Ben. On the pad of Anna, one character came in front of that place.",
              "mark": ["pa"], "set": {"pa": pad("pay $4!0"), "pb": pad("pay $40!")}},
             {"say": "The two pads now show two different notes. The pad first and the kitchen later does not fix this.",
              "mark": ["pa", "pb"], "set": {"pa": pad("pay $4!0"), "pb": pad("pay $40!")},
              "notes": [["top", "two pads, two notes", "danger"]]},
         ]},
        {"part": 2, "title": "Move the late edit by one",
         "chips": ["`transform`: add one", "`!` moves from 6 to 7", "Two tie rules give two notes"],
         "show": BASE, "set": dict(P0, pa=pad("pay $4!0"), pb=pad("pay $40!")), "links": NO_KITCHEN,
         "code": {"title": "Transform.kt, and the output", "lines": cut("transform run_OtDemo",
             "fun transform(op: Insert, against: Insert)",
             "val landedBefore = against.index < op.index",
             "  || (against.index == op.index",
             "  && against.site < op.site)",
             "return if (landedBefore)",
             "  op.copy(index = op.index + 1) else op",
             "transformed to insert '!' at 7: \"pay $40!\"",
             "site a: \"pay xy40\"   site b: \"pay xy40\"")},
         "beats": [
             {"say": "The fix changes the position of the late edit before the pad applies it.",
              "mark": ["pa"], "line": [0]},
             {"say": "The dollar sign of Anna landed before position 6. So Anna adds one, and the mark moves from 6 to 7.",
              "voice": "The dollar sign of Anna landed before position six. So Anna adds one, and the mark moves from six to seven.",
              "mark": ["pa"], "line": [1, 4, 5], "set": {"pa": pad("pay $40!"), "pb": pad("pay $40!")},
              "notes": [["left", "'!' from 6 to 7", "mint"]]},
             {"say": "Now both pads read `pay $40!`. This fix is operational transformation, or OT.",
              "voice": "Now both pads read the same note. This fix is operational transformation, or O T.",
              "mark": ["pa", "pb"], "line": [6], "set": {"pa": pad("pay $40!"), "pb": pad("pay $40!")},
              "notes": [["top", "operational transformation (OT)", "sand"]]},
             {"say": "Two inserts at one position need one tie rule on each site: the smaller site name goes first.",
              "mark": ["anna", "ben"], "line": [2, 3], "set": {"pa": pad("pay $40!"), "pb": pad("pay $40!")}},
             {"say": "With `x` and `y` at position 4, both pads read `pay xy40`.",
              "voice": "With an X and a Y at position four, both pads read pay X Y forty.",
              "mark": ["pa", "pb"], "line": [7], "set": {"pa": pad("pay xy40"), "pb": pad("pay xy40")},
              "move": [[A_T, "msg", 0], [B_T, "msg", 0]]},
         ]},
        {"part": 2, "title": "OT needs one order, and long splits hurt",
         "chips": ["`transformBoth`: the grid", "The order comes from a server", "A long split: 1 hour"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40!"), pb=pad("pay $40!")), "links": NO_TABLE,
         "code": {"title": "Transform.kt", "lines": cut("transform",
             "fun transformBoth(a: List<Insert>, ...",
             "for (op in a) {",
             "  for (other in rest) {",
             "    val movedNext = transform(moved, other)",
             "    next += transform(other, moved)",
             "    moved = movedNext",
             "  }")},
         "beats": [
             {"say": "With many edits on the way, each edit must change against each edit that it did not see.",
              "mark": ["pa", "pb"], "line": [1, 2, 3, 4, 5]},
             {"say": "Most OT systems get that order from a server. In the story, the kitchen gives the order again.",
              "voice": "Most O T systems get that order from a server. In the story, the kitchen gives the order again.",
              "mark": ["rail"], "move": [[A_K, "req", 0], [B_K, "req", 300], [A_K, "back", 1400, "back"], [B_K, "back", 1700, "back"]]},
             {"say": "The server gets each edit with the last version that the sender saw. The lab calls this grid `transformBoth`.",
              "voice": "The server gets each edit with the last version that the sender saw. The lab calls this grid transform both.",
              "mark": ["rail"], "line": [0, 3, 4], "notes": [["top", "the grid: transformBoth", "plain"]]},
             {"say": "OT keeps no extra data for each character. Its weak case is a long split: two copies, edited apart for days.",
              "voice": "O T keeps no extra data for each character. Its weak case is a long split: two copies, edited apart for days.",
              "mark": ["pa", "pb"], "notes": [["top", "no extra data", "mint"]]},
             {"say": "In the Eg-walker paper, one such merge took 1 hour. Can the pads merge with no kitchen?",
              "voice": "In the egg walker paper, one such merge took one hour. Can the pads merge with no kitchen?",
              "mark": ["rail"], "notes": [["top", "one merge: 1 hour", "danger"]]},
         ]},
        # ================= part 4: a text CRDT names each character
        {"part": 3, "title": "A serial number under each letter",
         "chips": ["An id: a counter and a site", "`1a` to `6a`", "Each letter keeps its id forever"],
         "show": BASE, "set": dict(P0, pa=pad("pay 40", "1a to 6a"), pb=pad("pay 40", "1a to 6a")), "links": NO_KITCHEN,
         "code": {"title": "RgaText.kt, and RgaDemo", "lines": cut("rgatext run_RgaDemo",
             "data class CharId(val counter: Int,",
             "    val site: String)",
             "Op.Ins(CharId(++counter, site), ...",
             "counter = maxOf(counter, next.id.counter)",
             "both sites: p:1a a:2a y:3a  :4a 4:5a 0:6a")},
         "beats": [
             {"say": "Now each pad writes a serial number under each letter, when a person types it. The number never changes.",
              "mark": ["pa"], "notes": [["left", "a number under each letter", "sand"]]},
             {"say": "Anna typed `pay 40`, so the letters get the numbers `1a` to `6a`.",
              "voice": "Anna typed pay forty, so the letters get the numbers one A to six A.",
              "mark": ["pa"], "line": [4], "notes": [["left", "1a to 6a", "plain"]]},
             {"say": "Each number is a counter and a site name. A pad counts one more than the highest counter that it saw.",
              "mark": ["pb"], "line": [0, 1, 2, 3], "notes": [["top", "a counter and a site", "sand"]]},
             {"say": "So a later letter always gets a bigger counter. In the code, this structure is a text CRDT.",
              "voice": "So a later letter always gets a bigger counter. In the code, this structure is a text C R D T.",
              "mark": ["pa", "pb"], "line": [2, 3]},
             {"say": "CRDT means conflict-free replicated data type: copies take edits apart and still merge to one result. The lab version is RGA.",
              "voice": "C R D T means conflict-free replicated data type: copies take edits apart and still merge to one result. The lab version is R G A.",
              "mark": ["pa", "pb"], "notes": [["top", "the lab CRDT: RGA", "sand"]]},
         ]},
        {"part": 3, "title": "Each edit names a letter, not a position",
         "chips": ["`7a` after `4a`, `7b` after `6a`", "Both pads: `pay $40!`", "Each id stays in the data"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40", "1a to 7a"), pb=pad("pay 40!", "1a to 7b")), "links": NO_KITCHEN,
         "code": {"title": "Output of RgaDemo", "lines": cut("run_RgaDemo",
             "a sends insert '$' named 7a after 4a",
             "b sends insert '!' named 7b after 6a",
             "site a: \"pay $40!\"   site b: \"pay $40!\"",
             "ids now: p:1a a:2a y:3a  :4a $:7a 4:5a ...",
             "  ...0:6a !:7b")},
         "beats": [
             {"say": "Anna sends the dollar sign as `7a` after `4a`, the space.",
              "voice": "Anna sends the dollar sign as seven A after four A, the space.",
              "mark": ["anna"], "line": [0], "move": [[A_T, "msg", 0]], "notes": [["left", "7a after 4a", "plain"]]},
             {"say": "Ben sends the exclamation mark as `7b` after `6a`, the zero.",
              "voice": "Ben sends the exclamation mark as seven B after six A, the zero.",
              "mark": ["ben"], "line": [1], "move": [[B_T, "msg", 0]], "notes": [["right", "7b after 6a", "plain"]]},
             {"say": "Neither edit names a position. Make a guess: what do the two pads read?",
              "mark": ["pa", "pb"]},
             {"say": "Both pads read `pay $40!`, with no transform and no kitchen.",
              "voice": "Both pads read pay, dollar sign, forty, exclamation mark, with no transform and no kitchen.",
              "mark": ["pa", "pb"], "line": [2], "set": {"pa": pad("pay $40!", "1a to 7b"), "pb": pad("pay $40!", "1a to 7b")},
              "move": [[B_T, "msg", 0, "back"], [A_T, "msg", 0, "back"]], "notes": [["top", "both pads: pay $40!", "mint"]]},
             {"say": "In the merged list, the dollar sign hangs on `4a`, and the mark hangs on `6a`.",
              "voice": "In the merged list, the dollar sign hangs on four A, and the mark hangs on six A.",
              "mark": ["pa"], "line": [3, 4], "set": {"pa": pad("pay $40!", "1a to 7b"), "pb": pad("pay $40!", "1a to 7b")}},
         ]},
        {"part": 3, "title": "Two rules let edits arrive in any order",
         "chips": ["Bigger id first", "An insert waits for its letter", "Tombstones never leave"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40!", "1a to 7b"), pb=pad("pay $40!", "1a to 7b")), "links": NO_KITCHEN,
         "code": {"title": "RgaText.kt", "lines": cut("rgatext",
             "fun integrate(op: Op.Ins) {",
             "  if (has(op.id)) return",
             "  var at = if (op.after == null) 0",
             "    else nodes.indexOfFirst {",
             "      it.id == op.after } + 1",
             "  while (at < nodes.size &&",
             "    nodes[at].id > op.id) at++",
             "  nodes.add(at, Node(op.id, op.char))")},
         "beats": [
             {"say": "Rule one: when two inserts name the same letter, the bigger id goes first, on each pad.",
              "mark": ["pa", "pb"], "line": [5, 6], "notes": [["top", "rule 1: bigger id first", "plain"]]},
             {"say": "The code finds the named letter, skips each node with a bigger id, and inserts the new letter there.",
              "mark": ["pa"], "line": [2, 3, 4, 5, 6, 7]},
             {"say": "Rule two: a delete only marks its letter as gone. That mark is a tombstone.",
              "mark": ["pb"], "notes": [["top", "rule 2: a tombstone", "sand"]]},
             {"say": "The tombstone stays, because an insert from another pad can still name that letter.",
              "mark": ["pb"], "move": [[A_T, "msg", 0], [B_T, "msg", 900, "back"]]},
             {"say": "So the edits can arrive in any order. The first line also skips an edit that arrives two times.",
              "mark": ["pa", "pb"], "line": [1], "notes": [["top", "any order, no repeats", "mint"]]},
         ]},
        {"part": 3, "title": "The serial numbers cost 17 bytes a letter",
         "chips": ["10,000 random edits", "3,932 tombstones stay", "17.0 bytes for each letter"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40!", "1a to 7b"), pb=pad("pay $40!", "1a to 7b")), "links": NO_KITCHEN,
         "code": {"title": "RgaText.kt, and RgaDemo", "lines": cut("rgatext run_RgaDemo",
             "10,000 random edits: 6068 inserts, ...",
             "visible characters: 2136   nodes kept: 6068",
             "...tombstones: 3932",
             "metadata: 36408 bytes, 17.0 bytes per ...",
             "  ...visible character (plain text: 0)",
             "fun integrateDelete(op: Op.Del) {",
             "  nodes.first { it.id == op.id }",
             "    .deleted = true")},
         "beats": [
             {"say": "The price is data that only grows. Make a guess: how many bytes does each visible letter cost?",
              "mark": ["pa"]},
             {"say": "In the demo, 10,000 edits kept 6,068 nodes, for 2,136 visible letters. Of them, 3,932 were tombstones.",
              "voice": "In the demo, ten thousand edits kept six thousand sixty-eight nodes, for two thousand one hundred thirty-six visible letters. Of them, three thousand nine hundred thirty-two were tombstones.",
              "mark": ["pb"], "line": [0, 1, 2, 5, 6, 7], "notes": [["top", "3,932 tombstones stay", "danger"]]},
             {"say": "At 6 bytes for each node, that is 17.0 bytes for each visible letter. A plain string needs 0.",
              "voice": "At six bytes for each node, that is seventeen point zero bytes for each visible letter. A plain string needs zero.",
              "mark": ["pa"], "line": [3, 4], "notes": [["top", "17.0 bytes per letter", "danger"]]},
             {"say": "Real libraries keep more. A paste of Moby Dick took 700 MB in Automerge 2, and 1.3 MB in Automerge 3.",
              "voice": "Real libraries keep more. A paste of Moby Dick took seven hundred megabytes in Automerge two, and one point three megabytes in Automerge three.",
              "mark": ["pb"], "notes": [["right", "Automerge 3: 1.3 MB", "plain"]]},
             {"say": "And a CRDT promises that the copies agree, not that the result is what a person meant. Two agents who fix one typo can get the fix two times.",
              "voice": "And a C R D T promises that the copies agree, not that the result is what a person meant. Two agents who fix one typo can get the fix two times.",
              "mark": ["pa", "pb"], "notes": [["top", "agreement, not intent", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "10 tests fail, then pass", "Each test fails at first"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.repl.l06.demo.RebaseDemoKt",
             "./gradlew :sim:demo -Pmain=sfz.repl.l06.demo.OtDemoKt",
             "./gradlew :sim:demo -Pmain=sfz.repl.l06.demo.RgaDemoKt",
             "./gradlew :sim:test --tests 'sfz.repl.l06.*'",
             "10 tests completed, 10 failed",
             "sim/src/main/kotlin/sfz/repl/l06/Transform.kt",
             "sim/src/main/kotlin/sfz/repl/l06/RgaText.kt",
             "./gradlew :sim:solutionTest --tests 'sfz.repl.l06.*'",
             "...an edit that arrives twice is applied once() PASSED",
             "BUILD SUCCESSFUL in 49s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the demos with the demo task of Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the demos with the demo task of Gradle.",
              "line": [0, 1, 2, 3]},
             {"say": "Then run the lab tests, with no Docker. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests, with no Docker. On the test Mac, all ten tests failed at first.",
              "line": [4, 5]},
             {"say": "Write `transform` in `Transform.kt`. Then write `integrate` and `integrateDelete` in `RgaText.kt`.",
              "voice": "Write transform in transform dot K T. Then write integrate and integrate delete in R G A text dot K T.",
              "line": [6, 7]},
             {"say": "With the reference answer, all 10 tests passed in 49 seconds.",
              "voice": "With the reference answer, all ten tests passed in forty-nine seconds.",
              "line": [8, 9, 10]},
         ]},
        {"part": 3, "title": "Back at the restaurant, no click waits",
         "chips": ["The pad first, the kitchen later", "One winner, or a merge", "A rule only on the device"],
         "show": BASE, "set": dict(P0, pa=pad("pay $40!", "1a to 7b"), pb=pad("pay $40!", "1a to 7b"), rail={"orders": R3}),
         "code": {"title": "RebaseDemo.kt, the server", "lines": SERVER_RUN},
         "beats": [
             {"say": "Back at the restaurant. Anna writes on her pad, and each click shows in 16 ms, also in the tunnel.",
              "voice": "Back at the restaurant. Anna writes on her pad, and each click shows in sixteen milliseconds, also in the tunnel.",
              "mark": ["pa"], "notes": [["left", "each click: 16 ms", "mint"]]},
             {"say": "The kitchen orders the choices, such as a status or a reason. One value wins, and the pad rebases.",
              "mark": ["rail"], "move": [[A_K, "req", 0], [B_K, "req", 300], [A_K, "back", 1400, "back"], [B_K, "back", 1700, "back"]],
              "notes": [["top", "choices: the kitchen orders", "plain"]]},
             {"say": "For a shared note, the serial numbers merge the edits, with no kitchen.",
              "mark": ["pa", "pb"], "move": [[A_T, "msg", 0], [B_T, "msg", 0]], "notes": [["top", "a shared note: a merge", "plain"]]},
             {"say": "In your code, look for each business rule, such as no note on a closed dispute. Run it again in the server version of the mutation.",
              "mark": ["rail"], "line": [1, 2], "notes": [["top", "each rule on the server", "mint"]]},
             {"say": "There the order is final. And show the user each mutation that the server rejects.",
              "mark": ["anna"], "line": [0, 3], "notes": [["left", "show each rejected change", "mint"]]},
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
            if re.search(r"[$!]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a symbol in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "pending"}:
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
    out = ROOT / "content/story/repl-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
