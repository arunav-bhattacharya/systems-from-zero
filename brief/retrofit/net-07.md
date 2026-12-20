# net-07 TCP connections: handshake, states and TIME_WAIT (format 2)

Generator: `brief/gen/net07.py`. Record: `content/lessons/net-07.json`. No stage.

## What changed

- 5 parts, 1,662 words of prose. Titles and order kept; the video `tcp-handshake` stays at part 1.
- Running example: a card reader sends `AUTH 4242 100.00` to an echo server on port 9000; a payments program opens a
  connection for each payment to the bank.
- All boxes now run inside one lab box on `127.0.0.1` (old: `client` and `server` of `env/net.yml`). Reason: the
  subnets of `net.yml` are fixed and another writer had them up; the lab box needs no fixed subnet. So the capture of
  the text has new numbers (ISN 4230148852 / 3745111724, port 58790). The lab still replays the old capture
  between two machines (ISN 244700535, port 50744); the lab step says so.
- New: part 3 has a measured bar chart of the three connect failures (`Connect.java`); part 4 has a CLOSE-WAIT leak box;
  part 5 runs out of ports in `box-priv` with 10 ephemeral ports.
- New keys: `format`, `before` (net-06, net-02), `analogy` (phone call on a bad line, the picture of the video),
  `in_your_world`, `mistake`, `worked` (seq/ack by hand). Quiz `from` is net-06.
- Lab: same task, files, 14 tests; 5 steps, 3 hints. No lab, test, demo or solution changed.
- Minutes: 60, an estimate: prose 12.8, try boxes 18, lab 15, quiz 6, drill 4, video 5.1 (306 s).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Handshake | Three segments swap two sequence numbers before the first byte of data | Sequence | Q4: two parties in turns, and the order is the point |
| 2 listen/accept | connect() returns before the server program calls accept() | Sequence | Q4: three parties; the order (ACK, connect returns, accept later) is the claim |
| 3 Connect failures | A refused connect fails at once, and a dropped SYN waits for the full timeout | Bars | Q1: four measured times on one scale |
| 4 Closing | The server stays in CLOSE-WAIT until its program calls close() | Sequence | Q4: FIN/ACK in turns with the state of each side |
| 5 TIME-WAIT | A new connection for each payment runs out of ports, and one reused connection does not | Compare | Q3: the same 12 payments in two versions |

No isometric scene: no part has Q6 as its first yes (connections and states have no place). `figshot.cjs net-07`:
0 problems; wide and phone, light and dark looked at.

## Measured (test Mac: Apple M2 Max; Linux = lab box `sfz-labbox:1`, kernel 6.12.76-linuxkit, JDK 25.0.5.1)

Runs: `docker compose -p net-07 -f env/labbox.yml run --rm -T box|box-priv ...` (`-p net-07b` for the SYN retry run).
Raw output in `/private/tmp/claude-501/s/683815132202/scratchpad/w-net-05/` (`tcp1.txt`, `tcp2.txt`, `states.txt`,
`tw.txt`, `closewait.txt`, `synretry.txt`).

| Fact | Result |
|---|---|
| Box 1: 10 segments, numbers as in the expect; SYN-ACK 40 µs after SYN; client 58790 in TIME-WAIT; LISTEN Send-Q 5 | one run |
| sysctl: somaxconn 4096, tcp_syn_retries 6, tcp_fin_timeout 60, tcp_tw_reuse 2 | in the box |
| `States.java`: LISTEN Recv-Q 1 / Send-Q 50 after connect; 0 after accept; FIN-WAIT-2 + CLOSE-WAIT; TIME-WAIT | 3 runs, same states |
| `Connect.java`: connected 0 to 1 ms; refused 0 ms (RST at once); timeout 5006/5007/5011 ms (SYN again at about 1 s gaps); no route 3098/3077/3065 ms (3 ARP requests) | 3 runs |
| No connect timeout, dropped port: 134.9 s, 3 connects; SYN gaps 1,1,1,1,1,2,4,8,16 s | one run of 3 parallel connects |
| CLOSE-WAIT box: 3 server sockets in CLOSE-WAIT, Recv-Q 8; 3 clients in FIN-WAIT-2 | one run |
| Ports box: 11 and 12 failed, `Cannot assign requested address`; 10 TIME-WAIT, `timewait,59sec`; 0 after 70 s; 12 lines over one connection, 1 TIME-WAIT | one run |
| Lab: stubs 14 of 14 fail; solution TcpEndpointTest 9 + TcpHeaderTest 5, 0 failures | `:net:test`, `:net:solutionTest --tests 'sfz.net.l07.*'` |
| 28,232 ports / 60 s = 470 a second | arithmetic from the Linux docs range |

Sources read in this session: RFC 9293 (ISN = 4 µs clock + keyed function of the 4-tuple; MSL 2 min, TIME-WAIT 2×MSL;
eleven states; SYN and FIN each use one number); Linux ip-sysctl docs (tcp_tw_reuse 0/1/2, default 2 = loopback only;
tcp_syn_retries 6 ≈ 131 s; somaxconn 4096; ip_local_port_range 32768 to 60999). Lines with a source and no run: the
ISN formula; MSL 2 min; full accept queue stops answering SYNs (somaxconn, listen(2)); `SO_LINGER` 0 sends RST;
SYN cookies (deeper, Linux docs `tcp_syncookies`).

## Removed claims (no run, no source read now)

- Old numbers of the capture between two `net.yml` machines in the text (kept only in the lab, as a fixture).
- Windows and macOS TIME-WAIT values; the cost of a TIME-WAIT record in bytes.

## Video `tcp-handshake` (part 1): lines to check

No line names a key or a date. None is false, but these do not match the new text:

- "244,700,535", "536", "691", "553", "port 50744": the old capture. They match the lab fixture, not the capture of the text.
- "On the lab network, that's a tenth of a millisecond": not measured now (loopback in the box: 40 µs).
- "TCP's rules mix a fast clock with the ports and a secret": confirmed by RFC 9293.

## Not tested

- The `net.yml` two-machine path of the old boxes; a real router queue holding an old segment; a full accept queue.
- Windows and macOS clients.
