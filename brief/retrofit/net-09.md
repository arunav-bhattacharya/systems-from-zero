# net-09 DNS: how a name becomes an address (format 2)

Generator: `brief/gen/net09.py`. Record: `content/lessons/net-09.json`. Old record: format 1, 5 sections, opening and
closing, an aside, a 9-frame stepper, flashcards. Test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`),
Docker, lab box `sfz-labbox:1` (Ubuntu 24.04, dig 9.18.39, OpenJDK 25.0.5.1). Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09/` (trace1-3.txt, cap.txt, cache.txt, jvm1-3.txt).

## What changed

- 5 parts, the same titles and order (337, 338, 349, 379, 301 words). Each starts with the answer and ends with one
  "Next action:" line. Part 2 (index 1) keeps the subject of the video `dns-resolution`.
- New keys: `format`, `before` (net-06, net-07), `analogy`, `in_your_world`, `mistake`, one figure per part.
  Removed: `opening`, `closing`, `aside`, the stepper, `flashcards`, the record-type table (three types stay in prose).
- Running example: a name moves (lab `ledger.pay.test`, internet `example.com`). The guess is now the measured
  resolver countdown (14 s left after the move), in place of the old 10:00 bank story with no run.
- Part 1 has no try box (`no_try`); the box of part 2 walks the same tree.
- Lab: same task, same files, same 18 tests; 5 steps, 3 hints. Drill answer is read from the solution `readName`.
  No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,704 words (13), boxes (15), lab (15), quiz 5, drill 5, video 4.5.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A name from the right | Each zone knows only who runs the next label to its left | Anatomy | Q2: one piece of text (the name) and its parts (labels and their zones). Q1 no: no numbers to compare |
| 2 Who asks | Only the third server has the address; the first two refer the resolver on | Sequence | Q4: resolver, root, com and hera talk in turns, and the order (referral, referral, answer) is the point. The stub is a note on the resolver, to keep 4 parties |
| 3 The message | A 2-byte pointer names each record, so the 61-byte answer repeats no name | Anatomy | Q2: one piece of data (the 61-byte answer) and its parts, then one record byte by byte. Q1 no: four sizes are labels, not a comparison |
| 4 Copies with expiry | The resolver answers the old address until its 30-second copy runs out | Sequence | Q4: client, resolver and authority in turns; the order (copy, change, old answer, expiry, new answer) is the claim |
| 5 Java and the pool | A pooled connection keeps the old address after each DNS copy runs out | Flow | Q5: one answer goes through four stages (authority, resolver, JVM, pool). Q4 no: nobody answers; Q6 no: stages of one kind |

No isometric scene: question 6 is not the first yes for any part. `figshot.cjs net-09`: 0 problems; wide and phone,
light and dark looked at.

## Measured facts (all on the test Mac)

| Fact in the text | Result | Command |
|---|---|---|
| Solution passes 18 tests; stubs fail 18 | 10 + 8 pass; `18 tests completed, 18 failed` | `./gradlew -q :net:solutionTest --rerun --tests 'sfz.net.l09.*'`, `:net:test` |
| Lab box resolver `127.0.0.11`; root, com, auth steps; 13 root and 13 com NS; NS TTL 172800; A TTL 300; two addresses | root 44/46/52 ms, com 20/19/44 ms, auth 13/9/10 ms; totals 77/74/106 ms | `dig +trace +nodnssec example.com A`, three runs |
| `com` server asked directly: flags `qr`, ANSWER 0, AUTHORITY 2, ADDITIONAL 13 | as in the text | `dig +norecurse @a.gtld-servers.net example.com A` |
| Capture: query 29 B, answer 61 B, ID 0fe0 (4064), flags 0100/8180, `c00c`, TTL 30 from 1.1.1.1 | as in the text | tcpdump box of part 3 |
| Cache: .40 TTL 30; authority .41; resolver 29 then 14 s left; .41 after expiry; NXDOMAIN with SOA TTL 60; resolver keeps "no" 60 s; SOA record itself TTL 3600 | as in the text (Linux in Docker, project `net-09`) | box of part 4; `dig @10.10.1.2 +norecurse pay.test SOA` |
| Compare: authority `qr aa` TTL 30; resolver `qr rd ra` 300 then 294 | as in the text | `dig` in the lab network |
| JVM: new address 20, 21, 21 s after the change; with ttl=0 within 1 s (1, 0, 0) | three runs | box of part 5 |
| Stub reads `/etc/hosts` first | `hosts: files dns` in `/etc/nsswitch.conf` of the lab box | `grep hosts /etc/nsswitch.conf` |

Facts from sources read in this session: RFC 1035 (header, labels of 63 octets, pointer `11` + 14-bit offset, UDP
512 octets, TC flag), RFC 2308 (negative TTL = min of SOA TTL and SOA MINIMUM), RFC 1034 (zones, delegation),
`java.security` of JDK 25.0.5.1 in the lab box (30 s default, negative 10 s), RFC 4033 (DNSSEC gives no
confidentiality), RFC 7858 and 8484 (abstracts), RFC 6891 (truncated response, retry over TCP).

## Removed claims (no run and no source read)

- The root as more than a thousand anycast machines; "a root server is never far away".
- macOS caches in mDNSResponder; Linux libc adds no cache unless systemd-resolved or nscd runs.
- "A resolver is allowed to keep a copy for less than the TTL" as a rule (the text gives only the measured 30 vs 300).
- Resolvers pick a random source port, so a forger must guess about 32 bits (quiz 5 now asks only about the ID).
- The "24 to 48 hours" folklore origin; DNS Flag Day 2020 and 1,232 bytes; the stub waits 5 s before a retry;
  ndots in Kubernetes; providers that answer NOERROR in place of NXDOMAIN; the 10:45 bank story.
- The old capture numbers (ID 39300, 46/48/16 ms, Java start of 2 s) were replaced by new runs.

## Spoken lines of the old video `dns-resolution` that the text no longer supports

1. "It takes three trips: 46, 48 and 16 milliseconds, about a tenth of a second, for every lookup." New runs: 44 to 52,
   19 to 44, 9 to 13 ms; 74 to 106 ms in all.
2. "In the last section, the names were phone books." Part 1 no longer uses phone books; the analogy (directory
   enquiries and three books) is now in "Picture it".
3. "The root is like a very senior manager." A second picture for the same idea; not in the text.
4. "200 seconds later ... says the copy has 100 seconds left." Not measured in this redo (the lab shows 29 and 14 s left).

No line is wrong about the protocol.

## Analogy

Directory enquiries with three phone books, and a card with an expiry for each number: the old video uses the same
picture, so lesson and video agree. It is a daily scene nearest to the topic (a name to a number, someone else looks it
up, the copy goes old). No other course picture means a name lookup.

## Not tested

- The page in the site build. The commands as the learner types them (without `-p net-09`); I ran each with
  `-p net-09` because other writers share Docker.
