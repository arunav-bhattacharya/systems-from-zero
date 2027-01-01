"""Lesson found-01, the page of the film "The record and its copies" (brief/FILM.md). Run: python3 brief/gen/found01.py

The running example is the one of the film: one day of the shop of Adam with four payments (500, 20, 20 of Rosa, minus 40), in a file with one line for each payment.
The boxes use a folder of the reader and three demos of the lab (labs/sim/src/demo/kotlin/sfz/found/l01). The lab itself is older: views of a payments log in cents.
Each output is from a run on a Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027 (brief/runs/found-01), or from arithmetic, or from a source that the text names.
EXPECT comes from the log of the boxes (brief/runs/found-01/boxes.log).
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import found01_parts as T
import found01_figs as F
from found01_stage import STAGE

lab = "labs/sim/src"
RUNS = ROOT / "brief/runs/found-01"
for n in ("live", "demos"): assert (RUNS / f"{n}.log").read_text().rstrip().endswith(f"== end of {n}.sh"), n


def sh(src):
    return {"lang": "bash", "title": "terminal", "src": src.strip() + "\n"}


TRIES = {
 "day": {"title": "Your first demo: the day of Adam", "minutes": 5,
  "steps": ["Open a terminal. Type `cd` and a space, and do not press Enter yet. `cd` means: change the folder.",
            "Now pull the folder `labs` from the Finder into the terminal window. Its full name comes after `cd`. Press Enter.",
            "Keep this terminal open: all boxes of this lesson use it, from the top to the bottom.",
            "The box shows an arrow and the name of the folder before each command (`➜ labs`). This is the prompt: the terminal shows it, and you do not type it. Your prompt can look different.",
            "Copy the box, paste it, and press Enter. `ls gradlew` looks for the file `gradlew`. If it prints \"No such file\", you are not in the folder `labs`.",
            "`LABS=$PWD` keeps the name of this folder in a variable of the terminal, so that a later box can come back. `$PWD` is the folder in which you are now.",
            "`./gradlew` starts Gradle from this folder. `:sim:demo` means: start a demo of the part `sim`. `-P main=` names the program.",
            "`--console=plain` and `-q` (quiet) hide the messages of Gradle. The `\\` at the end of a line means: the command goes on in the next line.",
            "The first start can take some minutes, because Gradle gets its parts from the internet. To stop a command, press Ctrl and C.",
            "Read the last two lines. Which payment is missing on the page?"],
  "code": sh(r"""
ls gradlew
LABS=$PWD
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l01.demo.SalesDayDemoKt
""")},
 "file": {"title": "Write the day into a file", "minutes": 5,
  "steps": ["`mkdir -p` makes the folder `fernpay`, and gives no error if it is there. `~` is your own folder.",
            "Do you have a folder with this name? Then take another name in all boxes, because the last box deletes it.",
            "`echo` prints a text. `>` sends it into a file, and `>>` adds it at the end of a file. Be careful: `>` deletes what the file had before.",
            "`cat` prints a file. `grep` prints only the lines with a word. `-w` means: the full word, so 20 does not find 200.",
            "`sh -c '...'` starts a new small program with the commands between the quotes, and then it ends. The first one keeps a payment in a variable, and the next one looks for it.",
            "The last two lines do the same with a file. Guess what each one prints."],
  "code": sh(r"""
mkdir -p ~/fernpay
cd ~/fernpay
echo "pay-1 adam 500" > payments.txt
echo "pay-2 adam 20" >> payments.txt
echo "pay-3 rosa 20" >> payments.txt
echo "pay-4 adam -40" >> payments.txt
cat payments.txt
grep -w 20 payments.txt
grep -w pay-3 payments.txt
sh -c 'p="pay-1 adam 500"; echo "now: $p"'
sh -c 'echo "after the stop: $p"'
sh -c 'echo "pay-1 adam 500" > test.txt'
sh -c 'cat test.txt'
""")},
 "index": {"title": "Build an index, and then one for a million lines", "minutes": 6,
  "steps": ["`if ! cd ~/fernpay` asks: did the change of the folder fail? `then` says what to do if yes: print STOP, and nothing else. `else` begins all other lines, and `fi` ends them.",
            "`[ -z \"$LABS\" ]` asks if the name from box 1 is missing, and `||` means: or.",
            "`awk` is a small language for files with lines. It does the commands between `{ }` for each line, so it prints each key with its position.",
            "In `awk`, `$1` is the first word, `$0` is the full line, and `length` counts its characters. The `+ 1` is the end of the line.",
            "Before the first line, `position` is empty. `position + 0` makes a 0 of it, so that you see a number.",
            "`tail -c +44` prints the file from character 44 on, because `tail` counts from 1 and our position counts from 0. `|` gives this text to the next command. `head -n 1` keeps only the first line.",
            "Then `pay-5` comes, and the program stops before it changes the index. `echo` with no `>` only prints. Guess what the two `grep` find.",
            "Last, `cd \"$LABS\"` goes back to the labs, and `OneFileDemo` does the same with a million lines. It makes its own test file, and deletes it at the end. This needs about ten seconds.",
            "Your times are different. `look up 10,000` is the time for 10,000 payments with the index. Compare it with one `scan`.",
            "To run this box again, run the box of part 2 first. It makes the file new."],
  "code": sh(r"""
if [ -z "$LABS" ] || ! cd ~/fernpay
then echo "STOP: run the boxes of parts 1 and 2 first"
else
awk '{ print $1, position + 0
  position += length($0) + 1 }' \
  payments.txt > index.txt
cat index.txt
tail -c +44 payments.txt | head -n 1
echo "pay-5 adam 70" >> payments.txt
echo "pay-5 in the index:"
grep -w pay-5 index.txt
echo "pay-5 in the file:"
grep -w pay-5 payments.txt
cd "$LABS"
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l01.demo.OneFileDemoKt
fi
""")},
 "cache": {"title": "Keep the sum, and lose a message", "minutes": 5,
  "steps": ["The box makes three small commands of its own. A name with `() { ... }` is a function of the terminal. You call it with its name, and `$1`, `$2` and `$3` are the words after it.",
            "`total adam` reads all lines. In `awk`, `-v shop=` gives the name to the program, `$2 == shop` takes only the lines of this shop, and `END` comes after the last line.",
            "`==` is two equal signs, typed one after the other. `sum + 0` prints a 0 if the shop has no line.",
            "`pay` writes a line into the file. `message` adds an amount to the sum of Adam in `page.txt`. `$(cat page.txt)` is the text of this file, and `$(( ))` calculates.",
            "The new sum first goes into `new.txt`. Then `mv new.txt page.txt` gives this file the name `page.txt`. Be careful: the old `page.txt` is gone then.",
            "Be careful: `: > payments.txt` empties the file. The day begins again.",
            "The message of `pay-4` is missing in the box: it is lost. Rosa has a sum of her own, so her message is not here. Guess the last two numbers."],
  "code": sh(r"""
if ! cd ~/fernpay
then echo "STOP: run the box of part 2 first"
else
total() {
  awk -v shop="$1" '
    $2 == shop { sum += $3 }
    END { print sum + 0 }' payments.txt
}
pay() {
  echo "$1 $2 $3" >> payments.txt
}
message() {
  echo $(( $(cat page.txt) + $1 )) > new.txt
  mv new.txt page.txt
}
: > payments.txt
echo 0 > page.txt
pay pay-1 adam 500
message 500
cat page.txt
pay pay-2 adam 20
message 20
cat page.txt
pay pay-3 rosa 20
pay pay-4 adam -40
echo "page:"
cat page.txt
echo "all lines:"
total adam
fi
""")},
 "delete": {"title": "Delete each place, and try to get it back", "minutes": 5,
  "steps": ["Be careful: `rm` deletes a file at once, and no command brings it back. Here these are only the files of this lesson.",
            "New terminal? Run the boxes of parts 1, 2, 3 and 4 again first.",
            "`type message` asks if the terminal knows the function of box 4. If not, the box stops and deletes nothing.",
            "`positions` is the `awk` command of the index again, now as a function.",
            "First the index goes, and comes back. Then the sum of the page goes, and `total` calculates it again.",
            "Before the file goes, `cp` saves it as `backup.txt`. Then look at what is left: can you make the four lines again from it?",
            "The last `cp` brings the file back. In real life, you have only the backup."],
  "code": sh(r"""
if ! type message > /dev/null 2>&1 \
  || ! cd ~/fernpay
then echo "STOP: run the boxes of parts 1 to 4 first"
else
positions() {
  awk '{ print $1, position + 0
    position += length($0) + 1 }' \
    payments.txt
}
rm index.txt
positions > index.txt
cat index.txt
rm page.txt
total adam > page.txt
cat page.txt
cp payments.txt backup.txt
rm payments.txt
echo "what is left:"
cat page.txt index.txt
cp backup.txt payments.txt
echo "from the backup:"
cat payments.txt
fi
""")},
 "rebuild": {"title": "The pen, the rebuild, and a payment in the middle", "minutes": 4,
  "steps": ["`RebuildDemo` plays the four cases of this part with a file of its own. New terminal? Run the box of part 1 again first.",
            "Guess first: what does the page say in case 3, if it counts messages and lines?",
            "The demo prints the sum of the page beside the one of the file, the record. `msg` is short for message. In each line with `WRONG`, name the payment that is missing or counted two times."],
  "code": sh(r"""
if [ -z "$LABS" ]
then echo "STOP: run the box of part 1 first"
else
cd "$LABS"
./gradlew :sim:demo --console=plain -q \
  -P main=sfz.found.l01.demo.RebuildDemoKt
fi
""")},
 "order": {"title": "Two orders, and a small check", "minutes": 5,
  "steps": ["Be careful: the last command deletes the folder `fernpay` with all its files. `rm -r` takes a folder and everything in it. `cd` with no word goes to your own folder first.",
            "New terminal? Run the boxes of parts 1, 2, 3 and 4 again first.",
            "`check` is the small program of the night: it compares the page with all lines of the record. `if [ a = b ]` asks if two texts are equal. `then` prints the good answer, and `else` the bad one.",
            "The first case writes the page first: 480 + 70 = 550, and then the program stops. The record has no `pay-5`. Look at what the rebuild makes of it.",
            "The next case writes the record first, and then the program stops. Look at what the same rebuild makes now.",
            "To run a box again after this, begin with the box of part 2."],
  "code": sh(r"""
if ! type message > /dev/null 2>&1 \
  || ! cd ~/fernpay
then echo "STOP: run the boxes of parts 1 to 4 first"
else
check() {
  page=$(cat page.txt)
  record=$(total adam)
  if [ "$page" = "$record" ]
  then echo "page $page, record $record"
  else echo "page $page, record $record: WRONG"
  fi
}
total adam > page.txt
check
message 70
check
total adam > page.txt
check
pay pay-5 adam 70
check
total adam > page.txt
check
cd
rm -r ~/fernpay
fi
""")},
}
AFTER = {
 "day": "Each line shows the payment, and then the sum on the page of its shop. The message of `pay-4` got no answer, so the page has no -40. The report reads the line, so it says 480.",
 "file": "`after the stop:` prints no payment, because the variable is gone. The line in `test.txt` is still there. You can run this box again: it begins with a new file each time.",
 "index": "`pay-4` begins at position 43. The index does not know `pay-5`, and the file does. One scan took SCAN ms here, and 10,000 payments with the index took LOOK ms together. Your times change from run to run.",
 "cache": "The page still says 520, and all lines together say 480. No command gave an error.",
 "delete": "The index and the sum come back. From 480 and four positions, nobody can make the four lines again. Only the backup helps.",
 "rebuild": "Case 1: `pay-4`, and then `pay-5`, is missing. Case 3: `pay-5` counts two times. The demo has no random part, so your output is the same.",
 "order": "In the first case, the rebuild makes both equal, and the 70 dollars are gone: the customer paid, and nobody knows it. In the other one, the page was late, and the rebuild brings the 70 dollars.",
}
if (RUNS / "boxes.log").exists():      # the real output of each box, in the order of the page
    boxes = re.split(r"== box \d+\n", (RUNS / "boxes.log").read_text())[1:]
    AFTER["index"] = AFTER["index"].replace("SCAN", re.search(r"scan: +(\d+) ms", boxes[2])[1]).replace("LOOK", re.search(r"look up 10,000: (\d+) ms", boxes[2])[1])
    for (k, t), o in zip(TRIES.items(), boxes): t["expect"] = "```text\n" + o.replace("== end of the boxes", "").strip("\n") + "\n```\n\n" + AFTER[k]
else:
    for k, t in TRIES.items(): t["expect"] = AFTER[k]

D = lambda t, u, k="docs": {"title": t, "url": u, "kind": k}
GREP, GRADLE, PG, ES, DDIA = "https://www.gnu.org/software/grep/manual/grep.html", "https://docs.gradle.org/current/userguide/gradle_wrapper.html", "https://www.postgresql.org/docs/18/indexes-intro.html", "https://martinfowler.com/eaaDev/EventSourcing.html", "https://dataintensive.net/"
REFS = {
 "file": [D("grep: the manual", GREP)],
 "index": [D("PostgreSQL 18: what an index is", PG)],
 "record": [D("Designing Data-Intensive Applications (Martin Kleppmann)", DDIA, "read")],
 "log": [D("Event Sourcing (Martin Fowler): build the state again from all events", ES, "read")],
 "db": [D("PostgreSQL 18: the database keeps an index right by itself", PG)],
}
FIGS = {"ways": F.WAYS, "line": F.LINE, "index": F.INDEX, "lost": F.LOST, "record": F.RECORD, "middle": F.MIDDLE, "order": F.ORDER}

# ------------------------------------------------------------------ the record of the lesson
L = {
 "id": "found-01",
 "format": 2,
 "title": "What a data system is: the record and its copies",
 "film": "found-01",
 "terminal": {"dir": "labs"},
 "minutes": 60,
 "lead": "The page says that Adam sold for 520 dollars today. The report says 480. Yesterday, a developer typed the right sum over the wrong one, and today the page is wrong again.",
 "goal": "By the end, you can name the one place that holds the record of a fact, and build each copy again from it. You can say what an index and a cache bring, and what they cost. And you can say why a repair by hand fails.",
 "warmup": {
  "q": "A program keeps each payment as one line of a file. Beside it, it keeps a list: each payment, and the position in the file where its line begins. One night, this list is deleted. What did the program lose?",
  "options": ["The payments since the list was last saved",
              "Nothing that it cannot calculate again from the file",
              "The names of the payments, because only the list had them",
              "All payments, because nobody can find them now"],
  "answer": 1,
  "why": "Each entry of the list comes from a line of the file. So the program reads the file one time and builds the list again. For a million payments, this took about a tenth of a second. The list is a copy, and the file is the record."
 },
 "sections": T.sections(FIGS, TRIES, REFS),
 "analogy": T.ANALOGY,
 "in_your_world": "You have copies in each app: a search, a list of best sellers, a total on a start page, a report by email. Most of them were made because a question was too slow. Often nobody wrote down where their record is.\n\nTake one sum on a page of your own app. Write two sentences: \"Its record is ...\" and \"I build it again with ...\". Then do the rebuild one time with test data. If you cannot write the last sentence, this is your next job.",
 "mistake": "The usual mistake is to type the right number over a wrong copy. The page looks right, and the next lost message makes it wrong again. It can get worse: somebody believes the page and changes the record until both are equal. Then a refund disappears. So look at the record first, find out why the copy is behind, and build the copy again.",
 "compare": {
  "title": "A page that adds messages, and a page that reads lines",
  "a": {"label": "Adds messages: wrong after one lost message", "lang": "kotlin", "title": "Adds.kt",
        "src": "fun onMessage(amount: Int) {\n    sum += amount\n    save(sum)\n}"},
  "b": {"label": "Reads lines: late after one lost message", "lang": "kotlin", "title": "Reads.kt",
        "src": "fun onMessageOrEachMinute() {\n    for (line in linesAfter(upTo)) {\n        sum += amountOf(line)\n        upTo++\n    }\n    save(sum, upTo)  // together\n}"},
  "note": "A sketch of the two ways, not a file of the lab. The left one believes that each message arrives exactly one time. The right one uses a message only as a sign to look, and it knows how far it is."
 },
 "worked": {
  "title": "Build the daily sums of the lab again, by hand",
  "steps": [
   {"say": "The lab has another small day, with the three kinds of lines of part 7. These are seven lines in their order. Each line has its number, the key, the shop, the day of the month, the kind and the cents.", "lang": "text",
    "code": "0 pay-1 cafe  2 AUTHORIZED 4000\n1 pay-2 books 2 AUTHORIZED 1250\n2 pay-1 cafe  2 CAPTURED   4000\n3 pay-2 books 2 CAPTURED   1250\n4 pay-3 cafe  2 AUTHORIZED  900\n5 pay-3 cafe  2 CAPTURED    900\n6 pay-1 cafe  3 REFUNDED   4000"},
   {"say": "Ask what the copy must answer, because this gives its key. The lab calls a copy a view. Daily totals answer \"how much did shop m take on day d?\", so the key is the pair (shop, day).", "lang": "text",
    "code": "key:   (shop, day)\nvalue: cents"},
   {"say": "Write what each kind of line does. `AUTHORIZED` moves no money. `CAPTURED` adds on its own day. `REFUNDED` subtracts on the day of the refund.", "lang": "text",
    "code": "AUTHORIZED: nothing\nCAPTURED:   + on its day\nREFUNDED:   - on the refund day"},
   {"say": "Empty the view, and then go through the lines from number 0 to the end. If you do not empty it first, each payment counts two times.", "lang": "text",
    "code": "(cafe, 2)  = 4000 + 900 = 4900\n(books, 2) = 1250\n(cafe, 3)  = -4000"}
  ]
 },
 "lab": {
  "title": "Rebuild each view from the log",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l01/Views.kt", f"{lab}/main/kotlin/sfz/found/l01/Log.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l01.*'",
  "steps": [
   "Go into the folder `labs` and run the tests. Before your work, all 10 fail with `NotImplementedError`.",
   "Read `Log.kt`, which is finished. In its comments, a record is one line. `PaymentLog` is the record: `append` adds a line, and `replay` reads all lines again.",
   "`PaymentService` writes the record first, and the copies after it. In the lab, a copy has the name `View`.",
   "In `Views.kt`, write `PaymentIndex`, `DailyTotals` and `BalanceCache`. The text above each one says what it must do. This cache does not add: a new line makes it forget the sum of its shop, and the next question calculates it again.",
   "Write `rebuild`, and run the tests until all 10 pass. `RebuildPropertyTest` tries 40 random days."
  ],
  "hints": [
   "`byId[e.paymentId]?.let { byId[e.paymentId] = it.copy(status = e.kind) }` changes an entry that exists, and ignores an id that the index never saw.",
   "`cached.getOrPut(merchant) { loads++; loader(merchant) }` runs the block only if the sum is not kept yet.",
   "If `rebuilding twice does not count anything twice` fails, `rebuild` does not clear the views before the replay."
  ],
  "done_when": "All 10 tests in `DerivedViewsTest` and `RebuildPropertyTest` pass."
 },
 "drill": {
  "title": "Write rebuild from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `rebuild(log, views)` for a log that gives its lines in order, and views with `apply` and `clear`. Then write the two promises that the log must keep, so that a rebuilt view is equal to the live one.",
  "answer": {"lang": "kotlin", "src": "fun rebuild(\n    log: PaymentLog,\n    vararg views: View\n) {\n    // begin with empty copies,\n    // so that you can run it again\n    for (v in views) v.clear()\n    // all lines, in their order\n    log.replay { _, e ->\n        for (v in views) v.apply(e)\n    }\n}\n\n// 1. The log is complete: each fact\n//    of a view is in it. So write\n//    the log first.\n// 2. Its order never changes: with\n//    the refund before its capture,\n//    the payment stays CAPTURED.\n"}
 },

 "recap": [
  "A payment is one line at the end of a file. Its key belongs to this payment only, and the file keeps the line after a stop.",
  "An index is a list of keys and positions: one jump in place of a scan. A cache is a kept answer. Both must change with each new line.",
  "Ask of each place: if I delete it, can I get it back? If no, it is the record. If yes, it is a copy, and the record wins against it.",
  "Do not type over a wrong copy. Build it again from the first line, beside the old one, and count only lines.",
  "Write the record first. Then a stop or a lost message makes a copy late, and a check finds what is still wrong."
 ],
 "quiz": [
  {"q": "A shop app keeps all blocked cards in a file. For speed, each program also keeps the same cards in memory. A program stops and starts again, and its memory is empty. What must happen?",
   "options": ["Ask the bank for all blocked cards of this year",
               "Read the blocked cards from the file again, before the first payment",
               "Nothing, because the memory fills itself as cards come",
               "Write an empty file, so that both are equal again"],
   "answer": 1,
   "why": "The file is the record, and the memory has only a copy. An empty copy does not fill itself: the program asks if a card is blocked, the answer is no, and each blocked card passes."},
  {"q": "The page of a shop says 520 dollars, and the record gives 480. A colleague wants to type 480 into the page. What do you do?",
   "options": ["Type 480, because the record wins",
               "Change the record to 520, so that the two agree",
               "Build the page again from the record, and find out why it is behind",
               "Wait until tomorrow, because then a new day begins"],
   "answer": 2,
   "why": "480 is right, but typing repairs one shop for one moment. The cause makes the next sum wrong too. A rebuild repairs all shops, and a page that reads lines repairs itself."},
  {"q": "One scan takes 40 ms, and 50 questions come in each second. One program answers them, one after the other. What happens?",
   "options": ["It is fine: 50 x 40 ms are 200 ms",
               "It is just enough: 50 x 40 ms are one second",
               "It falls behind: 50 x 40 ms are two seconds of work in each second",
               "It falls behind only when the file gets longer"],
   "answer": 2,
   "why": "50 x 40 = 2,000 ms, this is two seconds. After one minute, the program got two minutes of work, and it is one minute behind. An index makes one question about 0.001 ms long."},
  {"q": "A program adds 70 dollars to the page and then stops, before it writes the line into the record. What does a rebuild do?",
   "options": ["It writes the missing line into the record",
               "It takes the 70 dollars off the page, and the payment is lost",
               "It keeps the 70 dollars, because the page is newer",
               "It counts the 70 dollars two times"],
   "answer": 1,
   "why": "A rebuild reads only the record, and the record has no such line. So write the record first. Then the page is late, and the next look brings the 70 dollars."},
  {"q": "During a rebuild, a new payment comes. The new sum must count it exactly one time. What helps?",
   "options": ["Add the amount of each message to the new sum, and read all lines",
               "Count only lines, and note the last line that is in the sum",
               "Stop all shops until the rebuild is ready",
               "Start the rebuild again each time that a payment comes"],
   "answer": 1,
   "why": "With messages and lines, the payment counts two times: 620 in place of 550 in the demo. With only lines and a note of the last one, the rebuild reads on until no new line is there. To stop all shops also works, but nobody can sell in this time."}
 ],
 "terms": [
  {"term": "Record (system of record)", "plain": "The place where a fact is written first, also called the source of truth. It wins against each copy. In other texts, a record can also be one line."},
  {"term": "Data system", "plain": "All places that keep data, and the programs between them: the record, its copies, and what writes and checks them."},
  {"term": "Derived data", "plain": "Everything that a program calculates from the record, such as an index or a kept sum. You can delete it and build it again."},
  {"term": "Key", "plain": "A name that belongs to only one thing, for example `pay-4` for one payment."},
  {"term": "Durable", "plain": "Still there after a stop, because it is on the disk and not only in memory."},
  {"term": "Scan and index", "plain": "A scan reads line after line from the top. An index is a list of keys, each one with the position of its line, so that a program can jump there."},
  {"term": "Cache", "plain": "An answer that a program keeps, so that nobody must calculate it again. A new line can make it wrong."},
  {"term": "Rebuild", "plain": "To make a copy new from the first line of the record. To read the old lines again in their order is also called a replay."}
 ],
 "explain_back": {
  "prompt": "A new colleague sees the same payments in four places: a file, an index, a page and a report. The colleague asks which one is right, and why you need the others. Explain it.",
  "answer": "The file is the record: each payment is written there first, and nobody can calculate it from the other three. So it wins if two places do not agree. The others are copies, and each one answers one question quickly: the index finds one payment, the page shows the sum until now, the report shows the full day. A copy can be late, because a stop or a lost message comes between the record and the copy. So we write the record first, the page reads each line after its last one, and a check compares them each night. A wrong copy is thrown away and built again."
 },
 "deeper": {
  "minutes": 6,
  "body": "Martin Fowler describes the same idea under the name event sourcing. A system keeps each change as an event, in its order. Then it can throw the state away and build it again from the events. He also describes the price: if the events are sent to other systems, a replay must not send them again.\n\nThink of the payment program. If a replay sends each refund to the bank again, customers get their money two times. So a rebuild may only calculate, and it must not act. Look for such a place in your own rebuild."
 },
 "sources": [
  {"title": "Martin Fowler: Event Sourcing", "url": ES},
  {"title": "PostgreSQL 18: indexes, introduction", "url": PG},
  {"title": "Martin Kleppmann: Designing Data-Intensive Applications", "url": DDIA},
  {"title": "Gradle: the wrapper (gradlew)", "url": GRADLE}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/found-01.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
