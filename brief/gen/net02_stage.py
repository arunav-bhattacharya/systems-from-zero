"""The stage of lesson net-02: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: an open-plan office floor (the link `lan`). It is Anna's first day, and she must give a paper to
   Priya at 10.10.1.20 (a ping from `client` to `peer`).
2. The people: Anna (client), Priya (peer), and Leo, who stands at the centre and carries each paper (the switch).
3. The stake: Anna knows the name of Priya but not her desk, and a desk number changes when a container starts again.
4. The search: one paper from near. Leo learns desks from the papers, and a call for everybody goes to each desk.
5. The first fix: a printed seating chart. It breaks at the first desk change.
6. The turn: Anna calls across the floor at the moment of need, only Priya waves, and both note the desk. The limit:
   anybody can wave, and people change desks.
7. The return: a standby desk takes the name Priya and calls out its desk, so the next paper reaches the right desk.
   In your code: which address moves at a failover?

The picture is the analogy of the lesson (brief/retrofit/net-02.md): a new colleague calls across an open-plan office
for Priya, she waves, both note the desk. The sticky note is the cache, the same picture as the cache of found-01.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Leo stands in the middle of a cross of four desks:
Anna and Priya are a mirror pair at the front, the router desk and the empty desk are a mirror pair at the back, and
each link runs along u = 0 or v = 0. A sticky note stands next to Anna and next to Priya.
"""

L_A, L_P, L_R, L_E = "la", "lp", "lr", "le"     # Leo to Anna, Priya, the router desk, the empty desk

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Leo stands in the middle. Four desks stand around him: Anna and Priya at the "
           "front, a router desk and an empty desk at the back. A sticky note stands next to Anna and next to Priya.",
    "legend": [["a call to each desk: an ARP question", "ping"], ["a paper: a ping", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -222, 340, 450]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -199]},
        "left": {"wide": [-246, -124], "phone": [0, -175]},
        "right": {"wide": [246, -124], "phone": [0, -129]},
    },
    "things": {
        "leo": {"kind": "Person", "at": [0, 0], "phone": [0, 0], "name": "Leo, switch",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none"}},
        "router": {"kind": "ServiceDesk", "at": [-10, 0], "phone": [-8, 0], "name": "Router desk",
                   "opts": {"sign": "router", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "empty": {"kind": "ServiceDesk", "at": [0, 10], "phone": [0, 8], "name": "10.10.1.99",
                  "opts": {"sign": "empty", "clerk": False}},
        "anna": {"kind": "ServiceDesk", "at": [0, -10], "phone": [0, -8], "name": "Anna, client",
                 "opts": {"sign": "client", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "priya": {"kind": "ServiceDesk", "at": [10, 0], "phone": [8, 0], "name": "Priya, peer",
                  "opts": {"sign": "peer", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "na": {"kind": "StickyNote", "at": [-3, -13], "phone": [7, -11], "name": "Anna's note",
               "opts": {"total": "?"}},
        "np": {"kind": "StickyNote", "at": [13, 3], "phone": [11, -7], "name": "Priya's note",
               "opts": {"total": "?"}},
    },
    "links": {
        L_A: ["leo", "anna", {"heads": "both"}],
        L_P: ["leo", "priya", {"heads": "both"}],
        L_R: ["leo", "router", {"heads": "both"}],
        L_E: ["leo", "empty", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a desk number, and what its first byte says
            "part": 0,
            "title": "Each start gives a new desk number, and two bits stay the same",
            "chips": ["`ip link` in the lab box", "48 bits: the OUI, the I/G bit, the U/L bit",
                      "A container gets a new MAC at each start"],
            "show": ["leo", "router", "empty", "anna", "priya", "na", "np"],
            "beats": [
                {"say": "It is Anna's first day on the floor `lan`. She must give a paper to Priya at 10.10.1.20.",
                 "voice": "It is Anna's first day on the floor. She must give a paper to Priya, at ten dot ten dot one dot twenty.",
                 "mark": ["anna"],
                 "notes": [["top", "a ping from client to 10.10.1.20", "sand"]]},
                {"say": "Anna knows the name of Priya, not her desk. In the code, the desk is a MAC.",
                 "mark": ["priya"],
                 "notes": [["right", "the desk: a MAC, 48 bits in hex", "plain"]]},
                {"say": "Two bits of a desk number say: one card, and software chose it.",
                 "mark": ["anna"],
                 "notes": [["left", "I/G bit 0: one card", "plain"], ["left", "U/L bit 1: software chose it", "plain"]]},
                {"say": "Docker gave the box `fe:97:91:93:68:53`, then `02:94:33:66:f7:06` at the next start. The two bits stayed.",
                 "voice": "Docker gave the box one number, then a new one at the next start. The two bits stayed.",
                 "mark": ["anna"],
                 "notes": [["top", "fe:97:91:93:68:53, then 02:94:33:66:f7:06", "plain"]]},
                {"say": "A desk number is a poor name for a person. How does a paper find its desk?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 2, part 2: Leo learns the desks, and floods the rest
            "part": 1,
            "title": "Leo learns desks from the papers, so a paper goes to one desk",
            "chips": ["The Linux bridge and its FDB", "Learn the source, then send to one port",
                      "A broadcast goes to each port"],
            "show": ["leo", "router", "empty", "anna", "priya", "na", "np"],
            "beats": [
                {"say": "Leo stands at the centre of the floor and carries each paper. In the code, Leo is the switch.",
                 "mark": ["leo"],
                 "notes": [["top", "Leo is the switch", "sand"]]},
                {"say": "From each paper, Leo notes the desk of the sender. He keeps that note for 300 seconds.",
                 "voice": "From each paper, Leo notes the desk of the sender. He keeps that note for three hundred seconds.",
                 "mark": ["leo"], "move": [[L_A, "req", 0, "back"]],
                 "notes": [["top", "learned from the source MAC, for 300 s", "plain"]]},
                {"say": "Anna sends two papers to the router desk. Leo carries each one to that desk alone.",
                 "mark": ["router"], "move": [[L_A, "req", 0, "back"], [L_R, "req", 800]],
                 "notes": [["left", "two pings: only router gets them", "mint"]]},
                {"say": "Then Anna calls three times for 10.10.1.99, an empty desk. Leo takes each call to every desk.",
                 "voice": "Then Anna calls three times for ten dot ten dot one dot ninety-nine, an empty desk. Leo takes each call to every desk.",
                 "mark": ["empty"],
                 "move": [[L_A, "ping", 0, "back"], [L_R, "ping", 800], [L_E, "ping", 800], [L_P, "ping", 800]],
                 "notes": [["left", "who-has 10.10.1.99: to each port", "danger"]]},
                {"say": "Priya hears four calls, and no paper. What did Anna call out?",
                 "mark": ["priya"],
                 "notes": [["right", "peer hears 4 ARP calls, 0 pings", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: ARP, a call at the moment of need
            "part": 2,
            "title": "Anna calls for 10.10.1.20, and only Priya answers, to Anna alone",
            "chips": ["ARP, with EtherType `0x0806`", "A broadcast question, then one answer",
                      "ARP checks nothing: any card can answer"],
            "callout": ["insight", "Rule", "A question at the moment of need is always correct."],
            "show": ["leo", "router", "empty", "anna", "priya", "na", "np"],
            "beats": [
                {"say": "A seating chart breaks at the first desk change. So Anna asks when she needs the desk.",
                 "mark": ["anna"],
                 "notes": [["top", "a file of pairs breaks at the first change", "danger"]]},
                {"say": "She calls across the floor: who has 10.10.1.20? The blank space for the desk is the question.",
                 "voice": "She calls across the floor: who has ten dot ten dot one dot twenty? The blank space for the desk is the question.",
                 "mark": ["anna"],
                 "move": [[L_A, "ping", 0, "back"], [L_R, "ping", 800], [L_E, "ping", 800], [L_P, "ping", 800]],
                 "notes": [["top", "Request who-has 10.10.1.20", "plain"]]},
                {"say": "Only Priya waves, and she answers to Anna alone. In the code, this is ARP.",
                 "mark": ["priya"], "move": [[L_P, "back", 0, "back"], [L_A, "back", 800]],
                 "notes": [["top", "Reply 10.10.1.20 is-at be:b9:23:3a:87:27", "mint"]]},
                {"say": "Anna writes the desk on her sticky note. Priya notes Anna too, so she answers with no call.",
                 "mark": ["na", "np"], "set": {"na": {"total": "be:b9", "fresh": True}, "np": {"total": "2e:01", "fresh": True}},
                 "notes": [["left", "the neighbour table: REACHABLE", "plain"], ["right", "peer: 10.10.1.10 DELAY", "plain"]]},
                {"say": "But anybody on the floor can wave, and Anna takes the answer. And people change desks.",
                 "mark": ["na"]},
            ],
        },
        {   # chapter 4, part 4: the note gets old, and a moved desk announces itself; back to the first scene
            "part": 3,
            "title": "Anna trusts her note for 15 to 45 seconds, then checks the desk",
            "chips": ["`ip neigh` and `sysctl` on `client`", "REACHABLE, STALE, then up to 3 questions",
                      "A failover cannot wait 45 seconds"],
            "show": ["leo", "router", "empty", "anna", "priya", "na", "np"],
            "set": {"na": {"total": "be:b9"}, "np": {"total": "2e:01"}},
            "beats": [
                {"say": "So the note expires on purpose. The kernel trusts an entry for 15 to 45 seconds.",
                 "voice": "So the note expires on purpose. The kernel trusts an entry for fifteen to forty-five seconds.",
                 "mark": ["na"],
                 "notes": [["top", "base_reachable_time_ms 30000: 15 to 45 s", "plain"]]},
                {"say": "After 50 seconds with no paper, the note is STALE. At its next use, Anna checks that desk.",
                 "voice": "After fifty seconds with no paper, the note is stale. At its next use, Anna checks that desk.",
                 "mark": ["na"], "set": {"na": {"bad": True}}, "move": [[L_A, "req", 0, "back"], [L_P, "req", 800]],
                 "notes": [["left", "STALE: still used, then checked", "danger"]]},
                {"say": "The empty desk fails faster. Three calls, no wave, and the entry says FAILED.",
                 "voice": "The empty desk fails faster. Three calls, no wave, and the entry says failed.",
                 "mark": ["empty"],
                 "move": [[L_A, "ping", 0, "back"], [L_R, "ping", 800], [L_E, "ping", 800], [L_P, "ping", 800]],
                 "notes": [["top", "Destination Host Unreachable, from client", "danger"]]},
                {"say": "At a failover, a standby desk takes the name Priya. It calls out its desk, and each note changes.",
                 "mark": ["priya"], "set": {"na": {"bad": False, "fresh": True}},
                 "move": [[L_P, "ping", 0, "back"], [L_A, "ping", 800], [L_R, "ping", 800], [L_E, "ping", 800]],
                 "notes": [["right", "gratuitous ARP: an announcement", "mint"]]},
                {"say": "The next paper of Anna reaches the right desk. In your code, which address moves at a failover?",
                 "mark": ["anna"], "move": [[L_A, "req", 0, "back"], [L_P, "req", 800]],
                 "notes": [["top", "which address moves at your failover?", "mint"]]},
            ],
        },
    ],
}
