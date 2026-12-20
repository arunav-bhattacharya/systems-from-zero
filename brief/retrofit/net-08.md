# net-08 TCP performance: windows, congestion control and Nagle (format 2)

Generator: `brief/gen/net08.py`. Record: `content/lessons/net-08.json`. No stage.

## What changed

- 4 parts, 1,481 words of prose (old: 2,387). Titles and order kept; the video `tcp-congestion` stays at part 3.
- Running example: a nightly copy to a bank 70 ms away; a payments client with write-write-read requests.
- All boxes run in one lab box on `127.0.0.1` (old part 3 used `client` and `peer` of `env/net.yml`, whose fixed
  subnets another writer held). The bottleneck is netem on `lo`: 25 ms each way, 20 Mbit/s, 100 packets.
- The pause-the-reader box now uses `nc -d -l` and an endless writer: as the old box was written, 100 MB on loopback
  finished before `kill -STOP`, and the backgrounded `nc -l` without `-d` exited.
- The stepper of old part 3 is gone; the video and the drill give the Reno sawtooth. New: `analogy` (the warehouse and
  vans of the video), `in_your_world`, `mistake`, `worked` (speed limit and window scale by hand). Quiz `from` is net-07.
- Lab: same task, files, 15 tests; 5 steps, 3 hints (old: 4 steps, 5 hints). No lab, test, demo or solution changed.
- Minutes: 55, an estimate: prose 11.4, try boxes 14, lab 15, quiz 6, drill 4, video 4.7 (280 s).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Window | Speed follows the window, and a size set by hand caps it | Bars | Q1: four measured speeds on one scale |
| 2 Flow control | A paused reader fills two buffers, and then the writer blocks | Flow | Q5: bytes go through stages; the accent is the zero window |
| 3 Congestion | CUBIC grew the window to 186, cut it to 137 at a loss, and went flat at 196 | Bars | Q1: measured cwnd at six moments (the video draws the Reno sawtooth) |
| 4 Nagle | The body waits about 40 ms in the client for a delayed ACK | Sequence | Q4: two parties in turns; the order of the waits is the claim |

No isometric scene: windows and timers have no place. `figshot.cjs net-08`: 0 problems; wide and phone, light and dark looked at.

## Measured (test Mac: Apple M2 Max; Linux = lab box `sfz-labbox:1`, kernel 6.12.76-linuxkit, JDK 25.0.5.1)

Runs: `docker compose -p net-08 -f env/labbox.yml run --rm -T box|box-priv ...`. Raw output in
`/private/tmp/claude-501/s/683815132202/scratchpad/w-net-05/` (`win.txt`, `pause.txt`, `cwnd.txt`, `loss.txt`, `nagle.txt`).

| Fact | Result |
|---|---|
| `Window.java` with netem 25 ms: ping avg 62.8/60.6/65.6 ms; 16 KB 0.35 MB/s ×3; 64 KB 1.33/1.29/1.36; 1 MB 3.17/3.19/2.53; auto 19.32/2.08/11.08 | 3 runs |
| rmem_max 212992; tcp_rmem 4096 131072 6291456; congestion control `cubic`, available `reno cubic` | sysctl in the box |
| SYN and SYN-ACK carry `wscale 7`; third segment `win 512` | one capture |
| Pause box: Recv-Q 1,471,867; Send-Q 2,771,589 = notsent; `rwnd_limited:2965ms(89.6%)` | one run |
| cwnd box: 10, 77, 169 (ssthresh 163), 186, 137 (ssthresh 137), flat 196; netem dropped 2 of 14,355 | one run |
| 10 MB across 50 ms: 1.14/2.13/2.10 s; with 1% of data segments dropped (iptables statistic): 20.78/21.33/24.17 s | 3 runs each |
| `Nagle.java`: medians 42.86/42.87/42.96 ms; with TCP_NODELAY 0.02/0.05/0.05 ms | 3 runs |
| Lab: stubs 15 of 15 fail; solution NagleTest 8 + RenoTest 7, 0 failures | `:net:test`, `:net:solutionTest --tests 'sfz.net.l08.*'` |
| 0.94 MB/s, 8.75 MB, 62 KB, wscale 8 | arithmetic in the text |

Sources read in this session: RFC 7323 (window scale option, shift count); RFC 5681 (slow start, avoidance, fast
retransmit, timeout); RFC 6928 (10 segments, 14,600 B); RFC 9438 (beta 0.7, C 0.4, default in Linux, Windows and Apple
stacks, HyStart++); Jacobson 1988 (October 1986, LBL to UC Berkeley, 32 Kbps to 40 bps); RFC 896 (inhibit new small
segments while data is unacknowledged); RFC 1122 4.2.3.2 (delay under 0.5 s); RFC 9293 (persist timer, in-order
delivery); socket(7) (SO_RCVBUF doubled, read for net-06). Lines with a source and no run: these facts; the persist
probe; head-of-line blocking (deeper).

## Removed claims (no run, no source read now)

- CUBIC default on Linux "since 2006"; BBR and BBRv3 as an Internet-Draft.
- Netty, Kafka and PostgreSQL clients turn on TCP_NODELAY; Linux delayed ACK "at least 40 ms" as a rule (now a measured ~43 ms).
- The Mac runs of `Window.java` and `Nagle.java` (not run); quick-ACK mode for the first request.
- 70 ms as the round trip between the US coasts (kept only as an example value).

## Video `tcp-congestion` (part 3): lines to check

No line names a key or a date of the lesson. Wrong or not confirmed:

- "A link between two university sites at Berkeley": the paper names LBL (a laboratory) and UC Berkeley.
- "Its default since 2006 is CUBIC": the year has no source read now (RFC 9438 gives none).
- "On the lab network, with a 50 millisecond delay, a 10 megabyte download took about 2 seconds ... about 20": the new
  run on loopback agrees (1.1 to 2.1 s, 20.8 to 24.2 s); it was not run on `env/net.yml`.

## Not tested

- The two-machine `env/net.yml` path; a real router bottleneck; Reno on the live kernel (only CUBIC ran).
- macOS behaviour of Nagle and delayed ACK.
