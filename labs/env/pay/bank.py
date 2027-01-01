"""The other bank. /pay takes money one time for each key. /cancel makes a key worthless, if it was not paid yet."""
import web
from web import log


def answer(db, path, r):
    state = {"/pay": "paid", "/cancel": "cancelled"}[path]
    new = db.run("INSERT INTO orders (key, amount, state) VALUES ($1, $2::int, $3) ON CONFLICT (key) DO NOTHING RETURNING key", r["key"], r["amount"], state)
    (now,), = db.run("SELECT state FROM orders WHERE key = $1", r["key"])
    log(f"{path[1:]}, key {r['key']}: {now}" + ("" if new else " already"))
    return 200, now


if __name__ == "__main__": web.serve("bank", answer)
