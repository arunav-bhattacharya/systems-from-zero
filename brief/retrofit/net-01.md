# net-01 What happens when you curl a URL (format 2)

Generator: `brief/gen/net01.py`. Record: `content/lessons/net-01.json`. Old record: format 1, 4 sections (about 2,750 words of
prose), an opening, a closing, an aside, a stepper, flashcards.

## What changed

- 5 parts, 1,675 words of prose. Each part starts with the action or the answer and ends with one "Next action:" line.
- The old section 1 (four problems, four addresses) is part 1, with the four layers as a table. The old aside (why two
  addresses) is cut to one list.
- Part 2 keeps the subject of the video `net-encapsulation` (section index 1): the layers wrap one request.
- Part 3 is new: a router changes the outer envelope only. It was a paragraph of the old section 2; now it has its own run
  in `env/net.yml` (the SYN caught on `client` and on `server`).
- Parts 4 and 5 are the old sections 3 and 4, with new runs.
- One running example: one `curl` of `example.com` from the lab box, and one SYN from `client` to `server`.
- Analogy: the courier with nested envelopes and a label for the next depot, the same picture as the video. It is close to
  the topic (each wrapper treats the inside as sealed, the depot changes only the outer label) and it is no picture of
  another idea in the course (the post office clerk of found-02 is a queue, not an address).
- New keys: `format`, `before` (found-05, found-02), one figure or `no_figure` for each part. Removed: `opening`,
  `closing`, `aside`, `stepper`, `flashcards`.
- No lab code, test or solution changed. Lab: same 12 tests, 5 steps, 3 hints.
- Minutes: 60, an estimate: 1,675 words at 130 a minute (13), try boxes (20), lab 5 steps (15), quiz 5, drill 4, warmup 1,
  video 4.5 (5:10 long). Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Four layers, four addresses | none | `no_figure` | Four layers with the same properties (question, protocol, address pair): a table (step 1) |
| 2 Envelopes inside envelopes | Three headers wrap the 74 bytes of curl into a frame of 140 bytes | Anatomy | Q2: one piece of data (the frame) and its parts. Q1 no: the sizes are labels, not a comparison |
| 3 A router changes the outer envelope | The router writes a new Ethernet header and leaves IP and TCP as they were | Compare | Q3: the same SYN in two versions (before and after the router); the drawing shows which header is different |
| 4 Three waits | The server part is 12.9 ms of 44.8; the three waits take the rest | Chart (bars) | Q1: four measured times to compare |
| 5 Packets and a stream | One small request takes 11 packets, and only 2 carry data | Sequence | Q4: two parties in turns, and the order (open, request, answer, close) is the point |

No isometric scene: for no part is Q6 the first yes. `figshot.cjs net-01`: 0 problems; light and dark pictures looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3, lab box image built from `env/labbox`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-net-01/p01all.txt`, `t2cli.txt`, `t2srv.txt`.
Lab box runs: `docker compose -p net-01 -f env/labbox.yml -f <scratch>/port.yml run --rm -T box`, Linux in Docker.

| Fact in the text | Result |
|---|---|
| curl in the box | curl 8.5.0; request 74 bytes (counted with Python, and `length 74` in tcpdump) |
| Part 1 table and box | `example.com` 172.66.147.243; box 172.26.0.2/16, MAC 9a:ea:0c:5c:4b:aa; gateway 172.26.0.1, MAC 46:05:1f:a5:5e:28; local port 41610 |
| Part 2 frame | `length 140`, EtherType 0x0800, IP 45, total 0x007e = 126, TTL 64, protocol 6, checksum e531 (computed again with Python), TCP header 32 bytes, flags 0x18, `GET` at byte 66 |
| Part 5 capture | 11 packets, 2 with data (74 and 936 bytes); SYN `mss 1460`, SYN-ACK `mss 65495`; `eth0` mtu 1500 |
| Part 4 times, 3 runs | tls done at 38.3/52.3, 31.9/44.8, 30.0/43.1 ms (70% to 73%) |
| Reuse, 3 runs | first 44.6, 43.0, 48.0 ms; second 13.2, 12.2, 15.0 ms with dns/connect/tls 0 |
| Part 3 (env/net.yml, `-p net-01`) | client SYN: de:71:06:bf:a2:30 > 4a:27:75:3e:b4:b2, ttl 64, id 13698; server: da:e6:6c:e1:4d:93 > 52:fa:28:dc:5c:ab, ttl 63, id 13698; same ports and seq; curl exit 28 |
| Deeper | `ethtool -k eth0`: tx-checksumming on, tcp-segmentation-offload on |
| Lab | solution 12/12 pass; stubs 12/12 fail |

Facts from sources read in this session: curl `--write-out` times count from the start (curl man page); MSS = effective
MTU minus fixed IP and TCP headers, TCP is a byte-stream service with no tie between segment edges (RFC 9293 sections
2.2, 3.7, 3.7.1).

Not run, kept with arithmetic: 1,448 bytes of data in a full packet (1460 minus 12 bytes of timestamps).

## Removed claims

| Claim | Reason |
|---|---|
| Round trip in a data centre under 1 ms, US coast to coast about 70 ms | No run, no source |
| "A 1 MB answer arrives as about 700 packets" | No run |
| "One write() of 4,000 bytes can come out as three read()s" | No run; the text keeps the RFC 9293 rule |
| Ethernet MTU "hasn't changed since the 1980s"; OSI "designed from the late 1970s" | No source read |
| The CRC frame check sequence and `RX errors` (Deeper) | Not run |
| Basics for a beginner (what a terminal, Linux, Docker, a byte are) | The reader is an experienced backend engineer |

## Spoken lines of the old video `net-encapsulation` that the new text no longer gives

1. "the page appears in about a twentieth of a second" — not wrong (43 to 52 ms in the runs), but the text gives no page time.
2. "Lesson 3 of this track meets one." — names a lesson by number; the text names it by its subject.
3. "That comes later in this lesson." — fine, part 5 still has it.
No line is wrong about a fact: 74, 106, 126, 140 bytes, TTL 64 to 63, 0x0800, 6, port 80 all match the runs.

## Not tested

- The Mac-side commands of the old lesson (`ifconfig`, `sudo tcpdump`): removed from the text, not run.
- The page in the site build (not run, as the task says).
