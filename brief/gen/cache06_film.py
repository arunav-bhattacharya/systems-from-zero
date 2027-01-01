#!/usr/bin/env python3
"""The script of the film of cache-06, "One copy ends, and 5,000 phones ask". Run: python3 brief/gen/cache06_film.py
It writes videos/films/cache-06/story.json and commands.txt. Each output that the film shows is in brief/runs/cache-06: demos.log (the demos of labs/redis), measure.log (second by second), lock.log (redis-cli) and heavy.log (PostgreSQL)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("One copy ends, and 5,000 phones ask",
     "David on the steps of his university, the phone in his hand. The clock on the building shows eight. The screen of the phone: “Concert 7, City Hall”, and a wheel that turns; a small counter goes from 0 to 10 seconds. Then the page opens: “Sold out”. Behind the scene: a large hall from above. One single line of people with empty cups goes through the full hall in many bends, like a snake between ropes, all the way to one small coffee machine, in red. Expected: “One question”. Wrong: “5,000 questions”. At the title, the ropes are gone: one large full pot stands in the middle, in green, and the cups stand around it in a closed ring.",
     "David wants two tickets for a concert. The sale starts at eight o’clock, so he taps at eight.",
     "Five thousand other people do the same. The page turns for ten seconds.",
     "Then it opens, and all tickets are gone.",
     "The shop keeps a copy of this page in a cache: a quick place in front of a slow one.",
     "At eight, this copy was too old, and the cache deleted it. We say: the copy ended.",
     "So all phones asked the slow database for the same page.",
     "The topic is a cache stampede: many requests load the same thing at the same moment.",
     "In this video, you build a cache, you break it, and one request loads for all.",
     open={"problem": "At eight o’clock, the page of a concert turns for ten seconds. Before, it was always there at once.",
           "topic": "A cache stampede", "promise": "You put a cache in front of a slow database, you break it with a hundred equal requests, and you let one request load for all."})
step("Between the phone and the database",
     "Victor, a round portrait with his name. Then the way of a request from the left to the right, each part at its word: a phone, four servers (server 1 to server 4), the database (sign of a database, 200 ms), and above the way Redis (its logo, 1 ms). A small card “Concert 7, City Hall, 45 euros” lies in the database, and a copy of it flies into Redis. Then a second card “free tickets: 212” stays at the database, and a red cross stands on its way to Redis. Last, two bars for one question: the whole page, 200 ms, and the free tickets, less than 1 ms.",
     "Victor is a developer at Ticketbox, the shop for the tickets.",
     "A phone asks one of four servers. A server is a computer that runs the program of the shop.",
     "The page of a concert has the name, the hall and the price. The database keeps these facts.",
     "It needs two hundred milliseconds to put the page together.",
     "So the servers keep a copy in Redis, a program with its data in memory. It needs one millisecond.",
     "One number never comes from the copy: how many tickets are free.",
     "An old copy promises seats that are gone. So at each tap on Buy, a server asks the database.",
     "That question is small and quick. To put the whole page together is the slow work.")
step("A full pot of coffee",
     "A kitchen in an office: one coffee machine, and beside it a full glass pot. A person takes a cup: “5 seconds”. Below, a small clock for a new pot: “5 minutes”. Then the clock on the wall goes one hour on, and the old coffee goes into the sink.",
     "Think of an office with one coffee machine. A full pot stands beside it, and it is for all.",
     "You want coffee? You fill your cup from the pot, and this takes five seconds.",
     "To make a new pot takes five minutes. So the full pot saves time for all people in the office.",
     "But after one hour, the coffee tastes old, and somebody pours it away.")
step("Ten people and an empty pot",
     "The same kitchen. The pot is empty. Ten people come in at the same moment, each with a cup. Each one gets the same thought bubble: a full pot. They stand in a line at the one machine. Ten pots come on the table, one after the other, and a clock counts 5, 10, 15 ... 50 minutes. The tenth person gets a red clock: 50 minutes.",
     "Now the pot is empty, and ten people come at the same moment.",
     "Each one sees the empty pot, and each one decides to make a new pot.",
     "But the office has only one machine. So they stand in a line, and they make ten pots.",
     "The first person drinks after five minutes, and the second one after ten.",
     "The last person waits ten times five minutes: fifty minutes.",
     "Nobody made a mistake. Each one did what was right, but they did not know about each other.")
step("A note at the machine",
     "The same kitchen, the same ten people. The first one puts a yellow note on the machine: “I make it”. The nine others read it and sit down. The clock: 5 minutes. One pot, ten full cups, green. Then the first person puts on a coat, takes a bag, and goes home through the door; the note stays, and the others look at it. At the end, the note gets a second line: “until 8:10”.",
     "A small note helps. The first person writes: I make it. And the note goes on the machine.",
     "The others read it. They do not start a second pot, and they wait.",
     "After five minutes, one new pot is ready, and all ten people drink.",
     "But what if the first person goes home in the middle? Then the others wait for ever.",
     "So the note gets a time: it counts for ten minutes. After that, the next person may write one.")
step("What the database saw",
     "Victor, the round portrait, at his screen: a dashboard with the title “Questions to the database: page of concert 7”. Eleven bars, one for each second from 8:00:00 on, with these heights: 400, 500, 500, 500, 400, 500, 500, 500, 500, 402, 298. Before eight the row is flat at 0. Then the pool: four servers with 25 small cables each to the database, together 100. Last, a calculation, one line at a time: 5,000 / 100 = 50 rounds. 50 x 200 ms = 10 seconds.",
     "Victor looks at the evening. From seven to eight, the database got one question for this page.",
     "At eight, the same question came five thousand times.",
     "The database answered about five hundred in each second. Why not more?",
     "Each server holds twenty-five open connections to the database. The requests borrow them in turn.",
     "Four servers have one hundred. So one hundred questions run at one time.",
     "All others stand in a line.",
     "Five thousand questions are fifty rounds of one hundred.",
     "Each round takes two hundred milliseconds, so this is ten seconds. But why did all of them ask?")
step("Ask, load, put",
     "An editor with a few lines of Java: String page = redis.get(\"concert:7\"); if (page == null) { page = askDatabase(\"concert:7\"); redis.set(\"concert:7\", page, ...); } return page; Each line lights up in blue at its sentence. Beside it, small: Redis as a shelf with a name on each place; “concert:7” is empty, then it has a page.",
     "How does a page come into Redis? Redis never asks the database. The program of Victor does it.",
     "First, it asks Redis for the key concert seven. A key is the name of a stored value.",
     "Is the page there? Then the phone gets it, and the work is done. This is a hit.",
     "Is nothing there? This is a miss. So the program loads the page from the database.",
     "Then it puts a copy into Redis, for the next phone.",
     "Ask, load, put: this is called cache-aside. The cache stands at the side, and your program works.")
step("Slow one time, then quick",
     "The terminal. Victor types ./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.PageDemo. The real output: read 1: 208.5 ms, questions to the database: 1. read 2: 1.2 ms ... 1. read 3: 0.4 ms ... 1. read 4: 0.3 ms ... 1. Two bars on one true scale: 209 ms, and a bar that you nearly do not see.",
     "Victor tests it with four reads, one after the other.",
     "The first read finds nothing in Redis. It takes a bit more than two hundred milliseconds.",
     "The second one finds the copy. It takes about one millisecond.",
     "After four reads, the database has only one question.")
step("Each copy has an end",
     "The terminal with Redis: SET concert:7 \"Concert 7, City Hall, 45 euros\" EX 3600, answer OK. TTL concert:7, answer (integer) 3600. Then a time line from 7:00 to 8:00: at 7:00 a mail flies to many phones and the page comes into Redis; an hourglass runs; at 8:00 the page gets grey and goes. GET concert:7, answer (nil).",
     "A copy does not know when the price in the database changes. So it must not live for ever.",
     "Victor gives it an end with the letters EX and a number: three thousand six hundred seconds.",
     "This is one hour. After that, Redis says nil. This word means: nothing.",
     "The command TTL shows how many seconds are left. The letters mean: time to live.",
     "At seven, the shop sent a mail about the concert, and the first reader put the page into Redis.",
     "So the copy ended one hour later, at eight. This is when the sale starts.")
step("One phone, and then a hundred",
     "First one phone: a request to Redis (nil), to the database, and back into Redis. Count: 1, green. Then the terminal: SaleDemo with -Pargs=\"plain 100 1\", and the sentence “guess”. The real line: plain, 100 phones, 1 servers: 100 questions, slowest answer 836 ms. Beside it 100 small phones and 100 arrows to the database, in four groups of 25: 200, 400, 600, 800 ms.",
     "What happens when one phone asks after the end? A miss, one question, and the copy is there again.",
     "Now Victor sends one hundred phones at the same moment, all to one server.",
     "Guess: how many questions reach the database?",
     "One hundred. And the slowest phone waits for more than eight hundred milliseconds.",
     "This server has twenty-five connections. So one hundred questions are four rounds.",
     "Each request did the right thing. But nobody knew about the others, like at the empty pot.")
step("Why the first copy does not help",
     "A time line from 0 to 10 seconds. At 0: 5,000 small dots look into Redis, all get “nil”. They go into a long line in front of the database. At 0.2 s: the first 100 come out, and a green page lies in Redis. The line stands with its back to Redis and does not turn around. A new phone comes at 0.3 s from the other side, looks into Redis, and gets the page at once, green. The line gets shorter until 10 s.",
     "After two hundred milliseconds, the first copy is in Redis. Why does it not help the others?",
     "Look at the order. In the first moment, all five thousand ask Redis, and all of them find nothing.",
     "Then they stand in the line for a connection. And in this line, nobody asks Redis again.",
     "So each one loads the page, also nine seconds after the first copy came.",
     "This is a cache stampede. It ends when the last one in the line has its page.",
     "A new phone asks Redis first. After three hundred milliseconds, it gets the page at once.")
step("The first one loads, the others wait",
     "One server as a large card. Inside it a small list with the title “I load now”. Request 1 finds the list empty, writes “concert:7” on it, and goes to the database. Requests 2 to 100 find “concert:7” on the list, and sit down in front of it. The page comes back: 100 copies go out, and “concert:7” goes off the list. Then the terminal line: server, 100 phones, 1 servers: 1 questions, slowest answer 237 ms.",
     "Victor begins inside one server. It gets a list in its memory: which pages do I load now?",
     "The first request does not find concert seven in the list. So it writes it there, and loads.",
     "The second request finds it there. It does not ask the database, and waits for the first one.",
     "Two requests can look at the same moment. So to look and to write must be one step.",
     "When the page is there, all of them get it, and concert seven goes off the list.",
     "One hundred phones, and one question. This is called single-flight.")
step("Four servers, four questions",
     "Four server cards side by side, each with its own small list. In each list stands “concert:7”, and one arrow goes to the database. Count: 4. Then two bars for 5,000 phones: “no list: 5,000 questions, 10 s” and “a list in each server: 4 questions, 0.3 s”. A small card with a green tick: Caffeine, cache.get(key, load).",
     "But the shop has four servers, and no server can see the list of another one.",
     "So each server loads the page one time: four questions, and not one.",
     "With five thousand phones, the slowest one now waits about three hundred milliseconds.",
     "Is this good enough? Often yes: four questions are no work for a database.",
     "And often you need not write it. In Java, the library Caffeine lets one load and the others wait.",
     "But when one page needs a minute of work, or you have a hundred servers, you want exactly one.")
step("A note that all servers can read",
     "Four servers, and Redis in the middle. The terminal: SET lock:concert:7 server-3 NX PX 5000, answer OK. Then SET lock:concert:7 server-1 NX PX 5000, answer (nil). In Redis, the note: “lock:concert:7 = server-3”, with an hourglass of 5 seconds. Three small cards come, each at its word: server-3 = the owner. NX = only if the key is not there. PX 5000 = it ends after 5,000 milliseconds.",
     "So the note must hang in a place that all servers can see. They all use Redis already.",
     "Server three sends this command. It stores a key with the name lock concert seven.",
     "The value is the name of the owner. NX means: only if this key is not there. Redis says OK.",
     "A moment later, server one sends the same command with its own name. Redis says nil, so: no.",
     "Redis runs one command after the other. So two servers can never both get OK.",
     "The last part is the time on the note. The key ends by itself after five seconds.",
     "Such a note is a lock: one has it and works, and the others wait.")
step("One question for the whole shop",
     "The same four servers. Server 3 has the lock, in blue. Its four small steps come one after the other: look again, load, put, delete the lock. Servers 1, 2 and 4 look into Redis every 50 ms: nil, nil, nil, page. Inside each server, the list of step 12 holds the other phones. Last, the terminal line: lock, 5000 phones, 4 servers: 1 questions, slowest answer 302 ms.",
     "Server three has the lock. First, it looks into Redis one more time. Why?",
     "Maybe another server was ready a moment ago, and its lock is already gone. Then the page is there.",
     "If not, server three loads the page, puts it into Redis, and deletes the lock.",
     "The others look into Redis every fifty milliseconds: is the page there, or is the lock free?",
     "In each server, the list still works. So only four requests ask for the lock.")
step("The server with the lock stops",
     "Server 3 has the lock and goes dark in the middle of its load, with a red cross. The note stays in Redis, the hourglass runs: 5, 4, 3, 2, 1. Server 1 knocks every 50 ms. The note goes, and server 1 gets a new one: OK, green. Below, a ruler with two marks: a normal load, 0.2 s, and the end of the lock, 5 s.",
     "What if server three crashes while it loads? Then nobody deletes its lock.",
     "Without an end, this note stays, and no server can load the page again.",
     "With the end, it goes after five seconds, and the next server gets the lock.",
     "How long must a lock live? Much longer than a normal load, so that the server can finish.",
     "But not too long, because after a crash, all phones wait for this end.",
     "Here, a load takes a fifth of a second, so five seconds are long enough.")
step("The server with the lock is too slow",
     "A time line from 0 to 7 seconds with two rows. Row server 3: loads from 0 to 6, red at the end: an error, no page. Row server 1: gets the lock at 5 and loads. At 6, server 3 reaches for the note in Redis, but the name on it is now server-1. The terminal: DELEX lock:concert:7 IFEQ server-3, answer (integer) 0. The note stays. Last, a card: “saves work”, green, and “guards money”, with a red cross.",
     "And if server three does not crash, but needs six seconds?",
     "After five seconds, the lock ends, and server one gets it. Now two servers load the same page.",
     "This is double work, but the page is still correct.",
     "At six seconds, server three gets an error, and it deletes the lock. But whose lock is it now?",
     "It belongs to server one. When server three deletes it, a third server starts to load.",
     "So delete a lock only if your own name is in it.",
     "One command in Redis compares and deletes in one step. It answers zero: this is not your lock.",
     "This lock only saves work. It is not safe enough to guard money, because two can have it.")
step("Load new before the end",
     "The time line of step 9 again, now only the last ten seconds before 8:00. At 7:59:52 a phone comes: the page is there, 8 seconds left. One request takes the lock and loads beside it; the old page still goes to all phones, green. The new page comes into Redis, and the hourglass is full again. The terminal line: early, 5000 phones, 4 servers: 1 questions, slowest answer 300 ms. Beside the time, small: “the line at Redis”.",
     "Now the database gets only one question. But at eight, all phones still wait for the answer.",
     "Can a new copy come before the old one ends? Victor adds one rule.",
     "Are fewer than ten seconds left? Then one request takes the lock, and loads the page again.",
     "It does this beside its work. All five thousand phones get the copy that is still there.",
     "None waited for the database. Their time is only the line at Redis.",
     "And when nobody asks in these ten seconds? Then the lock helps as before.")
step("Ten thousand ends in one minute",
     "A calendar page of one hour with 60 small boxes. At the start, 10,000 pages fall into Redis in one minute. One hour later, one single red column: minute 60, 10,000. Calculation: 10,000 / 60 = 167 each second. Then the command part EX 3600 changes: a random number from 3,240 to 3,960. The red column falls apart into twelve green ones of about 830, minute 54 to 65.",
     "The next trap: one evening, Redis starts again, and it is empty.",
     "In one minute, the servers load ten thousand pages, and each one ends after one hour.",
     "So one hour later, all of them end in the same minute.",
     "The lock does not help here. These are different pages, and each one needs its own question.",
     "Ten thousand in a minute are about one hundred seventy questions in each second.",
     "This is a third of all that the database can do, and its normal work comes on top.",
     "So Victor adds a random part to each end: between fifty-four and sixty-six minutes.",
     "The ends now lie in twelve minutes: about eight hundred thirty in each, or fourteen in a second.",
     "Such a random part is called jitter.")
step("Keep the word “nothing” too",
     "An old mail with a link to concert 999. Three phones tap on it, one after the other. Each time: Redis nil, database “no row”, and the place in Redis stays empty, red. Then the terminal: SET concert:999 \"<no such concert>\" EX 60, OK. The next phone gets this answer from Redis, green. A small clock: 60 seconds.",
     "One more trap: an old mail has a link to concert nine nine nine, and it does not exist.",
     "Redis has nothing. The database has nothing. So the program puts nothing into Redis.",
     "So each tap on this link is a question to the database.",
     "So Victor stores a small sign for this key: no such concert.",
     "It lives for only sixty seconds, because somebody can add this concert, and then it must be seen.",
     "You know this from names on the internet: a no is stored too, for a short time.")
step("The price changes",
     "The database and Redis side by side, both with “45 euros”. Victor changes the price: the database has 48, Redis still 45, red. Then DEL concert:7: the place in Redis is empty. The next phone loads, and both have 48, green. Then a small replay: two changes, 48 and 50. Their two copies arrive in Redis in the wrong order, 50 and then 48: red.",
     "Until now, all phones only read. What if the price goes from forty-five to forty-eight euros?",
     "The program writes the new price into the database. Then it deletes the copy in Redis.",
     "The next phone finds nothing, loads the page, and sees the new price.",
     "Why not write the new price into Redis too? Two changes can arrive there in the wrong order.",
     "Then the old price stays there for up to an hour.",
     "To delete is safer: after two deletes, the place is empty. A small gap stays, for another lesson.")
step("Who loads, and who writes?",
     "A table with two rows, “read” and “write”, and five cards that come one after the other. Read: your program loads (this film, green frame). Read: the cache loads. Write: your program writes the database, and deletes the copy (green frame). Write: the cache writes both, then says OK. Write: the cache says OK, and writes the database later; here a red lightning between the cache and the database: “lost”.",
     "“Use a cache” can mean five different things. Two questions help: who loads, and who writes?",
     "To read, you have two ways. Your program loads the copy, as in the shop of Victor.",
     "Or the cache loads it itself. This is read-through.",
     "To write, you have three. Your program writes the database, and deletes the copy.",
     "Or the cache writes the database first, and then says OK. This is write-through.",
     "Or the cache says OK at once, and writes the database later. This is write-behind.",
     "This is quick. But if the cache crashes before it writes, the change is lost. Not for money!")
step("Eight o’clock again",
     "Three rows, one for each way, with two columns: questions to the database, and the slowest phone. Nothing: 5,000 and 10 s, red. A list in each server: 4 and 0.3 s. The list and a lock: 1 and 0.3 s, green. Above them 5,000 small dots as a block, which get the page: in the first row slowly, in the last row at once. Below: “before the end: 1, and nobody waits for the database”.",
     "Victor plays eight o’clock again, with five thousand phones.",
     "With nothing, the database gets five thousand questions, and the last phone waits ten seconds.",
     "With a list in each server, it gets four. With the lock too, it gets one.",
     "Both times, all phones have the page after about a third of a second.")
step("Ask, load, lock, spread",
     "One map with all parts: the phones, the four servers with their lists, Redis with the page, the lock and the sign “no such concert”, and the database. The way of one request lights up at each word. An hourglass with a small dice hangs on the page.",
     "Here are all parts in one picture. A server asks Redis, and if the page is there, all is done.",
     "Is nothing there? One request of each server goes on, and one server gets the lock.",
     "It asks the database, and puts the page into Redis, with a random end.",
     "All others wait, and then they read the same page.")
step("When you need nothing of this",
     "Two cards. A page that is asked for one time in a minute: one phone, one question, a grey lock with no work. A calendar with a mark at 7:55: “load now, end at nine”.",
     "Does one phone ask for a page in a minute? Then you need no lock, because nobody else waits.",
     "And do you know the busy moment? Then you have an even simpler way.",
     "Load the page at five minutes to eight, and set its end to nine. Then nothing ends at eight.",
     "So begin with ask, load and put. Add a lock only where many ask for the same page.")
step("Dos and don’ts",
     "Two cards: Do and Do not, with three rows each.",
     "Do give each copy an end, because a copy does not know that the truth has changed.",
     "Do add a random part to the end, because copies that start together also end together.",
     "Do let one request load for all, because all others only repeat the same work.",
     "Do not use a lock without an end, because a crashed server never deletes it.",
     "Do not delete a lock without a look at the name, because it can belong to another server.",
     "Do not take the number of free tickets from a cache, because an old number promises too much.")
step("Eight o’clock, and the page is there",
     "David on the steps again. The clock shows eight. He taps, and the page is there: “Concert 7, City Hall, 45 euros”. The full pot of step 1 stands in the middle, in green, and the cups stand around it. A small sign: “1 question”. He taps on Buy; the server asks the database, and the phone shows two tickets. Your turn: a clock with a full hour, and the line of Java: cache.get(key, load).",
     "The next sale starts. David taps at eight, and the page is there in less than half a second.",
     "All other phones have it too, and the database got one question for this page.",
     "He taps on Buy. Now the server asks the database, and not the copy: two seats are free.",
     "Now it is your turn. Which copy in your app do all people ask for?",
     "Look at its end. Can it fall on a busy moment, such as a full hour?",
     "Then let one request load it for all. In Java, the library Caffeine does this for you.")

story = {
 "slug": "cache-06", "lesson": "cache-06", "title": "A cache stampede", "style": 2,
 "claim": "When a busy entry of the cache ends, let one request load it again, and let all others wait.",
 "idea": "At eight o’clock, the copy of one page ends, and 5,000 phones ask the database for it. An office with an empty coffee pot shows one time, in steps 3 to 5, what goes wrong and what helps: a note with a time on it. Then Victor builds the cache of the shop: ask, load, put. He breaks it with a hundred phones. He lets one request in each server load, and then one in the whole shop, with a lock in Redis. He looks at a lock whose owner crashes or is too slow. At the end come three more traps: a copy that ends at a busy moment, many copies that end together, and a page that does not exist.",
 "map": [["The copy of the page in Redis", "The full pot"], ["The end of the copy", "The old coffee goes into the sink"], ["The database", "The one coffee machine"], ["The line for a connection", "The line at the machine"], ["The lock", "The note: I make it"], ["The end of the lock", "The time on the note"]],
 "limits": [
  "In the office, people see each other. Servers do not: they know only what is written in Redis.",
  "The database of the demos is a stand-in that needs 200 ms for each question, with 25 connections for each server. Redis is real: version 8.10.3 in Docker on a Mac. The times change from run to run.",
  "PostgreSQL 18 gave the same result with 5,000 questions of 200 ms, 100 at a time: about ten seconds. With a question that needs the processor, it is worse, because one hundred questions make each other slow.",
  "All five thousand phones ask in the first moment. With slower servers, some of them look into Redis later, find the first copy, and the count is smaller.",
  "The numbers of the evening in step 6 are from the test with 5,000 phones.",
  "An app that gives up after five seconds and asks again gets the page at once, because its second try looks into Redis. But the database still works on all old questions until the end.",
  "All tickets can also be gone with a quick page. The cure gives all people the same chance, and not a ticket.",
  "The question for the free tickets is one row by its key. In PostgreSQL 18, 5,000 such questions with 100 connections took less than 0.2 seconds together. To sell a seat also needs a change in the database, and another lesson builds this up.",
  "The names of the servers in the lock are short here. In a real program, each try needs a name of its own, for example with a random part.",
  "DELEX came with Redis 8.4. With an older version, a small script in Redis does the same.",
  "To delete the copy after a change still leaves a small gap. The lesson “Keeping a cache honest” closes it.",
  "The stand-in does not count the time for the free tickets. All names, prices and numbers of tickets are invented."],
 "poster": "1.9", "say": {"TTL": "T T L", "NX": "N X", "EX": "E X", "PX": "P X", "cache-aside": "cache aside"}, "fine": [],
 "view": {"open": [1], "analogy": [3, 5], "back": [10, 12], "job": [7, 8, 14, 23], "where": [2, 24], "when": [25], "dos": [26],
  "hard": {"ask, load, put": [7, 8, 9], "why a stampede": [10, 11], "one loads for all": [12, 13], "the lock": [14, 15, 16, 17], "ends": [18, 19], "nothing": [20], "who loads and who writes": [21, 22]}},
 "steps": S}
F = ROOT / "videos/films/cache-06"
F.mkdir(parents=True, exist_ok=True)
(F / "story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
(F / "commands.txt").write_text("""./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.PageDemo

SET concert:7 "Concert 7, City Hall, 45 euros" EX 3600

TTL concert:7

GET concert:7

./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.SaleDemo -Pargs="plain 100 1"

./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.SaleDemo -Pargs="server 100 1"

SET lock:concert:7 server-3 NX PX 5000

SET lock:concert:7 server-1 NX PX 5000

./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.SaleDemo -Pargs="lock 5000 4"

DELEX lock:concert:7 IFEQ server-3

./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.SaleDemo -Pargs="early 5000 4"

SET concert:999 "<no such concert>" EX 60

DEL concert:7
""")
print(len(S), "steps,", sum(len(l.split()) for s in S for l in s["lines"]), "words")
