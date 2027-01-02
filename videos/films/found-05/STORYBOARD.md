# Four times the machine, the same night: storyboard

**Claim:** The part of a job that only one worker does limits the gain from more workers.

**The idea:** A job of Fernpay calculates each night what the shops get. It needs four hours, and on a machine with four times the cores still three, because one worker alone checks all payments. A move with ten helpers and one narrow staircase shows this one time, in steps 3 and 4. Then the film measures the two parts of the job, calculates the floor under which no machine can go, and cuts the slow part: the file into four pieces, with one rule for the line on the cut, and with own sums for each worker. Now the job needs one hour, for the same money as at the beginning. Then it goes on to more machines: what they can share, why too many of them are slower, and what happens when one of them stops.

| Real thing | In the story |
|---|---|
| The ten friends | The cores of a machine, each with a worker |
| To pack in all rooms | The reports: many workers at the same time |
| The narrow staircase | The checks: one worker, and the other cores have none |

## Where the comparison stops

1. A house has only its own staircase, and a program can often get a second one in a day. And friends get tired, but a core does not.
2. Alice, Fernpay and the big numbers are an example: 960,000 payments, 4,800 shops, 10 milliseconds for a check, one second for a report. They are made for sums in the head. The 240, 180, 165 and 60 minutes are calculated. The small night of steps 10 and 16 has a real file, real workers and a real clock.
3. In step 2, the graph is from the small night on a cloud computer with four processors. Its one full core stays the same for most of the time. The system can also move a worker from one core to another, and then the full line jumps. The three others stay free in both cases.
4. In step 3, the friends also need time to talk about who takes which room. We leave this out here, and step 21 shows it for machines. In a real move, some friends can carry while others still pack. In our job this does not work: a report needs the full sum, so part two waits for all checks.
5. In step 5, real payouts also take off fees and payments that the customer got back. This is one more small calculation for each shop.
6. In step 6, a real check also looks at data of other places. When a worker waits for an answer, and does not calculate, one core can have many workers. Here, the check only calculates. Some real checks also look at the last payments of the same card. Then the lines are not free of each other, and the cut must go by card.
7. In step 8, a system can give one core to several workers in turns. Then each of them gets only a part of its time. So for work that only calculates, more workers than cores do not help.
8. In step 10, the small night has 960 payments and 48 shops with short reports, so it is a thousand times shorter: 160 and 80 minutes are 9.6 and 4.8 seconds. The measured times are the middle of seven runs on a cloud computer (Linux x86_64, 4 processors, JDK 21). Each number is the middle of its own seven, so checks and reports do not always add up to the last column.
9. In step 11, five cents for one core and one hour is an example, near the prices of large clouds in 2026. What a cloud calls a core is often only half of a real one. Here the sums are small, but the rule is the same for a job that costs a thousand times more.
10. In step 12, more cores do not help, but one faster core does: it makes the serial part shorter too. And if the job gets more reports and the same number of checks, the floor matters less.
11. In step 13, there are tricks to calculate even a balance in pieces. But a program does not get this for free: somebody must change it.
12. In step 14, if the cut is exactly between two lines, worker two skips nothing. So the program first looks at the one character before the cut. To cut by number of lines, somebody must first read and count all lines. One more way is possible: one worker reads the file, and gives packs of lines to the others. To read and add all lines takes under a second here, so this is as good. On many machines, the cut is better, because then no single reader is in the middle.
13. In step 15, the log shows eight runs. Each time, another number of additions was lost, because it depends on the moment. With only one core, the same test lost nothing in eight runs, because the two workers are then rarely in the same moment. So a small machine can hide this fault.
14. In step 16, the calculation says 10.8 and 3.6 seconds, and we measured 12.8 and 6.2. On this rented machine, one program took about 11 seconds, and four equal programs at the same moment took about 17 seconds each. The hour of Fernpay is calculated with four full cores. With the measured speed, the night is 6.2 / 15.2 x 240 = about 98 minutes: ready near 2:40, for about 33 cents. Measured against the night of three hours, it is 87 minutes (6.2 / 12.8 x 180). Each part is also as long as its slowest worker. So in practice, people often take more pieces than workers. To read 24 million bytes from a disk is not the limit here; with a much larger file, it can be.
15. In step 17, we leave out the time to start a machine. Many clouds count the price by the second.
16. In step 18, the largest machine that we found in a price list has 1,920 vCPUs, often half cores. So for most jobs, one machine is large enough.
17. In step 19, with a shared disk, two nodes that change the same data must also ask each other. The page says more.
18. In steps 20 and 21, ScalingDemo is a model: each worker stands for one machine, and each rule has a fixed time. It counts these times, and does not measure them. For 48 and 64 nodes, it has 73.7 and 76.2 milliseconds: the work, the talks, and about 29 for the start, the end and the sums. Real programs do several talks at the same time, but each new node still adds some.
19. In step 22, the nodes play the day of step 18, with four times the payments: 40 minutes of checks for each node. Node three stops after 30 of them, and node one takes its piece when it has finished its own. So the night is longer than one hour. With full cores, the list is ready near 2:47. With the measured speed, it is too late. So real systems give the lost piece to all other nodes, in small parts. One program gives out the pieces and asks each node again and again: do you still work? This program needs a spare too.
20. In step 23, the real database is Amazon Aurora. It says “availability zone” for what we call a building; one zone can be several buildings. To write, it needs four of the six copies, and to read, three. Why four and three is a topic of its own, in the lesson about a database with no leader. Some rented machines have a disk that stays; then this disk is on other machines too.
21. In step 25, the new start works only if the file is also on other machines, and if somebody or a program starts the new machine at once. It ends at 2:15 with four full cores, and near 2:53 with the measured speed. After a later stop it can be too late: then a second machine must be ready. 100.0 and 99.7 milliseconds are times of the same model. In it, a node needs ten times longer for one payment than a good loop. This is so in many real systems, because each line goes through more programs. The loop of the model has its numbers already in memory. The console of card 2 also reads the file and takes each line apart, so it needs longer.
22. All runs were on one cloud computer, 2 January 2027. A run counted only if other programs used less than 8% of it at the same time.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | Four times the machine, the same night |  | 34 s |
| 2 | One core is full, three have time |  | 34 s |
| 3 | Ten helpers, one staircase |  | 39 s |
| 4 | Where the program is different |  | 26 s |
| 5 | One file, one list |  | 36 s |
| 6 | Part one: check each payment |  | 30 s |
| 7 | Part two: a report for each shop |  | 32 s |
| 8 | One worker fills one core |  | 30 s |
| 9 | Who does which part? |  | 26 s |
| 10 | One hundred and eighty |  | 29 s |
| 11 | And with sixteen cores? |  | 30 s |
| 12 | The floor |  | 33 s |
| 13 | Can we cut this part? |  | 33 s |
| 14 | Cut the file |  | 37 s |
| 15 | One sum, two workers |  | 39 s |
| 16 | One hour |  | 36 s |
| 17 | The same money |  | 26 s |
| 18 | Up or out |  | 40 s |
| 19 | One disk for all, or nothing |  | 36 s |
| 20 | The sums must meet |  | 34 s |
| 21 | Why more is slower |  | 33 s |
| 22 | A node stops in the night |  | 38 s |
| 23 | The data must stay |  | 40 s |
| 24 | One map |  | 27 s |
| 25 | When one machine is enough |  | 37 s |
| 26 | Dos and don’ts |  | 34 s |
| 27 | The next night, and your turn |  | 39 s |

Total: about 15:06.

### 1. Four times the machine, the same night

**Picture:** Alice at her desk with a calculator and papers (picture `alice-office`). Beside her a screen “Payouts of the night”: start 1:00, end 5:00, “bank: closed since 3:00”, red. At the third sentence, a small grey machine goes away, and one that is four times as large comes, with the price tag “4 x”. At the fourth, her hope “2:00”, and then the real end “4:00”, red. Behind the scene: a motorway from above, straight, eight lanes full of blue cars. At its right end stands one toll gate with one open bar; before the gate the lanes are red, behind it the road is empty. At the last sentence, eight gates stand side by side, one for each lane, and the cars flow in green. Expected: “One hour”. Wrong: “Three hours”.

1. At one in the night, a job starts at Fernpay. It calculates what each shop gets for the day.
2. It takes four hours. But the bank takes the list only until three.
3. So Alice rents a machine that is four times as big. For each hour, it costs four times as much.
4. She hopes for one hour. The job still takes three.
5. No part of the machine is broken, and the result is right.
6. This video shows why a bigger machine can help so little, and how to know it before you pay.

### 2. One core is full, three have time

**Picture:** The name card of Alice, “developer at Fernpay”. A mail of the bank: “4:00. Too late. Closed since 3:00”, red. Then two machines from above, open: the old one with one place “core”, the new one with four places; the word “core” in blue at its name. Then the monitor, console “the cores of her machine”, four lines of graph, one for each core (`night.log`, `night 1 4`): core 2 at 100%, the others between 0% and 8% (seconds 2 to 10 of the log). The title of the console: “a small night, a thousand times shorter”. At “a quarter”, a small gauge “together 26%” with a green light “no alarm”. At the last sentence, the one full core blue, the three others with a price tag “paid” and a small chair, empty.

1. Alice is a developer at Fernpay. This morning, the bank wrote: your list came one hour too late.
2. So she looks at the night again. A core is the place in a machine that calculates.
3. The old machine had one core. The new one has four, and her screen shows one line for each.
4. For nearly the full night, one core is full, and the three others do almost nothing.
5. All four together are busy for about a quarter.
6. Alice pays for four cores. Why does the job use only one?

### 3. Ten helpers, one staircase

**Picture:** Soft 3D. A house, cut open: five rooms on the upper floor, one narrow staircase, a truck before the door. First you alone in one room, with boxes; a clock “pack: 10 hours”, then one box after the other on the stairs, “carry: 5 hours”. Then ten friends come and do it for you, two in each room, and the clock for packing falls to “1 hour”. Then the stairs: one person with a box, and nine friends with boxes wait before the first stair, red. The clock for carrying stays at “5 hours”. Last, two bars of one true scale: 15 hours, and 6 hours; a dashed short bar “1.5 hours?”, crossed out; then ten more friends, and the packing part of the bar gets half as long: 5.5 hours.

1. Think of a day when you move house. You live on an upper floor.
2. Alone, you pack for ten hours. Then you carry all boxes down, for five more hours.
3. Now ten friends do it for you. They pack in all rooms at the same time. It takes one hour.
4. But the house has one narrow staircase, and only one person with a box fits on it.
5. So to carry still takes five hours, and nine friends stand there and wait.
6. Fifteen hours became six hours, and not one and a half.
7. Call ten more friends, and you win half an hour. The stairs still need five.

### 4. Where the program is different

**Picture:** The two worlds side by side. Left the house with its rooms and its stairs, right the machine with four cores. Lines at their words: rooms = a part where all can work; staircase = a part where one works and the others wait. At “different”, the night over the house, a closed shop for stairs, “not tonight”. At “in a program”, an editor with one line of code “workers = 1”, the 1 blinks. At the last sentence, the house goes away, and an empty stage stays.

1. The job of Alice is like this. One part is like the rooms: many can work at the same time.
2. Another part is like the staircase: one works, and the others wait.
3. One thing is different. You cannot build a second staircase in one night.
4. In a program, you often can. But first, you must find the place.
5. So we look into this job, part by part.

### 5. One file, one list

**Picture:** THE STAGE of the film, and it stays until the end. Left the file, a long sheet with lines. In the middle an empty place for the machine. Right a second sheet, the list for the bank, and at the right edge the small house of the bank with a clock “until 3:00”. First four lines in the file: pay-1,rosa,500; pay-2,adam,20; pay-3,rosa,40; pay-4,eli,7. The three columns light up at their words. Then the two lines of Rosa fly to the right and make one line: rosa 540; then adam 20, eli 7. At the name “batch job”, a blue bracket around file, machine and list. Last, the file gets very long, “960,000 lines”, and the list gets longer, “4,800 shops”.

1. What goes into the job? One file, with one line for each payment of the day.
2. Each line has the number of the payment, the shop, and the dollars.
3. The shop of Rosa sold something for five hundred, and later for forty: five hundred and forty.
4. What comes out is the list for the bank: one line for each shop, with its sum.
5. The job takes the payments of a full day together.
6. Such a job is called a batch job.
7. That night, it had nine hundred and sixty thousand payments, of four thousand eight hundred shops.

### 6. Part one: check each payment

**Picture:** The stage. In the middle one worker as a small person at a desk, on it a magnifying glass. One line comes from the file: pay-3,rosa,40. Beside the desk a shelf “old cases of fraud”, a long row of cards; the line goes past the cards, a stopwatch “10 ms”, then a green tick, and 40 goes to the sum of Rosa. At “stolen card”, one old case is large for a moment: a card with a mask. Then the calculation, one line at a time: 100 checks = 1 second; 6,000 checks = 1 minute; 960,000 / 6,000 = 160 minutes. THE TIME BAR, under the stage and at this place until the end: it begins at 1:00 and has a mark “bank closes 3:00”; the first piece, blue, “checks 160”, ends at 3:40.

1. The job has two parts. Part one is a check: is this payment fraud?
2. Fraud is, for example, when somebody pays with a stolen card.
3. The program compares the payment with many old cases. This is ten milliseconds of calculation.
4. If all is well, it adds the payment to the sum of its shop.
5. One hundred checks take one second. So six thousand checks take one minute.
6. Nine hundred and sixty thousand checks take one hundred and sixty minutes.

### 7. Part two: a report for each shop

**Picture:** The stage. The list with the sums is ready. One shop, Rosa: her sum 540 goes into a report, one page with a table and a small picture. At “only with these reports”, the list and a stack of reports lie side by side before the bank, with a clip around both. Then one report with a stopwatch “1 s”. Then 60 reports as a stack, “1 minute”. 4,800 / 60 = 80 minutes. The time bar gets its second piece, lilac, “reports 80”: together 240 minutes, from 1:00 to 5:00, red behind the mark 3:00. At “last year”, a second, grey time bar above it: 80 + 40, from 1:00 to 3:00, exactly at the mark, “last year: half as many”.

1. Part two makes a report for each shop from its sum, with tables and pictures.
2. The bank takes the list only with these reports. One report is one second of calculation.
3. So one minute makes sixty reports, and four thousand eight hundred take eighty minutes.
4. Now add both parts: one hundred and sixty plus eighty is two hundred and forty minutes.
5. This is four hours: from one to five.
6. Last year, Fernpay had half as many payments and shops. So the list was ready at three.

### 8. One worker fills one core

**Picture:** A very small program in an editor: a loop, “for each line: check(line)”. Beside it one core as a round place with a small worker on it: line 1, line 2, line 3, one after the other. At the name, the label “worker”, and small under it “in code: thread”. Then the machine with four places: one worker sits on core 1, the three others stay empty, grey. At “second worker”, a second person sits down on core 2, and it turns on. Last, two machines: a small one with one place and one worker, and a large one with four places and the same one worker; then the line of code “start a worker” lights up, and a second worker comes out of it.

1. Who does this work? Look at a small program with one loop: check line one, then line two.
2. It does one thing after the other. We call this a worker. In code, it is often called a thread.
3. One worker fills only one core. If the machine has four cores, three of them have no work.
4. Start a second worker, and a second core gets work.
5. So a bigger machine gives you more cores. But only the code can start more workers.

### 9. Who does which part?

**Picture:** The editor with the code of the job, two blocks (short, made for the film): part 2 at the bottom, “workers = cores”; part 1 at the top, “workers = 1”. First part 2 on the stage: the list of shops, four workers on four cores, each takes the next shop, four reports grow at the same time, green. Then part 1: one worker walks along the file from the top, the three other places are empty. At “why only one?”, a calendar page “the first day of Fernpay”, a short file “1,000 payments”, the calculation 1,000 x 10 ms = 10 s, a green tick from that day.

1. Alice opens the code. Part two has a list of all shops.
2. Each worker takes the next shop, and there are as many workers as cores: here four.
3. But in part one, a single worker goes through the file, from the first line to the last.
4. Why only one? When this code was new, Fernpay had a thousand payments in a day.
5. A thousand checks take ten seconds.

### 10. One hundred and eighty

**Picture:** The stage with the time bar. The bar of the old machine, 160 + 80, above. Under it the new one: the blue piece 160 stays, with one worker over it; the lilac piece gets cut into four rows of 20, so it ends at 4:00. The calculation: 80 / 4 = 20; 160 + 20 = 180. Both bars begin at 1:00, one true scale, the mark 3:00 runs through both, red. Then a console “a small night on the rented machine”, and the left half of the table of `night.log` (the middle of the runs), line for line: 1 worker: checks 10.2, reports 5.0, together 15.2; 4 workers: 10.8, 1.9, 12.8; the two numbers of the checks light up, nearly the same. Under the table a small sign “each number: the middle of 7 runs”.

1. Now calculate the night. Part one has one worker, so its time stays: one hundred and sixty.
2. Part two has four workers. Eighty divided by four is twenty.
3. One hundred and sixty plus twenty is one hundred and eighty minutes: three hours.
4. On the new machine, Alice plays a small night with a real file. One worker needs fifteen seconds.
5. With four workers for the reports, it takes about thirteen. The checks still need eleven of them.

### 11. And with sixteen cores?

**Picture:** The stage. A machine with 16 places; in part 1 one of them is busy. The time bar: 160 + 5, ends at 3:45, still behind the mark 3:00, red. Then a bill, three rows, each with small coins: 1 core x 4 hours x 5 cents = 20 cents; 4 cores x 3 hours = 60 cents; 16 cores x 5 cents = 80 cents an hour, x 2.75 hours = 2.20 dollars. Beside each row its end: 5:00, 4:00, 3:45.

1. Does a machine with sixteen cores help? Calculate before you pay.
2. Eighty divided by sixteen is five. So the job takes one hundred and sixty-five minutes.
3. It ends at a quarter to four, and the bank is closed.
4. Say that one core costs five cents for an hour.
5. One core for four hours: twenty cents. Four cores for three hours: sixty cents.
6. Sixteen cores, eighty cents an hour, for two hours and three quarters: two dollars and twenty.

### 12. The floor

**Picture:** A graph: below the number of cores 1, 4, 16, 1,000, at the side the minutes. The points 240, 180, 165, 160 come one after the other, and the line gets flat. Under it a thick floor at 160, blue; the points never go through it. At “serial part”, the blue piece of the time bar gets its name. At “Amdahl’s law”, the name stands over the floor. Then the calculation: 240 / 160 = 1.5, and a speed sign “1.5 x, and never more”.

1. Now take a thousand cores for the reports. Part two is nearly gone.
2. But part one still needs one hundred and sixty minutes. This is the floor of the job.
3. A part that only one worker does is called the serial part.
4. The rule is called Amdahl’s law: the serial part limits the gain from more workers.
5. Two hundred and forty divided by one hundred and sixty is one and a half.
6. So more cores never make this job more than one and a half times as fast.

### 13. Can we cut this part?

**Picture:** Two small files beside each other. Left the payments: line 1 and line 2, each with its own magnifying glass and the shelf of old cases; no arrow between the lines; two workers check them at the same time, green. Right “a bank account”: line 1: + 100, balance 100; line 2: - 30, balance 70: an arrow goes from the balance of line 1 to line 2; the second worker stands before line 2 and waits, amber. Last, the lines of the payments mix, and each gets its tick.

1. So Alice must change part one. Can two workers do it together?
2. She asks one question: does line two need the answer of line one?
3. A check needs only its own payment, and the old cases. So here the answer is no.
4. Another example is a bank account. Each line shows the balance: the money that is there now.
5. The balance of line two needs the balance of line one. So a second worker must wait.
6. In our file, any worker can check any payment, in any order.

### 14. Cut the file

**Picture:** The stage: the long file, “24 million characters”, and three cuts make four pieces, at 6, 12 and 18 million; each piece goes to one worker on one core. Then close: the small file as ONE row of characters, with the numbers 0 to 54 under it (`demos.log`, cut 2): the cut stands between position 26 and 27, in the middle of pay-2,adam,20: left “pay-2,adam,2”, right “0”. Red: worker 1 says 2, worker 2 finds a lonely 0. Then the rule as a sign, blue: “A line belongs to the piece where it begins”. Worker 1 reads over the cut to the end of the line: 20. Worker 2 jumps over the 0 and begins at pay-3. All four lines green, each with one head.

1. So she cuts the file into four pieces, one for each worker.
2. She cuts after each six million characters. But such a cut can hit the middle of a line.
3. Cut our small file in two. Adam gets twenty dollars. The cut comes between the two and the zero.
4. Worker one reads two dollars, and worker two finds only a zero.
5. So they need a rule: a line belongs to the piece where it begins.
6. Worker one reads its last line to the end, also behind the cut.
7. Worker two begins with the next line. So each line is read once.

### 15. One sum, two workers

**Picture:** Piece 1 with a payment of Rosa over 20, piece 2 with one over 30. In the middle one card “Rosa: 100”. Both workers read it: each has a small note “100” in the hand. Worker 1 writes 120 on the card. Worker 2 calculates on the old note, 100 + 30, and writes 130 over it. Beside it “right: 150”, and the 20 falls down, red. A small console “a test: two workers, one sum” (`demos.log`, same, run 1): “2,000,000 added, 1,739,955 there”. Then the cure: two cards, “Rosa, worker 1: 100 + 20 = 120” and “Rosa, worker 2: 30”; at the end one worker adds them, green: 120 + 30 = 150. A stopwatch: “all shops: under 1 millisecond”.

1. One more trap. Rosa has payments in two pieces, so two workers add to her sum.
2. Say that the sum is one hundred. Worker one reads it, and wants to add twenty.
3. At the same moment, worker two reads one hundred too, and wants to add thirty.
4. Worker one writes one hundred and twenty. Then worker two writes one hundred and thirty.
5. Right is one hundred and fifty. Twenty dollars are lost, and no error comes.
6. So each worker keeps its own sums. At the end, one worker adds them all.
7. This last sum is a serial part again. But it takes less than a millisecond.

### 16. One hour

**Picture:** The stage: four workers on four cores, each with its piece; the four pieces get shorter at the same time. The time bar: the blue piece is cut into four rows of 40, then the lilac one into four rows of 20: the end at 2:00, before the mark 3:00, green, with the small sign “calculated, with four full cores”. 160 / 4 = 40; 40 + 20 = 60. Then the console “a small night on the rented machine”, the same table of `night.log`, now with its right half, the line of 4 workers: 4.1, 1.9, 6.2, and beside it the 12.8 of before. Under the table again the small sign “each number: the middle of 7 runs”. At “not a third”, two cores that stand on one base, and both get slower. Beside them the screen with the four cores (`night 4 4`, seconds 2 to 6): all four lines are high. At “thirty to forty minutes more”, the time bar gets a dashed piece from 2:00 to 2:40, with a small mark at 2:30, “with the measured speed”, still before the mark 3:00. At “the same sum”, two lists of sums side by side, equal, a tick. Last, the new floor as a thin line right at the bottom: “the last sum: under 1 ms”.

1. Now four workers check: one hundred and sixty divided by four is forty.
2. Then four workers make the reports: twenty minutes, as before.
3. Forty plus twenty is sixty minutes: one hour.
4. Alice plays the small night again. Before, it took about thirteen seconds. Now it takes six.
5. This is half, and not a third as calculated. The cores of one machine can slow each other.
6. So the real night can need thirty to forty minutes more. But each shop has the same sum.
7. Is there still a floor? Yes: the one last sum, under a millisecond.

### 17. The same money

**Picture:** The bill again with its three rows, grey. A new row, green: 4 cores x 1 hour x 5 cents = 20 cents, with the sign “calculated, with four full cores”, and beside it the first row: 1 core x 4 hours = 20 cents, an equal sign between them. Then the work as a field of 240 small squares, one for each minute of one core: first in one row of 240, then as four rows of 60: the same number of squares. At “wait”, the old night with four cores: the rows of core 2 to 4 are empty squares, red, “paid and empty”. At “you need both”, the cut file before a machine with one core: still 240. Last, two cards in order: 1 “cut the job”, 2 “rent the cores”.

1. What does the calculated hour cost? Four cores, five cents each: twenty cents.
2. This is the same price as four hours on the old machine.
3. The work did not get smaller: one core alone still needs four hours.
4. But now four cores do it together, and no core waits while you pay for it.
5. You need both: a job that is cut, and the cores for it.

### 18. Up or out

**Picture:** A calendar goes forward: “one day”. The file gets four times as long, “3,840,000 payments”; the time bar with 4 cores ends at 5:00 again. Then two ways. Upper way: the machine grows, 16 places in one house, the name “scale up”. Lower way: three more machines come, 4 x 4 places, lines of a network between them, the name “scale out”. Both time bars: 1:00 to 2:00. Then the price of each: up: a wall “no larger machine”, and one plug for all 16; the plug goes out, all dark. Out: the network lines blue, one of the four machines goes dark, the three others stay on.

1. One day, Fernpay has four times as many payments and shops. Then four cores need four hours again.
2. The job is cut, so sixteen cores make it one hour. You can get them in two ways.
3. Take one machine with sixteen cores. To take a bigger machine is called scale up.
4. Or take four machines with four cores each. To take more machines is called scale out.
5. Up is simple, and the program stays the same. But one day, no larger machine exists.
6. And if it stops, everything stops.
7. Out can grow further. But now you need a network, and a job that can live with a lost machine.

### 19. One disk for all, or nothing

**Picture:** Four machines; at the names, a blue frame around all, “cluster”, and a label “node” at each one. Way one: one disk below, four lines go to it; pieces flow; the disk gets a queue of four requests, amber; name “shared disk”. Way two: each node has its own disk, with names of shops: node 1: Adam, Ben; node 2: Cleo, Eli; node 3: Rosa, Dan; node 4: Ana, Max; the lines between the disks are gone; name “shared nothing”. At “somebody must know”, a small table “Rosa = node 3”. At “very large shop”, one shop fills the full disk of node 2, its bar is long, the three others are ready and wait.

1. Four machines that do one job together are called a cluster. Each machine is a node.
2. Where is the file now? One way: all nodes read from one disk, over a network.
3. This is called shared disk. Each node can take any piece. But all wait for the same disk.
4. Another way: each node has a disk of its own, with its own shops. This is called shared nothing.
5. Here, no node waits for another disk. But a program must know which node has Rosa.
6. And if one shop is very large, its node needs longer, and the others wait.

### 20. The sums must meet

**Picture:** The four nodes, now with pieces that are cut by lines. A payment of Rosa on node 1 and one on node 3: two sums of Rosa, 500 and 40. Each node gets a small sign with the shops that it finishes, Rosa at node 3, as in step 19; the 500 goes from node 1 over the network to node 3: 540. Then all arrows between four nodes, three from each one. Then a ring with 64 nodes, one node with its 63 arrows, blue. Then a console “a simulation: a quicker job on many machines” (`demos.log`, ScalingDemo, shortened to the lines 1, 4, 16, 48, 64): 1025.0; 280.3; 99.7; 73.7; 76.2. A graph beside it goes down and then up; the point 64 red.

1. Say that the pieces are cut by lines, and not by shop. Then Rosa has payments on two nodes.
2. Each node finishes the sums of some shops. So each node sends sums to each other node.
3. With four nodes, each one talks to three others. With sixty-four, it talks to sixty-three.
4. Alice simulates this for a quicker job. It only adds up a million payments, with no check.
5. Four nodes need two hundred and eighty milliseconds. Forty-eight nodes need seventy-four.
6. And sixty-four nodes need seventy-six. More machines, and the job is slower.

### 21. Why more is slower

**Picture:** Two columns, 48 nodes and 64 nodes, each with three blocks of one true scale: the work, blue, the talks, amber, and “start, end, sums: about 29”, grey. Each block has its exact value, and under each column stands the sum, as in step 20: 20.8 + 23.5 + 29.4 = 73.7 and 15.6 + 31.5 + 29.1 = 76.2. Work: 1,000 / 48 = 20.8 ms; 1,000 / 64 = 15.6 ms. Talks: 47 x 0.5 = 23.5 ms; 63 x 0.5 = 31.5 ms. At “five less”, the blue block gets shorter by 5; at “eight more”, the amber one gets longer by 8. Then two lines over the number of nodes: work goes down and gets flat, talks go straight up; where they cross, a circle. Last, a dashed circle at another place, “your system: ?”.

1. In this simulation, one talk takes half a millisecond, and a node does one after the other.
2. With forty-eight nodes, this makes about twenty-four milliseconds. With sixty-four, thirty-two.
3. This is eight milliseconds more. The start and the end take the same time in both.
4. And its work? It goes from twenty-one milliseconds to sixteen. This is only five less.
5. So the work gets smaller with each cut, but the talk grows with each new node.
6. These times are rules of the simulation. In real life, you must measure.

### 22. A node stops in the night

**Picture:** The four nodes at work, a clock 1:30. Node 3 goes dark, red; three quarters of its piece were done, and all of it turns grey. Node 1 finished its own piece at 1:40 and takes piece 3. Two ways in a small console “a test with a small file” (`demos.log`, stop): “half sums” = the sums of a piece that is not ready; half sums kept: 1060 lines counted, 45 of 48 shops have a wrong sum, red; half sums thrown away: 960 lines counted, 0 of 48, green. The half sums that node 3 has sent fly into a bin. Then four ticks, one for each piece, and only after the fourth one the list goes to the bank, with its number “list number 61”; the same list comes a second time, and the bank says “I have it”.

1. What if a machine stops? At half past one, node three is gone.
2. This is a fault, and a cluster can live with it. Another node reads piece three again.
3. But maybe node three already sent a part of its sums. If they stay, these lines count two times.
4. In a test with a small file, this makes the sum wrong for forty-five of forty-eight shops.
5. So the sums of a piece that is not ready are thrown away. Only a full piece counts, one time.
6. The bank gets the list when all is ready. The list has its own number, so the bank pays once.

### 23. The data must stay

**Picture:** Node 3 dark, and its disk dark with it, piece 3 inside: a question mark. Then a sign “rented by the hour”, the machine goes back, and its disk is emptied. Then the cut between two rows: above “machines that calculate” (nodes with cores), below “machines that keep the data”, blue line between them; the name “storage apart from compute”. The storage: three small buildings, two copies in each, six green discs. One building goes dark: four discs stay green, and a write still gets its tick (`demos.log`, QuorumDemo, “zone a fails: alive 4, writes yes, reads yes”). Last, a line brings piece 3 from the storage up through the network to node 1.

1. But where is piece three now? It was on the disk of node three.
2. In the cloud, you rent machines by the hour. Often, the disk of a machine is gone when it stops.
3. So many systems keep these two apart: some machines calculate, and others only keep the data.
4. To calculate is also called to compute. So this is called storage apart from compute.
5. One real database keeps six copies in three buildings. If one building is gone, four are left.
6. And it can still read and write. So node one can read piece three again.
7. The price: now each read goes through the network, as with the shared disk.

### 24. One map

**Picture:** All parts at their places of the stage, drawn one after the other at their words: below the storage with its copies, on it the file; the cuts with the rule “a line belongs to the piece where it begins”; four workers on four cores, each with own sums; the one last sum, a narrow gate; the reports, again four workers; the list and the reports in one clip, and the bank with its clock. Under it the time bar 40 + 20. At the last sentence, a small sign at each place: “how many workers? how long?”: 4 and 40 min, 1 and under 1 ms, 4 and 20 min.

1. Look at the full job on one map. The file lies on the storage, with copies.
2. It is cut into pieces, and each line belongs to one piece.
3. Each worker checks its piece on a core of its own, and keeps its own sums.
4. One worker adds them. Then all workers make reports. The bank gets sums and reports.
5. At each place, ask two things: how many workers, and how long?

### 25. When one machine is enough

**Picture:** Three cards. Card 1: Fernpay today: one machine with four cores, the time bar 1:00 to 2:00; then the same with a stop at 1:15: a line from the storage to a new machine, a new start, and the end “2:15 to 2:53”, before the mark 3:00, green. Card 2: a job with no check, one worker, console “only read and add” (`boxes.log`, box 8, line 1): under 1 second, green. Card 3, with the sign “simulation, numbers already in memory”: one payment, the loop 1 x and a node 10 x, which has a small stack “more programs”; then 16 nodes with amber arrows between them, “talks”; then two bars of one true scale: one good loop on one core 100.0 ms, 16 nodes 99.7 ms. Last, three stairs: one good worker, more cores, more machines; a person stands on the first one.

1. Does Alice need a cluster today? No. One machine with four cores is enough.
2. If it stops at a quarter past one, a new one reads the file from the storage, and begins again.
3. Some jobs need only one worker. Without the check, one worker adds all payments in under a second.
4. In the simulation, one payment on a node needs ten times longer: it goes through more programs.
5. The nodes also talk. So one good loop on one core was as quick as sixteen nodes.
6. First make one worker good, and measure it. Then take more cores, and then more machines.

### 26. Dos and don’ts

**Picture:** Two cards, “Do” in green and “Do not” in red. Three rows each, a small picture at each row: a stopwatch at each of two parts; the floor at 160; two lists with an equal sign; a large machine with one worker and empty chairs; two hands that write on one card; a ring of nodes full of arrows. Each row comes at its sentence.

1. Do measure the time of each part, because the total does not show who waits.
2. Do calculate the floor before you pay, because more cores never get under it.
3. Do compare the new result with the old one, because a wrong cut gives no error.
4. Do not rent more cores for a part with one worker, because they only wait.
5. Do not let two workers change one sum, because one of them can lose its work.
6. And do not take many machines without a need, because each one must talk, and can stop.

### 27. The next night, and your turn

**Picture:** The screen of the opening again, “Payouts of the night”: start 1:00, end “2:00 to 2:40”, “bank: received”, green; the four lines of the cores full. The motorway with eight gates for one moment. Then a new graph on the screen of Alice: the minutes of each night, two colours for the two parts; in the last night, the blue part is much longer than before, and a bell rings. No line with a number. Then a sheet for the viewer, “my program”: three rows “part, time, workers”; the longest row with a 1 lights up; the question “does line 2 need the answer of line 1?”; last, the row is cut in two, with two stopwatches.

1. The next night, the job starts at one again, on the machine with four cores.
2. All four cores are full. Before three, the bank has the list, and the shops get their money.
3. A new graph shows the minutes of each part. If one gets much longer, it calls Alice.
4. Now it is your turn. Take one program that runs for a long time.
5. Write down the time of each part, and how many workers it has.
6. Then take the longest part with one worker. Does line two need the answer of line one?
7. If not, cut it into two, and compare the time and the result.
