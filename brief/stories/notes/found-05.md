# Notes: found-05 "Growing past one machine: shared-nothing, shared-disk and the cloud"

Film: "Four times the machine, the same night", 27 steps. Page: `brief/gen/found05.py`, 8 parts. Person and developer: Alice (picture `alice-office`).

## The hard questions of this lesson

| Question | Answer |
|---|---|
| Is it true that one worker only reads a file for 160 minutes? | No. To read and add 960,000 lines takes under a second (`night.log`, add). So the one worker now has real work for each line: a check for fraud, 10 ms of calculation |
| Do the sums fit? | 100 checks in a second, 6,000 in a minute, 960,000 / 6,000 = 160. 60 reports in a minute, 4,800 / 60 = 80 |
| Why one worker? | A loop over the lines is the simplest program. With 1,000 payments it took 10 seconds (step 9) |
| Why four hours now? | Last year half as many payments and shops: two hours, ready at 3:00, when the bank closes (step 7) |
| Why can it be cut? | A check needs only its own payment and the old cases. The question "does line two need the answer of line one?" is the test (step 13) |
| What is four times as big? | Cores: 1, 4, 16. Memory and disk are not the limit here. Price: 5 cents for one core and one hour, an example near the price lists |
| Who sees that three cores are free? | Alice, on the graph of the cores (`night.log`, night 1 4) |
| A line on the cut? | It belongs to the piece where it begins (step 14, `demos.log`, cut 2) |
| Two workers, one sum? | Additions get lost (step 15, `demos.log`, same). So own sums, and one last sum |
| The next serial part after the cut? | The one last sum: under a millisecond for 4 x 4,800 sums (step 16). The reading is cut too |
| What does the big machine cost after the repair? | 4 cores x 1 hour = 1 core x 4 hours = 20 cents. It was needed: with one core, the cut alone wins nothing (step 17) |
| Why is 64 slower than 48? | A model: each node does N - 1 talks of 0.5 ms, one after the other. Work 20.8 to 15.6 ms, talks 23.5 to 31.5 ms. So the reason is the time of one node and not the number of pairs |
| When is one machine not enough? | When the data does not fit, when the largest machine is too slow, or when nobody can wait for a new start. Fernpay needs none of them, and step 25 says so |
| One shop on two machines? | Its sums must meet: each node sends sums to each other node (step 20). If each shop lives on one node, nobody must send (step 19) |
| Why does the bank wait for the reports, when the sums are ready after part 1? | It takes the list only together with a report for each shop. The report is made from the sum (step 7) |
| Who sees that a node stopped? | A program that gives out the pieces and asks each node; it needs a spare too (page, part 7) |
| The cut wins only half. Is the big night still in time? | Yes: 6.2 / 15.2 x 240 = 97.9 minutes, ready near 2:40, 98 / 60 x 20 cents = about 33 cents. Against the night of three hours: 6.2 / 12.8 x 180 = 87 minutes. So the film says thirty to forty minutes more (step 16, page part 5) |
| A node stops in the night? | Its piece runs again, half sums (the sums of a piece that is not ready) are thrown away (`demos.log`, stop: 45 of 48 shops wrong with them), and the list has a number, so the bank pays once |
| Why is the data not on the own disk? | The disk of a rented machine is often gone with the machine (step 23) |
| One good loop in 100 ms, and a night of four hours? | The loop only adds. The check is the long work. So step 25 first asks: is one good worker enough? And the loop of the model has its numbers in memory; the box reads the file and takes the lines apart, so it needs 0.5 to 1 second |

## What changed against the story
- The one worker checks for fraud, and does not only read. All sums of the story stay (160, 80, 180, 165, 60).
- The bank takes the list only with the reports. So both parts must be ready.
- The bank closes at 3:00. So 165 minutes are too late too, and no machine can repair this alone.
- The cost is counted for the full night: 20, 60 and 220 cents, and again 20 after the cut.
- New demo `PayoutNightDemo` (labs/sim, package `sfz.found.l05.demo`): a real file, real workers, a real clock; the line on the cut; the lost additions; the stopped worker.
- "Pairs that talk" (2,256) is on the page only. The film uses the talks of one node, because they explain the time.
- The name COST and the Universal Scalability Law are on the page and in the lab, not in the film.
- "Each worker must talk to each other one" comes after the cluster: on one machine, the last sum is nearly free.

## For the drawer: the state after each step

| Step | Machine | Workers in part 1 / part 2 | Minutes of part 1 + part 2 | Ready at | Price |
|---|---|---|---|---|---|
| 1 (begin), 5 to 7 | 1 core | 1 / 1 | 160 + 80 = 240 | 5:00 | $0.20 |
| 1 (after the rent), 2, 9, 10 | 4 cores | 1 / 4 | 160 + 20 = 180 | 4:00 | $0.60 |
| 11 | 16 cores | 1 / 16 | 160 + 5 = 165 | 3:45 | $2.20 |
| 12 | 1,000 cores | 1 / 1,000 | 160 + 0 = 160 | 3:40 | - |
| 13 to 15 | 4 cores | no time shown: the change is in work | - | - | - |
| 16, 17, 24, 25, 27 | 4 cores | 4 / 4 | 40 + 20 = 60, calculated, with four full cores (measured speed: about 98) | 2:00 (to 2:40) | $0.20 (to $0.33) |
| 25, a stop at 1:15 | 4 cores, a new machine | 4 / 4 | 60 to 98 from 1:15 | 2:15 to 2:53 | - |
| 18 (4 times the payments) | 16 cores, or 4 x 4 | 16 / 16 | 40 + 20 = 60 | 2:00 | - |
| 19 | 4 nodes with 4 cores | - | - | - | - |
| 20, 21 | a simulation of a quicker job: 1, 4, 16, 48, 64 nodes | - | 1025.0, 280.3, 99.7, 73.7, 76.2 ms | - | - |
| 22, 23 (the day of step 18) | 4 nodes with 4 cores; node 3 stops at 1:30, three quarters of piece 3 are done | its piece runs again on node 1 (ready at 2:20), then 12 cores make the reports | 40 + 40 (piece 3 again) + 27 = 107, with full cores | near 2:47 | - |

- One stage from step 5 on: the file left, the machine in the middle, the list and the bank with its clock right, and the time bar under it, always at the same place and with one scale: 1:00 to 5:00, the mark 3:00.
- Colours: part 1 (checks) blue, part 2 (reports) lilac, in all bars. Talks amber. Start, end and sums of the simulation grey (29 ms).
- The small file has always these four lines: pay-1,rosa,500; pay-2,adam,20; pay-3,rosa,40; pay-4,eli,7. Step 15 uses other amounts (100, 20, 30), so it shows no line numbers.
- In step 2 and 16, the graphs are from the small night. The console or its title says it: "a small night, a thousand times shorter".
- In steps 10 and 16, the console is on the rented machine, not on a laptop. Typed commands: 10 (`table`) and 20 (`ScalingDemo`). All others appear with their first line of output.

## Measured
In the cloud: Linux x86_64, 4 processors, JDK 21, 2 January 2027. Scripts and logs are in `brief/runs/found-05/`. Another helper drew a film on the same computer, so `night.py` counts a run only if the other programs used less than 8% of the computer.

| Fact | Log |
|---|---|
| The small night with 1, 2 and 4 workers, before and after the cut: seven rounds, the middle | `night.log` |
| The same seven rounds one more time, 40 minutes later: 18.4, 12.5 and 6.3 s, against 15.2, 12.8 and 6.2 s. 16 pieces for 4 workers: 6.1 and 5.2 s, so no clear gain. One single run with no other program beside it (box 5) came near to the calculation: 13.9, 8.9 and 4.2 s with the cut, and 10.5 s before it with four workers | `night2.log`, `boxes.log` |
| The four cores second by second | `night.log`, night 1 4 and night 4 4 |
| To read and add 960,000 lines with one worker: 0.8 s. The last sum: under 1 ms | `night.log`, add |
| Four equal programs at the same moment: each one 15 to 19 s, against 10 to 16 s alone (the middle: 17 and 11). So the small night gets 2 times as quick by the cut, and not 3 times | `alone.log` |
| The line on the cut; the half sums of a stopped worker; the lost additions in eight runs, and none on one core | `demos.log` |
| The boxes of the page, two times in one console (run again after the repairs, when the computer was idle; earlier runs beside another helper were up to two times slower and are not kept), and each one alone | `boxes.log`, `guards.log` (bash) |
| The 7 lab tests: all pass with the solution, all fail before | `tests.log` |

## Counted by a model, not measured
ScalingDemo (100.0, 280.3, 99.7, 73.7, 76.2 ms) and QuorumDemo: `demos.log`. They print the same everywhere.

## Calculated
All minutes and prices of the big night; 47 x 0.5 = 23.5; 63 x 0.5 = 31.5; 1,000 / 48 = 20.8; 1,000 / 64 = 15.6; the rest (start, end, sums) 280.3 - 250 - 1.5 = 28.8, 73.7 - 20.8 - 23.5 = 29.4, 76.2 - 15.6 - 31.5 = 29.1; 6.2 / 15.2 x 240 = 97.9; 6.2 / 12.8 x 180 = 87.2; the night with a stopped node: 1:00 + 40 (own piece) + 40 (piece 3) = 2:20, then 4 x 4,800 = 19,200 reports of 1 s on 3 x 4 = 12 cores = 1,600 s = 27 minutes, so 2:47 (with the measured speed it is after 3:00); 97.9 / 60 x 20 cents = 32.6; 48 x 47 = 2,256; 4 x 4,800 = 19,200.

## From a source, not measured
| Fact | Source |
|---|---|
| Six copies in three zones, four for a write and three for a read; 7.4 and 0.95 writes; 10 seconds for 10 GB | Aurora paper, 2017 |
| The disk of a rented machine is gone with it | AWS, instance store |
| 1,920 vCPUs and 32 TB | AWS News Blog |
| 419 s on 128 cores against 300 s on one; 1,784 s against 15 s | COST paper, 2015 |
| Two nodes send a block to each other | Oracle RAC documentation |
| Over 90% less | Prime Video, by DevClass, 2023 |
| A normal function runs 30 minutes at most | AWS Lambda limits, the line is in `sources.log` |

The pages of AWS, the Aurora paper and the COST paper were opened again on 2 January 2027. The pages of Oracle and DevClass were not: they come from the old page.

## Not tested
- The boxes in zsh (this cloud computer has no zsh).
- 8 and 16 cores: only calculated and simulated here.
- The price of five cents is an example.

## For the Mac
Close all other programs, then run in the folder `labs`: `bash ../brief/runs/found-05/mac.sh` (about 15 minutes, it writes `mac.log`). And one time `python3 brief/runs/found-05/boxes.py zsh`.

The film does not need these numbers, because it shows the log of the cloud computer. They use measured seconds: step 10 (lines 4 and 5), step 16 (lines 4 and 5), step 25 (line 3); on the page the table and the figure of "One hour, for the same money". The calculation says 14.4, 10.8 and 3.6 seconds. If the Mac comes near to it, the small tables of step 10 and 16 and these sentences can take its numbers, and line 5 ("half, and not a third") and the first sentence of line 6 ("thirty to forty minutes more") of step 16 must change, with the signs "2:00 to 2:40" (step 27) and "2:15 to 2:53" (step 25), and the 98 minutes on the page (part 5). The story stays true as long as the left half hardly changes and the right half gets much shorter. With 8 and 16 workers, the checks of the left half must still stay the same.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| core | new | 2, 8 | 1 |
| batch job | new | 5 | 2 |
| worker (thread) | new | 8 | 2 |
| serial part | new | 12 | 3 |
| Amdahl's law, the floor | new | 12 | 3 |
| cut a file into pieces, the rule for the line on the cut | new | 13, 14 | 4 |
| own sums and one last sum | new | 15 | 4 |
| lost addition (lost update) | named on the page, built in txn-02 | 15 | 4 |
| scale up, scale out | new | 18 | 6 |
| cluster, node | new | 19 | 6 |
| shared disk, shared nothing | new | 19 | 6 |
| talk between nodes (coordination) | new | 20, 21 | 6 |
| fault, retry, a number of its own | known from found-03 | 22 | 7 |
| storage apart from compute | new | 23 | 7 |
| zone, quorum | named only, built in repl-07 | 23 (in the limits) | 7 |
| COST, Universal Scalability Law | on the page only | 25 (without the name) | 6, 8, lab |
| serverless, microservices | boxes of the page | - | 7, 8 |

## Readers
Two fresh readers found 43 + 23 points, all worked in.

## To run
Nothing is left.
