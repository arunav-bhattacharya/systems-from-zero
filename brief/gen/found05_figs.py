"""The figures of the page found-05. Measured times are from brief/runs/found-05/night.log, all others are calculated in the text."""
from fig2 import Svg, bars, compare, figure, flow


def parts(wide):
    W = 700 if wide else 340
    s = Svg(W, 176 if wide else 190, "Two rows, one for each part of the job, on a machine with four cores. Part 1, the checks: one worker works, and three cores are empty. Part 2, the reports: four workers work.")
    left, w, g = (190, 116, 10) if wide else (10, 74, 8)
    for r, (name, sub, n) in enumerate((("Part 1: checks", "one worker in the code", 1), ("Part 2: reports", "as many as cores", 4))):
        y = 12 + r * (82 if wide else 90)
        if wide: s.text(10, y + 26, name, "lbl", "start"); s.text(10, y + 46, sub, "cap sm mute", "start")
        else: s.text(10, y + 12, name + ": " + sub, "cap sm", "start")
        for i in range(4):
            on = i < n; s.card(left + i * (w + g), y + (4 if wide else 24), w, 52, ("worker" if wide else "works") if on else "empty", "acc" if on and r == 0 else "mint" if on else "", "lbl" if wide else "cap sm")
    return s.svg()


GPARTS = figure("In part 1, three of four cores have no worker", "The same machine with four cores, in the two parts of the job.", parts(True), parts(False), "The job of the film. In the small night, the three cores are nearly free in part 1.")

LF = "Bars: minutes of the job. 1 core 240, 4 cores 180, 16 cores 165, 1,000 cores 160. The floor is 160 minutes, and the bank closes after 120 minutes."
RF = [("1 core", 240, "240", "stone"), ("4 cores", 180, "180", "stone"), ("16 cores", 165, "165", "stone"), ("1,000 cores", 160.08, "160", "acc")]
GFLOOR = figure("With one worker for the checks, no machine gets under 160 minutes", "Minutes of the full job. The line is the moment when the bank closes, two hours after the start.",
                bars(RF, 240, LF, 3, ref=(120, "the bank closes: 120")), bars(RF, 240, LF, 3, wide=False, ref=(120, "the bank closes: 120")), "Calculated: 160 + 80 / cores.")


def cut(wide):
    W = 700 if wide else 340
    s = Svg(W, 150 if wide else 262, "A small file with four lines, cut in the middle of line 2. Worker 1 reads line 1 and line 2 to its end. Worker 2 begins at line 3.")
    lines = [("pay-1,rosa,500", 1), ("pay-2,adam,20", 1), ("pay-3,rosa,40", 2), ("pay-4,eli,7", 2)]
    if wide:
        for i, (t, who) in enumerate(lines): s.card(10 + i * 171, 44, 164, 40, t, "acc" if i == 1 else "sky" if who == 1 else "mint", "code")
        x = 181 + 164 * .78; s.line(x, 24, x, 42, "ln"); s.line(x, 86, x, 104, "ln"); s.text(x, 18, "the cut", "cap")
        s.text(10 + 164 + 3, 128, "worker 1: lines 1 and 2, to the end", "cap"); s.text(352 + 164 + 3, 128, "worker 2: begins at line 3", "cap")
    else:
        for i, (t, who) in enumerate(lines): s.card(36, 30 + i * 46 + (30 if i > 1 else 0), 200, 38, t, "acc" if i == 1 else "sky" if who == 1 else "mint", "code")
        s.text(36, 18, "worker 1: lines 1, 2", "cap", "start"); s.line(240, 95, 258, 95, "ln"); s.text(262, 99, "the cut", "cap sm", "start"); s.text(36, 140, "worker 2: begins here", "cap", "start")
    return s.svg()


GCUT = figure("The line on the cut belongs to the worker where it begins", "The small file of the film, with 55 characters and a cut in the middle.", cut(True), cut(False), "From `PayoutNightDemo` with `cut 2`. The cut is between the 2 and the 0 of Adam.")


def night(m):
    L = f"Bars: the small night with four workers. Seconds before the cut {m[0]}, after the cut {m[1]}, and with one worker for all {m[2]}."
    R = [("one worker for all", m[2], f"{m[2]} s", "stone"), ("one worker checks", m[0], f"{m[0]} s", "stone"), ("the file is cut", m[1], f"{m[1]} s", "acc")]
    return figure("The cut makes the small night two times as fast", "Seconds of the small night. The two last bars have four workers for the reports.", bars(R, m[2], L, 2), bars(R, m[2], L, 2, wide=False), "Measured: the middle of seven runs of `PayoutNightDemo`, on a cloud computer with four processors.")


def nodes(shared):
    def draw(s, x, y):
        for i, cx in enumerate((x + 56, x + 160, x + 264)):
            s.card(cx - 48, y + 8, 96, 46, f"node {i + 1}", "mint", sub="no disk" if shared else "own disk")
            s.line(cx, y + 58, x + 160 + (i - 1) * 50, y + 95, "ln", True)
        s.card(x + 60, y + 100, 200, 46, "one disk" if shared else "network", "acc" if shared else "stone", sub="all read here" if shared else "only messages")
    return draw


LS = "Two clusters of three nodes. With a shared disk, all nodes read and write one disk. With shared nothing, each node has its own disk, and the nodes only send messages."
VS = [("Shared disk", nodes(True)), ("Shared nothing", nodes(False))]
GSHARE = figure("They wait at the thing that they share", "The same three nodes in two designs. An arrow is a read, a write or a message.", compare(LS, 150, *VS), compare(LS, 150, *VS, wide=False), "Shared disk as Oracle describes RAC. Shared nothing as `ScalingDemo` works.")

LT = "The way of a lost node: node 3 stops, its piece is still on the storage with six copies, a new node starts, and it reads piece 3 again from its first line."
ST = [("node 3 stops", "sums are gone", "sky"), ("storage", "six copies", "lilac"), ("a new node", "starts empty", "mint"), ("piece 3", "read again", "acc")]
GSTORE = figure("The machine is gone, and the data is not", "Storage apart from compute: what happens after node 3 stops.", flow(LT, ST), flow(LT, ST, wide=False), "Six copies in three zones, as in the Aurora paper.")
