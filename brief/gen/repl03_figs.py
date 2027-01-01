"""The seven figures of the page repl-03. The numbers are from brief/runs/repl-03 (film.log and extra.log)."""
from fig2 import bars, compare, figure, sequence


def gap(wide):
    return sequence("Sequence with three parties. Ivo pays 50 dollars. The main database writes the payment at position 41 into its log and answers: saved. Ivo opens the page of his card, and the question goes to copy A, which has the changes up to position 38. The answer is 0 dollars. Only then, copy A makes the changes 39, 40 and 41. Their entries were already in its log.",
        [(("Ivo", "Ivo"), "sky"), (("Main database", "Main"), "lilac"), (("Copy A", "Copy A"), "mint")],
        [("call", 0, 1, ("pay 50 dollars", "pay 50")), ("note", 1, ("log: position 41", "log: 41"), "stone"), ("reply", 1, 0, ("saved", "saved")),
         ("call", 0, 2, ("my balance?", "my balance?")), ("note", 2, ("done up to 38", "up to 38"), "stone"), ("reply*", 2, 0, ("0 dollars", "0 dollars")),
         ("note", 2, ("makes 39, 40 and 41", "makes 41"), "stone")], wide=wide)


GAP = figure("Ivo looks before his payment is on the copy", "One payment and one look, from the top to the bottom.", gap(True), gap(False), "Copy A already has the entries 39 to 41, but it makes the changes later. The positions are the small numbers of the film.")


def side(copy):
    def draw(s, x, y):
        rows = [("log on the disk", "...E90"), ("changes made", "...E68" if copy else "...E90"), ("balance of card 7", "0" if copy else "50")]
        for i, (a, b) in enumerate(rows):
            ry = y + 6 + i * 46
            s.card(x + 8, ry, 168, 36, a, "stone")
            s.card(x + 196, ry, 110, 36, b, ("acc" if i == 2 else "peach" if i == 1 else "lilac") if copy else "lilac")
    return draw


L1 = "Main database and copy A one second after the payment. Main: the log on the disk ends at ...E90, the changes are made up to ...E90, and the balance is 50. Copy A: the log on the disk also ends at ...E90, the changes are made up to ...E68, and the balance is 0."
V1 = [("Main database", side(False)), ("Copy A, 3 seconds behind", side(True))]
SIDES = figure("Copy A has the payment in its log, but not in its table", "One second after the payment. The positions begin with 0/16742.", compare(L1, 146, *V1), compare(L1, 146, *V1, wide=False),
               "From the consoles of the film, part 4 of `film.log`.")


def behind(rep, big, rep6, quiet):
    rows = [("quiet time", quiet, f"{quiet:.0f} ms", "mint"), ("one change of 2,000,000 rows", big, f"{big / 1000:.1f} s", "peach"), ("a report of 6 s", rep6, f"{rep6 / 1000:.1f} s", "peach"), ("a report of 60 s", rep, f"{rep / 1000:.1f} s", "peach")]
    lab = "Bar chart of the longest time until a payment was on copy A: " + ", ".join(f"{a} {c}" for a, _, c, _ in rows) + "."
    return figure("A long report holds the payments for half a minute", "The longest time until a payment was on copy A.", bars(rows, rep, lab, 3), bars(rows, rep, lab, 3, wide=False),
                  "PostgreSQL 18.7 on the test Mac, `extra.log`. The large change is the slowest of three runs. The long report was stopped after 30 s.")


def price(alone, full, copy):
    rows = [("nobody reads", alone, f"{alone:,}", "mint"), ("readers on main", full, f"{full:,}", "peach"), ("readers on copy A", copy, f"{copy:,}", "mint")]
    lab = "Bar chart of the payments that main saved in one second: " + ", ".join(f"{a} {c}" for a, _, c, _ in rows) + "."
    return figure("With all readers on main, few payments are left", "Payments that the main database saved in one second.", bars(rows, max(alone, copy), lab, 1), bars(rows, max(alone, copy), lab, 1, wide=False),
                  "One run of ten seconds each, with 8 clients that pay, 16 that read without a pause, and one processor for each database.")


def token(wide):
    return sequence("Sequence with four parties. Ivo pays, and the main database answers: saved, token 41. Ivo opens the page with token 41. The program asks copy A, which is at 38, and waits for up to 200 ms. At 41, copy A answers with 50 dollars. If the 200 ms are over, the program asks the main database.",
        [(("Ivo", "Ivo"), "sky"), (("Program", "Program"), "stone"), (("Copy A", "Copy A"), "mint"), (("Main database", "Main"), "lilac")],
        [("call", 0, 3, ("pay 50 dollars", "pay 50")), ("reply", 3, 0, ("saved, token 41", "saved, 41")), ("call", 0, 1, ("my card, token 41", "page, 41")),
         ("call", 1, 2, ("at 41 or later?", "at 41?")), ("reply", 2, 1, ("no, at 38", "no: 38")), ("note", 1, ("waits up to 200 ms", "waits"), "stone"),
         ("call", 1, 2, ("at 41 or later?", "at 41?")), ("reply*", 2, 1, ("yes: 50 dollars", "yes: 50"))], wide=wide)


TOKEN = figure("The page waits until copy A is at 41", "One payment and one look with a token, from the top to the bottom.", token(True), token(False), "Not in the drawing: if copy A is still below 41 after 200 ms, the program asks the main database.")


def again(wide):
    return sequence("Sequence with four parties. The first look goes to copy A at position 41: 50 dollars, token 41. The second look goes to copy B, which is at 38, below the token. So the program asks copy A, and the answer is 50 dollars again.",
        [(("Her phone", "Phone"), "sky"), (("Program", "Program"), "stone"), (("Copy A, at 41", "A: 41"), "mint"), (("Copy B, at 38", "B: 38"), "mint")],
        [("call", 0, 1, ("look 1", "look 1")), ("call", 1, 2, ("balance?", "balance?")), ("reply", 2, 0, ("50 dollars, token 41", "50, token 41")),
         ("call", 0, 1, ("look 2, token 41", "look 2")), ("call", 1, 3, ("at 41 or later?", "at 41?")), ("reply*", 3, 1, ("no, at 38", "no: 38")),
         ("call", 1, 2, ("balance?", "balance?")), ("reply", 2, 0, ("50 dollars", "50"))], wide=wide)


AGAIN = figure("Copy B may not answer, because she saw more already", "Two looks of a person who paid nothing, from the top to the bottom.", again(True), again(False), "With no token, copy B answered 0 in the second look: part 9 of `film.log`.")


def logs(one):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 140, 38, "payment 20", "peach"); s.card(x + 170, y + 4, 140, 38, "refund 20", "peach")
        if one:
            s.card(x + 50, y + 66, 220, 44, "one log", "lilac", sub="first 51, then 52")
            s.line(x + 80, y + 45, x + 120, y + 62, "ln", True); s.line(x + 240, y + 45, x + 200, y + 62, "ln", True); s.line(x + 160, y + 113, x + 160, y + 130, "ln", True)
            s.card(x + 50, y + 134, 220, 44, "help desk", "sky", sub="payment, then refund")
        else:
            s.card(x + 10, y + 66, 140, 44, "log 1", "lilac", sub="3 s behind"); s.card(x + 170, y + 66, 140, 44, "log 2", "lilac", sub="quick")
            s.line(x + 80, y + 45, x + 80, y + 62, "ln", True); s.line(x + 240, y + 45, x + 240, y + 62, "ln", True)
            s.line(x + 80, y + 113, x + 120, y + 130, "ln", True); s.line(x + 240, y + 113, x + 200, y + 130, "ln", True)
            s.card(x + 50, y + 134, 220, 44, "help desk", "acc", sub="a refund, no payment")
    return draw


L6 = "One payment and its refund on the way to the page of the help desk. With two main databases, the payment is in a log whose copy is 3 seconds behind, and the refund is in a quick one, so the page shows a refund with no payment. With one log, the payment comes before the refund."
V6 = [("Two main databases", logs(False)), ("One main database", logs(True))]
LOGS = figure("Only with two logs, the refund can come first", "A payment of 20 dollars and its refund, one second later.", compare(L6, 182, *V6), compare(L6, 182, *V6, wide=False),
              "Both ways ran in PostgreSQL 18.7: parts 10 and 10b of `film.log`.")
