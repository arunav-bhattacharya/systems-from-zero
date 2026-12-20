"""The stage of lesson net-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cafe. Anna's till sends each card authorisation, `AUTH 4242 100.00`, to Ben's payment log on
   port 9000, as postcards.
2. The people: Anna (the till, the sender) and Ben (the payment log, the receiver).
3. The stake: authorisations go missing, each `send()` says yes, and nobody tells Anna.
4. The search: one postcard, from near: its 8 bytes of header, the mailbox of port 9000, and three places where a card
   dies (on the way, in a full mailbox, at a closed door).
5. The first fix: read the note of the closed door. It works only for a connected socket, and a full mailbox or a lost
   card sends no note at all.
6. The turn: number each card, wait for a reply card, send again when the timer rings, and drop duplicates. The limit:
   one card in flight is 14 a second at 70 ms, and the timer hides each loss (dig reports 9 ms).
7. The return: the cafe again, now with counts of sends and of cards received. In your code: where do you treat a
   send as a delivery?

The picture is the analogy of the lesson (its key `analogy`): a postcard with no receipt, a mailbox at the door that
keeps each card whole and throws new cards away when it is full, numbered cards with reply cards, and a note from the
post office at a closed door. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The post box is on the centre line at the back; Anna's
till and Ben's desk are a mirror pair. Ben's mailbox stands on the road between the post box and Ben, and the bin
behind it. The closed door 9001 is on the centre line at the front, on the line of Anna. Anna's timer mirrors the bin.
"""

A_P, P_M, M_B, A_D = "ap", "pm", "mb", "ad"   # Anna to the post box, post box to the mailbox, mailbox to Ben, Anna to the door

SHOW = ["anna", "post", "box", "ben", "door"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric street. Anna's till is on the left and a post box stands at the back. Ben's mailbox and Ben's "
           "desk are on the right, with a bin behind the mailbox. A closed door stands at the front, and a timer "
           "stands near Anna.",
    "legend": [["a postcard: a datagram", "msg"], ["a reply card: an ACK", "back"],
               ["a note from the post office: ICMP", "poison"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -236, 340, 386]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -214]},
        "left": {"wide": [-218, -86], "phone": [0, -188]},
        "right": {"wide": [218, -86], "phone": [0, -162]},
    },
    "things": {
        "post": {"kind": "PostBox", "at": [-4, 4], "phone": [-6, 6], "name": "Post box", "tag": "over"},
        "anna": {"kind": "ServiceDesk", "at": [-4, -5], "phone": [-6, -3], "name": "Anna, till",
                 "opts": {"sign": "till", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "box": {"kind": "LetterTray", "at": [0, 4], "phone": [-1, 6], "name": "Mailbox 9000", "opts": {"letters": 0}},
        "ben": {"kind": "ServiceDesk", "at": [5, 4], "phone": [3, 6], "name": "Ben, log",
                "opts": {"sign": "log", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "bin": {"kind": "Bin", "at": [1, 9], "phone": [-1, 9], "name": "Bin", "tag": "over"},
        "timer": {"kind": "Stopwatch", "at": [-9, -1], "phone": [-9, 1], "name": "Anna's timer", "tag": "over"},
        "door": {"kind": "FrontDoor", "at": [5, -5], "phone": [3, -3], "name": "Door 9001", "opts": {"open": False}},
    },
    "links": {
        A_P: ["anna", "post", {"heads": "end"}],
        P_M: ["post", "box", {"heads": "end"}],
        M_B: ["box", "ben", {"heads": "end"}],
        A_D: ["anna", "door", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the postcard and its 8 bytes
            "part": 0,
            "title": "Anna's postcard has an 8-byte header, and no receipt",
            "chips": ["One datagram from `nc` to port 9000", "Header `db43 2328 0018 fe2b`",
                      "No ACK, no retry, no order"],
            "show": SHOW,
            "beats": [
                {"say": "At your cafe, Anna's till sends each authorisation, `AUTH 4242 100.00`, to Ben's payment log on port 9000.",
                 "voice": "At your cafe, Anna's till sends each card authorisation to Ben's payment log on port nine thousand.",
                 "mark": ["anna"], "move": [[A_P, "msg", 0], [P_M, "msg", 900]],
                 "notes": [["top", "AUTH 4242 100.00 to port 9000", "plain"]]},
                {"say": "Each one goes as a postcard. In the code, it is a UDP datagram with 8 bytes in front.",
                 "voice": "Each one goes as a postcard. In the code, it is a U D P datagram with eight bytes in front.",
                 "mark": ["box"],
                 "notes": [["top", "header: db43 2328 0018 fe2b", "sand"], ["right", "two ports, a length, a checksum", "plain"]]},
                {"say": "Anna drops the card in the box and walks away. No receipt comes back.",
                 "mark": ["post"],
                 "notes": [["top", "no ACK, no retry, no order", "danger"]]},
                {"say": "One card goes to door 9001, where nobody listens. A note comes back in 33 microseconds.",
                 "voice": "One card goes to door nine thousand and one, where nobody listens. A note comes back in thirty-three microseconds.",
                 "mark": ["door"], "move": [[A_D, "msg", 0], [A_D, "poison", 1300, "back"]],
                 "notes": [["right", "ICMP Port Unreachable", "plain"]]},
                {"say": "But the sender exits with code 0. So where do the good cards wait?",
                 "voice": "But the sender exits with code zero. So where do the good cards wait?",
                 "mark": ["anna"],
                 "notes": [["right", "nc exit code: 0", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the socket is the mailbox
            "part": 1,
            "title": "Ben's mailbox keeps each card whole: three sends, three receives",
            "chips": ["`bind()` to port 9000, then `recvfrom()`", "Receives of 6, 7 and 8 bytes",
                      "A 9-byte buffer loses 11 bytes"],
            "show": SHOW + ["bin"],
            "links": {A_D: "hide"},
            "beats": [
                {"say": "Ben asks the kernel for a mailbox with the number 9000. In the code, that is `socket()` and `bind()`.",
                 "voice": "Ben asks the kernel for a mailbox with the number nine thousand. In the code, that is socket and bind.",
                 "mark": ["box"],
                 "notes": [["right", "a socket bound to port 9000", "sand"]]},
                {"say": "Anna sends `AUTH 1`, `AUTH 22` and `AUTH 333`, and they wait in the mailbox, each one whole.",
                 "voice": "Anna sends three cards of three lengths, and they wait in the mailbox, each one whole.",
                 "mark": ["box"], "set": {"box": {"letters": 3}},
                 "move": [[A_P, "msg", 0], [A_P, "msg", 400], [A_P, "msg", 800], [P_M, "msg", 900], [P_M, "msg", 1300], [P_M, "msg", 1700]]},
                {"say": "Ben takes out cards of 6, 7 and 8 bytes. TCP gives one read of 21 bytes.",
                 "voice": "Ben takes out cards of six, seven and eight bytes. T C P gives one read of twenty-one bytes.",
                 "mark": ["ben"], "move": [[M_B, "msg", 0], [M_B, "msg", 400], [M_B, "msg", 800]],
                 "notes": [["right", "UDP: 6, 7, 8 bytes; TCP: 21 bytes", "plain"]]},
                {"say": "But a card does not tear. Into a buffer of 9 bytes, Ben gets `AUTH 4242`, and 11 bytes are gone.",
                 "voice": "But a card does not tear. Into a buffer of nine bytes, Ben gets nine, and eleven bytes are gone.",
                 "mark": ["bin"], "move": [[M_B, "msg", 0]],
                 "notes": [["right", "9-byte buffer: 11 bytes lost", "danger"]]},
                {"say": "So Ben reads into a buffer of 65,535 bytes. Then the rush comes.",
                 "voice": "So Ben reads into a buffer of about sixty-five thousand bytes. Then the rush comes.",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: three places where a card dies
            "part": 2,
            "title": "Cards die on the way, in a full mailbox and at a closed door",
            "chips": ["`send()` returns after the copy", "37 of 2,000 datagrams arrive",
                      "1,963 drops, and no error for the sender"],
            "callout": ["warn", "Rule", "Decide for each message type what occurs if it is lost."],
            "show": SHOW + ["bin", "timer"],
            "beats": [
                {"say": "Anna's `send()` returns when her kernel has the bytes. Then a card can die in three places.",
                 "voice": "Anna's send returns when her kernel has the bytes. Then a card can die in three places.",
                 "mark": ["anna"]},
                {"say": "On the way, a full router queue drops it, and nobody tells Anna.",
                 "mark": ["post"], "move": [[A_P, "msg", 0]],
                 "notes": [["top", "1: lost on the way", "danger"]]},
                {"say": "At the mailbox, Ben reads too slowly, and the postman throws new cards away. Of 2,000 cards, 37 arrive.",
                 "voice": "At the mailbox, Ben reads too slowly, and the postman throws new cards away. Of two thousand cards, thirty-seven arrive.",
                 "mark": ["bin"], "set": {"box": {"letters": 3}, "bin": {"ticket": "37"}},
                 "move": [[P_M, "msg", 0], [P_M, "msg", 300], [P_M, "msg", 600]],
                 "notes": [["right", "2: UdpRcvbufErrors 1,963", "danger"]]},
                {"say": "At the closed door, a note comes back unread. Anna's receive times out after about 1,000 ms.",
                 "voice": "At the closed door, a note comes back unread. Anna's receive times out after about one second.",
                 "mark": ["timer"], "move": [[A_D, "msg", 0], [A_D, "poison", 1300, "back"]],
                 "notes": [["left", "3: the note is not read", "danger"]]},
                {"say": "Only a connected socket reads the note, as `PortUnreachableException`. So how does Anna learn that Ben has a card?",
                 "voice": "Only a connected socket reads the note, as an exception. So how does Anna learn that Ben has a card?",
                 "mark": ["door"], "move": [[A_D, "msg", 0], [A_D, "poison", 1300, "back"]],
                 "notes": [["left", "connected: PortUnreachableException", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: number, wait, send again, drop duplicates
            "part": 3,
            "title": "Anna numbers each card and sends it again until a reply comes",
            "chips": ["Sequence numbers, ACK, timeout, retry", "2 attempts, 1 duplicate, 1 delivery",
                      "One card in flight: 14 a second"],
            "callout": ["insight", "Rule", "Number each message, wait for the ACK, send again, and drop duplicates."],
            "show": SHOW + ["timer"],
            "links": {A_D: "hide"},
            "beats": [
                {"say": "Anna writes a number on each card, and Ben sends back a reply card for each one.",
                 "mark": ["ben"],
                 "move": [[A_P, "msg", 0], [P_M, "msg", 800], [P_M, "back", 1800, "back"], [A_P, "back", 2600, "back"]],
                 "notes": [["top", "card 0, reply 0", "plain"]]},
                {"say": "If the timer rings first, Anna sends the card again. A lost card and a lost reply look the same.",
                 "mark": ["timer"], "move": [[A_P, "msg", 0], [P_M, "msg", 800]],
                 "notes": [["left", "silence, then a retransmission", "plain"]]},
                {"say": "When a reply is lost, Ben gets `CAPTURE 4242` two times. He logs it once and replies again.",
                 "voice": "When a reply is lost, Ben gets the capture card two times. He logs it once and replies again.",
                 "mark": ["ben"], "move": [[P_M, "msg", 0], [P_M, "back", 1100, "back"]],
                 "notes": [["right", "2 attempts, 1 duplicate", "mint"]]},
                {"say": "In the code, the number works as an idempotency key.",
                 "mark": ["box"],
                 "notes": [["top", "the number is the idempotency key", "sand"]]},
                {"say": "One card in flight costs one round trip, about 14 cards a second at 70 ms. How long does the timer wait?",
                 "voice": "One card in flight costs one round trip, about fourteen cards a second at seventy milliseconds. How long does the timer wait?",
                 "mark": ["timer"],
                 "notes": [["top", "1 / 0.070: about 14 a second", "danger"]]},
            ],
        },
        {   # chapter 5, part 5: timeouts, DNS, and back to the cafe
            "part": 4,
            "title": "dig reports 9 ms, but the user waits 1 s more for each lost card",
            "chips": ["`dig +tries=4 +timeout=1`", "One lookup lost all four questions",
                      "The query time hides each loss"],
            "show": SHOW + ["timer"],
            "links": {A_D: "hide"},
            "beats": [
                {"say": "DNS asks on a postcard with an ID, and asks again after a timeout. Here, the post office loses half the cards.",
                 "voice": "D N S asks on a postcard with an I D, and asks again after a timeout. Here, the post office loses half the cards.",
                 "mark": ["post"], "move": [[A_P, "msg", 0]],
                 "notes": [["top", "tc netem loss 50%", "plain"]]},
                {"say": "Five lookups get an answer, and one loses all four questions.",
                 "mark": ["anna"], "move": [[A_P, "msg", 0], [P_M, "msg", 800], [P_M, "back", 1700, "back"], [A_P, "back", 2500, "back"]],
                 "notes": [["top", "5 answers, 1 failure", "plain"]]},
                {"say": "dig prints 9 to 15 ms, and the user waited 1 second more for each loss.",
                 "voice": "dig prints nine to fifteen milliseconds, and the user waited one second more for each loss.",
                 "mark": ["timer"],
                 "notes": [["left", "reported 9 ms, waited 1 s more", "danger"]]},
                {"say": "A short timer sends slow cards again, and a long timer makes each loss a long pause.",
                 "mark": ["timer"],
                 "notes": [["left", "RFC 6298: 1 s, then double", "sand"]]},
                {"say": "Back at the cafe, Anna counts sends, and Ben counts cards. Where does your code take a send as a delivery?",
                 "mark": ["ben"],
                 "notes": [["top", "sends against cards received", "mint"]]},
            ],
        },
    ],
}
