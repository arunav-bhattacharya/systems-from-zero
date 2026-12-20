"""The stage of lesson net-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop. Anna's card reader calls the bank to send `AUTH 4242 100.00` to port 9000, on a bad line.
2. The people: Anna (the client, the card reader), Mia (the kernel of the bank, who answers each call), and Ben (the
   server program, who picks up a call from hold).
3. The stake: payments stop. Calls fail with three different errors, and later Anna cannot call at all.
4. The search: one call, from near: three lines to open it, the hold room, the kind of each failure, and the two
   goodbyes at its end.
5. The first fix: a new call for each payment. It looks clean, and each hung-up line stays busy for 60 seconds, so
   calls 11 and 12 fail. Kernel settings (`tcp_tw_reuse`, `SO_LINGER` 0) look like fixes and are not.
6. The turn: keep one call open and send many payments on it (a pool, keep-alive). Set a connect timeout, and read
   the kind of each error. A count of CLOSE-WAIT that grows is a program that does not hang up.
7. The return: the shop again, with one open call and one line in TIME-WAIT. In your code: how many TIME-WAIT lines
   does your service hold?

The picture is the analogy of the lesson (its key `analogy`): a phone call on a bad line. The start takes three
lines, each side says that it is done, and the side that hangs up first stays near the phone for a minute. Mia, the
receptionist of the bank, is the kernel: she answers the call before Ben knows about it. Each number of the stage is a
number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Mia's desk is on the centre line at the back; Anna's
desk and Ben's desk are a mirror pair, linked to Mia along u = -4 and v = 4. The hold room stands beside Ben, and the tally of
lines in TIME-WAIT mirrors it beside Anna. Anna's timer is on the centre line at the front.
"""

A_M, M_B = "am", "mb"     # Anna to Mia (the line), Mia to Ben (the hand-over)

SHOW = ["anna", "mia", "ben", "hold", "lines"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. Anna sits at a desk with a telephone on the left. Mia, the receptionist of the bank, "
           "sits at a desk at the back, and Ben sits at a desk with a telephone on the right. A room for calls on "
           "hold stands behind Ben's line. A tally of lines in TIME-WAIT stands behind Anna, and a timer stands at the front.",
    "legend": [["a line: SYN, data or FIN", "msg"], ["an answer: ACK", "back"], ["a reset: RST", "poison"],
               ["a call with no answer", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -236, 340, 386]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -214]},
        "left": {"wide": [-218, -86], "phone": [0, -188]},
        "right": {"wide": [218, -86], "phone": [0, -162]},
    },
    "things": {
        "mia": {"kind": "ServiceDesk", "at": [-4, 4], "phone": [-6, 6], "name": "Mia, kernel", "tag": "over",
                "opts": {"sign": "9000", "skin": "medium", "hair": "#2b211c", "bun": True}},
        "anna": {"kind": "CallDesk", "at": [-4, -9], "phone": [-6, 0], "name": "Anna, reader",
                 "opts": {"skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "ben": {"kind": "CallDesk", "at": [9, 4], "phone": [2, 6], "name": "Ben, server",
                "opts": {"skin": "deep", "hair": "#1f1a17", "glasses": True, "shirt": "blue"}},
        "hold": {"kind": "PhoneRoom", "at": [12, 7], "phone": [6, 0], "name": "On hold", "opts": {"calls": 0}},
        "lines": {"kind": "Tally", "at": [-7, -12], "phone": [0, -6], "name": "TIME-WAIT lines",
                  "opts": {"total": "0", "marks": 0}},
        "timer": {"kind": "Stopwatch", "at": [5, -5], "phone": [4, -4], "name": "Anna's timer"},
    },
    "links": {
        A_M: ["anna", "mia", {"heads": "both"}],
        M_B: ["mia", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the handshake
            "part": 0,
            "title": "Three lines open the call, and each side gives its own number",
            "chips": ["SYN, SYN-ACK, ACK", "ISN 4230148852 and 3745111724", "One round trip before the first byte"],
            "show": SHOW,
            "beats": [
                {"say": "Anna's card reader calls the bank, where Mia answers. The line is bad, so both sides check first.",
                 "mark": ["anna"],
                 "notes": [["top", "AUTH 4242 100.00 to port 9000", "plain"]]},
                {"say": "Anna asks if Mia hears her, and her numbers start after 4230148852. In the code, it is a SYN.",
                 "voice": "Anna asks if Mia hears her, and gives the start of her numbers. In the code, it is an S Y N.",
                 "mark": ["anna"], "move": [[A_M, "msg", 0]],
                 "notes": [["left", "SYN: my bytes start after 4230148852", "plain"]]},
                {"say": "Mia says yes, and her numbers start after 3745111724. Anna says yes, and the call is open.",
                 "voice": "Mia says yes and gives her own start. Anna says yes, and the call is open.",
                 "mark": ["mia"], "move": [[A_M, "back", 0, "back"], [A_M, "msg", 1400]],
                 "notes": [["top", "SYN-ACK, then ACK", "mint"]]},
                {"say": "Why a random start? A late word from an old call must not fit the new one.",
                 "mark": ["mia"],
                 "notes": [["top", "an old segment can arrive late", "danger"]]},
                {"say": "That costs one round trip: 40 microseconds here, 70 ms to a bank. Who picks up there?",
                 "voice": "That costs one round trip: forty microseconds here, seventy milliseconds to a bank. Who picks up there?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 2, part 2: listen, accept and the queue
            "part": 1,
            "title": "Mia answers the call, and Ben takes it off hold later",
            "chips": ["`listen()`, then `accept()`", "`Recv-Q 1` until accept, backlog 50",
                      "A full queue stops new answers"],
            "show": SHOW,
            "beats": [
                {"say": "Ben tells Mia to answer each call to port 9000. In the code, that is `socket()`, `bind()` and `listen()`.",
                 "voice": "Ben tells Mia to answer each call to port nine thousand. In the code, that is socket, bind and listen.",
                 "mark": ["ben"],
                 "notes": [["right", "LISTEN on port 9000", "sand"]]},
                {"say": "Mia opens the call alone and puts it on hold. Anna's `connect()` returns now, before Ben knows.",
                 "voice": "Mia opens the call alone and puts it on hold. Anna's connect returns now, before Ben knows.",
                 "mark": ["hold"], "set": {"hold": {"calls": 1}},
                 "move": [[A_M, "msg", 0], [A_M, "back", 900, "back"], [A_M, "msg", 1800]],
                 "notes": [["right", "LISTEN Recv-Q 1", "plain"]]},
                {"say": "Ben takes the call off hold with `accept()`, and the hold count is 0 again.",
                 "voice": "Ben takes the call off hold with accept, and the hold count is zero again.",
                 "mark": ["ben"], "set": {"hold": {"calls": 0}}, "move": [[M_B, "msg", 0]],
                 "notes": [["right", "after accept: Recv-Q 0", "mint"]]},
                {"say": "The hold room takes 50 calls, the Java default. If Ben stops picking up, Mia stops answering.",
                 "voice": "The hold room takes fifty calls, the Java default. If Ben stops picking up, Mia stops answering.",
                 "mark": ["hold"], "set": {"hold": {"calls": 4}},
                 "notes": [["right", "Send-Q 50: the backlog", "danger"]]},
                {"say": "Two addresses and two ports name each call. Then one morning, calls start to fail.",
                 "mark": ["mia"], "set": {"hold": {"calls": 0}},
                 "notes": [["top", "the 4-tuple names the connection", "sand"]]},
            ],
        },
        {   # chapter 3, part 3: three ways a connect fails
            "part": 2,
            "title": "A refused call fails at once, and silence waits for the timer",
            "chips": ["`Connect.java` with a 5-second timeout", "0 ms, 5,006 ms, 3,065 ms",
                      "No timeout: 134.9 seconds"],
            "callout": ["warn", "Rule", "Set a connect timeout in each client, and log the kind of the error."],
            "show": SHOW + ["timer"],
            "beats": [
                {"say": "Anna calls port 9001, where nobody listens. Mia says no at once, with a reset, in 0 ms.",
                 "voice": "Anna calls port nine thousand and one, where nobody listens. Mia says no at once, with a reset.",
                 "mark": ["mia"], "move": [[A_M, "msg", 0], [A_M, "poison", 900, "back"]],
                 "notes": [["left", "Connection refused: 0 ms", "plain"]]},
                {"say": "On port 9002, a firewall drops calls. The timer runs out after 5,006 ms.",
                 "voice": "On port nine thousand and two, a firewall drops calls. The timer runs out after five seconds.",
                 "mark": ["timer"], "move": [[A_M, "kill", 0]],
                 "notes": [["left", "Connect timed out: 5,006 ms", "danger"]]},
                {"say": "To an address with no machine, the call fails after about 3 seconds.",
                 "voice": "To an address with no machine, the call fails after about three seconds.",
                 "mark": ["anna"],
                 "notes": [["left", "NoRouteToHostException: 3,065 ms", "danger"]]},
                {"say": "With no timer, Anna waits 134.9 seconds. The gaps between calls grow up to 16 seconds.",
                 "voice": "With no timer, Anna waits about one hundred and thirty-five seconds. The gaps between calls grow up to sixteen seconds.",
                 "mark": ["timer"], "move": [[A_M, "kill", 0], [A_M, "kill", 1000]]},
                {"say": "So silence tells Anna only that nothing answered. Then how does a good call end?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: closing, one direction at a time
            "part": 3,
            "title": "Each side says goodbye, and a program that never hangs up leaks",
            "chips": ["`close()` sends a FIN", "3 sockets in CLOSE-WAIT, 8 bytes each",
                      "A leak: the program never closes"],
            "show": SHOW,
            "beats": [
                {"say": "Anna says that she is done, and Mia confirms. In the code, that goodbye is a FIN.",
                 "voice": "Anna says that she is done, and Mia confirms. In the code, that goodbye is an F I N.",
                 "mark": ["anna"], "move": [[A_M, "msg", 0], [A_M, "back", 900, "back"]],
                 "notes": [["left", "FIN-WAIT-2: Anna still listens", "plain"]]},
                {"say": "Ben can still talk, and he echoes his 17 bytes. Then he says goodbye too, and Anna confirms.",
                 "voice": "Ben can still talk, and he echoes his seventeen bytes. Then he says goodbye too, and Anna confirms.",
                 "mark": ["ben"], "move": [[M_B, "msg", 0, "back"], [A_M, "msg", 800, "back"], [A_M, "back", 1800]],
                 "notes": [["top", "two FINs and two ACKs", "mint"]]},
                {"say": "Now a server program forgets to hang up. Its kernel heard the goodbye, and it waits for `close()`.",
                 "voice": "Now a server program forgets to hang up. Its kernel heard the goodbye, and it waits for close.",
                 "mark": ["ben"],
                 "notes": [["right", "CLOSE-WAIT: no close() yet", "danger"]]},
                {"say": "In the box, 3 sockets sat in CLOSE-WAIT with 8 unread bytes each. A count that only grows is a leak.",
                 "voice": "In the box, three sockets sat in close wait with eight unread bytes each. A count that only grows is a leak.",
                 "mark": ["ben"],
                 "notes": [["right", "3 x CLOSE-WAIT, Recv-Q 8", "danger"]]},
                {"say": "Anna hung up first. So why does she stay near the phone?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 5, part 5: TIME-WAIT, ports, and back to the shop
            "part": 4,
            "title": "A hung-up line stays busy for 60 s, so Anna runs out of lines",
            "chips": ["`timer:(timewait,59sec,0)`", "Connections 11 and 12 fail",
                      "`tcp_tw_reuse` and `SO_LINGER` are not fixes"],
            "callout": ["insight", "Rule", "Reuse connections: use a pool or HTTP keep-alive."],
            "show": SHOW,
            "beats": [
                {"say": "Her line stays in TIME-WAIT for 60 seconds, in case Ben's goodbye comes again.",
                 "voice": "Her line stays in time wait for sixty seconds, in case Ben's goodbye comes again.",
                 "mark": ["lines"], "set": {"lines": {"total": "1"}},
                 "notes": [["left", "TIME-WAIT: timewait,59sec", "plain"]]},
                {"say": "In the lab, Anna has 10 lines and makes a new call for each payment. Calls 11 and 12 fail.",
                 "voice": "In the lab, Anna has ten lines and makes a new call for each payment. Calls eleven and twelve fail.",
                 "mark": ["lines"], "set": {"lines": {"total": "10"}},
                 "move": [[A_M, "msg", 0], [A_M, "msg", 500], [A_M, "msg", 1000]],
                 "notes": [["left", "Cannot assign requested address", "danger"]]},
                {"say": "Linux gives 28,232 lines, or about 470 new calls a second.",
                 "voice": "Linux gives about twenty-eight thousand lines, or about four hundred and seventy new calls a second.",
                 "mark": ["lines"],
                 "notes": [["top", "28,232 / 60 = 470 a second", "plain"]]},
                {"say": "So Anna keeps one call open and sends 12 payments on it. Only one line goes to TIME-WAIT.",
                 "voice": "So Anna keeps one call open and sends twelve payments on it. Only one line goes to time wait.",
                 "mark": ["anna"], "set": {"lines": {"total": "1"}},
                 "move": [[A_M, "msg", 0], [M_B, "msg", 700], [A_M, "msg", 1400], [M_B, "msg", 2100]],
                 "notes": [["left", "12 lines on one connection", "mint"]]},
                {"say": "Back in your shop, the reader keeps one call open. How many TIME-WAIT lines does your service hold?",
                 "voice": "Back in your shop, the reader keeps one call open. How many lines in time wait does your service hold?",
                 "mark": ["anna"],
                 "notes": [["top", "ss -tan: count TIME-WAIT", "mint"]]},
            ],
        },
    ],
}
