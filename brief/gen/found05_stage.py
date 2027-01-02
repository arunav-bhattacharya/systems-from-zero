"""The stage of lesson found-05: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/found-05): the machine in the middle, the file of the day behind it on the left, the bank behind it on the right,
worker 1 in front on the left, and workers 2 to 4 in front on the right. The places are those of found-04, whose stage was checked."""

FM, MB, W1, W2 = "fm", "mb", "w1", "w2"
S, M, D = "sand", "mint", "danger"
n = lambda file=None, mid=None, bank=None, one=None, more=None: [[s, v[0], v[1]] for s, v in (("file", file), ("mid", mid), ("bank", bank), ("one", one), ("more", more)) if v]
ALL = ["file", "machine", "bank", "worker", "others"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the machine in the middle. The file of the day lies behind it on the left, and the bank stands behind it on the right. In front stands worker 1 on the left, and the workers 2 to 4 on the right.",
    "legend": [["lines of the file", "req"], ["sums, or the list", "msg"], ["work for one worker", "heavy"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"bank": {"wide": [182, -142], "phone": [88, -138]}, "file": {"wide": [-182, -142], "phone": [-88, -138]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "one": {"wide": [-182, 208], "phone": [-88, 162]}, "more": {"wide": [182, 208], "phone": [88, 162]}},
    "things": {
        "file": {"kind": "Ledger", "at": [-13, 0], "phone": [-8, 0], "name": "File", "opts": {"rows": 4, "fresh": False, "scale": 1.15}},
        "bank": {"kind": "Vault", "at": [0, 13], "phone": [0, 8], "name": "Bank"},
        "machine": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Machine", "tag": "over"},
        "worker": {"kind": "Person", "at": [0, -13], "phone": [0, -8], "name": "Worker 1",
                   "opts": {"role": "customer", "shirt": "blue", "face": "right", "skin": "tan", "hair": "#3A3A3A", "scale": 1.25}},
        "others": {"kind": "Person", "at": [13, 0], "phone": [8, 0], "name": "Others",
                   "opts": {"role": "customer", "shirt": "orange", "face": "left", "skin": "light", "hair": "#8a5a34", "scale": 1.25}},
    },
    "links": {W1: ["worker", "machine", {"heads": "end"}], FM: ["file", "machine", {"heads": "end"}], MB: ["machine", "bank", {"heads": "end"}], W2: ["others", "machine", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "One core is full", "show": ALL,
         "beats": [
             {"say": "Alice rents a machine with four cores. The job of the night still takes three hours.", "mark": ["machine"], "move": [[FM, "req", 0]], "notes": n(None, ("4 cores, 3 hours", D), ("closed since 3:00", D))},
             {"say": "For most of the night, one worker works, and three cores have nothing to do.", "mark": ["worker"], "move": [[W1, "heavy", 0]], "notes": n(None, ("about 25% busy", S), None, ("full", S), ("no work", D))},
         ]},
        {"part": 1, "title": "Two parts, and their workers", "show": ALL,
         "beats": [
             {"say": "Part one checks each payment. One worker goes through the full file.", "mark": ["worker"], "move": [[FM, "req", 0], [W1, "heavy", 500]], "notes": n(("960,000 lines", S), ("160 minutes", D), None, ("checks", S), ("3 cores empty", D))},
             {"say": "Part two makes the reports. Here all workers can work at the same time.", "mark": ["others"], "move": [[W1, "req", 0], [W2, "req", 300]], "notes": n(None, ("80 / 4 = 20 minutes", M), None, ("reports", S), ("reports", S))},
         ]},
        {"part": 2, "title": "Calculate the floor", "show": ALL,
         "beats": [
             {"say": "With sixteen cores, the job takes one hundred and sixty-five minutes.", "mark": ["machine"], "notes": n(None, ("160 + 80 / 16 = 165", S), ("closed after 120", D))},
             {"say": "With a thousand cores, it is still one hundred and sixty. This is the floor.", "mark": ["worker"], "move": [[W1, "heavy", 0]], "notes": n(None, ("never under 160", D), None, ("serial part", S), ("cores empty", D))},
         ]},
        {"part": 3, "title": "Cut the serial part", "show": ALL,
         "callout": ["insight", "Rule", "A line belongs to the piece where it begins."],
         "beats": [
             {"say": "No check needs the answer of another check. So the file can be cut into four pieces.", "mark": ["file"], "move": [[FM, "req", 0], [FM, "req", 500]], "notes": n(("4 pieces", M))},
             {"say": "Each worker reads the lines that begin in its piece, and keeps its own sums.", "mark": ["others"], "move": [[W1, "req", 0], [W2, "req", 200]], "notes": n(None, None, None, ("piece 1, own sums", M), ("pieces 2 to 4", M))},
             {"say": "At the end, one worker adds these sums together. This takes less than a millisecond.", "mark": ["worker"], "move": [[W1, "msg", 0]], "notes": n(None, ("one last sum", S))},
         ]},
        {"part": 4, "title": "One hour, for the same money", "show": ALL,
         "beats": [
             {"say": "With four full cores, the checks take forty minutes, and the reports twenty. So the list is ready at two, or a little later.", "mark": ["bank"], "move": [[W1, "req", 0], [W2, "req", 0], [MB, "msg", 900]], "notes": n(None, ("40 + 20 = 60", M), ("2:00", M))},
             {"say": "Four cores for one hour cost the same as one core for four hours.", "mark": ["machine"], "notes": n(None, ("20 cents", M), None, ("busy", M), ("busy", M))},
         ]},
        {"part": 5, "title": "More machines", "show": ALL,
         "beats": [
             {"say": "Several machines do one job: a cluster. They can share one disk, or nothing.", "mark": ["file"], "notes": n(("one disk, or four", S), None, None, ("node 1, its worker", S), ("nodes 2 to 4", S))},
             {"say": "If the sums of one shop are on two nodes, the nodes must talk.", "mark": ["others"], "move": [[W2, "msg", 0], [W1, "msg", 300]], "notes": n(None, ("the sums meet", S))},
             {"say": "With more nodes, the work gets smaller, and the talk grows. In the simulation, sixty-four nodes are slower than forty-eight.", "mark": ["machine"], "notes": n(None, ("64 slower than 48", D))},
         ]},
        {"part": 6, "title": "A machine stops", "show": ALL,
         "callout": ["warn", "Rule", "Only a full piece counts, and only one time."],
         "beats": [
             {"say": "A node stops in the night. Another one reads its piece again, from the first line.", "mark": ["worker"], "move": [[FM, "req", 0], [W1, "req", 500]], "notes": n(("piece 3 again", S), None, None, None, ("node 3 stopped", D))},
             {"say": "This works only if the data is on other machines. The storage keeps six copies.", "mark": ["file"], "notes": n(("6 copies, 3 zones", M), None, None, None, ("node 3 stopped", D))},
         ]},
        {"part": 7, "title": "One good worker first", "show": ALL,
         "beats": [
             {"say": "Without the check, one worker reads and adds all payments in less than a second.", "mark": ["worker"], "dim": ["others"], "move": [[FM, "req", 0], [W1, "msg", 500]], "notes": n(None, ("under a second", M), None, ("one is enough", M))},
             {"say": "So first make one worker good. Then take more cores, and only then more machines.", "mark": ["machine"], "notes": n(None, ("measure first", M))},
         ]},
    ],
}
