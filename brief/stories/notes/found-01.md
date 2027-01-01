# Notes: found-01 "The record and its copies"

Film: "The record and its copies", 28 steps. Page: `brief/gen/found01.py`, 7 parts. Person: Adam, owner of a hardware shop. Developer: Nina. Rosa, a baker, has the other shop.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- All happens on one day, in the evening. Yesterday, a developer typed the right sum over another wrong one. Today the page is wrong again: 520 and 480. So the amounts of the opening are the ones that Nina repairs at the end.
- Who makes the two sums: the page program adds a message for each payment. The report program reads all lines, one time in the evening. They are two programs because the payment must be quick, and the page must show each sale at once.
- Why the message is lost: the page program is off for a new version. The payment program tries three times in one second and gives up, because a customer waits. Played with two real programs (`live.log`).
- What it costs Adam: he gets 480 dollars, he counts again and calls for help, and with 520 in his books he pays too much tax.
- The demos have the amounts of the story now. `RebuildDemo` and `OneFileDemo` are written again, `SalesDayDemo` is new. The lab and its tests did not change (they have cents, `m-cafe` and three kinds of lines; the page explains them in part 7).
- The scan takes 35 to 37 ms, and not 46. The film says "about forty": 200 x 40 ms = 8 seconds of work in each second, 7 minutes behind after one minute.
- With the index: about 1,000 payments in one millisecond (10,000 in 9 to 10 ms). "Microsecond" is not used.
- New: the index and the file disagree after a stop between two writes (step 12). It prepares the lost message.
- New: a rebuild beside the old sums (step 20), a payment in the middle of it (step 21), and the repair of the cause (step 22): the page counts only lines, notes the last one, and looks by itself each minute. So the next lost message does no harm. This is what the end of the film shows.
- New: the wrong order of the two writes (step 23), a check each night (step 24), the bank with its own book (step 25).
- "Search" is not one of the copies. Nobody needs it in this story.
- Operational and analytical work are out of the film (decision A). One paragraph of part 3 has both words, because the page of found-02 reminds the reader of "operational work".
- The title of the lesson still says "two kinds of work". It must be equal to `content/course.json`, so it can change only there and in the generator together.
- The interactive box of the story is not made. The boxes 4, 6 and 7 do the same by hand.

## For the drawer
- Adam is `cu6-shop`, a phone in his hands. The page on it is "Sales today".
- One word, one thing: "line" (only in the file), "file" (payments.txt), "record" (only the full file as the original, from step 17 on; before it, say "file"), "copy" (only index, page, report), "photocopy" (only in steps 3 and 4), "key", "position" (only in the index), "sum" (never "number" or "total"), "page" (only "Sales today"), "report" (only the paper of the evening), "message" (only from the payment program to the page program), "right" (only correct), "second" (only time). Not used: store, log, server, entry, view, cents.
- The word "database" comes only in step 26, with its meaning.
- Three programs, each with its own colour and place in the full film: the payment program on the left, the page program on the right, the report program behind.
- The four lines are always the same: `pay-1 adam 500`, `pay-2 adam 20`, `pay-3 rosa 20`, `pay-4 adam -40`.
- The state of the day:

| Steps | Lines in the file | Page of Adam | All lines of Adam (this is what the report says) |
|---|---|---|---|
| 1, 2 (evening) | 1 to 4 | 520 | 480 |
| 5 to 11 | 1 to 4 | not told yet | 480 |
| 12 (test) | 1 to 4, then 5 (+70); the index has 1 to 4 | not used | not used |
| 13 | 1 to 4 | not kept yet, then 480 as the kept sum of the full day | 480 |
| 14 (morning) | 1, 2 | 0, 500, 520 | 500, 520 |
| 15, 17 | 1 to 4 | 520 | 480 |
| 16 (test) | 1 to 4, then no file, then the file again | 520, deleted, 480 | 480, deleted, 480 |
| 18 (test) | 1 to 4, then 5 (+70) | 520, typed 480, 480 | 480, then 550 |
| 19 | 1 to 4 | 0, 500, 520, 520, 480 | 480 |
| 21 (test) | 1 to 4, then 5 | wrong: 520, 590, 590, 550, 620. Right: 520, 520, 480, 550 | 480, then 550 |
| 22 (test) | 1 to 5, then 6 (+30) | 550, then 580 | 580 |
| 23 (test) | first the page: 1 to 4. First the record: 1 to 5 | 480, 550, 480 after the rebuild; 480, then 550 | 480; 550 |
| 20 | 1 to 4 | 520 until the change, then 480 | 480 |
| 28 | 1 to 4 | 520, then 480 after the new version and the rebuild | 480 |

- `pay-5` is used in step 12 (index), 18, 21, 22 and 23. Each of them is a test that begins with the four lines again. Say "a test" on each console.
- Rosa: her line is always grey when the sum of Adam is calculated. In step 14, her message goes to her own sum; it is not told.
- Red with a cross: a wrong sum. Yellow: a page that is late. Green: right. Blue: the explained thing.
- Consoles: "a test on her laptop" in the steps 6, 7, 8, 11, 12, 13, 16, 18, 20, 21, 22. "the real payment program" in step 15.
- Logs: steps 6, 7, 10, 12 `boxes.log`, boxes 2 and 3. Steps 8, 11, 13, 20 `demos.log`, OneFileDemo, run 4 (shortened: say so in the title of the console). Steps 14, 15 `live.log` 1. Step 16 `boxes.log`, box 5, and the time 0.1 s from `demos.log`. Steps 18, 19, 21, 22 `demos.log`, RebuildDemo. Step 23 `boxes.log`, box 7 (`live.log` 5 began with pay-1 only, so its sums are 570 and 500). Step 28 `live.log` 3.
- Step 10: the strip has 15 + 14 + 14 + 15 characters. The last one of each line is the end of the line.
- Step 24: the table with 550 and 570 is an example: 550 + 20 of Rosa.
- Typed commands: the two `grep` of step 6, `OneFileDemo` in step 8. All others appear.

## Measured
On the Mac (Apple M2 Max, macOS 27.0.1, JDK 25), 1 January 2027. Scripts and logs are in `brief/runs/found-01/`.

| Fact | Log |
|---|---|
| The day with two real programs: three tries, given up, page 520, report 480, and the customer sees "done" | `live.log`, 1 |
| 480 typed, `pay-5` lost: page 480, report 550 | `live.log`, 2 |
| The repaired page reads `pay-4` when it starts again | `live.log`, 3 |
| The payment program stops between the line and the message: 480, and 550 after the next look of the clock | `live.log`, 4 |
| First the page, then the line: page 570, report 500, no line of `pay-5` | `live.log`, 5 |
| One million lines (26 MB): scan 35 to 37 ms, index 102 to 109 ms and 21 MB, 10,000 payments 9 to 10 ms, sum 38 to 43 ms, kept sum 10,000 times 0.3 ms, rebuild of 20,000 shops 130 to 137 ms. Five runs | `demos.log` |
| Five million lines: scan 178 ms, rebuild 652 ms | `demos.log` |
| The pen, the rebuild, a payment in the middle (620 and 550), the next lost message | `demos.log`, RebuildDemo |
| The boxes of the page in one console, in zsh and in bash, and all of them a second time: the same output | `boxes.log`, `boxes-bash.log` |
| A box that has not what it needs prints STOP and changes no file (new terminal, no folder, box 7 two times) | `guards.log` |
| The lab tests with the solution: 10 of 10. Without it: 10 of 10 fail | `tests.log` |

Calculated: 500 + 20 - 40 = 480; 200 x 40 ms = 8 s; 8 - 1 = 7 minutes; 365 x 0.135 s = about 50 s; the positions 15, 29, 43 (also in `boxes.log`).

Examples: all persons, Fernpay, the amounts, a million payments in a day, 200 questions in a second, 20,000 shops, three tries in one second, a look each minute, step 24.

## From documentation, not measured
| Fact | Source |
|---|---|
| A database changes its index together with the table | [PostgreSQL 18, indexes](https://www.postgresql.org/docs/18/indexes-intro.html) |
| State that is thrown away and built again from all events, and the danger of a replay that acts | [Martin Fowler, Event Sourcing](https://martinfowler.com/eaaDev/EventSourcing.html) |
| After a write, the last lines can be only in memory. The cure is in os-09 | the lesson "The page cache, writeback and fsync" |

## To run
- A real loss of power. The gap of step 7 is told and not tested.
- A scan of a file that is not yet in the memory of the computer.
- The check program of step 24 with a real fault. Box 7 has a small check for one shop.
- The voice of the film and of the diagram.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| program, file, variable | known: the reader writes small programs | 5, 7 | 1, 2 |
| terminal, command, option, folder labs, Gradle | new, page only | none | 1 |
| line (one fact, never changed) | new | 5 | 2 |
| key | new | 6 | 2 |
| memory and disk | new, one sentence each | 7 | 2 |
| durable | new | 7 | 2 |
| millisecond | new, one sentence | 8 | 3 |
| scan | new | 8, 9 | 3 |
| index, position of a line | new | 10, 11 | 3 |
| two writes that can disagree | new | 12 | 3 |
| operational and analytical work | the full topic is store-11, two sentences on the page | none | 3 |
| cache (kept answer) | new | 13 | 4 |
| message between two programs | new | 14, 15 | 4 |
| system of record (record) | new | 16, 17 | 5 |
| derived data (copy) | new | 17 | 5 |
| data system | new | 25 | 7 |
| backup | new, one sentence | 17 | 5 |
| rebuild by replay | new | 19 | 6 |
| new copy beside the old one | new, the full topic is derive-01 | 20 | 6 |
| count lines and note the last one | new, the full topic is msg-02 | 21, 22 | 6 |
| record first, then the copies | new | 23 | 7 |
| check of a copy against the record | new, the full topic is derive-05 | 24 | 7 |
| database, table | new, one sentence | 26 | 7 |
| log (a file that only grows) | new, page only | none | 7 |

## Check
2027-01-01, on the Mac: all slides again with the real word times. The record is closed.
