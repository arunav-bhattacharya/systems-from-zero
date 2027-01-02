# Notes: found-04 "Describing load: the home timeline"

Film: "One post, three million copies", 25 steps. Page: `brief/gen/found04.py`, 7 parts. Person: David (picture `cu8-campus`). Developer: Emma.

## The hard questions of this lesson

| Question | Answer |
|---|---|
| Why did David wait today and not each day? | The singer came to Postly last week, and today came the first photo. Before, no account was so large (7.3) |
| Is one queue for all copies real? | Yes, a pool of servers that takes the oldest job first. The other choices are in step 17: more servers, a second queue |
| Is 10,000 copies in a second real? | One server here makes 2,500. PostgreSQL saved 3,000 to 3,600 single copies in a second in our run. One large statement is much quicker, see limit 4 and "deeper" of the page |
| Why not only "small posts first"? | David is quick then, and the work stays: 3,000,000 copies, and the last fan waits 500 seconds |
| Who counts the fans after the cure? | The program asks for the followers of the author when a post comes in |
| Does the average show the singer? | No: 3,000,000 / 20,000,000 = 0.15, so 200 becomes 200.15 |
| What does the cure cost? | One more lookup for each large account, two ways in the code, a hot row |

## What changed against the story
- All numbers belong to one app now: 20 million people, 20 posts and 2,000 reads in a second, 200 followers on average. So each sum is easy, and no second, larger app is needed.
- New demo `CopyQueueDemo` (labs/sim, package `sfz.found.l04.demo`): the noon with one queue, ten times the servers, small posts first, and the hybrid; and the evening and the peak.
- New steps: size (20 texts against 20 photos), the peak of New Year, and the two other ideas (more servers, a second queue), because a viewer asks for them.
- The account that follows 8,000 people is a small text on the page (part 6), and not in the film: it is the other end of the problem, and the film has eight new words without it.

## For the drawer: the state after each step

| Step | Clock | Posts in a second | Copies in a second | Copies that wait | Design |
|---|---|---|---|---|---|
| 1, 2 | 12:00 to 12:05 | - | 10,000 | 3,000,000 and 5 | copy all |
| 5 to 8 | none: the sheet of the load | 20 | - | - | - |
| 9 to 11 | none (the example: 12:01 Ana, 12:03 Ben) | 20 | 0 | 0 | collect |
| 12, 13 | none | 20 | 4,000 | 0 | copy all |
| 14 | a day: average, evening, 31 December midnight; last, six servers with 15,000 | 20, 40, 60 | 4,000, 8,000, 10,000 of 12,000 | 0, 0, 2,000 more each second | copy all |
| 15 | second 0 (12:00:00): the singer, 1 (12:00:01): David | 20 | 10,000 | 2,994,000 at 1; 2,280,005 at 120; 1,560,005 at 240; David at 299.4 | copy all |
| 17, try 1 | the same noon | 20 | 100,000 | empty at 31; David 29 s | copy all, 40 servers |
| 17, try 2 | the same noon | 20 | 10,000 | David at once; 1,560,005 at 240, then 6,000 fewer in each second (1,200,005 at 300, 840,005 at 360, 480,005 at 420, 120,005 at 480), 0 at 500: the last fan 500 s | copy all, small first |
| 18 to 20 | the same noon | 20 | 4,001 and 4,000 | 0 | hybrid |
| 22 | the map | - | - | - | hybrid |
| 25 | some days later | 20 | 4,000 | 0 | hybrid |

- One stage from step 10 on: the writers, the posts (the record), the queue, the four servers, the home lists, the readers with phones. A place is empty until its step.
- The sheet "Postly: the load" begins in step 5 and gets a line in 6, 8 and 14. It comes back in 16 and 22.
- The block of the singer has one true scale against the five cards of David: it leaves the picture. If one dot is 10,000 copies, the picture says so.
- Typed commands: 8 (`TimelineCostDemo`) and 20 (`mix`). All others appear with their first line of output.

## Measured
In the cloud: Linux x86_64, 4 processors, JDK 21, PostgreSQL 18 in Docker, 1 January 2027. Scripts and logs are in `brief/runs/found-04/`. Two fresh readers read the words: 43 and 21 points, all worked in.

| Fact | Log |
|---|---|
| Followers: 50.8, 21, 457, 67,725 | `demos.log`, TimelineCostDemo |
| The noon with four rules, the evening, the peak | `demos.log`, CopyQueueDemo |
| 3,000,000 copies in one statement: 5.7, 9.4, 9.4 s. One after the other: 2,962 to 3,621 in a second | `copies.log` |
| The boxes of the page, two times in one console, and each one alone | `boxes.log`, `guards.log` (bash) |
| The 9 lab tests: all pass with the solution, all fail before | `tests.log` |

## Calculated
3,000,000 / 10,000 = 300 s; 2,000 x 200 = 400,000; 20 x 200 + 2,000 = 6,000; 400,000 / 6,000 = 67; 3,000,000 / 6,000 = 500; 2,000 x 20 = 40,000 (posts by their number); 12,000 / 15,000 = 80%; 10,000 x 5 = 50,000; 0.99 to the power of 200 = 0.13.

## From a source, not measured
| Fact | Source |
|---|---|
| Twitter in 2012: 5,000, 7,000 and 12,000 posts in a second | High Scalability, 2013 |
| Bluesky: 2,000 divided by the accounts that you follow; 600 microseconds and 15 ms for one copy | Jaz, 2025 |

## Check
- Two fresh checkers found 48 and 19 points. All are worked in. The coordinator looked at every slide with its sentence.
- Build, check, empty and scan of the full film: clean, 1,009 objects, 0 too late (estimated word times, 2 January 2027).
- Step 17, sentence 4: the numbers between 12:04:00 and 12:08:20 on the stage are calculated, a straight line between the measured seconds 240 and 499. They are not in the log.

## Not tested
- The real word times: there is no voice yet.
- Not looked at as movement: steps 10, 18, 20 and 22, where the lookup arrow goes. Steps 11, 12, 17 and 18 (the hybrid) were looked at.
- The boxes in zsh (this cloud computer has no zsh).

## For the Mac
Nothing needs a quiet computer. The boxes can run one time in zsh: `python3 brief/runs/found-04/boxes.py zsh`.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| load, load parameter | new | 5, 6 | 2 |
| rate, size, reads for each write | new | 5, 6 | 2 |
| peak | new | 14 | 4 |
| follower | new | 7 | 2 |
| p99, the middle | known from found-02 | 8 | 2 |
| home timeline (home list) | new | 9 | 3 |
| lookup, fan-out on read | new | 10, 11 | 3 |
| fan-out on write | new | 12, 13 | 4 |
| record and copy | known from found-01 | 10, 12 | 3, 4 |
| queue | known from found-02 | 2, 14 | 1, 4 |
| celebrity problem | new | 15, 16 | 5 |
| hybrid, threshold | new | 18, 19 | 6 |
| hot key | named only, built in shard-02 | 21 | 7 |

## To run
Nothing is left.
