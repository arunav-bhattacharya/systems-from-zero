# net-01 What happens when you curl a URL

## Measured
In the cloud: Linux x86_64, Docker, 31 December 2026. `labs/env/net/cityline.sh` starts a phone (`client`), a router and a server with the names and the tickets. Scripts and logs are in `brief/runs/net-01/`.

| Fact | Log |
|---|---|
| Round trip: 10.9 ms (office, `way 10`), 501 ms (platform, `way 500`) | `film.log` |
| New connection, 500 ms: name 0.502, connection 1.002, key 1.508, answer 2.029 s. Office: 69 to 85 ms | `film.log` |
| Open connection: 0.521 s, with 0 for name, connection and key | `film.log` |
| The request has 90 bytes, the packet 156 (14 + 20 + 32 + 90) | `film.log` |
| One packet on both sides of the router: new MAC addresses, TTL 64 and 63, the same id 23873 | `film.log` |
| The log of the server: 20 ms for each ticket | `film.log` |
| Each box of the page, in one shell from the start to the end | `boxes.log` |
| The 12 lab tests with the solution: all pass | `tests.log` |

- The kernel of the cloud computer has no netem. So `labs/env/net/way.py` holds the packets in the router. It works on each computer with Docker.
- On Linux with Docker 28 or newer, packets between two Docker networks need `sysctl -w net.bridge.bridge-nf-call-iptables=0`. On the Mac (Docker Desktop) it was not necessary in the older runs of `env/net.yml`. Not tested there with the new script.
- The image in the cloud was Ubuntu 24.04 with the network tools, and not the full `env/labbox`.

## From documentation
- One round trip for TLS 1.3, two for TLS 1.2, 0-RTT: RFC 8446. QUIC: RFC 9000, 9001. TCP: RFC 9293.
- 5 ms for 1,000 km in a glass cable: arithmetic with 200,000 km a second.

## To run
- The voice of the diagram: the page has the sound of the older diagram with 5 steps, and the new one has 7.

## Changed against the plan
- 22 steps. The comparison is the telephone in steps 3 and 4. The parcel of the plan is out: one film has one comparison.
- The old page used `example.com`. The new one uses the small network, so each reader gets the numbers of the film.
- Packets and streams (`write()` and `read()`) went out of the page: net-04 and net-06 have them.
- The interactive box (open each header by hand) is not made.

## For the drawer
- Colours: clay = a closed barrier or lost time, green = open or work, blue = the packet of Ivo. Name, connection and key have the same three signs in each step.
- The four blocks of 500 ms have one scale in steps 15, 16 and 17.
- MAC addresses in step 9 and 11 are short: the last two parts, such as `5a:55`. Before the router `5a:55 > 58:8c`, behind it `fa:1c > 5e:ed`.
- Typed commands: 10.1, 16.1, 22.4. All others appear.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| request, response, server, log | known (found-02) | 2 | 1 |
| response time, work and way | known (found-02) | 2 | 1 |
| IP address, DNS | new | 5 | 2 |
| port | new | 6 | 2 |
| packet | new | 7 | 3 |
| router | new | 8 | 3 |
| MAC address | new | 9 | 3 |
| header | new | 10 | 4 |
| TTL | new, without its name in the film | 11 | 4 |
| round trip | new | 12 | 5 |
| connection (TCP) | new | 13 | 5 |
| encryption (TLS) | new | 14 | 5 |
| four trips | new | 15, 16 | 6 |
| keep-alive, client | new | 17, 18 | 7 |

## Film
- Files: `scenes0.js` (opening: a lane with three barriers in front of the server), `scenes1.js` (2 to 9), `scenes2.js` (10 to 16), `scenes3.js` (17 to 22), `parts.js` (helpers `KIT.tn`; `t.trip` is one round trip as a block), `signs.txt` (52 signs).
- A fresh helper looked at all slides: 15 points, all repaired (order of the barriers, the filter of tcpdump, one lost packet, code that connects when the page opens).
- Ivo is `cu21` (place `cu8-platform`), Tom is the developer, the shop in the telephone story is `cu17`.
- After a change of the word of a sign, or of a sentence with a sign: make `parts-cues.js` empty with `(function(){})();`, then run `cv.py <film> signs`. If not, the page stops while it loads, with no error text. A command in a terminal must not have the letter `&`: the colours of commands do not find it.

## Check
2026-12-31, on the Mac: all slides again with the real word times. The record is closed.
