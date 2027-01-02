"""The stage of lesson found-03: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/found-03): the queue in the middle, a guest with a phone behind it on the left, in two parts the front program in front on the left,
server 1 behind it on the right, and server 2 in front on the right. In part 2, the drive that both servers need stands at the place of the front program, and in the last part, Max."""

FQ, Q1, Q2, GQ = "fq", "q1", "q2", "gq"
S, M, D = "sand", "mint", "danger"
n = lambda guest=None, mid=None, s1=None, left=None, s2=None: [[s, v[0], v[1]] for s, v in (("guest", guest), ("mid", mid), ("s1", s1), ("left", left), ("s2", s2)) if v]
ALL = ["guest", "front", "queue", "one", "two"]
NOFRONT = ["guest", "queue", "one", "two"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the queue in the middle. A guest with a phone stands behind it on the left, and server 1 stands behind it on the right. Server 2 stands in front on the right. The place in front on the left changes: a drive, then the front program as a small gate, and at the end Max.",
    "legend": [["a request", "req"], ["an answer", "msg"], ["a late answer, or too many requests", "heavy"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"s1": {"wide": [182, -142], "phone": [88, -138]}, "guest": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "left": {"wide": [-182, 208], "phone": [-88, 162]}, "s2": {"wide": [182, 208], "phone": [88, 162]}},
    "things": {
        "guest": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Guest",
                  "opts": {"role": "customer", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light", "hair": "#8a5a34", "scale": 1.25}},
        "one": {"kind": "Server", "at": [0, 13], "phone": [0, 8], "name": "Server 1", "tag": "over"},
        "queue": {"kind": "Conveyor", "at": [0, 0], "phone": [0, 0], "name": "Queue", "tag": "over"},
        "front": {"kind": "Gate", "at": [0, -13], "phone": [0, -8], "name": "Front program"},
        "drive": {"kind": "Cylinder", "at": [0, -13], "phone": [1, -7], "name": "Drive"},
        "max": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Max",
                "opts": {"role": "engineer", "shirt": "blue", "face": "right", "hold": "laptop", "skin": "tan", "hair": "#3A3A3A", "scale": 1.25}},
        "two": {"kind": "Server", "at": [13, 0], "phone": [8, 0], "name": "Server 2"},
    },
    "links": {FQ: ["front", "queue", {"heads": "end"}], Q1: ["queue", "one", {"heads": "both"}], Q2: ["queue", "two", {"heads": "both"}], GQ: ["guest", "queue", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Both servers work, and nobody sees \"paid\"", "show": NOFRONT,
         "beats": [
             {"say": "Eight hundred payments come in each second. The servers can do one thousand, so each guest sees paid.", "mark": ["guest"], "move": [[GQ, "req", 0], [Q1, "req", 1200]], "notes": n(("paid", M), ("800 in a second", S))},
             {"say": "Server two stops for thirty seconds. Then it works again.", "mark": ["two"], "dim": ["two"], "notes": n(None, None, None, None, ("gone: 30 seconds", D))},
             {"say": "But now each phone asks again and again. Both servers are busy, and no guest sees paid.", "mark": ["guest"], "move": [[GQ, "heavy", 0]], "notes": n(("no answer", D), ("3,200 in a second", D), ("busy: 100%", S), None, ("busy: 100%", S))},
         ]},
        {"part": 1, "title": "A fault or a failure", "show": ["guest", "drive", "queue", "one", "two"],
         "beats": [
             {"say": "On Monday, server one can do all payments alone. One part is broken, and this is a fault.", "mark": ["one"], "dim": ["two"], "move": [[GQ, "req", 0], [Q1, "req", 700]], "notes": n(("paid", M), ("400 a second", S), ("can do 500", M))},
             {"say": "On Friday, too many come. Guests wait too long, and this is a failure.", "mark": ["guest"], "dim": ["two"], "move": [[GQ, "heavy", 0]], "notes": n(("no answer", D), ("800 a second", D), ("can do 500", S))},
             {"say": "Both servers need the same drive. If it stops, both stop: a single point of failure.", "mark": ["drive"], "dim": ["one", "two"], "notes": n(("no answer", D), ("both stop", D), ("stopped", D), ("both need it", D))},
         ]},
        {"part": 2, "title": "A timeout, and one retry", "show": NOFRONT,
         "beats": [
             {"say": "A request gets lost. The phone waits for two seconds, and this limit is its timeout.", "mark": ["guest"], "notes": n(("timeout: 2 s", S))},
             {"say": "Then it sends the same request again, a retry. This time, the answer comes.", "mark": ["guest"], "move": [[GQ, "req", 0], [Q1, "req", 1200]], "notes": n(("paid", M))},
             {"say": "The retry has the same payment number. So a server never takes the money two times.", "mark": ["one"], "notes": n(("payment 7001", S), None, ("7001 is paid", M))},
         ]},
        {"part": 3, "title": "The storm", "show": NOFRONT,
         "beats": [
             {"say": "Now all phones send retries. Eight hundred payments make three thousand two hundred requests in a second.", "mark": ["queue"], "move": [[GQ, "heavy", 0]], "notes": n(("3 retries each", S), ("800 x 4 = 3,200", D))},
             {"say": "The queue is full. Each request waits for fifty seconds, and its phone waits only two.", "mark": ["queue"], "notes": n(("waits 2 s", S), ("50,000 wait", D))},
             {"say": "So both servers work for phones that gave up. The fault is over, and the storm stays.", "mark": ["one", "two"], "move": [[Q1, "heavy", 0, "back"], [Q2, "heavy", 300, "back"]], "notes": n(("gave up", D), ("0 good answers", D), ("1,000 together", S))},
         ]},
        {"part": 4, "title": "A budget for retries", "show": ALL, "links": {GQ: "hide"},
         "beats": [
             {"say": "A phone sees only its own payment. The front program sees all requests, so it can count.", "mark": ["front"], "notes": n(("one payment", S), None, None, ("sees all", M))},
             {"say": "It lets one retry in for ten new payments. All other retries get a no at once.", "mark": ["front"], "move": [[FQ, "req", 0]], "notes": n(None, None, None, ("800 + 80 = 880", M))},
             {"say": "Now the servers can do more than comes in. So the queue gets shorter, but slowly.", "mark": ["queue"], "move": [[Q1, "req", 0], [Q2, "req", 300]], "notes": n(None, ("120 less", M))},
         ]},
        {"part": 5, "title": "Throw old requests away", "show": ALL, "links": {GQ: "hide"},
         "callout": ["insight", "Rule", "Limit the retries of all callers together, and do no work that nobody waits for."],
         "beats": [
             {"say": "The front program writes the time on each request.", "mark": ["front"], "move": [[FQ, "req", 0]], "notes": n(None, None, None, ("time: 21:00:12", S))},
             {"say": "A server looks at the time first. If a request is older than two seconds, the server throws it away.", "mark": ["one"], "move": [[Q1, "req", 0]], "notes": n(None, None, ("too old: away", S))},
             {"say": "So each answer is for a phone that still waits. When server two is back, all is good again.", "mark": ["guest"], "move": [[Q1, "msg", 0, "back"], [Q2, "msg", 300, "back"]], "notes": n(("paid", M), ("all is good", M), ("in time", M))},
         ]},
        {"part": 6, "title": "Why was it possible?", "show": ["guest", "max", "queue", "one", "two"],
         "beats": [
             {"say": "After the evening, Max does not ask who stopped the server. He asks why it was possible.", "mark": ["max"], "notes": n(None, None, None, ("why, and not who", S))},
             {"say": "The retries had no limit. So he writes a repair, with his name and a date.", "mark": ["max"], "notes": n(None, None, None, ("budget: Max, Friday", M))},
             {"say": "The next fault costs some guests an answer, for thirty seconds. Then all is well.", "mark": ["guest"], "move": [[GQ, "req", 0], [Q1, "req", 600]], "notes": n(("paid", M), ("30 seconds", S))},
         ]},
    ],
}
