#!/usr/bin/env python3
"""The story video of found-04, "Describing load: the home timeline": writes content/story/found-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/found04_stage.py): the same mail room, the same
people and the same objects, and it plays alone.

The plan:
- The place: the mail room of your social app at the morning rush. Each person wants new letters fast. The mail room is the home timeline.
- The people: Cleo, who comes for her mail; Zoe, a sender with 67,725 followers; Ben, who follows 4,000 senders.
- The stake: the room is planned for the mean sender (50.8 followers). One post of Zoe holds up the clerks, and the mail of each person behind her is late.
- Steps 1 to 3 (part 1): the room and the stake; a rate alone is not enough (2 KB payments against 50 MB downloads), the four kinds of load parameters and the peak; the spread of the demo (mean 50.8, p50 21, p99 457, max 67,725).
- Steps 4 to 6 (part 2): one pile per sender is fan-out on read (FanOutOnRead); a sequence diagram of one read that waits for its slowest lookup (0.99^200 = 0.13, 87%); 400 million lookups a second in the round model and 3,048 work per post in the demo; search stays on the read path.
- Steps 7 to 9 (part 3): one pigeonhole per person is fan-out on write, a materialized view (FanOutOnWrite); reads come more often than posts (1.16 million writes, 345 times less, 3,048 against 111, and 26 against 51 at 0.5 reads); Twitter in 2012 and the pop singer with 31 million followers (108 s).
- Steps 10 to 13 (part 4): one queue of clerks, Zoe's post needs 13.5 s and the letters behind her wait (deliverySeconds); the line W x d = 25,000 (celebrityThreshold); the table by the door, a hybrid (Hybrid), 4.7 s and 3.1 lookups; a line at 2,000 gives 0.4 s, 10.4 lookups and 157 accounts, and more total work (111 against 235).
- Steps 14 and 15 (part 5): Ben the heavy follower and the Bluesky rule min(2000 / follows, 1) (lossFactor); 5 to 10 minutes became less than 10 seconds; 50.4 writes against 50.8 in the lab; the picture breaks.
- Step 16: how to do it: the lab command, 9 tests that fail, the two files, the tests that pass, the demo with a line of 2,000.
- The first fix that fails: the pigeonholes. They make each read one lookup, but one post of Zoe keeps the clerks busy for 13.5 seconds, and the mail behind it waits.
- The turn: senders above copies a second times the deadline (25,000 followers) put their letters on a table by the door, and each follower takes one on the way out. The slowest delivery drops to 4.7 seconds.
- The real thing: FanOutOnRead, FanOutOnWrite, deliverySeconds, celebrityThreshold, Hybrid and lossFactor of the lab, and the output of TimelineCostDemo, in code panels.
- The cost or the limit: a read costs 3.1 lookups in place of 1, the total work goes from 111 to 235, a lower line makes reads dearer (10.4 lookups), and the heavy follower Ben gets only half of his copies.
- The return: the next morning, Zoe posts again and Cleo gets her mail in time. In your code, look for the count per key up to its maximum: which key is your Zoe?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from found04_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-found-03/runs4")
LESSON = json.loads((ROOT / "content/lessons/found-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "read": (LAB / "main/kotlin/sfz/found/l04/Timelines.kt").read_text(),
    "sol": (LAB / "solution/kotlin/sfz/found/l04/Designs.kt").read_text(),
    "deliv": (LAB / "solution/kotlin/sfz/found/l04/Delivery.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/found/l04/TimelinesTest.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/found/l04/demo/TimelineCostDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n"
             + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "note": (ROOT / "brief/retrofit/found-04.md").read_text(),
    # the first command of the lab, as the lesson says it ("from the labs folder")
    "task": "cd labs",
}
if RUN.exists():   # the raw measured output, when this computer still has it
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


A_P, P_C, A_H, H_C, T_C, H_B, A_Q, Q_H = "ap", "pc", "ah", "hc", "tc", "hb", "aq", "qh"
ROOM = ["ana", "pile", "holes", "cleo"]
ALL_LINKS = [A_P, P_C, A_H, H_C, T_C, H_B, A_Q, Q_H]


def links(*on):
    """Each link hidden, except the links named (solid)."""
    return {k: ("solid" if k in on else "hide") for k in ALL_LINKS}


FULL = [{"n": 2}, {"n": 3}, {"n": 2}, {"n": 3}, {"n": 2}, {"n": 1}]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the one queue of the clerks, from Zoe to the pigeonholes, and a stopwatch for the slowest delivery
things["queue"] = {"kind": "Conveyor", "at": [-1, 7], "phone": None, "name": "One queue", "tag": "over",
                   "opts": {"axis": "U", "cells": 2, "items": []}}
things["watch"] = {"kind": "Stopwatch", "at": [4, -11], "phone": None, "name": "Slowest delivery",
                   "opts": {"value": 0.0}}
things["table"]["at"] = [12, -4]   # a little further from the pigeonholes, so that its door is clear of their name
LINKS = dict(STAGE["links"])
LINKS[A_Q] = ["ana", "queue", {"heads": "end"}]
LINKS[Q_H] = ["queue", "holes", {"heads": "end"}]

SEQ_READ = seq(["Cleo", "App", "posts table"], [
    {"from": "Cleo", "to": "App", "label": "my home timeline?"},
    {"from": "App", "to": "posts table", "label": "lookup: Zoe"},
    {"from": "posts table", "to": "App", "label": "new posts", "kind": "reply"},
    {"from": "App", "to": "posts table", "label": "lookup: next sender"},
    {"from": "posts table", "to": "App", "label": "slow answer", "kind": "reply"},
    {"from": "App", "to": "posts table", "label": "lookup: sender 200"},
    {"from": "posts table", "to": "App", "label": "new posts", "kind": "reply"},
    {"from": "App", "to": "Cleo", "label": "the newest 50", "kind": "reply"},
], label="Fan-out on read: one read makes one lookup for each account followed, and waits for the slowest")

STORY = {
    "slug": "found-04", "lesson": "found-04", "section": 0,
    "title": "One mail room, one large sender: describing load",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": LINKS,
    "steps": [
        # ================= part 1: load parameters
        {"part": 0, "title": "Cleo wants her mail fast at the morning rush",
         "chips": ["The home timeline of a social app", "Each person reads new posts", "One sender can delay all mail"],
         "show": ROOM, "links": links(),
         "beats": [
             {"say": "It is the morning rush in the mail room of your social app. Cleo comes in and wants her new letters fast.",
              "mark": ["cleo"], "notes": [["top", "your mail room", "sand"]]},
             {"say": "Her letters come from the senders that she follows. Zoe is one of them, and Zoe has very many followers.",
              "mark": ["ana"]},
             {"say": "In the code, the mail room is the home timeline. It shows the recent posts of each account that a user follows.",
              "mark": ["holes"], "notes": [["top", "the mail room: home timelines", "sand"]]},
             {"say": "You plan the room for the usual sender. Then one post of Zoe can make the mail of each person late.",
              "mark": ["ana"], "notes": [["top", "one sender delays all mail", "danger"]]},
             {"say": "So before you choose a design, you must describe the load of the room. How do you do that?",
              "mark": ["pile"]},
         ]},
        {"part": 0, "title": "A rate alone does not describe the load",
         "chips": ["Rates, sizes, ratios, counts per key", "2,000 requests: 4 MB/s or 100 GB/s", "The same rate, two systems"],
         "show": ROOM, "links": links(),
         "code": {"title": "Four kinds of load parameters", "lines": cut("text",
             "rates: requests a second, posts a day;",
             "sizes: bytes per request, rows per query;",
             "ratios: reads per write;",
             "counts per key: followers per account,")},
         "beats": [
             {"say": "Take 2,000 requests a second. If each one is a card payment of about 2 KB, the system moves 4 MB a second.",
              "voice": "Take two thousand requests a second. If each one is a card payment of about two kilobytes, the system moves four megabytes a second.",
              "mark": ["cleo"]},
             {"say": "If each one is a download of 50 MB of statements, it moves 100 GB a second. The rate is the same, and the systems are very different.",
              "voice": "If each one is a download of fifty megabytes of statements, it moves one hundred gigabytes a second. The rate is the same, and the systems are very different.",
              "mark": ["cleo"], "notes": [["top", "same rate, two systems", "danger"]]},
             {"say": "So describe load with load parameters: the few numbers that decide the cost.",
              "mark": ["pile"], "notes": [["top", "load parameters", "plain"]], "line": [0, 1, 2, 3]},
             {"say": "They come in four kinds: rates, sizes, ratios and counts per key. In this room, a count per key is the followers of each sender.",
              "mark": ["ana"], "line": [3]},
             {"say": "Give the peak too. In 2012, Twitter got about 5,000 posts a second on an average day.",
              "voice": "Give the peak too. In twenty twelve, Twitter got about five thousand posts a second on an average day.",
              "mark": ["pile"]},
             {"say": "It got 7,000 at the daily peak, and more than 12,000 during large events.",
              "voice": "It got seven thousand at the daily peak, and more than twelve thousand during large events.",
              "mark": ["pile"], "notes": [["top", "5,000 average, 12,000 at events", "plain"]]},
         ]},
        {"part": 0, "title": "The mean sender has 50.8 followers, Zoe 67,725",
         "chips": ["The demo prints followers per account", "Mean 50.8, p50 21, max 67,725", "The mean hides the key that breaks it"],
         "show": ROOM, "links": links(),
         "callout": ["insight", "Rule", "Describe a count per key as a spread, up to its maximum."],
         "code": {"title": "Output of TimelineCostDemo", "lines": cut("box1 run_default",
             "users                  100,000",
             "follow edges           5,079,000",
             "followers per account  mean 50.8",
             "  p50 21   p99 457   p99.9 2,733",
             "  max 67,725",
             "follows per account    mean 50.8",
             "  max 4,000")},
         "beats": [
             {"say": "The lab builds a pretend network of 100,000 users. Each user follows 50 accounts, and a few accounts get most of the follows.",
              "voice": "The lab builds a pretend network of one hundred thousand users. Each user follows fifty accounts, and a few accounts get most of the follows.",
              "mark": ["pile"], "line": [0, 1]},
             {"say": "Make a guess: how many followers does the mean sender have?",
              "mark": ["pile"]},
             {"say": "The mean is 50.8, and the median sender has 21. Of 100 senders, 99 have 457 or fewer.",
              "voice": "The mean is fifty point eight, and the median sender has twenty-one. Of one hundred senders, ninety-nine have four hundred fifty-seven or fewer.",
              "mark": ["pile"], "line": [2, 3], "notes": [["left", "mean 50.8, p50 21", "plain"]]},
             {"say": "Then you find Zoe, the largest sender. She has 67,725 followers, more than 1,300 times the mean.",
              "voice": "Then you find Zoe, the largest sender. She has sixty-seven thousand seven hundred twenty-five followers, more than thirteen hundred times the mean.",
              "mark": ["ana"], "line": [4], "notes": [["top", "max: Zoe, 67,725 followers", "danger"]]},
             {"say": "Each design costs about the same for the median sender. The designs differ on that last number.",
              "mark": ["ana"], "line": [2, 3, 4]},
             {"say": "The mean hides the key that breaks the design. So how does Cleo get her mail today?",
              "mark": ["cleo"]},
         ]},
        # ================= part 2: fan-out on read
        {"part": 1, "title": "One pile per sender makes each read slow",
         "chips": ["`posts` joined with `follows`", "1 write per post, 50.8 lookups per read", "4,000 lookups for a heavy reader"],
         "show": ROOM, "links": links(A_P, P_C),
         "code": {"title": "Timelines.kt", "lines": cut("read",
             "fun post(author: Int, postId: Long) {",
             "  postsBy[author] += postId",
             "  work.writes++",
             "fun homeTimeline(user: Int, limit: Int)",
             "  for (followee in graph.followees(user)) {",
             "    work.lookups++",
             "  merged += recent(postsBy[followee], limit)",
             "  merged.sortedDescending().take(limit)")},
         "beats": [
             {"say": "The first plan keeps one pile of letters for each sender. Zoe writes a letter, and it goes on her own pile.",
              "mark": ["pile"], "move": [[A_P, "req", 0]], "line": [0, 1, 2],
              "notes": [["left", "one pile per sender", "sand"]]},
             {"say": "Cleo comes in. A clerk goes through the pile of each sender that she follows, and picks out the new letters.",
              "mark": ["cleo"], "move": [[P_C, "back", 0], [P_C, "back", 600], [P_C, "back", 1200]], "line": [3, 4]},
             {"say": "That design is fan-out on read. One read causes one lookup for each account that the reader follows.",
              "mark": ["cleo"], "line": [5], "notes": [["top", "fan-out on read", "plain"]]},
             {"say": "In the code, the piles are a posts table, and the follows are a follows table. A read joins the two.",
              "mark": ["pile"], "line": [6]},
             {"say": "It sorts by time and keeps the newest 50. A post costs one write, and a read costs 50.8 lookups on average.",
              "voice": "It sorts by time and keeps the newest fifty. A post costs one write, and a read costs fifty point eight lookups on average.",
              "mark": ["pile"], "line": [2, 7], "notes": [["top", "50.8 lookups per read", "plain"]]},
         ]},
        {"part": 1, "title": "A read waits for its slowest lookup",
         "chips": ["One lookup per account followed", "0.99^200 = 0.13", "87% of reads wait"],
         "flat": {"svg": SEQ_READ},
         "beats": [
             {"say": "Here is one read, in order. Cleo asks the app for her timeline, and the app looks up the pile of Zoe.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then it looks up the next sender. Take each lookup as slow one time in 100, and this one is slow.",
              "voice": "Then it looks up the next sender. Take each lookup as slow one time in one hundred, and this one is slow.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Cleo follows 200 accounts, so the app makes 200 lookups. The read waits for the slowest one.",
              "voice": "Cleo follows two hundred accounts, so the app makes two hundred lookups. The read waits for the slowest one.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "A read is fast only when all 200 lookups are fast. 0.99 to the power of 200 is 0.13.",
              "voice": "A read is fast only when all two hundred lookups are fast. Zero point nine nine to the power of two hundred is zero point one three.",
              "n": 8, "hi": ["m7"]},
             {"say": "So about 87% of the reads wait for at least one slow lookup.",
              "voice": "So about eighty-seven percent of the reads wait for at least one slow lookup.",
              "n": 8, "hi": ["m4", "m7"]},
         ]},
        {"part": 1, "title": "Two million reads cost 400 million lookups",
         "chips": ["2,000,000 reads x 200 follows", "3,048 work per post in the demo", "Right for search, wrong here"],
         "show": ROOM, "links": links(A_P, P_C),
         "code": {"title": "Output of TimelineCostDemo", "lines": cut("box2 run_default",
             "writes per post     lookups per read",
             "fan-out on read        1.0         1",
             "  ... 50.8    4,000          3,048",
             "1 + 60 x 50.8 = 3,048")},
         "beats": [
             {"say": "Now take a model with round numbers. 10 million users are online, and each one refreshes every 5 seconds.",
              "voice": "Now take a model with round numbers. Ten million users are online, and each one refreshes every five seconds.",
              "mark": ["cleo"]},
             {"say": "That is 2 million reads a second. Each user follows 200 accounts: 400 million lookups a second.",
              "voice": "That is two million reads a second. Each user follows two hundred accounts: four hundred million lookups a second.",
              "mark": ["cleo"], "move": [[P_C, "back", 0], [P_C, "back", 400], [P_C, "back", 800]],
              "notes": [["top", "400 million lookups a second", "danger"]]},
             {"say": "The lab demo counts the same cost. A post costs one write, and a read costs 50.8 lookups, up to 4,000.",
              "voice": "The lab demo counts the same cost. A post costs one write, and a read costs fifty point eight lookups, up to four thousand.",
              "mark": ["pile"], "line": [0, 1, 2]},
             {"say": "With 60 reads for each post, the work per post is 3,048.",
              "voice": "With sixty reads for each post, the work per post is three thousand forty-eight.",
              "mark": ["pile"], "line": [3]},
             {"say": "Fan-out on read is still right for search. Nobody can prepare the answer to a search that nobody typed yet.",
              "mark": ["pile"]},
             {"say": "But Cleo asks the same question every few seconds. Can the clerks sort her mail early?",
              "mark": ["cleo"]},
         ]},
        # ================= part 3: fan-out on write
        {"part": 2, "title": "A pigeonhole per person makes a read one move",
         "chips": ["A ready-made timeline per user", "1 lookup per read", "Each post pays for it"],
         "show": ROOM, "links": links(A_H, H_C),
         "code": {"title": "Designs.kt", "lines": cut("sol",
             "fun post(author: Int, postId: Long) {",
             "  for (follower in graph.followers(author))",
             "    val timeline = timelines[follower]",
             "    timeline.addFirst(postId)",
             "    if (timeline.size > cap)",
             "      timeline.removeLast()",
             "    work.writes++",
             "return timelines[user].take(limit)")},
         "beats": [
             {"say": "So the clerks try a second plan. Each person gets a pigeonhole, and a clerk copies each letter to each follower.",
              "mark": ["holes"], "move": [[A_H, "req", 0], [A_H, "req", 500], [A_H, "req", 1000]], "line": [0, 1, 2, 3],
              "set": {"holes": {"bins": FULL}}, "notes": [["right", "one pigeonhole per person", "sand"]]},
             {"say": "Cleo takes her mail in one move. That design is fan-out on write.",
              "mark": ["cleo"], "move": [[H_C, "back", 0]], "line": [7], "notes": [["top", "fan-out on write", "plain"]]},
             {"say": "In the code, a pigeonhole is a list of post ids for one user, newest first. It keeps at most 800 posts.",
              "voice": "In the code, a pigeonhole is a list of post ids for one user, newest first. It keeps at most eight hundred posts.",
              "mark": ["holes"], "line": [3, 4, 5]},
             {"say": "The pigeonhole is derived data. The app can delete it and build it again from the posts and the follows.",
              "mark": ["holes"]},
             {"say": "Such a stored answer is a materialized view. It makes reads cheap, and each post pays for it.",
              "mark": ["holes"], "line": [6], "notes": [["top", "a materialized view", "sand"]]},
         ]},
        {"part": 2, "title": "Reads come far more often than posts",
         "chips": ["1.16 million writes a second", "345 times less work", "Fewer reads: fan-out on read wins"],
         "show": ROOM, "links": links(A_H, H_C), "set": {"holes": {"bins": FULL}},
         "code": {"title": "Output of TimelineCostDemo", "lines": cut("box3 run_default run_args-25000_0.5",
             "writes per post     lookups per read",
             "fan-out on read        1.0         1",
             "fan-out on write      50.8    67,725",
             "Work per post falls from 3,048 to 111",
             "With 0.5 reads per post:",
             "does less work: 26 against 51")},
         "beats": [
             {"say": "In the model, 500 million posts a day is about 5,800 posts a second.",
              "voice": "In the model, five hundred million posts a day is about five thousand eight hundred posts a second.",
              "mark": ["ana"]},
             {"say": "Each post goes to 200 followers: about 1.16 million writes a second. That is about 345 times less work.",
              "voice": "Each post goes to two hundred followers: about one point one six million writes a second. That is about three hundred forty-five times less work.",
              "mark": ["holes"], "move": [[A_H, "req", 0], [A_H, "req", 500]], "notes": [["top", "345 times less work", "mint"]]},
             {"say": "Why so large a gap? The follower count is on both sides: one write per follower, or one lookup per follower.",
              "mark": ["holes"], "line": [1, 2]},
             {"say": "So the question is which occurs more often, a post or a read. Users read far more often than their friends post.",
              "mark": ["cleo"], "move": [[H_C, "back", 0]]},
             {"say": "The demo agrees: the work per post falls from 3,048 to 111.",
              "voice": "The demo agrees: the work per post falls from three thousand forty-eight to one hundred eleven.",
              "mark": ["holes"], "line": [3]},
             {"say": "Make a guess: what if users read half as often as they post? Then fan-out on read wins, 26 against 51.",
              "voice": "Make a guess: what if users read half as often as they post? Then fan-out on read wins, twenty-six against fifty-one.",
              "mark": ["pile"], "line": [4, 5]},
         ]},
        {"part": 2, "title": "A pop singer posts, and copies take 108 seconds",
         "chips": ["Redis lists, at most 800 entries", "3.5 s to reach 1 million", "31 million copies: 108 s"],
         "show": ROOM, "links": links(A_H, H_C), "set": {"holes": {"bins": FULL}},
         "beats": [
             {"say": "Twitter ran this design in 2012. Each home timeline was a list in Redis, and each post was stored on 3 machines.",
              "voice": "Twitter ran this design in twenty twelve. Each home timeline was a list in Redis, and each post was stored on three machines.",
              "mark": ["holes"], "notes": [["right", "Redis lists, 800 entries", "plain"]]},
             {"say": "Twitter served about 300,000 timeline reads a second. The goal was to deliver each post within 5 seconds.",
              "voice": "Twitter served about three hundred thousand timeline reads a second. The goal was to deliver each post within five seconds.",
              "mark": ["cleo"], "move": [[H_C, "back", 0]], "notes": [["top", "goal: within 5 s", "plain"]]},
             {"say": "Delivery to 1 million followers took 3.5 seconds at the median.",
              "voice": "Delivery to one million followers took three point five seconds at the median.",
              "mark": ["holes"], "move": [[A_H, "req", 0], [A_H, "req", 400]]},
             {"say": "Then a pop singer with 31 million followers posts. One post is 31 million writes: about 108 seconds.",
              "voice": "Then a pop singer with thirty-one million followers posts. One post is thirty-one million writes: about one hundred eight seconds.",
              "mark": ["ana"], "move": [[A_H, "heavy", 0]], "notes": [["top", "31 million copies: 108 s", "danger"]]},
             {"say": "Twitter reported deliveries of up to 5 minutes at p99. In your room, Zoe posts too.",
              "voice": "Twitter reported deliveries of up to five minutes at P ninety-nine. In your room, Zoe posts too.",
              "mark": ["ana"]},
         ]},
        # ================= part 4: the celebrity problem and the hybrid
        {"part": 3, "title": "Zoe's post holds up each letter behind it",
         "chips": ["One queue, in order", "67,725 / 5,000 = 13.5 s", "The pigeonholes fail for Zoe"],
         "show": ROOM + ["queue", "watch"], "links": links(A_Q, Q_H, H_C),
         "set": {"holes": {"bins": FULL}, "queue": {"items": ["orange", "orange"]}},
         "code": {"title": "Delivery.kt", "lines": cut("deliv",
             "var queueFreeAt = 0.0",
             "return posts.map { p ->",
             "  val start = maxOf(p.atSecond, queueFreeAt)",
             "  val finish = start +",
             "    p.writes / writesPerSecond",
             "  queueFreeAt = finish",
             "  finish - p.atSecond")},
         "beats": [
             {"say": "The clerks take letters from one queue, in order. Together, they make 5,000 copies a second.",
              "voice": "The clerks take letters from one queue, in order. Together, they make five thousand copies a second.",
              "mark": ["queue"], "move": [[A_Q, "req", 0], [Q_H, "req", 700]], "line": [0, 1],
              "notes": [["left", "one queue: the fan-out workers", "sand"]]},
             {"say": "Zoe posts. Make a guess: how long do her copies take?",
              "mark": ["ana"], "move": [[A_Q, "heavy", 0]]},
             {"say": "Her post needs 67,725 copies. That is 13.5 seconds, with an empty queue.",
              "voice": "Her post needs sixty-seven thousand seven hundred twenty-five copies. That is thirteen point five seconds, with an empty queue.",
              "mark": ["watch"], "set": {"watch": {"value": 0.9}}, "line": [3, 4],
              "notes": [["top", "67,725 / 5,000: 13.5 s", "danger"]]},
             {"say": "Each letter behind Zoe waits for her copies. In the code, a post starts at its arrival or when the queue is free.",
              "mark": ["queue"], "set": {"queue": {"items": ["red", "orange", "orange"]}}, "line": [2, 5, 6]},
             {"say": "So the pigeonholes fail for one sender. One key that holds up each other key: that is the celebrity problem.",
              "mark": ["ana"], "notes": [["top", "the celebrity problem", "danger"]]},
         ]},
        {"part": 3, "title": "Draw the line at copies a second times deadline",
         "chips": ["`celebrityThreshold` = W x d", "5,000 x 5 = 25,000 followers", "Five accounts above the line"],
         "show": ROOM + ["queue", "watch"], "links": links(A_Q, Q_H, H_C),
         "set": {"holes": {"bins": FULL}, "queue": {"items": ["orange", "orange"]}, "watch": {"value": 0.9}},
         "code": {"title": "TimelineCostDemo.kt, Delivery.kt", "lines": cut("demo deliv",
             "const val WRITES_PER_SECOND = 5_000.0",
             "const val DEADLINE_SECONDS = 5.0",
             "fun celebrityThreshold(",
             "  writesPerSecond: Double,",
             "  deadlineSeconds: Double): Long =",
             "  floor(writesPerSecond * deadlineSeconds)")},
         "beats": [
             {"say": "Where does the line go? Start from the deadline: a post must reach each follower within 5 seconds.",
              "voice": "Where does the line go? Start from the deadline: a post must reach each follower within five seconds.",
              "mark": ["watch"], "line": [1]},
             {"say": "The clerks make W copies a second, and the deadline is d seconds. No post with more than W times d followers can arrive in time.",
              "mark": ["queue"], "line": [0, 1]},
             {"say": "In the demo, W is 5,000 and d is 5. So the line is at 25,000 followers.",
              "voice": "In the demo, W is five thousand and d is five. So the line is at twenty-five thousand followers.",
              "mark": ["ana"], "line": [5], "notes": [["top", "W x d = 25,000", "plain"]]},
             {"say": "In the lab, `celebrityThreshold` multiplies the two and rounds down. Five accounts of the network are above the line.",
              "voice": "In the lab, celebrity threshold multiplies the two and rounds down. Five accounts of the network are above the line.",
              "mark": ["ana"], "line": [2, 3, 4, 5]},
             {"say": "Zoe is one of the five. Her letters still need a way to Cleo.",
              "mark": ["cleo"]},
         ]},
        {"part": 3, "title": "Zoe's letters wait on a table by the door",
         "chips": ["Store once, merge at read time", "Slowest delivery: 4.7 s", "3.1 lookups per read"],
         "show": ROOM + ["table", "watch"], "links": links(A_H, H_C, T_C),
         "set": {"holes": {"bins": FULL}, "watch": {"value": 0.9}},
         "code": {"title": "Designs.kt, class Hybrid", "lines": cut("sol",
             "if (isCelebrity(author)) {",
             "  celebrityPosts.getOrPut(author)",
             "    { ArrayList() } += postId",
             "  work.writes++",
             "  return",
             "}",
             "for (celebrity in celebritiesFollowed[user])",
             "  merged += recent(celebrityPosts[celebrity]")},
         "beats": [
             {"say": "Above the line, letters do not go into the pigeonholes. They go on a table by the door, one time.",
              "mark": ["table"], "set": {"table": {"letters": 2}}, "line": [0, 1, 2, 3, 4],
              "notes": [["right", "the table by the door", "sand"]]},
             {"say": "Each follower takes a copy on the way out. Cleo reads her pigeonhole and the table, and merges the two.",
              "mark": ["cleo"], "set": {"table": {"letters": 2}}, "move": [[T_C, "back", 0], [H_C, "back", 400]], "line": [6, 7]},
             {"say": "That mix is a hybrid. Twitter described the same plan in 2012: no fan-out for the largest accounts.",
              "voice": "That mix is a hybrid. Twitter described the same plan in twenty twelve: no fan-out for the largest accounts.",
              "mark": ["table"], "set": {"table": {"letters": 2}}, "notes": [["top", "a hybrid: merge at read", "plain"]]},
             {"say": "The slowest delivery drops from 13.5 seconds to 4.7. Cleo's mail is on time again.",
              "voice": "The slowest delivery drops from thirteen point five seconds to four point seven. Cleo's mail is on time again.",
              "mark": ["watch"], "set": {"table": {"letters": 2}, "watch": {"value": 0.32}},
              "notes": [["top", "slowest: 4.7 s, was 13.5", "mint"]]},
             {"say": "The price is on the read: a read now costs 3.1 lookups on average, not one.",
              "voice": "The price is on the read: a read now costs three point one lookups on average, not one.",
              "mark": ["cleo"], "set": {"table": {"letters": 2}, "watch": {"value": 0.32}}},
         ]},
        {"part": 3, "title": "A lower line buys speed with dearer reads",
         "chips": ["Line at 2,000: 157 celebrities", "Slowest delivery 0.4 s", "10.4 lookups per read"],
         "show": ROOM + ["table", "watch"], "links": links(A_H, H_C, T_C),
         "set": {"holes": {"bins": FULL}, "table": {"letters": 2}, "watch": {"value": 0.32}},
         "code": {"title": "Output of TimelineCostDemo", "lines": cut("run_default run_args-2000_60 box3 box4",
             "fan-out on write      50.8    67,725",
             "  ... 1            111         13.5 s",
             "hybrid > 25,000       48.3    23,691",
             "  ... 6            235          4.7 s",
             "hybrid > 2,000        41.0     1,978",
             "  ... 157            663          0.4 s",
             "(more than 2,000 followers): 157 accounts")},
         "beats": [
             {"say": "Make a guess: what happens with a line at 2,000 followers?",
              "voice": "Make a guess: what happens with a line at two thousand followers?",
              "mark": ["ana"]},
             {"say": "The slowest delivery falls to 0.4 seconds. But 157 accounts now wait on the table.",
              "voice": "The slowest delivery falls to zero point four seconds. But one hundred fifty-seven accounts now wait on the table.",
              "mark": ["table"], "set": {"table": {"letters": 3}, "watch": {"value": 0.05}}, "line": [4, 5, 6]},
             {"say": "So a read costs 10.4 lookups on average, and up to 157.",
              "voice": "So a read costs ten point four lookups on average, and up to one hundred fifty-seven.",
              "mark": ["cleo"], "set": {"table": {"letters": 3}, "watch": {"value": 0.05}},
              "move": [[T_C, "back", 0], [T_C, "back", 400], [T_C, "back", 800]], "line": [5],
              "notes": [["top", "faster delivery, dearer reads", "danger"]]},
             {"say": "The total work goes up too. It is 111 for the pigeonholes, and 235 for the hybrid at 25,000.",
              "voice": "The total work goes up too. It is one hundred eleven for the pigeonholes, and two hundred thirty-five for the hybrid at twenty-five thousand.",
              "mark": ["holes"], "set": {"table": {"letters": 3}, "watch": {"value": 0.05}}, "line": [1, 3]},
             {"say": "The hybrid does more work in this model, and it meets the deadline. Now look at the other end of the room.",
              "mark": ["watch"], "set": {"table": {"letters": 3}, "watch": {"value": 0.05}}},
         ]},
        # ================= part 5: the heavy follower and lossy fan-out
        {"part": 4, "title": "Ben follows 4,000 senders and gets every copy",
         "chips": ["`min(2000 / follows, 1)`", "4,000 follows: half of the writes", "A fair sample, not all"],
         "show": ["ana", "pile", "holes", "ben", "table"], "links": links(A_H, H_B),
         "set": {"holes": {"bins": FULL}, "table": {"letters": 2}},
         "code": {"title": "Designs.kt", "lines": cut("sol",
             "fun lossFactor(follows: Int,",
             "  reasonableLimit: Int = 2_000): Double =",
             "  if (follows <= 0) 1.0",
             "  else minOf(reasonableLimit.toDouble()",
             "    / follows, 1.0)")},
         "beats": [
             {"say": "Ben comes in. He follows 4,000 senders, so each of their letters means one more copy for his pigeonhole.",
              "voice": "Ben comes in. He follows four thousand senders, so each of their letters means one more copy for his pigeonhole.",
              "mark": ["ben"], "move": [[A_H, "req", 0], [H_B, "req", 300], [H_B, "req", 800]],
              "notes": [["top", "Ben: a heavy follower", "sand"]]},
             {"say": "Bluesky met this problem in February 2025. It had about 32 million users, and one timeline write took about 600 microseconds.",
              "voice": "Bluesky met this problem in February twenty twenty-five. It had about thirty-two million users, and one timeline write took about six hundred microseconds.",
              "mark": ["holes"]},
             {"say": "Users who followed very many accounts made the machines that held their timelines slow.",
              "mark": ["ben"], "move": [[H_B, "req", 0], [H_B, "req", 300], [H_B, "req", 600]]},
             {"say": "So Bluesky gives each user a share of the writes: 2,000 divided by the follows, at most one.",
              "voice": "So Bluesky gives each user a share of the writes: two thousand divided by the follows, at most one.",
              "mark": ["ben"], "line": [0, 1, 3, 4]},
             {"say": "Ben follows 4,000, so he gets half of the writes. A user who follows 200 gets all of them.",
              "voice": "Ben follows four thousand, so he gets half of the writes. A user who follows two hundred gets all of them.",
              "mark": ["ben"], "line": [3, 4], "notes": [["top", "Ben gets half the writes", "plain"]]},
             {"say": "The skipped posts spread over all the senders that Ben follows, so he sees a fair sample.",
              "mark": ["ben"]},
         ]},
        {"part": 4, "title": "Fan-out jobs drop from minutes to seconds",
         "chips": ["5 to 10 minutes, then under 10 s", "Lab: 50.4 writes, not 50.8", "No mail room drops letters"],
         "show": ["ana", "pile", "holes", "ben", "table"], "links": links(A_H, H_B),
         "set": {"holes": {"bins": FULL}, "table": {"letters": 2}},
         "code": {"title": "Output, -Pargs='1000000 60'", "lines": cut("box5 run_args-1000000_60",
             "fan-out on write      50.8    67,725",
             "hybrid > 1,000,000     50.4    67,715",
             "(more than 1,000,000 followers): 0 accounts")},
         "beats": [
             {"say": "Bluesky reported the result. Fan-out jobs for large accounts took 5 to 10 minutes before, and less than 10 seconds after.",
              "voice": "Bluesky reported the result. Fan-out jobs for large accounts took five to ten minutes before, and less than ten seconds after.",
              "mark": ["holes"], "notes": [["top", "10 minutes became 10 s", "mint"]]},
             {"say": "The p99 duration of a full fan-out fell by more than 96%.",
              "voice": "The P ninety-nine duration of a full fan-out fell by more than ninety-six percent.",
              "mark": ["holes"]},
             {"say": "The lab uses the same rule. With a line at 1,000,000, no sender puts letters on the table.",
              "voice": "The lab uses the same rule. With a line at one million, no sender puts letters on the table.",
              "mark": ["table"], "set": {"table": {"letters": 0}}, "line": [1, 2]},
             {"say": "Make a guess: what removes writes now? Only the share rule: the hybrid makes 50.4 writes per post, not 50.8.",
              "voice": "Make a guess: what removes writes now? Only the share rule: the hybrid makes fifty point four writes per post, not fifty point eight.",
              "mark": ["ben"], "set": {"table": {"letters": 0}}, "line": [0, 1]},
             {"say": "Here the picture of the mail room breaks. No mail room throws letters away, but a skipped post costs its reader almost nothing.",
              "mark": ["holes"], "set": {"table": {"letters": 0}}, "notes": [["top", "no mail room drops letters", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, from the `labs` folder", "9 tests fail, then pass", "The demo counts, it does not time"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note run_test run_sol run_args-2000_60 box1",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.found.l04.*'",
             "9 tests completed, 9 failed",
             "sim/src/main/kotlin/sfz/found/l04/Designs.kt",
             "sim/src/main/kotlin/sfz/found/l04/Delivery.kt",
             "./gradlew :sim:test --tests 'sfz.found.l04.*'",
             "... the same home timeline PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :sim:demo ...",
             "  -Pmain=sfz.found.l04.demo.TimelineCostDemoKt",
             "  -Pargs='2000 60'",
             "hybrid > 2,000        41.0     1,978       10.4      157")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, 9 tests ran, and all 9 failed at first.",
              "voice": "On the test Mac, nine tests ran, and all nine failed at first.",
              "line": [2]},
             {"say": "Write fan-out on write, the loss factor and the hybrid in `Designs.kt`. Then write the two functions of `Delivery.kt`.",
              "voice": "Write fan-out on write, the loss factor and the hybrid in designs dot K T. Then write the two functions of delivery dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again until all 9 pass. The last test checks that each design shows each user the same timeline.",
              "voice": "Run the tests again until all nine pass. The last test checks that each design shows each user the same timeline.",
              "line": [5, 6, 7]},
             {"say": "Last, run the demo with a line at 2,000, and read the row of the hybrid.",
              "voice": "Last, run the demo with a line at two thousand, and read the row of the hybrid.",
              "line": [8, 9, 10, 11]},
         ]},
        {"part": 4, "title": "Next morning, Zoe posts, and mail is on time",
         "chips": ["Name the load parameters", "Find the extreme key", "Size from the mean, and it breaks"],
         "show": ROOM + ["table"], "links": links(A_H, H_C, T_C),
         "set": {"holes": {"bins": FULL}, "table": {"letters": 2}},
         "code": {"title": "Output of TimelineCostDemo", "lines": cut("box1 run_default",
             "followers per account  mean 50.8",
             "  p50 21   p99 457   p99.9 2,733",
             "  max 67,725")},
         "beats": [
             {"say": "The next morning, Zoe posts again. Her letters wait on the table, and Cleo gets her mail in time.",
              "mark": ["cleo"], "move": [[A_H, "req", 0], [T_C, "back", 600], [H_C, "back", 900]],
              "notes": [["top", "Cleo's mail is on time", "mint"]]},
             {"say": "Here is the method. Name the load parameters, and find the extreme that decides the cost.",
              "mark": ["ana"], "line": [0, 1, 2]},
             {"say": "Prepare answers early where reads come more often. Treat each extreme on its own, and accept a small loss where users cannot see it.",
              "mark": ["table"]},
             {"say": "You meet the same problem with other keys. A shop that sells concert tickets puts all its payments on one balance row.",
              "mark": ["ana"], "notes": [["top", "a hot shop: a Zoe", "sand"]]},
             {"say": "In your code, look for each count per key, up to its maximum. Which key is your Zoe?",
              "mark": ["ana"], "line": [2], "notes": [["top", "which key is your Zoe?", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "during", "pending", "setting", "blocking", "scaling"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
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
    out = ROOT / "content/story/found-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
