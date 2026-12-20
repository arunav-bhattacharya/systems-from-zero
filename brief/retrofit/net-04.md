# net-04 Routing, ICMP and traceroute (format 2)

Generator: `brief/gen/net04.py`. Record: `content/lessons/net-04.json`. Old record: format 1, 4 sections, opening,
closing, flashcards.

## What changed

- 4 parts (same titles and order), 1,117 words of prose. Each part starts with the answer and ends with "Next action:".
- Part 1 keeps the subject of the video `routing` (section index 0).
- Analogy: the courier of net-01, now between depots (a clerk picks the next depot from the destination; the most exact
  line wins). Same picture for the same idea (addresses and forwarding) as net-01. The old lesson and the video used a
  parcel sorting office with pigeonholes; the pigeonhole picture belongs to fan-out (found-04), so the lesson does not use it.
- Worked example: longest prefix match by hand on the measured table of `client` (the old hex walk of an ICMP Time Exceeded
  came from an old capture with no new run; the lab `IcmpReport` tests still use the four captured frames).
- New keys: `format`, `before` (net-03, net-01), a figure for each part. Removed: `opening`, `closing`, `flashcards`.
- No lab code, test or solution changed. Lab: same 28 tests; 5 steps; 3 hints (5 before).
- Minutes: 55, an estimate: 1,117 words (8.6), try boxes (17), lab 5 steps (15), quiz 5, warmup 1, drill 5, video 4.8.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Longest prefix | For 10.10.1.20, the /24 wins over the /16 and the default, wherever it sits in the table | Compare | Q3: the same table, two ways to read it, a different winner |
| 2 TTL and loops | The TTL drops by one at each router, so a looping packet dies and the sender hears where | Sequence | Q4: the packet goes back and forth in order; the count is the point |
| 3 Traceroute | Each probe dies one router further, and the destination answers Port Unreachable | Sequence | Q4: probe and answer in turns, one hop further each time |
| 4 Path MTU | With the ICMP message dropped, the large download hangs at 0 bytes | Compare | Q3: the same download in two versions; only the message differs |

No isometric scene: Q6 is not the first yes for a part. `figshot.cjs net-04`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3; Linux in Docker)

Runs: `docker compose -p net-04 -f env/net.yml -f <scratch>/port.yml` with all six hosts, `down -v` after.

| Fact | Result |
|---|---|
| Part 1 | table of `client` after the /16 (4 lines); route get 10.10.1.20 `dev eth0`, 10.10.4.40 `via 10.10.1.2`, 1.1.1.1 `via 10.10.1.1`; `router` get 10.10.4.40 `via 10.10.1.1` |
| Part 2 | `ping -t 5`: `From 10.10.1.2 icmp_seq=1 Time to live exceeded`; tcpdump on router2: In ttl 4, Out 3, In 2, Out 1, same id; TTL 64: `From 10.10.3.3 ...`, 63 tunnel crossings, 0.13 ms from first to last capture line |
| Part 3 | before route: hop 1 10.10.1.2, hop 2 10.10.1.1, stars; after: 10.10.1.2, 10.10.3.3, 10.10.4.40; to server without route back: hop 1 one answer of three, stars; with route back: hop 2 10.10.2.20 |
| Part 4 | with drop rule: `hello from ledger`, `curl: (28) Operation timed out after 5011 milliseconds with 0 out of 300000 bytes received`; without: `300000 bytes`; ledger `cache expires 599sec mtu 1400`; ping 1472 `Frag needed and DF set (mtu = 1400)`; ping 1372 passed (1380 bytes); tracepath `Resume: pmtu 1400 hops 3 back 3`; `mtu_expires = 600` |
| Lab | solution 28/28 pass; stubs 28/28 fail |

Facts from sources read in this session: longest match and 0.0.0.0/0 (RFC 4632 5.1); TTL 8 bits, minus at least one,
destroyed at zero (RFC 791); traceroute UDP from port 33434, 3 probes, 30 hops, 16 at once, `*`, stops at port
unreachable (man7 traceroute(8)); DF bit, Fragmentation Needed with next-hop MTU, about 10 minutes aging (RFC 1191);
`mtu_expires` meaning (kernel ip-sysctl).

## Removed claims

| Claim | Reason |
|---|---|
| Van Jacobson wrote traceroute in the late 1980s | No source read |
| BGP; a full table holds around a million blocks | No source read, no run |
| ICMP protocol numbers 6 (TCP) and 17 (UDP) in the text | Not needed; ICMP 1 kept (tcpdump printed `proto ICMP (1)`) |
| Fragmentation costs; IPv6 routers never fragment; RFC 4821 | No source read now (IPv6 is the next lesson) |
| Loops happen for a few seconds when routers disagree | No source read |
| The hex walk of the worked example | Old capture, no new run in this session |

## Spoken lines of the old video `routing` that the new text no longer gives

1. "Think of a chain of parcel sorting offices." and the sorter lines; "A sorting office works the same way. The pigeonhole
   for one street beats the one for the whole city..." The pigeonhole picture is fan-out (found-04); the lesson uses the
   courier depots of net-01. The owner decides if the video stays.
2. "Routers tell each other which blocks they can reach, using a routing protocol called BGP." No source read.
3. "A full table holds around a million blocks." No source read.
4. "Router's table gets a line ... a line typed in by hand for ledger's block": the lab now shows `router` without that
   line first (hop 2 goes to the gateway of Docker), then adds it.

## Not tested

- Traceroute and PMTU on a real internet path or a real VPN (only the lab network).
- Why hop 1 answered one probe of three (ICMP rate limit is a guess; the text says the run does not show why).
- The page in the site build.
