# net-11 HTTP/1.1, HTTP/2 and HTTP/3 over QUIC (format 2)

Generator: `brief/gen/net11.py`. Record: `content/lessons/net-11.json`. Old record: format 1, 4 sections, opening,
closing, stepper, flashcards. Test Mac: Apple M2 Max; lab box (curl 8.5.0, tshark 4.2.2, OpenJDK 25.0.5.1); Homebrew
curl 8.23.0 (ngtcp2 1.26.0) on macOS. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09/`
(h2.txt, hol1-3.txt).

## What changed

- 4 parts, same titles and order (317, 348, 369, 360 words). Part 3 (index 2) keeps the subject of the video
  `http-versions`.
- New keys: `format`, `before` (net-08, net-10), `analogy` (airport baggage belt), `in_your_world`, `mistake`, a figure
  per part. Removed: `opening`, `closing`, the stepper, `flashcards`. Worked example: read the HTTP/2 frames of the
  capture. Drill: decode one frame header (WINDOW_UPDATE) by hand.
- The quiz about ALPN `h2` in the JDK ClientHello is gone (the ALPN list was not captured in this redo).
- Lab: same task, files, 13 tests; 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,394 words (11), boxes (16), lab (15), quiz 5, drill 5, video 4.3.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 HTTP/1.1 | Ten 300 ms requests on one HTTP/1.1 connection take ten times as long | Chart (bars) | Q1: three measured times to compare (3.07, 0.32, 0.33 s) |
| 2 HTTP/2 frames | Each frame names its stream, so frames of many requests can share one connection | Anatomy | Q2: one piece of data (the frame header) and its parts. Q1 no: the numbers are field values |
| 3 One lost packet | One lost segment made all three HTTP/2 requests late, and one HTTP/1.1 request | Chart (bars) | Q1: six measured delays to compare (124 x3, 347, 0, 0) |
| 4 HTTP/3 and QUIC | Over QUIC, a lost packet holds up only its own stream | Compare | Q3: the same three answers and the same loss in two transports; the path stops at another place. Q1 no: the handshake times are two numbers in the text |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs net-11`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| Solution 13 pass; stubs 13 fail | 7 + 6 pass; `13 tests completed, 13 failed` | `./gradlew -q :net:solutionTest --rerun --tests 'sfz.net.l11.*'`, `:net:test` |
| curl -v request and answer, `Re-using existing connection`, Content-Length 24 | as in the text | box of part 1 |
| 10 in a row on one connection | 3.101, 3.063, 3.066 s; 1 connection | box of part 1, three runs |
| 10 parallel HTTP/1.1 | 0.326, 0.318, 0.316 s; 10 connections | same |
| 10 parallel HTTP/2 | 0.328, 0.322, 0.326 s; 1 connection | box of part 2, three runs |
| Capture: frames 4..25, HEADERS 111 / 87 / 87 B, header block 36 / 12 / 12 B, answers in order 3, 1, 5 | as in the text | box of part 2; `-e http2.length` |
| Loss: no loss 0.512 to 0.539 s; HTTP/2 +95, +120, +124 ms on all three; HTTP/1.1 one request +326, +340, +347 ms (c, c, a), the others on time | three runs | box of part 3 (Linux, `tc netem`, `iptables`) |
| curl of the box has no HTTP/3; `alt-svc: h3=":443"; ma=86400` | as in the text | box of part 4 |
| TLS end after connect: TCP 14 to 20 ms; QUIC 0.8 to 1.6 ms | three runs per version | Homebrew curl `-w %{time_connect} %{time_appconnect}` to cloudflare-quic.com |

Sources read in this session: RFC 9113 (TCP head-of-line blocking is not addressed; frames of 16,384 bytes unless the
receiver allows more; initial windows 65,535; WINDOW_UPDATE payload 4 octets; frame layout), RFC 7541 (static table of
61 entries), RFC 9000 (each stream an ordered byte stream placed by stream id and offset; connection IDs for migration),
RFC 9001 (TLS in QUIC), RFC 9204 (QPACK encoder stream), JEP 517 (HTTP/3 in the HttpClient, release 26, `HTTP_3`).

## Removed claims

- Browsers open up to six connections per site; HTTP/1.0 closed after each answer; pipelining history.
- A phone link at 1% loss has several holes a second; 100 ms per stall (no run, no source).
- curl raised its windows to 10 MB and about 1 GB (not checked in this capture).
- HTTP/3 shares: 21% of Cloudflare requests in 2025, 41.1% of websites (W3Techs) in November 2026 (no source read).
- Server push removed by Chrome in 2022; RFC 9218 priorities (Go deeper; no source read).
- The quote attributed to RFC 9000, "only streams with data in that packet are blocked": not found in RFC 9000.
- Old single-run HTTP/3 table (44/100/119 ms ...), replaced by three new runs.

## Spoken lines of the old video `http-versions` that the text no longer supports

1. "Every one of them, about 120 milliseconds late." New runs: 95 to 124 ms (close; "about 120" holds for 2 of 3).
2. "But the unlucky one was 330 milliseconds late." New runs: 326 to 347 ms (holds as "about").
3. "On a phone with 1 percent loss, a busy connection hits several holes a second" No run, no source.
4. "Remember the café with numbered tickets?" and the tray hatch: the course uses a coffee counter with order slips for a
   work queue (found-03), so the lesson now uses the airport baggage belt. The video picture is a second picture for
   the same idea.
5. "Now we drop one segment on purpose, the one carrying stream 1." The lab drops one answer segment; which stream it
   carries was not checked.

## Analogy

The airport baggage belt: bags of many passengers on one belt in one line; one jam stops each bag behind it, also a bag
that is ready. It is a daily scene nearest to head-of-line blocking on one ordered carrier, and it is not used for
another idea in the course. The café pictures of the old lesson collide with the coffee counter of found-03.

## Not tested

- HTTP/3 stream independence under loss (the compare panel follows RFC 9000; no QUIC loss run).
- Connection migration. The ALPN offer of the JDK. The commands without `-p net-09`. The page in the site build.
