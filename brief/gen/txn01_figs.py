"""The six figures of the page txn-01. The numbers are from brief/runs/txn-01 (film.log, nights.log and refused.log)."""
import pathlib, re
from fig2 import bars, compare, figure, flow, sequence

RUNS = pathlib.Path(__file__).resolve().parents[2] / "brief/runs/txn-01"
WRONG, LOW, HIGH = map(int, re.search(r"Read Committed +wrong +(\d+) of 100: (\d+) too low, (\d+) too high", (RUNS / "nights.log").read_text()).groups())


def eighty(wide):
    return sequence("Sequence with three parties. The report reads the main account: 50. Then Ivy moves 20 dollars from savings to main, and both accounts have 70 and 30. Then the report reads the savings: 30. Its sum is 80.",
        [(("The report", "Report"), "sky"), (("Two accounts", "Accounts"), "lilac"), (("Ivy", "Ivy"), "sky")],
        [("note", 1, ("main 50, savings 50", "50 and 50"), "stone"), ("call", 0, 1, ("main?", "main?")), ("reply", 1, 0, ("50", "50")), ("call", 2, 1, ("20, savings to main", "move 20")), ("note", 1, ("main 70, savings 30", "70 and 30"), "stone"),
         ("call", 0, 1, ("savings?", "savings?")), ("reply", 1, 0, ("30", "30")), ("note", 0, ("50 + 30 = 80", "sum 80"), "acc")], wide=wide)


EIGHTY = figure("The report reads two moments, so 20 dollars are in no number", "Two reads with a transfer between them, from the top to the bottom.", eighty(True), eighty(False), "From part 1 of `film.log`. All the time, both accounts together have 100 dollars.")


def stack(cards, accent=None):
    def draw(s, x, y):
        for i, (t, hue) in enumerate(cards):
            s.card(x + 30, y + i * 50, 260, 34, t, "acc" if i == accent else hue)
            if i: s.line(x + 160, y + i * 50 - 15, x + 160, y + i * 50 - 5, "ln", True)
    return draw


LK = "Two versions of one transfer that is killed after its first change. With no BEGIN, main has 50 and savings 30, so 20 dollars are gone. With BEGIN, both have 50."
VK = [("With no BEGIN", stack([("savings - 20: saved", "lilac"), ("killed", "stone"), ("main + 20: never runs", "stone"), ("50 and 30: 20 are gone", "peach")])),
      ("With BEGIN", stack([("savings - 20: not saved yet", "lilac"), ("killed", "stone"), ("no COMMIT: thrown away", "stone"), ("50 and 50", "mint")], 3))]
KILLED = figure("With BEGIN, a crash in the middle takes nothing away", "The same crash, two times. From the top to the bottom is the order in time.", compare(LK, 190, *VK), compare(LK, 190, *VK, wide=False), "From parts 3 and 4 of `film.log`. The program was stopped with `kill -9`.")

N = [("Read Committed", WRONG, f"{WRONG} wrong", "peach"), ("Repeatable Read", 0, "0 wrong", "mint")]
LN = f"Bar chart of the wrong sums in 100 nights: {WRONG} at Read Committed, and 0 at Repeatable Read."
NIGHTS = figure("One snapshot for all queries, and no night is wrong", "Wrong sums in 100 nights. Both reports ran side by side, with the same transfers.", bars(N, 100, LN, 0), bars(N, 100, LN, 0, wide=False), f"From part 2 of `nights.log`. {LOW} sums were too low, and {HIGH} too high.")


def refuse(wide):
    return sequence("Sequence with three parties at Serializable. Payment one and payment two both read the sum 100. Payment one takes 40 from main and commits. Payment two takes 40 from savings, and its COMMIT gets the error 40001. It begins again, reads 60, and stops.",
        [(("Payment one", "Pay 1"), "sky"), (("Two accounts", "Accounts"), "lilac"), (("Payment two", "Pay 2"), "sky")],
        [("call", 0, 1, ("sum?", "sum?")), ("reply", 1, 0, "100"), ("call", 2, 1, ("sum?", "sum?")), ("reply", 1, 2, "100"), ("call", 0, 1, ("main - 40, COMMIT", "main - 40")), ("call", 2, 1, ("savings - 40, COMMIT", "sav. - 40")),
         ("reply*", 1, 2, ("error 40001", "40001")), ("call", 2, 1, ("from BEGIN: sum?", "sum?")), ("reply", 1, 2, "60"), ("note", 2, ("60 - 40 = 20: no", "20: no"), "stone")], wide=wide)


REFUSE = figure("Serializable refuses one of two payments, and its new try sees the truth", "Two payments of 40 dollars, and the rule: at least 50 must stay. From the top to the bottom.", refuse(True), refuse(False), "From part 13 of `film.log`. At Repeatable Read, both payments were saved, and 20 dollars stayed.")


def order(wide):
    return sequence("Sequence with three parties. The program saves the payment and the order 7001 in one transaction. Then it calls the bank with the number 7001, and the answer gets lost. It calls again with the same number. The bank knows it and pays only one time. Then the program writes: sent.",
        [(("Database", "Database"), "lilac"), (("Program", "Program"), "sky"), (("Bank", "Bank"), "stone")],
        [("call", 1, 0, ("main - 20, order 7001", "order 7001")), ("reply", 0, 1, ("committed", "saved")), ("call", 1, 2, ("7001: send 20", "7001: 20")), ("note", 2, ("sends 20", "sends 20"), "stone"), ("note", 1, ("the answer is lost", "no answer"), "peach"),
         ("call", 1, 2, ("7001: send 20", "7001: 20")), ("note", 2, ("7001 is known", "known"), "acc"), ("reply", 2, 1, ("done", "done")), ("call", 1, 0, ("7001: sent", "sent"))], wide=wide)


ORDER = figure("The bank is called after COMMIT, and the number protects the money", "One payment of 20 dollars, from the top to the bottom.", order(True), order(False), "From `refused.log`: the bank got 2 calls and sent 20 dollars. With the call inside the transaction, it sent 40.")

M = [("BEGIN", "with a level", "sky"), ("queries", ("a snapshot", "from a snapshot"), "acc"), ("changes", ("nobody sees them", "nobody sees them yet"), "lilac"), ("COMMIT", "one line in the log", "mint"), ("the bank", ("only now", "only now, with a number"), "stone")]
MW = [("BEGIN", "with a level", "sky"), ("queries", "a snapshot", "acc"), ("changes", "not seen", "lilac"), ("COMMIT", "in the log", "mint"), ("the bank", "only now", "stone")]
LM = "Five stages of a transaction: BEGIN with a level, queries from a snapshot, changes that nobody sees yet, COMMIT with one line in the log, and only then the call to the bank."
MAP = figure("The way of one transaction, from BEGIN to the bank", "The level decides the snapshot, and what COMMIT can refuse.", flow(LM, MW), flow(LM, M, wide=False), "If the database refuses with 40001, the way begins again at BEGIN. With no `COMMIT`, nothing of it counts.")
