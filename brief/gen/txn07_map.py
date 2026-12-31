"""The map of lesson txn-07: all parts of the payment in one picture, with the three fields of step 25 of the film: promise, decide, finish.

Claim: the promises and the decision stay on a disk. Kind: a map with three fields. The columns are the places (wallets, the coordinator, payouts), and the
fields are the moments, from the top to the bottom. It shows one thing that the film leaves out: what stays on each disk."""
from fig2 import figure
from signmap import Map

SAY = ("A map with three columns, wallets, the coordinator and payouts, and three fields from the top to the bottom. Promise: each database locks its row, writes the change into its log, and answers yes. "
       "Decide: the coordinator writes txf-1 COMMIT into its own log. Finish: each database commits, wallets shows 70.00 and payouts shows 30.00, and the locks are open.")
SIGNS = "database coordinator wal log lock"


def wide():
    m = Map(700, 354, SAY, SIGNS); X = (200, 395, 590)
    for y, n, w in ((76, 1, "Promise"), (178, 2, "Decide"), (270, 3, "Finish")):
        m.rect(4, y, 692, {1: 92, 2: 82, 3: 76}[n], "card " + ("lilac" if n == 1 else "sky" if n == 2 else "mint")); m.text(18, y + 27, f"{n}  {w}", "lbl", "start")
    for x, s, t, u in ((X[0], "database", "wallets", None), (X[1], "coordinator", "Coordinator", None), (X[2], "database", "payouts", None)):
        m.tile(s, x, 24, 38, t)
    for i, (x, d) in enumerate(((X[0], "−30.00"), (X[2], "+30.00"))):
        m.tile("wal", x - 32, 104, 32); m.tile("lock", x + 32, 104, 32); m.text(x - 34, 138, d, "lbl sm"); m.text(x + 32, 138, "locked", "lbl sm"); m.text(x, 158, "answers yes", "cap sm")
    m.way("M340 100H262", (253, 100), 180); m.way("M450 100H521", (530, 100), 0); m.text(X[1], 105, "prepare", "lbl sm")
    m.way("M262 140H340", (349, 140), 0, "ln-r"); m.way("M528 140H450", (441, 140), 180, "ln-r"); m.text(X[1], 145, "yes, yes", "lbl sm")
    m.tile("log", X[1] - 82, 219, 34); m.card(X[1] - 56, 202, 150, 34, "txf-1 COMMIT", "acc")
    m.text(X[0], 215, "waits, with", "cap sm mute"); m.text(X[0], 231, "its lock", "cap sm mute"); m.text(X[2] + 10, 215, "waits, with", "cap sm mute"); m.text(X[2] + 10, 231, "its lock", "cap sm mute")
    m.way("M340 308H262", (253, 308), 180); m.way("M450 308H528", (537, 308), 0); m.text(X[1], 313, "commit", "lbl sm")
    for x, a in ((X[0], "70.00"), (X[2], "30.00")): m.text(x, 306, a, "lbl"); m.text(x, 326, "row free", "cap sm")
    return m.svg()


def phone():
    m = Map(340, 420, SAY, SIGNS); X = (62, 170, 278)
    for y, h, n, w in ((70, 132, 1, "Promise"), (210, 90, 2, "Decide"), (308, 106, 3, "Finish")):
        m.rect(3, y, 334, h, "card " + ("lilac" if n == 1 else "sky" if n == 2 else "mint")); m.text(170, y + 20, f"{n}  {w}", "lbl")
    for x, s, t in ((X[0], "database", "wallets"), (X[1], "coordinator", "Coordinator"), (X[2], "database", "payouts")): m.tile(s, x, 20, 32, t, sm=True)
    for x, d in ((X[0], "−30.00"), (X[2], "+30.00")):
        m.tile("wal", x - 22, 124, 28); m.tile("lock", x + 22, 124, 28); m.text(x - 26, 156, d, "cap sm"); m.text(x + 28, 156, "locked", "cap sm"); m.text(x, 184, "answers yes", "cap sm")
    m.way("M146 112H124", (115, 112), 180); m.way("M194 112H216", (225, 112), 0); m.text(170, 134, "prepare", "cap sm")
    m.way("M124 180H146", (155, 180), 0, "ln-r"); m.way("M216 180H194", (185, 180), 180, "ln-r")
    m.tile("log", 84, 268, 30); m.card(108, 251, 150, 34, "txf-1 COMMIT", "acc")
    m.way("M146 352H124", (115, 352), 180); m.way("M194 352H216", (225, 352), 0); m.text(170, 374, "commit", "cap sm")
    for x, a in ((X[0], "70.00"), (X[2], "30.00")): m.text(x, 358, a, "lbl"); m.text(x, 380, "row free", "cap sm")
    return m.svg()


MAP = figure(
    "The promises and the decision each stay on a disk",
    "All parts of the payment `txf-1`: three places from left to right, three moments from the top to the bottom.",
    wide(), phone(),
    "After a crash of any program, its log says what comes next. The amounts are those of the lab.")
