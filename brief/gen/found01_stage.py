"""The stage of lesson found-01: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/found-01): the file of payments, the record, in the middle; the payment program in front on the left;
the page "Sales today" (a kept sum) in front on the right, and Adam behind it. Behind on the left stands the index, or the report. In the last parts, the payment that gets lost is pay-5."""

CR, RP, RI, RR, PA, TP = "cr", "rp", "ri", "rr", "pa", "tp"
S, M, D = "sand", "mint", "danger"
n = lambda left=None, mid=None, right=None, fl=None, fr=None: [[s, v[0], v[1]] for s, v in (("left", left), ("mid", mid), ("right", right), ("fl", fl), ("fr", fr)) if v]
page = lambda t, mark="": {"page": {"title": "Sales", "rows": [{"label": t, "mark": mark}]}}
ALL = ["till", "record", "page", "adam"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor. In the middle lies the open file of payments, the record. In front on the left stands the payment program. In front on the right stands a board with the kept sum of the page, and Adam stands behind it on the right. Behind on the left stands the index or the report.",
    "legend": [["a line", "write"], ["a read of lines", "msg"], ["a question", "req"], ["a lost message", "heavy"]],
    "view": {"wide": [-354, -176, 700, 420], "phone": [-170, -160, 340, 360]},
    "slots": {"right": {"wide": [182, -142], "phone": [88, -138]}, "left": {"wide": [-182, 196], "phone": [-98, 152]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "fl": {"wide": [-182, -142], "phone": [-98, -138]}, "fr": {"wide": [182, 196], "phone": [88, 152]}},
    "things": {
        "till": {"kind": "App", "at": [0, -13], "phone": [1, -9], "name": "Payments"},
        "record": {"kind": "Ledger", "at": [0, 0], "phone": [0, 0], "name": "File", "tag": "over", "opts": {"rows": 4, "fresh": False}},
        "page": {"kind": "Form", "at": [13, 0], "phone": [8, 0], "name": "Sales today", "opts": {"title": "Sales", "rows": [{"label": "520"}]}},
        "adam": {"kind": "Person", "at": [0, 13], "phone": [-1, 9], "name": "Adam",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "tan", "hair": "#3A3A3A", "scale": 1.25}},
        "index": {"kind": "Table", "at": [-13, 0], "phone": [-8, 0], "name": "Index", "opts": {"rows": 2, "cols": 2, "hl": 1}},
        "report": {"kind": "Receipt", "at": [-13, 0], "phone": [-8, 0], "name": "Report", "opts": {"total": "480"}},
    },
    "links": {CR: ["till", "record", {"heads": "end"}], RP: ["record", "page", {"heads": "end"}], RI: ["record", "index", {"heads": "both"}], RR: ["record", "report", {"heads": "end"}], PA: ["page", "adam", {"heads": "both"}], TP: ["till", "page", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "Two sums for one day", "show": ALL + ["report"], "links": {PA: "hide", RP: "hide"}, "set": page("520"),
         "beats": [
             {"say": "Adam looks at the page Sales today: five hundred and twenty dollars.", "mark": ["page", "adam"], "notes": n(None, None, None, None, ("$520", S))},
             {"say": "The report of the same day says four hundred and eighty.", "mark": ["report"], "move": [[RR, "msg", 0]], "notes": n(None, None, None, ("$480", S), ("$520", D))},
             {"say": "Both programs had the same payments. So one of the two sums misses a payment.", "mark": ["record"], "notes": n(None, ("4 payments", S), None, ("$480", S), ("$520", D))},
         ]},
        {"part": 1, "title": "One line for each payment", "show": ["till", "record", "adam"],
         "beats": [
             {"say": "For each payment, the payment program writes one line at the end of the file.", "mark": ["till"], "move": [[CR, "write", 0]], "set": {"record": {"rows": 4, "fresh": True}}, "notes": n(("pay-4 adam -40", S))},
             {"say": "Each line has a key. Only one line belongs to pay four.", "mark": ["record"], "notes": n(None, ("key: pay-4", M))},
             {"say": "The program stops and starts again, and the lines are still there. They are durable.", "mark": ["record"], "dim": ["till"], "notes": n(("stopped", S), ("4 lines", M))},
         ]},
        {"part": 2, "title": "Find one line in a million", "show": ["till", "record", "index", "adam"],
         "beats": [
             {"say": "With no index, the program reads a million lines from the top. This takes about forty milliseconds.", "mark": ["record"], "notes": n(None, ("scan: 40 ms", D))},
             {"say": "The index knows where each line begins. So one jump is enough.", "mark": ["index"], "move": [[RI, "req", 0, "back"]], "notes": n(None, ("0.001 ms", M), None, ("position 43", M))},
             {"say": "But each new payment now needs two writes, and the program can stop between them.", "mark": ["till", "index"], "move": [[CR, "write", 0]], "notes": n(("pay-5", S), ("has pay-5", S), None, ("no pay-5", D))},
         ]},
        {"part": 3, "title": "The kept sum, and a lost message", "show": ALL, "links": {PA: "hide", RP: "hide"},
         "beats": [
             {"say": "The page keeps the sum, so nobody must read all lines again. This is a cache.", "mark": ["page"], "set": page("520"), "notes": n(None, None, None, None, ("kept: 520", S))},
             {"say": "The drill comes back. The line is saved, but its message does not reach the page.", "mark": ["till"], "set": page("520"), "move": [[CR, "write", 0], [TP, "heavy", 900]], "notes": n(("-40", S), ("line saved", M), None, None, ("message lost", D))},
             {"say": "So the page still says five hundred and twenty, and no error comes.", "mark": ["page"], "set": page("520", "bad"), "notes": n(None, ("480", S), None, None, ("520", D))},
         ]},
        {"part": 4, "title": "Can I get it back?", "show": ["till", "record", "page", "index"], "links": {TP: "hide"},
         "callout": ["insight", "Rule", "If you can build it again, it is a copy. If you cannot, it is the record."],
         "beats": [
             {"say": "Delete the index, and build it again from the file. So it is a copy.", "mark": ["index"], "set": page("520"), "move": [[RI, "msg", 0]], "notes": n(None, None, None, ("a copy", M))},
             {"say": "Delete the sum, and add the lines again. So this is a copy too.", "mark": ["page"], "set": page("480", "ok"), "move": [[RP, "msg", 0]], "notes": n(None, None, None, ("a copy", M), ("a copy", M))},
             {"say": "Delete the file, and nobody can write its lines again. This is the record.", "mark": ["record"], "set": page("480"), "notes": n(None, ("the record", M), None, ("a copy", S), ("a copy", S))},
         ]},
        {"part": 5, "title": "Build the page again", "show": ALL, "links": {PA: "hide"},
         "beats": [
             {"say": "In a test, a person types the right sum. The next message gets lost, and the page is wrong again.", "mark": ["page"], "set": page("480", "bad"), "move": [[TP, "heavy", 0]], "notes": n(None, ("550", S), None, None, ("typed: 480", D))},
             {"say": "So throw the sum away, and read the record again from the first line.", "mark": ["record", "page"], "set": page("550", "ok"), "move": [[RP, "msg", 0]], "notes": n(None, ("lines 1 to 5", M), None, None, ("550", M))},
             {"say": "From now on, the page counts only lines, and it looks by itself each minute.", "mark": ["page"], "set": page("550"), "move": [[RP, "msg", 0]], "notes": n(None, None, None, None, ("up to line 5", M))},
         ]},
        {"part": 6, "title": "First the record", "show": ALL + ["index"], "links": {PA: "hide", TP: "hide"},
         "beats": [
             {"say": "The payment program writes the record first. If it stops then, the page is only late.", "mark": ["till", "record"], "set": page("480"), "move": [[CR, "write", 0]], "notes": n(("first: the line", M), None, None, None, ("late", S))},
             {"say": "Each night, a check compares the page with the record, and calls Nina if they do not agree.", "mark": ["record", "page"], "set": page("480"), "notes": n(None, ("480", M), None, None, ("480", M))},
             {"say": "Adam sees the same sum on the page and in the report. Which place in your app is the record?", "mark": ["adam"], "set": page("480"), "notes": n(None, None, None, None, ("$480", M))},
         ]},
    ],
}
