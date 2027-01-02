# One post, three million copies: storyboard

**Claim:** Count what one post and one read cost, and look at the largest account and not only at the average one.

**The idea:** David sends a photo to five friends, and it arrives five minutes late, because three million copies for the fans of a singer stand before it in one queue. A newspaper, to each door or on one board, shows the two designs one time, in steps 3 and 4. Then the film describes the load of Postly with a few numbers, builds the feed in two ways, and counts both: collect at each read, and copy at each post. Copying is more than sixty times less work, until the singer comes. More servers and a second queue help only a part. At the end, small accounts are copied, a few large ones are collected, and a threshold comes out of a promise.

| Real thing | In the story |
|---|---|
| A paper at each door | A copy of the post in the home list of each follower |
| One paper on the board | One post in the record, and each reader collects it |
| Three million readers | The singer |
| A letter to five neighbours | David |

## Where the comparison stops

1. A newspaper comes one time in a day. In an app, people read very often and write only sometimes, and this decides which way is cheaper.
2. David, Emma, Postly and its numbers are an example: 20 million people, 20 posts and 2,000 reads in a second, 200 followers on average, four servers with 2,500 copies in a second each. They are made for sums in the head. Each person opens the app about nine times in a day, and writes one post in about twelve days.
3. In steps 1 and 15, the clock is the one of the simulation: the singer at second 0, David at second 1, and 20 other posts in each second. David waits 299.4 seconds.
4. In step 2, a server that makes 2,500 copies in a second is like a real one that saves each copy alone. Measured with PostgreSQL 18 on a small cloud computer: 3,000 to 3,600 in a second, one after the other. In one large statement, the same computer saved three million copies in 6 to 10 seconds. But this works only if all home lists are in one database. With millions of people, they are on many computers, and each copy must go to the right one.
5. In step 5, “a read” is one look at the first page of the app. In real life, an app also asks by itself while it is open.
6. In step 6, one letter is one byte for simple English letters. Other letters and small pictures in a text need two to four bytes.
7. In step 7, the average of the people that one person follows is also 200, because each follow has one person on each side.
8. In step 8, the network is random, but the program always begins with the same number, so each run prints the same. It is made so that a few accounts get most of the followers, as in real networks.
9. In step 9, real apps often put other posts at the top, and not the newest ones. Then a program must also choose, but the two ways to get the posts stay the same.
10. In step 10, a good program sends the two hundred lookups at the same moment, and not one after the other. So the slowest one decides how long the read takes, and the servers still do all two hundred.
11. In step 12, the app must still get each post by its number. With 20 posts on the first page, this can be 2,000 x 20 = 40,000 more lookups in a second. Then it is 46,000 against 400,000 in step 13, about 9 times less. In step 10, the lookup finds the posts themselves.
12. In step 13, the writes into the record are left out: 20 in a second, in both designs.
13. In step 14, 60 x 200 = 12,000. The queue of midnight gets empty again when fewer posts come. The simulation shows it for one minute: then 120,000 copies wait.
14. In step 15, 9,835 other posts need more than five seconds. The queue is short again after about 500 seconds, because new copies come in all the time: 3,000,000 / (10,000 - 4,000) = 500.
15. In step 17, the two ideas are not wrong. A second queue is a good help, also beside the hybrid. Alone, it does not make the work smaller.
16. In step 18, each person has a short list of the large accounts that they follow. To read this list is work too, and we do not count it.
17. In step 19, the sum is for an empty queue. At midnight on New Year, other copies wait too. So the threshold is a first number, and then the team measures.
18. In step 20, one millisecond is the smallest step of the simulation. In real life, the way through the network comes on top of it.
19. In step 21, three large accounts for each person are an example. In the small network of step 8, it is 0.7 with a threshold of 50,000, and 2.1 with 25,000. An account that goes over the line keeps its old copies, and new posts are only collected. So the program knows for each post which way it took, or it removes doubles by the number of the post.
20. In step 21, the row of the singer gets about 300 lookups in a second on average, if three million of twenty million people follow the singer. A server can do this. In the minutes after a famous post it can be very many more.
21. In step 23, a search prepares an index of the words, but not the list of answers.
22. An account that follows many thousand people is the other end of the same problem. It is a small text on the page, and not in this film.
23. All tests ran on one cloud computer (Linux x86_64, 4 processors, JDK 21), 1 January 2027. The two demos count, and do not measure time. So they print the same on each computer.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One post, three million copies |  | 32 s |
| 2 | One queue for all copies |  | 39 s |
| 3 | To each door, or on one board |  | 32 s |
| 4 | Where Postly is different |  | 28 s |
| 5 | How many in one second? |  | 30 s |
| 6 | How large is each one? |  | 32 s |
| 7 | Two people, one average |  | 36 s |
| 8 | The middle and the largest |  | 31 s |
| 9 | One list for each person |  | 29 s |
| 10 | Collect when somebody reads |  | 38 s |
| 11 | Four hundred thousand lookups |  | 40 s |
| 12 | Copy when somebody writes |  | 37 s |
| 13 | Count again |  | 37 s |
| 14 | Plan for the highest hour |  | 40 s |
| 15 | Now the singer |  | 39 s |
| 16 | Why did no test find it? |  | 32 s |
| 17 | More servers, or two queues? |  | 33 s |
| 18 | The singer goes on the board |  | 38 s |
| 19 | Where is the line? |  | 29 s |
| 20 | The same noon again |  | 32 s |
| 21 | What does it cost? |  | 43 s |
| 22 | One map |  | 31 s |
| 23 | When no copy is better |  | 24 s |
| 24 | Dos and don’ts |  | 32 s |
| 25 | Another noon, and your turn |  | 30 s |

Total: about 14:04.

### 1. One post, three million copies

**Picture:** David on the steps of his university at noon, a phone in his hand (picture `cu8-campus`). Beside him the phone, large: the app Postly, a photo of a plate of noodles, “Come, we eat here!”, 12:00, “to 5 friends”. At the third sentence, a friend’s phone shows the photo with the time 12:05, and five friends walk away at the edge. At the fifth, a second post: a singer on a stage, 12:00:00, “3,000,000 fans” (David: 12:00:01). Behind the scene: a copy machine from the front. One sheet lies on the glass, and a mountain of paper comes out at the side, up to the top; under it lie five sheets with the name David, red. At the last sentence, the sheet of the singer hangs on a board beside the machine, one time, and the five sheets of David lie on top of the tray, green. Expected: “Five friends in seconds”. Wrong: “Five minutes late”.

1. David is a student. He shares photos with an app, and its name is Postly.
2. At noon, he sends one to his five friends: come, we eat here.
3. The photo arrives five minutes late. His friends are already at another place.
4. No part of Postly is broken, and no program shows an error.
5. But one second before David, a singer shared a photo too, with three million fans.
6. This video shows how to describe the load of an app, and why its largest account decides.

### 2. One queue for all copies

**Picture:** The name card of Emma, “developer at Postly”. On her screen the text of David: “5 minutes for 5 friends?”. Then four servers, all green. Then one queue, seen from the side, long: the front part is one large blue block “the singer: 3,000,000 copies”, and behind it five small cards “David 1” to “David 5”. At the end of the queue the four servers, with a bracket “10,000 copies in a second”. Then the calculation, one line at a time: 3,000,000 / 10,000 = 300 seconds; 300 / 60 = 5 minutes. At the last sentence, a large question mark over one copy card.

1. Emma is a developer at Postly. David wrote to her team: why five minutes for five friends?
2. Emma looks at the last hour. All servers worked, and each one is green.
3. A follower is a person who gets your posts. Postly copies each new post for each follower.
4. All copies wait in one queue. At noon, three million copies of the singer stood there.
5. The five copies of David came behind them.
6. Four servers together make ten thousand copies in a second.
7. Three million divided by ten thousand is three hundred seconds. This is five minutes.
8. But why does Postly make copies at all?

### 3. To each door, or on one board

**Picture:** Soft 3D. A small town: in the middle a square with one wooden board, around it houses with doors. At the left the small house of a newspaper, with a person who carries papers. Way one: the person walks from door to door, and a paper lies at each door; a counter “walks of the newspaper” goes up; a reader opens the door, a cup in the hand, and takes the paper. Way two: one paper hangs on the board, the counter stands at 1; now the readers leave their houses and walk to the board, a counter “walks of the readers” goes up. At the fifth sentence, a letter with five neighbours: five doors light up green. At the last, the houses go on to the horizon, “3,000,000 doors”, and the person stands before them with a heap of papers, red.

1. Think of a newspaper in a town. Each morning, somebody carries it to each door.
2. The reader has no work. But the newspaper pays for each door.
3. Or the newspaper hangs one paper on a board on the square. This is one walk.
4. But now each reader must walk to the board, each time.
5. Which way is better? For a letter to five neighbours, you go to five doors.
6. And for three million readers? One person can never go to all these doors in one morning.

### 4. Where Postly is different

**Picture:** The two worlds side by side. Left the town with doors and board, right Postly: a row of phones and one place for posts. Lines at their words: paper at a door = a copy for each follower; board on the square = one post in one place. At “one thing is different”, a calendar page with one paper and one reader, one time in a day. Beside it a person with a phone: the thumb opens the app again and again, small marks along a day: “reads”; and only one small mark “writes”. At the last sentence, all goes away, and an empty stage stays.

1. Postly can work in both ways. A copy for each follower is a paper at each door.
2. And one post in one place is the board on the square.
3. One thing is different. You read a newspaper one time in a day.
4. An app is open again and again. People read very often, and they write only sometimes.
5. So we must count both, the reads and the writes. Now we build Postly again, part by part.

### 5. How many in one second?

**Picture:** A desk with an empty sheet “Postly: the load”. First a speech bubble “a lot of traffic!” at the top, grey. Then a crowd with the label “20,000,000 people”. Left an arrow into Postly, “20 posts in a second”, with small photo cards; right an arrow out of Postly to phones, “2,000 reads in a second”. At “rate”, the words “in a second” of both lights up in blue. Then the calculation 2,000 / 20 = 100: one photo card, and a block of 10 by 10 phones comes out of it. The two rates stay on the sheet as its first two lines.

1. How much work comes in? A lot of traffic, says the boss. But nobody can calculate with this.
2. So Emma counts. Twenty million people use Postly. Together, they write twenty posts in a second.
3. And two thousand times in a second, somebody opens the app to see what is new. This is a read.
4. A number like twenty in a second is called a rate.
5. Now divide the two: two thousand by twenty. So one post comes with one hundred reads.

### 6. How large is each one?

**Picture:** Two lanes, one above the other, each with the sign “20 in a second”. Upper lane: twenty small text cards, “Good morning!”, each “200 bytes”; the calculation 20 x 200 = 4,000 bytes. Lower lane: twenty photo cards, each “2,000,000 bytes”; the calculation 20 x 2,000,000 = 40,000,000 bytes. The upper lane fills a thin pipe, the lower one a pipe that needs the full height. Then 40,000,000 / 4,000 = 10,000. Last, the sheet “Postly: the load” again with a third line “size: 2,000,000 bytes for a photo”, and over the sheet the name “load parameters”, blue.

1. Is the rate enough? Look at the size. A computer counts it in bytes: one letter is one byte.
2. Twenty texts with two hundred letters each: this is four thousand bytes. An old phone can do this.
3. But a photo has two million bytes. Twenty photos in a second make forty million bytes.
4. The rate is the same, but the bytes are ten thousand times more. So the size counts too.
5. All this work together is the load. A number that describes it is called a load parameter.

### 7. Two people, one average

**Picture:** Two people as cards. At “follow”, David presses a button “Follow” on the page of Ana, and a thin arrow goes from David to Ana: “David follows Ana”; at the end of the arrow, on the side of Ana, the word “follower: David”. Then David with five small heads, “5 followers”. The singer with a block that leaves the frame, “3,000,000 followers”. Then a row of scales: “all people of Postly, before the singer came: 200 followers on average”. The calculation: 3,000,000 / 20,000,000 = 0.15. The pointer goes from 200 to 200.15: nearly nothing moves. Last, the pointer and beside it the large block of the singer, with a question mark between them.

1. In Postly, you follow a person to see all new posts of this person. You are then a follower.
2. David has five followers, and the singer has three million.
3. The singer came to Postly last week, and today came the first photo.
4. Before the singer, a person had two hundred followers on average.
5. Now divide three million new followers by twenty million people: zero point one five for each.
6. So the average went from two hundred to two hundred point one five.
7. Look only at the average, and you do not see that the singer is there.

### 8. The middle and the largest

**Picture:** Emma’s laptop, a console “a small network on a laptop: 100,000 people”. The command of TimelineCostDemo, and then the first lines of its output (`demos.log`): users 100,000; followers per account: mean 50.8, p50 21, p99 457, max 67,725. Under it, 100 people in a row, sorted by their followers, as bars: most are flat. At “middle”, the bar in the middle lights up, “21”. At “ninety-nine”, the bar number 99, “457”. At “largest”, one more bar stands at the right end and goes out of the picture at the top, with a break mark, “67,725”. The average as a thin line at 51. Last, the sheet “Postly: the load” gets its last line: “followers: middle, p99, largest”.

1. What describes them better? Emma builds a small network on her laptop: a hundred thousand people.
2. A program counts their followers. The average is fifty-one.
3. Now she sorts all people by this number. The person in the middle has twenty-one followers.
4. Ninety-nine of a hundred people have four hundred and fifty-seven or fewer. This is p ninety-nine.
5. And the largest account has more than sixty-seven thousand.
6. So write down three numbers: the middle, p ninety-nine, and the largest. We need this sheet later.

### 9. One list for each person

**Picture:** A phone, large, with the first page of Postly, empty. Beside it you as a small person, with two arrows “follows” to Ana and to Ben. A clock 12:01: Ana writes “sun!”; a clock 12:03: Ben writes “new bike”. At “open”, the page shows the list: at the top Ben 12:03, under it Ana 12:01. At the name, a bracket over the list “home timeline”, and small under it “here: home list”. Then a second phone of Ben, who follows Cleo and David: another list. Last, a wall of very many small phones, each one with another list, “20,000,000 people, 20,000,000 lists”.

1. What must the app show? Say you follow two people, Ana and Ben.
2. At one minute past twelve, Ana writes a post. Two minutes later, Ben writes one.
3. Now you open the app. One list shows both, and the newest is at the top: Ben, and then Ana.
4. In books, this list is called the home timeline. We say home list.
5. Ben follows other people, so his home list is another one. Each person needs a list of their own.

### 10. Collect when somebody reads

**Picture:** THE STAGE of the film, and it stays until the end. Left the people who write. Next to them “the posts”: a shelf with one row for each author (Ana, Ben, ..., the singer), each post stands there one time; over it the word “record”. At the right the phones of the readers. The place in the middle is still empty. Ben writes: one card goes into his row, “1 write”. Then you open the app: a small program at your phone sends an arrow to the row of Ana, takes the card, then to the row of Ben, takes the card: a counter “lookups: 1, 2”. The two cards lie down in order, the newest on top. Then the picture with 200 rows: 200 thin arrows go from one phone to 200 rows, the counter runs to 200. At “a paper fan”, a small paper fan opens beside the 200 arrows; at the name “fan-out on read”, the open arrows light up in blue.

1. How do we make it? The simplest way: each post stays in one place, in the row of its author.
2. This is the record. Ben writes a post, and this is one write.
3. Now you open the app. The program looks into the row of Ana, and then into the row of Ben.
4. Each look into a row is called a lookup. Then the program puts the posts in order, newest first.
5. You follow two people: two lookups. If you follow two hundred, one read needs two hundred lookups.
6. One read becomes many lookups, as a paper fan opens. So this way is called fan-out on read.

### 11. Four hundred thousand lookups

**Picture:** First one thin arrow between two people with two labels, “follows” at one end and “is followed” at the other, and the line “on average: 200 followers, follows 200”. Then the stage, now with its two rates: “20 posts in a second” on the left, “2,000 reads in a second” on the right. The calculation, one line at a time: 2,000 x 200 = 400,000 lookups in a second. Then one read close: 200 small bars, 199 short ones and one long one, a marker “ready” stands at the end of the long one. Then a phone of Ana on a clock: 12:10 opens, 200 lookups, the list; 12:11 opens, 200 lookups, the same list, “nothing new”; 12:12 the same again; the three lists are equal, the counter says 600. At the last sentence, one of the three lists stays, and beside it a question mark: “make it one time?”.

1. Each follow has two sides. So on average, a person also follows two hundred people.
2. How much work is this? Two thousand reads in a second, and two hundred lookups for each.
3. This makes four hundred thousand lookups in a second.
4. And a read must wait for its slowest lookup. With two hundred of them, one is often slow.
5. Now Ana opens the app at ten past twelve, and again one minute later. Nothing is new.
6. But the program does all two hundred lookups again, for the same list.
7. One hundred reads come with each post. Can we make the list one time, and not at each read?

### 12. Copy when somebody writes

**Picture:** The stage. In the middle, the empty place gets its thing: “home lists”, a shelf with one row for each person who reads (you, Cleo, ...). Ben writes a post, number 812: one card with the photo goes into the posts. Then small cards with only “812” go to the home list of each follower; a counter “copies: 1, 2, 3, ...”. Close: the large photo card, 2,000,000 bytes, stays in the posts; the small card “812” is only a number. Then you open the app: one arrow to your home list, the counter “lookups: 1”, and the list is there, in order. At the name, the small cards light up in blue: “fan-out on write”. Last, the home lists go away, red for one moment, and come again, row by row, out of the posts.

1. So each person gets a home list that is always ready.
2. Ben writes a post, and it goes into the record. Then each follower gets a copy in the home list.
3. A photo is large, so the copy is only the number of the post. The photo stays in the record.
4. Now you open the app, and the program needs only your home list. One read is one lookup.
5. Here, one write becomes many copies. So this way is called fan-out on write.
6. And if a home list gets lost? It is only a copy. The program builds it again from the record.

### 13. Count again

**Picture:** Two columns on a sheet, “in one second”. Left “collect at each read”: 2,000 reads x 200 = 400,000 lookups, a tall bar. Right “copy at each post”: 20 posts x 200 followers = 4,000 copies, a flat bar; then 2,000 reads x 1 = 2,000 lookups on top of it: 6,000. Both bars have one true scale, and the right one is hardly to see. Then “more than 60 times less”, green. Then the reason, for one single post: one photo card and its block of 100 phones from step 5; left “collect”: 100 x 200 = 20,000 lookups; right “copy”: 200 copies + 100 lookups = 300. Last, a small thermometer in a room: it writes one number each second, and one person looks one time in a day: many writes, one read.

1. Is this less work? Twenty posts come in a second, and each one goes to two hundred followers.
2. This makes four thousand copies in a second.
3. Then come two thousand reads, with only one lookup each. Together, this is six thousand.
4. Before, it was four hundred thousand. So this is more than sixty times less.
5. Why? To collect, a hundred reads need two hundred lookups each. This is twenty thousand.
6. To copy, it is two hundred copies for the post, and one hundred lookups for the reads.
7. If people write often and read rarely, it is the other way round.

### 14. Plan for the highest hour

**Picture:** The stage. Between the posts and the home lists comes THE QUEUE of the copies, always at this place, and after it the four servers, each one “2,500”, a bracket “10,000 copies in a second”. Beside it a line of time over one day with the posts in a second: 20 as a dashed average, 40 in the evening. At each rate the calculation: 20 x 200 = 4,000, green, under the line 10,000; 40 x 200 = 8,000, green; then a page “31 December, midnight”: 60 x 200 = 12,000, over the line, red. The queue grows: 2,000 after one second, 20,000 after ten (`demos.log`, CopyQueueDemo peak). At the name “peak”, the highest point gets a blue ring. Then the sheet “Postly: the load” gets the line “peak: 60 posts in a second”. Last, a fifth server comes beside the four, the line goes up to 12,500, “96% busy”, amber; then a sixth one, the line at 15,000, “80% busy”, green.

1. Who makes the copies? Four servers. Together, they can make ten thousand in a second.
2. Twenty posts in a second need four thousand copies. So the servers have time.
3. But twenty is an average. In the evening, forty come. Eight thousand copies are still fine.
4. And at midnight on New Year, sixty come. This makes twelve thousand copies.
5. So in each second, two thousand copies more must wait. After ten seconds, it is twenty thousand.
6. The highest rate is called the peak. Choose your servers for the peak, and not for the average.
7. Five servers make twelve thousand five hundred. They get no free time, so Emma takes six.

### 15. Now the singer

**Picture:** The stage at noon, a clock “12:00:00”, the queue nearly empty. The singer writes: one card into the posts, and then a block of 3,000,000 copies fills the queue and goes out of its frame. The clock 12:00:01: David writes, five small cards lie down at the end of the queue, green border. The servers take from the front. Beside it the console “a simulation on her laptop”, CopyQueueDemo one (`demos.log`, shortened): second 1: 2,994,000 wait; 120: 2,280,005; 240: 1,560,005 (in the queue: 600,000 before David, 5 of David, 960,000 behind him); then “David, 5 followers: first copy after 299.401 s”. On the clock 12:05, the photo arrives on five phones, and the friends are gone, red. Last, other small posts behind David, “9,835 other posts: more than 5 s”.

1. Back to noon. The queue is nearly empty. Then the singer shares a photo.
2. It is only one post. But it makes three million copies.
3. One second later, David shares his photo. His five copies go to the end of the queue.
4. The servers take the oldest copy first. Emma plays this with a small program on her laptop.
5. After four minutes, six hundred thousand copies still stand before David. This is one more minute.
6. David came one second after the singer. So he waits two hundred and ninety-nine seconds.
7. And he is not alone. Nearly ten thousand other posts need more than five seconds.

### 16. Why did no test find it?

**Picture:** Three cards, one after the other, each with a green tick. “Test accounts: 10 followers”, a tiny block. “The average: 200 followers”, 200 / 10,000 = 0.02 seconds. “p99: 99 of 100 accounts are small”. Then the sheet “Postly: the load”, the line “followers: middle, p99, largest”: the two first places have a tick and no number, and the place “largest” is empty. Into this place comes “3,000,000”, red. A bar of the singer beside the three small blocks. At the name, the bar gets a blue bracket “celebrity problem”.

1. Why did no test find this? In each test, the accounts have ten followers.
2. And the average account has two hundred. Its copies are ready in a fiftieth of a second.
3. These numbers are right. But none of them is the singer.
4. Before this noon, nobody wrote one number down: the followers of the largest account.
5. A famous person is called a celebrity. So this problem is called the celebrity problem.
6. If you copy for each follower, your largest account decides how long the others wait.

### 17. More servers, or two queues?

**Picture:** Two tries, one after the other, on the stage. Try 1: forty servers in place of four, “100,000 copies in a second”; 3,000,000 / 100,000 = 30 seconds; David: 29 s (`demos.log`, more); then a bill, ten times as high, and a line of time of one day: the servers are busy for 30 seconds and grey for the rest. Try 2: the queue gets a second lane, “small posts first”; the five cards of David go past the block at once, green, “0.001 s”; the block of the singer stays and gets shorter slowly; the last fan: 500 s, more than eight minutes, red (`demos.log`, small). At the last sentence, many of the three million home lists with a sleeping phone: “not opened today”.

1. First idea: forty servers, and not four. Then David waits for twenty-nine seconds.
2. This is still long, and it costs ten times as much. For the rest of the day, nobody needs them.
3. Next idea: a second queue, and small posts always go first. Now David is quick.
4. But the singer waits longer, because all new small posts go first: more than eight minutes.
5. And the servers still make three million copies, also for followers who do not open the app.
6. Do we need these copies at all?

### 18. The singer goes on the board

**Picture:** The stage. A small picture of the board on the square comes for one moment and goes into the posts. The singer writes: one card into the posts, “1 write”, and nothing goes into the queue. Then a follower opens the app: arrow 1 to the home list (lookup 1); a small list “large accounts: the singer, ...” lights up; arrow 2 to the row of the singer in the posts (lookup 2); the two parts lie down in one list, in order: the singer 12:00:00 between two others. The counter: “lookups: 2”. Then David writes: five small cards go through the queue at once, green. The two ways stay in the picture, and over them the name “hybrid”, blue, with “small: copy” and “large: collect”.

1. Think of the board on the square. The post of the singer can stay in one place, in the record.
2. So the singer makes one write, and no copies.
3. When a follower opens the app, the program takes the home list. This is the first lookup.
4. The program has a list of the large accounts. So it looks into the row of the singer too.
5. This is one more lookup. Then it puts both together, the newest first.
6. And David? He has five followers, so his post is copied, as before.
7. Two designs work together here. Such a mix is called a hybrid.

### 19. Where is the line?

**Picture:** A ruler with followers from 5 to 3,000,000, with equal steps for ten times more; David at 5, the average at 200, the singer at 3,000,000. At the promise, a card “in all home lists within 5 seconds”. The calculation: 10,000 x 5 = 50,000. At 50,000 a blue gate stands on the ruler: left of it “copy”, right of it “collect”. At the name “threshold”, the gate gets its name. Then two accounts with 49,000 each write in the same second: two blocks in the queue, the second one ends near 10 s, a small red mark. The gate moves a little to the left, with a dashed shadow at its old place.

1. Which account is too large for copies? For this, Emma needs a promise.
2. She says: a new post must be in all home lists within five seconds.
3. In five seconds, the servers make fifty thousand copies.
4. An account with more followers than that breaks the promise. So its posts are not copied.
5. Such a line between two ways is called a threshold.
6. Two accounts just under this line can write together. So a smaller number is safer.

### 20. The same noon again

**Picture:** The stage with both ways, the clock 12:00:00. The singer writes: one card into the posts, the queue stays flat. 12:00:01: David writes, five cards, and at once they are in five home lists, green. Beside it the console “a simulation on her laptop”, CopyQueueDemo mix, typed; its output (`demos.log`, shortened): second 1: 4,001 copies made, 0 wait; 60: 4,000, 0; “David, 5 followers: last copy after 0.001 s”; “posts of other people that needed more than 5 s: 0”. Then a fan opens the app, two lookups, and the photo of the singer is there. Then two bars for the wait of David, one true scale: before 299 s, now less than 1 s. Last, a small graph on the screen of Emma, “the oldest copy waits”, a flat line, and a bell at a limit of 5 s.

1. Emma plays the same noon again, now with the hybrid.
2. The singer shares the photo. It is one write, and the queue stays short.
3. One second later, David shares his. In the same second, it is in all five home lists.
4. How many other posts come late? Zero.
5. And the followers of the singer? They open the app, and the photo is there, with one more lookup.
6. A new graph shows how long the oldest copy waits. So next time, Emma sees a long queue first.

### 21. What does it cost?

**Picture:** The sheet “in one second” again, with three bars of one true scale: collect 400,000; copy 6,000; hybrid: 2,000 reads x 4 lookups = 8,000, and a few copies under 4,000, together about 12,000. One read close: the home list and three large accounts, 1 + 3 = 4. Then a gate “here: 50,000”, and an account that grows: 49,000, 50,001: its old posts are copies and also in the record, its new ones only in the record; a read finds post 900 in both places, and shows it one time. Then one row in the posts, the singer, with arrows of very many phones, and the word “hot key”. A small film card: “Partitioning: consistent hashing and hot keys”.

1. The hybrid has a price. Say each person follows three large accounts on average.
2. Then one read needs four lookups: one for the home list, and three for the large accounts.
3. Two thousand reads make eight thousand lookups. This is still far from four hundred thousand.
4. With the copies, it is about two times the work of copies alone. But nobody waits five minutes.
5. But now the code has two ways, and an account can grow over the line.
6. Its old posts are in the home lists and in the record. So a read must show each one once.
7. All these followers read one row. This is called a hot key, and it has a video of its own.

### 22. One map

**Picture:** All parts at the places that they had before, drawn one after the other at their words. Left the writers; the posts, “record”; the gate with “over the threshold?”; upper way: the queue, the four servers, the home lists; lower way: a straight line from the posts to the reader, “large accounts”. Right the phone of a reader: arrow 1 to the home list, arrow 2 to the large accounts, and one list in order. Two small cards travel: the five of David on the upper way, the one of the singer on the lower way. Under it the sheet “Postly: the load” with its lines: posts in a second, and the peak; reads in a second; size; followers: middle, p99, largest.

1. Look at the full way on one map. Each new post goes into the record, one time.
2. Then comes the question: does this account have more followers than the threshold?
3. If not, its copies go through the queue into the home lists.
4. If yes, nothing more happens. The post waits in the record.
5. A reader takes the home list, adds the few large accounts, and sees one list, in order.
6. And the sheet with the numbers told us which parts we need.

### 23. When no copy is better

**Picture:** Three cards, one at its sentence. Card 1: a small app, “2,000 people”, one server, one arrow to the posts, a green tick “no copies, so nothing can be late”. Card 2: a search field; somebody types “red bike berlin”, and only then a program looks; a heap of lists that nobody can prepare, crossed out in grey. Card 3: a page with a clock: the same list, asked again and again: “here, a copy helps”. Under the cards a scale: left “writes”, right “reads”; it moves to the right, and the word “copy” lights up.

1. Does each app need this? No. A small app with some thousand people can collect at each read.
2. It has no copies, so no copy can be late or wrong.
3. A search works like this too. Nobody knows what you will type, so nobody can make the list before.
4. Copies help when a question comes very often, and each new post changes only a few lists.

### 24. Dos and don’ts

**Picture:** Two cards, “Do” in green and “Do not” in red. Three rows each, a small picture at each row: a sheet with four lines; a tall bar at the end of a row; the highest point of a day; a pointer at 200 with the singer beside it; a test account with 10 followers; a heap of copies beside one single card on a board. Each row comes at its sentence.

1. Do write down the load with numbers, because a lot of traffic tells you nothing.
2. Do look for the largest account, because it breaks the design first.
3. Do plan for the peak, because then the most people come at the same time.
4. Do not trust the average alone, because it does not show the singer.
5. Do not test only with small accounts, because then each design looks quick.
6. And do not make millions of copies, if one more lookup for each reader is enough.

### 25. Another noon, and your turn

**Picture:** The screen of the opening again: David on the steps, 12:00, a new photo of a plate, “Come, we eat here!”. One second before: the singer on the stage. Five phones show the photo at 12:00, green, and the friends come up the steps. Then a sheet for the viewer: “my table: orders”, rows sorted by customer, “rows for each customer”: the one in the middle: 12; the largest: 48,000. Last, the question on the sheet: “a test customer with 48,000 orders: still quick?”.

1. Some days later, at noon, the singer shares a photo. One second later, David shares his.
2. In the same second, five phones show it. This time, his friends come.
3. Now it is your turn. Take one table or file of a program that you know, for example its orders.
4. Count the orders of each customer. Write down the number in the middle, and the largest one.
5. Then make a test customer of this size. Is your program still quick for it?
