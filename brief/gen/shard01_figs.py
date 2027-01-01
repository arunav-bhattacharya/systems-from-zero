"""The eight figures of the page shard-01. The numbers are from brief/runs/shard-01 (load.log, cards.log, ask.log, move.log and one.log)."""
from fig2 import bars, compare, figure, flow, sequence

A = [("server 1", 0, "0", "stone"), ("server 2", 0, "0", "stone"), ("server 3", 0, "0", "stone"), ("server 4", 100, "100", "peach")]
LA = "Bar chart of 100 new payments: server 1, server 2 and server 3 get 0, and server 4 gets 100."
ALL = figure("Of 100 new payments, 100 go to one server", "The split by date, with payments of 5 October.", bars(A, 100, LA, 3, ref=(25, "equal: 25")), bars(A, 100, LA, 3, wide=False, ref=(25, "equal: 25")),
             "From part 3 of `load.log`: 15,000 payments come in each second, and server 4 saves 6,400 to 6,800 in three runs.")


def copies(s, x, y):
    for i, t in enumerate(["server 1", "copy"]):
        cx = x + 10 + i * 160
        s.card(cx, y, 140, 34, t, "acc" if i == 1 else "lilac"); s.card(cx, y + 44, 140, 36, "20 TB", "peach"); s.card(cx, y + 90, 140, 36, "20,000 / s", "peach")


def cut(s, x, y):
    for i in range(4):
        cx = x + 2 + i * 80
        s.card(cx, y, 74, 34, str(i + 1), "lilac"); s.card(cx, y + 44, 74, 36, "5 TB", "mint"); s.card(cx, y + 90, 74, 36, "5,000", "mint")


LC = "Two versions. A server and its copy: each one has 20 terabytes and takes 20,000 payments in a second. The payments cut over four servers: each one has 5 terabytes and takes 5,000 payments in a second."
VC = [("A copy", copies), ("Cut over four servers", cut)]
CUT = figure("A copy has all rows, and a shard has one part", "The space, and the new payments in each second.", compare(LC, 130, *VC), compare(LC, 130, *VC, wide=False), "Calculated: 20 TB : 4 and 20,000 : 4. It is true only if each server gets the same.")

Y = [("days of a full year", 14998, "14,998", "mint"), ("only today", 6465, "6,465", "peach")]
LY = "Bar chart of the saved payments in one second, with the same four servers. With days of a full year 14,998, and with payments of today 6,465."
TEST = figure("The test with a full year hides the fault", "Saved payments in one second, on the same four servers, split by date.", bars(Y, 15000, LY, 1), bars(Y, 15000, LY, 1, wide=False), "From part 2 of `load.log`. In both tests, 15,000 payments come in each second. Only the dates are different.")


def twice(wide):
    return sequence("Sequence with three parties. Two payments with the same invoice 1007 come to the program. The hash sends payment 6013 to server 4, and it says saved. The hash sends payment 6014 to server 1, and it says saved too.",
        [(("Server 1", "Server 1"), "lilac"), (("Program", "Program"), "sky"), (("Server 4", "Server 4"), "lilac")],
        [("note", 1, ("invoice 1007, two taps", "two taps"), "stone"), ("call", 1, 2, ("payment 6013", "6013")), ("note", 2, ("no such invoice", "not here"), "stone"), ("reply", 2, 1, ("saved", "saved")),
         ("call", 1, 0, ("payment 6014", "6014")), ("note", 0, ("no such invoice", "not here"), "stone"), ("reply*", 0, 1, ("saved", "saved"))], wide=wide)


TWICE = figure("Two servers save the same invoice", "A split by the hash of the payment number, from the top to the bottom.", twice(True), twice(False), "From part 5 of `cards.log`. With a split by shop, both payments come to server 1, and it refuses the later one.")

T = [("date", 4, "4 of 10", "peach"), ("hash of the payment", 3, "3 of 10", "stone"), ("shop", 9, "9 of 10", "mint")]
LT = "Bar chart of the questions that need only one server: 4 of 10 by date, 3 of 10 by the hash of the payment number, and 9 of 10 by shop."
TEN = figure("By shop, nine of ten questions need one server", "How many of the ten questions of the app go to one server only.", bars(T, 10, LT, 2), bars(T, 10, LT, 2, wide=False), "Counted in `ask.log`. All three ways gave the same answers.")

O = [("by the hash of the shop: most", 30.5, "30.5", "peach"), ("by the hash of the shop: least", 19.8, "19.8", "stone"), ("with the list: most", 25.2, "25.2", "mint"), ("with the list: least", 24.8, "24.8", "mint")]
OP = [("hash of the shop: most", 30.5, "30.5", "peach"), ("hash of the shop: least", 19.8, "19.8", "stone"), ("list: most", 25.2, "25.2", "mint"), ("list: least", 24.8, "24.8", "mint")]
LO = "Bar chart of 100 new payments. By the hash of the shop, one server gets 30.5 and another one 19.8. With the list, the servers get 24.8 to 25.2."
LIST = figure("The list makes the work equal", "Of 100 new payments: the server with the most, and the one with the least.", bars(O, 31, LO, 0), bars(OP, 31, LO, 0, wide=False), "From part 3 of `load.log`. The largest shop makes 13.4 of 100 payments.")

M = [("1 look at both places", "save at the new one", "acc"), (("2 move", "2 move the old ones"), "shop after shop", "peach"), (("3 compare", "3 compare"), "count, and sums", "stone"), (("4 delete", "4 delete the old tables"), "only when all is equal", "stone")]
MW = [("1 look at both", "save at new place", "acc"), ("2 old payments", "move by shop", "peach"), ("3 compare", "count and sums", "stone"), ("4 delete", "only if equal", "stone")]
LM = "Four steps of the move: the program looks for the invoice of a new payment at both places, and saves it at the new one, old payments move shop after shop, then count and sums are compared, and at the end the old tables are deleted."
MOVE = figure("Delete only at the end", "The order of the move.", flow(LM, MW), flow(LM, M, wide=False), "Step 1: look for the invoice at both places, and save at the new one. The traps of a move while people pay are in the lesson about rebalancing.")

