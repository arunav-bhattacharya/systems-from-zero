"""The stage of lesson cache-06: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/cache-06): David with his phone, the servers of the shop in the middle, the database, Victor and Redis.
The places are those of store-07, whose stage was checked: one thing in the middle and one on each side."""

MD, DL, DI, VD = "md", "dl", "di", "vd"
ALL = ["david", "base", "shop", "victor", "redis"]
MANY = [[DL, "heavy", 0], [DL, "heavy", 250], [DL, "heavy", 500], [DL, "heavy", 750]]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the servers of the ticket shop in the middle. David stands behind them on the left with a phone, and the database stands behind them on the right. In front stands Victor on the left, and Redis with the copies is on the right.",
    "legend": [["a request", "req"], ["a page", "msg"], ["a question to the database", "heavy"], ["a value goes into Redis", "write"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"base": {"wide": [182, -142], "phone": [88, -138]}, "david": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "david": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "David",
                  "opts": {"role": "customer", "shirt": "blue", "face": "right", "hold": "phone", "skin": "light", "hair": "#4A3A30", "scale": 1.25}},
        "base": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "Database", "tag": "over"},
        "shop": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Servers", "tag": "over"},
        "victor": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Victor",
                   "opts": {"role": "engineer", "shirt": "plum", "face": "right", "hold": "laptop", "skin": "deep", "hair": "#2B2523", "scale": 1.25}},
        "redis": {"kind": "Shelf", "at": [13, 0], "phone": [7, 0], "name": "Redis"},
    },
    "links": {MD: ["david", "shop", {"heads": "both"}], DL: ["shop", "base", {"heads": "both"}], DI: ["shop", "redis", {"heads": "both"}], VD: ["victor", "shop", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "One copy ends, and 5,000 phones ask", "show": ALL,
         "beats": [
             {"say": "At eight, David and five thousand others ask for the same page.", "mark": ["david"], "move": [[MD, "req", 0]], "notes": [["david", "5,000 phones", "sand"]]},
             {"say": "The copy in Redis has just ended.", "mark": ["redis"], "move": [[DI, "req", 0]], "notes": [["right", "nothing", "danger"]]},
             {"say": "So all of them go to the database, and the last one waits ten seconds.", "mark": ["base"], "move": MANY, "notes": [["base", "10 seconds", "danger"]]},
         ]},
        {"part": 1, "title": "Ask, load, put", "show": ALL,
         "beats": [
             {"say": "A server asks Redis first. The first time, nothing is there.", "mark": ["shop", "redis"], "move": [[DI, "req", 0]], "notes": [["right", "a miss", "sand"]]},
             {"say": "So it loads the page from the database, and puts a copy into Redis.", "mark": ["base"], "move": [[DL, "heavy", 0], [DL, "msg", 800, "back"], [DI, "write", 1600]], "notes": [["base", "200 ms", "sand"]]},
             {"say": "The next phone gets the copy, and the database can rest.", "mark": ["redis"], "move": [[MD, "req", 0], [DI, "msg", 600, "back"], [MD, "msg", 1200, "back"]], "notes": [["right", "about 1 ms", "mint"]]},
         ]},
        {"part": 2, "title": "A hundred misses at once", "show": ALL,
         "beats": [
             {"say": "Victor sends one hundred phones at the same moment.", "mark": ["victor"], "move": [[VD, "req", 0]], "notes": [["left", "100 phones", "sand"]]},
             {"say": "All of them look into Redis before the first page is loaded.", "mark": ["redis"], "move": [[DI, "req", 0], [DI, "req", 250], [DI, "req", 500]], "notes": [["right", "100 misses", "danger"]]},
             {"say": "So the database gets the same question one hundred times.", "mark": ["base"], "move": MANY, "notes": [["base", "100 questions", "danger"]]},
         ]},
        {"part": 3, "title": "The first one loads, the others wait", "show": ALL,
         "beats": [
             {"say": "Now each server has a list: this page, I load it already.", "mark": ["shop"], "notes": [["mid", "I load concert 7", "sand"]]},
             {"say": "The first request loads, and the others wait for its result.", "mark": ["shop", "base"], "move": [[DL, "heavy", 0], [DL, "msg", 800, "back"]], "notes": [["base", "1 question", "mint"]]},
             {"say": "But four servers have four lists. So the database gets four questions.", "mark": ["base"], "move": MANY, "notes": [["base", "4 questions", "sand"]]},
         ]},
        {"part": 4, "title": "A lock that all servers can see", "show": ALL,
         "beats": [
             {"say": "One server writes a note into Redis: I load this page.", "mark": ["redis"], "move": [[DI, "write", 0]], "notes": [["right", "lock: server 3", "sand"]]},
             {"say": "Only this server asks the database. The others look into Redis, and wait.", "mark": ["base"], "move": [[DL, "heavy", 0], [DI, "req", 300], [DI, "req", 700]], "notes": [["base", "1 question", "mint"]]},
             {"say": "If this server crashes, the note ends after five seconds.", "mark": ["redis"], "notes": [["right", "ends after 5 s", "sand"]]},
         ]},
        {"part": 5, "title": "Before the end, a random end, and nothing", "show": ALL,
         "beats": [
             {"say": "In the last ten seconds, one request loads the page again. Nobody waits for it.", "mark": ["redis"], "move": [[DL, "heavy", 0], [DL, "msg", 700, "back"], [DI, "write", 1400]], "notes": [["right", "a new copy", "mint"]]},
             {"say": "Each copy gets a random end, so ten thousand copies do not end together.", "mark": ["redis"], "notes": [["right", "54 to 66 minutes", "mint"]]},
             {"say": "For a concert that does not exist, Redis keeps a small sign for a minute.", "mark": ["redis"], "move": [[DI, "write", 0]], "notes": [["right", "no such concert", "sand"]]},
         ]},
        {"part": 6, "title": "Who loads, and who writes", "show": ALL,
         "callout": ["insight", "Rule", "Let one request load for all. Give each copy an end, with a random part."],
         "beats": [
             {"say": "Victor changes the price in the database first.", "mark": ["victor", "base"], "move": [[VD, "req", 0], [DL, "write", 700]], "notes": [["base", "a new price", "sand"]]},
             {"say": "Then the server deletes the copy in Redis. The next phone loads the new page.", "mark": ["redis"], "move": [[DI, "req", 0]], "notes": [["right", "deleted", "sand"]]},
             {"say": "At the next sale, David has the page at once.", "mark": ["david"], "move": [[MD, "req", 0], [MD, "msg", 700, "back"]], "notes": [["david", "1 question", "mint"]]},
         ]},
    ],
}
