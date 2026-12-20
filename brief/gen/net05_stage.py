"""The stage of lesson net-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your new street, the link `dual` of the lab. Anna lives in house `app`, and Ben runs the refund service
   in house `api`.
2. The people: Anna (the caller, `app`) and Ben (the refund service, `api`).
3. The stake: Ben refuses a refund from his own neighbour. His list has `fd00:10:6::10`, the JVM prints
   `fd00:10:6:0:0:0:0:10`, and no error tells anyone why.
4. The search: the numbers on Anna's house, from near: two spellings of one address, a street number from the MAC, a
   number that she picks herself behind the sign, and the one group that hears her question.
5. The first fix: Ben could add each spelling to his list. One address has many spellings, so the list never ends.
   Later, a JVM that prefers IPv6 knocks on the blocked door only, and fails after 3 seconds.
6. The turn: Ben parses each address and compares the 128 bits. A client races the two doors (Happy Eyeballs), or it
   needs its own fallback.
7. The return: the refund goes through on the same street. In your code: where do you compare an address as text?

The picture is the analogy of the lesson (its key `analogy`): a new street, a sign from the council with the name of
the street (the Router Advertisement), house numbers that each house picks (the interface ID), and one door with many
spellings ("10 High Street" and "10 High St."). Ben's house has a new door (IPv6) and an old door (IPv4).
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Anna's house is on the centre line at the front, the
sign is on the centre line at the back, and Ben's house and the other houses are a mirror pair. Anna's links run
along v = -6 (to Ben) and u = 6 (to the other houses).
"""

A_B, A_O = "ab", "ao"     # Anna to Ben, Anna to the other houses

SHOW = ["anna", "ben", "others", "sign"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric street. Anna's house stands at the front. Ben's house is on the left, other houses are on "
           "the right, and a sign from the council stands at the back.",
    "legend": [["a request over IPv6", "req"], ["an answer", "back"], ["a request over IPv4", "mine"],
               ["a call to the street", "msg"], ["a packet with no answer", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -236, 340, 386]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -214]},
        "left": {"wide": [-218, -80], "phone": [0, -188]},
        "right": {"wide": [218, -80], "phone": [0, -162]},
    },
    "things": {
        "sign": {"kind": "RuleCard", "at": [-6, 6], "phone": [-6, 6], "name": "Council sign", "tag": "over",
                 "opts": {"word": "/64", "tone": "green"}},
        "anna": {"kind": "House", "at": [6, -6], "phone": [2, -2], "name": "Anna, app"},
        "ben": {"kind": "House", "at": [-9, -6], "phone": [-5, -2], "name": "Ben, api"},
        "others": {"kind": "RoofRow", "at": [6, 9], "phone": [2, 5], "name": "Other houses"},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "both"}],
        A_O: ["anna", "others", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one door, many spellings
            "part": 0,
            "title": "Ben's list has the short spelling, so he refuses Anna",
            "chips": ["Compare `fd00:10:6::10` as text", "The JVM prints `fd00:10:6:0:0:0:0:10`",
                      "The service refuses its own machine"],
            "callout": ["insight", "Rule", "Parse an address to its 128 bits before you compare it."],
            "show": SHOW,
            "links": {A_O: "hide"},
            "beats": [
                {"say": "On your new street, Anna lives in house `app`, and Ben runs a refund service in house `api`.",
                 "voice": "On your new street, Anna lives in house app, and Ben runs a refund service in house A P I.",
                 "mark": ["anna"],
                 "notes": [["top", "one street: the link dual", "sand"]]},
                {"say": "Ben takes refunds only from the houses on his list: `fd00:10:6::10`.",
                 "voice": "Ben takes refunds only from the houses on his list.",
                 "mark": ["ben"],
                 "notes": [["left", "allowlist: fd00:10:6::10", "plain"]]},
                {"say": "Anna asks for a refund, and the JVM writes her address as `fd00:10:6:0:0:0:0:10`. Ben compares the two strings and says no.",
                 "voice": "Anna asks for a refund, and the J V M writes her address in full. Ben compares the two strings and says no.",
                 "mark": ["ben"], "move": [[A_B, "req", 0], [A_B, "back", 1600, "back"]],
                 "notes": [["left", "refused: fd00:10:6:0:0:0:0:10", "danger"]]},
                {"say": "The two strings name one door, as 10 High Street and 10 High St. do. A list of each spelling never ends.",
                 "voice": "The two strings name one door, as ten High Street and its short form do. A list of each spelling never ends.",
                 "mark": ["anna"],
                 "notes": [["top", "one address, many spellings", "sand"]]},
                {"say": "So Ben compares bits, not text. Why does Anna's house have two numbers?",
                 "mark": ["ben"],
                 "notes": [["top", "RFC 5952: 39 characters shrink to 13", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: several addresses on one card
            "part": 1,
            "title": "One card has two numbers, and the street number needs a zone",
            "chips": ["`fd00:10:6::10` and `fe80::c479:4ff:fe29:1405`", "The kernel builds `fe80::` from the MAC",
                      "No zone: the ping gets no reply"],
            "show": SHOW,
            "links": {A_O: "hide"},
            "beats": [
                {"say": "Anna finds two numbers on her house, each good for a different distance.",
                 "mark": ["anna"],
                 "notes": [["top", "fd00:10:6::10: your networks", "plain"], ["left", "fe80::c479:4ff:fe29:1405: one link", "plain"]]},
                {"say": "In the code, both are addresses of the card `eth0`. The kernel made the street number from the MAC.",
                 "voice": "In the code, both are addresses of the card eth zero. The kernel made the street number from the M A C.",
                 "mark": ["anna"],
                 "notes": [["top", "MAC c6:79:04:29:14:05", "plain"]]},
                {"say": "It flips one bit, so `c6` becomes `c4`, and it puts `ff fe` in the middle.",
                 "voice": "It flips one bit, so C six becomes C four, and it puts F F, F E in the middle.",
                 "mark": ["anna"],
                 "notes": [["top", "c6 becomes c4, and ff fe goes in", "sand"]]},
                {"say": "Each street uses the same `fe80::` prefix. Anna pings Ben with no zone, and no reply comes.",
                 "voice": "Each street uses the same prefix. Anna pings Ben with no zone, and no reply comes.",
                 "mark": ["ben"], "move": [[A_B, "kill", 0]],
                 "notes": [["left", "no zone: 100% loss", "danger"]]},
                {"say": "With the zone `%eth0`, the reply comes in 0.097 ms. Then a sign goes up.",
                 "voice": "With the zone, the reply comes in about a tenth of a millisecond. Then a sign goes up.",
                 "mark": ["ben"], "move": [[A_B, "req", 0], [A_B, "back", 1200, "back"]],
                 "notes": [["left", "with %eth0: reply in 0.097 ms", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: SLAAC
            "part": 2,
            "title": "The sign gives the street, and Anna picks her own number",
            "chips": ["Router Advertisement, then DAD", "`2001:db8:6:0:c479:4ff:fe29:1405`",
                      "Each house believes each sign"],
            "show": SHOW,
            "beats": [
                {"say": "In the lab, Ben's house plays the council and puts up the sign. In the code, the sign is a Router Advertisement.",
                 "mark": ["sign"], "move": [[A_B, "msg", 0, "back"]],
                 "notes": [["top", "the sign: 2001:db8:6::/64", "sand"]]},
                {"say": "Anna puts her own number behind the street name: `2001:db8:6:0:c479:4ff:fe29:1405`.",
                 "voice": "Anna puts her own number behind the street name, and that is her new address.",
                 "mark": ["anna"],
                 "notes": [["top", "2001:db8:6:0:c479:4ff:fe29:1405", "mint"]]},
                {"say": "Before she uses it, she calls it once down the street, 0.35 seconds after the sign.",
                 "voice": "Before she uses it, she calls it once down the street, zero point three five seconds after the sign.",
                 "mark": ["anna"], "move": [[A_O, "msg", 0], [A_B, "msg", 0]],
                 "notes": [["right", "who has this address?", "plain"]]},
                {"say": "Nobody answers, so the number is hers. That call is duplicate address detection.",
                 "mark": ["others"],
                 "notes": [["right", "no answer: the address is free", "mint"]]},
                {"say": "But each house believes each sign, so a switch needs RA Guard. Then Anna wants to call Ben.",
                 "voice": "But each house believes each sign, so a switch needs R A Guard. Then Anna wants to call Ben.",
                 "mark": ["sign"],
                 "notes": [["top", "anyone can put up a sign", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: neighbor discovery
            "part": 3,
            "title": "Anna asks one group, so only Ben's card hears the question",
            "chips": ["Neighbor Solicitation to `ff02::1:ff00:20`", "Only the card of `api` takes the frame",
                      "ARP wakes each card on the link"],
            "show": SHOW,
            "beats": [
                {"say": "First she needs his MAC. With IPv4, ARP asks each house.",
                 "voice": "First she needs the address of his card. The old way asks each house.",
                 "mark": ["others"], "move": [[A_B, "msg", 0], [A_O, "msg", 0]],
                 "notes": [["top", "ARP: each card reads it", "danger"]]},
                {"say": "Neighbor discovery asks only the group of Ben's address, and only Ben's card joined it.",
                 "mark": ["ben"], "move": [[A_B, "msg", 0]], "links": {A_O: "dashed"},
                 "notes": [["top", "question to ff02::1:ff00:20", "plain"]]},
                {"say": "Ben's card answers, and Anna writes its MAC down as REACHABLE.",
                 "voice": "Ben's card answers, and Anna writes its M A C down as reachable.",
                 "mark": ["anna"], "move": [[A_B, "back", 0, "back"]], "links": {A_O: "dashed"},
                 "notes": [["left", "MAC e6:a7:d8:37:ed:43", "mint"]]},
                {"say": "In the code, these are ICMPv6 messages. The other houses sleep through the question.",
                 "voice": "In the code, these are I C M P v six messages, sent to one group. The other houses sleep through the question.",
                 "mark": ["others"], "links": {A_O: "dashed"}},
                {"say": "Ben's house has a new door, IPv6, and an old door, IPv4. Which one will Anna use?",
                 "voice": "Ben's house has a new door, I P v six, and an old door, I P v four. Which one will Anna use?",
                 "mark": ["ben"], "links": {A_O: "dashed"},
                 "notes": [["left", "AAAA and A: two doors", "sand"]]},
            ],
        },
        {   # chapter 5, part 5: Happy Eyeballs
            "part": 4,
            "title": "curl tries the old door after 0.2 s, and the JVM waits and fails",
            "chips": ["`Socket.connect` to one address", "curl: IPv4 after 0.204 s",
                      "JVM: a timeout after 3 s"],
            "callout": ["warn", "Rule", "A JVM service that prefers IPv6 needs its own fallback to the next address."],
            "show": SHOW,
            "links": {A_O: "hide"},
            "beats": [
                {"say": "One night, a firewall blocks the new door of Ben's house.",
                 "mark": ["ben"], "move": [[A_B, "kill", 0]],
                 "notes": [["left", "IPv6 dropped on api", "danger"]]},
                {"say": "curl knocks on the new door. After 0.204 seconds, it tries the old door and gets in.",
                 "voice": "curl knocks on the new door. After about zero point two seconds, it tries the old door and gets in.",
                 "mark": ["anna"], "move": [[A_B, "kill", 0], [A_B, "mine", 900], [A_B, "back", 2400, "back"]],
                 "notes": [["top", "curl: IPv4 after 0.204 s", "mint"]]},
                {"say": "That race is Happy Eyeballs. The JVM does not race, and by default it uses the old door.",
                 "voice": "That race is Happy Eyeballs. The J V M does not race, and by default it uses the old door.",
                 "mark": ["anna"], "move": [[A_B, "mine", 0], [A_B, "back", 1300, "back"]],
                 "notes": [["top", "JVM default: IPv4, connected in 2 ms", "plain"]]},
                {"say": "With `preferIPv6Addresses=true`, it knocks only on the new door, and fails after 3 seconds.",
                 "voice": "With prefer I P v six addresses on, it knocks only on the new door, and fails after three seconds.",
                 "mark": ["ben"], "move": [[A_B, "kill", 0]],
                 "notes": [["top", "SocketTimeoutException: 3,009 to 3,015 ms", "danger"]]},
                {"say": "With no timeout, a connect waits 134.2 seconds. So Ben makes a list of checks.",
                 "voice": "With no timeout, a connect waits about one hundred and thirty-four seconds. So Ben makes a list of checks.",
                 "mark": ["ben"],
                 "notes": [["left", "no timeout: 134.2 s", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: five places; back to the first scene
            "part": 5,
            "title": "Ben parses each address, and Anna's refund goes through",
            "chips": ["Compare, store, URL, log, limit", "Two spellings, one address",
                      "A limit for each address limits nothing"],
            "show": SHOW,
            "links": {A_O: "hide"},
            "beats": [
                {"say": "First, Ben compares bytes, not text. Anna asks for her refund again, and Ben says yes.",
                 "mark": ["ben"], "move": [[A_B, "req", 0], [A_B, "back", 1500, "back"]],
                 "notes": [["left", "parsed: the two addresses are equal", "mint"]]},
                {"say": "His address column was `VARCHAR(15)`, and the longest form has 45 characters. In a URL, he adds square brackets.",
                 "voice": "His address column held fifteen characters, and the longest form has forty-five. In a U R L, he adds square brackets.",
                 "mark": ["ben"],
                 "notes": [["top", "http://[fd00:10:6::20]:8080/", "plain"]]},
                {"say": "His log shows an IPv4 caller as `::ffff:10.10.6.10`. A full-match search for `10.10.6.10` misses it.",
                 "voice": "His log shows an I P v four caller with a mapped prefix. A full-match search for the plain address misses it.",
                 "mark": ["ben"], "move": [[A_B, "mine", 0]],
                 "notes": [["left", "log: ::ffff:10.10.6.10", "plain"]]},
                {"say": "He limits callers by /64, and one /64 holds 18,446,744,073,709,551,616 addresses.",
                 "voice": "He limits callers by the slash sixty-four, which holds about eighteen quintillion addresses.",
                 "mark": ["sign"],
                 "notes": [["top", "limit by /64, not by address", "mint"]]},
                {"say": "Back on your street, Anna has her refund. Where does your code compare an address as text?",
                 "mark": ["anna"],
                 "notes": [["top", "where do you compare address text?", "mint"]]},
            ],
        },
    ],
}
