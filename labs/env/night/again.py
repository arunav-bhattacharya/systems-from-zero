"""The letters that nobody noted as sent: send them again, with the same key.  python again.py SECONDS_OPEN"""
import sys
from pg import Db
db, printer = Db(), Db("print")
rows = db.run("SELECT id, customer, month, amount FROM invoices WHERE state = 'open' AND now() - at > $1::int * interval '1 second' ORDER BY id", int(sys.argv[1]))
new = 0
for number, customer, month, amount in rows:
    printer.run("INSERT INTO letters (key, customer, amount, sent_by) VALUES ($1, $2::int, $3::int, 'again') ON CONFLICT (key) DO NOTHING", f"{month}-{customer}", customer, amount)
    new += printer.count
    db.run("UPDATE invoices SET state = 'sent' WHERE id = $1::int AND state = 'open'", number)
print(f"open: {len(rows)}, new letters: {new}, the print company knew the key already: {len(rows) - new}")
