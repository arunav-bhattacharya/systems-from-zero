"""The server of Fernpay. POST /pay {"key": "7f3a", "account": "frank", "to": "taxi 88", "amount": 40}"""
import time, web
from ask import ask
from web import log


def save(db, r, state):
    """A new row, or none: the key is there already, or another payment of this bill is open or paid."""
    return db.run("""INSERT INTO payments (key, bill, account, paid_to, amount, state) VALUES ($1, $2, $3, $4, $5::int, $6)
                     ON CONFLICT DO NOTHING RETURNING id""", r.get("key"), r.get("bill"), r["account"], r["to"], r["amount"], state)


def old(db, r):
    """The answer for a request that made no new row."""
    rows = db.run("SELECT id, amount, state FROM payments WHERE key = $1", r.get("key"))
    if not rows:                                             # the key is new, so the bill is the reason
        rows = db.run("SELECT id, state FROM payments WHERE bill = $1 AND state IN ('open', 'paid')", r.get("bill"))
        if not rows: return 503, "try again"                 # the other payment was refused or cancelled in this moment
        log(f"refused: bill {r['bill']} has payment {rows[0][0]} already, {rows[0][1]}")
        return 409, f"this bill has a payment already: {rows[0][1]}, payment {rows[0][0]}"
    (number, amount, state), key = rows[0], r["key"]
    if int(amount) != r["amount"]:
        log(f"refused: key {key} belongs to another amount, {amount}")
        return 422, f"this key belongs to a payment of {amount}"
    log(f"key {key} is there already: payment {number}, {state}")
    return 200, f"{state}, payment {number}"


def pay(db, r):
    key, amount = r.get("key"), r["amount"]
    db.run("BEGIN")
    new = save(db, r, "paid")
    if not new: db.run("COMMIT"); return old(db, r)          # no new row: give the old answer
    time.sleep(r.get("work", 0))                             # only for a test: the work takes longer
    db.run("UPDATE accounts SET balance = balance - $2::int WHERE name = $1 AND balance >= $2::int", r["account"], amount)
    state = "paid" if db.count else "refused"                # no row changed: too little money
    if state == "refused": db.run("UPDATE payments SET state = 'refused' WHERE id = $1::int", new[0][0])
    db.run("COMMIT")                                         # key, payment and money: all, or nothing
    log(f"{state} {amount}, payment {new[0][0]}" + (f", key {key}" if key else ""))
    return 200, f"{state}, payment {new[0][0]}"


def cancel(db, r):
    """Make a key worthless, if it was not paid yet. Only after the answer "cancelled", another way to pay is safe."""
    if new := save(db, {**r, "bill": None}, "cancelled"):
        log(f"cancelled, payment {new[0][0]}, key {r['key']}"); return 200, f"cancelled, payment {new[0][0]}"
    (state,), = db.run("SELECT state FROM payments WHERE key = $1", r["key"])
    if state == "open":                                      # the other bank must cancel it
        said = ask("http://net2:8080/cancel", {"key": r["key"], "amount": r["amount"]}, limit=1)
        if said: db.run("UPDATE payments SET state = $2 WHERE key = $1 AND state = 'open'", r["key"], said)
    return old(db, r)


def card(db, r):
    """The money is at another bank. First save the payment as open, then ask the bank."""
    if not save(db, r, "open") and not db.run("SELECT 1 FROM payments WHERE key = $1 AND state = 'open'", r["key"]): return old(db, r)
    (number,), = db.run("SELECT id FROM payments WHERE key = $1", r["key"])
    log(f"open, payment {number}, key {r['key']}: now the bank")
    said = ask("http://net2:8080/pay", {"key": r["key"], "amount": r["amount"]}, limit=1)
    if said is None: log(f"no answer of the bank: payment {number} stays open"); return 202, f"open, payment {number}"
    db.run("UPDATE payments SET state = $2 WHERE key = $1 AND state = 'open'", r["key"], said)
    log(f"{said}, payment {number}"); return 200, f"{said}, payment {number}"


def answer(db, path, r):
    if path == "/quiet": web.quiet = r["on"]; return 200, "ok"
    return {"/pay": pay, "/card": card, "/cancel": cancel}[path](db, r)


if __name__ == "__main__": web.serve("sfz", answer)
