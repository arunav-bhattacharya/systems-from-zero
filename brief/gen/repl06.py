"""Lesson repl-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl06.py

The running example: a support agent edits the dispute DSP-311 in a dispute console, on a laptop on a train, and two
agents type into one note of the dispute. The data of the demos and the lab (labs/sim/src/*/kotlin/sfz/repl/l06). Each
number and each output in the text comes from a run on the test Mac or from a source that the text names. The runs are
listed in brief/retrofit/repl-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def kt_fun(path, name):
    """One top-level function of a Kotlin file, with its KDoc, read from disk."""
    lines = read(path).splitlines()
    start = next(i for i, l in enumerate(lines) if l.lstrip().startswith(f"fun {name}("))
    while start > 0 and lines[start - 1].strip().startswith(("/**", "*", "*/")):
        start -= 1
    end = next(i for i in range(start, len(lines)) if lines[i].rstrip() in ("}", "    }"))
    return {"lang": "kotlin", "title": f"{name} (the answer)", "src": "\n".join(lines[start:end + 1]) + "\n"}


D = f"{lab}/demo/kotlin/sfz/repl/l06/demo"
SOL = f"{lab}/solution/kotlin/sfz/repl/l06"

# ------------------------------------------------------------------ part 1
S0 = """Keep a copy of the data on the device, and let each read and each write go to that copy. Then a click never waits for the network, and a sync engine sends the change later.

The example is a dispute console, the app that support agents use for card disputes. An agent opens the dispute `DSP-311` on a laptop on a train. `OfflineDemo` models six clicks in 13 seconds, with a server 150 ms away and no network from 2 s to 12 s.

1. With each click sent to the server, a click shows after 150 ms. The three clicks in the tunnel show a spinner for 5 s, then a network error. The agent types them again.
2. With a local copy, each click shows after 16 ms, one frame at 60 Hz. The three clicks in the tunnel wait in a queue. At 12,000 ms the network comes back, and the server confirms them at 12,150 ms.

These are the times of the model, not of a real network.

On a phone the copy is often SQLite. In a browser it is IndexedDB. A sync engine is a library on the device and a service on the server. It sends local changes up and the changes of other people down when a network is there. Offline is then a sync that is late, with no special mode in the app.

Each device now takes writes, so this is multi-leader replication with one leader for each device. The problem of the lesson on many leaders comes with it: two agents can change one dispute while one of them is offline. The data must also fit on the device: one agent's open cases fit, and the full card history of a bank does not.

In 2019, Martin Kleppmann and three colleagues at Ink & Switch named this style local-first software. Their essay gives seven ideals, from "No spinners" to "You retain ultimate ownership and control". In their Automerge prototypes, users "surprisingly rarely" met conflicts. The cost was size: "CRDTs store all history".

Who decides the order of two writes that do not know about each other? The next part answers: the server.

Next action: guess which clicks fail in design 1, and then run `OfflineDemo`."""

def fig0(wide):
    return sequence(
        "Sequence with three parties. The agent app sends a click to the local copy, which shows it after 16 ms. With no "
        "network, the local copy queues three changes. At 12,000 ms it sends the three changes to the server, which "
        "confirms them at 12,150 ms.",
        [(("Agent app", "App"), "sky"), (("Local copy", "Local"), "butter"), ("Server", "lilac")],
        [("call", 0, 1, ("attach receipt, 2,500 ms", "attach, 2,500 ms")),
         ("reply", 1, 0, ("on screen after 16 ms", "shown, 16 ms")),
         ("note", 1, ("no network: 3 queued", "3 queued"), "acc"),
         ("call", 1, 2, ("3 changes at 12,000 ms", "3 at 12,000 ms")),
         ("reply", 2, 1, ("confirmed at 12,150 ms", "OK, 12,150 ms"))], wide=wide)

FIG0 = figure(
    "The click shows in 16 ms; the server hears later",
    "The messages of the clicks in the tunnel, from the top to the bottom, in the model of `OfflineDemo`.",
    fig0(True), fig0(False),
    "Output of `OfflineDemo` on the test Mac. With no local copy, the same three clicks failed after a 5 s spinner.")

# ------------------------------------------------------------------ part 2
S1 = """Let the server put the writes in order. The app shows each change at once, and the server runs it again with its checks. Then the app rebases on the answer of the server.

This scheme is server reconciliation. A change is a mutation: a named action with arguments, such as `addNote(dispute, text)`.

1. The app runs the mutation on its local copy at once, and puts it in a queue. A change that shows before the server accepts it is optimistic.
2. The server runs the same mutation on the real database, one at a time, with each check that it needs. It gives each accepted change the next sync id.
3. The server sends the new rows to each app. The app drops its own guesses, takes the state of the server, and runs again the mutations that the server did not answer yet. That second run is a rebase.

A mutation that the server rejects leaves the queue, and the screen goes back.

`RebaseDemo` follows two agents on one dispute. Agent B closes it at 12 ms. Agent A has not heard, adds a note at 10 ms and sets a reason at 20 ms.

The close reaches the server first and gets sync id 42. The server rejects the note, because a closed dispute takes no note, and accepts the reason as 43. At 110 ms, the app of agent A removes the note and tells the agent why. Nothing needed a merge: the rule ran one time, on the server, at one place in the order.

Products do this in their own ways. In Zero, a mutator runs first on the client, then the server runs its own version in a transaction against Postgres. When the server result arrives, the docs say that the local effects of the applied mutations "have their local effects rolled back". In PowerSync, a local write goes to SQLite and to an upload queue. The SDK calls your `uploadData`, which sends the queue to your own server.

The cost: a change is not final until the server sees it. Two hours offline are two hours of guesses, and some of them come back rejected. That suits a status or a reason, where one value must win.

Next action: guess what agent A sees at 110 ms, and then run `RebaseDemo`."""

def fig1(wide):
    return sequence(
        "Sequence with three parties. Agent A shows addNote at once. Agent B sends close, and the server applies it as sync "
        "id 42 at 60 ms. Agent A's addNote reaches the server, which rejects it because the dispute is CLOSED. The server "
        "sends sync id 43 to agent A, which rebases and removes the note at 110 ms.",
        [("Agent A", "sky"), ("Server", "lilac"), ("Agent B", "sky")],
        [("note", 0, ("10 ms: shows the note", "shows note"), "butter"),
         ("call", 2, 1, ("close, sync id 42", "close: 42")),
         ("call", 0, 1, ("addNote, setReason", "note, reason")),
         ("note", 1, ("rejects addNote: CLOSED", "rejects note"), "acc"),
         ("reply", 1, 0, ("rows up to sync id 43", "rows to 43")),
         ("note", 0, ("110 ms: note removed", "note gone"), "stone")], wide=wide)

FIG1 = figure(
    "The server rejects the note, and agent A rebases",
    "The messages of `RebaseDemo` for one dispute, from the top to the bottom.",
    fig1(True), fig1(False),
    "Output of `RebaseDemo` on the test Mac. The server accepted the reason as sync id 43, so agent A keeps it.")

# ------------------------------------------------------------------ part 3
S2 = """Change the position of a late edit before you apply it. That is operational transformation (OT), and it lets two people type into one note at the same time.

A rebase picks between whole mutations. Two agents who type into one note each expect their characters to stay, so a choice of one version is wrong.

Send an edit as "insert a character at a position", from 0. The note says `pay 40`. Agent a types `$` before the 4: `insert '$' at 4`. At the same time, agent b types `!` at the end: `insert '!' at 6`. Each site applies its own edit, then the edit of the other site.

`OtDemo` shows what each site gets. Site b gets `pay $40!`, which is correct. Site a, which replays the edit of b as sent, gets `pay $4!0`. Position 6 meant "after the 0" in the text of b. In the text of a, one character came in front of that place.

OT fixes the index. An edit arrives that was made at the same time as one that you applied. If yours landed before its index, add one. Site a moves the `!` from 6 to 7, and gets `pay $40!`. For two inserts at one index, each site needs the same tie rule: in the demo, the smaller site name goes first. Then both sites read `pay xy40`.

With many edits on the way, each edit must change against each edit that it did not see, in one order. Most OT systems get that order from a server. The server gets each edit with the last version that the sender saw, and changes it against each edit since then. The lab calls that grid `transformBoth`.

OT keeps no extra data for each character: the note is a plain string. Its weak case is a long split, two copies edited apart for days. Each edit of one side must change against each edit of the other side. In the Eg-walker paper of Joseph Gentle and Martin Kleppmann (EuroSys 2025), one such merge took 1 hour with OT.

Next action: guess the text of site a for the edit replayed as sent, and then run `OtDemo`."""

def ot_panel(fixed):
    def draw(s, x, y):
        s.card(x + 80, y + 4, 160, 36, "pay $40", "lilac", "code")
        s.line(x + 160, y + 44, x + 160, y + 62, "ln", True)
        s.card(x + 60, y + 66, 200, 36, "insert '!' at 7" if fixed else "insert '!' at 6", "acc" if fixed else "peach", "code")
        s.line(x + 160, y + 106, x + 160, y + 124, "ln", True)
        s.card(x + 80, y + 128, 160, 36, "pay $40!" if fixed else "pay $4!0", "mint" if fixed else "stone", "code")
    return draw

L2 = ("Two versions of one late edit at site a, which reads pay $40. Replayed as sent, insert ! at 6 gives pay $4!0. "
      "Transformed to insert ! at 7, it gives pay $40!.")
FIG2 = figure(
    "Moved by one, the late insert lands after the 0",
    "Site a applies the edit of site b after its own `$`. A card is the text, or one edit.",
    compare(L2, 168, ("Replayed as sent", ot_panel(False)), ("Transformed", ot_panel(True))),
    compare(L2, 168, ("Replayed as sent", ot_panel(False)), ("Transformed", ot_panel(True)), wide=False),
    "Output of `OtDemo` on the test Mac. Site b gets `pay $40!` with no change, because the `$` landed before its `!`.")

# ------------------------------------------------------------------ part 4 (the video "crdt-text" sits here)
S3 = """Give each character a permanent id when it is typed, and send each insert as "after this id". That is a text CRDT, and it needs no transform and no server.

CRDT means conflict-free replicated data type: copies take edits apart and still merge to the same result. The lab version is RGA, the replicated growable array. An id is a counter and a site name. Site a typed `pay 40`, so its characters have the ids `1a` to `6a`. The next counter of a site is one more than the highest counter that it saw. So a later character always has a bigger counter.

`RgaDemo` sends the two edits of the part above by name. Site a sends "insert `$` named `7a` after `4a`", the space. Site b sends "insert `!` named `7b` after `6a`", the 0. Neither edit names a position, and both sites end with `pay $40!`.

Two more rules make it work:

1. When two inserts name the same character, the bigger id goes first, on each site.
2. A delete only marks its character as gone. The mark is a tombstone. It stays, because an insert from another site can still name that character.

So the edits can arrive in any order, if an insert waits until the character that it names is there.

The price is data that only grows. In `RgaDemo`, 10,000 random edits left 2,136 visible characters and 6,068 kept nodes, 3,932 of them tombstones. At 6 bytes for each node, that is 17.0 bytes for each visible character, against 0 for a plain string. Real libraries keep more. The Automerge team writes that a paste of Moby Dick took 700 MB of memory in Automerge 2, and 1.3 MB in Automerge 3.

Eg-walker keeps the plain history, as OT does, and builds CRDT data only during a merge. Its paper reports 1 to 2 orders of magnitude less memory than the best CRDTs most of the time. The merge that took 1 hour with OT took 24 ms.

A CRDT promises that the copies agree, not that the result is what a person meant. Two agents who fix the same typo at the same time can get the fix two times.

Next action: guess the order of the ids after the merge, and then run `RgaDemo`."""

IDS = [("p", "1a"), ("a", "2a"), ("y", "3a"), ("␣", "4a"), ("$", "7a"), ("4", "5a"), ("0", "6a"), ("!", "7b")]

def ids_wide():
    s = Svg(700, 138, "The note pay $40! as eight characters with their ids: p 1a, a 2a, y 3a, space 4a, dollar 7a, 4 5a, "
                      "0 6a, exclamation mark 7b. The dollar sign 7a sits after 4a, the character that its insert named.")
    s.text(350, 16, "the note after the merge, one card for each character", "cap mute")
    x0, w, g = 22, 76, 6
    for i, (c, cid) in enumerate(IDS):
        x = x0 + i * (w + g)
        s.card(x, 30, w, 50, c, "acc" if cid == "7a" else ("peach" if cid == "7b" else "lilac"), sub=cid)
    s.text(x0 + 4 * (w + g) + w / 2, 106, "inserted after 4a", "lbl")
    s.text(x0 + 4 * (w + g) + w / 2, 126, "counter 7, site a", "cap sm mute")
    return s.svg()


def ids_phone():
    s = Svg(340, 196, "The note pay $40! as eight characters with their ids. The dollar sign 7a sits after 4a, the character "
                      "that its insert named.")
    s.text(170, 14, "one card for each character", "cap mute")
    w, g = 72, 8
    for i, (c, cid) in enumerate(IDS):
        r, k = divmod(i, 4)
        x, y = 14 + k * (w + g), 26 + r * 62
        s.card(x, y, w, 50, c, "acc" if cid == "7a" else ("peach" if cid == "7b" else "lilac"), sub=cid)
    s.text(14 + w / 2, 168, "after 4a", "lbl")
    s.text(14 + w / 2, 186, "counter 7", "cap sm mute")
    return s.svg()

FIG3 = figure(
    "Each character keeps its id; $ hangs on 4a",
    "The note after the merge, as `RgaDemo` printed it. Each card is one character, with its id under it.",
    ids_wide(), ids_phone(),
    "Output of `RgaDemo` on the test Mac. The ids are not in counter order: a place comes from the id that the insert named.")

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-06",
 "format": 2,
 "title": "Local-first software and sync engines",
 "minutes": 55,
 "goal": "By the end, you can say who orders the writes in a sync engine with server reconciliation, and follow a rejected change through a rebase. You can also merge two people's typing with operational transformation and with a text CRDT, and name the cost of each.",
 "before": [
  {"id": "repl-05", "idea": "Two leaders that each take writes can change one row before either sees the other change: a write conflict."},
  {"id": "repl-01", "idea": "One leader puts each write in one order, and the followers apply that order."}
 ],
 "warmup": {
  "q": "In `RgaDemo`, one site makes 10,000 random edits, and about 40% of them are deletes. 2,136 characters are visible at the end. How many nodes does the text CRDT keep?",
  "options": ["2,136, one for each visible character", "6,068, one for each character ever typed",
              "10,000, one for each edit", "3,932, one for each delete"],
  "answer": 1,
  "why": "On the test Mac, the demo kept 6,068 nodes: one for each insert. 3,932 of them are tombstones, because a delete only marks its character. That is 17.0 bytes of ids and flags for each visible character."
 },
 "sections": [
  {"h": "A copy on the device", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kleppmann, Wiggins, van Hardenberg, McGranaghan: Local-first software (Ink & Switch, 2019)", "url": "https://www.inkandswitch.com/essay/local-first/", "kind": "read"}],
   "try": {"title": "Six clicks on a train", "minutes": 3,
    "steps": ["Read `OfflineDemo.kt`: six clicks, a server 150 ms away, and no network from 2 s to 12 s.",
              "Guess which clicks fail in design 1, and when design 2 sends its queue.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/OfflineDemo.kt", "sfz.repl.l06.demo.OfflineDemoKt"),
    "expect": "```text\n-- design 1: every click waits for the server --\nt=     0  open dispute DSP-311         on screen after 150 ms\nt=   800  set reason: not received     on screen after 150 ms\nt= 2,500  attach courier receipt       spinner for 5 s, then a network error: retype it later\nt= 4,000  add note: customer called    spinner for 5 s, then a network error: retype it later\nt= 9,000  set status: under review     spinner for 5 s, then a network error: retype it later\nt=13,000  assign to team chargebacks   on screen after 150 ms\n\n-- design 2: local replica plus a sync engine --\nt=     0  open dispute DSP-311         on screen after 16 ms, synced at t=150\nt=   800  set reason: not received     on screen after 16 ms, synced at t=950\nt= 2,500  attach courier receipt       on screen after 16 ms, queued (1 waiting)\nt= 4,000  add note: customer called    on screen after 16 ms, queued (2 waiting)\nt= 9,000  set status: under review     on screen after 16 ms, queued (3 waiting)\nt=12,000  network back: 3 queued changes uploaded, confirmed at t=12,150\nt=13,000  assign to team chargebacks   on screen after 16 ms, synced at t=13,150\n```\n\nThe demo is a model with fixed times, so each run prints the same lines."}},
  {"h": "The server orders writes, then a rebase", "body": S1, "figure": FIG1,
   "refs": [{"title": "Zero: Mutators", "url": "https://zero.rocicorp.dev/docs/mutators", "kind": "docs"},
            {"title": "PowerSync: Writing client changes", "url": "https://docs.powersync.com/installation/app-backend-setup/writing-client-changes", "kind": "docs"}],
   "try": {"title": "Watch a mutation get rejected", "minutes": 4,
    "steps": ["Read `serverRun` in `RebaseDemo.kt`: the server version of each mutation has one rule more.",
              "Guess what agent A sees at 95 ms and at 110 ms.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/RebaseDemo.kt", "sfz.repl.l06.demo.RebaseDemoKt"),
    "expect": "```text\nt=60   server applies b1 close as sync id 42\nt=75   server rejects a1 addNote: the dispute is CLOSED\nt=76   server applies a2 setReason as sync id 43\nt=95   agent A clicks setReason(damaged)         sees status=OPEN reason=damaged notes=[customer called]   (pending 3)\n       server log: [42:b1, 43:a2]   state: status=CLOSED reason=not received notes=[]\nt=110  agent A a1 was rejected: rolled back, the agent is told\nt=110  agent A rebases on sync id 43, re-runs 1 pending, sees status=CLOSED reason=damaged notes=[]\n```\n\nThe first three lines (the clicks at 10, 12 and 20 ms) and the last three (to 170 ms) are not shown. At 95 ms, agent A still sees the note: a guess. At 110 ms the rebase removes it."}},
  {"h": "Operational transformation", "body": S2, "figure": FIG2,
   "refs": [{"title": "Gentle and Kleppmann: Collaborative Text Editing with Eg-walker (EuroSys 2025)", "url": "https://arxiv.org/abs/2409.14252", "kind": "read"}],
   "try": {"title": "Replay a position, then transform it", "minutes": 3,
    "steps": ["Read `transform` in `OtDemo.kt`: one line that moves the late insert.",
              "Guess the text of site a for the edit replayed as sent.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/OtDemo.kt", "sfz.repl.l06.demo.OtDemoKt"),
    "expect": "```text\nsite a: \"pay 40\" -> insert '$' at 4 -> \"pay $40\"\n    receives insert '!' at 6\n    replayed as sent:  \"pay $4!0\"\n    transformed to insert '!' at 7: \"pay $40!\"\nsite b: \"pay 40\" -> insert '!' at 6 -> \"pay 40!\"\n    receives insert '$' at 4\n    replayed as sent:  \"pay $40!\"\n    transformed to insert '$' at 4: \"pay $40!\"\n\nsame index on both sites: the smaller site name goes first, everywhere\nsite a: \"pay xy40\"   site b: \"pay xy40\"\n```\n\nChange the tie rule on one site only, and the two sites read different text."}},
  {"h": "A text CRDT names each character", "body": S3, "figure": FIG3,
   "refs": [{"title": "Automerge 3.0 (Automerge blog, 2025)", "url": "https://automerge.org/blog/automerge-3/", "kind": "read"}],
   "try": {"title": "Merge by name, then count the cost", "minutes": 3,
    "steps": ["Read `RgaDemo.kt`: the two edits by id, then 10,000 random edits on one site.",
              "Guess the order of the ids after the merge, and the bytes for each visible character.",
              "Run it from the `labs` folder with the command of the box."],
    "code": kt(f"{D}/RgaDemo.kt", "sfz.repl.l06.demo.RgaDemoKt"),
    "expect": "```text\nboth sites: p:1a a:2a y:3a  :4a 4:5a 0:6a\na sends insert '$' named 7a after 4a\nb sends insert '!' named 7b after 6a\nsite a: \"pay $40!\"   site b: \"pay $40!\"\nids now: p:1a a:2a y:3a  :4a $:7a 4:5a 0:6a !:7b\n\n10,000 random edits: 6068 inserts, 3932 deletes\nvisible characters: 2136   nodes kept: 6068   tombstones: 3932\nmetadata: 36408 bytes, 17.0 bytes per visible character (plain text: 0)\n```\n\nThe demo counts 6 bytes for each node: a 4-byte counter, a 1-byte site name and a 1-byte flag. The random edits use a fixed seed, so each run prints the same numbers."}}
 ],
 "analogy": "A waiter writes your order on a pad at the table, and you see it at once: that is the local copy. Later the kitchen takes the orders from all waiters in its own order, and it can say \"no fish left\". Then the waiter comes back and strikes the line: the rejected mutation and the rebase, and the kitchen is the server. The picture breaks for shared text. Two waiters cannot write into one line of one pad. A text CRDT puts a serial number under each letter, so two people can.",
 "in_your_world": "You meet sync engines in apps that must work on a train or in a warehouse: Linear-style task apps, field service apps, point-of-sale tablets. Each mutation that an offline device queues can come back rejected, so the app needs a way to tell the user. Put the business rules in the server version of each mutation, not only in the client. For shared text, a library such as Automerge or Yjs does the merge; measure its memory with your real documents.",
 "mistake": "The usual mistake is to check a rule only in the client version of a mutation, for example \"no note on a closed dispute\". The client checks its own copy, which can be hours old, so two offline clients both pass. Run the rule again in the server version, where the order is final, and show the user each mutation that the server rejects.",
 "worked": {
  "title": "Transform two inserts by hand",
  "steps": [
   {"say": "Write the start text, the two edits and the site of each edit.", "lang": "text",
    "code": "text:      pay 40\nsite a:    insert '$' at 4\nsite b:    insert '!' at 6"},
   {"say": "At site a, transform the edit of b against the edit of a. The `$` landed at 4, before 6, so the index moves by one.", "lang": "text",
    "code": "transform(insert '!' at 6, against insert '$' at 4)  ->  insert '!' at 7\npay $40  + '!' at 7  ->  pay $40!"},
   {"say": "At site b, transform the edit of a against the edit of b: 6 > 4, so nothing landed before it, and the index stays.", "lang": "text",
    "code": "transform(insert '$' at 4, against insert '!' at 6)  ->  insert '$' at 4\npay 40!  + '$' at 4  ->  pay $40!"}
  ]
 },
 "lab": {
  "title": "Merge concurrent text edits with OT and with a CRDT",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l06/Transform.kt", f"{lab}/main/kotlin/sfz/repl/l06/RgaText.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 10 tests failed.",
   "In `Transform.kt`, write `transform` from its KDoc. The given `transformBoth` grid calls it.",
   "Read `RgaText.kt`. `insert`, `delete`, `receive` and `metadataBytes` are given.",
   "Write `integrate`: find the character that the insert names, skip the nodes with bigger ids, and insert.",
   "Write `integrateDelete`, which only sets the tombstone flag. Run the tests: all 10 pass."
  ],
  "hints": [
   "`transform`: add one when `against.index < op.index`, or when the indexes are equal and `against.site < op.site`.",
   "In `integrate`, return at once if `has(op.id)`: the same edit can arrive two times.",
   "Start at `nodes.indexOfFirst { it.id == op.after } + 1`, then `while (at < nodes.size && nodes[at].id > op.id) at++`."
  ],
  "done_when": "All 10 tests in `TextMergeTest` pass."
 },
 "drill": {
  "title": "Write the transform of one insert",
  "minutes": 5,
  "prompt": "Close the lab. Write `transform(op, against)` from memory, with the tie rule for two inserts at one index. Then compare it with the answer.",
  "answer": kt_fun(f"{SOL}/Transform.kt", "transform")
 },
 "recap": [
  "A copy on the device takes each read and write in one frame, and a sync engine sends the changes later.",
  "With server reconciliation, the server orders the mutations and checks the rules; the app rebases on its answer and drops each rejected change.",
  "Operational transformation moves the index of a late edit, and most OT systems need a server for the order.",
  "A text CRDT gives each character a permanent id and keeps tombstones, so edits merge in any order, and the data only grows."
 ],
 "quiz": [
  {"q": "An offline agent adds a note to a dispute that another agent closed one hour ago. The server rule says that a closed dispute takes no note. What does the app of the first agent show after it syncs?",
   "options": ["The note stays, because the agent saw it saved", "The note goes away, and the app says that the server rejected it",
               "Both versions of the dispute, for the agent to pick", "The dispute opens again with the note on it"],
   "answer": 1,
   "why": "With server reconciliation, the server runs the mutation with its rules. It rejects the note, so the app drops it from the queue and rebases on the state of the server. In `RebaseDemo`, agent A saw the note go at 110 ms."},
  {"q": "Two sites start from `pay 40`. Site a applies `insert '$' at 4`, then gets `insert '!' at 6` from site b. Which edit must site a apply?",
   "options": ["`insert '!' at 6`, because the position came from b", "`insert '!' at 5`, because one character moved",
               "`insert '!' at 7`, because the `$` landed before index 6", "No edit, because the two edits conflict"],
   "answer": 2,
   "why": "The `$` went in at index 4, before 6, so each character from there moved right by one. The transform adds one. Replayed as sent, site a got `pay $4!0` in `OtDemo`."},
  {"q": "A text CRDT deletes a character by removing its node. Another site, at the same time, inserts a character after that one. What occurs?",
   "options": ["The insert lands at the start of the text", "The insert lands at the end of the text",
               "The insert waits for good, because the character it names is gone", "Nothing, because a CRDT orders the delete first"],
   "answer": 2,
   "why": "An insert names the character that it goes after. With the node gone, the site cannot find it, so the copies stop agreeing. That is why a delete only sets a tombstone: in the lab, a deleted character stays, and the insert next to it still lands."},
  {"q": "A team picks a CRDT library for long documents. Which cost does the lesson measure in `RgaDemo`?",
   "options": ["A server round trip for each keystroke", "An hour to merge two long branches",
               "17.0 bytes of ids and flags for each visible character", "A lock for each paragraph"],
   "answer": 2,
   "why": "The demo kept 6,068 nodes for 2,136 visible characters, at 6 bytes for each node. The hour to merge is the OT case of the Eg-walker paper."},
  {"q": "A sync engine with one leader for each device gets two offline edits of one dispute status. Which lesson problem is this?",
   "options": ["Replication lag on one follower", "A write conflict between two leaders",
               "A lost update inside one transaction", "A failover with lost writes"],
   "answer": 1,
   "why": "Each device takes writes, so the design is multi-leader. Two writes that did not see each other are a write conflict. Server reconciliation settles it with one order on the server.",
   "from": "repl-05"}
 ],
 "terms": [
  {"term": "Local-first software", "plain": "An app that keeps the data on the device, works with no network, and syncs when it can."},
  {"term": "Sync engine", "plain": "A library on the device and a service on the server that send local changes up and other changes down."},
  {"term": "Server reconciliation", "plain": "The server orders and checks each mutation; the app rebases on the answer."},
  {"term": "Rebase", "plain": "Take the state of the server, then run again the mutations that the server did not answer yet."},
  {"term": "Operational transformation (OT)", "plain": "Change the position of a late edit against the edits that came before it."},
  {"term": "CRDT", "plain": "A data type whose copies take edits apart and merge to the same result in any order."},
  {"term": "Tombstone", "plain": "The mark of a deleted character, kept because another edit can still name it."}
 ],
 "explain_back": {
  "prompt": "A product manager asks for the dispute console to work offline on trains. Explain what changes in the app, what the server still decides, and what the agents can see go wrong.",
  "answer": "The app keeps a copy of the open disputes on the laptop, so each click shows at once and waits in a queue when there is no network. The server still orders the changes and runs the rules, such as no note on a closed dispute. When the laptop syncs, the app rebases on the state of the server, so a change that the server rejected disappears, and the app must say why."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the local-first essay of Ink & Switch, with its seven ideals and the findings of the Automerge prototypes. Then read the Eg-walker paper. It keeps the plain edit history, as OT does. It builds CRDT data only for the part of a merge where two branches changed together.\n\nThe lesson on concurrent writes builds CRDT counters and sets, and shows where they stop."
 },
 "sources": [
  {"title": "Kleppmann, Wiggins, van Hardenberg, McGranaghan: Local-first software (2019)", "url": "https://www.inkandswitch.com/essay/local-first/"},
  {"title": "Gentle and Kleppmann: Collaborative Text Editing with Eg-walker (EuroSys 2025)", "url": "https://arxiv.org/abs/2409.14252"},
  {"title": "Automerge 3.0", "url": "https://automerge.org/blog/automerge-3/"},
  {"title": "Zero: Mutators", "url": "https://zero.rocicorp.dev/docs/mutators"},
  {"title": "PowerSync: Writing client changes", "url": "https://docs.powersync.com/installation/app-backend-setup/writing-client-changes"}
 ]
}
# the stage: the lesson in four steps, at the top of the page (brief/gen/repl06_stage.py)
from repl06_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/repl-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
