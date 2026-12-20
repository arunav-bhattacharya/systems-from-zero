#!/usr/bin/env python3
"""The story video of cache-04, "Bitmaps, HyperLogLog, geo and the Redis 8 built-ins": writes content/story/cache-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/cache04_stage.py): the same town fair, the
same people and the same objects, and it plays alone.

The plan:
- The place: the town fair, where each visitor pays at the stalls by card. The fair office is Redis, and it keeps the counts of the card team.
- The people: Mia keeps the counts at the fair office. Omar checks each card at the gate (the fraud check). The visitors have no names.
- The stake: Mia's first list is a set of card ids. A million cards take 37,277,582 bytes, and a set for each stall and hour grows with each new card.
- Steps 1 to 5 (part 1): the fair and the stake; one peg for each card number (SETBIT, BITCOUNT, a card that pays twice counts once); two days in one command (BITOP AND, OR, DIFF), 125,000 bytes for a million bits, 280 times less than the set; the random big id fails (offset out of range, 512 MB, 100,000,001 bytes and 16.6 to 18.4 ms); CardActivity of the lab.
- Steps 6 to 9 (part 2): a set of 100,000 cards is 4,361,843 bytes; the coin game and the longest run of tails (10 tails: about 1,024 visitors); 16,384 groups stop one lucky visitor, and TinyHyperLogLog.add; PFADD, PFCOUNT and the real output (101,058, 14,364 bytes, 0.81%); the hourly counts that count a card three times, and PFMERGE.
- Steps 10 to 12 (part 3): the map in cells: GEOADD, a 52-bit geohash as the score of a sorted set; shared leading bits (26, 19, 16) and the search of one cell and 8 neighbours (GEOSEARCH); the fraud rule with GEODIST (35.05 km in 12 minutes, 175 km an hour) and the limits (0.5%, latitude 89).
- Steps 13 to 17 (part 4): Omar's row of bits and its "no" that is always right (BF.RESERVE, 1,977,672 bytes); a sequence diagram of the gate, where only a maybe reaches the database (503 false maybes in a million); the Redis 8 built-ins (MODULE LIST, JSON.NUMINCRBY); how to do it on your computer; the return.
- The first fix that fails: use the real card id as the number of the peg. A random 64-bit id is out of range, and a big id below the limit makes a string of 100 MB. A second first fix: add the hourly counts, and a card counts three times.
- The turn: keep only the longest run of tails, in 16,384 groups (a HyperLogLog), and merge the groups with PFMERGE; at the gate, a 0 bit proves that a card was never added.
- The real thing: the redis-cli boxes (SETBIT, BITOP, PFADD, PFCOUNT, MEMORY USAGE, GEOADD, GEOSEARCH, GEODIST, BF.*, MODULE LIST, JSON.*), TinyHyperLogLog.add and CardActivity of the lab, the hourly keys of the worked example, and the Gradle output, in code panels and one sequence diagram.
- The cost or the limit: a bitmap needs small dense numbers; a HyperLogLog is off by about 0.81% and cannot list its cards; geo distances err up to 0.5% and stop at 85.05 degrees; a Bloom filter gives false maybes and cannot remove an item; a managed Redis can lack the built-ins.
- The return: at the end of the fair each count is small. In your code, look for a count over millions of ids: must it be exact? Look for hourly counts that you add, and for SETBIT with a random id.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from cache04_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = Path(__file__).parent / "runs" / "cache-04"
LESSON = json.loads((ROOT / "content/lessons/cache-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "tiny": (LAB / "solution/java/sfz/cache/l04/TinyHyperLogLog.java").read_text(),
    "card": (LAB / "solution/kotlin/sfz/cache/l04/CardActivity.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "worked": "\n".join(s.get("alt_code", "") for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):   # the raw measured output of the lab, when this computer still has it
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


MP, MS, MM, MG, GD, VM = "mp", "ms", "mm", "mg", "gd", "vm"
BASE = ["mia", "pegs", "slate", "map", "gate", "omar", "db", "crowd"]
PEGS = {"on": [2, 7, 9, 12]}
NO_DB = {GD: "hide"}
S1 = {"pegs": {"on": [], "title": "day 1"}, "slate": {"run": "0", "coin": "none"}}
S2 = {"pegs": dict(PEGS, title="day 1"), "slate": {"run": "0", "coin": "none"}}
S3 = {"pegs": dict(PEGS, title="day 1"), "slate": {"cells": True, "coin": "none"}}
S4 = dict(S3, map={"near": [1, 1]})

things = json.loads(json.dumps(STAGE["things"]))

SEQ_GATE = seq(["Card", "Omar", "Filter", "Database"], [
    {"from": "Card", "to": "Omar", "label": "pay: fp:0b77e310"},
    {"from": "Omar", "to": "Filter", "label": "BF.EXISTS"},
    {"from": "Filter", "to": "Omar", "label": "0: no", "kind": "reply"},
    {"from": "Omar", "to": "Card", "label": "approve", "kind": "reply"},
    {"from": "Card", "to": "Omar", "label": "pay: fp:9f2c41d7"},
    {"from": "Omar", "to": "Filter", "label": "BF.EXISTS"},
    {"from": "Filter", "to": "Omar", "label": "1: maybe", "kind": "reply"},
    {"from": "Omar", "to": "Database", "label": "exact check"},
], label="The gate: a 0 from the filter skips the database, and only a maybe goes on to it")

STORY = {
    "slug": "cache-04", "lesson": "cache-04", "section": 0,
    "title": "Counts at the fair: bitmaps, HyperLogLog, geo and Bloom filters",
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
        # ================= part 1: a bitmap
        {"part": 0, "title": "At the fair, Mia counts each card",
         "chips": ["`SADD cards:active:day1 card:417`", "A million ids: 37,277,582 bytes", "A set grows with each card"],
         "show": BASE, "set": S1, "links": NO_DB,
         "beats": [
             {"say": "It is the town fair, and each visitor pays at the stalls by card. Mia keeps the counts for the card team.",
              "mark": ["mia"], "move": [[VM, "req", 0]], "notes": [["top", "the town fair", "sand"]]},
             {"say": "Omar checks each card at the gate, as the fraud check. In the code, Mia's office is Redis, one server that holds the counts.",
              "mark": ["omar"], "notes": [["top", "the office: Redis", "sand"]]},
             {"say": "The team asks four questions. Which cards came today, and how many different cards came?",
              "mark": ["mia"]},
             {"say": "Which card terminals are near? And is this card on the stolen list?",
              "mark": ["map"]},
             {"say": "Mia's first answer is a set of card ids. On the test Mac, a set of a million ids took 37,277,582 bytes.",
              "voice": "Mia's first answer is a set of card ids. On the test Mac, a set of a million ids took about thirty-seven million bytes.",
              "mark": ["mia"], "notes": [["left", "a set: 37,277,582 bytes", "danger"]]},
             {"say": "Make a guess: how small can Mia make that list?",
              "mark": ["pegs"]},
         ]},
        {"part": 0, "title": "One peg for each card counts cards",
         "chips": ["`SETBIT` and `BITCOUNT`", "Card 42 pays two times", "The count is cards, not payments"],
         "show": BASE, "set": S1, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SETBIT cards:active:day1 7 1",
             "SETBIT cards:active:day1 42 1",
             "SETBIT cards:active:day1 42 1",
             "BITCOUNT cards:active:day1",
             "(integer) 2",
             "TYPE cards:active:day3",
             "string")},
         "beats": [
             {"say": "Mia gives each card a small number, from 0 up. Each number gets one hole on a peg board.",
              "voice": "Mia gives each card a small number, from zero up. Each number gets one hole on a peg board.",
              "mark": ["pegs"], "notes": [["left", "one hole for each card", "sand"]]},
             {"say": "Card 42 pays, and Mia puts a peg in hole 42. In the code, `SETBIT` sets bit 42 to 1.",
              "voice": "Card forty-two pays, and Mia puts a peg in hole forty-two. In the code, set bit sets bit forty-two to one.",
              "mark": ["pegs"], "line": [1], "set": {"pegs": {"on": [7], "title": "day 1"}}, "move": [[MP, "write", 0]]},
             {"say": "Card 42 pays a second time. The peg is already there, so `SETBIT` answers 1, the old value.",
              "voice": "Card forty-two pays a second time. The peg is already there, so set bit answers one, the old value.",
              "mark": ["pegs"], "line": [2], "set": {"pegs": {"on": [2, 7], "title": "day 1"}}, "move": [[MP, "write", 0]]},
             {"say": "`BITCOUNT` counts the pegs, and it answers 2. A card that pays three times still counts once.",
              "voice": "Bit count counts the pegs, and it answers two. A card that pays three times still counts once.",
              "mark": ["pegs"], "line": [3, 4], "set": {"pegs": {"on": [2, 7], "title": "day 1"}},
              "notes": [["left", "a count of cards", "mint"]]},
             {"say": "This row of bits is a bitmap. Redis keeps it as a plain string, and `TYPE` says string.",
              "voice": "This row of bits is a bitmap. Redis keeps it as a plain string, and type says string.",
              "mark": ["pegs"], "line": [5, 6], "set": {"pegs": {"on": [2, 7], "title": "day 1"}},
              "notes": [["left", "a bitmap: a string", "sand"]]},
         ]},
        {"part": 0, "title": "Two days combine, at 280 times less room",
         "chips": ["`BITOP AND`, `OR`, `DIFF`", "Both 1, either 3, a bitmap 131,094 bytes", "Numbers must be small"],
         "show": BASE, "set": S2, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box1",
             "SETBIT cards:active:day2 42 1",
             "SETBIT cards:active:day2 99 1",
             "BITOP AND cards:active:both ...",
             "BITCOUNT cards:active:both",
             "BITOP OR cards:active:either ...",
             "BITCOUNT cards:active:either",
             "SETBIT cards:active:day3 999999 1",
             "STRLEN cards:active:day3")},
         "beats": [
             {"say": "On day two, card 42 comes back, and card 99 is new. Mia keeps a second board for day two.",
              "voice": "On day two, card forty-two comes back, and card ninety-nine is new. Mia keeps a second board for day two.",
              "mark": ["pegs"], "line": [0, 1], "set": {"pegs": {"on": [7, 12], "title": "day 2"}}, "move": [[MP, "write", 0]]},
             {"say": "`BITOP AND` keeps the cards of both days. Its `BITCOUNT` is 1: only card 42.",
              "voice": "Bit op and keeps the cards of both days. Its bit count is one: only card forty-two.",
              "mark": ["pegs"], "line": [2, 3], "set": {"pegs": {"on": [7], "title": "both"}}},
             {"say": "`BITOP OR` keeps the cards of either day, and the count is 3. `DIFF` keeps the cards of day 1 only.",
              "voice": "Bit op or keeps the cards of either day, and the count is three. Diff keeps the cards of day one only.",
              "mark": ["pegs"], "line": [4, 5], "set": {"pegs": {"on": [2, 7, 12], "title": "either"}}},
             {"say": "Now the size. A bitmap whose highest bit is 999,999 takes 125,000 bytes.",
              "voice": "Now the size. A bitmap whose highest bit is nine hundred ninety-nine thousand, nine hundred ninety-nine, takes one hundred twenty-five thousand bytes.",
              "mark": ["pegs"], "line": [6, 7], "set": {"pegs": dict(PEGS, title="day 3")}},
             {"say": "On the test Mac, a bitmap of a million bits took 131,094 bytes. That is about 280 times less than the set.",
              "voice": "On the test Mac, a bitmap of a million bits took one hundred thirty-one thousand ninety-four bytes. That is about two hundred eighty times less than the set.",
              "mark": ["pegs"], "set": {"pegs": dict(PEGS, title="day 3")},
              "notes": [["left", "a bitmap: 131,094 bytes", "mint"]]},
         ]},
        {"part": 0, "title": "A random big card id has no hole",
         "chips": ["`SETBIT big 4294967296 1`", "Out of range; 100,000,001 bytes", "16.6 to 18.4 ms on one thread"],
         "show": BASE, "set": S2, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("text",
             "SETBIT big 4294967296 1",
             "ERR bit offset is not an integer",
             "  or out of range",
             "SETBIT big 800000000 1",
             "... made a string of 100,000,001 bytes")},
         "beats": [
             {"say": "The card team has a first fix: use the real card id as the hole number. Then Mia keeps no list of small numbers.",
              "mark": ["pegs"]},
             {"say": "But a card id is a random 64-bit number. Hole 4,294,967,296 does not exist.",
              "voice": "But a card id is a random sixty-four bit number. Hole four point three billion does not exist.",
              "mark": ["pegs"], "line": [0], "set": {"pegs": dict(PEGS, mark=15, title="day 1")}},
             {"say": "`SETBIT` failed: the bit offset is out of range. Positions stop at 2^32 minus 1, so one bitmap stops at 512 MB.",
              "voice": "Set bit failed: the bit offset is out of range. Positions stop at two to the thirty-second, minus one, so one bitmap stops at five hundred twelve megabytes.",
              "mark": ["pegs"], "line": [0, 1, 2], "set": {"pegs": dict(PEGS, mark=15, title="day 1"), "mia": {"bad": True}},
              "notes": [["left", "offset out of range", "danger"]]},
             {"say": "A big id below the limit is a trap too. `SETBIT big 800000000 1` made a string of 100,000,001 bytes.",
              "voice": "A big id below the limit is a trap too. Set bit at eight hundred million made a string of one hundred million and one bytes.",
              "mark": ["mia"], "line": [3, 4], "set": {"mia": {"bad": True}}},
             {"say": "Redis made each byte before that bit, in one command. The one thread of Redis stopped for 16.6 to 18.4 ms.",
              "voice": "Redis made each byte before that bit, in one command. The one thread of Redis stopped for sixteen point six to eighteen point four milliseconds.",
              "mark": ["mia"], "line": [3, 4], "set": {"mia": {"bad": True}},
              "notes": [["left", "16.6 to 18.4 ms", "danger"]]},
             {"say": "So the card numbers must be small and dense, with no big gaps.",
              "mark": ["pegs"], "notes": [["left", "small, dense numbers", "mint"]]},
         ]},
        {"part": 0, "title": "In the lab, CardActivity keeps one bitmap a day",
         "chips": ["`setbit`, `bitcount`, `bitop`", "A temporary key with a UUID", "Delete it in `finally`"],
         "show": BASE, "set": S2, "links": NO_DB,
         "code": {"title": "CardActivity.kt", "lines": cut("card",
             "fun keyFor(day: LocalDate): String =",
             "redis.setbit(keyFor(day), cardIndex, true)",
             "redis.bitcount(keyFor(day))",
             "val tmp = \"${prefix}tmp:...",
             "redis.bitop(op, tmp, *days.map(::keyFor)...",
             "return redis.bitcount(tmp)",
             "} finally {",
             "  redis.del(tmp)")},
         "beats": [
             {"say": "In the lab, `CardActivity` keeps one bitmap for each day. The name of the key holds the date.",
              "voice": "In the lab, card activity keeps one bitmap for each day. The name of the key holds the date.",
              "mark": ["pegs"], "line": [0]},
             {"say": "`markActive` is one `setbit`, and `activeCount` is one `bitcount`.",
              "voice": "Mark active is one set bit, and active count is one bit count.",
              "mark": ["pegs"], "line": [1, 2], "move": [[MP, "write", 0]]},
             {"say": "For two days or more, `bitop` writes the result into a temporary key. Its name has a random UUID, so two callers do not clash.",
              "voice": "For two days or more, bit op writes the result into a temporary key. Its name has a random U U I D, so two callers do not clash.",
              "mark": ["mia"], "line": [3, 4]},
             {"say": "The count comes from that key, and `finally` deletes it.",
              "voice": "The count comes from that key, and the finally block deletes it.",
              "mark": ["mia"], "line": [5, 6, 7]},
             {"say": "The bitmap tells Mia who came. Then the team asks a harder question: how many different cards came to each stall, each hour?",
              "mark": ["crowd"], "move": [[VM, "req", 0]]},
         ]},
        # ================= part 2: HyperLogLog
        {"part": 1, "title": "Mia keeps only the longest run of tails",
         "chips": ["A set for each stall and hour", "100,000 ids: 4,361,843 bytes", "One lucky visitor"],
         "show": BASE, "set": S2, "links": NO_DB,
         "beats": [
             {"say": "A set is exact, but it grows with each new card. A set of 100,000 card ids took 4,361,843 bytes.",
              "voice": "A set is exact, but it grows with each new card. A set of one hundred thousand card ids took about four point four million bytes.",
              "mark": ["mia"], "notes": [["left", "100,000 ids: 4,361,843 bytes", "danger"]]},
             {"say": "And the team wants one count for each stall and each hour. So Mia tries a game with a coin.",
              "mark": ["slate"]},
             {"say": "Each visitor flips a coin until it lands heads. Then the visitor tells Mia the number of tails before it.",
              "mark": ["crowd"], "set": {"slate": {"run": "3", "coin": "tails"}}, "move": [[VM, "req", 0]]},
             {"say": "Mia writes only the longest run on her slate. She keeps no names.",
              "mark": ["slate"], "set": {"slate": {"run": "4", "coin": "tails"}}, "move": [[MS, "write", 0]],
              "notes": [["right", "only the longest run", "sand"]]},
             {"say": "A run of 10 tails turns up about once in 1,024 tries. So a run of 10 means about a thousand visitors.",
              "voice": "A run of ten tails turns up about once in one thousand twenty-four tries. So a run of ten means about a thousand visitors.",
              "mark": ["slate"], "set": {"slate": {"run": "10", "coin": "heads"}}, "move": [[MS, "write", 0]],
              "notes": [["right", "10 tails: about 1,024", "sand"]]},
             {"say": "But one lucky visitor can throw a very long run, and the count jumps. How does Mia stop that?",
              "mark": ["slate"], "set": {"slate": {"run": "10", "coin": "heads"}}},
         ]},
        {"part": 1, "title": "Many groups stop one lucky visitor",
         "chips": ["`TinyHyperLogLog.add`", "14 bits pick one of 16,384 registers", "A repeat changes nothing"],
         "show": BASE, "set": S2, "links": NO_DB,
         "code": {"title": "TinyHyperLogLog.java", "lines": cut("tiny",
             "long h = hash64(element);",
             "int index = (int) (h & ((1 << p) - 1));",
             "long rest = (h >>> p) | (1L << (64 - p));",
             "int rank = Long...",
             "  ...numberOfTrailingZeros(rest) + 1;",
             "if (rank <= registers[index]) return false;",
             "registers[index] = (byte) rank;",
             "return true;")},
         "beats": [
             {"say": "Mia splits the visitors into 16,384 groups. Each group keeps its own longest run on the slate.",
              "voice": "Mia splits the visitors into sixteen thousand three hundred eighty-four groups. Each group keeps its own longest run on the slate.",
              "mark": ["slate"], "set": {"slate": {"cells": True, "coin": "none"}}, "move": [[MS, "write", 0]]},
             {"say": "Then she combines all the runs into one estimate. So one lucky visitor cannot pull the count far.",
              "mark": ["slate"], "set": {"slate": {"cells": True, "coin": "none"}},
              "notes": [["right", "16,384 groups, one estimate", "mint"]]},
             {"say": "In the code, this is a HyperLogLog. The coin is the hash of the card, a 64-bit number.",
              "voice": "In the code, this is a hyper log log. The coin is the hash of the card, a sixty-four bit number.",
              "mark": ["slate"], "line": [0], "set": {"slate": {"cells": True, "coin": "none"}},
              "notes": [["top", "HyperLogLog: runs in groups", "sand"]]},
             {"say": "The lowest 14 bits pick one of the 16,384 registers. A register is one group.",
              "voice": "The lowest fourteen bits pick one of the sixteen thousand three hundred eighty-four registers. A register is one group.",
              "mark": ["slate"], "line": [1], "set": {"slate": {"cells": True, "coin": "none"}}},
             {"say": "The other bits give the rank: the zeros before the first 1, plus one. The register keeps the highest rank.",
              "voice": "The other bits give the rank: the zeros before the first one bit, plus one. The register keeps the highest rank.",
              "mark": ["slate"], "line": [2, 3, 4, 5, 6], "set": {"slate": {"cells": True, "coin": "none"}}},
             {"say": "A card that pays again has the same hash and the same rank. So a repeat changes nothing.",
              "mark": ["crowd"], "line": [5], "set": {"slate": {"cells": True, "coin": "none"}}, "move": [[VM, "req", 0]]},
         ]},
        {"part": 1, "title": "100,000 cards came out as 101,058",
         "chips": ["`PFADD`, `PFCOUNT`, `MEMORY USAGE`", "14,364 bytes, not 4,361,843", "Off by about 0.81%"],
         "show": BASE, "set": S3, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box2",
             "PFADD visitors:today card:1 card:2 card:3",
             "PFADD visitors:today card:1",
             "PFCOUNT hll:cards",
             "(integer) 101058",
             "MEMORY USAGE hll:cards",
             "(integer) 14364",
             "MEMORY USAGE set:cards",
             "(integer) 4361843")},
         "beats": [
             {"say": "In Redis, `PFADD` adds a card. It answers 1 if a register changed, so the same card a second time answers 0.",
              "voice": "In Redis, P F add adds a card. It answers one if a register changed, so the same card a second time answers zero.",
              "mark": ["slate"], "line": [0, 1], "move": [[MS, "write", 0]]},
             {"say": "`PFCOUNT` gives the estimate. Make a guess: how far from 100,000 is it?",
              "voice": "P F count gives the estimate. Make a guess: how far from one hundred thousand is it?",
              "mark": ["slate"], "line": [2]},
             {"say": "For 100,000 cards, it said 101,058. The Redis docs give a standard error of 0.81%.",
              "voice": "For one hundred thousand cards, it said one hundred one thousand fifty-eight. The Redis docs give a standard error of zero point eight one percent.",
              "mark": ["slate"], "line": [3], "notes": [["right", "100,000 cards: 101,058", "plain"]]},
             {"say": "The same cards took 14,364 bytes as a HyperLogLog. As a set, they took 4,361,843 bytes.",
              "voice": "The same cards took fourteen thousand three hundred sixty-four bytes as a hyper log log. As a set, they took about four point four million bytes.",
              "mark": ["slate"], "line": [4, 5, 6, 7], "notes": [["right", "14,364 bytes, not 4.4 MB", "mint"]]},
             {"say": "Errors go both ways: 1,000 cards gave 1,005, and a million gave 992,165. And a HyperLogLog cannot list its cards.",
              "voice": "Errors go both ways: one thousand cards gave one thousand five, and a million gave about nine hundred ninety-two thousand. And a hyper log log cannot list its cards.",
              "mark": ["slate"], "notes": [["right", "close, not exact", "danger"]]},
         ]},
        {"part": 1, "title": "Add the hours, and a card counts three times",
         "chips": ["`PFMERGE` and `PFCOUNT` of many keys", "Keep the larger register", "A sum counts a card again"],
         "show": BASE, "set": S3, "links": NO_DB,
         "code": {"title": "the hourly keys, Kotlin", "lines": cut("worked",
             "val hourKey = \"cards:$merchant:h$hour\"",
             "redis.pfadd(hourKey, fingerprint)",
             "val hours = (0 until 24)...",
             "  ....map { \"cards:$merchant:h$it\" }...",
             "val today = redis.pfcount(*hours)",
             "redis.pfmerge(\"cards:$merchant:day\", *hours)")},
         "beats": [
             {"say": "Mia keeps one slate for each stall and hour. At the end of the day, the team wants one count for the day.",
              "mark": ["slate"]},
             {"say": "The first fix adds up the 24 hourly counts. But a card that paid in three hours counts three times.",
              "voice": "The first fix adds up the twenty-four hourly counts. But a card that paid in three hours counts three times.",
              "mark": ["mia"], "set": {"mia": {"bad": True}}, "notes": [["top", "a card counts three times", "danger"]]},
             {"say": "`PFMERGE` keeps the larger value of each register. A card of two hours has the same rank in both, so it counts once.",
              "voice": "P F merge keeps the larger value of each register. A card of two hours has the same rank in both, so it counts once.",
              "mark": ["slate"], "line": [5], "move": [[MS, "write", 0]], "notes": [["top", "merge, then count", "mint"]]},
             {"say": "In the code, each hour adds the card with `pfadd`. For the day, `pfcount` takes all 24 keys and merges them.",
              "voice": "In the code, each hour adds the card with P F add. For the day, P F count takes all twenty-four keys and merges them.",
              "mark": ["slate"], "line": [0, 1, 2, 3, 4]},
             {"say": "A full HyperLogLog is 12,304 bytes. Then the fraud team asks where a card paid.",
              "voice": "A full hyper log log is twelve thousand three hundred four bytes. Then the fraud team asks where a card paid.",
              "mark": ["map"]},
         ]},
        # ================= part 3: a geo index
        {"part": 2, "title": "A map in cells is a sorted set",
         "chips": ["`GEOADD terminals`, longitude first", "A 52-bit geohash as the score", "Latitude second, not first"],
         "show": BASE, "set": S3, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box3",
             "GEOADD terminals 4.9003 52.3789 t-centraal",
             "  4.8932 52.3731 t-dam ...",
             "  5.1214 52.0907 t-utrecht",
             "TYPE terminals",
             "zset",
             "ZSCORE terminals t-dam",
             "\"3665667493069480\"")},
         "beats": [
             {"say": "Mia pins each card terminal on a map of the fair. The map has cells, and each cell splits into smaller cells.",
              "mark": ["map"], "move": [[MM, "req", 0], [MM, "back", 900, "back"]]},
             {"say": "`GEOADD` stores a terminal, longitude first. Four terminals are in Amsterdam, and one is in Utrecht.",
              "voice": "Geo add stores a terminal, longitude first. Four terminals are in Amsterdam, and one is in Utrecht.",
              "mark": ["map"], "line": [0, 1, 2]},
             {"say": "Redis interleaves the bits of the latitude and the longitude into one 52-bit number. Each bit halves the cell.",
              "voice": "Redis interleaves the bits of the latitude and the longitude into a single fifty-two bit number. Each bit halves the cell.",
              "mark": ["map"], "notes": [["top", "a 52-bit geohash", "plain"]]},
             {"say": "That number is the score of a sorted set. `TYPE` says zset, and the score of `t-dam` is one big integer.",
              "voice": "That number is the score of a sorted set. Type says Z set, and the score of T dam is one big integer.",
              "mark": ["map"], "line": [3, 4, 5, 6]},
             {"say": "In the code, the map is a geo index. Why does one number keep neighbours close?",
              "mark": ["map"], "notes": [["top", "the map: a geo index", "sand"]]},
         ]},
        {"part": 2, "title": "Nearer terminals share more leading bits",
         "chips": ["`GEOSEARCH ... BYRADIUS 5 km`", "26 bits at 0.81 km, 16 at 35.05 km", "A border splits neighbours"],
         "show": BASE, "set": S3, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box3",
             "GEOSEARCH terminals FROMLONLAT ...",
             "  BYRADIUS 5 km ASC WITHDIST",
             "1) 1) \"t-dam\"",
             "   2) \"0.3499\"",
             "2) 1) \"t-centraal\"",
             "3) 1) \"t-zuid\"",
             "   2) \"3.8131\"")},
         "beats": [
             {"say": "Two points in one small cell share the first bits of their scores. `t-centraal` is 0.81 km from `t-dam`, and it shares 26 bits.",
              "voice": "Two points in one small cell share the first bits of their scores. T centraal is zero point eight one kilometres from T dam, and it shares twenty-six bits.",
              "mark": ["map"], "set": {"map": {"mark": [1, 1]}}, "notes": [["top", "0.81 km: 26 bits", "plain"]]},
             {"say": "`t-schiphol`, 11.24 km away, shares 19. `t-utrecht`, 35.05 km away, shares only 16.",
              "voice": "T Schiphol, eleven point two four kilometres away, shares nineteen. T Utrecht, thirty-five point zero five kilometres away, shares only sixteen.",
              "mark": ["map"], "set": {"map": {"mark": [3, 0]}}, "notes": [["top", "35.05 km: 16 bits", "plain"]]},
             {"say": "But two points just across a border share few bits. So a search reads the cell of the point and its 8 neighbours.",
              "voice": "But two points just across a border share few bits. So a search reads the cell of the point and its eight neighbours.",
              "mark": ["map"], "set": {"map": {"near": [1, 1]}}, "notes": [["top", "one cell and 8 neighbours", "mint"]]},
             {"say": "`GEOSEARCH` with a radius of 5 km returns three terminals, nearest first: `t-dam`, `t-centraal` and `t-zuid`.",
              "voice": "Geo search with a radius of five kilometres returns three terminals, nearest first: T dam, T centraal and T zuid.",
              "mark": ["map"], "line": [0, 1, 2, 4, 5], "set": {"map": {"near": [1, 1]}},
              "move": [[MM, "req", 0], [MM, "back", 900, "back"]]},
             {"say": "Redis drops each point outside the circle. The distances are from the point of the search, not from `t-dam`.",
              "voice": "Redis drops each point outside the circle. The distances are from the point of the search, not from T dam.",
              "mark": ["map"], "line": [3, 6], "set": {"map": {"near": [1, 1]}}},
         ]},
        {"part": 2, "title": "GEODIST catches a card at 175 km an hour",
         "chips": ["`GEODIST`, `GEOPOS`", "35.05 km in 12 minutes", "Up to 0.5% off; latitude 89 fails"],
         "show": BASE, "set": S4, "links": NO_DB,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box3",
             "GEODIST terminals t-dam t-utrecht km",
             "\"35.0466\"",
             "GEOPOS terminals t-dam",
             "1) 1) \"4.8931995034217834\"",
             "GEOADD terminals 0 89 t-pole",
             "(error) ERR invalid longitude,latitude pair")},
         "beats": [
             {"say": "Now a card pays at `t-dam`. Twelve minutes later, it pays at `t-utrecht`.",
              "voice": "Now a card pays at T dam. Twelve minutes later, it pays at T Utrecht.",
              "mark": ["map"], "set": {"map": {"near": [1, 1], "mark": [3, 0]}}, "move": [[VM, "req", 0]]},
             {"say": "One `GEODIST` gives 35.05 km, a trip at 175 km an hour. Omar must stop that card at the gate.",
              "voice": "One geo dist gives thirty-five point zero five kilometres, a trip at one hundred seventy-five kilometres an hour. Omar must stop that card at the gate.",
              "mark": ["omar"], "line": [0, 1], "move": [[MG, "msg", 0]], "notes": [["top", "35.05 km in 12 minutes", "danger"]]},
             {"say": "The 52 bits keep a point to a few centimetres. `GEOPOS` gave back 4.8931995, for 4.8932.",
              "voice": "The fifty-two bits keep a point to a few centimetres. Geo pos gave back four point eight nine three one nine nine five, for four point eight nine three two.",
              "mark": ["map"], "line": [2, 3]},
             {"say": "Distances treat the Earth as a sphere, with an error of up to 0.5%. Latitudes stop at 85.05 degrees, so latitude 89 failed.",
              "voice": "Distances treat the Earth as a sphere, with an error of up to zero point five percent. Latitudes stop at eighty-five point zero five degrees, so latitude eighty-nine failed.",
              "mark": ["map"], "line": [4, 5], "notes": [["top", "up to 0.5% off", "danger"]]},
             {"say": "But Omar has a second job: each card at the gate needs a check against the stolen list. Must each check go to the database?",
              "mark": ["db"], "links": {GD: "solid"}},
         ]},
        # ================= part 4: Bloom filters and the Redis 8 built-ins
        {"part": 3, "title": "A 0 from Omar's bits is always right",
         "chips": ["`BF.RESERVE`, `BF.ADD`, `BF.EXISTS`", "1,977,672 bytes for a million", "A maybe can be wrong"],
         "show": BASE, "set": S4,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "BF.RESERVE breached:cards 0.001 1000000",
             "BF.ADD breached:cards fp:9f2c41d7",
             "BF.EXISTS breached:cards fp:9f2c41d7",
             "BF.EXISTS breached:cards fp:0b77e310",
             "MEMORY USAGE breached:cards",
             "(integer) 1977672")},
         "beats": [
             {"say": "Omar keeps the fingerprints of stolen cards in a database. Almost each card at the gate is not on that list.",
              "mark": ["db"], "move": [[GD, "msg", 0], [GD, "back", 1000, "back"]]},
             {"say": "So Omar keeps a row of bits at the gate. Each stolen card goes through several hash functions, and each hash sets one bit.",
              "mark": ["gate"], "move": [[MG, "write", 0]], "notes": [["right", "a row of bits", "sand"]]},
             {"say": "A check answers maybe only if each of those bits is 1. So a 0 proves that the card was never added.",
              "voice": "A check answers maybe only if each of those bits is one. So a zero proves that the card was never added.",
              "mark": ["gate"], "notes": [["right", "a 0: never added", "mint"]]},
             {"say": "In the code, the row of bits is a Bloom filter. `BF.ADD` adds a fingerprint, and `BF.EXISTS` checks one.",
              "voice": "In the code, the row of bits is a Bloom filter. B F add adds a fingerprint, and B F exists checks one.",
              "mark": ["gate"], "line": [1, 2, 3], "notes": [["top", "the row: a Bloom filter", "sand"]]},
             {"say": "For a false rate of 0.1%, the docs give about 14.4 bits for each item. They also give 10 hash functions.",
              "voice": "For a false rate of zero point one percent, the docs give about fourteen point four bits for each item. They also give ten hash functions.",
              "mark": ["gate"], "line": [0]},
             {"say": "On the test Mac, a filter for a million items took 1,977,672 bytes.",
              "voice": "On the test Mac, a filter for a million items took about one point nine megabytes.",
              "mark": ["gate"], "line": [4, 5], "notes": [["right", "1,977,672 bytes", "plain"]]},
         ]},
        {"part": 3, "title": "Only a maybe goes on to the database",
         "chips": ["A 0 skips the database", "503 false maybes in a million", "A maybe alone blocks a customer"],
         "flat": {"svg": SEQ_GATE},
         "beats": [
             {"say": "Here is the order at the gate. A card comes to Omar, and he asks the filter.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The filter answers 0. Omar approves the card, and the database never hears of it.",
              "voice": "The filter answers zero. Omar approves the card, and the database never hears of it.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "A second card comes, and the filter answers maybe.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "Only now does Omar ask the database for the exact answer.",
              "n": 8, "hi": ["m7"]},
             {"say": "A million other fingerprints gave 503 false maybes, about 0.05%. Each of the million added fingerprints answered 1.",
              "voice": "A million other fingerprints gave five hundred three false maybes, about zero point zero five percent. Each of the million added fingerprints answered one.",
              "n": 8, "hi": ["m6"]},
             {"say": "You cannot remove a card from the filter, because its bits can belong to other cards. And a false maybe alone blocks an honest customer.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 3, "title": "Redis 8 brings the filter and JSON built in",
         "chips": ["`MODULE LIST` on `redis:8.10.3`", "`JSON.NUMINCRBY` changes one field", "A managed Redis can differ"],
         "show": BASE, "set": S4,
         "code": {"title": "at the redis-cli prompt", "lines": cut("box4",
             "MODULE LIST",
             "JSON.SET payment:44 $ '{\"status\":...",
             "JSON.GET payment:44 $.card.bin",
             "JSON.NUMINCRBY payment:44 $.amount 50",
             "\"[1300]\"")},
         "beats": [
             {"say": "Omar needs no extra install for his filter. In Redis 8, the Bloom filter is built in.",
              "voice": "Omar needs no extra install for his filter. In Redis eight, the Bloom filter is built in.",
              "mark": ["gate"]},
             {"say": "The release notes add the query engine, JSON, time series, five probabilistic types and a beta vector set.",
              "voice": "The release notes add the query engine, Jason, time series, five probabilistic types and a beta vector set.",
              "mark": ["mia"]},
             {"say": "On the test Mac, `MODULE LIST` showed `bf`, `search`, `timeseries`, `vectorset` and `ReJSON`.",
              "voice": "On the test Mac, module list showed B F, search, time series, vector set and re Jason.",
              "mark": ["mia"], "line": [0], "notes": [["top", "five modules in redis:8", "plain"]]},
             {"say": "A managed Redis or Valkey can have a different set. So check before you design around one.",
              "mark": ["mia"], "notes": [["top", "check your Redis first", "danger"]]},
             {"say": "JSON keeps a nested record under one key. `JSON.NUMINCRBY` changed only the amount, and it answered 1300.",
              "voice": "Jason keeps a nested record under one key. Jason num incr by changed only the amount, and it answered one thousand three hundred.",
              "mark": ["mia"], "line": [1, 2, 3, 4]},
             {"say": "A flat record stays a hash.",
              "mark": ["mia"]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and redis-cli", "13 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_stubTest run_solutionTest",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:test --tests 'sfz.cache.l04.*'",
             "13 tests completed, 13 failed",
             "labs/redis/src/main/java/sfz/cache/l04/TinyHyperLogLog.java",
             "labs/redis/src/main/kotlin/sfz/cache/l04/CardActivity.kt",
             "./gradlew :redis:test --tests 'sfz.cache.l04.*'",
             "... adding the same card twice changes nothing() PASSED",
             "BUILD SUCCESSFUL")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open `redis-cli` for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open redis C L I for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 13 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all thirteen tests failed at first.",
              "line": [3, 4]},
             {"say": "In `TinyHyperLogLog.java`, write `add` and `merge`. In `CardActivity.kt`, write the bitmap functions with `setbit`, `getbit`, `bitcount` and `bitop`.",
              "voice": "In tiny hyper log log dot java, write add and merge. In card activity dot K T, write the bitmap functions with set bit, get bit, bit count and bit op.",
              "line": [5, 6]},
             {"say": "Run the tests again. With the reference answer, all 13 tests passed.",
              "voice": "Run the tests again. With the reference answer, all thirteen tests passed.",
              "line": [7, 8, 9]},
         ]},
        {"part": 3, "title": "At the fair's end, each count is small",
         "chips": ["Bitmap, HyperLogLog, geo, Bloom", "Small, and roughly right", "0.81% is wrong on a bill"],
         "callout": ["insight", "Rule", "Decide first if the answer must be exact."],
         "show": BASE, "set": S4,
         "beats": [
             {"say": "At the end of the fair, Mia looks at her counts. Each count is small, and Omar sends few cards to the database.",
              "mark": ["mia"], "move": [[VM, "req", 0], [GD, "msg", 600]], "notes": [["top", "small counts, few lookups", "mint"]]},
             {"say": "But some counts are only roughly right. On a bill, 0.81% of a million cards is about 8,100 cards.",
              "voice": "But some counts are only roughly right. On a bill, zero point eight one percent of a million cards is about eight thousand one hundred cards.",
              "mark": ["slate"], "notes": [["top", "about 8,100 cards off", "danger"]]},
             {"say": "So a bill counts from the payments table. And a Bloom filter is wrong as the only check, because a false maybe blocks an honest customer.",
              "mark": ["gate"]},
             {"say": "In your code, look for a count over millions of ids. Must that answer be exact?",
              "mark": ["mia"], "notes": [["top", "must it be exact?", "sand"]]},
             {"say": "Also look for hourly counts that you add up, where a merge is right. And look for `SETBIT` with a random id as the position.",
              "voice": "Also look for hourly counts that you add up, where a merge is right. And look for set bit with a random id as the position.",
              "mark": ["pegs"]},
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
        for l in (st.get("code") or {}).get("lines", []):
            if len(l) > 44:
                bad.append(f"step {s + 1}: a code line of {len(l)} characters: {l}")
        if len((st.get("code") or {}).get("lines", [])) > 8:
            bad.append(f"step {s + 1}: more than 8 code lines")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "pending", "setting", "blocking"}:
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
    out = ROOT / "content/story/cache-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
