# net-02 The link layer: Ethernet, MAC addresses and ARP (format 2)

Generator: `brief/gen/net02.py`. Record: `content/lessons/net-02.json`. Old record: format 1, 4 sections (about 2,370 words
of prose), opening, closing, flashcards.

## What changed

- 4 parts (same subjects and order as the old sections), 1,236 words of prose. Each part starts with the answer and ends
  with one "Next action:" line.
- Part 3 keeps the subject of the video `arp` (section index 2).
- One running example: `client` wants to reach `peer` (10.10.1.20) on `lan` of `env/net.yml`.
- Analogy: a new colleague calls across an open-plan office for Priya, she waves, both note the desk, and people move desks.
  A daily work scene near the topic: name = IP, desk = MAC, the call = broadcast, the note = cache, moving desks = stale
  entries, anybody can wave = no check. The old lesson and the video used a barista who calls a name. The course now
  keeps the coffee counter for a work queue and retries (found-03), so the lesson does not use it here (see the video lines).
- The MTU pings (1472 and 1473 bytes) are out: net-01 gives the MTU and net-04 the path MTU. They ran: 1472 got an
  answer, 1473 gave `ping: local error: message too long, mtu=1500`.
- New keys: `format`, `before` (net-01), a figure for each part. Removed: `opening`, `closing`, `flashcards`.
- No lab code, test or solution changed. Lab: same 16 tests, 5 steps, 3 hints.
- Minutes: 55, an estimate: 1,236 words (9.5), try boxes (14), lab 5 steps (15), quiz 5, warmup 1, drill 4, video 4.0.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Reading a MAC | Two bits of the first byte say: one card, and a software address | Anatomy | Q2: one piece of data (the first byte) and its parts (bits) |
| 2 The switch | The switch floods a broadcast, and sends a frame for a known MAC to one port | Compare | Q3: the same switch in two versions; the drawing shows an arrow to two cards or to one. Q1, Q2 no |
| 3 ARP | The ARP question carries the asker and a target MAC of zeros | Anatomy | Q2: one message and its fields. The exchange order is in the text and the video |
| 4 Expiry | An old entry is checked with a question to one card before the kernel drops it | Flow | Q5: one entry changes state. Q4 no: one thing, nobody answers in turns |

No isometric scene: Q6 is not the first yes for a part (the switch part is a compare first). `figshot.cjs net-02`: 0 problems;
light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3; Linux in Docker)

Runs: `docker compose -p net-02 -f env/net.yml -f <scratch>/port.yml` (client, peer, router), `down -v` after; lab box with
`-p net-02`.

| Fact | Result |
|---|---|
| Part 1, two box starts | fe:97:91:93:68:53 (first octet 254) and 02:94:33:66:f7:06 (2); I/G 0, U/L 1 both times |
| Part 2, peer listens | 4 ARP broadcast lines (who-has 10.10.1.2, then 3 x who-has 10.10.1.99 at :38.29, :39.32, :40.33), no ICMP; pings to router: 2 replies |
| Part 2, Linux bridge in `box-priv` | `ageing_time 30000`; after one ping, `bridge fdb` listed 2 learned MACs |
| Part 3, ARP box (with `tcpdump -l`) | Request seen twice on client, Reply `10.10.1.20 is-at be:b9:23:3a:87:27`; client cache REACHABLE; peer `10.10.1.10 ... DELAY` |
| Part 4 | REACHABLE, then STALE after `sleep 50`; ping .99: 3 x `From 10.10.1.10 ... Destination Host Unreachable`, entry FAILED; sysctl base_reachable_time_ms 30000, delay_first_probe_time 5, ucast_solicit 3, mcast_solicit 3, gc_stale_time 60 |
| Lab | solution 16/16 pass; stubs 16/16 fail |

The first run of the ARP box printed no tcpdump lines (`tcpdump` without `-l`, killed with output in its buffer, no tty).
The box now has `-l`, and that version ran as given.

Facts from sources read in this session: OUI, group bit, local bit (RFC 7042 section 2.1); field order, op codes, the
merge and "add if I am the target" rules (RFC 826); 15 to 45 s, 5 s delay, 3 probes (arp(7)); ARP announcement = gratuitous
ARP, ARP probe (RFC 5227 sections 1.1, 3, 4); bridge learning and flooding on by default, ageing 300 * USER_HZ (kernel
docs, bridge.html).

## Removed claims

| Claim | Reason |
|---|---|
| "The first Ethernet, in the 1980s, was one long cable"; 281 trillion addresses | No source read; not needed |
| Hubs | Tangent |
| Docker "hairpin mode" makes the question show twice | No source; the text keeps the measured fact (twice on client, once on peer) |
| Keepalived sends gratuitous ARP; MetalLB | No source read |
| "Private Wi-Fi address" details of phones | Kept in one sentence without numbers |
| Switch ARP inspection, IPv6 Neighbor Discovery (Deeper) | No source read in this session |

## Spoken lines of the old video `arp` that the new text no longer gives

1. "So let's borrow a trick from a café at lunchtime. The barista calls out, "Flat white for Sam!"" and the lines that map
   the barista to the client, Sam's name to the IP and Sam's face to the MAC. The coffee counter is now the picture of a
   work queue and retries (found-03); the lesson uses the office call for ARP. The owner decides if the video stays.
2. "It would be out of date by Tuesday." Joke, no fact.
3. "it has done that job since 1982." RFC 826 is dated November 1982; the text does not give the year.
4. "The lesson's Go deeper shows what an attacker does with that." Go deeper still names ARP spoofing in one sentence.
5. "The next section shows how." Part 4 still shows it.
No line is wrong about the protocol.

## Not tested

- The Mac-side commands of the old lesson (`ifconfig en0`, `arp -an`): removed.
- `ip neigh` reaching PROBE and then FAILED for an old entry: the text gives it from arp(7); the run showed REACHABLE, STALE,
  DELAY, and FAILED for an address with no owner.
- The page in the site build.
