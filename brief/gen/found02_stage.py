"""The stage of lesson found-02: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/found-02): Sarah, the payment server, its queue, the dashboard, Helen and more servers.
The places are those of txn-07, whose stage was checked: one thing in the middle and one on each side."""

CS, SQ, SD, SH = "cs", "sq", "sd", "sh"

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the payment server in the middle. Sarah with her phone stands behind it on the left, and the dashboard lies behind it on the right. In front stands Helen or a group of more servers on the left, and the queue of the server on the right.",
    "legend": [["a request", "req"], ["an answer", "back"], ["a time or a count", "msg"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -150, 340, 332]},
    "slots": {"dash": {"wide": [182, -142], "phone": [88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "sarah": {"kind": "Person", "at": [-13, 0], "phone": [-7, 0], "name": "Sarah",
                  "opts": {"role": "customer", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light", "bun": True, "hair": "#4a4542", "scale": 1.25}},
        "dash": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Graph", "opts": {"rows": 2, "fresh": False, "scale": 1.15}},
        "svc": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Payment server", "tag": "over"},
        "helen": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Helen",
                  "opts": {"role": "engineer", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "tan", "bun": True, "hair": "#8a5a34", "scale": 1.25}},
        "more": {"kind": "Server", "at": [0, -13], "phone": [0, -7], "name": "More servers"},
        "queue": {"kind": "Conveyor", "at": [13, 0], "phone": [7, 0], "name": "Queue"},
    },
    "links": {CS: ["sarah", "svc", {"heads": "both"}], SQ: ["svc", "queue", {"heads": "both"}], SD: ["svc", "dash", {"heads": "end"}], SH: ["svc", "helen", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Two numbers, both true", "show": ["sarah", "dash", "svc", "queue", "helen"], "links": {SH: "hide"},
         "callout": ["warn", "Rule", "An average can be the time of nobody."],
         "beats": [
             {"say": "Sarah pays in the app, and she waits for eight seconds.", "mark": ["sarah"], "move": [[CS, "req", 200]], "notes": [["mid", "Sarah: 8,000 ms", "danger"]]},
             {"say": "The dashboard shows the average of one hundred payments, and it is green.", "mark": ["dash"], "move": [[SD, "msg", 0]], "notes": [["dash", "average: 209 ms", "mint"]]},
             {"say": "Helen looks into the log: ninety-eight payments were quick, and two were not.", "mark": ["helen"], "notes": [["left", "98 quick, 2 slow", "sand"]]},
         ]},
        {"part": 1, "title": "Work and wait", "show": ["sarah", "dash", "svc", "queue", "helen"], "links": {SH: "hide"},
         "beats": [
             {"say": "The request of Sarah comes to the server, but the worker is busy.", "mark": ["svc"], "move": [[CS, "req", 0]], "notes": [["mid", "busy: a long report", "sand"]]},
             {"say": "So the request stands in the queue, and nobody works on it.", "mark": ["queue"], "move": [[SQ, "req", 0]], "notes": [["right", "wait: 7,950 ms", "danger"]]},
             {"say": "The work itself is short, and then the answer goes back.", "mark": ["svc"], "move": [[SQ, "req", 0, "back"], [CS, "back", 700, "back"]], "notes": [["mid", "work: 50 ms", "mint"]]},
         ]},
        {"part": 2, "title": "The wait explodes", "show": ["sarah", "dash", "svc", "queue", "helen"], "links": {SH: "hide"},
         "beats": [
             {"say": "On average, a payment needs ten milliseconds of work, and the worker is busy half of the time.", "mark": ["svc"], "notes": [["mid", "50% busy: 20 ms", "mint"]]},
             {"say": "At ninety percent, the same work takes ninety-nine milliseconds on average.", "mark": ["queue"], "move": [[SQ, "req", 0]], "notes": [["mid", "90% busy: 99 ms", "sand"]]},
             {"say": "At ninety-nine percent, it takes nine hundred and three, and nearly all of it is the queue.", "mark": ["queue"], "move": [[SQ, "req", 0], [SQ, "req", 400]], "notes": [["mid", "99% busy: 903 ms", "danger"]]},
         ]},
        {"part": 3, "title": "p50 and p99", "show": ["sarah", "dash", "svc", "queue", "helen"], "links": {SH: "hide"},
         "beats": [
             {"say": "Helen sorts the one hundred payments, the quickest first.", "mark": ["helen"], "notes": [["left", "sort by time", "sand"]]},
             {"say": "Number fifty is the normal payment, and its name is `p50`.", "voice": "Number fifty is the normal payment, and its name is p fifty.", "mark": ["dash"], "move": [[SD, "msg", 0]], "notes": [["dash", "p50: 50 ms", "mint"]]},
             {"say": "Number ninety-nine is the slow one, and now the dashboard shows Sarah.", "mark": ["dash", "sarah"], "move": [[SD, "msg", 0]], "notes": [["dash", "p99: 8,000 ms", "danger"]]},
         ]},
        {"part": 4, "title": "Add counts, not percentiles", "links": {CS: "hide"}, "show": ["dash", "svc", "queue", "more"],
         "beats": [
             {"say": "A second server has its own payments, and it also has slow ones.", "mark": ["more"], "notes": [["mid", "A: 98 quick, 2 slow", "plain"], ["left", "B: 97 quick, 3 slow", "plain"]]},
             {"say": "The average of many p99 values can be a time that no request took.", "voice": "The average of many p ninety-nines can be a time that no request took.", "mark": ["dash"], "notes": [["dash", "average of p99", "danger"]]},
             {"say": "So add the counts first, and then read the percentile.", "mark": ["dash"], "move": [[SD, "msg", 0]], "notes": [["dash", "195 quick, 5 slow", "mint"]]},
         ]},
        {"part": 5, "title": "A speed test that lies", "show": ["sarah", "dash", "svc", "queue", "helen"],
         "beats": [
             {"say": "Helen tests the server with ten connections, and each one waits for its answer.", "mark": ["helen"], "move": [[SH, "req", 0, "back"]], "notes": [["left", "10 connections", "plain"]]},
             {"say": "The server stops for one point four seconds, and the test stops too.", "mark": ["svc"], "notes": [["mid", "pause: 1.4 s", "danger"], ["left", "p99: 9 ms", "mint"]]},
             {"say": "New customers do not wait for an old answer, so fourteen hundred requests come in the pause.", "mark": ["sarah"], "move": [[CS, "req", 0], [CS, "req", 300], [CS, "req", 600]], "notes": [["mid", "1,400 requests", "danger"]]},
             {"say": "A test that sends by the clock shows the pause.", "mark": ["helen"], "move": [[SH, "req", 0, "back"], [SH, "req", 300, "back"], [SH, "req", 600, "back"]], "notes": [["left", "p99: 1.28 s", "sand"]]},
         ]},
        {"part": 6, "title": "One page, one hundred answers", "links": {CS: "hide"}, "show": ["dash", "svc", "queue", "more"],
         "callout": ["insight", "Rule", "One slow answer makes the full page slow."],
         "beats": [
             {"say": "The start page asks one hundred services, and it waits for all of them.", "mark": ["more"], "move": [[SH, "req", 0], [SH, "req", 300], [SH, "req", 600]], "notes": [["left", "100 services", "plain"]]},
             {"say": "Each one is slow only one time in a hundred, but sixty-three of one hundred pages are slow.", "mark": ["svc"], "notes": [["mid", "63% slow pages", "danger"]]},
             {"say": "After fifteen milliseconds, the page asks a second server and takes the first answer.", "mark": ["more"], "move": [[SH, "req", 0], [SH, "back", 700, "back"]], "notes": [["mid", "p99: 30 ms", "mint"]]},
         ]},
    ],
}
