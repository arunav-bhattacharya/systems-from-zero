# net-05 IPv6 for application engineers (format 2)

Generator: `brief/gen/net05.py`. Record: `content/lessons/net-05.json`. No stage (the task said: do not write one).

## What changed

- 6 parts, 1,820 words of prose. The old 4 sections are now 6 parts: the old section 3 (SLAAC and neighbor discovery)
  is two parts, and the list of code changes of the old section 4 is its own part.
- One running example: a refund service whose allowlist compares `fd00:10:6::10` with what the JVM prints,
  `fd00:10:6:0:0:0:0:10`, on the machines `app` and `api` of the link `dual` in `env/net.yml`.
- New keys: `format`, `before` (net-02, net-03), `analogy`, `in_your_world`, `mistake`. Removed: `opening`, `closing`,
  `aside`, `flashcards`, the stepper of the old section 3, the record `compare` (its ARP and ND captures are now figure 4).
- The first try box starts only `app` and `api` (`up -d app api`), not all of `net.yml`.
- Lab: same task, same files, same 14 tests; 5 steps, 3 hints (old: 5 hints). No lab, test, demo or solution changed.
  The demo `Dial.java` stays in Java: it runs as one file with `java` inside the lab box (JDK 25), with no Gradle.
- Minutes: 65, an estimate: 1,820 words at 130 a minute (14), try boxes 24, lab 15, quiz 5, warmup 1, drill 5. No video.
- Spelling "neighbor" (US), as in the RFC names and the rest of the course.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Writing an address | Four zero groups become ::, so 39 characters shrink to 13 | Anatomy | Q2: one piece of data (the address) and its parts (groups, prefix, interface ID, the zero run). Q1 no: no numbers to compare |
| 2 Several addresses | The kernel flips one bit of the MAC and adds ff fe to make the interface ID | Anatomy | Q2: one piece of data (the MAC) and how its bytes become the interface ID. The table of kinds is a Markdown table (five items, same properties) |
| 3 SLAAC | app builds its global address alone, and the router keeps no list | Sequence | Q4: app, the router and the other cards talk in turns, and the order (RA, then DAD, then the route) is the protocol |
| 4 Neighbor discovery | Neighbor discovery asks one group, so only the card of api takes the question | Compare | Q3: the same question in two versions (ARP and ND); the drawing shows arrows to three cards or to one |
| 5 Happy Eyeballs | curl falls back to IPv4 in 0.2 s, and the JVM waits 3 s and fails | Compare | Q3: the same connect in two versions; the drawing shows one path or two. Q1 no: the figure needs two numbers (0.20 s, 3.0 s); 134.2 s stays in the text and caption |
| 6 Five places | (no figure) | none | Five checks with the same three properties: a numbered list (the "table" rule) |

No isometric scene: Q6 is not the first yes of any part (the machines of the link have a place, but each part asks about
data, order or a difference first). `figshot.cjs net-05`: 0 problems; wide and phone, light and dark looked at.

## Measured (test Mac: Apple M2 Max; Linux = lab box image `sfz-labbox:1`, kernel 6.12.76-linuxkit, in Docker 29.5.3)

All boxes ran in `docker compose -p net-05 -f env/net.yml` (own project; `down -v` after). Raw output in
`/private/tmp/claude-501/s/683815132202/scratchpad/w-net-05/`.

| Fact | Result | Command |
|---|---|---|
| `app` addresses: `fd00:10:6::10 ... nodad`, `fe80::c479:4ff:fe29:1405` | as in the text | box 1 |
| Python `exploded`, `compressed`, `2001:db8::1:0:0:1` (tie) | as in the text | box 1 |
| MAC `c6:79:04:29:14:05` -> `fe80::c479:4ff:fe29:1405`; api `fe80::e4a7:d8ff:fe37:ed43` | as in the text | box 2 |
| ping with no zone: warning, 100% loss; with `%eth0`: reply 0.097 ms | as in the text | box 2 |
| SLAAC: RS, RA, DAD from `::` to `ff02::1:ff29:1405` 0.35 s after the RA; `2001:db8:6:0:c479:4ff:fe29:1405`; route `proto ra expires 1794sec` | as in the text; each line seen twice (Docker bridge) | box 3 |
| ND: NS to `33:33:ff:00:00:20` / `ff02::1:ff00:20`, NA from `e6:a7:d8:37:ed:43`, REACHABLE | as in the text | box 4 |
| `getent ahosts api`: IPv6 first | as in the text | box 5 |
| curl 8.5.0, IPv6 dropped: connected over IPv4 after 0.204, 0.207, 0.201 s | 3 runs | box 5 |
| `Dial.java` default: IPv4 first, connected in 2 ms (3 runs) | as in the text | box 5 |
| `Dial.java` with `preferIPv6Addresses=true`, IPv6 dropped: `SocketTimeoutException` after 3009, 3015, 3011 ms | 3 runs | box 5 |
| Plain IPv6 connect to the dropped port: `TimeoutError 110` after 134.2 s (3 runs); `tcp_syn_retries = 6` | 3 runs | Python socket in `app` |
| `[fd00:10:6::20]` works; no brackets: `curl: (3) URL rejected: Port number was not a decimal number between 0 and 65535` | as in the text | box 6 |
| api log: `::ffff:10.10.6.10` | as in the text | box 6 |
| string compare False, address compare True; 45 characters; 18,446,744,073,709,551,616 in a /64 | Python | box 6 and scratch |
| Drill and quiz 1 answers | Python `ipaddress` | scratch |
| Lab: stubs 14 of 14 fail; solution 14 tests, 0 failures | `./gradlew -q :net:test` / `:net:solutionTest --tests 'sfz.net.l05.*'` |

Sources read in this session: RFC 5952 sec. 4 and 5 (canonical form, IPv4-mapped text); RFC 4291 (fe80::/10, modified
EUI-64, solicited-node prefix, several addresses on one interface); RFC 8305 (250 ms recommended); RFC 6105 (RA Guard,
marked "Not measured" in the text); JDK 25 net-properties (`preferIPv6Addresses` default false, `true`, `system`).
Lines with a source and no run: RA Guard; JDK property values; the 250 ms of RFC 8305; Go deeper (RFC 8200 header and
1,280 bytes, RFC 4861 M and O flags, not re-read in detail); the table of kinds (RFC 4291, RFC 4193).

## Removed claims (no run, no source read now)

- Cloudflare 2025: 29% of dual-stack requests over IPv6, 67% in India.
- IANA gave away its last free IPv4 blocks in 2011.
- Chrome and Firefox give IPv6 a 300 ms head start (curl's 200 ms is now measured: 0.20 s).
- macOS, Windows and phones use random interface IDs (RFC 7217, RFC 8981); the `ifconfig en0` step of the old box (no IPv6 on the test Mac's network was checked).
- Android does not take DHCPv6 addresses; NAT64/DNS64 (old Go deeper).
- Old pid/MAC values (`12:fc:01:3b:eb:52`, `ea:cd:e9:43:37:ae`) replaced by this run's values.

## Video

The lesson has no video in `content/videos.json`. No spoken line to check.

## Not tested

- The text of each "Expect" on a Linux host other than the Docker Desktop VM.
- The page in the site build (not run, as the task says).
