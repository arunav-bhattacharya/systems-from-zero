# Promises of memory: storyboard

**Claim:** The kernel promises more memory than a program can get. When a promise cannot be kept, it ends the largest program with no warning, and only the number 137 stays.

**The idea:** A night job is gone at two o'clock, and its log stops in the middle of a line. The airline with 110 tickets for 100 seats shows one time, in steps 3 and 4, a promise, a gate, and somebody who must stay. Then the film takes the number 137 apart and builds the promise: addresses, pages, fork with copy-on-write, a file in memory, overcommit. In a small container the promise cannot be kept, and the largest program must leave. At the end, Zoe calculates the night: 1,095 MB in a container of 1,024.

| Real thing | In the story |
|---|---|
| A promise of memory | A ticket |
| A page that is touched | A person at the gate |
| The memory of the computer | The seats |
| The OOM killer | The staff at the gate |

## Where the comparison stops

1. A real airline asks who wants to stay, and pays for it. The staff of this story choose by luggage, because the kernel chooses by size, and asks nobody.
2. Poster.java is a small program of the lab: 200 KB for a small photo in the heap, and 128 KB for its place on the poster outside the heap. The outputs are real runs in Docker on Linux with 16 GB.
3. The times of step 7 are from a computer in the cloud. On a test Mac, the copy took 24 to 28 ms, and fork about 1 ms.
4. Java with -Xmx800m shows 773 MB, because one small part of the heap is always kept empty.
5. The photo at which the job ends changes a little in each run.
6. A kernel with the setting overcommit_memory = 1 says yes to 100 GB too. With 2, it gives no more promises than it can keep.
7. The OOM killer chooses by size, and a setting for each program (oom_score_adj) can change the choice.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The number 137 |  | 42 s |
| 2 | A line with no end |  | 28 s |
| 3 | More tickets than seats |  | 19 s |
| 4 | One day, all of them come |  | 22 s |
| 5 | Take the number apart |  | 34 s |
| 6 | A promise of memory |  | 34 s |
| 7 | A copy in four milliseconds |  | 26 s |
| 8 | Nobody copied |  | 27 s |
| 9 | Count the real memory |  | 23 s |
| 10 | A file can be a promise too |  | 29 s |
| 11 | More promises than memory |  | 31 s |
| 12 | A limit for one container |  | 29 s |
| 13 | Why is no error there? |  | 29 s |
| 14 | Who must leave? |  | 30 s |
| 15 | Two limits of a Java program |  | 37 s |
| 16 | The graph is calm |  | 29 s |
| 17 | Calculate the night |  | 31 s |
| 18 | The lost lines |  | 29 s |
| 19 | Enough room |  | 24 s |
| 20 | From yes to 137 |  | 25 s |
| 21 | When is this right? |  | 26 s |
| 22 | Dos and don’ts |  | 37 s |
| 23 | Two o’clock again, and your turn |  | 18 s |

Total: about 10:58.

### 1. The number 137

**Picture:** Zoe at home at night, beside a dark window. On her laptop: the poster job is gone, the log stops in the middle of a line, and the number 137. Behind the scene: a lift from the front with open doors and a sign “1,000 kg”. Four people stand inside, the sign is red, and the largest one is red. At the title the largest one takes a second lift, and both signs are green.

1. It is night, and Zoe is at home. At two, a job makes a poster of all photos of today.
2. But then the job is gone. No poster is there, and no error.
3. The log stops in the middle of a line. The only trace is a number: one hundred and thirty-seven.
4. The job got a promise of more memory than it was allowed to use.
5. Then its limit was full, and the largest program had to leave, with no warning.
6. The topic is promises of memory: how a computer makes them, and how it breaks them.
7. In this video, you read this number, and you say who must leave when the memory is full.

### 2. A line with no end

**Picture:** Zoe, a round portrait. The end of the log: resizing photo 1692, 1693, and then “resizing photo ” with no number. Two rows: the test with 10 photos: ready. The night with 2,400 photos: gone.

1. Zoe is a developer at Snapbook, a shop for photo books. She looks at the last line of the log.
2. Each line has the number of a photo. In the last one, this number is missing.
3. When its place for objects is full, Java writes an error with the line of code.
4. This log has no error.
5. In the test, all is well. But it has ten photos, and the night has two thousand four hundred.

### 3. More tickets than seats

**Picture:** A plane with 100 seats. The airline sells 110 tickets. On most days, ten people do not come, and each person at the gate gets a seat.

1. Think of an airline. It sells one hundred and ten tickets for a plane with one hundred seats.
2. This is no mistake. On most days, ten people do not come, and all others get a seat.
3. So a ticket is only a promise, and at the sale nobody sees a problem.

### 4. One day, all of them come

**Picture:** The same gate. 110 people come. Ten too many. In this story, the staff choose the person with the most luggage. This person stays, and the plane leaves.

1. But one day, all of them come. Now ten people too many stand at the gate.
2. The plane cannot grow. So somebody must stay here, and the staff at the gate decide.
3. In this story, they choose the people with the most luggage.
4. These people did nothing wrong, and nobody asked them. The promise was too large.

### 5. Take the number apart

**Picture:** 137 = 128 + 9. The sign 9 KILL. The terminal: docker inspect says 137 true.

1. When a signal ends a program, the status is one hundred and twenty-eight plus its number.
2. So one hundred and thirty-seven is one hundred and twenty-eight plus nine.
3. Nine is the signal KILL. No program can stop it, and no program even sees it.
4. Zoe asks Docker, the tool that runs the job in a closed package, a container.
5. It says one hundred and thirty-seven, and true at the word OOM. This is short for out of memory.
6. So the memory was full, and somebody sent a nine. Who was it?

### 6. A promise of memory

**Picture:** A program asks for memory and gets four addresses, all empty. Below: pages of 4 KB. It touches one: a real page comes. Two numbers: promised 4 pages, touched 1 page.

1. When a program asks for memory, it gets addresses. Behind them, no real memory is there yet.
2. Memory comes in small pieces of four kilobytes. One piece is called a page.
3. At the first touch of a page, the program waits for a moment, and it gets a real one.
4. The kernel gives it. The kernel is the core of the system, and it owns all memory.
5. So two numbers are important: the promised memory, and the touched memory.
6. The promise is the ticket. The touch is the person at the gate.

### 7. A copy in four milliseconds

**Picture:** A program with 512 MB. Two bars on one scale: to copy the memory 194 ms, fork 4 ms. A question mark.

1. Linux makes such promises in many places. The first one is fork: a program makes a copy of itself.
2. Zoe takes a program with five hundred and twelve megabytes.
3. To copy this memory byte by byte takes nearly two hundred milliseconds.
4. Now she copies the whole program with fork. The copy is there after four milliseconds.
5. And the copy can read all of the memory. How is this possible?

### 8. Nobody copied

**Picture:** Two programs, one row of pages. Lines from both to the same pages. A small sign on each page: ask first. The copy writes into page 3: only page 3 is there two times.

1. Nobody copied the memory. Both programs look at the same pages.
2. The kernel only puts a note on each page: do not write here, ask me first.
3. As long as both only read, one set of pages is enough for two.
4. Now the copy writes one letter into page three. The kernel copies this one page, and no other.
5. So only a changed page is there two times. This is called copy-on-write.

### 9. Count the real memory

**Picture:** Bars: after fork shared 512. After the writes: shared 384, own 128 for each of the two. The sum: 640 and not 1,024.

1. Zoe counts. After fork, all five hundred and twelve megabytes are shared.
2. The copy writes into each fourth page. Now one hundred and twenty-eight megabytes are its own.
3. So both together use six hundred and forty megabytes, and not one thousand and twenty-four.
4. But the promise is larger. If one of them writes into each page, both together need it all.

### 10. A file can be a promise too

**Picture:** A file of 256 MB on the disk. mmap: a row of empty places in the program. Touch: the pages come in. The numbers: 33 MB, 33 MB, 289 MB.

1. A file can be such a promise too. A program says: show me this file as memory.
2. It has two hundred and fifty-six megabytes. The answer comes at once, and memory is still empty.
3. Then the program touches each page, and now the pages of the file come in.
4. This is called mmap. Some databases read their large files in this way.
5. The kernel can take such a page back when nobody changed it, because the file still has it.

### 11. More promises than memory

**Picture:** A computer with 16 GB. Program 1 asks for 12 GB: yes. Program 2 asks for 12 GB: yes. A bar with 24 over the line of 16. Then 100 GB: no.

1. How many promises does the kernel give? Zoe tests it on a computer with sixteen gigabytes.
2. One program asks for twelve gigabytes. The answer is yes.
3. A second one asks for twelve too, and the answer is yes again. Now twenty-four are promised.
4. This is called overcommit: more promises than memory.
5. It mostly goes well, because most programs touch only a part of their memory.
6. For one hundred gigabytes in one piece, the kernel says no. Some computers say yes even to this.

### 12. A limit for one container

**Picture:** A container with a limit of 256 MB. promise asks for 4 GB: yes. It touches 64, 128, 192. Then: Killed. Status 137.

1. The poster job has a container of its own. With no limit, it can use up the whole computer.
2. So a container gets a limit. Zoe tests a small one: two hundred and fifty-six megabytes.
3. A program in it asks for four gigabytes. The answer is yes, because a promise is cheap.
4. It touches pages: sixty-four, one hundred and twenty-eight, one hundred and ninety-two megabytes.
5. And then comes one word: killed. The status is one hundred and thirty-seven.

### 13. Why is no error there?

**Picture:** Two moments in time. Moment 1: “4 GB, please” - “Yes”. Moment 2: a line of code writes into a page; the limit is full. No way for an answer. The kernel looks for free pages, finds too few, and sends 9.

1. Why does the program get no error?
2. When it asked for the memory, all was well, and the answer was yes.
3. Later, it only writes a number into a page. To such a line of code, nobody can say no.
4. The limit is full, and a page is needed now. First, the kernel takes back pages of unchanged files.
5. If this is not enough, it must end a program. This part of the kernel is called the OOM killer.

### 14. Who must leave?

**Picture:** One container of 256 MB, two programs. The large one: 160 MB, it sleeps. The small one grows to 64, 128. The large one gets the 9. The small one ends with 0.

1. Whom does it choose? Zoe starts two programs in one container.
2. The large one has one hundred and sixty megabytes. It sleeps, and it asks for nothing.
3. Then a small one starts. It touches page after page, up to one hundred and twenty-eight megabytes.
4. Together, this is too much. The large one gets the nine, and the small one ends with zero.
5. So the kernel looks at the size, and not at who asked last. Often, your service is the largest.

### 15. Two limits of a Java program

**Picture:** Two containers of 256 MB with the same program. Left: heap 121 MB, full first: OutOfMemoryError with a line of code, status 1. Right: heap up to 989 MB, the container is full first: no error, 137.

1. Java has a limit of its own, for its heap. This is the place for the objects of a program.
2. So a Java program in a container has two limits, and each one ends it in another way.
3. Zoe takes a program that only collects memory, in the container with the small limit.
4. First, its heap is small, and it is full first. Java writes an error, and the status is one.
5. Then the heap may grow to one gigabyte. Now the container is full first.
6. No error comes, only one hundred and thirty-seven. This is the night of the poster.

### 16. The graph is calm

**Picture:** The graph of the heap: 111, 181, 312, 325, 449 of 773. Calm. Then the second line: the full process: 244, 433, 551, 759, 879. The line of the limit at 1,024.

1. The poster has a container with one thousand and twenty-four megabytes. The heap may take most.
2. The graph of its heap is calm. At photo two thousand, four hundred and forty-nine are in use.
3. But the library for the poster takes its memory outside the heap, and the graph does not show it.
4. The full process has eight hundred and seventy-nine megabytes at the same photo.
5. Before the last photo, the container is full, and the kernel ends the job.

### 17. Calculate the night

**Picture:** A bar from three parts: 544 heap in use (photos and old data), 300 poster outside the heap, 251 Java itself and free room. Sum 1,095. The line of the limit: 1,024.

1. How much does the whole night need? Zoe gives the job a larger container, and measures it.
2. The heap uses five hundred and forty-four megabytes: the photos, and old data.
3. The poster outside the heap takes three hundred.
4. Java itself, and the free room of its heap, take two hundred and fifty-one.
5. Together, this is one thousand and ninety-five. The limit was one thousand and twenty-four.
6. And the test with ten photos needs about one hundred. So it was always green.

### 18. The lost lines

**Picture:** The job with a box “8 KB”. Lines fall into the box. A full box goes to the log. The last box is half full when the 9 comes: it is gone. The log: 1,693. The job: after 2,000.

1. One question is left: why does the log stop in the middle of a line?
2. The job does not write each line at once. It collects them, and writes blocks of eight kilobytes.
3. The end of a block can be in the middle of a line.
4. The next block was not full when the nine came, so its lines are lost.
5. The job was at about photo two thousand. The log ends at sixteen hundred and ninety-three.

### 19. Enough room

**Picture:** The container: 1,536 MB. The bar of 1,095 fits, with room. The terminal: poster is ready, 2400 photos, 0 false. Two graphs: the heap and the full process.

1. Now Zoe gives the container one and a half gigabytes: the full need, and some room.
2. She starts the night again. All photos are on the poster, and the status is zero.
3. Another cure is to need less: the job can make the poster in parts, with fewer photos in memory.
4. And Zoe adds a second graph: the memory of the full process, beside the heap.

### 20. From yes to 137

**Picture:** The whole way in one row: ask - yes - touch - the count goes up - the limit - take pages back - the largest one gets a 9 - 137.

1. Look at the whole way again.
2. The program asks for memory, and the kernel says yes. This is only a promise.
3. The program touches the pages, and the count of its container goes up.
4. At the limit, the kernel takes back what it can. Then the largest program gets a nine.
5. The program can say nothing. Only the number one hundred and thirty-seven stays.

### 21. When is this right?

**Picture:** Three rows: a job that anybody can start again: right. A database: bad, give it enough room. A program that needs more and more: repair it.

1. Is such a hard end always bad? No. It keeps all other programs on the computer alive.
2. It is right for a program that anybody can start again, and that loses nothing.
3. For a database, it is a bad end. So give it enough room, and a container of its own.
4. And some programs take more and more memory, and never give it back. More room only moves the end.

### 22. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do look at the exit status, because the log of the program cannot tell you.
2. Do measure the full process with the real work of the night, because the heap is only a part.
3. Do make the container larger than the full process, because the next night can have more photos.
4. Do not answer a kill with a larger heap, because then the container can be full even earlier.
5. Do not test only with ten photos, because a small test never comes near the limit.
6. And do not trust a yes to a request for memory, because it is only a promise.

### 23. Two o’clock again, and your turn

**Picture:** Zoe at night. The poster is ready, status 0. Your turn: docker inspect on a container of your own. Three numbers: the heap, the full process, the limit.

1. It is two o’clock again. The job ends with zero, and the poster is ready.
2. Now it is your turn. Take one container of your own, and look at its last status.
3. Then compare three numbers: the heap, the full process, and the limit of the container.
