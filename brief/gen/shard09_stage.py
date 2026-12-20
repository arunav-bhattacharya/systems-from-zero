"""The stage of lesson shard-09: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/shard09.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your library, with the encyclopedia of shops in three volumes, each with an index at the back.
2. The people: Mia, a reader (your app), and Ivy, the head librarian who keeps the catalogue (the cluster manager, os2).
   Two other librarians (os1 and os3) have no names.
3. The stake: Mia needs each page about a shop, fast, also on the day a librarian goes home.
4. The search: one shop from its id to its volume, then one question over each volume.
5. The first fix that fails: ask one volume only. It knows only its own pages, so the question goes to each volume,
   and a deep page sorts 50,000 hits to return 10.
6. The turn: two rounds (query, then fetch), photocopies that keep the books searchable when a shelf goes (yellow,
   then green), and volumes of 10 to 50 GB.
7. The return: back at the front desk, Mia asks again, and the three volumes answer. How many does your next index
   need?

The picture is the analogy of the lesson (brief/retrofit/shard-09.md): the index at the back of the notebook of
found-01, now an encyclopedia in three volumes. A volume = a primary shard, its index at the back = the Lucene index of
the shard, a photocopy on another shelf = a replica, the head librarian's catalogue = the cluster state. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The three librarian desks (the nodes) stand at the left,
right and back of a square; Mia stands at the front on the centre line, with a link to the left and the right desk
(they share v or u); the back desk has a link to each of them. The catalogue (back left) and the index of one volume (back right) are a mirror pair, and
the stopwatch stands at the front right. The centre stays empty for the link to the back desk.
"""

M_1, M_2, N_13, REP = "m1", "m2", "n13", "rep"

LIB = {"skin": "light", "hair": "#6b4a2e", "shirt": "purple"}
BASE = ["n1", "n2", "n3", "mia", "card"]
CAT = {"rows": ["0: os3,os1", "1: os1,os2", "2: os2,os3"]}
ASK = [[M_1, "req", 0], [M_2, "req", 0], [N_13, "req", 500], [N_13, "back", 1300, "back"], [M_1, "back", 1700, "back"],
       [M_2, "back", 1700, "back"]]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric library. Three librarians sit at desks on the left, the right and the back: the nodes os1, "
           "os2 and os3. Ivy, the head librarian, sits at os2. Mia, a reader, stands at the front. A catalogue card "
           "stands at the back left, and the index of one volume at the back right.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a copy", "write"]],
    "view": {"wide": [-350, -226, 700, 436], "phone": [-170, -260, 340, 566]},
    "slots": {
        "top": {"wide": [0, -206], "phone": [0, -238]},
        "left": {"wide": [-236, 180], "phone": [0, 252]},
        "right": {"wide": [236, 180], "phone": [0, 280]},
    },
    "things": {
        "n1": {"kind": "ServiceDesk", "at": [-8, -8], "phone": [-4, -4], "name": "Desk os1",
               "opts": dict(LIB, sign="os1", skin="medium", hair="#2b211c", shirt="blue")},
        "n2": {"kind": "ServiceDesk", "at": [8, 8], "phone": [4, 4], "name": "Ivy, os2",
               "opts": dict(LIB, sign="os2", bun=True)},
        "n3": {"kind": "ServiceDesk", "at": [-8, 8], "phone": [-4, 4], "name": "Desk os3",
               "opts": dict(LIB, sign="os3", skin="deep", hair="#1f1a17", shirt="green")},
        "mia": {"kind": "Person", "at": [8, -8], "phone": [5, -5], "name": "Mia",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "book", "skin": "light",
                         "hair": "#a0703c"}},
        "card": {"kind": "NoteCard", "at": [-18, 2], "phone": [6, -14], "name": "Catalogue", "tag": "over",
                 "opts": {"title": "catalog", "rows": CAT["rows"]}},
        "book": {"kind": "IndexBook", "at": [-4, 16], "phone": [-5, 12], "name": "Index, vol. 2", "tag": "over",
                 "opts": {"rows": ["0042", "0043", ""]}},
        "watch": {"kind": "Stopwatch", "at": [14, 0], "phone": [8, 0], "name": "Stopwatch", "opts": {"value": 0.1}},
    },
    "links": {
        M_1: ["mia", "n1", {"heads": "both"}],
        M_2: ["mia", "n2", {"heads": "both"}],
        N_13: ["n1", "n3", {"heads": "both"}],
        REP: ["n2", "n3", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: shards and replicas
            "part": 0,
            "title": "Each shop lives in exactly one volume",
            "chips": ["`number_of_shards: 3`, `number_of_replicas: 1`", "6, 2 and 4 shops; 768 slots",
                      "3 primaries are fixed at creation"],
            "show": BASE + ["book"],
            "links": {REP: "hide"},
            "beats": [
                {"say": "Mia walks into your library. The encyclopedia of shops has 3 volumes, each with an index at the back.",
                 "voice": "Mia walks into your library. The encyclopedia of shops has three volumes, each with an index at the back.",
                 "mark": ["mia"],
                 "notes": [["top", "a volume: a primary shard", "sand"]]},
                {"say": "Which volume holds M-0042? A hash of its id, mod 3, picks volume 2.",
                 "voice": "Which volume holds M zero zero four two? A hash of its id, modulo three, picks volume two.",
                 "mark": ["book"],
                 "notes": [["top", "hash(_routing) % number_of_primary_shards", "plain"]]},
                {"say": "So the count of volumes is fixed. Change 3 to 4, and most remainders change.",
                 "voice": "So the count of volumes is fixed. Change three to four, and most remainders change.",
                 "mark": ["book"],
                 "notes": [["right", "routing_num_shards: 768", "plain"]]},
                {"say": "A photocopy of each volume sits on another shelf. No librarian holds two copies of one volume.",
                 "mark": ["n1", "n3"],
                 "notes": [["left", "shops 6, 2 and 4; one primary each", "mint"]]},
                {"say": "But who keeps the list of which shelf holds what?",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 2, part 2: the cluster manager
            "part": 1,
            "title": "Ivy keeps the catalogue; 2 of 3 elect",
            "chips": ["`node.roles`, `cluster_manager`", "A new manager in 0.4 s; term 2 to 3",
                      "A frozen node: 63.1 s to a new manager"],
            "show": BASE + ["watch"],
            "links": {REP: "hide"},
            "beats": [
                {"say": "Ivy, the head librarian, keeps the catalogue. In the code, she is the elected cluster manager, `os2`.",
                 "voice": "Ivy, the head librarian, keeps the catalogue. In the code, she is the elected cluster manager, os two.",
                 "mark": ["n2", "card"],
                 "notes": [["top", "the cluster state: nodes, mappings, routing", "sand"]]},
                {"say": "Only Ivy changes the catalogue. Each librarian keeps a copy and routes with it.",
                 "mark": ["card"]},
                {"say": "Then Ivy goes home with a `docker compose stop`. In 0.4 seconds, 2 of 3 votes make `os1` the manager.",
                 "voice": "Then Ivy goes home with a stop. In zero point four seconds, two of three votes make os one the manager.",
                 "mark": ["n1"], "set": {"n2": {"sleep": True}, "watch": {"value": 0.05}},
                 "notes": [["left", "term 2 to 3", "mint"]]},
                {"say": "A librarian who freezes is slower to spot. With `pause`, a new manager took 63.1 seconds.",
                 "voice": "A librarian who freezes is slower to spot. With a pause, a new manager took sixty-three point one seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.9}},
                 "notes": [["right", "leader check: 10 s timeout, 3 retries", "danger"]]},
                {"say": "Ivy comes back as an ordinary librarian. So what happens to a new shop?",
                 "mark": ["n2"], "set": {"n2": {"sleep": False}}},
            ],
        },
        {   # chapter 3, part 3: writes and searches
            "part": 2,
            "title": "A write finds one volume, a search all",
            "chips": ["`PUT merchants/_doc/M-0054`, `_refresh`", "\"total\":2,\"successful\":2; 0 hits, then 1",
                      "`from + size` above 10,000 is rejected"],
            "callout": ["tip", "Deep pages", "Use search_after for deep pages, not a big from."],
            "show": BASE + ["book"],
            "set": {"book": {"rows": ["0042", "0043", "0054"], "hot": 2}},
            
            "beats": [
                {"say": "Mia adds the shop M-0054. It hashes to volume 2, whose primary is on `os2`.",
                 "voice": "Mia adds the shop M zero zero five four. It hashes to volume two, whose primary is on os two.",
                 "mark": ["n2"], "move": [[M_2, "write", 0]]},
                {"say": "Ivy logs it and sends it to the photocopy on `os3`. Both copies confirm.",
                 "voice": "Ivy logs it and sends it to the photocopy on os three. Both copies confirm.",
                 "mark": ["n3"], "move": [[REP, "write", 0]],
                 "notes": [["top", "\"total\":2,\"successful\":2", "mint"]]},
                {"say": "But a search finds 0 hits until the next refresh, every second by default.",
                 "voice": "But a search finds zero hits until the next refresh, every second by default.",
                 "mark": ["book"],
                 "notes": [["right", "GET by id finds it at once", "plain"]]},
                {"say": "Now Mia asks about bicycles. One index knows only its own volume, so each volume gets the question.",
                 "mark": ["mia"], "move": ASK,
                 "notes": [["left", "query, then fetch one page", "plain"]]},
                {"say": "Each volume returns its top ids, then one page is fetched. A deep page sorts 50,000 hits for 10.",
                 "voice": "Each volume returns its top ids, then one page is fetched. A deep page sorts fifty thousand hits for ten.",
                 "mark": ["n1", "n3"],
                 "notes": [["left", "Result window is too large", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: a node leaves
            "part": 3,
            "title": "A librarian leaves: yellow, then green",
            "chips": ["`_cluster/health`, `delayed_timeout`", "Green again after 60.3 to 61.2 s",
                      "Red: each copy of a shard gone"],
            "show": BASE + ["watch"],
            "set": {"watch": {"value": 0.1}},
            "links": {REP: "hide"},
            "beats": [
                {"say": "Then `os3` stops. Its copies of volumes 0 and 2 are gone, and the health is yellow at once.",
                 "voice": "Then os three stops. Its copies of volumes zero and two are gone, and the health is yellow at once.",
                 "mark": ["n3"], "set": {"n3": {"sleep": True}},
                 "notes": [["top", "2 unassigned replicas: NODE_LEFT", "danger"]]},
                {"say": "Ivy's photocopy of volume 2 becomes its primary. All 13 shops stay searchable.",
                 "voice": "Ivy's photocopy of volume two becomes its primary. All thirteen shops stay searchable.",
                 "mark": ["n2"]},
                {"say": "The manager waits 1 minute, in case `os3` only restarts.",
                 "voice": "The manager waits one minute, in case os three only restarts.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.5}}},
                {"say": "Then each missing copy goes to a shelf with no copy of it. At 40 MB a second, 30 GB takes about 13 minutes.",
                 "voice": "Then each missing copy goes to a shelf with no copy of it. At forty megabytes a second, thirty gigabytes takes about thirteen minutes.",
                 "mark": ["n1", "n2"],
                 "notes": [["right", "a peer recovery", "plain"]]},
                {"say": "Green again on 2 nodes, 60.3 to 61.2 seconds after the stop. Red needs each copy of one volume gone.",
                 "voice": "Green again on two nodes, about one minute after the stop. Red needs each copy of one volume gone.",
                 "mark": ["n1", "n2"], "set": {"watch": {"value": 0.6}},
                 "notes": [["left", "green: 60.3 to 61.2 s", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: size the shards
            "part": 4,
            "title": "Back at the desk: how many volumes?",
            "chips": ["`-Xms512m`, `vm.max_map_count: 262144`", "120 GB at 30 GB a shard: 4 primaries",
                      "Many primaries \"for growth\""],
            "callout": ["warn", "Rule", "Choose primaries from the expected size, at 10 to 50 GB a shard."],
            "show": BASE + ["watch"],
            "links": {REP: "hide"},
            "beats": [
                {"say": "Keep each volume between 10 and 50 GB. 120 GB of notes at about 30 GB a volume is 4 primaries.",
                 "voice": "Keep each volume between ten and fifty gigabytes. One hundred twenty gigabytes of notes at about thirty a volume is four primaries.",
                 "mark": ["card"],
                 "notes": [["top", "10 to 50 GB a shard", "sand"]]},
                {"say": "A big volume is slow to copy. At 40 MB a second, 200 GB takes over an hour.",
                 "voice": "A big volume is slow to copy. At forty megabytes a second, two hundred gigabytes takes over an hour.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.95}}},
                {"say": "Many small volumes cost more, because each search pays one request for each volume.",
                 "mark": ["mia"], "move": ASK},
                {"say": "Each librarian gets half the RAM for the heap. The page cache holds the busy segments.",
                 "mark": ["n1"],
                 "notes": [["right", "heap 512mb; vm.max_map_count 262144", "plain"]]},
                {"say": "Back at the front desk, Mia asks again, and three volumes answer. How many does your next index need?",
                 "mark": ["mia"], "move": ASK},
            ],
        },
    ],
}
