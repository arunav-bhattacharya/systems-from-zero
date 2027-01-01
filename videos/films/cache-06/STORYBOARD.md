# A cache stampede: storyboard

**Claim:** When a busy entry of the cache ends, let one request load it again, and let all others wait.

**The idea:** At eight o’clock, the copy of one page ends, and 5,000 phones ask the database for it. An office with an empty coffee pot shows one time, in steps 3 to 5, what goes wrong and what helps: a note with a time on it. Then Victor builds the cache of the shop: ask, load, put. He breaks it with a hundred phones. He lets one request in each server load, and then one in the whole shop, with a lock in Redis. He looks at a lock whose owner crashes or is too slow. At the end come three more traps: a copy that ends at a busy moment, many copies that end together, and a page that does not exist.

| Real thing | In the story |
|---|---|
| The copy of the page in Redis | The full pot |
| The end of the copy | The old coffee goes into the sink |
| The database | The one coffee machine |
| The line for a connection | The line at the machine |
| The lock | The note: I make it |
| The end of the lock | The time on the note |

## Where the comparison stops

1. In the office, people see each other. Servers do not: they know only what is written in Redis.
2. The database of the demos is a stand-in that needs 200 ms for each question, with 25 connections for each server. Redis is real: version 8.10.3 in Docker on a Mac. The times change from run to run.
3. PostgreSQL 18 gave the same result with 5,000 questions of 200 ms, 100 at a time: about ten seconds. With a question that needs the processor, it is worse, because one hundred questions make each other slow.
4. All five thousand phones ask in the first moment. With slower servers, some of them look into Redis later, find the first copy, and the count is smaller.
5. The numbers of the evening in step 6 are from the test with 5,000 phones.
6. An app that gives up after five seconds and asks again gets the page at once, because its second try looks into Redis. But the database still works on all old questions until the end.
7. All tickets can also be gone with a quick page. The cure gives all people the same chance, and not a ticket.
8. The question for the free tickets is one row by its key. In PostgreSQL 18, 5,000 such questions with 100 connections took less than 0.2 seconds together. To sell a seat also needs a change in the database, and another lesson builds this up.
9. The names of the servers in the lock are short here. In a real program, each try needs a name of its own, for example with a random part.
10. DELEX came with Redis 8.4. With an older version, a small script in Redis does the same.
11. To delete the copy after a change still leaves a small gap. The lesson “Keeping a cache honest” closes it.
12. The stand-in does not count the time for the free tickets. All names, prices and numbers of tickets are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One copy ends, and 5,000 phones ask |  | 44 s |
| 2 | Between the phone and the database |  | 45 s |
| 3 | A full pot of coffee |  | 25 s |
| 4 | Ten people and an empty pot |  | 32 s |
| 5 | A note at the machine |  | 30 s |
| 6 | What the database saw |  | 38 s |
| 7 | Ask, load, put |  | 36 s |
| 8 | Slow one time, then quick |  | 18 s |
| 9 | Each copy has an end |  | 36 s |
| 10 | One phone, and then a hundred |  | 31 s |
| 11 | Why the first copy does not help |  | 36 s |
| 12 | The first one loads, the others wait |  | 36 s |
| 13 | Four servers, four questions |  | 35 s |
| 14 | A note that all servers can read |  | 43 s |
| 15 | One question for the whole shop |  | 29 s |
| 16 | The server with the lock stops |  | 33 s |
| 17 | The server with the lock is too slow |  | 45 s |
| 18 | Load new before the end |  | 34 s |
| 19 | Ten thousand ends in one minute |  | 47 s |
| 20 | Keep the word “nothing” too |  | 34 s |
| 21 | The price changes |  | 34 s |
| 22 | Who loads, and who writes? |  | 38 s |
| 23 | Eight o’clock again |  | 21 s |
| 24 | Ask, load, lock, spread |  | 23 s |
| 25 | When you need nothing of this |  | 26 s |
| 26 | Dos and don’ts |  | 36 s |
| 27 | Eight o’clock, and the page is there |  | 36 s |

Total: about 15:19.

### 1. One copy ends, and 5,000 phones ask

**Picture:** David on the steps of his university, the phone in his hand. The clock on the building shows eight. The screen of the phone: “Concert 7, City Hall”, and a wheel that turns; a small counter goes from 0 to 10 seconds. Then the page opens: “Sold out”. Behind the scene: a large hall from above. One single line of people with empty cups goes through the full hall in many bends, like a snake between ropes, all the way to one small coffee machine, in red. Expected: “One question”. Wrong: “5,000 questions”. At the title, the ropes are gone: one large full pot stands in the middle, in green, and the cups stand around it in a closed ring.

1. David wants two tickets for a concert. The sale starts at eight o’clock, so he taps at eight.
2. Five thousand other people do the same. The page turns for ten seconds.
3. Then it opens, and all tickets are gone.
4. The shop keeps a copy of this page in a cache: a quick place in front of a slow one.
5. At eight, this copy was too old, and the cache deleted it. We say: the copy ended.
6. So all phones asked the slow database for the same page.
7. The topic is a cache stampede: many requests load the same thing at the same moment.
8. In this video, you build a cache, you break it, and one request loads for all.

### 2. Between the phone and the database

**Picture:** Victor, a round portrait with his name. Then the way of a request from the left to the right, each part at its word: a phone, four servers (server 1 to server 4), the database (sign of a database, 200 ms), and above the way Redis (its logo, 1 ms). A small card “Concert 7, City Hall, 45 euros” lies in the database, and a copy of it flies into Redis. Then a second card “free tickets: 212” stays at the database, and a red cross stands on its way to Redis. Last, two bars for one question: the whole page, 200 ms, and the free tickets, less than 1 ms.

1. Victor is a developer at Ticketbox, the shop for the tickets.
2. A phone asks one of four servers. A server is a computer that runs the program of the shop.
3. The page of a concert has the name, the hall and the price. The database keeps these facts.
4. It needs two hundred milliseconds to put the page together.
5. So the servers keep a copy in Redis, a program with its data in memory. It needs one millisecond.
6. One number never comes from the copy: how many tickets are free.
7. An old copy promises seats that are gone. So at each tap on Buy, a server asks the database.
8. That question is small and quick. To put the whole page together is the slow work.

### 3. A full pot of coffee

**Picture:** A kitchen in an office: one coffee machine, and beside it a full glass pot. A person takes a cup: “5 seconds”. Below, a small clock for a new pot: “5 minutes”. Then the clock on the wall goes one hour on, and the old coffee goes into the sink.

1. Think of an office with one coffee machine. A full pot stands beside it, and it is for all.
2. You want coffee? You fill your cup from the pot, and this takes five seconds.
3. To make a new pot takes five minutes. So the full pot saves time for all people in the office.
4. But after one hour, the coffee tastes old, and somebody pours it away.

### 4. Ten people and an empty pot

**Picture:** The same kitchen. The pot is empty. Ten people come in at the same moment, each with a cup. Each one gets the same thought bubble: a full pot. They stand in a line at the one machine. Ten pots come on the table, one after the other, and a clock counts 5, 10, 15 ... 50 minutes. The tenth person gets a red clock: 50 minutes.

1. Now the pot is empty, and ten people come at the same moment.
2. Each one sees the empty pot, and each one decides to make a new pot.
3. But the office has only one machine. So they stand in a line, and they make ten pots.
4. The first person drinks after five minutes, and the second one after ten.
5. The last person waits ten times five minutes: fifty minutes.
6. Nobody made a mistake. Each one did what was right, but they did not know about each other.

### 5. A note at the machine

**Picture:** The same kitchen, the same ten people. The first one puts a yellow note on the machine: “I make it”. The nine others read it and sit down. The clock: 5 minutes. One pot, ten full cups, green. Then the first person puts on a coat, takes a bag, and goes home through the door; the note stays, and the others look at it. At the end, the note gets a second line: “until 8:10”.

1. A small note helps. The first person writes: I make it. And the note goes on the machine.
2. The others read it. They do not start a second pot, and they wait.
3. After five minutes, one new pot is ready, and all ten people drink.
4. But what if the first person goes home in the middle? Then the others wait for ever.
5. So the note gets a time: it counts for ten minutes. After that, the next person may write one.

### 6. What the database saw

**Picture:** Victor, the round portrait, at his screen: a dashboard with the title “Questions to the database: page of concert 7”. Eleven bars, one for each second from 8:00:00 on, with these heights: 400, 500, 500, 500, 400, 500, 500, 500, 500, 402, 298. Before eight the row is flat at 0. Then the pool: four servers with 25 small cables each to the database, together 100. Last, a calculation, one line at a time: 5,000 / 100 = 50 rounds. 50 x 200 ms = 10 seconds.

1. Victor looks at the evening. From seven to eight, the database got one question for this page.
2. At eight, the same question came five thousand times.
3. The database answered about five hundred in each second. Why not more?
4. Each server holds twenty-five open connections to the database. The requests borrow them in turn.
5. Four servers have one hundred. So one hundred questions run at one time.
6. All others stand in a line.
7. Five thousand questions are fifty rounds of one hundred.
8. Each round takes two hundred milliseconds, so this is ten seconds. But why did all of them ask?

### 7. Ask, load, put

**Picture:** An editor with a few lines of Java: String page = redis.get("concert:7"); if (page == null) { page = askDatabase("concert:7"); redis.set("concert:7", page, ...); } return page; Each line lights up in blue at its sentence. Beside it, small: Redis as a shelf with a name on each place; “concert:7” is empty, then it has a page.

1. How does a page come into Redis? Redis never asks the database. The program of Victor does it.
2. First, it asks Redis for the key concert seven. A key is the name of a stored value.
3. Is the page there? Then the phone gets it, and the work is done. This is a hit.
4. Is nothing there? This is a miss. So the program loads the page from the database.
5. Then it puts a copy into Redis, for the next phone.
6. Ask, load, put: this is called cache-aside. The cache stands at the side, and your program works.

### 8. Slow one time, then quick

**Picture:** The terminal. Victor types ./gradlew :redis:demo -Pmain=sfz.cache.l06.demo.PageDemo. The real output: read 1: 208.5 ms, questions to the database: 1. read 2: 1.2 ms ... 1. read 3: 0.4 ms ... 1. read 4: 0.3 ms ... 1. Two bars on one true scale: 209 ms, and a bar that you nearly do not see.

1. Victor tests it with four reads, one after the other.
2. The first read finds nothing in Redis. It takes a bit more than two hundred milliseconds.
3. The second one finds the copy. It takes about one millisecond.
4. After four reads, the database has only one question.

### 9. Each copy has an end

**Picture:** The terminal with Redis: SET concert:7 "Concert 7, City Hall, 45 euros" EX 3600, answer OK. TTL concert:7, answer (integer) 3600. Then a time line from 7:00 to 8:00: at 7:00 a mail flies to many phones and the page comes into Redis; an hourglass runs; at 8:00 the page gets grey and goes. GET concert:7, answer (nil).

1. A copy does not know when the price in the database changes. So it must not live for ever.
2. Victor gives it an end with the letters EX and a number: three thousand six hundred seconds.
3. This is one hour. After that, Redis says nil. This word means: nothing.
4. The command TTL shows how many seconds are left. The letters mean: time to live.
5. At seven, the shop sent a mail about the concert, and the first reader put the page into Redis.
6. So the copy ended one hour later, at eight. This is when the sale starts.

### 10. One phone, and then a hundred

**Picture:** First one phone: a request to Redis (nil), to the database, and back into Redis. Count: 1, green. Then the terminal: SaleDemo with -Pargs="plain 100 1", and the sentence “guess”. The real line: plain, 100 phones, 1 servers: 100 questions, slowest answer 836 ms. Beside it 100 small phones and 100 arrows to the database, in four groups of 25: 200, 400, 600, 800 ms.

1. What happens when one phone asks after the end? A miss, one question, and the copy is there again.
2. Now Victor sends one hundred phones at the same moment, all to one server.
3. Guess: how many questions reach the database?
4. One hundred. And the slowest phone waits for more than eight hundred milliseconds.
5. This server has twenty-five connections. So one hundred questions are four rounds.
6. Each request did the right thing. But nobody knew about the others, like at the empty pot.

### 11. Why the first copy does not help

**Picture:** A time line from 0 to 10 seconds. At 0: 5,000 small dots look into Redis, all get “nil”. They go into a long line in front of the database. At 0.2 s: the first 100 come out, and a green page lies in Redis. The line stands with its back to Redis and does not turn around. A new phone comes at 0.3 s from the other side, looks into Redis, and gets the page at once, green. The line gets shorter until 10 s.

1. After two hundred milliseconds, the first copy is in Redis. Why does it not help the others?
2. Look at the order. In the first moment, all five thousand ask Redis, and all of them find nothing.
3. Then they stand in the line for a connection. And in this line, nobody asks Redis again.
4. So each one loads the page, also nine seconds after the first copy came.
5. This is a cache stampede. It ends when the last one in the line has its page.
6. A new phone asks Redis first. After three hundred milliseconds, it gets the page at once.

### 12. The first one loads, the others wait

**Picture:** One server as a large card. Inside it a small list with the title “I load now”. Request 1 finds the list empty, writes “concert:7” on it, and goes to the database. Requests 2 to 100 find “concert:7” on the list, and sit down in front of it. The page comes back: 100 copies go out, and “concert:7” goes off the list. Then the terminal line: server, 100 phones, 1 servers: 1 questions, slowest answer 237 ms.

1. Victor begins inside one server. It gets a list in its memory: which pages do I load now?
2. The first request does not find concert seven in the list. So it writes it there, and loads.
3. The second request finds it there. It does not ask the database, and waits for the first one.
4. Two requests can look at the same moment. So to look and to write must be one step.
5. When the page is there, all of them get it, and concert seven goes off the list.
6. One hundred phones, and one question. This is called single-flight.

### 13. Four servers, four questions

**Picture:** Four server cards side by side, each with its own small list. In each list stands “concert:7”, and one arrow goes to the database. Count: 4. Then two bars for 5,000 phones: “no list: 5,000 questions, 10 s” and “a list in each server: 4 questions, 0.3 s”. A small card with a green tick: Caffeine, cache.get(key, load).

1. But the shop has four servers, and no server can see the list of another one.
2. So each server loads the page one time: four questions, and not one.
3. With five thousand phones, the slowest one now waits about three hundred milliseconds.
4. Is this good enough? Often yes: four questions are no work for a database.
5. And often you need not write it. In Java, the library Caffeine lets one load and the others wait.
6. But when one page needs a minute of work, or you have a hundred servers, you want exactly one.

### 14. A note that all servers can read

**Picture:** Four servers, and Redis in the middle. The terminal: SET lock:concert:7 server-3 NX PX 5000, answer OK. Then SET lock:concert:7 server-1 NX PX 5000, answer (nil). In Redis, the note: “lock:concert:7 = server-3”, with an hourglass of 5 seconds. Three small cards come, each at its word: server-3 = the owner. NX = only if the key is not there. PX 5000 = it ends after 5,000 milliseconds.

1. So the note must hang in a place that all servers can see. They all use Redis already.
2. Server three sends this command. It stores a key with the name lock concert seven.
3. The value is the name of the owner. NX means: only if this key is not there. Redis says OK.
4. A moment later, server one sends the same command with its own name. Redis says nil, so: no.
5. Redis runs one command after the other. So two servers can never both get OK.
6. The last part is the time on the note. The key ends by itself after five seconds.
7. Such a note is a lock: one has it and works, and the others wait.

### 15. One question for the whole shop

**Picture:** The same four servers. Server 3 has the lock, in blue. Its four small steps come one after the other: look again, load, put, delete the lock. Servers 1, 2 and 4 look into Redis every 50 ms: nil, nil, nil, page. Inside each server, the list of step 12 holds the other phones. Last, the terminal line: lock, 5000 phones, 4 servers: 1 questions, slowest answer 302 ms.

1. Server three has the lock. First, it looks into Redis one more time. Why?
2. Maybe another server was ready a moment ago, and its lock is already gone. Then the page is there.
3. If not, server three loads the page, puts it into Redis, and deletes the lock.
4. The others look into Redis every fifty milliseconds: is the page there, or is the lock free?
5. In each server, the list still works. So only four requests ask for the lock.

### 16. The server with the lock stops

**Picture:** Server 3 has the lock and goes dark in the middle of its load, with a red cross. The note stays in Redis, the hourglass runs: 5, 4, 3, 2, 1. Server 1 knocks every 50 ms. The note goes, and server 1 gets a new one: OK, green. Below, a ruler with two marks: a normal load, 0.2 s, and the end of the lock, 5 s.

1. What if server three crashes while it loads? Then nobody deletes its lock.
2. Without an end, this note stays, and no server can load the page again.
3. With the end, it goes after five seconds, and the next server gets the lock.
4. How long must a lock live? Much longer than a normal load, so that the server can finish.
5. But not too long, because after a crash, all phones wait for this end.
6. Here, a load takes a fifth of a second, so five seconds are long enough.

### 17. The server with the lock is too slow

**Picture:** A time line from 0 to 7 seconds with two rows. Row server 3: loads from 0 to 6, red at the end: an error, no page. Row server 1: gets the lock at 5 and loads. At 6, server 3 reaches for the note in Redis, but the name on it is now server-1. The terminal: DELEX lock:concert:7 IFEQ server-3, answer (integer) 0. The note stays. Last, a card: “saves work”, green, and “guards money”, with a red cross.

1. And if server three does not crash, but needs six seconds?
2. After five seconds, the lock ends, and server one gets it. Now two servers load the same page.
3. This is double work, but the page is still correct.
4. At six seconds, server three gets an error, and it deletes the lock. But whose lock is it now?
5. It belongs to server one. When server three deletes it, a third server starts to load.
6. So delete a lock only if your own name is in it.
7. One command in Redis compares and deletes in one step. It answers zero: this is not your lock.
8. This lock only saves work. It is not safe enough to guard money, because two can have it.

### 18. Load new before the end

**Picture:** The time line of step 9 again, now only the last ten seconds before 8:00. At 7:59:52 a phone comes: the page is there, 8 seconds left. One request takes the lock and loads beside it; the old page still goes to all phones, green. The new page comes into Redis, and the hourglass is full again. The terminal line: early, 5000 phones, 4 servers: 1 questions, slowest answer 300 ms. Beside the time, small: “the line at Redis”.

1. Now the database gets only one question. But at eight, all phones still wait for the answer.
2. Can a new copy come before the old one ends? Victor adds one rule.
3. Are fewer than ten seconds left? Then one request takes the lock, and loads the page again.
4. It does this beside its work. All five thousand phones get the copy that is still there.
5. None waited for the database. Their time is only the line at Redis.
6. And when nobody asks in these ten seconds? Then the lock helps as before.

### 19. Ten thousand ends in one minute

**Picture:** A calendar page of one hour with 60 small boxes. At the start, 10,000 pages fall into Redis in one minute. One hour later, one single red column: minute 60, 10,000. Calculation: 10,000 / 60 = 167 each second. Then the command part EX 3600 changes: a random number from 3,240 to 3,960. The red column falls apart into twelve green ones of about 830, minute 54 to 65.

1. The next trap: one evening, Redis starts again, and it is empty.
2. In one minute, the servers load ten thousand pages, and each one ends after one hour.
3. So one hour later, all of them end in the same minute.
4. The lock does not help here. These are different pages, and each one needs its own question.
5. Ten thousand in a minute are about one hundred seventy questions in each second.
6. This is a third of all that the database can do, and its normal work comes on top.
7. So Victor adds a random part to each end: between fifty-four and sixty-six minutes.
8. The ends now lie in twelve minutes: about eight hundred thirty in each, or fourteen in a second.
9. Such a random part is called jitter.

### 20. Keep the word “nothing” too

**Picture:** An old mail with a link to concert 999. Three phones tap on it, one after the other. Each time: Redis nil, database “no row”, and the place in Redis stays empty, red. Then the terminal: SET concert:999 "<no such concert>" EX 60, OK. The next phone gets this answer from Redis, green. A small clock: 60 seconds.

1. One more trap: an old mail has a link to concert nine nine nine, and it does not exist.
2. Redis has nothing. The database has nothing. So the program puts nothing into Redis.
3. So each tap on this link is a question to the database.
4. So Victor stores a small sign for this key: no such concert.
5. It lives for only sixty seconds, because somebody can add this concert, and then it must be seen.
6. You know this from names on the internet: a no is stored too, for a short time.

### 21. The price changes

**Picture:** The database and Redis side by side, both with “45 euros”. Victor changes the price: the database has 48, Redis still 45, red. Then DEL concert:7: the place in Redis is empty. The next phone loads, and both have 48, green. Then a small replay: two changes, 48 and 50. Their two copies arrive in Redis in the wrong order, 50 and then 48: red.

1. Until now, all phones only read. What if the price goes from forty-five to forty-eight euros?
2. The program writes the new price into the database. Then it deletes the copy in Redis.
3. The next phone finds nothing, loads the page, and sees the new price.
4. Why not write the new price into Redis too? Two changes can arrive there in the wrong order.
5. Then the old price stays there for up to an hour.
6. To delete is safer: after two deletes, the place is empty. A small gap stays, for another lesson.

### 22. Who loads, and who writes?

**Picture:** A table with two rows, “read” and “write”, and five cards that come one after the other. Read: your program loads (this film, green frame). Read: the cache loads. Write: your program writes the database, and deletes the copy (green frame). Write: the cache writes both, then says OK. Write: the cache says OK, and writes the database later; here a red lightning between the cache and the database: “lost”.

1. “Use a cache” can mean five different things. Two questions help: who loads, and who writes?
2. To read, you have two ways. Your program loads the copy, as in the shop of Victor.
3. Or the cache loads it itself. This is read-through.
4. To write, you have three. Your program writes the database, and deletes the copy.
5. Or the cache writes the database first, and then says OK. This is write-through.
6. Or the cache says OK at once, and writes the database later. This is write-behind.
7. This is quick. But if the cache crashes before it writes, the change is lost. Not for money!

### 23. Eight o’clock again

**Picture:** Three rows, one for each way, with two columns: questions to the database, and the slowest phone. Nothing: 5,000 and 10 s, red. A list in each server: 4 and 0.3 s. The list and a lock: 1 and 0.3 s, green. Above them 5,000 small dots as a block, which get the page: in the first row slowly, in the last row at once. Below: “before the end: 1, and nobody waits for the database”.

1. Victor plays eight o’clock again, with five thousand phones.
2. With nothing, the database gets five thousand questions, and the last phone waits ten seconds.
3. With a list in each server, it gets four. With the lock too, it gets one.
4. Both times, all phones have the page after about a third of a second.

### 24. Ask, load, lock, spread

**Picture:** One map with all parts: the phones, the four servers with their lists, Redis with the page, the lock and the sign “no such concert”, and the database. The way of one request lights up at each word. An hourglass with a small dice hangs on the page.

1. Here are all parts in one picture. A server asks Redis, and if the page is there, all is done.
2. Is nothing there? One request of each server goes on, and one server gets the lock.
3. It asks the database, and puts the page into Redis, with a random end.
4. All others wait, and then they read the same page.

### 25. When you need nothing of this

**Picture:** Two cards. A page that is asked for one time in a minute: one phone, one question, a grey lock with no work. A calendar with a mark at 7:55: “load now, end at nine”.

1. Does one phone ask for a page in a minute? Then you need no lock, because nobody else waits.
2. And do you know the busy moment? Then you have an even simpler way.
3. Load the page at five minutes to eight, and set its end to nine. Then nothing ends at eight.
4. So begin with ask, load and put. Add a lock only where many ask for the same page.

### 26. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do give each copy an end, because a copy does not know that the truth has changed.
2. Do add a random part to the end, because copies that start together also end together.
3. Do let one request load for all, because all others only repeat the same work.
4. Do not use a lock without an end, because a crashed server never deletes it.
5. Do not delete a lock without a look at the name, because it can belong to another server.
6. Do not take the number of free tickets from a cache, because an old number promises too much.

### 27. Eight o’clock, and the page is there

**Picture:** David on the steps again. The clock shows eight. He taps, and the page is there: “Concert 7, City Hall, 45 euros”. The full pot of step 1 stands in the middle, in green, and the cups stand around it. A small sign: “1 question”. He taps on Buy; the server asks the database, and the phone shows two tickets. Your turn: a clock with a full hour, and the line of Java: cache.get(key, load).

1. The next sale starts. David taps at eight, and the page is there in less than half a second.
2. All other phones have it too, and the database got one question for this page.
3. He taps on Buy. Now the server asks the database, and not the copy: two seats are free.
4. Now it is your turn. Which copy in your app do all people ask for?
5. Look at its end. Can it fall on a busy moment, such as a full hour?
6. Then let one request load it for all. In Java, the library Caffeine does this for you.
