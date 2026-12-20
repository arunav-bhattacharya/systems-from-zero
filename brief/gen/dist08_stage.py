"""The stage of lesson dist-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the test site of a new car (your service: a primary n1 that copies each write to n2). The car passed
   500 drives on a sunny road.
2. The people: Anna, the engineer with the drawing (the model checker); Ben, who runs the crash lab with its camera
   (deterministic simulation); Nina, from a safety agency (Jepsen).
3. The stake: one rare crash. Seed 4 failed after 576 events: n2 acknowledged write 20, and an old copy of value 19
   overwrote it.
4. The search: one crash, from near: which layer of testing can find it, and replay it?
5. The first fix: check the drawing for each case (TLA+). It finds design bugs, but the states grow fast and the
   drawing is not the car.
6. The turn: crash the real code in a lab that a seed controls, and replay each crash from its film (seed 36; the
   epoch fix has 0 failures on 10,000 seeds). The limit: the lab stages only the crashes that somebody imagined, so
   the agency crashes the car its own way, and small benches and a supervised drive cover the rest.
7. The return: the sunny road again, and the car passed each layer. In your code: which layer searches for the rare
   crash?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the layers of car testing of the
`analogy` of the lesson. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The car stands in the middle, the crash wall on the
centre line at the back and the seat belt bench on the centre line at the front. Anna (front left) and Ben (front right)
are a mirror pair, with the drawing and the camera beside them. Nina (back left) and the traffic (back right) are a
mirror pair. Anna and Ben share u = 0 or v = 0 with the car. On the phone the scene is a tall column:
the drawing and the camera stand at the front, under Anna and Ben.
"""

AC, BC, NC, TC = "ac", "bc", "nc", "tc"   # Anna, Ben, Nina and the traffic to the car

ALL = ["car", "wall", "anna", "ben", "drawing", "camera"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric test site. A small car stands in the middle, and a crash wall with yellow and black bands "
           "stands behind it. Anna stands at the front left with a drawing, and Ben at the front right with a film "
           "camera. Later, Nina stands at the back left, a line of cars waits at the back right, and a bench stands "
           "at the front.",
    "legend": [["a check of the design or the car", "msg"], ["a fault on purpose: a crash, a pause, a cut", "kill"]],
    "view": {"wide": [-350, -190, 700, 380], "phone": [-170, -210, 340, 610]},
    "slots": {
        "top": {"wide": [0, -170], "phone": [0, -190]},
        "left": {"wide": [-236, -96], "phone": [0, 340]},
        "right": {"wide": [236, -96], "phone": [0, 370]},
    },
    "things": {
        "car": {"kind": "Car", "at": [0, 0], "phone": [0, 0], "name": "Test car", "opts": {"mat": "blue"}},
        "wall": {"kind": "CrashWall", "at": [-9, 9], "phone": [-10, 10], "name": "Crash wall"},
        "anna": {"kind": "Person", "at": [0, -8], "phone": [0, -7], "name": "Anna",
                 "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [8, 0], "phone": [7, 0], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "drawing": {"kind": "NoteCard", "at": [-4, -8], "phone": [9, -15], "name": "Drawing",
                    "opts": {"title": "drawing", "rows": ["vote", "restart", "vote"]}},
        "camera": {"kind": "FilmCamera", "at": [8, 4], "phone": [15, -9], "name": "Camera"},
        "nina": {"kind": "Person", "at": [-9, 1], "phone": [-7, 1], "name": "Nina",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "medium",
                          "hair": "#3b2a20"}},
        "traffic": {"kind": "CarQueue", "at": [-1, 9], "phone": [-1, 5], "name": "Traffic", "opts": {"cars": 3}},
        "bench": {"kind": "ToolBench", "at": [6, -6], "phone": [8, -8], "name": "Belt bench", "opts": {"tool": "lift"}},
    },
    "links": {
        AC: ["anna", "car", {"heads": "end"}],
        BC: ["ben", "car", {"heads": "end"}],
        NC: ["nina", "car", {"heads": "end"}],
        TC: ["traffic", "car", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: 500 passing runs prove little
            "part": 0,
            "title": "500 sunny drives miss one rare crash",
            "chips": ["A test that passes 500 times", "Seed 4 fails after 576 events",
                      "Write 20 is lost after a cut link"],
            "show": ALL,
            "links": {NC: "hide", TC: "hide"},
            "beats": [
                {"say": "Your team tests a new car. It passes 500 drives on a sunny road.",
                 "voice": "Your team tests a new car. It passes five hundred drives on a sunny road.",
                 "mark": ["car"],
                 "notes": [["top", "500 drives, all passed", "sand"]]},
                {"say": "In the code, those are 500 runs near the common case. The bug hides in one rare schedule.",
                 "voice": "In the code, those are five hundred runs near the common case. The bug hides in one rare schedule.",
                 "mark": ["car"]},
                {"say": "So Ben searches crashes on purpose. Seed 4 failed after 576 events.",
                 "voice": "So Ben searches crashes on purpose. Seed four failed after five hundred seventy-six events.",
                 "mark": ["ben"], "move": [[BC, "kill", 0]], "set": {"wall": {"dent": True}},
                 "notes": [["right", "seed 4: failed after 576 events", "danger"]]},
                {"say": "A cut link made n2 take over, and n2 acknowledged write 20. Then an old copy of value 19 overwrote it.",
                 "voice": "A cut link made N two take over, and N two acknowledged write twenty. Then an old copy of value nineteen overwrote it.",
                 "mark": ["wall"], "set": {"wall": {"dent": True}},
                 "notes": [["top", "an acknowledged write is lost", "danger"]]},
                {"say": "Seed 4 replays the same 190 lines. Where does the search start?",
                 "voice": "Seed four replays the same one hundred ninety lines. Where does the search start?",
                 "mark": ["camera"], "set": {"wall": {"dent": True}}},
            ],
        },
        {   # chapter 2, part 2: model checking the design with TLA+
            "part": 1,
            "title": "The drawing checks cases, not the car",
            "chips": ["TLA+ and its model checker, TLC", "268 states grow to 151,320", "The model is not the code"],
            "show": ALL,
            "links": {NC: "hide", TC: "hide"},
            "beats": [
                {"say": "Anna checks the drawing for each case: in the code, a model checker such as TLA+.",
                 "voice": "Anna checks the drawing for each case: in the code, a model checker such as T L A plus.",
                 "mark": ["drawing"],
                 "notes": [["left", "the drawing: the design", "sand"]]},
                {"say": "It visits each state of a small model and returns the shortest path to a broken rule.",
                 "mark": ["drawing"]},
                {"say": "In the election sketch, a vote, a restart and a second vote give two leaders.",
                 "mark": ["drawing"], "set": {"drawing": {"mark": "bad"}},
                 "notes": [["left", "vote, restart, vote: two leaders", "danger"]]},
                {"say": "But the cases grow fast. The fixed election grew from 268 states to 151,320.",
                 "voice": "But the cases grow fast. The fixed election grew from two hundred sixty-eight states to one hundred fifty-one thousand three hundred twenty.",
                 "mark": ["drawing"],
                 "notes": [["top", "268 to 151,320 states", "danger"]]},
                {"say": "But a correct drawing can hide a loose bolt. How do you test the real car?",
                 "mark": ["car"]},
            ],
        },
        {   # chapter 3, part 3: deterministic simulation of real code
            "part": 2,
            "title": "One film replays the exact crash",
            "chips": ["Deterministic simulation with a seed", "Seed 36: value 9 overwrites value 10",
                      "Faults that nobody put in the lab"],
            "callout": ["insight", "Rule", "Send each choice of a run through one seed and one virtual clock."],
            "show": ALL,
            "links": {NC: "hide", TC: "hide"},
            "beats": [
                {"say": "Ben crashes real cars in his lab and films each one. In the code, one seed decides each choice.",
                 "mark": ["camera"], "move": [[BC, "kill", 0]], "set": {"camera": {"on": True}},
                 "notes": [["right", "one seed, one virtual clock", "sand"]]},
                {"say": "Only the lab moves its clock. Seed 36 ran two times, the same byte for byte.",
                 "voice": "Only the lab moves its clock. Seed thirty-six ran two times, the same byte for byte.",
                 "mark": ["camera"], "set": {"camera": {"on": True}},
                 "notes": [["right", "two runs, the same byte for byte", "mint"]]},
                {"say": "In seed 36, n1 pauses, and n2 takes over at 440 ms. At 520 ms, n1 overwrites value 10.",
                 "voice": "In seed thirty-six, N one pauses, and N two takes over at four hundred forty milliseconds. At five hundred twenty, N one overwrites value ten.",
                 "mark": ["wall"], "move": [[BC, "kill", 0]], "set": {"wall": {"dent": True}},
                 "notes": [["top", "an old copy of value 9 wins", "danger"]]},
                {"say": "The fix, an epoch, is a fencing token for the primary: 0 failures on 10,000 seeds.",
                 "voice": "The fix, an epoch, is a fencing token for the primary: zero failures on ten thousand seeds.",
                 "mark": ["car"],
                 "notes": [["top", "epochs: 0 failures on 10,000 seeds", "mint"]]},
                {"say": "But the lab stages only imagined crashes. Who crashes the car another way?",
                 "mark": ["wall"]},
            ],
        },
        {   # chapter 4, part 4: Jepsen and Elle test from outside
            "part": 3,
            "title": "The agency judges what the clients saw",
            "chips": ["Jepsen: generator, nemesis, history, checker", "1,559 runs lost a write; clients saw 883",
                      "Damage that no client saw"],
            "show": ALL + ["nina"],
            "links": {TC: "hide"},
            "beats": [
                {"say": "Nina, from a safety agency, buys the car in a showroom and crashes it her way. That is Jepsen.",
                 "mark": ["nina"],
                 "notes": [["left", "Nina: the agency, Jepsen", "sand"]]},
                {"say": "It uses real machines and a real network, and its nemesis splits, pauses and kills.",
                 "mark": ["nina"], "move": [[NC, "kill", 0], [NC, "kill", 700]]},
                {"say": "It judges only what the clients saw. In the lab, 1,559 runs lost a write, and the clients saw 883.",
                 "voice": "It judges only what the clients saw. In the lab, one thousand five hundred fifty-nine runs lost a write, and the clients saw eight hundred eighty-three.",
                 "mark": ["car"],
                 "notes": [["top", "1,559 lost, 883 seen by a client", "danger"]]},
                {"say": "Jepsen still found two safety issues in TigerBeetle, which has its own large simulator.",
                 "voice": "Jepsen still found two safety issues in Tiger Beetle, which has its own large simulator.",
                 "mark": ["nina"],
                 "notes": [["left", "TigerBeetle: 2 safety issues", "danger"]]},
                {"say": "Tests prove the presence of bugs, not their absence. So what runs on each change?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 5, part 5: fault injection, chaos, property tests
            "part": 4,
            "title": "Small benches, then a drive in traffic",
            "chips": ["Toxiproxy, jqwik, a chaos experiment", "jqwik shrank the fault to 125 ms",
                      "Rare combinations of faults"],
            "show": ALL + ["nina", "traffic", "bench"],
            "beats": [
                {"say": "Ben also tests one seat belt on a bench: a property test with made-up faults.",
                 "mark": ["bench"],
                 "notes": [["top", "one part, made-up inputs", "sand"]]},
                {"say": "jqwik shrank a failure to a pause of 125 ms. That is just over the timeout of 100 ms.",
                 "voice": "J Q wick shrank a failure to a pause of one hundred twenty-five milliseconds. That is just over the timeout of one hundred.",
                 "mark": ["bench"],
                 "notes": [["top", "Pause(at=100, forMs=125)", "plain"]]},
                {"say": "Fault injection, such as Toxiproxy, puts one bad road between your code and a service.",
                 "voice": "Fault injection, such as Toxi proxy, puts one bad road between your code and a service.",
                 "mark": ["car"]},
                {"say": "Last, a drive in traffic: a chaos experiment on the real system, with a small blast radius.",
                 "mark": ["traffic"], "move": [[TC, "msg", 0]],
                 "notes": [["right", "steady state, small blast radius", "plain"]]},
                {"say": "On the sunny road, the car passed each layer. In your code, which layer searches for the rare crash?",
                 "mark": ["car"]},
            ],
        },
    ],
}
