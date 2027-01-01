"""The seven figures of the page found-01. The numbers are from brief/runs/found-01 (live.log, demos.log and boxes.log)."""
from fig2 import Svg, compare, figure, sequence


def ways(rows, total, acc):
    def draw(s, x, y):
        for i, (t, hue) in enumerate(rows): s.card(x + 20, y + 4 + i * 40, 280, 32, t, hue)
        s.line(x + 20, y + 168, x + 300, y + 168, "axis")
        s.card(x + 90, y + 176, 140, 34, total, "acc" if acc else "mint")
    return draw


L = "Two ways to the sum of Adam. The page adds messages: plus 500, plus 20, and the message minus 40 is lost, so it says 520. The report reads the lines: 500, 20, 20 of Rosa which it leaves out, and minus 40, so it says 480."
V = [("The page adds messages", ways([("+500", "sky"), ("+20", "sky"), ("(Rosa has her own sum)", "stone"), ("-40: lost", "peach")], "520", True)),
     ("The report reads lines", ways([("pay-1 adam 500", "lilac"), ("pay-2 adam 20", "lilac"), ("pay-3 rosa 20: not Adam", "stone"), ("pay-4 adam -40", "lilac")], "480", False))]
WAYS = figure("One missing message makes the page 40 dollars too high", "The same four payments, on two ways to a sum.", compare(L, 214, *V), compare(L, 214, *V, wide=False), "From `SalesDayDemo` and `live.log`, part 1.")


def line(wide):
    W = 700 if wide else 340
    s = Svg(W, 214, "The file payments.txt with four lines. Each line has a key, a shop and an amount. The column of the keys is marked: pay-1, pay-2, pay-3, pay-4, each one different. adam comes three times, and 20 comes two times.")
    X = (20, 250, 480) if wide else (8, 120, 232); w = 200 if wide else 100
    for x, t in zip(X, ("key", "shop", "dollars")): s.text(x + w / 2, 20, t, "cap")
    s.rect(X[0], 30, w, 176, "card acc")
    for i, row in enumerate((("pay-1", "adam", "500"), ("pay-2", "adam", "20"), ("pay-3", "rosa", "20"), ("pay-4", "adam", "-40"))):
        y = 34 + i * 43
        s.text(X[0] + w / 2, y + 24, row[0], "lbl on-acc")
        for x, t in zip(X[1:], row[1:]): s.card(x, y, w, 36, t, "lilac")
    return s.svg()


LINE = figure("Only the key belongs to one line", "The file of the day. `adam` comes three times, and 20 comes two times.", line(True), line(False), "From `boxes.log`, box 2.")


def index(wide):
    W = 700 if wide else 340
    s = Svg(W, 236, "The file payments.txt as four lines, with the position at which each one begins: 0, 15, 29 and 43. Beside it the index with the same keys and positions. An arrow goes from pay-4 in the index to the line at position 43.")
    a, aw, b, bw = (40, 210, 400, 260) if wide else (6, 112, 168, 166)
    s.text(a + aw / 2, 20, "index", "lbl"); s.text(b + bw / 2, 20, "payments.txt", "lbl")
    for i, (k, p, t) in enumerate((("pay-1", 0, "adam 500"), ("pay-2", 15, "adam 20"), ("pay-3", 29, "rosa 20"), ("pay-4", 43, "adam -40"))):
        y = 32 + i * 50
        s.card(a, y, aw, 38, f"{k}   {p}", "butter")
        s.card(b, y, bw, 38, f"{k} {t}", "acc" if i == 3 else "lilac")
    s.line(a + aw + 4, 201, b - 4, 201, "ln", True)
    if wide: s.text((a + aw + b) / 2, 192, "jump to 43", "cap")
    return s.svg()


INDEX = figure("The index says where the line begins, so one jump is enough", "The position counts the characters from the top of the file, with the end of each line.", index(True), index(False), "From `boxes.log`, box 3. With a million lines: a scan of about 40 ms, or about 0.001 ms with the index.")


def lost(wide):
    return sequence("Sequence with three parties. The payment program writes the line pay-2 into the file and sends the message plus 20, and the page says 520. Then the page program is off. The payment program writes the line pay-4, minus 40. Its message gets no answer, three times. The page program starts again with 520.",
        [(("File", "File"), "lilac"), (("Payment program", "Payment"), "sky"), (("Page program", "Page"), "butter")],
        [("call", 1, 0, ("line pay-2 adam 20", "pay-2, 20")), ("call", 1, 2, ("message +20", "+20")), ("note", 2, "520", "mint"), ("note", 2, ("off, new version", "off"), "stone"),
         ("call", 1, 0, ("line pay-4 adam -40", "pay-4, -40")), ("call*", 1, 2, ("message -40: no answer", "-40: lost")), ("note", 1, ("gives up after 3 tries", "gives up"), "stone"), ("note", 2, ("starts again with 520", "520 again"), "peach")], wide=wide)


LOST = figure("The line is saved, its message is lost, and the page stays at 520", "The day of Adam, from the top to the bottom.", lost(True), lost(False), "From `live.log`, part 1: two real programs, and the page program was off for some seconds.")


def places(rows):
    def draw(s, x, y):
        for i, (t, sub, hue) in enumerate(rows): s.card(x + 20, y + 4 + i * 56, 280, 46, t, hue, sub=sub)
    return draw


LR = "Two cases. Delete a copy: the index, the sum and the report are all built again from the file. Delete the record: the sum still says 480, the index still says position 43, but the four payments are gone."
VR = [("Delete all copies", places([("file: 4 lines", "the record", "acc"), ("index", "built again", "mint"), ("sum 480, and the report", "calculated again", "mint")])),
      ("Delete the record", places([("file: gone", "nobody can calculate it", "peach"), ("index: pay-4 at 43", "but what stood there?", "stone"), ("sum 480", "but which payments?", "stone")]))]
RECORD = figure("The record can make each copy, and no copy can make the record", "What is left, and what you can get back.", compare(LR, 172, *VR), compare(LR, 172, *VR, wide=False), "From `boxes.log`, box 5.")

LM = "Two rebuilds, and pay-5 with 70 dollars comes in the middle. When the page counts messages and lines, the sum goes 520, plus 70 by the message, minus 40, plus 70 by the line: 620. When it counts only lines, it goes 520, 480, 550."
VM = [("Messages and lines", places([("lines 1 and 2: 520", "the rebuild begins", "lilac"), ("message +70: 590", "pay-5 comes", "peach"), ("lines 3, 4 and 5: 620", "-40, and +70 again", "peach")])),
      ("Only lines", places([("lines 1 and 2: 520", "the rebuild begins", "lilac"), ("message: a new line", "no amount is added", "stone"), ("lines 3, 4 and 5: 550", "up to line 5", "acc")]))]
MIDDLE = figure("Count only lines, and a payment in the middle counts one time", "The sum of Adam during the rebuild. Right is 550.", compare(LM, 172, *VM), compare(LM, 172, *VM, wide=False), "From `RebuildDemo`, part 3.")

LO = "Two orders of the writes, and the program stops in the middle. First the page: the page says 550, the record has no line, and the payment is lost. First the record: the record has the line, the page says 480, and one minute later it says 550."
VO = [("First the page", places([("page: 550", "+70", "peach"), ("the program stops", "the line is not written", "stone"), ("record: no pay-5", "no repair", "peach")])),
      ("First the record", places([("record: pay-5 adam 70", "the line is written", "acc"), ("the program stops", "the page still says 480", "stone"), ("page: 550", "at its next look", "mint")]))]
ORDER = figure("After a stop, a late page can get the line. A missing line never comes back", "Payment `pay-5` with 70 dollars, in two orders.", compare(LO, 172, *VO), compare(LO, 172, *VO, wide=False), "From `boxes.log`, box 7. `live.log` has the same test with two real programs. Its part 5 began with `pay-1` only, so it says 570 and 500.")
