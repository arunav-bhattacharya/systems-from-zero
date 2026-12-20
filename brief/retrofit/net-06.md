# net-06 UDP and the sockets API (format 2)

Generator: `brief/gen/net06.py`. Record: `content/lessons/net-06.json`. No stage.

## What changed

- 5 parts, 1,664 words of prose. The old 4 sections kept their titles; the old section 4 is two parts: the
  stop-and-wait protocol, and timeouts with the DNS box ("Timeouts and retries: how DNS copes with loss").
- Running example: the till sends `AUTH 4242 100.00` to a payment log on port 9000.
- The first box now runs inside one lab box on `127.0.0.1` (old: `client` and `peer` of `env/net.yml`). Reason: the
  subnets of `net.yml` are fixed, and another writer had `10.10.1.0/24` up; the lab box needs no fixed subnet, and the
  learner needs one container less. The capture is on `lo`, so the Ethernet addresses are zeros.
- New keys: `format`, `before` (net-01, net-04), `analogy`, `in_your_world`, `mistake`. Removed: `opening`, `closing`,
  `aside`, `flashcards`, the stepper of the old section 4, the record `compare` (now figure 2).
- Try box of part 4: a trace on paper of the lost-DATA test (its values are asserted by the lab test).
- Lab: same task, files, 13 tests; 5 steps, 3 hints. No lab, test, demo or solution changed.
- Minutes: 55, an estimate: 1,664 words (12.8), try boxes 18, lab 15, quiz 5, warmup 1, drill 5. No video.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 UDP header | Four numbers of 16 bits go in front of the data, and nothing else | Anatomy | Q2: one piece of data (the captured header) and its fields |
| 2 Sockets | UDP gives back three messages, and TCP gives back one run of 21 bytes | Compare | Q3: the same three messages in two versions; the drawing shows three arrows to three receives, or three to one read. Q1 no: the byte counts are labels, not a comparison |
| 3 Three places | A datagram can die at three stages after send() returns, and the sender hears nothing | Flow | Q5: one datagram goes through stages; Q4 no: no turns between parties (nobody answers the sender) |
| 4 Reliable UDP | A lost ACK makes a duplicate, and the sequence number stops it | Sequence | Q4: sender and receiver in turns; the order (ACK lost, timeout, copy, duplicate) is the point |
| 5 Timeouts and DNS | dig lost 1 second to a dropped question and reported 9 ms | Sequence | Q4: dig and the resolver in turns; the order (drop, wait, retry, answer) explains why the reported time hides the loss |

No isometric scene: no part has Q6 as its first yes. `figshot.cjs net-06`: 0 problems; light and dark looked at.

## Measured (test Mac: Apple M2 Max; Linux = lab box `sfz-labbox:1`, kernel 6.12.76-linuxkit, Docker 29.5.3)

Lab box runs used `docker compose -p net-06 -f env/labbox.yml run --rm -T box ...`. Raw output in
`/private/tmp/claude-501/s/683815132202/scratchpad/w-net-05/` (`udp1.txt`, `udp2.txt`, `dns.txt`).

| Fact | Result |
|---|---|
| Box 1: socat on `0.0.0.0:9000`; header `db43 2328 0018 fe2b`; protocol `11`; ICMP port 9001 unreachable 33 µs after the datagram; `nc exit code: 0` | one run |
| Ephemeral range 32768 to 60999; `rmem_default` 212992 (not in the text) | `sysctl` in the box |
| `Boundaries.java`: receives 6, 7, 8 bytes; TCP read 21 bytes; 9-byte buffer loses 11 | 3 runs, same output |
| `Silence.java`: part 1 timeout 1003 to 1010 ms; part 2 `PortUnreachableException`; part 3 37 of 2,000; `UdpRcvbufErrors 1963`, `UdpNoPorts 2`, `UdpInDatagrams 41` | 3 runs, same counts |
| `SO_RCVBUF` 16384 requested reads back 32768 | Python in the box |
| DNS box (dig 9.18.39, netem 50%): lookups with 0,4,1,0,1,1 lost questions; lookup 2 failed; query times 9 to 15 ms; netem `Sent 554 bytes 7 pkt (dropped 10)` | one run, random |
| Lab: stubs 13 of 13 fail; solution 7 + 6 tests, 0 failures | `:net:test`, `:net:solutionTest --tests 'sfz.net.l06.*'` |
| Lost ACK: 2 attempts, 1 duplicate; lost DATA: 2 attempts, 1 retransmission, wait of 150 ms or more; 40 messages through the lossy relay | asserted by `ReliableTest`, passed |
| 65,507 bytes; 1 / 0.070 = 14 messages a second | arithmetic in the text |

Sources read in this session: RFC 768 (fields, checksum with pseudo header, length); RFC 6298 (initial RTO 1 s, minimum
1 s, doubling); man page socket(7) (`SO_RCVBUF` doubled for bookkeeping, `SO_REUSEPORT` for UDP); RFC 8085 (path MTU,
rate control). Lines with a source and no run: RFC 6298 values; the bookkeeping reason for 37; `SO_REUSEPORT`;
RFC 8085; QUIC on UDP with packet numbers, ACKs, loss detection and congestion control by RFC 9002, TLS (RFC 9000 abstract and overview, read now); the router-drop cases of place 1 (no run: one host only).

## Removed claims (no run, no source read now)

- RFC 768 dates from 1980 and is three pages; the sockets API goes back to BSD Unix in 1983.
- dig waits 5 seconds and tries 3 times by default (the box sets `+tries=4 +timeout=1`).
- On a Mac, 66 datagrams of part 3 arrived; `netstat -s -p udp` (the Mac path was not run).
- 70 ms is the round trip between the two US coasts (the text keeps 70 ms as an example for the arithmetic).
- DNS Flag Day 2020 and EDNS 1,232 bytes; macOS `net.inet.udp.maxdgram` 9,216; GSO and GRO (old Go deeper).

## Video

No video in `content/videos.json` for this lesson.

## Not tested

- The Gradle path of the demos on macOS (`./gradlew :net:demo -Pmain=...`); the text runs them in the lab box only.
- The page in the site build.
