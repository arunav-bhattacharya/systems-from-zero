"""The eight figures of the page txn-02. The numbers are from brief/runs/txn-02 (film.log, load.log and repair.log)."""
import pathlib, re
from fig2 import bars, compare, figure, flow, sequence

LOAD = (pathlib.Path(__file__).resolve().parents[2] / "brief/runs/txn-02/load.log").read_text()
SEC = {w: float(re.search(rf"^{w} +taken.* ([\d.]+) s$", LOAD, re.M)[1]) for w in ("database calculates", "lock at the read", "version", "Repeatable Read")}
JOB = {w: float(re.search(rf"^{w} +([\d.]+) s ", LOAD, re.M)[1]) for w in ("plain SELECT", "FOR UPDATE", "FOR UPDATE SKIP LOCKED")}
assert list(SEC.values()) == [0.6, 4.6, 4.4, 4.5] and list(JOB.values()) == [6.1, 6.1, 2.0]


def eight(wide):
    return sequence("Sequence with three parties. The page of Oskar reads 10, and the page of Mila reads 10. Oskar saves 7. Then Mila saves 8, and the row says 8.",
        [(("Page of Oskar", "Oskar"), "sky"), (("Row of the rose", "Rose"), "lilac"), (("Page of Mila", "Mila"), "sky")],
        [("call", 0, 1, ("how many?", "n?")), ("reply", 1, 0, "10"), ("call", 2, 1, ("how many?", "n?")), ("reply", 1, 2, "10"), ("call", 0, 1, ("10 - 3: save 7", "save 7")), ("note", 1, ("n = 7", "n = 7"), "stone"),
         ("call", 2, 1, ("10 - 2: save 8", "save 8")), ("note", 1, ("n = 8, and 5 is right", "n = 8"), "acc")], wide=wide)


EIGHT = figure("The last save goes over the one before it", "Two sales of the same plant, from the top to the bottom.", eight(True), eight(False), "From part 1 of `film.log`. Each of the four commands worked, and no error came.")

LL = "Four steps of the second console: it reads 10, calculates 8, waits for the lock, and writes 8. The lock comes after the calculation."
LW = [("read", "10", "sky"), ("calculate", "10 - 2 = 8", "sky"), ("wait", "for the lock", "acc"), ("write", "8", "peach")]
LP = [("read", "10", "sky"), ("calculate", "10 - 2 = 8", "sky"), ("wait", "for the lock of the first console", "acc"), ("write", "8, and not 5", "peach")]
LATE = figure("The lock comes after the calculation", "The way of the second console.", flow(LL, LW), flow(LL, LP, wide=False), "From part 2 of `film.log`. The first console wrote 7 before this wait, and commits during it.")


def stack(cards, accent=None):
    def draw(s, x, y):
        for i, (t, hue) in enumerate(cards):
            s.card(x + 30, y + i * 50, 260, 34, t, "acc" if i == accent else hue)
            if i: s.line(x + 160, y + i * 50 - 15, x + 160, y + i * 50 - 5, "ln", True)
    return draw


LA = "Two versions of the second sale after the same wait. With a number from the program, it writes 8, and 3 roses are lost. With n minus 2, the database takes the new 7 and writes 5."
VA = [("SET n = 8", stack([("the page calculated 8", "sky"), ("waits for the lock", "stone"), ("the row has 7 now", "lilac"), ("writes 8: 3 are lost", "peach")])),
      ("SET n = n - 2", stack([("the page sends: minus 2", "sky"), ("waits for the lock", "stone"), ("the row has 7 now", "lilac"), ("7 - 2 = 5", "mint")], 3))]
AFTER = figure("After the same wait, the database calculates with the newest number", "The second sale, two times. From the top to the bottom is the order in time.", compare(LA, 190, *VA), compare(LA, 190, *VA, wide=False), "From parts 2 and 3 of `film.log`, at Read Committed.")


def version(wide):
    return sequence("Sequence with three parties. Both pages read 10 with version 1. Oskar saves 7 if the version is 1, and one row is changed. Mila saves 8 if the version is 1, and zero rows are changed. She reads 7 with version 2, and saves 5.",
        [(("Page of Oskar", "Oskar"), "sky"), (("Row of the rose", "Rose"), "lilac"), (("Page of Mila", "Mila"), "sky")],
        [("note", 1, ("10, version 1: both read it", "10, v1"), "stone"), ("call", 0, 1, ("7, if version 1", "7, if v1")), ("reply", 1, 0, ("UPDATE 1", "1 row")), ("note", 1, ("7, version 2", "7, v2"), "stone"), ("call", 2, 1, ("8, if version 1", "8, if v1")), ("reply*", 1, 2, ("UPDATE 0", "0 rows")),
         ("call", 2, 1, ("read again", "again")), ("reply", 1, 2, ("7, version 2", "7, v2")), ("call", 2, 1, ("5, if version 2", "5, if v2")), ("note", 1, ("5, version 3", "5, v3"), "mint")], wide=wide)


VERSION = figure("Zero rows say: somebody was here before you", "The same two sales with a version, from the top to the bottom.", version(True), version(False), "From part 10 of `film.log`. In the small drawing, v1 is version 1.")

B = [("n = n - 1", SEC["database calculates"], "0.6 s", "mint"), ("FOR UPDATE", SEC["lock at the read"], "4.6 s", "stone"), ("version", SEC["version"], "4.4 s", "stone"), ("Repeatable Read", SEC["Repeatable Read"], "4.5 s", "stone")]
LB = "Bar chart of the seconds for 1,000 sales of one plant with 20 programs: 0.6 when the database calculates, 4.6 with FOR UPDATE, 4.4 with a version, 4.5 at Repeatable Read."
BARS = figure("All four ways lose nothing, and one is much quicker", "Seconds for 1,000 sales of one plant, with 20 programs.", bars(B, 5, LB, 0), bars(B, 5, LB, 0, wide=False), "From part 1 of `load.log`, the first of three tests. With no cure: 0.7 s, and 944 sales are lost.")

J = [("plain SELECT", 6.1, "6.1 s", "peach"), ("FOR UPDATE", 6.1, "6.1 s", "stone"), ("SKIP LOCKED", 2.0, "2.0 s", "mint")]
LJ = "Bar chart of the seconds that three workers need for six jobs of one second: 6.1 with a plain SELECT, 6.1 with FOR UPDATE, 2.0 with SKIP LOCKED."
JOBS = figure("With SKIP LOCKED, three workers share the work", "Seconds for six jobs of one second, with three workers.", bars(J, 7, LJ, 2), bars(J, 7, LJ, 2, wide=False), "From part 4 of `load.log`. With the plain SELECT, each bill went out three times.")


def circle(wide):
    return sequence("Sequence with three parties. Oskar locks row 7, and Mila locks row 8. Oskar wants row 8 and waits. Mila wants row 7 and waits. After one second, PostgreSQL ends the transaction of Oskar, and the one of Mila goes on.",
        [(("Oskar", "Oskar"), "sky"), (("Rows 7 and 8", "Rows"), "lilac"), (("Mila", "Mila"), "sky")],
        [("call", 0, 1, ("row 7: n - 4", "7: - 4")), ("call", 2, 1, ("row 8: n - 3", "8: - 3")), ("call", 0, 1, ("row 8: waits", "8: waits")), ("call", 2, 1, ("row 7: waits", "7: waits")), ("note", 1, ("a circle, 1 second", "circle, 1 s"), "peach"),
         ("reply*", 1, 0, ("deadlock detected", "40P01")), ("reply", 1, 2, ("UPDATE 1", "goes on"))], wide=wide)


CIRCLE = figure("Each one holds what the other one needs", "Two moves in opposite directions, from the top to the bottom.", circle(True), circle(False), "From part 13 of `film.log`: the error came after 1,003 ms.")

LR = "Two ways to repair the rose while one rose is sold. Before, the number is 8 and 5 is right. Then a sale takes 1. The full number writes 5, and 4 is right. The difference, minus 3, gives 4, and 4 is right."
VR = [("Write the full number", stack([("n = 8, and 5 is right", "lilac"), ("a sale: minus 1", "sky"), ("the repair writes 5", "stone"), ("5, but 4 is right", "peach")])),
      ("Add the difference", stack([("n = 8, and 5 is right", "lilac"), ("a sale: minus 1", "sky"), ("the repair: minus 3", "stone"), ("4, and 4 is right", "mint")], 3))]
REPAIR = figure("Repair with a difference, and a sale in the middle counts", "Two repairs of the rose, and each time a sale comes in between.", compare(LR, 190, *VR), compare(LR, 190, *VR, wide=False), "From parts 4 and 5 of `repair.log`.")
