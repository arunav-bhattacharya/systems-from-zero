# found-05: state of the scenes, 2 January 2027
Drawn: steps 1 to 9 (scenes0.js: 1 to 4, scenes1.js: 5 to 8, scenes2.js: 9). Not drawn: 10 to 27, empty in scenes9.js; take a number out of its list when you draw the step (load order: scenes0, 1, 2 ... 9). signs.txt has 10 signs for 2 to 9. No voice yet.
parts.js = general helpers of found-04, not changed. parts2.js = first small helpers of found-04 (t.who, t.panel, t.calc, t.askG, t.glow, t.count, t.con for a console with a table, now with l05), then the new ones. `o` = O(sentence, '@word', off, ['4@word to light up']).

## The stage (from step 5, always here): boxes t.FI, t.MA, t.LI, t.BA, t.TB, each {x, y, w, h}
- FI file 80,104,224,320. t.file(o, short) t.fileRow(0..3, o) t.fileMore(o) t.fileSum(o, '960,000 lines'); t.FY(i) = line of text of row i (168 + 34 i)
- MA machine 348,104,450,320. t.machine(o, 'the machine, 4 cores'). Free inside: x 360 to 786, y 150 to 414. Four cores in a row: x 414 + 106 i, y 352, r 32, name at y 410 (step 9)
- LI list 842,104,208,320. t.list(o, short, name) t.listRow(i, name, sum, o, kind) t.listMore(o) t.listSum(o, s)
- BA bank 1094,104,106,320. t.bank(o) t.until(o). Arrows between the boxes at y 264: t.a1(o) t.a2(o) t.a3(o)
- t.stage(o, {name, list, rows: 1}) = all of it in one call

## The time bar: sheet TB 80,444,1120,196
- t.TX(min) = 256 + 3.6 x minutes after 1:00 (1:00 = 256, 2:00 = 472, 3:00 = 688, 4:00 = 904, 5:00 = 1120)
- t.axis(o), t.mark3(o) "bank closes 3:00", t.rowName(row, a, b, o) at x 96
- Row 0: y 496, h 36, the old machine with one core. Row 1: y 550, h 78 = four lanes, lane i at t.LN(i), h 18. In step 7 row 1 holds "last year" (y 562, h 36)
- t.piece(y, h, from, to, 'blue'|'lila'|'q'|'free', text, o); t.pieceGrow(y, h, from, to, kind, text, sentence, '@word', ms, off) grows from the left. Text only in pieces with h 30 or more
- t.late(y, to, o, text) red line from 3:00; t.endAt(min, y, '4:00', o, 'bad'|'ok') small card at the end of a bar

## Workers, cores, things
- t.wkG(x, y, size, number, ''|'lila'|'off'|'ok') worker; t.coreG(x, y, r, ''|'on'|'lila'|'off') core; t.boardG(x, y, w, h) machine from above; t.seatG empty chair
- t.repG(x, y, w, h, name, sum, 'page'|'tab'|'pic') report; t.pileG(x, y, w, h, n) pile; t.maskG(x, y, size) old case; t.houseG the bank; t.shopG a shop
- Flights: F = t.flights('s10'); F.add(sentence, time, drawing, path or list of points, ms); return F.out({ s: s, dy: 0 }, number of sentences)
- House (steps 3 and 4 only, soft 3D): PRO.K.StairHouse; t.HP(x, y, size)(u, v, h) = a place in it; t.ST(i) a step; t.manG, t.carryG(who, size), t.boxG

Colours: part 1 and the checks blue, part 2 and the reports lilac, last year grey, talks (20, 21) amber: not made yet.

## Places for steps 10 to 27
- 10: old night in row 0, new night in row 1 (blue in lane 0, other lanes 'free', lilac 160 to 180 in four lanes). Calculation and console in the place of MA (and LI if wide); the time bar stays
- 16: row 1 with four lanes blue 0 to 40, lilac 40 to 60; dashed piece to 2:40
- 12, 13, 15, 18 to 21, 23, 25: own pictures over the full place x 80 to 1200, y 104 to 640. 14, 22, 24: the stage
- 11: 16 cores fit in MA as 8 x 2, r 20

## Not looked at
The voice and its real times; the full film; 4K. The opening check "panel" names "One gate, eight lanes" (-54): in the picture it lies inside the panel. All times are estimates.

## Seen by the coordinator on the slides of steps 1 to 9 (not repaired yet; no fresh checker has looked)
1. 2.6: the signs "paid" lie over the chairs and over the worker on core 2. Put them under the names of the cores.
2. 5.1 to 5.7: the place of the machine is an empty dashed box for the full step. Show the closed machine, grey, from "the job" on.
3. 8.1: the card "line 2" lies over the edge of the core. Let it go into the core, or stop before it.
4. 2.1, 2.2: the lower half is nearly empty for about 11 seconds.
5. 9.4: the four example rows and the list "rosa 540" belong to today; in the first days only the number of lines changes. Check that this does not confuse.
