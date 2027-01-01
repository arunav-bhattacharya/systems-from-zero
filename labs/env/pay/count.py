"""1,000 payments through a bad network. Who has no answer tries again.  python count.py TRIES key|nokey"""
import sys, time
from concurrent.futures import ThreadPoolExecutor
from ask import ask
from pg import Db
tries, keyed, N, run = int(sys.argv[1]), sys.argv[2] == "key", 1000, f"run{time.time():.0f}"
ask("http://server:8080/quiet", {"on": True}, 5)


def pay(n):
    body = {"account": "test", "to": f"{run}-{n}", "amount": 1}
    if keyed: body["key"] = f"{run}-{n}"                                    # one key for each payment, and not for each try
    return ask("http://net:8080/pay", body, limit=0.5)


def table():
    """How many of the payments are in the table, and how many of them more than one time?"""
    return {k: int(n) for k, n in Db().run("SELECT paid_to, count(*) FROM payments WHERE starts_with(paid_to, $1) GROUP BY 1", run + "-")}


open_ = list(range(N))
for t in range(1, tries + 1):
    with ThreadPoolExecutor(16) as ex: got = list(ex.map(pay, open_))
    open_ = [n for n, a in zip(open_, got) if a is None]; time.sleep(.3); T = table()
    print(f"try {t}: {len(got):5,} requests, {N - len(open_):5,} payments have an answer, {len(open_):3} have none, and {sum(f'{run}-{n}' in T for n in open_):2} of these are paid."
          f" Paid two times or more: {sum(v > 1 for v in T.values())}")
ask("http://server:8080/quiet", {"on": False}, 5)
