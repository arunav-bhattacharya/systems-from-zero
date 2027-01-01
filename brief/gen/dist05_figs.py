"""The eight figures of the page dist-05. The numbers are from brief/runs/dist-05 (night.log, lock.log, repairs.log, redis.log, rule.log and repair.log)."""
from fig2 import Svg, compare, figure, flow, sequence


def lanes(s, x, y, w, rows, upto=70, ticks=(0, 30, 40, 70), name=74, gap=40):
    """Rows of bars over the seconds of the night. rows: (name, [(from, to, text, hue), ...])"""
    X = lambda t: x + name + (w - name - 6) * t / upto
    for i, (n, bars) in enumerate(rows):
        s.text(x, y + i * gap + 20, n, "cap", "start")
        for a, b, t, hue in bars: s.card(X(a) + 1, y + i * gap, X(b) - X(a) - 2, 30, t, hue, "lbl sm")
    base = y + len(rows) * gap + 2
    s.line(x + name, base, X(upto), base, "axis")
    for t in ticks: s.text(X(t), base + 17, f"{t}", "cap sm mute")


def night(wide):
    L = "Bars over the seconds of the night. Server one works from second 0 to 40. Server two works from second 30 to 70. From 30 to 40, both work. The lock belongs to server one from 0 to 30, and to server two from 30 to 40."
    s = Svg(700 if wide else 340, 156, L)
    lanes(s, 8, 10, 684 if wide else 326, [("lock", [(0, 30, "one", "lilac"), (30, 40, "two", "acc")]), ("server one" if wide else "one", [(0, 40, "4,000 letters", "sky")]), ("server two" if wide else "two", [(30, 70, "4,000 letters", "peach")])], name=74 if wide else 40)
    return s.svg()


NIGHT = figure("For ten seconds, two servers did the same job", "Seconds after two o'clock, in the night of November.", night(True), night(False), "From part 1 of `night.log`. At second 40, server one deleted the lock of server two. Part 3 shows this moment.")

F = [(("SET ... NX PX", "SET ... NX PX 30000"), ("one: OK", "server one gets OK"), "sky"), (("server one dies", "server one dies"), ("second 22", "at second 22"), "peach"), (("limit over", "the limit is over"), ("second 30", "second 30: Redis deletes the lock"), "acc"), (("SET ... NX PX", "SET ... NX PX 30000"), ("two: OK", "server two gets OK"), "mint")]
LF = "Four steps: server one takes the lock with a limit of 30 seconds, it dies at second 22, Redis deletes the lock at second 30, and server two gets it."
LIMIT = figure("With a limit, a dead server does not block the work", "The way of the lock when its holder dies.", flow(LF, F), flow(LF, F, wide=False), "From part 2 of `repairs.log`. With no limit, the two others asked for 150 seconds and gave up.")


def delete(wide):
    return sequence("Sequence with three parties. Server one asks for the value of the lock and gets 6f1e, its own mark. Then the 30 seconds are over, and server two writes 9c22. Server one sends DEL, and the answer is 1: it deleted the lock of server two.",
        [(("Server one", "one"), "sky"), ("Redis", "lilac"), (("Server two", "two"), "sky")],
        [("call", 0, 1, ("GET lock:invoices", "GET")), ("reply", 1, 0, ("6f1e: mine", "6f1e")), ("note", 1, ("the limit is over", "limit over"), "stone"), ("call", 2, 1, ("SET 9c22 NX PX", "SET 9c22")), ("reply", 1, 2, "OK"),
         ("call", 0, 1, ("DEL lock:invoices", "DEL")), ("reply*", 1, 0, ("1: it was 9c22", "1: 9c22")), ("note", 1, ("nobody has the lock", "no lock"), "peach")], wide=wide)


DELETE = figure("Between look and delete, the lock can change its holder", "Two commands of server one, from the top to the bottom.", delete(True), delete(False), "From part 4 of `lock.log`. As one script, the answer is 0, and 9c22 stays.")


def hold(rows):
    return lambda s, x, y: lanes(s, x, y, 318, rows, upto=70, ticks=(0, 30, 40, 70), name=72)


LH = "Two nights with a job of 40 seconds. With no helper, the lock of server one ends at second 30, and server two works from 30 to 70. With the helper, server one has the lock until second 40, and server two has no work."
VH = [("With no helper", hold([("lock", [(0, 30, "one", "lilac"), (30, 60, "two", "peach")]), ("server one", [(0, 40, "works", "sky")]), ("server two", [(30, 70, "works", "peach")])])),
      ("With the helper", hold([("lock", [(0, 40, "one, 30 s again", "acc")]), ("server one", [(0, 40, "works", "sky")]), ("server two", [(0, 40, "waits", "stone")])]))]
HELPER = figure("The helper keeps the lock for the full job", "Seconds after two o'clock. In both nights, each server has a mark of its own.", compare(LH, 150, *VH), compare(LH, 150, *VH, wide=False), "From parts 3 and 4 of `repairs.log`. The helper sent its message at the seconds 10, 20, 30 and 40.")


def number(wide):
    return sequence("Sequence with three parties. Server one saves up to 2,300 with number 33, and stops. Server two takes the lock with 34 and saves up to 2,400. Server one goes on and sends 33. The answer is UPDATE 0.",
        [(("Server one", "one"), "sky"), (("Row of the job", "Row"), "lilac"), (("Server two", "two"), "sky")],
        [("call", 0, 1, ("up to 2,300, number 33", "2,300, 33")), ("reply", 1, 0, ("UPDATE 1", "1 row")), ("note", 0, ("stops for 60 s", "stops"), "stone"), ("call", 2, 1, ("up to 2,400, number 34", "2,400, 34")), ("reply", 1, 2, ("UPDATE 1", "1 row")), ("note", 1, ("highest: 34", "34"), "mint"),
         ("call", 0, 1, ("up to 2,400, number 33", "2,400, 33")), ("reply*", 1, 0, ("UPDATE 0", "0 rows"))], wide=wide)


NUMBER = figure("The row refuses the number 33 after it saw 34", "The stop of server one, from the top to the bottom.", number(True), number(False), "From part 6 of `repairs.log`.")


def lost(wide):
    return sequence("Sequence with four parties. Server one takes the lock from Redis with number 33. Redis dies before the copy gets this. The copy takes over. Server two takes the lock from the copy, and also gets number 33.",
        [(("Server one", "one"), "sky"), ("Redis", "lilac"), (("Copy", "Copy"), "lilac"), (("Server two", "two"), "sky")],
        [("call", 0, 1, ("take the lock", "take")), ("reply", 1, 0, ("OK, number 33", "33")), ("note", 1, ("dies", "dies"), "stone"), ("note", 2, ("takes over, no lock", "no lock"), "stone"), ("call", 3, 2, ("take the lock", "take")), ("reply*", 2, 3, ("OK, number 33", "33"))], wide=wide)


LOST = figure("When Redis dies, two servers can get the same number", "The copy did not get the last change.", lost(True), lost(False), "From part 2 of `redis.log`. The line to the copy was cut in this test. In real life, the moment is short.")


def rule(wide):
    return sequence("Sequence with four parties. Server one saves the invoice of customer 1500, and one row is new. Server two tries the same, and zero rows are new. Server one sends the letter with its key, and writes sent.",
        [(("Server one", "one"), "sky"), (("Table invoices", "Table"), "lilac"), (("Server two", "two"), "sky"), (("Print company", "Print"), "mint")],
        [("call", 0, 1, ("1500, 2026-11", "1500")), ("reply", 1, 0, ("1 row: open", "1 row")), ("call", 2, 1, ("1500, 2026-11", "1500")), ("reply*", 1, 2, ("0 rows", "0 rows")), ("note", 2, ("no letter", "no letter"), "stone"), ("call", 0, 3, ("letter, key 2026-11-1500", "letter with its key")), ("call", 0, 1, ("sent", "sent"))], wide=wide)


RULE = figure("Only the server that saved the invoice sends the letter", "One customer and two servers with no lock, from the top to the bottom.", rule(True), rule(False), "From parts 2 and 3 of `rule.log`.")


def groups(s, x, y, after):
    rows = [("1,360: none paid", "one is cancelled"), ("2,500: one paid", "the other is cancelled"), ("140: both paid", "one is cancelled, money back")]
    for i, (a, b) in enumerate(rows):
        s.card(x + 4, y + 4 + i * 46, 312, 36, b if after else a + ", two invoices", ("acc" if i == 2 else "mint") if after else "peach")


LB = "Two pictures of 4,000 customers with two invoices. Before: 1,360 paid none, 2,500 paid one, 140 paid both. After: one invoice of each pair is cancelled, and the 140 get one payment back."
VB = [("Before", lambda s, x, y: groups(s, x, y, False)), ("After the repair", lambda s, x, y: groups(s, x, y, True))]
REPAIR = figure("One invoice of each pair goes, and a paid one stays", "The 4,000 customers of November, in three groups.", compare(LB, 144, *VB), compare(LB, 144, *VB, wide=False), "From parts 4 and 5 of `repair.log`. How many paid is an example.")
