"""The stage of lesson net-03: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net03.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: an office with its own phone system (the lab network). Anna wants to call Nina, a supplier outside.
2. The people: Anna (client) and Ben (peer) sit inside, Nina (server) sits outside. The switchboard (the router) is
   a thing, with a list of open calls.
3. The stake: Anna's call to Nina times out after 3003 ms, and nobody says why.
4. The search: Anna reads her own number as the phone system does (network bits and host bits), then follows one call
   to another floor.
5. The first fix: let the switchboard change only the number. It fails: Anna and Ben both call from line 41000, and
   an answer has two owners.
6. The turn: the switchboard shows its main number, gives each call its own line, and keeps a list of the open calls.
   The limit: nobody can call in, and the list forgets a quiet call.
7. The return: the next morning, Anna's pool uses a quiet connection and gets an RST. In your code: does your pool
   send traffic or a keepalive below 350 seconds?

The picture is the analogy of the lesson (brief/retrofit/net-03.md): an office phone system with extensions, one main
number, a switchboard list of open calls, and a direct line for a port forward. Each number of the stage is a number
of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The switchboard is in the middle of a cross: Anna and
Nina are a mirror pair at the front, Ben and the list of open calls stand at the back, left and right, and each link runs
along u = 0 or v = 0. Inside is on the left, outside is on the right.
"""

S_A, S_B, S_N = "sa", "sb", "sn"     # the switchboard to Anna, to Ben, to Nina

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office. A switchboard desk with a telephone stands in the middle. Anna and Ben sit at desks "
           "on the left, inside the office. Nina sits at a desk on the right, outside. A paper list of open calls "
           "stands at the back.",
    "legend": [["a call out", "req"], ["an answer", "back"], ["a call that the switchboard refuses", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -222, 340, 450]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -199]},
        "left": {"wide": [-236, -124], "phone": [0, -175]},
        "right": {"wide": [236, -124], "phone": [0, -129]},
    },
    "things": {
        "swb": {"kind": "CallDesk", "at": [0, 0], "phone": [0, 0], "name": "Switchboard, router",
                "opts": {"person": False}},
        "ben": {"kind": "ServiceDesk", "at": [-10, 0], "phone": [-8, 0], "name": "Ben, peer",
                "opts": {"sign": "peer", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "calls": {"kind": "LineSheet", "at": [-2, 12], "phone": [-3, 11], "name": "Open calls",
                  "opts": {"title": "calls", "lines": ["free", "free", "free"]}},
        "anna": {"kind": "ServiceDesk", "at": [0, -10], "phone": [0, -9], "name": "Anna, client",
                 "opts": {"sign": "client", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "nina": {"kind": "ServiceDesk", "at": [10, 0], "phone": [9, 0], "name": "Nina, server",
                 "opts": {"sign": "server", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
    },
    "links": {
        S_A: ["swb", "anna", {"heads": "both"}],
        S_B: ["swb", "ben", {"heads": "both"}],
        S_N: ["swb", "nina", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a number, read as the phone system reads it
            "part": 0,
            "title": "The first 20 bits name the floor, the last 12 number the desks",
            "chips": ["`ipaddress` in Python, on `192.168.80.2/20`", "Mask 255.255.240.0, 4,096 addresses",
                      "The edge of a /20 is inside a byte"],
            "show": ["swb", "ben", "calls", "anna", "nina"],
            "beats": [
                {"say": "Anna calls Nina, a supplier outside. The call times out after 3003 ms.",
                 "voice": "Anna calls Nina, a supplier outside. The call times out after about three seconds.",
                 "mark": ["anna"], "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]],
                 "notes": [["top", "Connection timed out after 3003 milliseconds", "danger"]]},
                {"say": "To see why, Anna reads her number in the lab box as the phone system does.",
                 "mark": ["anna"],
                 "notes": [["left", "the lab box: 192.168.80.2/20", "plain"]]},
                {"say": "The first 20 bits name the floor, and the last 12 number the desks. That gives 4,096 desks.",
                 "voice": "The first twenty bits name the floor, and the last twelve number the desks. That gives four thousand ninety-six desks.",
                 "mark": ["anna"],
                 "notes": [["left", "mask 255.255.240.0, 4,096 addresses", "plain"]]},
                {"say": "The edge falls inside the third byte. So 192.168.90.9 is on her floor, and 192.168.96.1 is not.",
                 "voice": "The edge falls inside the third byte. So ninety there is on her floor, and ninety-six is not.",
                 "mark": ["anna"],
                 "notes": [["left", "192.168.90.9 True, 192.168.96.1 False", "plain"]]},
                {"say": "In the code, the floor is the network and the desk is the host. Is Nina on her floor?",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 2, part 2: the same floor, or the switchboard
            "part": 1,
            "title": "Anna calls her own floor herself, and the rest go to the router",
            "chips": ["`ip route` and `ip route get`", "10.10.1.20 direct, 10.10.2.20 via 10.10.1.2",
                      "With /16, 10.10.2.20 looks local: no answer"],
            "show": ["swb", "ben", "calls", "anna", "nina"],
            "beats": [
                {"say": "On the lab floor, Anna is 10.10.1.10/24. She compares each number with her mask.",
                 "voice": "On the lab floor, Anna is ten dot ten dot one dot ten. She compares each number with her mask.",
                 "mark": ["anna"],
                 "notes": [["left", "client: 10.10.1.10/24", "plain"]]},
                {"say": "Ben at 10.10.1.20 sits on her floor. So she asks ARP for his desk herself.",
                 "voice": "Ben, at ten dot ten dot one dot twenty, sits on her floor. So she asks ARP for his desk herself.",
                 "mark": ["ben"],
                 "notes": [["top", "10.10.1.20: the same network, no via", "plain"]]},
                {"say": "Nina at 10.10.2.20 is on another floor. So the call goes to the switchboard.",
                 "voice": "Nina, at ten dot ten dot two dot twenty, is on another floor. So the call goes to the switchboard.",
                 "mark": ["swb"], "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]],
                 "notes": [["top", "10.10.2.20 via 10.10.1.2", "plain"]]},
                {"say": "In the code, the routing table makes that choice.",
                 "mark": ["anna"],
                 "notes": [["left", "default via 10.10.1.1", "plain"]]},
                {"say": "Nina gets the call, but her answer has no way back. How can she answer an extension?",
                 "mark": ["nina"],
                 "notes": [["right", "server: no route back to lan", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: one main number, a line for each call
            "part": 2,
            "title": "The switchboard shows one main number and gives each call a line",
            "chips": ["`iptables -t nat ... MASQUERADE`", "Source 10.10.2.2, ports 41000 and 42405",
                      "Change only the address, and 41000 has two owners"],
            "callout": ["insight", "Rule", "Rewrite the address and the port, and keep a list to rewrite each answer back."],
            "show": ["swb", "ben", "calls", "anna", "nina"],
            "beats": [
                {"say": "Private numbers mean nothing outside. So the switchboard shows its main number, 10.10.2.2.",
                 "voice": "Private numbers mean nothing outside. So the switchboard shows its main number, ten dot ten dot two dot two.",
                 "mark": ["swb"], "move": [[S_A, "req", 0, "back"], [S_N, "req", 900]],
                 "notes": [["top", "MASQUERADE: the source becomes 10.10.2.2", "plain"]]},
                {"say": "Anna and Ben both call Nina from line 41000. If only the number changes, the calls look the same.",
                 "voice": "Anna and Ben both call Nina from line forty-one thousand. If only the number changes, the calls look the same.",
                 "mark": ["ben"],
                 "notes": [["left", "both from port 41000", "danger"]]},
                {"say": "Each call gets its own line. Anna keeps 41000, and Ben gets 42405.",
                 "voice": "Each call gets its own line. Anna keeps forty-one thousand, and Ben gets forty-two thousand four hundred and five.",
                 "mark": ["calls"], "set": {"calls": {"lines": ["new", "new", "free"]}},
                 "move": [[S_B, "req", 0, "back"], [S_N, "req", 900]],
                 "notes": [["right", "10.10.2.2, ports 41000 and 42405", "mint"]]},
                {"say": "Each answer comes back to the right desk. In the code, this is NAT.",
                 "mark": ["swb"], "move": [[S_N, "back", 0, "back"], [S_A, "back", 900], [S_B, "back", 900]],
                 "notes": [["top", "hello from server, two times", "mint"]]},
                {"say": "Nina saw only the main number. What does the switchboard keep in its list?",
                 "mark": ["calls"]},
            ],
        },
        {   # chapter 4, part 4: the list forgets a quiet call; back to the first scene
            "part": 3,
            "title": "The switchboard forgets a quiet call, and nobody hears it",
            "chips": ["conntrack and its timeouts", "432000 s for TCP, 350 s on an AWS NAT gateway",
                      "A pool connection fails after a quiet night"],
            "callout": ["warn", "Rule", "Send traffic or a TCP keepalive below 350 seconds on a quiet connection."],
            "show": ["swb", "ben", "calls", "anna", "nina"],
            "set": {"calls": {"lines": ["line", "line", "free"]}},
            "beats": [
                {"say": "In the code, the list is conntrack. Each line holds both directions of one call, and a timer.",
                 "mark": ["calls"],
                 "notes": [["right", "431997 s left, ESTABLISHED", "plain"]]},
                {"say": "Nobody inside asked Nina to call. So her new call to 10.10.2.2 ends at the switchboard.",
                 "voice": "Nobody inside asked Nina to call. So her new call to the main number ends at the switchboard.",
                 "mark": ["swb"], "move": [[S_N, "kill", 0, "back"]],
                 "notes": [["top", "Connection refused: a direct line needs DNAT", "danger"]]},
                {"say": "Linux keeps a quiet call for 5 days. A cloud NAT gateway drops it after 350 seconds.",
                 "voice": "Linux keeps a quiet call for five days. A cloud NAT gateway drops it after three hundred fifty seconds.",
                 "mark": ["calls"], "set": {"calls": {"lines": ["torn", "line", "free"]}},
                 "notes": [["right", "AWS NAT gateway: idle 350 s, then RST", "danger"]]},
                {"say": "Next morning, Anna's pool uses a quiet connection and gets an RST. The database never closed it.",
                 "voice": "Next morning, Anna's pool uses a quiet connection and gets a reset. The database never closed it.",
                 "mark": ["anna"], "move": [[S_A, "req", 0, "back"], [S_A, "kill", 900]],
                 "notes": [["left", "the NAT forgot the connection", "danger"]]},
                {"say": "A keepalive below 350 seconds keeps the line. Does your pool send one?",
                 "voice": "A keepalive below three hundred fifty seconds keeps the line. Does your pool send one?",
                 "mark": ["anna"],
                 "notes": [["top", "does your pool send a keepalive?", "mint"]]},
            ],
        },
    ],
}
