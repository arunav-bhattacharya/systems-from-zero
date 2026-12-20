# net-03 IP addresses, subnets and NAT (format 2)

Generator: `brief/gen/net03.py`. Record: `content/lessons/net-03.json`. Old record: format 1, 4 sections (about 2,250 words
of prose), opening, closing, flashcards.

## What changed

- 4 parts (same subjects and order), 1,135 words of prose. Each part starts with the answer and ends with "Next action:".
- Part 3 keeps the subject of the video `nat` (section index 2).
- Part 1 now uses a /20 (the address that Docker gave the lab box in one run), so the edge falls inside a byte. The old
  `172.20.0.2/16` example is out: Docker gave 172.26.0.2/16, 192.168.80.2/20 and 192.168.96.2/20 in three starts, and the
  box tells the learner to use their own address.
- Analogy: an office phone system (extensions, one main number, a switchboard list of open calls, a direct line = port
  forward). A daily work scene near the topic. The old lesson and the video used the mail room of an office building; the
  course keeps a mail room with pigeonholes for fan-out (found-04), so the lesson does not use it for NAT (see video lines).
- New keys: `format`, `before` (net-01, net-02), a figure for each part. Removed: `opening`, `closing`, `flashcards`.
- No lab code, test or solution changed. Lab: same 17 tests, 5 steps, 3 hints (5 before).
- Minutes: 55, an estimate: 1,135 words (8.7), try boxes (16), lab 5 steps (15), quiz 5, warmup 1, drill 5, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Network and host bits | A /20 puts the edge between network and host inside the third byte | Anatomy | Q2: one piece of data (the address) and its parts |
| 2 Same subnet or not | For another network, the frame goes to the router and the IP header keeps the destination | Compare | Q3: the same send in two versions; the bottom card (the frame target) is different |
| 3 NAT | Two hosts on port 41000 leave the router as one address with two ports | Sequence | Q4: four parties in turns; the order (out, rewrite, answer, rewrite back) is the mechanism |
| 4 What the router remembers | One conntrack entry holds both directions and a timer that each packet resets | Anatomy | Q2: one record (a conntrack line) and its parts. Q1 no: the three timeouts differ by 4 orders, a list is clearer |

No isometric scene: Q6 is not the first yes for a part. `figshot.cjs net-03`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3; Linux in Docker)

Runs: `docker compose -p net-03 -f env/net.yml -f <scratch>/port.yml` (client, peer, router, server), `down -v` after;
lab box with `-p net-03`.

| Fact | Result |
|---|---|
| Part 1, box addresses in three starts | 172.26.0.2/16, 192.168.80.2/20, 192.168.96.2/20 |
| Part 1, Python on 192.168.80.2/20 | `192.168.80.0/20 255.255.240.0 192.168.95.255 4096`, 192.168.90.9 True, 192.168.96.1 False |
| Part 2, routes of client | default via 10.10.1.1; 10.10.1.0/24 dev eth0; 10.10.2.0/24 via 10.10.1.2; route get .1.20 no via, .2.20 via 10.10.1.2, 1.1.1.1 via 10.10.1.1 |
| Part 3 | before the rule `curl: (28) Connection timed out after 3003 milliseconds`; after: 2 x `hello from server`; server log 2 x from 10.10.2.2; router tcpdump: client 41000 kept, peer 41000 -> 42405; conntrack 3 entries (2 TIME_WAIT, 1 SYN_SENT UNREPLIED) |
| Part 4 | timeouts 432000 / 120 (time_wait) / 30 (udp); held connection `431997 ESTABLISHED ... dst=10.10.2.2 ... dport=38488`; server `RTNETLINK answers: Network is unreachable`; connect to 10.10.2.2:41000 `Connection refused` |
| Lab | solution 17/17 pass; stubs 17/17 fail |

Facts from sources read in this session: the three private blocks and the filter rule (RFC 1918 section 3); prefix
notation, 0.0.0.0/0 as default route, longest match (RFC 4632 sections 3.1, 5.1); NAT gateway idle timeout 350 s, RST
after it, keepalive below 350 s (AWS docs, "Troubleshoot NAT gateways").

## Removed claims

| Claim | Reason |
|---|---|
| IANA gave out its last blocks in 2011; registries ran out in the 2010s; more phone contracts than IPv4 addresses | No source read |
| Classful addresses (the "first version" of the idea) | Tangent, no source read |
| The public IP from `cloudflare.com/cdn-cgi/trace` | Not run: it prints the public address of the owner |
| Carrier-grade NAT 100.64.0.0/10 in the text | No source read (the lab still has the block in `AddressKind`) |
| iptables MASQUERADE port range options; IPv6 needs no NAT | No source read |

## Spoken lines of the old video `nat` that the new text no longer gives

1. "In the lesson's run, it picked 3417." The new run picked 42405; the text says the port is a free one and can change.
2. "Think of an office building with one street address. Every letter leaves through the mailroom, ..." and the lines that
   map the mailroom, the desks and the ledger. The mail room is now the picture of fan-out (found-04); the lesson uses an
   office phone system. The owner decides if the video stays.
3. "Today there are more mobile phone contracts in the world than that." No source read.
4. "Nearly every NAT you'll meet works this way." The text says the same of home routers and cloud NAT gateways, no source.
5. "The next section shows how long routers wait" Part 4 still gives the timeouts.

## Not tested

- The AWS NAT gateway timeout (from the docs only, no AWS run).
- The Mac-side commands of the old lesson (`ifconfig`, `netstat -rn`, `route -n get`): removed.
- The page in the site build.
