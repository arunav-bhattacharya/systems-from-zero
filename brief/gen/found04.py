"""Lesson found-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found04.py

The running example: the home timeline of a social app, on the pretend network of the lab (100,000 users, seed 42,
labs/sim/src/main/kotlin/sfz/found/l04/FollowGraph.kt). Each number and each output in the text comes from a run on the
test Mac, from arithmetic that the text shows, or from a source that the text names. The runs and the sources are
listed in brief/retrofit/found-04.md.
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
MAIN = "sfz.found.l04.demo.TimelineCostDemoKt"
demo = lambda args=None: f"./gradlew :sim:demo -Pmain={MAIN} --console=plain -q" + (f" -Pargs='{args}'" if args else "")


def kt(path, run=False):
    """A Kotlin file of the lab, read from disk."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if run:
        c["run"] = demo()
    return c


def excerpt(path, first, last):
    """The lines of a lab file from the line that contains `first` to the line that contains `last`, read from disk."""
    lines = read(path).splitlines()
    a = next(i for i, l in enumerate(lines) if first in l)
    b = next(i for i, l in enumerate(lines) if i >= a and last in l)
    body = lines[a:b + 1]
    pad = min(len(l) - len(l.lstrip()) for l in body if l.strip())
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1] + " (excerpt)",
            "src": "\n".join(l[pad:] for l in body) + "\n", "file": path}


DEMO = f"{lab}/demo/kotlin/sfz/found/l04/demo/TimelineCostDemo.kt"
TIMELINES = f"{lab}/main/kotlin/sfz/found/l04/Timelines.kt"
DESIGNS = f"{lab}/main/kotlin/sfz/found/l04/Designs.kt"
DELIVERY = f"{lab}/main/kotlin/sfz/found/l04/Delivery.kt"
HS = "https://highscalability.com/the-architecture-twitter-uses-to-deal-with-150m-active-users/"
JAZ = "https://jazco.dev/2025/02/19/imperfection/"

HEAD = """                    writes per post     lookups per read   work per post     slowest
design                mean       max       mean      max   (60 reads)      delivery
"""
ROW_READ = "fan-out on read        1.0         1       50.8    4,000          3,048          0.0 s\n"
ROW_WRITE = "fan-out on write      50.8    67,725        1.0        1            111         13.5 s\n"

# ------------------------------------------------------------------ part 1
S0 = """Describe load with the few numbers that decide the cost: the load parameters. A rate alone is not enough.

Take 2,000 requests a second. If each one is a card payment of about 2 KB, that is 4 MB a second of small jobs, one quick write each. If each one is a shop owner who downloads 50 MB of statements, that is 100 GB a second. Same rate, two different systems.

Load parameters come in four kinds:

- rates: requests a second, posts a day;
- sizes: bytes per request, rows per query;
- ratios: reads per write;
- counts per key: followers per account, payments per shop.

Give the peak as well as the average. In 2012, Twitter got about 5,000 posts a second on an average day, 7,000 at the daily peak, and more than 12,000 during large events.

This lesson follows one system: the home timeline of a social app, the feed of recent posts by each account that a user follows. The lab builds a pretend network of 100,000 users. Each user follows 50 accounts, picked so that a few accounts get most of the follows, as in a real network. The demo prints the followers per account:

```text
followers per account  mean 50.8   p50 21   p99 457   p99.9 2,733   max 67,725
```

These are the percentiles of the lesson "Latency, percentiles and the tail". The median account (p50) has 21 followers. 99 accounts in 100 have 457 or fewer. The largest account has 67,725 followers, more than 1,300 times the mean. Each design of this lesson costs about the same for the median account. They differ on that last number.

So describe a count per key as a spread, up to its maximum. The mean hides the key that breaks the design.

Next action: run the demo, and guess the largest number of follows of one user before you read it."""

SPREAD = [("mean", 50.8, "50.8", "lilac"), ("p50", 21, "21", "lilac"), ("p99", 457, "457", "lilac"),
          ("p99.9", 2733, "2,733", "lilac"), ("max", 67725, "67,725", "lilac")]
L0 = ("Bars on a log scale: followers per account in the pretend network. Mean 50.8, p50 21, p99 457, p99.9 2,733, "
      "and the largest account 67,725.")
LOGROWS = [(n, math.log10(v), t, h) for n, v, t, h in SPREAD]
FIG0 = figure(
    "The mean account has 50.8 followers, and the largest has 67,725",
    "Followers per account of the 100,000 users, on a log scale: each step of 1 unit is ten times as many.",
    bars(LOGROWS, 5, L0, 4), bars(LOGROWS, 5, L0, 4, wide=False),
    "From `TimelineCostDemo` on the test Mac. The graph comes from fixed random numbers (seed 42), so your run is the same.")

# ------------------------------------------------------------------ part 2
S1 = """Store each post one time, in the list of its author, and build a timeline when a user reads it. That design is fan-out on read: one read causes one lookup for each account that the reader follows.

Picture the mail room of a large office. It keeps one pile of letters for each sender. When Cleo comes for her mail, a clerk goes through the pile of each person that she follows and picks out the new letters.

In SQL, the piles are a `posts` table, and the follows are a `follows` table. A read joins the two, sorts by time and keeps the newest 50. A post costs one write. A read costs one lookup per account followed: 50.8 on average in the lab network, and 4,000 for its heaviest users.

Now take a model with round numbers. 10 million users are online, and each one refreshes every 5 seconds: 2 million reads a second. Each user follows 200 accounts. That is 2,000,000 x 200 = 400 million lookups a second.

The cost is also time. A read that fans out to 200 lookups waits for the slowest of them, as the lesson on the tail showed. If each lookup is slow 1% of the time, a read is fast only when all 200 lookups are fast: 0.99^200 = 0.13. So about 87% of the reads wait for at least one slow lookup.

Fan-out on read is still the right design for reads that are rare or that nobody can predict. Twitter search stored each post on one search machine and computed each answer on the read path. Nobody can prepare the answer to a search that nobody typed yet. A home timeline is the opposite: the same question, from each user, every few seconds.

Next action: run the demo again, and read the row of fan-out on read."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: Cleo asks the app for her timeline. The app looks up the posts of Zoe, of Ben and "
        "of Eli in the posts table, three lookups. Then it merges them, newest first, and returns the timeline to Cleo.",
        [("Cleo", "peach"), (("Timeline app", "App"), "sky"), (("posts table", "posts"), "lilac")],
        [("call", 0, 1, ("home timeline", "timeline")),
         ("call", 1, 2, ("posts of Zoe", "Zoe")), ("reply", 2, 1, ("recent posts", "posts")),
         ("call", 1, 2, ("posts of Ben", "Ben")), ("reply", 2, 1, ("recent posts", "posts")),
         ("call", 1, 2, ("posts of Eli", "Eli")), ("reply", 2, 1, ("recent posts", "posts")),
         ("note", 1, ("3 lookups, then merge", "3 lookups"), "acc", ("one per account followed", "one per followee")),
         ("reply", 1, 0, ("newest 50", "newest 50"))], wide=wide)


FIG1 = figure(
    "A read costs one lookup for each account that the reader follows",
    "The messages of one read of Cleo, who follows Zoe, Ben and Eli, from the top to the bottom.",
    fig1(True), fig1(False),
    "The order of `FanOutOnRead.homeTimeline` in the lab. In the lab network, a read costs 50.8 lookups on average and 4,000 at most.")

# ------------------------------------------------------------------ part 3 (the video "home-timeline" sits here)
S2 = """Keep a ready-made timeline for each user, and copy each new post into the timeline of each follower. That design is fan-out on write: a post costs one write per follower, and a read costs one lookup.

In the mail room, each person has a pigeonhole. When a letter arrives, a clerk puts a copy in the pigeonhole of each follower of its sender. Cleo takes her mail in one move.

The ready-made timeline is derived data, as in the lesson "What a data system is". The app can delete it and build it again from the posts and the follows. Such a stored answer is a materialized view. It makes reads cheap, and each post pays for it.

In the model with round numbers, 500 million posts a day is about 5,800 posts a second. Each post goes to 200 followers: about 1.16 million writes a second. Fan-out on read needed 400 million lookups, so this is about 345 times less work.

Why so large a gap?\n\nLook at one author. Fan-out on write pays one write per follower each time the author posts. Fan-out on read pays one lookup per follower each time a follower reads. The follower count is on both sides. So the question is which occurs more often, a post or a read. Users read their timelines far more often than their friends post.

Twitter ran this design in 2012. Home timelines were lists in Redis, at most 800 entries each, and each post was stored on 3 machines. Twitter served about 300,000 timeline reads a second. The goal was to deliver each post within 5 seconds, and delivery to 1 million followers took 3.5 seconds at the median.

Then a pop singer with 31 million followers posts. One post is 31 million writes. At 1 million every 3.5 seconds, that is about 108 seconds. Twitter reported deliveries of up to 5 minutes at p99.

Next action: run the demo, and compare the two rows of work per post."""


def mailroom(push):
    def draw(s, x, y):
        s.card(x + 10, y, 112, 40, "Zoe posts", "peach")
        s.card(x + 198, y, 112, 40, "Cleo reads", "peach")
        names = ("Ben", "Cleo", "Eli") if push else ("Zoe", "Ben", "Eli")
        for i, n in enumerate(names):
            s.card(x + 10 + i * 104, y + 96, 92, 46, n, "acc" if push and n == "Cleo" else "lilac",
                   sub="timeline" if push else "own posts")
        if push:
            for i in range(3):
                s.line(x + 66, y + 42, x + 36 + i * 104, y + 92, "ln", True)
            s.line(x + 254, y + 42, x + 186, y + 92, "ln-r", True)
            s.text(x + 160, y + 164, "3 writes per post, 1 lookup per read", "cap mute")
        else:
            s.line(x + 66, y + 42, x + 40, y + 92, "ln", True)
            for i in range(3):
                s.line(x + 254, y + 42, x + 78 + i * 104, y + 92, "ln-r", True)
            s.text(x + 160, y + 164, "1 write per post, 3 lookups per read", "cap mute")
    return draw


L2 = ("Two versions of one post and one read. Fan-out on read: Zoe's post goes into Zoe's own list, one write, and "
      "Cleo's read looks up the lists of Zoe, Ben and Eli, three lookups. Fan-out on write: Zoe's post goes into the "
      "timelines of her followers Ben, Cleo and Eli, three writes, and Cleo's read is one lookup of her own timeline.")
V2 = [("Fan-out on read", mailroom(False)), ("Fan-out on write", mailroom(True))]
FIG2 = figure(
    "Fan-out on write moves the work from each read to each post",
    "One post of Zoe and one read of Cleo in two designs. A solid arrow is a write; a dashed arrow is a lookup.",
    compare(L2, 172, *V2), compare(L2, 172, *V2, wide=False),
    "Zoe has 3 followers, and Cleo follows 3 accounts. In the lab network, work per post was 3,048 on read and 111 on write.")

# ------------------------------------------------------------------ part 4
S3 = """Do not fan out the posts of an account with more followers than the deadline allows. Store them one time and merge them at read time. The mix is a hybrid.

The trouble with the largest account is time. The fan-out workers take posts from one queue, in order. In the demo they do 5,000 writes a second together. The post of the account with 67,725 followers needs 67,725 / 5,000 = 13.5 seconds, with an empty queue. Each post behind it in the queue waits too. One key with so many followers that its work holds up each other key: that is the celebrity problem.

Where does the line go? Take the deadline. The workers do W writes a second, and a post must reach each follower within d seconds. Then no post with more than W x d followers can arrive in time. In the demo, W is 5,000 and d is 5, so the threshold is 25,000 followers. Five accounts of the network are above it.

The demo gives the cost of each design:

- Fan-out on write: slowest delivery 13.5 s, 1 lookup per read.
- Hybrid above 25,000: slowest delivery 4.7 s, 3.1 lookups per read on average.
- Hybrid above 2,000: slowest delivery 0.4 s, 10.4 lookups per read, 157 celebrities.

A lower threshold buys a faster delivery with more expensive reads. The total work per post also goes up: 111 for fan-out on write, 235 for the hybrid above 25,000. The hybrid does more work in this model, and it meets the deadline.

In the mail room, the letters of the big sender go on a table by the door. Each follower takes a copy on the way out. Twitter described this plan in 2012: for the largest accounts, no fan-out, and a merge at read time.

Next action: run the demo with a threshold of 2,000, and read the hybrid row."""

DELIV = [("Fan-out on read", 0.0, "0.0 s", "stone"), ("Hybrid above 2,000", 0.4, "0.4 s", "mint"),
         ("Hybrid above 25,000", 4.7, "4.7 s", "mint"), ("Fan-out on write", 13.5, "13.5 s", "stone")]
L3 = ("Bars: the slowest delivery of one post with an empty queue at 5,000 writes a second. Fan-out on read 0.0 s, "
      "hybrid above 2,000 followers 0.4 s, hybrid above 25,000 followers 4.7 s, fan-out on write 13.5 s. The deadline is 5 s.")
FIG3 = figure(
    "The hybrid above 25,000 followers meets the deadline of 5 seconds, and fan-out on write misses it",
    "The slowest delivery of one post, in seconds, at 5,000 writes a second with an empty queue. The deadline is 5 s.",
    bars(DELIV, 14, L3, 2), bars(DELIV, 14, L3, 2, wide=False),
    "Two runs of `TimelineCostDemo` on the test Mac: the default threshold of 25,000 and `-Pargs='2000 60'`.")

# ------------------------------------------------------------------ part 5
S4 = """The other extreme is the heavy follower: a user who follows thousands of accounts and gets a write for each of their posts. Bluesky drops some of those writes on purpose.

Bluesky described the fix in February 2025. It had about 32 million users, and the timelines were in ScyllaDB, a database spread over many machines. One timeline write took about 600 µs on average. Users who followed very many accounts made the machines that held their timelines slow.

The rule gives each user a share of their timeline writes: `min(2000 / follows, 1)`. 2,000 is the reasonable limit of the example in the post. A user who follows 4,000 accounts gets half of the writes. A user who follows 8,000 gets a quarter. A user who follows 200 gets all of them. The skipped posts are spread over all the accounts that the user follows, so the user sees a fair sample.

The result, as Bluesky reported it: fan-out jobs for large accounts took 5 to 10 minutes before, and less than 10 seconds after. The p99 duration of a full fan-out fell by more than 96%.

The lab uses the same rule. The demo with a threshold of 1,000,000 has no celebrities, and its hybrid makes 50.4 writes per post, not 50.8. The 20 heavy users of the network follow 4,000 accounts each, so the rule keeps half of their writes.

So here is the method of this lesson. Name the load parameters. Find the extreme that decides the cost. Prepare answers in advance where reads are more frequent. Treat each extreme on its own, and accept a small loss where users cannot see it.

The mail room picture breaks here. No mail room throws away three quarters of the letters of a person. A skipped post costs its reader almost nothing.

Next action: run the demo with a threshold of 1,000,000, and find what removed the writes."""

SHARE = [("follows 200", 1.0, "100%", "lilac"), ("follows 2,000", 1.0, "100%", "lilac"), ("follows 4,000", 0.5, "50%", "lilac"),
         ("follows 8,000", 0.25, "25%", "lilac"), ("follows 10,000", 0.2, "20%", "lilac")]
L4 = ("Bars: the share of timeline writes that a user gets under min(2000 / follows, 1). 100% at 200 and at 2,000 follows, "
      "50% at 4,000, 25% at 8,000, 20% at 10,000.")
FIG4 = figure(
    "A user who follows 4,000 accounts gets half of the timeline writes",
    "The share of timeline writes that a user gets, by the number of accounts that the user follows.",
    bars(SHARE, 1.0, L4, 2), bars(SHARE, 1.0, L4, 2, wide=False),
    "The rule `min(2000 / follows, 1)` from the Bluesky post of February 2025, and `lossFactor` in the lab. The heavy users of the lab network follow 4,000.")

# ------------------------------------------------------------------ the record
L = {
 "id": "found-04",
 "format": 2,
 "title": "Describing load: the home timeline",
 "minutes": 60,
 "goal": "By the end, you can describe the load of a system with a few numbers, and count what two designs of a social feed cost. You can also say why the largest accounts decide the design.",
 "before": [
  {"id": "found-02", "idea": "A percentile such as p99 says that 99 values in 100 are at or below it."},
  {"id": "found-02", "idea": "A request that waits for many lookups is as slow as the slowest of them."},
  {"id": "found-01", "idea": "Derived data, such as a cache or an index, can be built again from the system of record."}
 ],
 "warmup": {
  "q": "A social app has 100,000 users, and each follows 50 accounts. It copies each new post into the timeline of each follower, at 5,000 copies a second. Which number decides if each post reaches each follower within 5 seconds?",
  "options": ["The mean number of followers, about 50", "The total number of follows, about 5 million",
              "The followers of the largest account", "The number of users online at one time"],
  "answer": 2,
  "why": "On the test Mac, the lab network had a mean of 50.8 followers, and its largest account had 67,725. One post of that account needs 67,725 copies: 13.5 seconds at 5,000 a second. The mean and the total describe the full work, and they hide this one key."
 },
 "sections": [
  {"h": "Describing load: the few numbers that decide the cost", "body": S0, "figure": FIG0,
   "refs": [{"title": "High Scalability: The architecture Twitter uses to deal with 150M active users", "url": HS, "kind": "read"}],
   "try": {"title": "Describe the load of the pretend network", "minutes": 3,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the second line of numbers, guess the most accounts that one user follows.",
              "Compare the two lines. Find the line with a few very large values."],
    "code": kt(DEMO, run=True),
    "expect": "```text\nload parameters of the network\n  users                  100,000\n  follow edges           5,079,000\n  followers per account  mean 50.8   p50 21   p99 457   p99.9 2,733   max 67,725\n  follows per account    mean 50.8   p50 50   p99 50   p99.9 50   max 4,000\n```\n\nThe follows are flat: ordinary users follow 50, and 20 heavy users follow 4,000. The followers are skewed: the account with the most followers has 67,725. The demo counts and does not time, so your output is the same."}},
  {"h": "Building each feed when it is read: fan-out on read", "body": S1, "figure": FIG1,
   "try": {"title": "Count the cost of fan-out on read", "minutes": 3,
    "steps": ["Read `FanOutOnRead` in the box. Count the lookups of one read.",
              "In the demo output, find the row `fan-out on read`.",
              "Guess the mean and the largest number of lookups per read before you read them."],
    "code": excerpt(TIMELINES, "class FanOutOnRead", "return merged.sortedDescending()"),
    "expect": "```text\n" + HEAD + ROW_READ + "```\n\nEach post costs 1 write. A read costs 50.8 lookups on average, one per account followed, and 4,000 for a heavy user. `work per post` adds the writes of one post to the lookups of 60 reads: 1 + 60 x 50.8 = 3,048."}},
  {"h": "Building each feed in advance: fan-out on write", "body": S2, "figure": FIG2,
   "refs": [{"title": "High Scalability: The architecture Twitter uses to deal with 150M active users", "url": HS, "kind": "read"}],
   "try": {"title": "Count the cost of fan-out on write", "minutes": 4,
    "steps": ["In the demo output, find the row `fan-out on write`. Compare its work per post with fan-out on read.",
              "Run the demo with `-Pargs='25000 0.5'`: users read half as often as they post.",
              "Find the design with the least work per post in that run."],
    "code": excerpt(DESIGNS, "class FanOutOnWrite", "TODO(\"one lookup"),
    "expect": "```text\n" + HEAD + ROW_WRITE + "```\n\nA post costs 50.8 writes on average and 67,725 for the largest account. Work per post falls from 3,048 to 111 (50.8 + 60 x 1). With 0.5 reads per post:\n\n```text\nfan-out on read        1.0         1       50.8    4,000             26          0.0 s\nfan-out on write      50.8    67,725        1.0        1             51         13.5 s\n```\n\nWhen users read less often than they post, fan-out on read does less work: 26 against 51."}},
  {"h": "Handling the celebrity: a threshold and the hybrid", "body": S3, "figure": FIG3,
   "refs": [{"title": "High Scalability: The architecture Twitter uses to deal with 150M active users", "url": HS, "kind": "read"}],
   "try": {"title": "Move the celebrity threshold", "minutes": 4,
    "steps": ["Read `celebrityThreshold` in the box: the threshold is throughput times the deadline.",
              "Run the demo with `-Pargs='2000 60'`, a threshold of 2,000 followers.",
              "Before you read it, guess the slowest delivery and the lookups per read of the hybrid."],
    "code": excerpt(DELIVERY, "/** A post that enters", "TODO(\"throughput times deadline"),
    "expect": "```text\nhybrid > 2,000        41.0     1,978       10.4      157            663          0.4 s\n\ncelebrities (more than 2,000 followers): 157 accounts\n```\n\nThe slowest delivery falls to 0.4 s. But 157 accounts are now merged at read time, so a read costs 10.4 lookups on average and up to 157. With the default threshold of 25,000, the row is `hybrid > 25,000  48.3  23,691  3.1  6  235  4.7 s`."}},
  {"h": "Handling the heavy follower: lossy fan-out", "body": S4, "figure": FIG4,
   "refs": [{"title": "Jaz (Bluesky): When imperfect systems are good, actually: Bluesky's lossy timelines", "url": JAZ, "kind": "read"}],
   "try": {"title": "Find the writes that the rule removes", "minutes": 3,
    "steps": ["Read `lossFactor` in the box.",
              "Run the demo with `-Pargs='1000000 60'`. No account has more than 1,000,000 followers.",
              "Compare the mean writes per post of the hybrid with fan-out on write. Write what removed the difference."],
    "code": excerpt(DESIGNS, "* The share of timeline writes", "TODO(\"reasonableLimit"),
    "expect": "```text\nfan-out on write      50.8    67,725        1.0        1            111         13.5 s\nhybrid > 1,000,000     50.4    67,715        1.0        1            110         13.5 s\n\ncelebrities (more than 1,000,000 followers): 0 accounts\n```\n\nThe hybrid makes 50.4 writes per post, not 50.8. With no celebrities, only the loss factor removes writes: the 20 heavy users follow 4,000 accounts each, so they get half of the writes."}}
 ],
 "analogy": "Picture the mail room of a large office. Fan-out on read keeps one pile of letters for each sender. When you come for your mail, a clerk goes through the piles of the senders that you follow. Fan-out on write gives each person a pigeonhole. When a letter arrives, a clerk puts a copy in the pigeonhole of each follower.\n\nA sender who writes to 31 million people keeps the clerks busy, and the letters behind that sender wait. So those letters go on a table by the door, and each follower takes one on the way out. The picture breaks with lossy fan-out: no mail room throws away the letters of a person, and a skipped post costs its reader almost nothing.",
 "in_your_world": "You meet the celebrity problem with other keys too. One shop that sells concert tickets puts all its payments on one balance row, and each payment waits for that row. Describe such load per key: payments per shop at the median, at p99 and at the maximum, as well as payments a second. Then treat the largest key on its own, for example split its balance into several rows that a read adds up.",
 "mistake": "The usual mistake is to size a design from the average key: the mean account, the mean shop, the mean tenant. The mean of the lab network was 50.8 followers, and one account had 67,725. Report each count per key as a spread up to its maximum, and test the design with the largest key.",
 "compare": {
  "title": "The two designs, side by side",
  "head": ["", "Fan-out on read", "Fan-out on write"],
  "rows": [["A post costs", "1 write", "1 write per follower"],
           ["A read costs", "1 lookup per account followed", "1 lookup"],
           ["Work per post in the lab (60 reads)", "3,048", "111"],
           ["Slowest delivery in the lab", "0.0 s", "13.5 s"],
           ["Breaks on", "the heavy follower", "the celebrity"]],
  "note": "From `TimelineCostDemo` on the test Mac. Fan-out on read puts the cost on the response time of each read. Fan-out on write puts it on the delivery time of each post, which a queue can absorb."
 },
 "worked": {
  "title": "Count both designs at round numbers, and pick a threshold",
  "steps": [
   {"say": "Write down the load parameters: 500 million posts a day, 200 follows per user, and 10 million users online. Each user refreshes every 5 seconds.", "lang": "text",
    "code": "posts per second      500,000,000 / 86,400   = about 5,800\ntimeline reads/s      10,000,000 / 5 s       = 2,000,000\nreads per post        2,000,000 / 5,800      = about 345"},
   {"say": "Fan-out on read pays at each read: one lookup per account followed.", "lang": "text",
    "code": "2,000,000 reads/s x 200 lookups = 400,000,000 lookups/s"},
   {"say": "Fan-out on write pays at each post: one write per follower. Each read is one lookup.", "lang": "text",
    "code": "5,800 posts/s x 200 writes = 1,160,000 writes/s\n2,000,000 reads/s x 1      = 2,000,000 lookups/s"},
   {"say": "Check the extreme. The workers do about 1.2 million writes a second. One post of an account with 100 million followers needs more than a minute.", "lang": "text",
    "code": "100,000,000 writes / 1,200,000 writes/s = about 83 s"},
   {"say": "Set the celebrity threshold from the deadline of 5 seconds, as `celebrityThreshold` of the lab does.", "lang": "text",
    "code": "threshold = writes per second x deadline\n          = 1,200,000 x 5 = 6,000,000 followers"}
  ]
 },
 "lab": {
  "title": "Build fan-out on write and the hybrid",
  "minutes": 15,
  "needs": [],
  "files": [DESIGNS, DELIVERY, TIMELINES, f"{lab}/main/kotlin/sfz/found/l04/FollowGraph.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 9 tests ran and 9 failed with `NotImplementedError`.",
   "Read `Timelines.kt`. `Work` counts writes and lookups, and `FanOutOnRead` is the finished reference.",
   "In `Designs.kt`, write `FanOutOnWrite`: one `ArrayDeque` per user, newest first, cut to `cap` entries.",
   "Write `lossFactor`, then `Hybrid`, from their KDoc.",
   "In `Delivery.kt`, write `deliverySeconds` and `celebrityThreshold`. Run the tests until all 9 pass."
  ],
  "hints": [
   "Post ids grow with time, so `addFirst` keeps a timeline sorted newest first.",
   "In the `Hybrid` constructor, find the celebrities that each user follows, so that a read does not scan each follow.",
   "For `deliverySeconds`, keep one variable: the time at which the queue is next free. A post starts at `max(arrival, queueFreeAt)`."
  ],
  "done_when": "All 9 tests in `TimelinesTest` and `SameTimelinesProperties` pass."
 },
 "drill": {
  "title": "The read of the hybrid, from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `homeTimeline` of the hybrid. You have the ready-made timeline of the user in `timelines[user]`, newest first. The celebrities that the user follows are in `celebritiesFollowed[user]`. The posts of each celebrity are in `celebrityPosts`, oldest first. Count the lookups and return the newest `limit` post ids.",
  "answer": {"lang": "kotlin", "src": "override fun homeTimeline(user: Int, limit: Int): List<Long> {\n    work.lookups++                                      // the ready-made part\n    val merged = ArrayList<Long>(timelines[user].take(limit))\n    for (celebrity in celebritiesFollowed[user]) {\n        work.lookups++                                  // one list per celebrity followed\n        merged += recent(celebrityPosts[celebrity] ?: emptyList(), limit)\n    }\n    return merged.sortedDescending().take(limit)\n}\n"}
 },
 "recap": [
  "Load is a few load parameters: rates, sizes, ratios and counts per key, each with its peak and its spread.",
  "Fan-out on read stores a post one time and pays at each read, one lookup per account followed.",
  "Fan-out on write keeps a ready-made timeline per user and pays one write per follower at each post.",
  "The largest account makes fan-out on write miss its deadline, so a hybrid merges accounts above W x d followers at read time.",
  "A heavy follower gets only `min(2000 / follows, 1)` of the writes under the lossy fan-out of Bluesky."
 ],
 "quiz": [
  {"q": "An account posts 20 times a day. Each of its 10,000 followers opens the app 3 times a day. For the posts of this account only, which design does less work?",
   "options": ["Fan-out on write: 10,000 writes against 30,000 lookups", "Fan-out on read: 30,000 lookups against 200,000 writes",
               "Equal, because both grow with 10,000 followers", "Fan-out on write, because a read costs more than a write"],
   "answer": 1,
   "why": "Fan-out on write pays 10,000 writes for each of 20 posts: 200,000 a day. Fan-out on read pays one lookup of this list for each read of a follower: 10,000 x 3 = 30,000. The follower count is on both sides, so posts a day against reads a day decide. The choice with 10,000 writes counts one post only."},
  {"q": "A read of fan-out on read waits for the lists of 200 accounts. Each lookup is slow 1% of the time, independently. About which share of the reads is slow?",
   "options": ["1%", "2%", "About 87%", "Each read"],
   "answer": 2, "from": "found-02",
   "why": "A read is fast only when all 200 lookups are fast: 0.99^200 = 0.13. So about 87% of the reads wait for a slow lookup. That is the fan-out effect of the lesson on the tail. 1% is the share for a read with one lookup."},
  {"q": "The fan-out workers do 400,000 timeline writes a second, and a post must reach each follower within 5 seconds. Above which follower count must the hybrid stop fan-out for an account?",
   "options": ["80,000 followers", "2,000,000 followers", "400,000 followers", "Any count above the mean"],
   "answer": 1,
   "why": "The threshold is writes a second times the deadline: 400,000 x 5 = 2,000,000. 80,000 divides in place of a multiplication. A merge of each account above the mean makes most reads expensive, and it throws away the reason for ready-made timelines."},
  {"q": "Under the rule `min(2000 / follows, 1)`, a user follows 10,000 accounts. What happens to the posts of those accounts?",
   "options": ["All of them arrive, later", "About 80% go in the timeline, and 20% are skipped",
               "Only the posts of the 2,000 largest accounts arrive", "About 20% go in the timeline, and 80% are skipped"],
   "answer": 3,
   "why": "2,000 / 10,000 = 0.2, so each post goes in this timeline with a chance of 0.2. The other writes never occur. The sample is spread over all 10,000 accounts, and nothing is late: the writes are dropped on purpose."},
  {"q": "A payments service keeps one balance row per shop, and each payment updates it. A ticket shop starts a sale, and its payments slow down. Which description of the load finds the cause?",
   "options": ["Payments a second for the full service", "The mean payments per shop",
               "Payments per shop at p50, p99 and the maximum", "The size in bytes of one payment"],
   "answer": 2,
   "why": "The ticket shop is the celebrity of the payments service: one key with far more work than the others. Only a spread of a count per key up to its maximum shows it. The rate and the mean hide it, as the mean of 50.8 followers hid the account with 67,725."}
 ],
 "terms": [
  {"term": "Load parameter", "plain": "A number that describes the work that comes in and decides the cost, such as requests a second or followers per account."},
  {"term": "Fan-out", "plain": "One request that causes many requests behind it."},
  {"term": "Fan-out on read", "plain": "Store each item one time, and build the answer when a user reads it."},
  {"term": "Fan-out on write", "plain": "Copy each new item into each place that reads it, so that a read is one lookup."},
  {"term": "Home timeline", "plain": "The feed of recent posts by each account that a user follows."},
  {"term": "Materialized view", "plain": "A stored answer, built from other data, that makes reads cheap and costs work at each write."},
  {"term": "Celebrity problem", "plain": "One key with so much work behind it that it holds up the work of each other key."},
  {"term": "Lossy fan-out", "plain": "Skipping some timeline writes on purpose for users who follow very many accounts."}
 ],
 "explain_back": {
  "prompt": "A friend asks why a social app that prepares each timeline in advance still merges some posts when a user reads. Explain it with numbers.",
  "answer": "A ready-made timeline costs one write per follower at each post, and a read costs one lookup. For the average account that is cheap, because users read far more often than their friends post. But one post of an account with 31 million followers is 31 million writes, and at the 2012 speed of Twitter that is more than 100 seconds. Each post behind it in the queue waits too. So accounts above writes a second times the deadline are stored one time and merged at read time, which costs one more lookup per celebrity followed."
 },
 "deeper": {
  "minutes": 10,
  "body": "Weighted costs. This lesson counts a write and a lookup as one unit each. In practice they differ. Give them weights: a cost per write and a cost per lookup. Then fan out on write when posts x write cost is less than reads x lookup cost. The follower count still cancels.\n\nWho waits does not cancel. Fan-out on read puts the cost on the response time of the reader. Fan-out on write puts it on the delivery time, which a queue can absorb.\n\nHow Bluesky stored its timelines. Bluesky gives the cost of one timeline write as about 600 µs on average, and up to 15 ms at p99. Its post estimates that a fan-out to 1,000 timelines at once completes in about 1.2 seconds. The rule needs the follow count of each user at each fan-out. So Bluesky keeps the counts of the users who follow many accounts in a Redis sorted set. It loads a new copy every 30 seconds.\n\nWhy the lab drops writes by a fixed rule. `sample(postId, follower)` turns the pair into a fixed number from 0 to 1. So the same post is kept or dropped for the same follower in each run, and the tests can be exact. A fan-out job that runs again also drops the same writes."
 },
 "sources": [
  {"title": "High Scalability: The architecture Twitter uses to deal with 150M active users (a summary of the 2012 talk of Raffi Krikorian)", "url": HS},
  {"title": "Jaz: When imperfect systems are good, actually: Bluesky's lossy timelines (February 2025)", "url": JAZ}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found04_stage.py)
from found04_stage import STAGE
L["stage"] = STAGE

out = ROOT / "content/lessons/found-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
