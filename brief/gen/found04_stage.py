"""The stage of lesson found-04: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/found-04): the servers of Postly in the middle, the posts (the record) behind them on the left, the home lists behind them on the right,
a person who writes in front on the left, and a reader in front on the right. The places are those of found-03, whose stage was checked."""

WP, PP, PH, RP = "wp", "pp", "ph", "rp"
S, M, D = "sand", "mint", "danger"
n = lambda posts=None, mid=None, home=None, left=None, right=None: [[s, v[0], v[1]] for s, v in (("posts", posts), ("mid", mid), ("home", home), ("left", left), ("right", right)) if v]
ALL = ["posts", "postly", "home", "writer", "reader"]
NOHOME = ["posts", "postly", "writer", "reader"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the servers of Postly in the middle. The posts lie behind them on the left, and the home lists stand behind them on the right. In front stands a person who writes on the left, and a reader with a phone on the right.",
    "legend": [["a post or a read", "req"], ["a copy, or an answer", "msg"], ["too many copies", "heavy"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"home": {"wide": [182, -142], "phone": [88, -138]}, "posts": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "left": {"wide": [-182, 208], "phone": [-88, 162]}, "right": {"wide": [182, 208], "phone": [88, 162]}},
    "things": {
        "posts": {"kind": "Ledger", "at": [-13, 0], "phone": [-8, 0], "name": "Posts", "opts": {"rows": 4, "fresh": False, "scale": 1.15}},
        "home": {"kind": "Cylinder", "at": [0, 13], "phone": [0, 8], "name": "Home lists", "tag": "over"},
        "postly": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Postly", "tag": "over"},
        "writer": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Writer",
                   "opts": {"role": "customer", "shirt": "blue", "face": "right", "hold": "phone", "skin": "tan", "hair": "#3A3A3A", "scale": 1.25}},
        "reader": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Reader",
                   "opts": {"role": "customer", "shirt": "orange", "face": "left", "hold": "phone", "skin": "light", "hair": "#8a5a34", "scale": 1.25}},
    },
    "links": {WP: ["writer", "postly", {"heads": "end"}], PP: ["posts", "postly", {"heads": "both"}], PH: ["postly", "home", {"heads": "both"}], RP: ["reader", "postly", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "One queue for all copies", "show": ALL,
         "beats": [
             {"say": "A singer shares a photo. Postly must make three million copies, one for each fan.", "mark": ["postly"], "move": [[WP, "req", 0], [PH, "heavy", 900]], "notes": n(None, ("3,000,000 wait", D), None, ("the singer", S))},
             {"say": "One second later, David shares a photo for five friends. His five copies wait behind them.", "mark": ["writer"], "move": [[WP, "req", 0]], "notes": n(None, ("3,000,000 + 5 wait", D), None, ("David: 5 copies", S))},
             {"say": "Ten thousand copies go out in a second. So the friends see the photo after five minutes.", "mark": ["reader"], "move": [[PH, "heavy", 0]], "notes": n(None, ("10,000 in a second", S), None, None, ("5 minutes late", D))},
         ]},
        {"part": 1, "title": "Describe the load", "show": ALL,
         "beats": [
             {"say": "Twenty posts come in a second, and two thousand reads. So each post has one hundred reads.", "mark": ["postly"], "move": [[WP, "req", 0], [RP, "req", 300]], "notes": n(None, None, None, ("20 in a second", S), ("2,000 in a second", S))},
             {"say": "The size counts too. A photo has ten thousand times more bytes than a short text.", "mark": ["posts"], "notes": n(("2,000,000 bytes", S))},
             {"say": "In a small network, the middle has 21 followers, and the largest account has 67,725.", "voice": "In a small network, the middle has twenty-one followers, and the largest account has over sixty-seven thousand.", "mark": ["writer"], "notes": n(None, None, None, ("21, 457, 67,725", S))},
         ]},
        {"part": 2, "title": "Collect when somebody reads", "show": NOHOME, "links": {PH: "hide"},
         "beats": [
             {"say": "The simplest design keeps each post one time. This is the record.", "mark": ["posts"], "move": [[WP, "req", 0], [PP, "req", 900, "back"]], "notes": n(("one time", M), None, None, ("1 write", S))},
             {"say": "Somebody opens the app. Postly looks into one row for each person that the reader follows.", "mark": ["postly"], "move": [[RP, "req", 0], [PP, "msg", 900]], "notes": n(None, ("200 lookups", S), None, None, ("1 read", S))},
             {"say": "Two thousand reads make four hundred thousand lookups in a second, often for the same list.", "mark": ["postly"], "move": [[PP, "heavy", 0]], "notes": n(("400,000 a second", D), None, None, None, ("2,000 a second", S))},
         ]},
        {"part": 3, "title": "Copy when somebody writes", "show": ALL,
         "beats": [
             {"say": "Now each person has a home list that is ready. A new post goes into the list of each follower.", "mark": ["home"], "move": [[WP, "req", 0], [PH, "msg", 900]], "notes": n(None, None, ("200 copies", S), ("1 post", S))},
             {"say": "So a read is only one lookup.", "mark": ["reader"], "move": [[RP, "req", 0], [PH, "msg", 800, "back"]], "notes": n(None, None, ("1 lookup", M), None, ("1 read", S))},
             {"say": "Together, this is six thousand small jobs in a second, and not four hundred thousand.", "mark": ["postly"], "notes": n(None, ("6,000 in a second", M))},
         ]},
        {"part": 4, "title": "The largest account", "show": ALL,
         "beats": [
             {"say": "Each test has accounts with ten followers, and the average has two hundred. Both are quick.", "mark": ["writer"], "move": [[PH, "msg", 0]], "notes": n(None, None, None, ("200 on average", S))},
             {"say": "But the singer has three million. One post holds up all others for five minutes.", "mark": ["postly"], "move": [[PH, "heavy", 0]], "notes": n(None, ("5 minutes", D), None, ("3,000,000", D))},
             {"say": "With a second queue, David is quick. But the servers still make three million copies.", "mark": ["home"], "move": [[PH, "heavy", 0]], "notes": n(None, ("the same work", S), ("3,000,000 copies", D), ("David: at once", M))},
         ]},
        {"part": 5, "title": "Two designs together", "show": ALL,
         "callout": ["insight", "Rule", "Copy the small accounts, and collect the few large ones."],
         "beats": [
             {"say": "The post of the singer stays in the record, one time. Nothing is copied.", "mark": ["posts"], "move": [[WP, "req", 0], [PP, "req", 900, "back"]], "notes": n(("1 write", M), None, None, ("the singer", S))},
             {"say": "A fan reads the home list, and then the row of the singer: one more lookup.", "mark": ["reader"], "move": [[PH, "msg", 0, "back"], [PP, "msg", 700]], "notes": n(("1 lookup", M), None, ("1 lookup", M), None, ("1 read", S))},
             {"say": "The threshold comes from a promise: ten thousand copies in a second, and five seconds.", "mark": ["postly"], "notes": n(None, ("50,000 followers", S))},
         ]},
        {"part": 6, "title": "The price, and the choice", "show": ALL,
         "callout": ["warn", "Rule", "First count your load, and then choose the design."],
         "beats": [
             {"say": "A read now needs some more lookups, and the code has two ways.", "mark": ["postly"], "move": [[PP, "msg", 0], [PH, "msg", 300, "back"]], "notes": n(None, ("1 + 3 lookups", S))},
             {"say": "A small app needs none of this. With some thousand people, collect at each read.", "mark": ["posts"], "dim": ["home"], "move": [[PP, "msg", 0]], "notes": n(("no copies", M), ("a small app", S))},
             {"say": "So count your own data, and look for the largest customer first.", "mark": ["reader"], "notes": n(None, ("count first", M), None, None, ("the largest one?", S))},
         ]},
    ],
}
