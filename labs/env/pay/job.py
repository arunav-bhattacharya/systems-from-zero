"""The job of each minute: it looks at the open payments.  python job.py SECONDS_UNTIL_ASK SECONDS_UNTIL_CANCEL"""
import sys
from ask import ask
from pg import Db
young, old = map(int, sys.argv[1:]); db = Db()
rows = db.run("""SELECT id, key, amount, now() - at > $2::int * interval '1 second' FROM payments
                 WHERE state = 'open' AND now() - at > $1::int * interval '1 second' ORDER BY id""", young, old)
print(len(rows), "open")
for number, key, amount, too_old in rows:
    do = "cancel" if too_old == "t" else "pay"                # the same request with the same key, or a stop for this key
    said = ask(f"http://net2:8080/{do}", {"key": key, "amount": int(amount)}, limit=2)
    if said is None: print(f"payment {number}, {do}: no answer, it stays open"); continue
    db.run("UPDATE payments SET state = $2 WHERE id = $1::int AND state = 'open'", number, said)
    print(f"payment {number}, {do}: the bank says {said}")
