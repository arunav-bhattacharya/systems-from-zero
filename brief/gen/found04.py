"""Lesson found-04, the page of the film "One post, three million copies" (brief/FILM.md). Run: python3 brief/gen/found04.py

The running example is the one of the film: Postly with 20 million people, 20 posts and 2,000 reads in a second, 200 followers on average, and 10,000 copies in a second.
The boxes use the demos of the lab (labs/sim/src/demo/kotlin/sfz/found/l04). Their output has no time of a computer, so it is the same everywhere.
Each output is from a run in the cloud (Linux x86_64, 4 processors, JDK 21), 1 January 2027 (brief/runs/found-04), or from arithmetic, or from a source that the text names.
EXPECT comes from the log of the boxes (brief/runs/found-04/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import found04_parts as T
import found04_figs as F
from found04_stage import STAGE

lab = "labs/sim/src"
RUNS = ROOT / "brief/runs/found-04"
assert (RUNS / "demos.log").read_text().rstrip().endswith("== end of demos.sh")


def box(body): return {"lang": "bash", "title": "terminal", "src": f"""
if [ ! -x gradlew ]
then echo "STOP: go into the folder labs first"
else
{body.strip()}
fi
""".strip() + "\n"}


NOON = r"""
noon() {
  ./gradlew :sim:demo --console=plain -q \
    -P main=sfz.found.l04.demo.CopyQueueDemoKt \
    -P args=$1
}
"""
SPREAD = r"""
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l04.demo.TimelineCostDemoKt"""
TRIES = {
 "noon": {"title": "Play the noon of the singer", "minutes": 4,
  "steps": ["Open a terminal in the folder `labs`. All boxes of this lesson run there. They change none of your own files, and you can run each one again, in any order.",
            "The first run can take some minutes, because Gradle loads its parts from the internet.",
            "`if [ ! -x gradlew ]` asks: is the file `gradlew` missing here? `then` prints STOP in this case. `else` begins all other lines, and `fi` ends them.",
            "`./gradlew :sim:demo` starts a demo of the part `sim`. `-P main=` names the program, and `-P args=` gives it one word.",
            "`--console=plain` and `-q` hide the messages of Gradle. The `\\` at the end of a line means: the command goes on in the next line.",
            "The word `one` means: all copies wait in one queue. The singer writes at second 0, and David at second 1.",
            "Before you look: how many copies still wait after 240 seconds?"],
  "code": box(r"""
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l04.demo.CopyQueueDemoKt \
  -P args=one
""")},
 "spread": {"title": "Count the followers of a small network", "minutes": 3,
  "steps": ["The demo builds a network of 100,000 people. Nearly all follow 50 accounts, and a few accounts get most of the followers.",
            "`head -6` shows only the first six lines. The sign `|` gives the output of the demo to `head`.",
            "`p50` is the middle. `p99.9` means: 999 of 1,000 people have this number or fewer. `mean` is the average, and a `follow edge` is one person who follows one other person.",
            "Guess the largest account before you look. Then compare the two last lines: who has the long tail, the followers or the follows?"],
  "code": box(SPREAD.strip() + " \\\n  | head -6")},
 "read": {"title": "Read the program that collects", "minutes": 3,
  "steps": ["`sed -n '/A/,/B/p' file` prints the lines of a file from the first line with A to the next line with B. `^` is the begin of a line.",
            "Find the two counters: `work.writes++` and `work.lookups++`.",
            "How often does each one run, if you follow 200 people and open the app three times?"],
  "code": box(r"""
sed -n '/^class FanOutOnRead/,/^}/p' \
  sim/src/main/kotlin/sfz/found/l04/Timelines.kt
""")},
 "peak": {"title": "An evening, and midnight on New Year", "minutes": 4,
  "steps": ["`noon() { ... }` makes a small command of its own. `$1` is the word after it, so `noon evening` gives the word `evening` to the demo.",
            "`evening` plays one minute with 40 posts in a second, and `peak` one minute with 60. No singer writes here.",
            "Calculate first: how many copies wait after 60 seconds of `peak`?"],
  "code": box(NOON.strip() + "\nnoon evening\nnoon peak")},
 "tries": {"title": "Ten times the servers, or small posts first", "minutes": 4,
  "steps": ["`more` plays the same noon with 100,000 copies in a second.",
            "`small` lets posts with fewer than 50,000 followers go first.",
            "Look at the lines of David and the singer. Who pays in each case?"],
  "code": box(NOON.strip() + "\nnoon more\nnoon small")},
 "hybrid": {"title": "The same noon with the hybrid", "minutes": 4,
  "steps": ["`mix` stores a post with more than 50,000 followers one time, and copies all others.",
            "The next command prices three designs in the small network. `args=25000 100` gives two words: the threshold, and the reads for each post. The quotes keep them together.",
            "`tail -9` shows only the last nine lines.",
            "In the table, `fan-out on read` is to collect, and `fan-out on write` is to copy. `writes per post` are the copies. `celebrities` are the accounts over the line.",
            "Then change 25000 into 50000, and run it again. Which number in the last column gets too large?"],
  "code": box(NOON.strip() + "\nnoon mix\n" + SPREAD.strip() + " \\\n  -P \"args=25000 100\" | tail -9")},
 "own": {"title": "Find the largest one in a list", "minutes": 4,
  "steps": ["`printf '%s\\n'` prints each word in a line of its own. Each word is the customer of one order.",
            "`sort` puts equal names together. `uniq -c` counts equal lines that stand together. `sort -n` puts the smallest number first.",
            "For your own file, write `cat orders.txt |` in place of the `printf` line. Keep the sign `|` at the end. The file must be in the folder `labs`, with one name in each line.",
            "Write down two numbers: the one in the middle, and the last one."],
  "code": box(r"""
printf '%s\n' ana ben cleo ana dan ana eli ana ben ana |
  sort | uniq -c | sort -n
""")},
}
AFTER = {
 "noon": "After 240 seconds, 1,560,005 copies still wait. The 5 at the end are the ones of David. The queue gets shorter by 6,000 in a second, because 4,000 new copies come in.",
 "spread": "The largest account has 67,725 followers, and the average is 50.8. The follows are flat: nearly all follow 50, and only 20 people follow 4,000. The program always begins with the same random number, so your output is the same.",
 "read": "One new post is one write, for each author. For you, one look at the app runs the other line 200 times. Three looks make 600 lookups.",
 "peak": "In the evening, no copy waits. At midnight, 2,000 more wait in each second, so 120,000 after one minute. In this minute, 3,600 posts came. 3,000 are finished, and 1,505 of them are late. The other 600 still wait.",
 "tries": "With ten times the servers, all is over after 31 seconds, and David still waits 29. With small posts first, David does not wait, and the last fan waits 500 seconds.",
 "hybrid": "No post of the noon is late. In the small network, only 5 accounts are over the line, and the slowest post needs 4.7 seconds. With 50000, it needs 9.5 seconds, and this is over the promise of 5.",
 "own": "Ana has five of ten orders, and the one in the middle has one. If a job works through the customers one after the other, Ana decides how long it takes.",
}
if (RUNS / "boxes.log").exists():
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]; assert len(boxes) == len(TRIES)
    for k, o in zip(TRIES, boxes): TRIES[k]["expect"] = "```text\n" + o.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
for k, t in TRIES.items(): t.setdefault("expect", AFTER[k])

D = lambda t, u, k="read": {"title": t, "url": u, "kind": k}
HS, JAZ = "https://highscalability.com/the-architecture-twitter-uses-to-deal-with-150m-active-users/", "https://jazco.dev/2025/02/19/imperfection/"
REFS = {"load": [D("High Scalability: the numbers of Twitter in 2012", HS)], "lossy": [D("Jaz: the home lists of Bluesky, and the copies that it leaves out", JAZ)]}
FIGS = {"spread": F.GSPREAD, "read": F.GREAD, "write": F.GWRITE, "wait": F.GWAIT, "hybrid": F.GHYBRID}

L = {
 "id": "found-04",
 "format": 2,
 "title": "Describing load: the home timeline",
 "film": "found-04",
 "terminal": {"dir": "labs"},
 "minutes": 60,
 "lead": "David sends a photo to five friends, and it arrives five minutes late. No part of the app is broken. One second before him, a singer shared a photo with three million fans.",
 "goal": "By the end, you can describe the load of an app with a few numbers. You can count what two designs of a feed cost. And you can say which accounts need another design.",
 "before": [
  {"id": "found-02", "idea": "p99 is a number that 99 of 100 values do not go over. And a request that waits for many parts is as slow as the slowest part."},
  {"id": "found-01", "idea": "The record is the place that holds a fact. Each other place is a copy, and a program can build it again."}
 ],
 "warmup": {
  "q": "A social app has 100,000 people. On average, each one has 51 followers. The app copies each new post for each follower, 5,000 copies in a second. Which number decides if each post reaches all its followers in 5 seconds?",
  "options": ["The average of 51 followers", "The number of all people, 100,000", "The followers of the largest account", "The number of people who are online"],
  "answer": 2,
  "why": "In the small network of this lesson, the average is 51, and the largest account has 67,725 followers. One post of this account needs 67,725 copies: 13.5 seconds. The average and the number of all people hide this one account."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "You meet this in each program with customers. One shop has half of all orders, or one chat group has all people of the company. Look for a job that goes through all customers, or that sends one message to all members.\n\nWrite down the middle and the largest count. Then ask what the program does for the largest one, and who waits behind it.",
 "mistake": "The usual mistake is to plan with the average, and to test with small accounts. Both look quick, and both numbers are right. Then one large account comes, and all others wait behind it. So put one account into your tests that is as large as your largest one, and ten times larger.",
 "compare": {
  "title": "One way for all, and two ways with a line",
  "a": {"label": "Copy all: 3,000,000 copies", "lang": "kotlin", "title": "CopyAll.kt",
        "src": "fun share(author: Int, post: Long) {\n    record(author, post)\n    for (f in followers(author)) {\n        queue.add(Copy(f, post))\n    }\n}"},
  "b": {"label": "With a threshold: 0 copies", "lang": "kotlin", "title": "Hybrid.kt",
        "src": "val threshold = 10_000 * 5\n\nfun share(author: Int, post: Long) {\n    record(author, post)\n    if (count(author) > threshold) {\n        return\n    }\n    for (f in followers(author)) {\n        queue.add(Copy(f, post))\n    }\n}"},
  "note": "A sketch of the two rules, for the post of the singer. The right one needs a change in the read too: it must look into the rows of the large accounts. In a real app, a list of large accounts decides, and not the count of this moment: see \"A change of the threshold\" below."
 },
 "worked": {
  "title": "Which design? Four lines to calculate",
  "steps": [
   {"say": "Take another app, for news of schools. In the busiest hour, 10 messages come in a second, and 500 reads. Each person follows 20 schools, and a school has 400 followers on average. First, the simplest design.", "lang": "text",
    "code": "500 x 20 = 10,000 lookups\nin a second"},
   {"say": "Now the copies, and one lookup for each read.", "lang": "text",
    "code": "10 x 400 = 4,000 copies\n4,000 + 500 = 4,500 jobs"},
   {"say": "The copies are only about two times less work. Say one server of this app does 20,000 small jobs in a second. Then both designs are fine, so take the one with no copies.", "lang": "text",
    "code": "10,000 < 20,000: collect"},
   {"say": "And the largest school? It has 400,000 followers. With copies, its message needs 20 seconds, also if the server does nothing else. To collect has no such problem.", "lang": "text",
    "code": "400,000 / 20,000 = 20 seconds"}
  ]
 },
 "lab": {
  "title": "Build fan-out on write and the hybrid",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l04/Designs.kt", f"{lab}/main/kotlin/sfz/found/l04/Delivery.kt", f"{lab}/main/kotlin/sfz/found/l04/Timelines.kt", f"{lab}/main/kotlin/sfz/found/l04/FollowGraph.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. Before your work, all 9 fail with `NotImplementedError`.",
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
  "prompt": "Close the lab, and write `homeTimeline` of the hybrid. You have the ready-made timeline of the user in `timelines[user]`, newest first. The celebrities that the user follows are in `celebritiesFollowed[user]`. The posts of each celebrity are in `celebrityPosts`, oldest first. Here the line never moves, so no post is in both places. Count the lookups and return the newest `limit` post ids.",
  "answer": {"lang": "kotlin", "src": "override fun homeTimeline(user: Int, limit: Int): List<Long> {\n    work.lookups++                                      // the ready-made part\n    val merged = ArrayList<Long>(timelines[user].take(limit))\n    for (celebrity in celebritiesFollowed[user]) {\n        work.lookups++                                  // one list per celebrity followed\n        merged += recent(celebrityPosts[celebrity] ?: emptyList(), limit)\n    }\n    return merged.sortedDescending().take(limit)\n}\n"}
 },
 "recap": [
  "Describe the load with numbers: how many in a second, how large, how many reads for each write, and how many for each account.",
  "An average hides the largest account. Write down the middle, p99 and the largest one, and plan for the peak.",
  "Collect at each read: one write for a post, and one lookup for each person that the reader follows.",
  "Copy at each post: one copy for each follower, and one lookup for a read. It wins when people read much more than they write.",
  "One very large account holds up all others. So collect its posts, and copy the small ones. The threshold is copies in a second times the seconds that you allow."
 ],
 "quiz": [
  {"q": "An account writes 20 posts in a day. Each of its 10,000 followers opens the app 3 times in a day. Count only this account. Which design does less work?",
   "options": ["To copy: 10,000 copies against 30,000 lookups", "To collect: 30,000 lookups against 200,000 copies", "Both are equal, because both have 10,000 followers", "To copy, because a read is always more work"],
   "answer": 1,
   "why": "To copy makes 10,000 copies for each of 20 posts: 200,000 in a day. To collect makes one lookup of this row for each read: 10,000 x 3 = 30,000. The followers are on both sides, so the posts and the reads decide. 10,000 copies are the work of one post only."},
  {"q": "A read waits for the rows of 200 people. One lookup in a hundred is slow. About how many of the reads are slow?",
   "options": ["1 of 100", "2 of 100", "87 of 100", "All of them"],
   "answer": 2, "from": "found-02",
   "why": "A read is quick only if all 200 lookups are quick: 0.99 x 0.99 x ..., 200 times, is 0.13. This is true if they are slow at different moments. So 13 of 100 reads are quick, and 87 wait for a slow lookup."},
  {"q": "The servers make 400,000 copies in a second. A post must be in all home lists within 5 seconds. With more than how many followers does the app stop to copy?",
   "options": ["80,000", "400,000", "2,000,000", "200, because this is the average"],
   "answer": 2,
   "why": "400,000 x 5 = 2,000,000. 80,000 is 400,000 / 5, and here you must multiply. With the average as the line, the program must collect most follows again, and the reads get slow."},
  {"q": "An app uses the rule \"2,000 divided by the accounts that you follow\". A person follows 10,000 accounts. What comes into the home list?",
   "options": ["All posts, but later", "About one of five posts", "Only the posts of the 2,000 largest accounts", "About four of five posts"],
   "answer": 1,
   "why": "2,000 / 10,000 = 0.2, and this is one of five. The other copies are never made, so nothing comes later. The rule does not look at the size of the accounts."},
  {"q": "A program keeps one row with the balance for each shop, and each payment changes this row. A ticket shop starts a sale, and its payments get slow. Which number shows the cause?",
   "options": ["The payments in a second of the full program", "The average number of payments for a shop", "The payments for each shop: the middle, p99 and the largest", "The size of one payment"],
   "answer": 2,
   "why": "The ticket shop is the singer of this program: one row with far more work than all others. Only a count for each shop, up to the largest one, shows it."}
 ],
 "terms": [
  {"term": "Load", "plain": "All the work that comes to a system."},
  {"term": "Load parameter", "plain": "A number that describes the load, such as posts in a second or followers of the largest account."},
  {"term": "Peak", "plain": "The highest rate, for example at midnight on New Year."},
  {"term": "Home timeline", "plain": "The list with the newest posts of all people that you follow. Here: home list."},
  {"term": "Fan-out on read", "plain": "Keep each post one time, and collect the posts at each read."},
  {"term": "Fan-out on write", "plain": "Copy each new post into the list of each follower, so that a read is one lookup."},
  {"term": "Celebrity problem", "plain": "One account is so large that its work holds up all others."},
  {"term": "Hybrid", "plain": "A mix of two designs: copy the small accounts, and collect the large ones."}
 ],
 "explain_back": {
  "prompt": "A friend asks: if copies are so much less work, why does the app not copy the posts of a singer? Explain it with numbers.",
  "answer": "A copy for each follower is cheap for a normal account: 200 copies, and then each read is one lookup and not 200. But one post of the singer makes 3,000,000 copies. With 10,000 in a second, this takes 300 seconds, and each post behind it waits too. So the app keeps the post of the singer one time. Each fan collects it with one more lookup."
 },
 "deeper": {
  "minutes": 10,
  "body": "The price of one job. This lesson counts a copy and a lookup as one job each. In practice, they are not equal. Measure both, and multiply. Then compare posts x followers x price of a copy with reads x follows x price of a lookup.\n\nWho waits? To collect lets the reader wait. To copy lets the post wait in a queue, and nobody looks at a clock. For most apps this is the better place for the wait, as long as the queue stays short.\n\nOne statement or many. On our small cloud computer, one database saved 3,000,000 copies in 6 to 10 seconds with one large statement. One after the other, it saved 3,000 to 3,600 in a second. So a pack of many copies is much cheaper than single ones. But the home lists of many million people are on many computers, and each pack goes to one of them.\n\nA change of the threshold. Write the number of each large account into a small list, and let the read use this list. Move an account over the line in two steps: first the read collects it and removes doubles, and only then the copies stop. In the other order, its newest posts are missing until the read collects them. On the way back under the line, begin with the copies: new posts, and those since the change. Only then the read stops to collect.\n\nBluesky tells the price of one copy in its home lists: about 600 microseconds on average, and up to 15 milliseconds at p99."
 },
 "sources": [D("High Scalability: The architecture Twitter uses to deal with 150M active users (2013, about a talk of Raffi Krikorian)", HS), D("Jaz: When imperfect systems are good: the home lists of Bluesky (2025)", JAZ)]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-04.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.name)
