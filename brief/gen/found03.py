"""Lesson found-03, the page of the film "When help keeps it down" (brief/FILM.md). Run: python3 brief/gen/found03.py

The running example is the one of the film: a Friday evening of Fernpay with 800 payments in a second, two servers that can do 500 each, a timeout of 2 seconds and three retries.
The boxes use the demos of the lab (labs/sim/src/demo/kotlin/sfz/found/l03). The lab itself is older: 200 ms, a fault of 5 seconds.
Each output is from a run on a Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027 (brief/runs/found-03), or from arithmetic, or from a source that the text names.
EXPECT comes from the log of the boxes (brief/runs/found-03/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import found03_parts as T
import found03_figs as F
from found03_stage import STAGE

lab = "labs/sim/src"
RUNS = ROOT / "brief/runs/found-03"
assert (RUNS / "demos.log").read_text().rstrip().endswith("== end of demos.sh")


def sh(src): return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


def box(body): return sh(f"""
if [ ! -x gradlew ]
then echo "STOP: go into the folder labs first"
else
{body.strip()}
fi
""")


EVENING = r"""
evening() {
  ./gradlew :sim:demo --console=plain -q \
    -P main=sfz.found.l03.demo.RetryStormDemoKt \
    -P args=$1
}
"""
ONE = r"""
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l03.demo.%sKt
"""
TRIES = {
 "evening": {"title": "Play the evening", "minutes": 4,
  "steps": ["Open a terminal in the folder `labs`. All boxes of this lesson run there. They write nothing outside of this folder, and you can run each one again, in any order.",
            "`if [ ! -x gradlew ]` asks: is the file `gradlew` missing here? `then` prints STOP in this case. `else` begins all other lines, and `fi` ends them.",
            "`./gradlew :sim:demo` starts a demo of the part `sim`. `-P main=` names the program, and `-P args=` gives it one word.",
            "`--console=plain` and `-q` hide the messages of Gradle. The `\\` at the end of a line means: the command goes on in the next line.",
            "The word `retry` means: each phone sends up to three retries, at once after its timeout.",
            "Each row is one second. `payments` are new, and `requests` are new ones and retries together. `good` and `late` are answers, and `waiting` is the queue at the end of this second.",
            "Before you look: server 2 works again from second 40 on. When do good answers come back?"],
  "code": box(r"""
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l03.demo.RetryStormDemoKt \
  -P args=retry
""")},
 "spare": {"title": "Count the bad days, and the broken disks", "minutes": 4,
  "steps": ["`TwoServersDemo` plays one million days. On each day, it takes random numbers: server 1, server 2 and the drive are down or not.",
            "Calculate first: 1,000,000 / 100 / 100 days with both servers down. And how many with the drive, 1 day in 1,000?",
            "`DiskOddsDemo` is about the small text \"How often does a disk break?\". `AFR` is the annualized failure rate. Read only the first four lines."],
  "code": box((ONE % "TwoServersDemo").strip() + "\n" + (ONE % "DiskOddsDemo").strip())},
 "errors": {"title": "A program that hides its last error", "minutes": 4,
  "steps": ["A job sends the money of the day to five shops. The bank is a small class in the program, so no money moves. `m-bikes` is one of the shops, and a payout is the money for one shop.",
            "The demo plays three versions. The first one catches the error and does nothing, and the next one writes a warning. The last one sends up to two retries, and if this does not help, the job says FAILED.",
            "In the last run, the bank fails each time. Guess what this version reports.",
            "Then look into your own code: what does it do after the last retry?"],
  "code": box(ONE % "ErrorHandlerDemo")},
 "storm": {"title": "Start again, or let fewer in", "minutes": 4,
  "steps": ["`evening() { ... }` makes a small command of its own. `$1` is the word after it, so `evening restart` gives the word `restart` to the demo.",
            "`restart`: at second 100, the queue gets empty, and both servers start again until second 129. The phones go on with their retries in this time. Look at the seconds 130 to 133.",
            "`quarter`: from second 100 to 399, only 200 new payments may come in. Look at `waiting`, and find the time when `good` comes back.",
            "Then look at second 400: all 800 payments come again."],
  "code": box(EVENING.strip() + "\nevening restart\nevening quarter")},
 "budget": {"title": "A pause, and then a budget", "minutes": 4,
  "steps": ["Calculate first: how many requests come in each second with a budget of ten percent?",
            "`pause` and `budget` are two more words of the same demo. All other numbers are the same.",
            "Look at second 100 of both tables. Then look at `waiting` of the budget from second 39 on. How many go away in one second?"],
  "code": box(EVENING.strip() + "\nevening pause\nevening budget")},
 "old": {"title": "Throw old requests away", "minutes": 4,
  "steps": ["`skip`: three retries, and the servers throw away requests that are older than two seconds.",
            "`both`: the same, with the budget.",
            "Compare the column `late` with the other tables. Then compare `requests` and `waiting` at second 39."],
  "code": box(EVENING.strip() + "\nevening skip\nevening both")},
 "review": {"title": "Write three lines again", "minutes": 4,
  "steps": ["Read the three lines in the box. Each one names a person.",
            "Write each line again, so that it says what the system allowed. Invent the details that you need.",
            "Then write one repair for each line. It must change a program, an alarm or a test."],
  "code": {"lang": "text", "title": "three lines of a review", "src": "1. A developer ran a change\n   on the wrong database.\n2. The person on call\n   was too slow.\n3. The testers did not test\n   the error.\n"}},
}
AFTER = {
 "evening": "The last second with good answers in this table is 15. From second 40 on, the servers do 1,000 in a second, and each answer is late. The simulation has no random part here, so your output is the same.",
 "spare": "94 days are close to the 100 of the calculation, because the days are random. With the drive, it is ten times as many. Your numbers are the same, because the program always begins with the same random number. 10,000 disks lose 136 in a year.",
 "errors": "The first two versions say OK, and `m-bikes` gets no money. The last one sends a retry, and all five shops get their money. When the bank fails each time, the job says FAILED, and a person can repair it. The line with `warn` can stand at another place of your output.",
 "storm": "After the new start, good answers come for three seconds. With only 200 payments, `waiting` loses 200 in each second, and between second 340 and 350 good answers come back.",
 "budget": "With the pause, still 3,200 requests come, a little more or less. With the budget, it is 880, and `waiting` loses 120 in each second. The program makes the random part of the pause always in the same way, so your output is the same.",
 "old": "Both are good from second 40 on. In the fault, each of the 500 answers in a second is good. With `skip`, 1,700 requests come in a second, because 300 phones still send three retries. With `both`, it is 880.",
 "review": "Your details can be different. For example:\n\n1. \"The program took the name of the database from a setting, and did not show it.\" Repair: it prints the name, and for the real database it needs one more word.\n2. \"The first alarm came into a group chat. The phone rang 20 minutes later.\" Repair: this alarm calls at once.\n3. \"No test let the bank fail.\" Repair: a test in which the bank fails, and the job must say FAILED.",
}
SHELL = [k for k in TRIES if k != "review"]
if (RUNS / "boxes.log").exists():
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]; assert len(boxes) == len(SHELL)
    for k, o in zip(SHELL, boxes): TRIES[k]["expect"] = "```text\n" + o.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
for k, t in TRIES.items(): t.setdefault("expect", AFTER[k])

D = lambda t, u, k="read": {"title": t, "url": u, "kind": k}
BB, YUAN = "https://www.backblaze.com/blog/backblaze-drive-stats-for-2025/", "https://www.usenix.org/system/files/conference/osdi14/osdi14-paper-yuan.pdf"
BRON, HUANG = "https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf", "https://www.usenix.org/system/files/osdi22-huang-lexiang.pdf"
OVER, CASC = "https://sre.google/sre-book/handling-overload/", "https://sre.google/sre-book/addressing-cascading-failures/"
ENVOY, S3 = "https://www.envoyproxy.io/docs/envoy/latest/api-v3/config/cluster/v3/circuit_breaker.proto", "https://aws.amazon.com/message/41926/"
REFS = {
 "disk": [D("Backblaze: broken disks in 2025", BB)],
 "errors": [D("Yuan and others: Simple Testing Can Prevent Most Critical Failures (OSDI 2014)", YUAN)],
 "storm": [D("Bronson and others: Metastable Failures in Distributed Systems (HotOS 2021)", BRON), D("Huang and others: Metastable Failures in the Wild (OSDI 2022)", HUANG)],
 "budget": [D("Google SRE book: Handling Overload (a limit of 10 percent)", OVER), D("Envoy: retry budget", ENVOY, "docs")],
 "old": [D("Google SRE book: Addressing Cascading Failures (work for nobody)", CASC)],
 "review": [D("AWS: what happened to Amazon S3 on 28 February 2017", S3)],
}
FIGS = {"busy": F.BUSY, "fault": F.FAULT, "retry": F.RETRY, "late": F.LATE, "budget": F.BUDGET, "rules": F.RULES, "why": F.WHY}

L = {
 "id": "found-03",
 "format": 2,
 "title": "Faults, failures and the people who run systems",
 "film": "found-03",
 "terminal": {"dir": "labs"},
 "minutes": 60,
 "lead": "One server stops for thirty seconds. Then it works again. But for two hours, no phone shows the word \"paid\", because each phone asks again and again.",
 "goal": "By the end, you can tell a fault from a failure. You can count how many requests come when all phones send retries. And you can stop such a storm with a budget, and with servers that throw old requests away.",
 "before": [
  {"id": "found-02", "idea": "A server takes one request after the other, and the others wait in a queue. The time until the answer is the response time."},
  {"id": "found-01", "idea": "A key is a name that belongs to one payment only."}
 ],
 "warmup": {
  "q": "Two servers can do 1,000 requests in a second, and 800 payments come in. One server is gone for 30 seconds. A phone waits 2 seconds, and then it sends up to three retries. A retry costs as much work as a new request. Then the server works again. When do good answers come back?",
  "options": ["At once, because both servers work again",
              "About 10 seconds later, when the queue is empty",
              "About 30 seconds later, as long as the fault took",
              "Not in this test, which goes on for 160 more seconds"],
  "answer": 3,
  "why": "Each payment sends four requests, so 3,200 come in a second, and the servers can do 1,000. The queue never gets empty. In the simulation, the good answers were still 0 at the end, and also after two hours."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "You have retries that you did not write. Many libraries for the web, for databases and for the cloud send them by themselves. Search for `retry`, and look into the settings of each library that calls another computer.\n\nFor each place, write two numbers: how many requests it can make of one, and how many calls you have in a second. Multiply them, and compare the result with what the other side can do. If it is more, that place needs a budget.",
 "mistake": "The usual mistake is to add a longer pause, and to call the program safe. A pause with a random part is good if the line is cut for one second, and each request gets a no at once. But here, each payment still sends four requests. In the simulation, 3,194 requests came in second 100, against the 1,000 that the servers can do. So count all retries in one place, and give them a limit together.",
 "compare": {
  "title": "A phone that decides alone, and one place that counts",
  "a": {"label": "Each phone alone: 3,200 requests", "lang": "kotlin", "title": "Alone.kt",
        "src": "fun mayRetry(number: Int): Boolean {\n    // number 1 is the first request\n    return number < 4\n}"},
  "b": {"label": "One jar for all: 880 requests", "lang": "kotlin", "title": "Jar.kt",
        "src": "var coins = 0.0\n\nfun onNewPayment() {\n    coins = minOf(10.0, coins + 0.1)\n}\n\nfun mayRetry(number: Int): Boolean {\n    if (number >= 4 || coins < 1.0) {\n        return false\n    }\n    coins -= 1.0\n    return true\n}"},
  "note": "A sketch of the two rules in `RetryStormDemo`. The left one looks careful, because it has a limit. But it is a limit for one phone, and not for all. In a real front program, many requests come at the same time, so the change of `coins` needs a lock."
 },
 "worked": {
  "title": "Will it get good again? Four lines to calculate",
  "steps": [
   {"say": "Take another app. Its servers can do 600 requests in a second, and 400 payments come in. Each program that calls sends up to two retries, and a retry costs as much work as a new request. First: how many requests does one payment make at most?", "lang": "text",
    "code": "1 + 2 = 3 requests"},
   {"say": "Now the worst second: no answer is good, and all callers ask again.", "lang": "text",
    "code": "400 x 3 = 1,200 requests\n1,200 > 600: a storm can stay"},
   {"say": "How many payments can come in, so that a storm ends by itself? Divide what the servers can do by the requests of one payment.", "lang": "text",
    "code": "600 / 3 = 200 payments"},
   {"say": "Now a budget of 10 percent. Compare again, and see how many old requests go away in each second.", "lang": "text",
    "code": "400 + 40 = 440 requests\n440 < 600: the storm ends\n600 - 440 = 160 old ones less"}
  ]
 },
 "lab": {
  "title": "Start a storm, and end it with your own budget",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l03/RetryStorm.kt", f"{lab}/main/kotlin/sfz/found/l03/DiskOdds.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l03.*'",
  "steps": [
   "Go into the folder `labs` and run the tests. Before your work, 10 of 14 fail with `NotImplementedError`.",
   "Read `simulateStorm` in `RetryStorm.kt`. Its times are shorter: a timeout of 200 ms, and a fault from second 10 to 15 with 400 in place of 500. An attempt is one request, and a token is a coin.",
   "Write `RetryBudget.onRequest` and `allowRetry`. The text above each one says what it must do. Run the tests: the tests of the budget pass.",
   "In `DiskOdds.kt`, write the four functions about broken disks. `ratePerHour` is there.",
   "Run the tests until all 14 pass. The last test of `DiskOddsTest` compares your formula with a simulation."
  ],
  "hints": [
   "`onRequest`: `tokens = minOf(maxTokens, tokens + ratio)`.",
   "`allowRetry`: return false when `attempt >= maxAttempts` or `tokens < 1.0`. Else take 1.0 away, and return true.",
   "`lossChancePerYear`: with `val lambda = ratePerHour(afr)`, return `copies * lambda.pow(copies) * repairHours.pow(copies - 1) * HOURS_PER_YEAR`."
  ],
  "done_when": "All 14 tests in `RetryStormTest` and `DiskOddsTest` pass."
 },
 "drill": {
  "title": "The storm, from memory",
  "minutes": 4,
  "prompt": "Close the page, and answer. (1) What is a fault, and what is a failure? (2) 800 payments, three retries each: how many requests? (3) Why does the storm go on after the fault? (4) Why does a pause not end it? (5) Which two cures end it, and what does each one do?",
  "answer": {"lang": "text", "src": "(1) A fault is one broken part.\n    A failure is a broken promise\n    of the full app.\n(2) 800 x 4 = 3,200 in a second.\n(3) The queue is full, so each\n    answer is late, and each late\n    answer makes a new retry.\n(4) It moves the retries, and each\n    payment still makes four requests.\n(5) A budget: 1 retry for 10 new\n    payments, so 880 and not 3,200.\n    Throw old requests away: no work\n    for phones that gave up.\n"}
 },
 "recap": [
  "A fault is one broken part, and a failure is a broken promise. A spare part helps if it can do all the work alone, and if both do not need the same thing.",
  "A timeout ends a wait, and a retry repairs a lost request. The same payment number on each retry makes it safe.",
  "800 payments with three retries each make 3,200 requests in a second. The servers then answer phones that gave up, and this goes on after the fault.",
  "A pause moves retries. A budget limits them, and one place must count them for all phones.",
  "Let the server throw away what nobody waits for. And after a failure, ask why it was possible, and write a repair with a name and a date."
 ],
 "quiz": [
  {"q": "A shop has two servers. Each one can do all the work alone. Both need the same database. The database stops. What is this?",
   "options": ["A fault only, because both servers still run",
               "A failure, and the database is a single point of failure",
               "A retry storm, because two servers ask one database",
               "No problem, because the second server is a spare part"],
   "answer": 1,
   "why": "Both servers run, but no customer can buy, so the promise is broken. The database alone can stop everything. A second server does not help against a fault in a part that both need."},
  {"q": "A server can do 1,000 requests in a second. 300 payments come in, and each caller sends up to four retries. A retry costs as much work as a new request. A fault of one minute ends. Can a storm stay?",
   "options": ["No, because 300 is less than 1,000",
               "Yes, because 300 x 5 = 1,500 requests can come in a second",
               "No, because after four retries each caller gives up",
               "Yes, but only if the fault comes back"],
   "answer": 1,
   "why": "One payment makes 1 + 4 = 5 requests. 300 x 5 = 1,500, and this is more than 1,000. Each caller gives up, but each second brings 300 new ones."},
  {"q": "In a storm, all servers show \"100% busy\", and no customer gets an answer. The fault is over. What helps first?",
   "options": ["Start all servers again, and change nothing else",
               "Let fewer new payments in until the queue is empty",
               "Give each phone one more retry",
               "Make the queue longer, so that no request gets lost"],
   "answer": 1,
   "why": "With fewer payments, fewer requests come than the servers can do, and the queue gets empty. A new start alone helped for three seconds in the simulation. A longer queue makes each answer even later."},
  {"q": "A queue has one worker that is busy 99 percent of the time. A few more requests come. What happens to the response time?",
   "options": ["It stays the same, because the work of each request is the same",
               "It gets a little longer, by one percent",
               "It gets much longer, because nearly no free time is left to empty the queue",
               "It gets shorter, because the worker is used well"],
   "answer": 2, "from": "found-02",
   "why": "The wait comes from the queue, and not from the work. Without free time, a queue never gets shorter. Retries push a server into this state, and then each answer is later than the timeout."},
  {"q": "A new version of a program stopped the app. Which line of the review helps most?",
   "options": ["Anna must test better before a new version",
               "All developers read the rules for new versions again",
               "A new version goes to one server first, and a program looks at the good answers before it goes on. Ben builds it until Friday",
               "No new version on Fridays"],
   "answer": 2,
   "why": "It changes the system, and it has a name and a date. The first two lines hope that people make no mistake. No change on Fridays moves the risk to Monday."}
 ],
 "terms": [
  {"term": "Fault and failure", "plain": "A fault is one part that does not work. A failure is the full app that breaks its promise to the people who use it."},
  {"term": "Redundancy and single point of failure", "plain": "Redundancy is a spare part for the same work, for example a second server. A single point of failure is a part that alone can stop everything."},
  {"term": "Timeout", "plain": "The limit for a wait. After it, the caller gives up. The server does not hear this."},
  {"term": "Retry", "plain": "The same request, sent again because no answer came."},
  {"term": "Goodput", "plain": "The number of answers in a second that somebody still waits for."},
  {"term": "Retry storm (metastable failure)", "plain": "A failure that stays when its cause is gone, because retries keep the queue full."},
  {"term": "Retry budget", "plain": "A limit for the retries of all callers together, for example one retry for ten new requests."},
  {"term": "Blameless review", "plain": "A talk after a failure that asks why it was possible, and not who did it. Another name is blameless post-mortem."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our app is safe. It sends each request up to four times, with a pause between them.\" Explain when this helps, and when it makes things worse.",
  "answer": "It helps when one request gets lost, or when the line is cut for a moment: the retry comes a little later and works. It makes things worse when the server already has too much work. Then each payment brings four requests, so 800 payments make 3,200 in a second. The queue gets full, each answer comes after the timeout, and this makes the next retries. The storm stays when the fault is over. The pause does not change the number. So one place must count: one retry for ten new requests. And the server must look at the time of a request, and throw it away if nobody waits for it. Each payment also needs its own number, or a retry can take the money two times."
 },
 "deeper": {
  "minutes": 6,
  "body": "Retries multiply when programs call each other in a row. The Google SRE book has an example: three places in a row, and each one sends up to three retries. Then one click can make 4 x 4 x 4 = 64 requests to the database. So let only one place send retries: the one directly before the part that does not answer. The others pass the error on.\n\nThe same book tells how to end such a storm: first repair the cause. Then let in much less, sometimes only one percent, until the servers are well. Then let in more, step by step. This is the evening of Max, in better order.\n\nThe front program can also say \"no, do not ask again\". The book gives this answer a name of its own, so that no caller sends a retry after it."
 },
 "sources": [
  {"title": "Google SRE book: Addressing Cascading Failures", "url": CASC},
  {"title": "Google SRE book: Handling Overload", "url": OVER},
  {"title": "Huang and others: Metastable Failures in the Wild (OSDI 2022)", "url": HUANG},
  {"title": "Backblaze Drive Stats for 2025", "url": BB},
  {"title": "AWS: Summary of the Amazon S3 service disruption, 28 February 2017", "url": S3}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-03.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
