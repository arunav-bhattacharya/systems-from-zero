"""The stage of lesson dist-05: the map of the page. One step for each part, with the name of the part, and two or three beats for each.
The things are those of the film (videos/films/dist-05): server one in front on the left, server two behind on the right, and in the middle the place where they meet: Redis with the lock in
the parts 2 to 4, and the database in the others. Redis then stands behind on the left. The letters lie in front, on a way of their own from server one, because
the server sends them. Paula stands on the right in the first and the last part."""

OR, TR, OD, TD, OP = "or", "tr", "od", "td", "op"
LOCK = ["one", "two", "redis"]
DATA = ["one", "two", "db"]
n = lambda left=None, mid=None, right=None, fl=None, fr=None, low=None: [[s, v[0], v[1]] for s, v in (("left", left), ("mid", mid), ("right", right), ("fl", fl), ("fr", fr), ("low", low)) if v]
S, M, D = "sand", "mint", "danger"

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor. Server one stands in front on the left, and server two behind on the right. In the middle stands Redis with the lock, or the database with the invoices. In some steps, Redis stands behind on the left, and the letters lie in front, next to server one. Paula stands on the right in two steps.",
    "legend": [["asks for the lock", "req"], ["an answer", "msg"], ["a write or a letter", "write"], ["trouble", "heavy"]],
    "view": {"wide": [-354, -176, 700, 440], "phone": [-170, -160, 340, 372]},
    "slots": {"right": {"wide": [182, -142], "phone": [88, -138]}, "left": {"wide": [-182, 166], "phone": [-98, 122]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "fl": {"wide": [-182, -142], "phone": [-98, -138]}, "fr": {"wide": [182, 208], "phone": [88, 166]}, "low": {"wide": [56, 166], "phone": [80, 128]}},
    "things": {
        "one": {"kind": "Server", "at": [0, -13], "phone": [1, -8], "name": "Server one", "tag": "over"},
        "two": {"kind": "Server", "at": [0, 13], "phone": [-1, 8], "name": "Server two", "tag": "over"},
        "redis": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Redis", "tag": "over"},
        "db": {"kind": "Cylinder", "at": [0, 0], "phone": [0, 0], "name": "Database", "tag": "over"},
        "count": {"kind": "Cylinder", "at": [-13, 0], "phone": [-8, 1], "name": "Redis", "tag": "over"},
        "print": {"kind": "Receipt", "at": [9, -13], "phone": [7, -8], "name": "Letters"},
        "paula": {"kind": "Person", "at": [13, 0], "phone": [7, 0], "name": "Paula",
                  "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "mid", "hair": "#3A2A22", "bun": True, "scale": 1.25}},
    },
    "links": {OR: ["one", "redis", {"heads": "both"}], TR: ["two", "redis", {"heads": "both"}], OD: ["one", "db", {"heads": "both"}], TD: ["two", "db", {"heads": "both"}], OP: ["one", "print", {"heads": "end"}]},
    "steps": [
        {"part": 0, "title": "Two letters, one invoice", "show": DATA + ["paula"],
         "beats": [
             {"say": "Each server has a timer for two o’clock. If one is down, the other one does the job.", "mark": ["one", "two"], "notes": n(("02:00", S), None, ("02:00", S))},
             {"say": "Server one makes all four thousand invoices. Thirty seconds later, server two makes them too.", "mark": ["db"], "move": [[OD, "write", 0], [TD, "heavy", 900]], "notes": n(("second 0", S), ("2 x 4,000", D), ("second 30", D))},
             {"say": "So Paula gets two letters with the same invoice.", "mark": ["paula"], "notes": n(None, ("2 x 4,000", D), None, None, ("2 letters", D))},
         ]},
        {"part": 1, "title": "A lock with a limit", "show": LOCK,
         "beats": [
             {"say": "Server one writes an entry into Redis, only if it is not there. This entry is the lock.", "mark": ["one"], "move": [[OR, "req", 0], [OR, "msg", 900, "back"]], "notes": n(("OK", M), ("lock: one", S))},
             {"say": "Server two asks for it too, and gets a no.", "mark": ["two"], "move": [[TR, "req", 0], [TR, "msg", 900, "back"]], "notes": n(("OK", M), ("lock: one", S), ("nil", S))},
             {"say": "After thirty seconds, Redis deletes the lock. But server one needs forty, so two are at work.", "mark": ["redis"], "move": [[TR, "req", 0], [TR, "msg", 900, "back"]], "notes": n(("still at work", D), ("lock: two", D), ("OK", D))},
         ]},
        {"part": 2, "title": "Only your own lock", "show": LOCK,
         "beats": [
             {"say": "Server one is done, and deletes the lock. But this is the lock of server two.", "mark": ["redis"], "move": [[OR, "heavy", 0]], "notes": n(("DEL", D), ("lock: nobody", D), ("still at work", S))},
             {"say": "So each server writes its own mark into the lock, a random text.", "mark": ["one", "two"], "notes": n(("6f1e", S), ("lock: 9c22", S), ("9c22", S))},
             {"say": "One script looks and deletes. The mark is another one, so the answer is zero.", "mark": ["one"], "move": [[OR, "req", 0], [OR, "msg", 900, "back"]], "notes": n(("6f1e: 0", M), ("lock: 9c22", M), ("9c22", S))},
         ]},
        {"part": 3, "title": "Still at work", "show": LOCK,
         "beats": [
             {"say": "A helper in server one sends a message each ten seconds: thirty seconds again.", "mark": ["one"], "move": [[OR, "req", 0], [OR, "req", 900]], "notes": n(("helper", M), ("30 s again", M), ("nil", S))},
             {"say": "If it gets a zero, the job stops. If no answer comes, it stops twenty seconds after the last yes.", "mark": ["one"], "move": [[OR, "msg", 0, "back"]], "notes": n(("0: stop", D), ("lock: 9c22", S), ("9c22", S))},
         ]},
        {"part": 4, "title": "A stop, and a number", "show": DATA + ["count"],
         "beats": [
             {"say": "Server one stops for sixty seconds, also its helper. So its lock is gone, and server two takes it.", "mark": ["one"], "dim": ["one"], "notes": n(("stops", D), ("number 33", S), ("lock", S), ("limit over", S))},
             {"say": "Each new holder gets a higher number from Redis, and writes it into the row of the job.", "mark": ["two"], "move": [[TD, "write", 0]], "notes": n(("33", S), ("number 34", M), ("34", M), ("33, then 34", S))},
             {"say": "Server one goes on with thirty-three. The database changes no row, and server one stops.", "mark": ["db"], "move": [[OD, "heavy", 0], [OD, "msg", 900, "back"]], "notes": n(("UPDATE 0", M), ("number 34", M), ("34", S), ("33, then 34", S))},
         ]},
        {"part": 5, "title": "Letters, and a lost lock", "show": DATA + ["count", "print"],
         "beats": [
             {"say": "The print company knows no number. So each letter has a key, and a second copy is not printed.", "mark": ["print"], "move": [[OP, "write", 0], [OP, "write", 900]], "notes": n(None, None, None, None, None, ("2026-11-1500", M))},
             {"say": "Redis can die too. Its copy has no lock, and gives the same number to server two.", "mark": ["count"], "notes": n(("33", D), None, ("33", D), ("no lock", D), None)},
         ]},
        {"part": 6, "title": "A rule, and no lock", "show": DATA + ["print"],
         "beats": [
             {"say": "The table has a rule: one invoice for each customer and month. Now both servers start with no lock.", "mark": ["db"], "move": [[OD, "write", 0], [TD, "write", 300]], "notes": n(("1 row", M), ("4,000 rows", M), ("0 rows", S))},
             {"say": "Only the server that saved the invoice sends the letter. Then it writes: sent.", "mark": ["print"], "move": [[OP, "write", 0]], "notes": n(("1 row", M), ("sent", M), ("no letter", S), None, None, ("4,000 letters", M))},
         ]},
        {"part": 7, "title": "Repair November, and choose", "show": DATA + ["paula"],
         "callout": ["insight", "Rule", "Write down what must be true, and let the database check it. A lock only saves work."],
         "beats": [
             {"say": "Tom cancels one invoice of each pair. Who paid both gets one payment back.", "mark": ["db"], "notes": n(None, ("1 cancelled", S), None, None, ("1 is paid", S))},
             {"say": "Then the rule goes into the table. One month later, Paula gets one letter.", "mark": ["paula"], "notes": n(None, ("one_invoice", M), None, None, ("1 letter", M))},
         ]},
    ],
}
