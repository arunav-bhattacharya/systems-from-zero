"""The stage of lesson net-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the courier of the lesson on layers, now between depots. Anna (client) sends a box to Nina at the
   ledger office, 10.10.4.40, through Ben's depot (router), a tunnel and depot 2 (router2).
2. The people: Anna sends, Ben works at the first depot, and Nina gets the box. Depot 2 and the national hub (the
   gateway of Docker) have no names.
3. The stake: the box for Nina goes to the national hub, the wrong way, and later a big file hangs at 0 bytes.
4. The search: read the lists line by line, then let boxes die one depot further each time (traceroute).
5. The first fix: take the first line that fits. It fails: the first fit is the default to the hub.
6. The turn: the most exact line wins, Ben gets the missing line for `dc`, the TTL kills a box that circles, and the
   reports of dead boxes draw the path. The limit: a firewall that drops the too-big note hides the size of the tunnel.
7. The return: without the drop rule, Anna gets all 300,000 bytes. In your code: when small requests work and a big
   one hangs, look for a blocked ICMP message.

The picture is the analogy of the lesson (brief/retrofit/net-04.md): the courier of net-01 between depots, a clerk
who picks the next depot from a list, and the most exact line wins. The same people as net-01: Anna sends, Ben works
at the depot, Nina gets the box. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Ben is on the centre line at the back and Nina on the
centre line at the front. Anna and depot 2 are a mirror pair, with links along u = -4 and v = 4. The hub is behind Ben
on the line from Anna, so the default route goes straight on. Ben's list and the hub are a mirror pair at the back,
Anna's list and the drop rule are a mirror pair at the sides.
"""

A_B, B_H, B_D, D_N = "ab", "bh", "bd", "dn"     # Anna to Ben, Ben to the hub, Ben to depot 2 (the tunnel), depot 2 to Nina

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric map of depots. Anna sits at a desk on the left with her list of routes. Ben stands at a depot "
           "in the middle, with his own list. A national hub is behind Ben. A tunnel goes from Ben to depot 2 on the "
           "right, with a barrier next to it. Nina sits at the ledger office at the front.",
    "legend": [["a box", "req"], ["a report back: ICMP", "back"], ["a full box of 1,500 bytes", "heavy"],
               ["a dropped box or note", "kill"]],
    "view": {"wide": [-350, -206, 700, 384], "phone": [-170, -218, 340, 436]},
    "slots": {
        "top": {"wide": [0, -184], "phone": [0, -196]},
        "left": {"wide": [-236, -150], "phone": [0, 166]},
        "right": {"wide": [236, -150], "phone": [0, 197]},
    },
    "things": {
        "ben": {"kind": "Person", "at": [-4, 4], "phone": [-5, 5], "name": "Ben, depot",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none"}},
        "hub": {"kind": "ServiceDesk", "at": [-4, 10], "phone": [-5, 9], "name": "Hub, 10.10.1.1", "tag": "over",
                "opts": {"sign": "hub", "clerk": False}},
        "rb": {"kind": "NoteCard", "at": [-10, 4], "phone": [-10, 6],
               "opts": {"title": "Ben's", "rows": ["/0 hub", "", ""]}},
        "anna": {"kind": "ServiceDesk", "at": [-4, -7], "phone": [-5, -3], "name": "Anna, client",
                 "opts": {"sign": "client", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "d2": {"kind": "ServiceDesk", "at": [7, 4], "phone": [3, 5], "name": "Depot 2",
               "opts": {"sign": "router2", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "nina": {"kind": "ServiceDesk", "at": [7, -7], "phone": [3, -3], "name": "Nina, ledger",
                 "opts": {"sign": "ledger", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "ra": {"kind": "NoteCard", "at": [-6, -11], "phone": [3, -11],
               "opts": {"title": "Anna's", "rows": ["/0 hub", "/16 Ben", "/24 here"]}},
        "gate": {"kind": "Gate", "at": [11, 6], "phone": [11, -3], "name": "Drop rule",
                 "opts": {"state": "open"}},
    },
    "links": {
        A_B: ["anna", "ben", {"heads": "both"}],
        B_H: ["ben", "hub", {"heads": "both"}],
        B_D: ["ben", "d2", {"heads": "both"}],
        D_N: ["d2", "nina", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: the most exact line wins
            "part": 0,
            "title": "For 10.10.1.20, the /24 wins, wherever it sits in the list",
            "chips": ["`ip route` and `ip route get` on `client`", "The /24 beats the /16 and the default",
                      "`router` has no line for `dc`: the wrong way"],
            "show": ["ben", "hub", "rb", "anna", "d2", "nina", "ra", "gate"],
            "beats": [
                {"say": "The courier again: Anna sends a box to Nina at 10.10.4.40.",
                 "voice": "The courier again: Anna sends a box to Nina, at ten dot ten dot four dot forty.",
                 "mark": ["nina"],
                 "notes": [["top", "client to ledger, 10.10.4.40", "sand"]]},
                {"say": "A box for 10.10.1.20 fits three of her lines: /0, /16 and /24.",
                 "voice": "A box for ten dot ten dot one dot twenty fits three of her lines: slash zero, sixteen and twenty-four.",
                 "mark": ["ra"],
                 "notes": [["left", "/0, /16 and /24 hold 10.10.1.20", "plain"]]},
                {"say": "The first fit is the default. But the kernel takes the /24, the most exact.",
                 "voice": "The first fit is the default. But the kernel takes the slash twenty-four, the most exact.",
                 "mark": ["ra"],
                 "notes": [["left", "dev eth0, no via: the /24 wins", "mint"]]},
                {"say": "In the code, this is longest prefix match. For Nina, the /16 wins: the box goes to Ben.",
                 "voice": "In the code, this is longest prefix match. For Nina, the slash sixteen wins: the box goes to Ben.",
                 "mark": ["ben"], "move": [[A_B, "req", 0]],
                 "notes": [["top", "10.10.4.40 via 10.10.1.2", "plain"]]},
                {"say": "Ben has no line for `dc`, so the box goes to the hub, the wrong way.",
                 "voice": "Ben has no line for D C, so the box goes to the hub, the wrong way.",
                 "mark": ["hub"], "move": [[A_B, "req", 0], [B_H, "req", 900]],
                 "notes": [["top", "router: 10.10.4.40 via 10.10.1.1", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: a loop between two depots, and the TTL
            "part": 1,
            "title": "Two depots pass a box back and forth until its TTL runs out",
            "chips": ["`ping -t 5`, tcpdump on `router2`", "TTL 4, 3, 2, 1, then Time to live exceeded",
                      "A loop with steady traffic fills the link"],
            "show": ["ben", "hub", "rb", "anna", "d2", "nina", "ra", "gate"],
            "beats": [
                {"say": "Ben now sends 10.10.9.0/24 to depot 2, and depot 2 sends it back. Nothing says stop.",
                 "voice": "Ben now sends one block to depot two, and depot two sends it back. Nothing says stop.",
                 "mark": ["d2"], "move": [[B_D, "req", 0], [B_D, "req", 1000, "back"]],
                 "notes": [["top", "10.10.9.0/24: to router2 and back", "danger"]]},
                {"say": "Each depot lowers the TTL by one. Anna sends a box with TTL 5, and it crosses four times.",
                 "voice": "Each depot lowers the time to live by one. Anna sends a box with five, and it crosses four times.",
                 "mark": ["d2"],
                 "move": [[A_B, "req", 0], [B_D, "req", 700], [B_D, "req", 1500, "back"], [B_D, "req", 2300],
                          [B_D, "req", 3100, "back"]],
                 "notes": [["top", "ttl 4, 3, 2, 1, with the same IP id", "plain"]]},
                {"say": "At TTL 1, Ben drops the box and tells Anna: Time to live exceeded.",
                 "voice": "At one, Ben drops the box and tells Anna: time to live exceeded.",
                 "mark": ["ben"], "move": [[A_B, "back", 0, "back"]],
                 "notes": [["top", "From 10.10.1.2: Time to live exceeded", "danger"]]},
                {"say": "In the code, ICMP carries that report. With TTL 64, the box crosses the tunnel 63 times.",
                 "voice": "In the code, I C M P carries that report. With sixty-four, the box crosses the tunnel sixty-three times.",
                 "mark": ["d2"],
                 "notes": [["top", "TTL 64: 63 crossings in 0.13 ms", "plain"]]},
                {"say": "The address on the report tells Anna where the box died. Can she use that on purpose?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 3, part 3: traceroute finds the wrong turn
            "part": 2,
            "title": "Boxes that die one depot further each time draw the path",
            "chips": ["traceroute from `client` to `ledger`", "Hop 1 10.10.1.2, hop 2 10.10.1.1, then stars",
                      "Stars do not prove a dead router"],
            "callout": ["insight", "Rule", "Read the last hop that answers, and the line after it."],
            "show": ["ben", "hub", "rb", "anna", "d2", "nina", "ra", "gate"],
            "beats": [
                {"say": "Anna sends boxes with TTL 1, 2, 3 and up. Each depot that drops one writes back.",
                 "voice": "Anna sends boxes with a time to live of one, two, three and up. Each depot that drops one writes back.",
                 "mark": ["anna"], "move": [[A_B, "req", 0], [A_B, "back", 900, "back"]]},
                {"say": "The trace shows Ben at hop 1, the hub at hop 2, and then stars.",
                 "voice": "The trace shows Ben at hop one, the hub at hop two, and then stars.",
                 "mark": ["hub"], "move": [[A_B, "req", 0], [B_H, "req", 800], [B_H, "back", 1600, "back"]],
                 "notes": [["top", "1 10.10.1.2, 2 10.10.1.1, 3 * * *", "danger"]]},
                {"say": "So Ben adds the missing line for `dc`. Now the trace reaches Nina in three hops.",
                 "voice": "So Ben adds the missing line for D C. Now the trace reaches Nina in three hops.",
                 "mark": ["rb"], "set": {"rb": {"rows": ["/0 hub", "/24 dc", ""]}},
                 "move": [[A_B, "req", 0], [B_D, "req", 800], [D_N, "req", 1600]],
                 "notes": [["top", "ip route add 10.10.4.0/24 via 10.10.3.3", "mint"]]},
                {"say": "Stars do not prove a dead depot. In the code, a router can drop ICMP and still forward.",
                 "voice": "Stars do not prove a dead depot. In the code, a router can drop I C M P and still forward.",
                 "mark": ["d2"]},
                {"say": "The small page from Nina arrives. Then Anna asks for a big file.",
                 "mark": ["nina"], "move": [[D_N, "req", 0, "back"], [B_D, "req", 800, "back"], [A_B, "req", 1600, "back"]],
                 "notes": [["top", "hello from ledger", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the too-big note that a firewall drops; back to the first scene
            "part": 3,
            "title": "A dropped too-big note leaves the big file stuck at 0 bytes",
            "chips": ["`ping -M do -s 1472` and `tracepath`", "The tunnel carries 1400; Nina keeps it 600 s",
                      "A firewall drops Fragmentation Needed"],
            "callout": ["warn", "Rule", "When small requests work and a big one hangs, look for a blocked ICMP message."],
            "show": ["ben", "hub", "rb", "anna", "d2", "nina", "ra", "gate"],
            "set": {"rb": {"rows": ["/0 hub", "/24 dc", ""]}},
            "beats": [
                {"say": "The tunnel carries 1400 bytes at most. Nina sends full boxes of 1,500 bytes.",
                 "voice": "The tunnel carries one thousand four hundred bytes at most. Nina sends full boxes of one thousand five hundred bytes.",
                 "mark": ["nina"], "move": [[D_N, "heavy", 0, "back"]],
                 "notes": [["right", "tunnel MTU 1400, the DF bit on", "plain"]]},
                {"say": "Depot 2 drops each full box and sends a note: too big. A firewall drops it.",
                 "voice": "Depot two drops each box, with a note: too big. A firewall drops the note.",
                 "mark": ["gate"], "set": {"gate": {"state": "closed"}},
                 "move": [[D_N, "heavy", 0, "back"], [D_N, "kill", 900]],
                 "notes": [["right", "Fragmentation Needed: dropped", "danger"]]},
                {"say": "The small page arrives, and the file of 300,000 bytes hangs at 0.",
                 "voice": "The small page arrives; the file of three hundred thousand bytes hangs at zero.",
                 "mark": ["anna"], "set": {"gate": {"state": "closed"}},
                 "notes": [["left", "0 out of 300000 bytes", "danger"]]},
                {"say": "In the code, the note is Fragmentation Needed. Without the drop rule, Nina keeps the new size for 600 seconds.",
                 "voice": "In the code, the note is fragmentation needed. With no drop rule, Nina keeps the new size six hundred seconds.",
                 "mark": ["gate"], "set": {"gate": {"state": "open"}},
                 "move": [[D_N, "heavy", 0, "back"], [D_N, "back", 900]],
                 "notes": [["right", "cache expires 599sec mtu 1400", "mint"]]},
                {"say": "Anna gets the whole file. Small requests work but a big one hangs: look for a blocked ICMP.",
                 "voice": "Anna gets the whole file. Small requests work but a big one hangs: look for a blocked I C M P.",
                 "mark": ["anna"], "move": [[D_N, "req", 0, "back"], [B_D, "req", 800, "back"], [A_B, "req", 1600, "back"]],
                 "notes": [["top", "small works, big hangs: look for ICMP", "mint"]]},
            ],
        },
    ],
}
