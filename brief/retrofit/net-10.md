# net-10 TLS 1.3, certificates and mTLS (format 2)

Generator: `brief/gen/net10.py`. Record: `content/lessons/net-10.json`. Old record: format 1, 5 sections, opening,
closing, stepper, flashcards. Test Mac: Apple M2 Max; lab box `sfz-labbox:1` (Ubuntu 24.04, OpenSSL 3.0.13,
curl 8.5.0, tshark 4.2.2, OpenJDK 25.0.5.1). Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-net-09/`
(plain10.txt, tls.txt, hello-net.txt).

## What changed

- 5 parts, same titles and order (380, 376, 359, 397, 358 words). Part 3 (index 2) keeps the subject of the video
  `tls-handshake`.
- New keys: `format`, `before` (net-07, net-09), `analogy` (passport), `in_your_world`, `mistake`, a figure per part.
  Removed: `opening`, `closing`, the stepper, `flashcards`. The worked example is now "read a TLS failure"; the drill
  is "name the handshake messages" (the old worked/drill kept the stepper frames).
- The 70 ms latency arithmetic (175 ms) is gone: no run. The text keeps round trips: one for TCP, one for TLS.
- Lab: same task, files and 16 tests; 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,870 words (14), boxes (21), lab (15), quiz 5, drill 5, video 5.4.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 What the box reads | Both ends compute the key 2, and the router sees only 8 and 19 | Sequence | Q4: client, router and server in turns; the order (secret, send, compute) is the key exchange. Q1 no: the numbers are values in messages, not a comparison |
| 2 Certificate chain | With no intermediate, the walk from the leaf stops before the root | Compare | Q3: the same check in two versions; the path stops at another place (OK vs error 20) |
| 3 Handshake | The certificate and the signature travel locked, one round trip after the ClientHello | Sequence | Q4: client and server in turns; the order of the messages is the protocol |
| 4 What still shows | The hybrid key share makes the JDK ClientHello larger than one full segment | Chart (bars) | Q1: four sizes to compare (1,614, 1,216, 517, 32) against the MSS 1,460 |
| 5 mTLS | The client learns of a rejected certificate only when it reads the answer | Sequence | Q4: the order (client Finished, server check, alert, error at read) is the surprise |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs net-10`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| Solution 16 pass; stubs 16 fail | 7 + 9 pass; `16 tests completed, 16 failed` | `./gradlew -q :net:solutionTest --rerun --tests 'sfz.net.l10.*'`, `:net:test` |
| Router sees the card number twice (eth0 in, eth2 out), 192 bytes | as in the text (Linux, project `net-09`) | box of part 1 |
| 5^6 mod 23 = 8, 5^15 = 19, 19^6 = 2, 8^15 = 2 | `8 19 2 2` | `python3 -c "print(pow(5,6,23),...)"` |
| pki.sh: SAN `DNS:api.pay.test`, 45 days (Dec 20 to Feb 3), verify OK, without inter error 20 | as in the text | box of part 2 |
| JDK 25 trust store: 117 entries (old lesson: 118) | 117 | `keytool -list -cacerts -storepass changeit \| grep -c trustedCertEntry` |
| Handshake frames 4..20, names with the key log | as in the text | box of part 3 |
| curl hello frame 583 / 517 B payload, x25519 32; JDK hello frame 1680 / 1,614 B payload, shares 4588:1216 + 29:32; server 4588:1120; no ECH extension | as in the text | box of part 4; `tls.record.length` 512 and 1609 |
| Lab network SYN MSS 1,460; JDK hello 1,614 B payload over the lab network | `mss 1460`, `length 1614` | Handshake.java from client to ApiServer on server, tcpdump on router |
| The three errors and the mTLS success | as in the text | box of part 5 |

Note: on the router veth, tcpdump showed the 1,614-byte hello as one piece (the old lesson said two segments). The
text now says only that it does not fit in one full-size segment of MSS 1,460; segmentation on the wire was not seen.

Sources read in this session: RFC 9846 (July 2026, obsoletes 8446; HelloRetryRequest; middlebox compatibility mode;
"no guarantees of non-replay between connections"; records of 2^14 bytes), RFC 9849 (ECH, March 2026), RFC 10024
(August 2026; X25519MLKEM768 = 4588 (0x11EC); shares 1216 = 1184 + 32 and 1120 = 1088 + 32), RFC 5280 (X.509).

## Removed claims

- 70 ms bank, 175 ms and 245 ms (no run). TLS 1.2 needs two round trips (no source read).
- AES-GCM at gigabytes per second per core; a 16-byte tag (no run, no source read).
- Let's Encrypt 90 days now, 64 days in February 2027, 45 days in February 2028 (no source read).
- Roots are kept offline; browsers fetch a missing intermediate (no source read; quiz now says no browser was tested).
- More than 65% of human traffic to Cloudflare uses a hybrid key exchange by April 2026 (no source read).
- "Most of the 0.15 s between frames 4 and 6 is JIT warm-up" (not measured; times not given).
- The JDK hello is cut into two segments in the lab capture (not seen, see above).
- Certificate Transparency, GREASE, service mesh paragraphs of Go deeper (no source read).

## Spoken lines of the old video `tls-handshake` that the text no longer supports

1. "in less than a fifth of a second, a padlock appears." Not measured.
2. "Let's put the bank 70 milliseconds away" and the sums "TCP, 70 milliseconds ... That's 175 milliseconds",
   "The careful way would take 245", and the closing answer "245 milliseconds". Arithmetic on an assumed 70 ms; the
   text now gives round trips, not times.
3. "TLS 1.2, the version before, needed two as well." No source read in this redo.
4. The café cashier who hears the order "in English and in French" is a second picture for the key-share guess; the
   lesson analogy is the passport (the video also uses the passport for the certificate).

No line is wrong about the order of the messages.

## Analogy

The passport: a trusted issuer ties a name to a photo and signs it, and the border check matches the face. It is a
daily scene nearest to a certificate, and the old video already calls the certificate "the bank's passport".

## Not tested

- A browser against the `--chain api.pem` server. `openssl s_client -groups ...` (Go deeper says "not run").
- The commands as the learner types them without `-p net-09`. The page in the site build.
