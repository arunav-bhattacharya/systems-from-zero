"""The stage of lesson net-12: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/net-12): the app, the balancer in the middle, the two ticket servers, and Emma.
The places are those of txn-07, whose stage was checked: one thing in the middle and one on each side."""

AB, BA, BB = "ab", "ba", "bb"
ALL = ["app", "ta", "bal", "emma", "tb"]
GO_A = [[AB, "req", 0], [BA, "req", 600], [BA, "back", 1300, "back"], [AB, "back", 1900, "back"]]
GO_B = [[AB, "req", 0], [BB, "req", 600], [BB, "back", 1300, "back"], [AB, "back", 1900, "back"]]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a load balancer in the middle. The app stands behind it on the left, and the server ticket-a behind it on the right. In front stands Emma on the left, and the server ticket-b on the right.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a reset", "kill"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-160, -150, 340, 332]},
    "slots": {"ta": {"wide": [182, -142], "phone": [88, -114]}, "app": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "app": {"kind": "Server", "at": [-13, 0], "phone": [-7, 0], "name": "App"},
        "ta": {"kind": "Server", "at": [0, 13], "phone": [0, 7], "name": "ticket-a"},
        "bal": {"kind": "Globe", "at": [0, 0], "phone": [0, 0], "name": "Balancer", "tag": "over"},
        "emma": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Emma",
                 "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#6B4A35", "scale": 1.25}},
        "tb": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "ticket-b"},
    },
    "links": {AB: ["app", "bal", {"heads": "both"}], BA: ["bal", "ta", {"heads": "both"}], BB: ["bal", "tb", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Thirty mornings", "show": ALL,
         "beats": [
             {"say": "Each morning, the first ticket fails with a reset.", "mark": ["app"], "move": [[AB, "req", 0], [AB, "kill", 900, "back"]], "notes": [["mid", "Connection reset", "danger"]]},
             {"say": "The second try works, and then each ticket of the day.", "mark": ["ta"], "move": GO_A, "notes": [["ta", "200", "mint"]]},
             {"say": "So Emma looks for something that happens only after a quiet time.", "mark": ["emma"], "notes": [["left", "30 mornings, 30 errors", "sand"]]},
         ]},
        {"part": 1, "title": "One address, two servers", "show": ALL,
         "beats": [
             {"say": "The app knows one address, and the balancer gives the first request to ticket-a.", "mark": ["bal", "ta"], "move": GO_A, "notes": [["mid", "10.10.1.2", "sand"]]},
             {"say": "The next request goes to ticket-b.", "mark": ["bal", "tb"], "move": GO_B, "notes": [["right", "its turn", "plain"]]},
             {"say": "If ticket-b gives no answer to two health checks, it is out of the list.", "mark": ["tb"], "move": [[BB, "req", 0], [BB, "req", 900]], "notes": [["right", "out of the list", "danger"]]},
         ]},
        {"part": 2, "title": "Connections or requests", "show": ALL,
         "beats": [
             {"say": "A layer four balancer chooses one server for the life of a connection.", "mark": ["ta"], "move": [[AB, "req", 0], [BA, "req", 500], [AB, "req", 700], [BA, "req", 1200]], "notes": [["ta", "a, a, a, a", "sand"]]},
             {"say": "A layer seven balancer chooses for each request.", "mark": ["ta", "tb"], "move": [[AB, "req", 0], [BA, "req", 500], [AB, "req", 700], [BB, "req", 1200]], "notes": [["mid", "a, b, a, b", "mint"]]},
             {"say": "Both servers see the balancer as the caller, so the real address goes into a header.", "mark": ["bal"], "notes": [["right", "X-Forwarded-For", "plain"]]},
         ]},
        {"part": 3, "title": "The quiet night", "show": ALL,
         "callout": ["warn", "Rule", "A quiet connection can be dead, and nobody tells you."],
         "beats": [
             {"say": "After the last ticket, the pool keeps the connection open.", "mark": ["app"], "notes": [["app", "pool: open", "mint"]]},
             {"say": "After three hundred and fifty quiet seconds, the balancer forgets it.", "mark": ["bal"], "notes": [["app", "pool: open", "mint"], ["mid", "350 s: forgotten", "danger"]]},
             {"say": "In the morning, the first ticket goes out on this connection, and a reset comes back.", "mark": ["app", "bal"], "move": [[AB, "req", 0], [AB, "kill", 900, "back"]], "notes": [["mid", "reset", "danger"]]},
         ]},
        {"part": 4, "title": "Close first, and try again safely", "show": ALL,
         "callout": ["insight", "Rule", "The side that sends the next request closes first."],
         "beats": [
             {"say": "Emma sets the clock of the pool below the clock of the balancer.", "mark": ["emma", "app"], "notes": [["app", "pool: 300 s", "mint"], ["mid", "balancer: 350 s", "sand"]]},
             {"say": "So the pool closes the connection itself, and the first ticket gets a new one.", "mark": ["app", "ta"], "move": GO_A, "notes": [["ta", "200", "mint"]]},
             {"say": "And each purchase has a number, so a second try sells nothing two times.", "mark": ["tb"], "move": GO_B, "notes": [["right", "purchase 7001", "mint"]]},
         ]},
        {"part": 5, "title": "A limit for each wait", "show": ALL,
         "beats": [
             {"say": "One call waits for a connection, and then for an answer.", "mark": ["app"], "move": [[AB, "req", 0]], "notes": [["app", "1 s and 1 s", "sand"]]},
             {"say": "An answer in small pieces passes both limits, and it needs ten seconds.", "mark": ["ta"], "move": [[BA, "back", 0, "back"], [BA, "back", 600, "back"], [BA, "back", 1200, "back"]], "notes": [["ta", "10 s", "danger"]]},
             {"say": "Only a limit for the full call stops it.", "mark": ["app"], "notes": [["app", "deadline: 2 s", "mint"]]},
         ]},
        {"part": 6, "title": "All clocks on one line", "show": ALL,
         "beats": [
             {"say": "The pool of the app has the shortest clock for a quiet connection.", "mark": ["app"], "notes": [["app", "300 s", "mint"]]},
             {"say": "The balancer waits a little longer.", "mark": ["bal"], "notes": [["app", "300 s", "mint"], ["mid", "350 s", "sand"]]},
             {"say": "The servers wait the longest, so nobody sends into a dead connection.", "mark": ["ta", "tb"], "notes": [["app", "300 s", "mint"], ["mid", "350 s", "sand"], ["right", "400 s", "sand"]]},
         ]},
    ],
}
