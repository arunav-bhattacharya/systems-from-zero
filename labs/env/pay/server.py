"""The server of Fernpay. POST /pay {"key": "7f3a", "account": "frank", "to": "taxi 88", "amount": 40}"""
import time, web
from ask import ask
from web import log


def pay(db, r):
    key, amount = r.get("key"), r["amount"]
    db.run("BEGIN")
    new = db.run("""INSERT INTO payments (key, account, paid_to, amount, state)
                    VALUES ($1, $2, $3, $4::int, 'paid')
                    ON CONFLICT (key) DO NOTHING RETURNING id""", key, r["account"], r["to"], amount)
    if new:                                                  # the first request with this key
        time.sleep(r.get("work", 0))                         # only for a test: the work takes longer
        db.run("UPDATE accounts SET balance = balance - $2::int WHERE name = $1 AND balance >= $2::int", r["account"], amount)
        state = "paid" if db.count else "refused"
        if state == "refused": db.run("UPDATE payments SET state = 'refused' WHERE id = $1::int", new[0][0])
        db.run("COMMIT")                                     # key, payment and money: all, or nothing
        log(f"{state} {amount}, payment {new[0][0]}" + (f", key {key}" if key else ""))
        return 200, f"{state}, payment {new[0][0]}"
    db.run("COMMIT")                                         # the key is there already: give the old answer
    (number, old, state), = db.run("SELECT id, amount, state FROM payments WHERE key = $1", key)
    if int(old) != amount:
        log(f"refused: key {key} belongs to another amount, {old}")
        return 422, f"this key belongs to a payment of {old}"
    log(f"key {key} is there already: payment {number}, {state}")
    return 200, f"{state}, payment {number}"


def card(db, r):
    """The money is at another bank. First save the payment as open, then ask the bank."""
    db.run("""INSERT INTO payments (key, account, paid_to, amount, state) VALUES ($1, $2, $3, $4::int, 'open')
              ON CONFLICT (key) DO NOTHING""", r["key"], r["account"], r["to"], r["amount"])
    (number, state), = db.run("SELECT id, state FROM payments WHERE key = $1", r["key"])
    if state != "open": return 200, f"{state}, payment {number}"
    log(f"open, payment {number}, key {r['key']}: now the bank")
    said = ask("http://net2:8080/pay", {"key": r["key"], "amount": r["amount"]}, limit=1)
    if said is None: log(f"no answer of the bank: payment {number} stays open"); return 202, f"open, payment {number}"
    db.run("UPDATE payments SET state = $2 WHERE key = $1 AND state = 'open'", r["key"], said)
    log(f"{said}, payment {number}"); return 200, f"{said}, payment {number}"


def answer(db, path, r):
    if path == "/quiet": web.quiet = r["on"]; return 200, "ok"
    return {"/pay": pay, "/card": card}[path](db, r)


if __name__ == "__main__": web.serve("sfz", answer)
