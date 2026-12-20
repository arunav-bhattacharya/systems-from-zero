# dist-08 Testing distributed systems: Jepsen, TLA+ and simulation (format 2)

Generator: `brief/gen/dist08.py` writes `content/lessons/dist-08.json`. The id, the title and the order of the 5 parts stay the same. The headings use the short forms of `content/short-heads/E.json`, and part 5 is shortened to 38 characters. No video. No stage: the old text named "the stepper", and that line is gone.

## Parts and figures

| Part | Figure claim | Kind | Reason |
|---|---|---|---|
| 1 500 passing runs prove little | A copy from before the cut overwrote write 20 | sequence | Order matters: the bug is one timing of 5 events |
| 2 Model checking the design with TLA+ | Two more nodes give 80 to 160 times the states | bars | A quantity in each of 6 model sizes |
| 3 Deterministic simulation of real code | One seed decides each choice of a run | flow | One run goes through 4 stages |
| 4 Jepsen and Elle test from outside | The client saw 883 of 1,559 lost writes | bars | Two quantities compared |
| 5 Fault injection, chaos, property tests | none (table) | table | 5 methods with the same 2 properties |

No isometric scene: the parts have no objects with a place. I looked at the light and dark pictures, wide and phone. `figshot` reports 4 figures and 0 problems.

Analogy: the layers of car testing (paper check, crash lab with film, safety agency, seat belt bench, drive in traffic). `analogies.py` shows that no other lesson uses it. It is a daily scene and the nearest one to testing. The text says where the picture breaks.

## Measured (Apple M2 Max; the simulator is seeded)

- `DstDemo`: seed 4 fails after 576 events, Cut(at=809, forMs=175), violation at 1013 ms. The replay gives 190 identical lines. The fixed protocol has 0 failures on 10,000 seeds. The real time over 3 runs was 2,290, 2,282 and 2,310 ms.
- `DstDemo seed 36` run 2 times: both outputs are byte-identical (66 lines). Pause(at=340, forMs=172), promotion at 440 ms, violation at 520 ms.
- `DstDemo history`: 1,559 runs lost a write and 883 showed it in the client history. Seed 10 gives read 16 = 6 after write 8.
- `ExploreDemo grow` run 3 times: the counts are the same each time (36 / 268 / 940 / 2,916 / 31,060 / 151,320). The last row took 493, 508 and 521 ms.
- The jqwik property test on the stub shrank to Pause(at=100, forMs=120), 125 and 127 in 3 runs. The text shows the run with 125 ms.
- `:sim:solutionTest --tests 'sfz.dist.l08.*'`: SimulationTest 6 and NoLostWritePropertyTest 2 all pass. The stub: 8 tests completed, 8 failed.
- validate: 0 errors, 1 warning (the info line). Part words: 331, 331, 327, 334, 392. Minutes: 60 (an estimate).
- Side effect: the jqwik runs update `labs/sim/.jqwik-database`, which was already modified before.

## Lines with a source and no run (the text says "Not measured here")

- Newcombe and others 2014 (I read the PDF): 35 high-level steps; 10 large systems; 7 teams; 2 to 3 weeks.
- Alquraan and others OSDI 2018 (I read the PDF): 136 failures in 25 systems; 88% need a single isolated node; 62% are deterministic; NEAT found 32 failures in seven systems.
- FoundationDB SIGMOD 2021 (I read the PDF): buggification; more than 0.5M disk years with no data corruption event; limits (performance, third-party libraries).
- TigerBeetle safety docs: 1000x speed, 1024 cores, 24/7.
- Jepsen TigerBeetle 0.16.11 (2025-06-06): 2 safety issues and 7 crashes. The multi-predicate query bug was missed by all four fuzzers. A flipped bit in padding was never reached because the VOPR corrupted whole sectors. The report gives the "presence of bugs" quote.
- P docs: communicating state machines; PObserve checks logs.
- Principles of Chaos: steady state, control and experimental group, real-world events, blast radius.
- Testcontainers docs: `testcontainers-toxiproxy:2.0.5`, image `ghcr.io/shopify/toxiproxy:2.5.0`. No lab runs it, and the text says so.
- Jepsen MariaDB Galera 12.1.2 (2026-03-16): lost updates in healthy clusters.
- TLA+ sketch: TLC was not run. The text says so.

## Removed claims (no run and no source read now)

- Jepsen TigerBeetle: the superblock bit flip and the Java client timestamps. The summary did not confirm the details, so I cut them.
- S3 and EBS line counts and bug counts: cut for length. The PDF table supports them.
- Chaos Monkey at Netflix: no source read, so I cut it.
- Kotest `checkAll`, swarm testing and Antithesis details: cut. The Antithesis hypervisor line is cut too.

## Old video lines now wrong

None. The lesson has no video.

## Not tested

- TLA+/TLC, P, Toxiproxy, Elle and a chaos experiment were not run.
- I did not build the page (a rule of the brief).
