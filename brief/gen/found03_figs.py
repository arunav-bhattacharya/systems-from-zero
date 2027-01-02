"""The seven figures of the page found-03. The numbers are from brief/runs/found-03/demos.log."""
from fig2 import bars, compare, figure, flow, sequence


def cards(rows):
    def draw(s, x, y):
        for i, (t, sub, hue) in enumerate(rows): s.card(x + 20, y + 4 + i * 56, 280, 46, t, hue, sub=sub)
    return draw


def two(label, a, b): return compare(label, 172, a, b), compare(label, 172, a, b, wide=False)


BUSY = figure("The same work, and no good answer", "One second of the app, before the fault and one minute after it.",
    *two("One second of the app in two states. Before the fault, at second 9: 800 requests come, two servers work, 800 good answers. After the fault, at second 100: 3,200 requests come, two servers do 1,000, and no answer is good.",
         ("Second 9, before the fault", cards([("800 requests come", "one for each payment", "sky"), ("the servers do 800", "they can do 1,000", "mint"), ("800 good answers", "the phone still waits", "mint")])),
         ("Second 100, after the fault", cards([("3,200 requests come", "four for each payment", "peach"), ("the servers do 1,000", "both work all the time", "mint"), ("0 good answers", "each phone gave up", "acc")]))),
    "From `RetryStormDemo` with the word `retry`.")

FAULT = figure("The same fault, and only Friday has a failure", "Server 2 is gone in both cases. The numbers are for one second.",
    *two("Two cases with the same broken server. Monday: 400 payments come, server 1 can do 500, all see paid: a fault. Friday: 800 come, server 1 can do 500, and the promise is broken: a failure.",
         ("Monday, 10:00", cards([("400 payments come", None, "sky"), ("server 1 can do 500", "server 2 is gone", "mint"), ("a fault", "all guests see paid", "mint")])),
         ("Friday, 21:00", cards([("800 payments come", None, "sky"), ("server 1 can do 500", "server 2 is gone", "mint"), ("a failure", "the promise is broken", "acc")]))),
    "From `NightDemo`, part 8, and `RetryStormDemo`.")


def retry(wide):
    return sequence("Sequence with a phone and a server. The phone sends payment 7001. The server takes the money, and its answer gets lost. After two seconds, the phone sends the same payment 7001 again. The server finds the number in its list, moves no money, and answers paid.",
        [("Phone", "sky"), ("Server", "mint")],
        [("call", 0, 1, ("pay 23 dollars, payment 7001", "pay, 7001")), ("note", 1, ("7001 paid, in the list", "7001 paid"), "lilac"), ("reply", 1, 0, ("paid: this answer gets lost", "paid: lost")),
         ("note", 0, ("2 seconds: timeout", "2 s: timeout"), "stone"), ("call*", 0, 1, ("retry: payment 7001", "retry: 7001")), ("note", 1, ("7001 is in the list", "in the list"), "lilac", ("no money moves", "no money moves")), ("reply", 1, 0, "paid")], wide=wide)


RETRY = figure("The same number, so the guest pays one time", "From the top to the bottom. Here, the answer got lost.", retry(True), retry(False), "An example. The lesson \"Partial failure: networks that lose, delay and duplicate\" has the measured cases.")

LL = "The way of one request in the storm: at 0 seconds the phone sends it, at 2 seconds the phone gives up, at 50 seconds a server works on it, and then the answer comes to nobody."
ST = [("0 s", "the phone sends", "sky"), ("2 s", "it gives up", "peach"), ("50 s", "a server works", "mint"), ("50 s", "nobody waits", "acc")]
LATE = figure("48 seconds late, and still full work", "One request in the full queue: 50,000 wait, and 1,000 go out in a second.", flow(LL, ST), flow(LL, ST, wide=False), "50,000 / 1,000 = 50 seconds, from `RetryStormDemo`, second 40 and later.")

LB = "Bars: requests in one second, at second 100. Three retries at once: 3,200. With a pause: 3,194. The servers can do 1,000. With a budget of ten percent: 880."
RB = [("3 retries at once", 3200, "3,200", "stone"), ("3 retries, with a pause", 3194, "3,194", "stone"), ("the servers can do", 1000, "1,000", "mint"), ("budget of 10%", 880, "880", "stone")]
BUDGET = figure("A pause does not make fewer requests, and a budget does", "Requests in one second, one minute after the fault, and what both servers can do.", bars(RB, 3200, LB, 3), bars(RB, 3200, LB, 3, wide=False), "From `RetryStormDemo` with `retry`, `pause` and `budget`, second 100.")

LR = "Bars: seconds after the end of the fault until the answers are good again. Budget and old requests thrown away: 0. Three retries and old requests thrown away: 0. No retry: 37. Budget alone: 77. Three retries, with or without a pause: not in this run of 160 seconds."
RR = [("budget + throw away", 0, "0 s", "mint"), ("3 retries + throw away", 0, "0 s", "stone"), ("no retry", 37, "37 s", "stone"), ("budget alone", 77, "77 s", "stone"), ("3 retries, with a pause", 160, "never", "stone"), ("3 retries at once", 160, "never", "stone")]
RULES = figure("Throw old requests away, and all is good at once", "Seconds from the end of the fault until the answers are good again.", bars(RR, 160, LR, 0), bars(RR, 160, LR, 0, wide=False), "From `RetryStormDemo`. A look at an old request is free here. The run ends 160 seconds after the fault; \"never\" means: not in this run.")

WHY = figure("\"Why\" finds a repair, \"who\" finds a person", "The same evening, with two first questions.",
    *two("Two reviews of the same evening. Who did it: a colleague, be more careful, and the next disk starts the same storm. Why was it possible: the retries had no limit, a budget by Max until Friday, and the next fault costs 30 seconds.",
         ("Who stopped the server?", cards([("a colleague", "with a new version", "stone"), ("be more careful", "no program changes", "peach"), ("the next fault", "the same storm", "peach")])),
         ("Why was it possible?", cards([("retries had no limit", "3,200 and not 800", "stone"), ("a budget", "Max, until Friday", "acc"), ("the next fault", "30 seconds", "mint")]))),
    "The story of the film. The last card is the run with both cures.")
