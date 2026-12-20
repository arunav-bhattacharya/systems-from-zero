#!/usr/bin/env python3
"""The story video of dist-02, "Detecting failure: timeouts, heartbeats and gray failure": writes
content/story/dist-02.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/dist02_stage.py):
the same sofa, the same hiker, the same rescue helicopter, and it plays alone.

The plan:
- The place: your sofa on a Saturday. Your friend Mia hikes alone, and she texts "all good" each half hour.
- The people: Mia (in the code, the payments machine that sends a heartbeat), you (the watcher), Ben (a friend who can text her too). The rescue team is the standby, with no name.
- The stake: call the rescue too soon, and it flies while Mia is fine: two machines do the same work, a double charge. Call too late, and she waits alone, as payments go to a dead machine.
- Steps 1 to 4 (part 1): the text is the heartbeat, the silence is all you can measure; FixedTimeoutDetector; two links (1 to 5 ms, 30 to 830 ms), a gap of up to 1,800 ms; guess the false alarms of 1,500 ms: 15; 3,000 ms is safe and slow (3,009 ms, 3,719 ms); the Elasticsearch split.
- Steps 5 to 8 (part 2): in the mountains you give her more time; TCP learns its timer (RFC 6298); phi accrual over 1,000 gaps, phi 8 is 1 in 100 million; phi by hand (0.30, 6.54, 9.01); phi > 8 gives each link its own wait (1,569 ms and 3,449 ms) with no false alarm.
- Steps 9 to 10 (part 3): a long lunch with the phone in her bag is a 4 s pause; each detector under 4 s suspects it, only 6,000 ms stays quiet; the long gap stays in the window (1,999 ms); a suspicion must cost time, never data.
- Steps 11 to 13 (part 4): your own line to Mia breaks, and Ben reaches her; a sequence diagram of one SWIM period (ping, ping-req, ack through Ben); suspect, incarnation, dead; memberlist defaults; Lifeguard: the accuser can be the sick one.
- Steps 14 to 15 (part 5): her phone texts by a timer while she is lost: gray failure, differential observability, the host agent case at Microsoft; the gray switch and the formula of GrayDemo (6.3%, 47.6%, 99.8%, 79.3%).
- Steps 16 to 17 (part 6): a shallow check and a deep check; GrayDemo part 2: users 0%, shallow 10 of 10, deep 0 of 10; the deep check on readiness only, load balancers fail open.
- Step 18: how to do it on your computer: the lab tests, three files, the two demos.
- Step 19: the return.
- The first fix that fails: one fixed wait. 1,500 ms gives 15 false alarms on the jittery link, and 3,000 ms is twice as slow on the calm one.
- The turn: let each link set its own wait from its own history (phi), ask other members before you suspect (SWIM), and judge a machine by a real payment, not by its timer (a deep check on readiness).
- The real thing: FixedTimeoutDetector and PhiAccrualDetector of the lab, the output of DetectorDemo with and without a pause, chanceToTouchGray and the output of GrayDemo, the two checks of the compare box, in code panels.
- The cost or the limit: a detector only suspects; a 4 s pause looks like a crash to each detector under 4 s; the accuser can be sick; a deep check on each copy fails at once when the database is slow.
- The return: the next Saturday a text is late, and you ask Ben and a real question before you call. In your code, look for the timeout against the gaps that you measure, and for a liveness probe that calls the database.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from dist02_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/dist-02"   # the raw output of DetectorDemo (with and without pause) and GrayDemo
LESSON = json.loads((ROOT / "content/lessons/dist-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {}) or {}
    return (t.get("code", {}) or {}).get("src", "") + "\n" + (t.get("expect") or "")


SRC = {
    "det": (LAB / "solution/kotlin/sfz/dist/l02/Detectors.kt").read_text(),
    "gray": (LAB / "solution/kotlin/sfz/dist/l02/GrayFailure.kt").read_text(),
    "beat": (LAB / "main/kotlin/sfz/dist/l02/Heartbeats.kt").read_text(),
    "box1": _try_text(0), "box3": _try_text(2), "box5": _try_text(4), "box6": _try_text(5),
    "cmp": LESSON["compare"]["a"]["src"] + "\n" + LESSON["compare"]["b"]["src"],
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def _sq(s):
    return re.sub(r"[ \t]+", " ", s)


def cut(where, *lines):
    """A panel: each line, without its indent, a "..." at either end, and with runs of spaces read as one space,
    is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(_sq(core) in _sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


M_Y, Y_H, B_M = "my", "yh", "bm"
ALL = ["you", "mia", "heli", "watch"]
ALLB = ALL + ["ben"]

things = json.loads(json.dumps(STAGE["things"]))
links = json.loads(json.dumps(STAGE["links"]))

slots = json.loads(json.dumps(STAGE["slots"]))
slots["left"] = {"wide": [-232, -88], "phone": [0, 150]}
slots["right"] = {"wide": [232, -88], "phone": [0, 180]}

SEQ_SWIM = seq(["You", "Ben", "Mia"], [
    {"from": "You", "to": "Mia", "label": "ping: no ack"},
    {"from": "You", "to": "Ben", "label": "ping-req Mia"},
    {"from": "Ben", "to": "Mia", "label": "ping"},
    {"from": "Mia", "to": "Ben", "label": "ack", "kind": "reply"},
    {"from": "Ben", "to": "You", "label": "ack", "kind": "reply"},
], label="One SWIM period: a ping with no ack, a ping-req through Ben, and the ack that comes back through Ben")

STORY = {
    "slug": "dist-02", "lesson": "dist-02", "section": 0,
    "title": "A late text, a friend who checks, a real question: failure detection",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": slots,
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: a fixed timeout trades speed for false alarms
        {"part": 0, "title": "Mia texts all good, and you wait",
         "chips": ["A heartbeat each second", "The watcher sees only silence", "Too soon or too late both cost"],
         "show": ALL,
         "beats": [
             {"say": "It is Saturday, and you sit on your sofa. Your friend Mia hikes alone, and she texts all good each half hour.",
              "mark": ["mia"], "move": [[M_Y, "ping", 0]], "notes": [["top", "all good, each half hour", "sand"]]},
             {"say": "Then a text does not come. When do you call the rescue team?",
              "mark": ["watch"], "move": [[M_Y, "empty", 0]], "set": {"watch": {"value": 0.6}}},
             {"say": "Call too soon, and the helicopter flies while Mia is fine. Call too late, and she waits alone on the mountain.",
              "mark": ["heli"], "set": {"watch": {"value": 0.6}, "heli": {"fly": True}}, "move": [[Y_H, "req", 0]],
              "notes": [["left", "too soon: a false alarm", "danger"], ["right", "too late: she waits", "danger"]]},
             {"say": "In the code, Mia is the payments machine. Her text is a heartbeat, a small message that says I am alive.",
              "mark": ["mia"], "move": [[M_Y, "ping", 0]], "notes": [["top", "her text: a heartbeat", "sand"]]},
             {"say": "You are the watcher, and the rescue team is the standby. A false alarm means two machines take the same payments: a double charge.",
              "mark": ["you"], "notes": [["top", "false alarm: double charge", "danger"]]},
         ]},
        {"part": 0, "title": "Silence is the only thing a watcher measures",
         "chips": ["`FixedTimeoutDetector(timeoutMs)`", "Suspect after T of silence", "A short T on a slow link"],
         "show": ALL,
         "code": {"title": "Detectors.kt", "lines": cut("det",
             "interface FailureDetector {",
             "  fun heartbeat(atMs: Long)",
             "  fun suspects(nowMs: Long): Boolean",
             "}",
             "fun suspects(nowMs: Long): Boolean {",
             "  val l = last ?: return false",
             "  return nowMs - l > timeoutMs",
             "}")},
         "beats": [
             {"say": "You cannot see Mia. You see only texts, so you measure the silence since her last text.",
              "mark": ["watch"], "set": {"watch": {"value": 0.4}}, "notes": [["top", "time since the last text", "plain"]]},
             {"say": "On a city walk she is never late, so 35 minutes of silence worries you. That fixed wait is a timeout.",
              "voice": "On a city walk she is never late, so thirty-five minutes of silence worries you. That fixed wait is a timeout.",
              "mark": ["watch"], "set": {"watch": {"value": 0.7}}, "notes": [["top", "a fixed wait: the timeout", "sand"]]},
             {"say": "In the lab, a failure detector has two calls: `heartbeat`, when a message arrives, and `suspects`, when the watcher asks.",
              "voice": "In the lab, a failure detector has two calls: heartbeat, when a message arrives, and suspects, when the watcher asks.",
              "mark": ["you"], "line": [0, 1, 2, 3]},
             {"say": "The fixed timeout detector suspects the machine when the silence is longer than the timeout. That is all it knows.",
              "mark": ["watch"], "line": [4, 5, 6, 7]},
         ]},
        {"part": 0, "title": "Jittery link: 1,500 ms gave 15 false alarms",
         "chips": ["`DetectorDemo`, 300 s of heartbeats", "A gap of up to 1,800 ms", "15 alarms on a live machine"],
         "show": ALL, "set": {"mia": {"storm": True}},
         "code": {"title": "Output of DetectorDemo", "lines": cut("box1 run_det",
             "calm LAN: each heartbeat takes 1 to 5 ms",
             "fixed 1,500 ms   0       0 ms   1509 ms",
             "jittery WAN: each heartbeat takes",
             "  30 to 830 ms",
             "detector         false alarms ...",
             "fixed 1,500 ms  15    1540 ms   2219 ms")},
         "beats": [
             {"say": "On the calm link of the lab, a heartbeat takes 1 to 5 ms. On the jittery link, it takes 30 to 830 ms.",
              "voice": "On the calm link of the lab, a heartbeat takes one to five milliseconds. On the jittery link, it takes thirty to eight hundred thirty milliseconds.",
              "mark": ["mia"], "line": [0, 2, 3], "move": [[M_Y, "ping", 0]]},
             {"say": "The machine sends a heartbeat each second. So a gap between two heartbeats on the jittery link can reach 1,800 ms.",
              "voice": "The machine sends a heartbeat each second. So a gap between two heartbeats on the jittery link can reach one thousand eight hundred milliseconds.",
              "mark": ["watch"], "set": {"watch": {"value": 0.8}}, "notes": [["top", "a gap: to 1,800 ms", "plain"]]},
             {"say": "`DetectorDemo` tries 1,500 ms for 300 seconds, on a machine that never fails. How many false alarms do you expect?",
              "voice": "Detector demo tries one thousand five hundred milliseconds for three hundred seconds, on a machine that never fails. How many false alarms do you expect?",
              "mark": ["you"]},
             {"say": "On the calm link, none, and the crash was noticed in 1,509 ms. On the jittery link, 15 false alarms.",
              "voice": "On the calm link, none, and the crash was noticed in one thousand five hundred nine milliseconds. On the jittery link, fifteen false alarms.",
              "mark": ["heli"], "line": [1, 5], "set": {"heli": {"fly": True}}, "move": [[Y_H, "req", 0]],
              "notes": [["top", "15 false alarms", "danger"]]},
         ]},
        {"part": 0, "title": "A safe wait is twice as slow",
         "chips": ["`FixedTimeoutDetector(3_000)`", "3,009 ms calm, 3,719 ms jittery", "One number cannot suit both"],
         "show": ALL,
         "code": {"title": "Output of DetectorDemo", "lines": cut("box1 run_det",
             "calm LAN: each heartbeat takes 1 to 5 ms",
             "fixed 1,500 ms   0       0 ms   1509 ms",
             "fixed 3,000 ms   0       0 ms   3009 ms",
             "jittery WAN: each heartbeat takes",
             "  30 to 830 ms",
             "fixed 3,000 ms   0       0 ms   3719 ms")},
         "beats": [
             {"say": "So you wait longer. With 3,000 ms, neither link raised a false alarm.",
              "voice": "So you wait longer. With three thousand milliseconds, neither link raised a false alarm.",
              "mark": ["watch"], "line": [2, 5], "set": {"watch": {"value": 0.9}}},
             {"say": "But the crash on the calm link now took 3,009 ms, twice the time that it needs.",
              "voice": "But the crash on the calm link now took three thousand nine milliseconds, twice the time that it needs.",
              "mark": ["watch"], "line": [1, 2], "notes": [["top", "safe, and twice as slow", "danger"]]},
             {"say": "For all that time, payments go to a dead machine. One fixed number cannot suit both links.",
              "mark": ["mia"], "dim": ["mia"], "move": [[M_Y, "empty", 0]]},
             {"say": "A real cluster of Elasticsearch split in two on about 1 start in 10. Its messages sometimes took longer than 3 seconds.",
              "voice": "A real cluster of Elasticsearch split in two on about one start in ten. Its messages sometimes took longer than three seconds.",
              "mark": ["you"], "notes": [["top", "15 s fixed it", "plain"]]},
             {"say": "So measure the gaps for days, and put the timeout past the gaps of a healthy machine. Can the wait learn by itself?",
              "mark": ["watch"]},
         ]},
        # ================= part 2: phi accrual
        {"part": 1, "title": "In the mountains, you give her more time",
         "chips": ["RFC 6298: the TCP timer", "Time plus 4 times the variation", "A jumpy path gets a loose wait"],
         "show": ALL, "set": {"mia": {"storm": True}},
         "code": {"title": "The rule of TCP, RFC 6298", "lines": cut("text",
             "a smoothed round-trip time",
             "and a smoothed variation",
             "the time by 1/8 of the difference",
             "and the variation by 1/4",
             "The timeout is the time plus",
             "4 times the variation")},
         "beats": [
             {"say": "In the mountains, Mia is often 40 minutes late. So there you give her more time.",
              "voice": "In the mountains, Mia is often forty minutes late. So there you give her more time.",
              "mark": ["mia"], "move": [[M_Y, "ping", 0]], "notes": [["top", "often 40 minutes late", "sand"]]},
             {"say": "Your wait learns from her past texts. TCP does the same with its timer for a lost packet.",
              "mark": ["watch"], "set": {"watch": {"value": 0.5}}},
             {"say": "RFC 6298 keeps a smoothed time and a smoothed variation. Each new measurement moves them by one eighth and one quarter of the difference.",
              "voice": "R F C six thousand two hundred ninety-eight keeps a smoothed time and a smoothed variation. Each new measurement moves them by one eighth and one quarter of the difference.",
              "mark": ["you"], "line": [0, 1, 2, 3]},
             {"say": "The timeout is the time plus 4 times the variation. A steady path gets a tight wait, and a jumpy path a loose one.",
              "voice": "The timeout is the time plus four times the variation. A steady path gets a tight wait, and a jumpy path a loose one.",
              "mark": ["watch"], "line": [4, 5], "notes": [["top", "jumpy path: loose wait", "mint"]]},
         ]},
        {"part": 1, "title": "Phi asks how likely this silence is",
         "chips": ["`PhiAccrualDetector`, 1,000 gaps", "Phi 8: 1 in 100 million", "A level, not yes or no"],
         "show": ALL, "set": {"mia": {"storm": True}},
         "code": {"title": "Detectors.kt", "lines": cut("det",
             "fun phi(nowMs: Long): Double {",
             "  val mean = sum / n",
             "  val stdDev = max(sqrt(variance),",
             "    minStdDevMs)",
             "  val p = probabilityLater(",
             "    (nowMs - l).toDouble(), mean, stdDev)",
             "  return -log10(p)",
             "fun suspects(nowMs: Long): Boolean")},
         "beats": [
             {"say": "The phi accrual detector does this for heartbeats. It keeps the last 1,000 gaps, with their mean and their spread.",
              "voice": "The phi accrual detector does this for heartbeats. It keeps the last one thousand gaps, with their mean and their spread.",
              "mark": ["watch"], "line": [1, 2, 3], "notes": [["top", "phi: the last 1,000 gaps", "plain"]]},
             {"say": "Then it asks a question: if Mia is fine, how likely is a silence this long?",
              "mark": ["mia"], "line": [4, 5]},
             {"say": "Phi is that chance as a count of zeros. Phi one is one in ten, and phi two is one in one hundred.",
              "mark": ["you"], "line": [6]},
             {"say": "Phi 8 is 1 in 100 million. The detector suspects the machine when phi passes a threshold, and Cassandra uses 8.",
              "voice": "Phi eight is one in one hundred million. The detector suspects the machine when phi passes a threshold, and Cassandra uses eight.",
              "mark": ["watch"], "line": [7], "set": {"watch": {"value": 0.8}}, "notes": [["top", "phi 8: 1 in 100,000,000", "sand"]]},
         ]},
        {"part": 1, "title": "Calm link: phi passes 8 after 1.6 s",
         "chips": ["Gaps of exactly 1,000 ms", "A floor of 100 ms for the spread", "1,555 to 1,565 ms to phi 8"],
         "show": ALL,
         "code": {"title": "Phi by hand", "lines": cut("worked",
             "mean:   1000 ms",
             "stdDev: 0 ms -> floor 100 ms",
             "silence 1000 ms: P = 0.5",
             "  -> phi = -log10(0.5) = 0.30",
             "silence 1500 ms: 5 deviations late",
             "  -> phi = 6.54",
             "silence 1600 ms: 6 deviations late",
             "  -> phi = 9.01   (past 8: suspect)")},
         "beats": [
             {"say": "Now a city walk, with gaps of exactly 1,000 ms. The spread is zero, so the floor of 100 ms applies.",
              "voice": "Now a city walk, with gaps of exactly one thousand milliseconds. The spread is zero, so the floor of one hundred milliseconds applies.",
              "mark": ["watch"], "line": [0, 1], "set": {"watch": {"value": 0.3}}},
             {"say": "Guess phi after 1,000 ms of silence. A silence as long as the mean comes half the time, so phi is only 0.30.",
              "voice": "Guess phi after one thousand milliseconds of silence. A silence as long as the mean comes half the time, so phi is only zero point three.",
              "mark": ["watch"], "line": [2, 3]},
             {"say": "At 1,500 ms, phi is 6.54. At 1,600 ms, it is 9.01, past 8, so the watcher suspects.",
              "voice": "At one thousand five hundred milliseconds, phi is six point five four. At one thousand six hundred, it is nine point zero one, past eight, so the watcher suspects.",
              "mark": ["you"], "line": [4, 5, 6, 7], "set": {"watch": {"value": 0.9}}, "notes": [["top", "9.01: past 8, suspect", "danger"]]},
             {"say": "A lab test checks it. Phi crossed 8 after 1,555 to 1,565 ms of silence.",
              "voice": "A lab test checks it. Phi crossed eight after one thousand five hundred fifty-five to one thousand five hundred sixty-five milliseconds of silence.",
              "mark": ["watch"], "notes": [["top", "phi 8: 1,555–1,565 ms", "plain"]]},
         ]},
        {"part": 1, "title": "Each link gets its own wait",
         "chips": ["`phi > 8` and `phi > 12`", "1,569 ms calm, 3,449 ms jittery", "No false alarm on either link"],
         "show": ALL, "set": {"mia": {"storm": True}},
         "code": {"title": "Output of DetectorDemo", "lines": cut("box1 run_det",
             "calm LAN: each heartbeat takes 1 to 5 ms",
             "phi > 8          0       0 ms   1569 ms",
             "phi > 12         0       0 ms   1709 ms",
             "jittery WAN: each heartbeat takes",
             "  30 to 830 ms",
             "phi > 8          0       0 ms   3449 ms",
             "phi > 12         0       0 ms   3889 ms")},
         "beats": [
             {"say": "Back to the two links. Make a guess: which link gives phi above 8 the longer wait?",
              "voice": "Back to the two links. Make a guess: which link gives phi above eight the longer wait?",
              "mark": ["mia"], "move": [[M_Y, "ping", 0]]},
             {"say": "Phi above 8 raised no false alarm on either link. It noticed the crash in 1,569 ms on the calm link.",
              "voice": "Phi above eight raised no false alarm on either link. It noticed the crash in one thousand five hundred sixty-nine milliseconds on the calm link.",
              "mark": ["watch"], "line": [1], "set": {"watch": {"value": 0.5}}},
             {"say": "On the jittery link, it waited 3,449 ms. Each link got its own wait from its own history.",
              "voice": "On the jittery link, it waited three thousand four hundred forty-nine milliseconds. Each link got its own wait from its own history.",
              "mark": ["watch"], "line": [5], "set": {"watch": {"value": 0.8}}, "notes": [["top", "each link: its own wait", "mint"]]},
             {"say": "Phi above 12 waited longer: 1,709 and 3,889 ms. A higher threshold gives fewer false alarms and a later warning.",
              "voice": "Phi above twelve waited longer: one thousand seven hundred nine and three thousand eight hundred eighty-nine milliseconds. A higher threshold gives fewer false alarms and a later warning.",
              "mark": ["you"], "line": [2, 6]},
             {"say": "Then Mia stops for a long lunch.",
              "mark": ["mia"]},
         ]},
        # ================= part 3: a pause looks like a crash
        {"part": 2, "title": "A long lunch looks like a fall",
         "chips": ["`DetectorDemo pause`: 4 s at 199 s", "A pause stops the heartbeat thread", "Each detector under 4 s suspects"],
         "show": ALL,
         "code": {"title": "Output of DetectorDemo pause", "lines": cut("box3 run_det",
             "The node freezes for 4 s at 199 s,",
             "  then dies at 300 s",
             "calm LAN: each heartbeat takes 1 to 5 ms",
             "fixed 1,500 ms   1    2500 ms   1509 ms",
             "fixed 3,000 ms   1    1000 ms   3009 ms",
             "fixed 6,000 ms   0       0 ms   6009 ms",
             "phi > 8          1    2440 ms   1999 ms",
             "phi > 12         1    2300 ms   2239 ms")},
         "beats": [
             {"say": "Mia sits down for a long lunch, with her phone in her bag. No text comes, and she is fine.",
              "mark": ["mia"], "dim": ["mia"], "move": [[M_Y, "empty", 0]]},
             {"say": "In the code, that is a pause. A long garbage collection stops the whole program, also the thread that sends heartbeats.",
              "mark": ["mia"], "dim": ["mia"], "notes": [["top", "a pause: the program stops", "sand"]]},
             {"say": "The demo freezes the machine for 4 seconds at 199 seconds. Which detectors raise a false alarm?",
              "voice": "The demo freezes the machine for four seconds at one hundred ninety-nine seconds. Which detectors raise a false alarm?",
              "mark": ["watch"], "dim": ["mia"], "line": [0, 1], "set": {"watch": {"value": 0.9}}},
             {"say": "Both short fixed waits raised one false alarm. So did phi above 8 and phi above 12.",
              "voice": "Both short fixed waits raised one false alarm. So did phi above eight and phi above twelve.",
              "mark": ["heli"], "dim": ["mia"], "line": [3, 4, 6, 7], "set": {"heli": {"fly": True}}, "move": [[Y_H, "req", 0]],
              "notes": [["top", "a false alarm: the pause", "danger"]]},
             {"say": "Only the 6,000 ms wait stayed quiet, and it needed 6,009 ms for the real crash.",
              "voice": "Only the six thousand millisecond wait stayed quiet, and it needed six thousand nine milliseconds for the real crash.",
              "mark": ["watch"], "line": [5], "set": {"watch": {"value": 1}}},
         ]},
        {"part": 2, "title": "A detector only suspects, so suspicion must cost time",
         "chips": ["The 4,000 ms gap stays in the window", "Phi 8: 1,999 ms, not 1,569 ms", "The woken machine still acts"],
         "show": ALL,
         "code": {"title": "Output of DetectorDemo", "lines": cut("box1 box3 run_det",
             "The node dies at 300 s",
             "phi > 8          0       0 ms   1569 ms",
             "The node freezes for 4 s at 199 s,",
             "  then dies at 300 s",
             "phi > 8          1    2440 ms   1999 ms")},
         "beats": [
             {"say": "A paused machine and a dead machine send the same thing: nothing. No better number fixes that.",
              "mark": ["mia"], "dim": ["mia"], "move": [[M_Y, "empty", 0]]},
             {"say": "To never suspect a pause of 4 seconds, you must never suspect a machine before 4 seconds.",
              "voice": "To never suspect a pause of four seconds, you must never suspect a machine before four seconds.",
              "mark": ["watch"], "notes": [["top", "never quick, never fooled", "plain"]]},
             {"say": "The pause also leaves a trace. The gap of about 4,000 ms stays in the window of phi.",
              "voice": "The pause also leaves a trace. The gap of about four thousand milliseconds stays in the window of phi.",
              "mark": ["watch"], "line": [2, 3]},
             {"say": "So phi above 8 needed 1,999 ms for the crash, in place of 1,569. Cassandra drops long gaps for that reason.",
              "voice": "So phi above eight needed one thousand nine hundred ninety-nine milliseconds for the crash, not one thousand five hundred sixty-nine. Cassandra drops long gaps for that reason.",
              "mark": ["watch"], "line": [1, 4], "notes": [["top", "1,999 ms, not 1,569 ms", "danger"]]},
             {"say": "After lunch, Mia walks on. A woken machine also continues its work, maybe still sure that it is the leader.",
              "mark": ["mia"], "set": {"mia": {"climber": "top"}}, "move": [[M_Y, "ping", 0]]},
             {"say": "So a wrong suspicion must cost time, never data. A lease with a token stops the late writes of that machine.",
              "mark": ["heli"], "notes": [["top", "cost time, never data", "mint"]]},
         ]},
        # ================= part 4: SWIM
        {"part": 3, "title": "Your own line can be the broken one",
         "chips": ["n × (n − 1) heartbeats a second", "One verdict rests on one path", "Only A to B is broken"],
         "show": ALLB,
         "beats": [
             {"say": "Now a large group of n machines. If each machine sends heartbeats to each other machine, that is n × (n − 1) messages a second.",
              "voice": "Now a large group of N machines. If each machine sends heartbeats to each other machine, that is N times N minus one messages a second.",
              "mark": ["you"], "notes": [["top", "n × (n−1) a second", "plain"]]},
             {"say": "And each verdict rests on one path. Today your phone line to Mia breaks, and no text reaches you.",
              "mark": ["mia"], "links": {M_Y: "dashed"}, "move": [[M_Y, "empty", 0]],
              "notes": [["left", "only your line is broken", "danger"]]},
             {"say": "But Ben texts Mia, and she answers him at once. So Mia is fine, and only your path is broken.",
              "mark": ["ben"], "links": {M_Y: "dashed"}, "move": [[B_M, "msg", 0], [B_M, "back", 1200, "back"]],
              "notes": [["right", "Ben gets an answer", "mint"]]},
             {"say": "So before you call the rescue, you ask a friend to check. A protocol does exactly that.",
              "mark": ["ben"], "links": {M_Y: "dashed"}},
         ]},
        {"part": 3, "title": "SWIM asks others before it suspects",
         "chips": ["ping, then ping-req to k members", "Suspect, not dead", "An incarnation number refutes it"],
         "flat": {"svg": SEQ_SWIM},
         "beats": [
             {"say": "The protocol is SWIM. It works in periods, and in each period a member pings one random member, the target.",
              "voice": "The protocol is swim. It works in periods, and in each period a member pings one random member, the target.",
              "n": 1, "hi": ["m0"]},
             {"say": "No ack comes in time, so you send a ping request to k other members. Here k is one: Ben.",
              "voice": "No ack comes in time, so you send a ping request to K other members. Here K is one: Ben.",
              "n": 2, "hi": ["m1"]},
             {"say": "Ben pings Mia, and Mia acks Ben.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Ben passes the ack to you, so Mia is not suspect. A heartbeat detector on your phone alone suspects her.",
              "n": 5, "hi": ["m4"]},
             {"say": "If no ack comes back, the target is suspect, not dead. The news spreads by gossip on the pings and acks.",
              "n": 5, "hi": ["p:Mia"]},
             {"say": "The target refutes it with a higher incarnation number, a counter that only it can raise. With no refutation in time, it is dead.",
              "n": 5, "hi": ["p:Mia"]},
         ]},
        {"part": 3, "title": "Sometimes the accuser is the sick one",
         "chips": ["memberlist: 1 s, 500 ms, 3 checks", "Lifeguard: over 50 times fewer alarms", "Not measured: from the sources"],
         "show": ALLB,
         "code": {"title": "memberlist and Lifeguard", "lines": cut("text",
             "a probe each second,",
             "500 ms to wait for an ack,",
             "and 3 indirect checks.",
             "up to 8 seconds between probes",
             "more than 50 times fewer false alarms",
             "after a local pause of more than 5,000 ms")},
         "beats": [
             {"say": "In the paper, the size of the group does not change the time to the first detection. It does not change the load of each member.",
              "mark": ["you", "ben"]},
             {"say": "HashiCorp memberlist uses SWIM. It probes each second, waits 500 ms for an ack, and makes 3 indirect checks.",
              "voice": "HashiCorp memberlist uses swim. It probes each second, waits five hundred milliseconds for an ack, and makes three indirect checks.",
              "mark": ["ben"], "line": [0, 1, 2], "move": [[B_M, "msg", 0], [B_M, "back", 1100, "back"]]},
             {"say": "Sometimes your own phone is the fault. A member with no free processor time misses acks that did arrive.",
              "mark": ["you"], "notes": [["top", "the accuser can be sick", "danger"]]},
             {"say": "With Lifeguard, a member scores its own health, and a sick member probes less often, up to 8 seconds apart.",
              "voice": "With Lifeguard, a member scores its own health, and a sick member probes less often, up to eight seconds apart.",
              "mark": ["you"], "line": [3]},
             {"say": "HashiCorp reported more than 50 times fewer false alarms. After a local pause over 5,000 ms, Cassandra marks no node down.",
              "voice": "HashiCorp reported more than fifty times fewer false alarms. After a local pause over five thousand milliseconds, Cassandra marks no node down.",
              "mark": ["you"], "line": [4, 5], "notes": [["top", "over 50 times fewer alarms", "mint"]]},
             {"say": "Then one day the texts come on time, and Mia is lost.",
              "mark": ["mia"], "move": [[M_Y, "ping", 0]]},
         ]},
        # ================= part 5: gray failure
        {"part": 4, "title": "The timer says all good, and she is lost",
         "chips": ["Health checks pass, real work fails", "The one who suffers sees it", "Heartbeats through a host agent"],
         "show": ALLB, "set": {"mia": {"storm": True}},
         "beats": [
             {"say": "Mia's phone sends all good by a timer. She took a wrong path in a storm, and the texts still come.",
              "mark": ["mia"], "move": [[M_Y, "ping", 0], [M_Y, "ping", 1100]],
              "notes": [["top", "texts come, she is lost", "danger"]]},
             {"say": "Ben pings her phone too, and the phone acks. No check here sees the problem.",
              "mark": ["ben"], "move": [[B_M, "msg", 0], [B_M, "back", 1100, "back"]]},
             {"say": "That is a gray failure: a part passes its health checks and fails at its real work.",
              "mark": ["mia"], "notes": [["top", "a gray failure", "sand"]]},
             {"say": "Researchers at Microsoft call the key idea differential observability. The one who suffers sees the failure, and the one who acts does not.",
              "mark": ["you"], "notes": [["top", "differential observability", "plain"]]},
             {"say": "In one case, a driver bug broke the network inside virtual machines. Their heartbeats came through a host agent, so the detector saw nothing.",
              "mark": ["watch"], "notes": [["top", "users reported it first", "danger"]]},
         ]},
        {"part": 4, "title": "Fan-out 100: 99.8% touch the gray switch",
         "chips": ["`chanceToTouchGray(paths, fanOut)`", "16 switches: 6.3%, 47.6%, 99.8%", "More paths, more chances"],
         "show": ALLB, "set": {"mia": {"storm": True}},
         "code": {"title": "GrayFailure.kt and GrayDemo", "lines": cut("gray box5 run_gray",
             "val missOne = (paths - 1).toDouble() / paths",
             "return 1.0 - missOne.pow(fanOut)",
             "switches fan-out 1   10   100   1,000",
             "16   6.3%   47.6%   99.8%   100.0%",
             "64   1.6%   14.6%   79.3%   100.0%")},
         "beats": [
             {"say": "Now a network with many core switches. When a switch crashes, traffic goes around it.",
              "mark": ["you"]},
             {"say": "When a switch drops some packets and stays up, traffic still goes through it. That switch is gray.",
              "mark": ["watch"], "notes": [["top", "the gray switch stays used", "danger"]]},
             {"say": "A request fans out to m servers, over n switches. It touches the gray switch with the chance 1 − ((n − 1)/n)^m.",
              "voice": "A request fans out to M servers, over N switches. It touches the gray switch with the chance one minus, N minus one over N, to the power M.",
              "mark": ["you"], "line": [0, 1]},
             {"say": "Make a guess for 16 switches. `GrayDemo` gave 6.3% for one request and 47.6% with a fan-out of 10.",
              "voice": "Make a guess for sixteen switches. Gray demo gave six point three percent for one request and forty-seven point six percent with a fan-out of ten.",
              "mark": ["watch"], "line": [2, 3], "notes": [["top", "fan-out 100: 99.8%", "danger"]]},
             {"say": "With a fan-out of 100, it was 99.8%. With 64 switches and a fan-out of 100, it was 79.3%.",
              "voice": "With a fan-out of one hundred, it was ninety-nine point eight percent. With sixty-four switches and a fan-out of one hundred, it was seventy-nine point three percent.",
              "mark": ["you"], "line": [3, 4]},
             {"say": "A fanned-out request is as slow as its slowest part. So one gray switch slows almost each large request.",
              "mark": ["you"], "line": [4]},
             {"say": "Judge health by what customers see: a test payment through the full path each few seconds. Which question does that ask?",
              "mark": ["mia"]},
         ]},
        # ================= part 6: shallow and deep checks
        {"part": 5, "title": "Shallow says alive, deep says able",
         "chips": ["`alive()` against `ready(pool)`", "Shallow 10 of 10 while users got 0%", "The deep check borrows a connection"],
         "show": ALLB,
         "code": {"title": "GrayDemo: users, shallow, deep", "lines": cut("box6 run_gray",
             "0-10    100%   10 of 10   10 of 10",
             "10-20   100%   10 of 10   10 of 10",
             "20-30     0%   10 of 10    0 of 10",
             "30-40     0%   10 of 10    0 of 10",
             "40-50     0%   10 of 10    0 of 10",
             "50-60   100%   10 of 10   10 of 10",
             "60-70   100%   10 of 10   10 of 10")},
         "beats": [
             {"say": "Give each copy two checks. A shallow check asks if Mia's phone is on, and a deep check asks her a real question.",
              "mark": ["you"], "move": [[M_Y, "ping", 0]],
              "notes": [["left", "shallow: is the phone on?", "plain"], ["right", "deep: a real question", "plain"]]},
             {"say": "Part two of `GrayDemo` runs a payments program with 20 database connections and 100 requests a second.",
              "voice": "Part two of gray demo runs a payments program with twenty database connections and one hundred requests a second.",
              "mark": ["mia"], "line": [0, 1, 5, 6]},
             {"say": "From 20 to 50 seconds, each connection is stuck behind a lock, and users got 0%. What does the shallow check say?",
              "voice": "From twenty to fifty seconds, each connection is stuck behind a lock, and users got zero percent. What does the shallow check say?",
              "mark": ["mia"], "line": [2, 3, 4], "move": [[M_Y, "empty", 0]]},
             {"say": "It said 10 of 10 in each window. The web server thread answers it, so it stays green.",
              "voice": "It said ten of ten in each window. The web server thread answers it, so it stays green.",
              "mark": ["watch"], "line": [2, 3, 4], "notes": [["top", "shallow green, users 0%", "danger"]]},
             {"say": "The deep check borrows a connection, as a payment does. It said 0 of 10 from 20 to 50 seconds.",
              "voice": "The deep check borrows a connection, as a payment does. It said zero of ten from twenty to fifty seconds.",
              "mark": ["you"], "line": [2, 3, 4], "notes": [["top", "deep: 0 of 10", "mint"]]},
         ]},
        {"part": 5, "title": "Wire the deep check to readiness, never liveness",
         "chips": ["Liveness: restart. Readiness: stop traffic", "Load balancers fail open", "A deep liveness check restarts all"],
         "callout": ["warn", "Rule", "Wire the deep check to readiness, never to liveness."],
         "show": ALLB,
         "code": {"title": "ReadyCheck.kt (a sketch)", "lines": cut("cmp",
             "fun alive(): Boolean = true",
             "fun ready(pool: DataSource): Boolean =",
             "  try {",
             "    pool.connection.use { c ->",
             "      c.isValid(1) }",
             "  } catch (e: SQLException) {",
             "    false",
             "  }")},
         "beats": [
             {"say": "Kubernetes names the two checks. A failed liveness check restarts the copy, and a failed readiness check only stops its traffic.",
              "mark": ["you"], "line": [0, 1], "notes": [["left", "liveness: restart", "plain"], ["right", "readiness: stop traffic", "plain"]]},
             {"say": "The deep check has its own risk. When the shared database is slow, each copy fails it at the same moment.",
              "mark": ["mia"], "line": [2, 3, 4, 5, 6], "notes": [["top", "all copies fail at once", "danger"]]},
             {"say": "A load balancer that removes all copies turns a slow database into a full outage. The load balancers of AWS fail open.",
              "voice": "A load balancer that removes all copies turns a slow database into a full outage. The load balancers of A W S fail open.",
              "mark": ["heli"], "notes": [["top", "fail open: traffic to all", "mint"]]},
             {"say": "Wired to liveness, a deep check restarts each copy at once, and the new copies load the slow database more.",
              "mark": ["heli"], "set": {"heli": {"fly": True}}, "move": [[Y_H, "req", 0]], "notes": [["top", "a deep liveness check: restarts", "danger"]]},
             {"say": "So wire the deep check to readiness only.",
              "mark": ["you"], "line": [1]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "17 tests fail, then pass", "Three files, two demos"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("text box1 box5",
             "./gradlew :sim:test --tests 'sfz.dist.l02.*'",
             "17 tests ran and 17 failed",
             "labs/sim/src/main/kotlin/sfz/dist/l02/Detectors.kt",
             "labs/sim/src/main/kotlin/sfz/dist/l02/GrayFailure.kt",
             "Write FixedTimeoutDetector (exercise 1).",
             "Run the tests: 5 pass.",
             "Run the tests until all 17 pass.",
             "./gradlew :sim:demo -Pmain=sfz.dist.l02.demo.DetectorDemoKt",
             "-Pargs='pause'",
             "./gradlew :sim:demo -Pmain=sfz.dist.l02.demo.GrayDemoKt")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, and all 17 fail at first.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, and all seventeen fail at first.",
              "line": [0, 1]},
             {"say": "Open `Detectors.kt` and `GrayFailure.kt`. The file `Heartbeats.kt` is given.",
              "voice": "Open detectors dot K T and gray failure dot K T. The file heartbeats dot K T is given.",
              "line": [2, 3]},
             {"say": "Write the fixed timeout detector first, and five tests pass. Then write phi and the chance to touch the gray switch.",
              "line": [4, 5]},
             {"say": "Run the tests until all 17 pass.",
              "voice": "Run the tests until all seventeen pass.",
              "line": [6]},
             {"say": "Last, run `DetectorDemo`, then again with `pause`, and run `GrayDemo`. Each run prints the same lines, because the demos use a fixed seed.",
              "voice": "Last, run detector demo, then again with pause, and run gray demo. Each run prints the same lines, because the demos use a fixed seed.",
              "line": [7, 8, 9]},
         ]},
        {"part": 5, "title": "Next Saturday, you ask before you call",
         "chips": ["Timeout from the gaps you measure", "Ask others, then suspect", "A liveness probe that calls the database"],
         "show": ALLB,
         "beats": [
             {"say": "The next Saturday, a text from Mia is late. You do not call the rescue at once.",
              "mark": ["watch"], "move": [[M_Y, "empty", 0]], "set": {"watch": {"value": 0.7}}},
             {"say": "Her own history sets your wait, and you ask Ben to check. Then you ask Mia a real question, not her timer.",
              "mark": ["ben"], "move": [[B_M, "msg", 0], [B_M, "back", 1200, "back"]],
              "notes": [["top", "history, Ben, a real question", "mint"]]},
             {"say": "Kafka, etcd, Cassandra and Consul each have a failure detector, and so has your load balancer.",
              "mark": ["you"]},
             {"say": "In your code, look up one timeout, and compare it with the gaps that you measure on the real machines.",
              "mark": ["watch"], "notes": [["top", "your timeout against your gaps", "sand"]]},
             {"say": "Then look at your health checks: does a liveness probe call the database? Which question does each check answer?",
              "mark": ["mia"], "notes": [["top", "which question does it answer?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"nothing", "thing", "string", "morning", "warning", "ping"}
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
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/dist-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
