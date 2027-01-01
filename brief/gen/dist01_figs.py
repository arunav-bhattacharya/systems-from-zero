"""The eight figures of the page dist-01. The numbers are from brief/runs/dist-01 (cases.log, film.log, limit.log, count.log, bank.log and repair.log)."""
from fig2 import bars, compare, figure, flow, sequence


def frank(wide):
    return sequence("Sequence with two parties. The phone sends 40 dollars to taxi 88. The server takes the money, and its answer gets lost. The phone says no network. Frank taps again, the phone sends the same again, and the server takes the money again. The answer paid arrives.",
        [(("Phone of Frank", "Phone"), "sky"), (("Server", "Server"), "mint")],
        [("call", 0, 1, ("14:02:11: 40 dollars to taxi 88", "14:02:11: 40 dollars")), ("note", 1, ("takes 40, balance 160", "takes 40"), "stone"), ("note", 0, ("the answer gets lost: No network", "no answer"), "acc"),
         ("call", 0, 1, ("14:02:31: 40 dollars to taxi 88", "14:02:31: 40 dollars")), ("note", 1, ("takes 40, balance 120", "takes 40 again"), "peach"), ("reply", 1, 0, ("paid", "paid"))], wide=wide)


FRANK = figure("For the server, two taps are two payments", "The day of Frank, from the top to the bottom.", frank(True), frank(False), "The story of the film. The same two lines come out of the box below.")


def cases(s, x, y, later):
    """six cards, one for each case: paid or not"""
    paid = {1: 0, 2: 1, 3: 0, 4: 1, 5: 1, 6: 1} if later else {1: 0, 2: 0, 3: 0, 4: 0, 5: 1, 6: 1}
    for n in range(1, 7):
        cx, cy = x + 4 + ((n - 1) % 3) * 106, y + 4 + ((n - 1) // 3) * 66
        hue = "acc" if later and n == 2 else "peach" if paid[n] else "stone"
        s.card(cx, cy, 98, 56, f"case {n}", hue, sub="paid" if paid[n] else "not paid")


L6 = "Two pictures of the six cases. When the phone gives up after two seconds, only the cases 5 and 6 are paid. Six seconds later, the cases 2, 4, 5 and 6 are paid."
V6 = [("When the phone gives up", lambda s, x, y: cases(s, x, y, False)), ("Six seconds later", lambda s, x, y: cases(s, x, y, True))]
SIX = figure("Not paid now can be paid later", "The same six cases at two moments. The phone shows the same line in each of them.", compare(L6, 136, *V6), compare(L6, 136, *V6, wide=False),
             "From `cases.log`. The numbers are those of the table above.")

T3 = [(("yes", "an answer: paid"), ("show it", "show it"), "mint"), (("no", "an answer: refused"), ("show it", "show the reason"), "stone"), (("refused", "connection refused"), ("sure: not paid", "sure: this try never went out"), "stone"),
      (("no answer", "no answer, or an error later"), ("unknown", "unknown: try again with the same key"), "acc")]


def three(wide):
    from fig2 import Svg
    w = 700 if wide else 340
    L = "Four ends of a request. An answer paid: show it. An answer refused: show it. Connection refused: sure, this try never went out. No answer: unknown, so send the same request again with the same key."
    s = Svg(w, 76 if wide else 4 * 66 + 6, L)
    for i, (t, sub, hue) in enumerate(T3):
        if wide: s.card(10 + i * 172, 8, 164, 58, ["paid", "refused", "no connection", "no answer"][i], hue, sub=["sure: paid", "sure: not paid", "this try: not sent", "unknown"][i])
        else: s.card(10, 6 + i * 66, 320, 56, t[1], hue, sub=sub[1])
    return s.svg()


THREE = figure("Three ends are sure, and one is unknown", "What the phone gets, and what it means.", three(True), three(False), "The third card speaks of one try only. An earlier one can still be on its way. The last card also stands for a connection that breaks after the request, and for the codes 500, 502 and 504.")


def receipt(wide):
    return sequence("Sequence with three parties. The phone sends 93 bytes. The kernel of the server sends a receipt for all of them. The program is stopped and never reads them. Then it dies, and the kernel tells the phone: connection reset.",
        [(("Phone", "Phone"), "sky"), (("Kernel of the server", "Kernel"), "stone"), (("Program", "Program"), "mint")],
        [("call", 0, 1, ("93 bytes", "93 bytes")), ("reply", 1, 0, ("receipt for 93 bytes", "receipt")), ("note", 2, ("is stopped", "stopped"), "stone"), ("note", 1, ("93 bytes, not read", "not read"), "acc"),
         ("note", 2, ("dies", "dies"), "peach"), ("reply", 1, 0, ("connection reset", "reset"))], wide=wide)


RECEIPT = figure("The kernel gives a receipt for bytes that no program reads", "One request, from the top to the bottom. Nothing was paid.", receipt(True), receipt(False), "From part 7 of `film.log`.")


def count(n, p, two):
    C = [("no answer", n, str(n), "stone"), ("of these: paid", p, str(p), "peach"), ("new try, no key: paid two times", two, str(two), "peach"), ("new try, with the key: two times", 0, "0", "mint")]
    CP = [(a.replace("new try, no key: paid two times", "paid two times, no key").replace("new try, with the key: two times", "paid two times, with the key"), b, c, d) for a, b, c, d in C]
    L = f"Bar chart of 1,000 payments: {n} have no answer, {p} of these are paid. After a new try with no key, {two} are paid two times. With the key 0."
    return figure(f"A new try with no key: {two} people pay two times", "Of 1,000 payments, when 10 of 100 requests and 10 of 100 answers get lost.", bars(C, n, L, 2), bars(CP, n, L, 2, wide=False), "From `count.log`, one new try for each payment with no answer. Calculated: 190, 90 and 81.")


def key(wide):
    return sequence("Sequence with two parties. The phone sends 40 dollars with the key 7f3a. The server saves key and money in one transaction. The answer gets lost. The phone sends the same request with the same key. The server finds the key, takes nothing, and sends the old answer: paid, payment 8001.",
        [(("Phone", "Phone"), "sky"), (("Server and its table", "Server"), "mint")],
        [("note", 0, ("makes the key 7f3a, and saves it", "key 7f3a"), "stone"), ("call", 0, 1, ("40 dollars, key 7f3a", "40, key 7f3a")), ("note", 1, ("saves key and money together", "key and money"), "stone"), ("note", 0, ("no answer after 2 s", "no answer"), "peach"),
         ("call", 0, 1, ("40 dollars, key 7f3a", "40, key 7f3a")), ("note", 1, ("the key is there: takes nothing", "takes nothing"), "acc"), ("reply", 1, 0, ("paid, payment 8001", "paid, 8001"))], wide=wide)


KEY = figure("The same key gets the old answer", "Case 5 with a key, from the top to the bottom.", key(True), key(False), "From `cases.log`, the new try with the same key.")

O = [(("1 open", "1 save as open"), ("with the key", "with the key, and COMMIT"), "stone"), (("2 ask the bank", "2 ask the bank"), ("same key", "with the same key"), "stone"), (("3 no answer", "3 no answer?"), ("the job asks", "it stays open, and the job asks again"), "acc"), (("4 an answer", "4 an answer"), ("paid, or refused", "change open to paid, or refused"), "mint")]
LO = "Four steps of a payment with another bank: save it as open with the key, ask the bank with the same key. With no answer, it stays open, and the job asks again. When an answer comes, change open to paid or refused."
OPEN = figure("First save it as open, and then ask the bank", "The order on the server. With a quick answer, step 3 falls away.", flow(LO, O), flow(LO, O, wide=False), "The three kinds of answers that the job gets are in `bank.log`.")


def pairs(s, x, y, found):
    rows = [("8002, 8003", "Tom, kiosk 7, 45 s"), ("8005, 8006", "Frank, taxi 88, 20 s"), ("8001, 8007", "Grace, two taxis")]
    for i, (a, b) in enumerate(rows):
        hue = ("stone" if i == 2 else "peach") if not found else ("acc" if i == 1 else "stone")
        text = b if not found else ["two coffees", "gets 40 back", "not in the list"][i]
        s.card(x + 4, y + 4 + i * 46, 104, 36, a, hue if not found else "stone"); s.card(x + 116, y + 4 + i * 46, 198, 36, text, hue)


LB = "Two pictures of three pairs of payments. The search finds Tom at kiosk 7 with 45 seconds and Frank with taxi 88 with 20 seconds, and not Grace with two different taxis. After the question, Tom had two coffees, and Frank gets 40 dollars back."
VB = [("What the search finds", lambda s, x, y: pairs(s, x, y, False)), ("After the question", lambda s, x, y: pairs(s, x, y, True))]
BACK = figure("A search finds pairs, and only a person knows the truth", "The pairs of one day, with their payment numbers.", compare(LB, 144, *VB), compare(LB, 144, *VB, wide=False), "From parts 1 and 2 of `repair.log`. The nine payments are an example.")
