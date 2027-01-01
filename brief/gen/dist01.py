"""Lesson dist-01, the page of the film "Did he pay or not?" (brief/FILM.md). Run: python3 brief/gen/dist01.py

The running example is the one of the film: Frank pays 40 dollars to taxi 88, and the key is 7f3a. The boxes use a small payment system in Docker (labs/env/pay.yml).
The lab is a model in Kotlin (labs/sim, package sfz.dist.l01). Each output is from a run with PostgreSQL 18.7 and Python 3.14 in Docker on a Mac (Apple M2 Max),
1 January 2027 (brief/runs/dist-01), or from arithmetic, or from a source that the text names. EXPECT comes from the log of the boxes (brief/runs/dist-01/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import dist01_parts as T
import dist01_figs as F
from dist01_stage import STAGE

LAB = "labs/sim/src"
PG = "https://www.postgresql.org/docs/18/"
KERNEL = "https://docs.kernel.org/networking/ip-sysctl.html"
STRIPE = "https://docs.stripe.com/api/idempotent_requests"
NGINX = "https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_next_upstream"
BAILIS = "https://aphyr.com/posts/288-the-network-is-reliable"
ALQ = "https://www.usenix.org/system/files/osdi18-alquraan.pdf"
CF = "https://blog.cloudflare.com/a-byzantine-failure-in-the-real-world/"
RUNS = ROOT / "brief/runs/dist-01"

# ---------------------------------------------------------------- the numbers, read from the logs
log = lambda n: (RUNS / n).read_text()
for n in ("cases", "film", "cancel", "limit", "cut", "count", "bank", "repair"): assert log(n + ".log").rstrip().endswith(f"== end of {n}.sh"), n
run1 = log("limit.log"); run1 = run1[run1.index("== run 1"):run1.index("== run 2")]
later = dict(re.findall(r"limit +([\d.]+) s: +(\d+)", run1))
c = log("count.log"); ten = c[c.index("== 10 of 100 messages lost, 2 tries, nokey"):]; dark = c[c.index("== 20 of 100 messages lost, 2 tries, nokey"):]
none, paid = re.search(r"try 1:.*?, +(\d+) have none, and +(\d+) of", ten).groups(); two = re.search(r"try 2:.*more: (\d+)", ten)[1]
dnone, dpaid = re.search(r"try 1:.*?, +(\d+) have none, and +(\d+) of", dark).groups()
assert (none, paid) == ("177", "82") and re.search(r"try 2:.*more: (\d+)", c[c.index("2 tries, key"):])[1] == "0"
VAL = {"LA": later["0.5"], "LB": later["1"], "LC": later["2"], "LD": later["3"], "C2": two, "DARK": dnone, "DPAID": dpaid, "MS0": re.search(r"after (\d+) milli", log("cases.log"))[1]}
print(VAL)
for k in range(8):
    b = getattr(T, f"P{k}")
    for a, v in VAL.items(): b = re.sub(rf"\b{a}\b", v, b)
    setattr(T, f"P{k}", b)


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


DRILL = """fun onRequest(from: String,
              request: AuthRequest) {
  val key = request.key
  if (!dedupe) {    // no check
    charge(request) {
      reply(from, key, it)
    }
    return
  }
  val known = codes[key]
  when {
    // the old answer again
    known != null ->
      reply(from, key, known)
    // its answer is on the way
    key in working -> Unit
    else -> {
      working += key
      charge(request) { code ->
        codes[key] = code
        working -= key
        reply(from, key, code)
      }
    }
  }
}
"""

TRIES = {
 "start": {"title": "Pay two times, and read the log", "minutes": 4,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on. Keep this terminal for all boxes, and use these commands only here.",
            "`-f` names the file that describes the parts. `up -d --wait` starts them in the background, and waits until all are ready. The first start downloads two official images, PostgreSQL and Python.",
            "`\"$@\"` stands for all words that you write after `dc`. `--progress quiet` hides the messages of Docker. The `<` before `/dev/null` keeps a command from eating the next lines that you paste.",
            "`BILL` is the text of the request. `2>&1` shows errors at the same place as answers.",
            "`exec db psql` opens the console of PostgreSQL in the part `db`. `-T` runs it without a screen of its own, `-U sfz` is the name of the login, and `-c` runs one command.",
            "`logs server` shows the log of the server, and `--no-log-prefix` leaves out the name before each line. Guess how many rows two equal requests make.",
            "To run the box a second time, first run `dc down -v`. Be careful: this stops all parts of this lab, and deletes them with all their payments."],
  "code": sh(r"""
dc() {
  docker compose --progress quiet \
    -f env/pay.yml "$@" < /dev/null
}
pay() {
  curl -sS -m 2 -d "{$1}" \
    localhost:18080/pay 2>&1
}
BILL='"account": "frank",
  "to": "taxi 88", "amount": 40'
dc up -d --wait
pay "$BILL"
pay "$BILL"
dc logs --no-log-prefix server
dc exec -T db psql -U sfz -c "
  SELECT id, account, paid_to, amount, state
  FROM payments"
""")},
 "six": {"title": "Make all six cases", "minutes": 6,
  "steps": ["`sql` runs one command in the database. `-q` hides short messages, and `-At` prints only the values. `net` tells the small network what it does with the next request.",
            "`empty` starts again. `TRUNCATE` deletes all rows of the table `payments` of this lab, and `RESTART IDENTITY` begins again with number 8001. Never use it on a real table.",
            "`look` counts the payments: once when `curl` has given up, and once six seconds later.",
            "`pause` stops the server, and `unpause` lets it go on. `kill` ends it at once, as if its computer goes off. `up` starts it again.",
            "`lose-request` is case 1, `slow-request` case 2, `lose-answer` case 5 and `slow-answer` case 6. With the stopped server, `kill` is case 3 and `unpause` is case 4.",
            "Before each case, guess the two numbers. The box needs about one minute."],
  "code": sh(r"""
sql() {
  dc exec -T db psql -U sfz -q -At -c "$1"
}
net() {
  dc exec -T net sh -c "echo $1 > /tmp/mode"
}
empty() {
  sql "TRUNCATE payments RESTART IDENTITY"
  sql "UPDATE accounts SET balance = 200
    WHERE name = 'frank'"
}
look() {
  N=$(sql "SELECT count(*) FROM payments")
  echo "$1: $N in the table"
}
for mode in lose-request slow-request \
    lose-answer slow-answer; do
  echo "-- $mode"
  empty; net $mode
  pay "$BILL"; look "now"
  sleep 6; look "6 s later"
done
net good
for end in kill unpause; do
  echo "-- the server stops, then: $end"
  empty; dc pause server
  pay "$BILL"; look "now"
  dc $end server
  sleep 6; look "6 s later"
  dc up -d --wait server
done
""")},
 "errors": {"title": "One error is sure, and one is not", "minutes": 4,
  "steps": ["On port 18999, no program listens. Guess the error of the first `curl`. `$?` is the number of its error.",
            "Then the same request goes to the real port, and the answer gets lost.",
            "The last command is the demo of the lab, six cases in calculated time. `-q` hides the messages of Gradle, and `-Pmain` names the demo."],
  "code": sh(r"""
curl -sS -m 2 -d "{$BILL}" \
  localhost:18999/pay
echo "error number $?"
empty; net lose-answer
curl -sS -m 2 -d "{$BILL}" \
  localhost:18080/pay
echo "error number $?"
look "no answer"
net good
./gradlew -q :sim:demo \
  -Pmain=sfz.dist.l01.demo.SilenceDemoKt
""")},
 "tcp": {"title": "A receipt, and nobody reads", "minutes": 5,
  "steps": ["`receipt.py` sends one request directly to the server. Then it asks its own kernel: how many bytes have no receipt yet?",
            "`run look` starts a small helper that asks the kernel of the server how many bytes wait there. `--no-deps` leaves all other parts alone, and `--rm` deletes the helper after its work.",
            "`&` runs a command beside the next one, and `wait` waits for its end. Your terminal can print a line with a number for it.",
            "Guess the two numbers of bytes while the program of the server is stopped.",
            "`limit.py` sends 50 payments in each second for 20 seconds. After six seconds, the server stops for four seconds. Guess how many good answers come after half a second."],
  "code": sh(r"""
empty
dc pause server
dc exec -T phone python receipt.py &
sleep 1.2
dc run --no-deps --rm look
wait
look "stopped"
dc unpause server
sleep 1; look "it goes on"
(sleep 6; dc pause server
 sleep 4; dc unpause server) &
dc exec -T phone python limit.py
wait
""")},
 "count": {"title": "Count 1,000 payments", "minutes": 3,
  "steps": ["`net 10` means: 10 of 100 requests get lost, and 10 of 100 answers too.",
            "`count.py 2 nokey` sends 1,000 payments of one dollar. Each payment with no answer is sent one more time, with no key.",
            "Calculate first: how many have no answer, and how many of these are paid?",
            "Then one single request arrives two times. If you run the box again, other requests get lost, and the numbers are a little different."],
  "code": sh(r"""
empty
net 10
dc exec -T phone python count.py 2 nokey
empty
net two-copies
pay "$BILL"
look "one request"
net good
""")},
 "key": {"title": "The same key, and a closed app", "minutes": 6,
  "steps": ["`KEY` is the bill with a key, and the database lets each key in only one time. First, the answer gets lost, and the same request goes out again. Guess the number of rows.",
            "Then two requests come at the same time. `\"work\": 1` makes the first one work for one second. Then comes the same key with another amount: `sed s/40/45/` changes the 40 in the text to 45.",
            "`app.py` plays the app: it makes a key for the bill `ride-512`, saves it in a file, and tries. `rm -f` deletes the saved key of an earlier run.",
            "`timeout -s KILL 2.8` ends the app after 2.8 seconds, as if somebody closes it. The word `Killed` is right here.",
            "At the end, the 1,000 payments run again, now each one with its key."],
  "code": sh(r"""
KEY="\"key\": \"7f3a\", $BILL"
empty; net lose-answer
pay "$KEY"
net good
pay "$KEY"
look "case 5, two requests"
empty
pay "\"work\": 1, $KEY" &
sleep 0.3
pay "$KEY"
wait
look "at the same time"
pay "$(echo "$KEY" | sed s/40/45/)"
empty; net lose-answer
dc exec -T phone sh -c "
  rm -f /tmp/ride-512.json
  timeout -s KILL 2.8 \
    python app.py ride-512 'taxi 88' 40"
net good
dc exec -T phone \
  python app.py ride-512 "taxi 88" 40
look "a closed app"
net 10
dc exec -T phone python count.py 2 key
net good
""")},
 "bank": {"title": "The bank gives no answer", "minutes": 5,
  "steps": ["First, Frank wants to pay cash while his request is late. `cancel` sends the key to the server. Guess its answer, and what the late request does.",
            "`card` pays with a card of another bank. The server asks the bank over `net2` and waits one second, so here `curl` waits a bit longer: `-m 3`.",
            "`orders` prints the list of the bank, and `-d bank` names its database. `TRUNCATE orders` empties this list of the lab, so that you can run the box again.",
            "`job.py 0 600` is one run of the job. The first number says how many seconds a payment must be open: here 0, and in real life 60. The last number says after how many seconds the job cancels.",
            "`job.py 0 0` cancels at once. In this case, the first request is still on its way. Guess what the bank does with it."],
  "code": sh(r"""
net2() {
  dc exec -T net2 sh -c "echo $1 > /tmp/mode"
}
card() {
  curl -sS -m 3 -d "{\"key\": \"$1\", $BILL}" \
    localhost:18080/card
}
cancel() {
  curl -sS -m 3 -d "{\"key\": \"$1\", $BILL}" \
    localhost:18080/cancel
}
mine() {
  sql "SELECT id, key, state
    FROM payments ORDER BY id"
}
orders() {
  dc exec -T db psql -U sfz -d bank -At -c \
    "SELECT key, state FROM orders ORDER BY at"
}
empty; net slow-request
pay "$KEY"
net good; cancel 7f3a
sleep 6; mine
sql "SELECT balance FROM accounts
  WHERE name = 'frank'"
empty
dc exec -T db psql -U sfz -d bank -q \
  -c "TRUNCATE orders"
net2 lose-answer; card 7f3a
echo "here:"; mine
echo "at the bank:"; orders
net2 good
dc exec -T server python job.py 0 600
net2 slow-request; card 91d0
net2 good
dc exec -T server python job.py 0 0
sleep 6
echo "here:"; mine
dc logs --no-log-prefix bank
""")},
 "back": {"title": "Find the pairs, and give 40 back", "minutes": 5,
  "steps": ["`empty` deletes the payments of this lab. Then nine payments of one day come into the table. `make_interval` adds seconds to eight o'clock.",
            "The search joins the table with itself: `a` is the earlier payment of a pair, and `b` the later one. Guess the pairs before you look.",
            "`WITH back AS (...)` saves the payment back to Frank, with the key `back-8006`. Only if it is new, the `UPDATE` adds its amount.",
            "Both belong to one command, so they are one transaction. The box runs it two times.",
            "Be careful: the last line, `down -v`, stops all parts of this lab, and deletes them with all their data. To run a box again after this, begin with box 1."],
  "code": sh(r"""
empty
sql "UPDATE accounts SET balance = 120
  WHERE name = 'frank'"
sql "INSERT INTO payments
    (account, paid_to, amount, state, at)
  SELECT account, paid_to, amount, state,
    timestamp '2026-11-09 08:00'
      + make_interval(secs => s)
  FROM (VALUES
    ('grace', 'taxi 12', 40, 'paid', 605),
    ('tom',   'kiosk 7',  4, 'paid', 1900),
    ('tom',   'kiosk 7',  4, 'paid', 1945),
    ('ivy',   'taxi 30', 25, 'paid', 15300),
    ('frank', 'taxi 88', 40, 'paid', 21731),
    ('frank', 'taxi 88', 40, 'paid', 21751),
    ('grace', 'taxi 30', 40, 'paid', 38412),
    ('ivy',   'taxi 30', 25, 'refused', 39670),
    ('ivy',   'taxi 30', 25, 'paid', 39690)
  ) v (account, paid_to, amount, state, s)"
dc exec -T db psql -U sfz -c "
  SELECT a.id, b.id AS later, a.account,
    a.paid_to, a.amount, b.at - a.at AS between
  FROM payments a JOIN payments b
    ON  b.account = a.account
    AND b.paid_to = a.paid_to
    AND b.amount = a.amount AND b.id > a.id
    AND b.at - a.at < interval '5 minutes'
  WHERE a.state = 'paid' AND b.state = 'paid'"
for run in 1 2; do
  sql "WITH back AS (
      INSERT INTO payments
        (key, account, paid_to, amount, state)
      VALUES ('back-8006', 'taxi 88',
        'frank', 40, 'paid')
      ON CONFLICT (key) DO NOTHING
      RETURNING paid_to, amount)
    UPDATE accounts
    SET balance = balance + back.amount
    FROM back WHERE name = back.paid_to"
  echo "run $run, balance of Frank:" \
    $(sql "SELECT balance FROM accounts
      WHERE name = 'frank'")
done
dc down -v
""")},
}
AFTER = {
 "start": "Two payments, 8001 and 8002, and no error anywhere. Your times are different.",
 "six": "`curl` prints the same error six times. In the table, two cases have a payment at once, and two more have one later. Your milliseconds are different.",
 "errors": "Error 7: no connection, so nothing was paid. Error 28: a timeout, and the payment is in the table. In the demo, the column `the client decides` is the same in each line, and four of six are charged.",
 "tcp": "0 bytes without a receipt, and 93 bytes that no program has read. Nothing is paid, until the program goes on. Then about 200 answers come later than half a second. Your numbers are a little different.",
 "count": "By the calculation, 190 have no answer and 90 of them are paid. The run is close to it. About 75 people paid two times after one new try. The single request at the end made two payments, and nobody tapped again.",
 "key": "One row each time. The first of the two requests at the same time works for one second, and the other one waits for it. Both get payment 8001. In the last line, nobody paid two times. Your key for `ride-512` is different.",
 "bank": "The late request of Frank takes nothing: his key is cancelled, and he still has 200 dollars. Then the payment with the card is open here and paid at the bank, and the job brings both together. Then the job cancels the key `91d0`. The late request comes some seconds later, and the bank finds `cancelled already`.",
 "back": "Two pairs: Tom with 45 seconds, and Frank with 20 seconds. The first run gives 40 dollars back, and the next run changes nothing.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", log("boxes.log"))[1:]
    for (k, t), out in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + out.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
REFS = {
 "pay": [D("Stripe API: idempotent requests", STRIPE)],
 "net": [D("Bailis and Kingsbury: The Network Is Reliable", BAILIS, "read")],
 "book": [D("Designing Data-Intensive Applications, 2nd edition, chapter 9", "https://dataintensive.net/", "read")],
 "tcp": [D("Linux kernel documentation: IP sysctl, tcp_retries2", KERNEL)],
 "copies": [D("nginx: proxy_next_upstream", NGINX)],
 "key": [D("PostgreSQL 18: INSERT, ON CONFLICT", PG + "sql-insert.html"), D("Stripe API: idempotent requests", STRIPE)],
 "job": [D("Stripe API: idempotent requests", STRIPE)],
 "pg": [D("PostgreSQL 18: WITH queries that change data", PG + "queries-with.html#QUERIES-WITH-MODIFYING")],
}
FIGS = {"frank": F.FRANK, "six": F.SIX, "three": F.THREE, "receipt": F.RECEIPT, "count": F.count(int(none), int(paid), int(two)), "key": F.KEY, "open": F.OPEN, "back": F.BACK}

L = {
 "id": "dist-01",
 "format": 2,
 "title": "Partial failure: networks that lose, delay and duplicate",
 "film": "dist-01",
 "terminal": {"dir": "labs"},
 "minutes": 75,
 "lead": "Frank pays his taxi, and the app says: no network. So he taps again, and pays two times. The first request had arrived, and only its answer got lost.",
 "goal": "By the end, you can name the six reasons for no answer, and say which errors are sure. You can say what a receipt of TCP means. And you can make a new try harmless, with one key for each payment.",
 "before": [
  {"id": "found-03", "idea": "A timeout is the limit for a wait. Many new tries at the same time can keep a server down."},
  {"id": "net-07", "idea": "A connection belongs to two addresses. With a new address, the old connection does not work any more."},
  {"id": "net-12", "idea": "Some requests are harmless a second time. To pay is not one of them."}
 ],
 "warmup": {
  "q": "A phone sends a payment and waits two seconds. No answer comes. Olivia makes all six possible cases one time. In how many of them is the money taken in the end?",
  "options": ["In none, because no answer means not paid", "In four of six", "In one, the case with the lost answer", "In all six, because the phone sent the request"],
  "answer": 1,
  "why": "Only a lost request and a server that loses its power before its work take no money. A late request and a server that stops for a time take it later. With a lost or a late answer, the money was taken before the phone gave up."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "Look for a request in your app that moves money, or that orders or sends something. Find the line that makes its key. If it has no key, or a new one for each try, you have the fault of this lesson.\n\nMake the key where the bill, the basket or the form comes on the screen. Save it there, and send it with each try. Then search for the place that turns a timeout into \"failed\".",
 "mistake": "The usual mistake is a key that is made inside the loop of the tries, or at each tap. The server sees two keys, so it sees two payments. The key belongs to the thing that somebody wants to do, and not to the try. So make it before the first try, and save it.",
 "compare": {
  "title": "What to do when no answer comes",
  "head": ["Way", "Can it pay two times?", "What is wrong or right"],
  "rows": [["Say \"failed\"", "yes", "the person pays again, and the first payment can be there"],
           ["Try again with no key", "yes", "each request is a new payment for the server"],
           ["Ask first: \"is it paid?\" Then pay again", "yes, but seldom", "the first request can arrive after the question"],
           ["Wait longer", "no", "the person still does not know, and a dead server never answers"],
           ["The same request with the same key", "no", "the server finds the key, and sends the old answer"]],
  "note": "The last way needs help from the server: it must save the key together with the payment."
 },
 "worked": {
  "title": "Compare four payments by hand",
  "steps": [
   {"say": "Left, what the app believes. Right, what the bank has done. The data is from the test `audit counts beliefs against charges` of the lab.", "lang": "text",
    "code": "app              bank\npay-1 approved   pay-1 A00001\npay-2 unknown    pay-2 A00002\npay-3 unknown    pay-4 A00003\npay-4 approved   pay-4 A00004\n                 pay-4 A00005"},
   {"say": "Count the payments of each key at the bank.", "lang": "text", "code": "pay-1  1\npay-2  1\npay-3  0\npay-4  3   two too many"},
   {"say": "Now look at the two unknown ones. `pay-2` was paid, so its answer got lost. `pay-3` is not there: its request got lost, or it is still on its way.", "lang": "text", "code": "unknown:            2\nunknown, and paid:  1"},
   {"say": "So only the two lists together show the truth. The app alone sees `unknown` two times.", "lang": "text", "code": "give back: 2 of pay-4\nask again: pay-2, pay-3"}
  ]
 },
 "lab": {
  "title": "A network that loses, delays and copies, and an app that copes",
  "minutes": 15,
  "needs": [],
  "files": [f"{LAB}/main/kotlin/sfz/dist/l01/Payments.kt", f"{LAB}/main/kotlin/sfz/dist/l01/Network.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.dist.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder, with no Docker. Before your work, all 13 fail.",
   "Read the names first. In the code, the app is a `PaymentClient`, and the server is a `PaymentServer` with the name `issuer`. \"Charge\" means to take the money, and two other files are ready.",
   "In `Payments.kt`, write `audit` (exercise 3): compare what the client believes with what the server did. Then the 2 tests of `AuditTest` pass.",
   "Write `PaymentServer.onRequest` (exercise 1): with `dedupe`, take the money one time for each key. No new test passes yet, because each test also needs a client.",
   "Write `PaymentClient.authorize` and `onReply` (exercise 2): a limit for each try, a new try with the same key, or `Outcome.Unknown`. Run the tests until all 13 pass."
  ],
  "hints": [
   "`audit`: `charges.groupingBy { it.key }.eachCount()` counts the charges of each key.",
   "In `onRequest`, add the key to `working` before you call `charge`. Move it to `codes` inside the callback of `charge`.",
   "Only the timer decides to try again. In the timer, `if (key in outcomes) return@after` handles an answer that came in time."
  ],
  "done_when": "All 13 tests in `sfz.dist.l01` pass."
 },
 "drill": {
  "title": "The server that takes the money one time",
  "minutes": 5,
  "prompt": "Close the lab. Write `PaymentServer.onRequest` with the check of the key. A known key gets its old answer. A key whose work still runs gets nothing, because its answer is on the way. A new key is charged one time.",
  "answer": {"lang": "kotlin", "title": "Payments.kt", "src": DRILL}
 },
 "recap": [
  "A request can be lost or late in three places: on the way there, in the server, on the way back. The sender sees the same nothing six times.",
  "No answer is a third result: unknown. In four of the six cases, the money was taken.",
  "A receipt of TCP comes from the kernel. It does not say that a program read the request, and no receipt does not say that it was lost.",
  "No limit tells late from dead. Each limit gives up on some good answers.",
  "One key for each payment, made before the first try and saved together with the money, makes a new try harmless.",
  "A payment with an unknown result stays open until the app or a job gets an answer with the same key."
 ],
 "quiz": [
  {"q": "An app opens a connection to the server and at once gets `connection refused`. This is its first try. Can it send the payment again, even with no key?",
   "options": ["Yes, because the request never left the app", "No, because the server can pay before it refuses", "No, because the request waits in a queue and arrives later", "Only after TCP stops its own tries, about 15 minutes later"],
   "answer": 0,
   "why": "No program listens on this port, so the connection did not open, and nothing was sent. After a timeout it is different: there the request was on its way.",
   "from": "net-12"},
  {"q": "An app sends 93 bytes and gets a receipt of TCP for all of them. Then the connection breaks, and no answer comes. What does the app know?",
   "options": ["The payment is done, and only the answer is lost", "The server refused the payment, so the connection broke", "The bytes are in the other computer, and nobody knows if a program read them", "Nothing, because any computer on the way can send this receipt"],
   "answer": 2,
   "why": "The receipt comes from the kernel of the other computer. In the box of part 4, 93 bytes waited there, and no program read them. The program can read and pay, or die first. So the result is unknown."},
  {"q": "After four tries, a payment still has no answer. What does the app show?",
   "options": ["Failed, so that the person can pay with another card", "Paid, because most payments work", "Refused, because the server did not answer", "We do not know it yet, and we come back to it with the same key"],
   "answer": 3,
   "why": "The money can be gone already, or go one second later. \"Failed\" and \"refused\" ask the person to pay again. So the payment stays open, and the app or a job asks again with the same key."},
  {"q": "The loop of the tries makes a new UUID as the key each time. The answer of the first try gets lost, and the next try arrives. What does the server do?",
   "options": ["It sends the old answer again", "It takes the money again", "It waits until the first one ends", "It refuses the next try as a copy"],
   "answer": 1,
   "why": "The server does not find the new key in its table, so this is a new payment. Make the key one time for each payment, before the first try."},
  {"q": "Half of the answers of a server come in 56 ms, and 99 of 100 come in under 2.3 s. A colleague wants a limit that never leaves a payment unknown. What do you say?",
   "options": ["Take 2.5 seconds, a bit more than 2.3", "No limit does this, so the app needs a plan for unknown", "Take 56 ms, because most answers are there by then", "Use the new tries of TCP, because they settle the payment"],
   "answer": 1,
   "why": "A queue or a stop can be longer than each limit. In the test, three seconds still gave up on good answers, because the server stopped for four. Choose a limit for the person, and plan for the payments behind it.",
   "from": "found-02"}
 ],
 "terms": [
  {"term": "Partial failure", "plain": "One part of a system breaks, the others go on, and they do not know what happened to it."},
  {"term": "Timeout", "plain": "The limit for a wait. When it ends, the result is unknown, and not failed."},
  {"term": "Unknown", "plain": "The third result of a request, beside yes and no. In the table of the lesson, such a payment has the state `open`."},
  {"term": "Receipt (ACK)", "plain": "The message of TCP that some bytes arrived in the kernel of the other computer."},
  {"term": "Idempotency key", "plain": "A random text for one payment. It goes with each try, and the server saves it with the payment."},
  {"term": "Idempotent", "plain": "Two times has the same effect as one time."},
  {"term": "Network partition", "plain": "Some computers cannot reach some others for a time. The cut can be in one direction only."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"We use TCP, and TCP is reliable. So a request cannot get lost or arrive two times. Why do we need a key?\" Explain in some sentences what TCP promises, and where this ends.",
  "answer": "TCP brings the bytes of one connection in order to the kernel of the other computer, or the connection breaks. It does not say if the program there read them, or if it paid. So after a broken connection, the app does not know the result. Then it tries again on a new connection, and for TCP this is a new request. If the first one was paid, the next one pays again. With one key for each payment, the server finds the first one and sends its answer."
 },
 "deeper": {
  "minutes": 8,
  "body": "How often do networks break? Bailis and Kingsbury collected public reports in \"The Network Is Reliable\" (2014). The title is a joke. One report counts about 5 broken devices and 41 broken links each day in the data centers of one large company.\n\nAlquraan and colleagues looked at 136 failures after cuts in the network, in 25 known systems (2018). In 90% of them, the client got no error and no warning. In 88%, it was enough to cut off one computer. So a small test finds most of them: cut off one computer, and save and read.\n\nA cut can also be only between some computers. In 2020, a switch at Cloudflare worked only in part. Two servers did not reach each other well, and both reached a third one. The dashboard and the API had trouble for more than six hours.\n\n`DelayDemo` in the lab loses nothing, and 2 of 100 packets wait up to three seconds. With a limit of two seconds, 13 of 1,000 payments have no answer, and all 13 are paid. Run it with `./gradlew -q :sim:demo -Pmain=sfz.dist.l01.demo.DelayDemoKt`."
 },
 "sources": [
  {"title": "Stripe API reference: idempotent requests", "url": STRIPE},
  {"title": "Linux kernel documentation: IP sysctl", "url": KERNEL},
  {"title": "Bailis and Kingsbury: The Network Is Reliable (2014)", "url": BAILIS},
  {"title": "Alquraan and colleagues: An Analysis of Network-Partitioning Failures in Cloud Systems (OSDI 2018)", "url": ALQ},
  {"title": "Cloudflare: A Byzantine failure in the real world (2020)", "url": CF}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/dist-01.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest.relative_to(ROOT))
