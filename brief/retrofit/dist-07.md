# dist-07 System models: crashes, lies, safety and liveness (format 2)

Generator: `brief/gen/dist07.py` writes `content/lessons/dist-07.json`. Id, title and the place of the video (`byzantine`, part 4) are kept. No stage.

## Parts and figures

| Part | Figure claim | Kind | Reason (first yes of the 7 questions) |
|---|---|---|---|
| 1 A proof holds only for its faults | A restart forgot one vote, and two nodes won | sequence | Order matters: the failure is the order of 6 messages and one crash |
| 2 Safety and liveness | Stuck is a liveness failure; two leaders is safety | compare | Two end states side by side, same parts |
| 3 Timing models, FLP and timeouts | none (table) | table | Three items with the same properties; FLP and Cloudflare are facts with no order to draw |
| 4 Byzantine faults: one liar takes four | Follower 1 hears the same in both worlds | compare | Two worlds that look the same from one node |
| 5 Small lies and the checks that catch them | A checksum guards the bytes, not the sum | flow | A record moves through four stages, and the check covers only the later ones |

No isometric scene: nodes and messages have no place. Light and dark, wide and phone pictures looked at (`figshot`: 4 figures, 0 problems).

Analogy: a club that elects its chair with paper ballots (a daily scene, nearest to an election). Not used by another lesson (`analogies.py`). It replaces the old analogy.

## Measured (Apple M2 Max, JDK of labs/, demos are exhaustive or seeded: each run gives the same output)

- `ExploreDemo`: no crashes 36 states; crash-stop 144 states, 5 stuck; crash-recovery memory only and disk after reply broken after 6 steps; disk before reply 268 states, 2 stuck. Trace of 6 steps (n1 and n3 win).
- `GeneralsDemo`: 3 nodes, each tie rule broken (16 rounds); 4 nodes 40 rounds none; 5 nodes 96 rounds, leader rule broken.
- `ChecksumDemo`: inet 3694, crc32c 7d47b10e; bit flip both caught; word swap inet MISSED; wrong at source passes both, limit rule caught.
- `:sim:solutionTest --tests 'sfz.dist.l07.*'`: ElectionTest 9, ExplorerTest 6, GeneralsTest 5, all pass. Stub `:sim:test`: 20 completed, 20 failed.
- validate: 0 errors, 1 warning (info). Part words: 377, 381, 394, 395, 363. Minutes 60 (estimate).

## Lines with a source and no run (the text says "Not measured here")

- Raft figure 2: votedFor "updated on stable storage before responding to RPCs"; 150 to 300 ms (raft.pdf, read locally with pdftotext).
- Jepsen NATS 2.12.1 (2025-12-08): fsync every two minutes; 131,418 of 930,005 lost; 679,153 of 1,367,069 lost with corruption on one or two of five nodes.
- FLP 1985, Dwork-Lynch-Stockmeyer 1988 (GST), Lamport-Shostak-Pease 1982 (3m + 1): PDFs read locally.
- Cloudflare: November 2, 2020; switch recovered after six minutes; etcd read-only; six hours 33 minutes; postscript calls it an omission fault.
- PBFT 1999: 3f+1, three phases, 3% slower than unreplicated NFS.
- TigerBeetle safety: 0.031% SSD, 1.4% enterprise HDD per year (cited studies).
- Cores that don't count: "a few mercurial cores per several thousand machines".

## Removed claims (no run and no source read now)

- Kafka `acks=all` keeps data in OS memory by default (old deeper). Kafka page did not load; in_your_world keeps only the setting name, with no claim about its default.
- "Forgetting by habit" paragraph (old backup rejoin, storage that lies) cut for length.
- Kafka record batch CRC-32C: not confirmed, not in the text.

## Old video lines now wrong

`byzantine` (videos/captions/Byzantine.vtt): none. Its numbers (16/40 rounds, 3f + 1, PBFT 3%, seven for two liars) match the runs and sources. The boss and colleague picture of the video is not the lesson analogy; the lesson keeps the same two worlds.

## Not tested

- No database or container: the lab is a pure Kotlin sim.
- The Raft timeout and the Cloudflare outage are not reproduced.
- Page build not run (rule of the brief).
