"""The job "invoices for November" on one server: 4,000 customers, 100 in each second.

  python job.py NAME [REPAIR ...]      NAME is one, two or three

With no repair, this is the program of the night with the double letters. The repairs:
  mark     a random text in the lock, and a script that deletes only the own lock
  helper   a second thread makes the limit new each ten seconds
  number   each holder gets a higher number, and the row of the job refuses a lower one
  rule     one invoice for each customer and month (create the rule first), and a key for each letter
Other words, for the tests:
  nolimit  a lock with no limit       nolock   no lock at all       dblock   a lock in PostgreSQL in place of Redis
  error    the print company refuses the last letters
  dies1    this program dies after it saved the invoices 1401 to 1500, and before their letters
  dies2    the same, after their letters
  wait     waits three seconds after it read how far the job is
  readfirst  with number: the wrong order. It reads how far the job is, and writes its number only later
"""
import os, pathlib, sys, threading, time, uuid
from pg import Db
from red import Redis

ME, DO = sys.argv[1], set(sys.argv[2:])
MONTH, ALL, LIMIT, LOCK = "2026-11", 4000, 30, "lock:invoices"
pathlib.Path("/tmp/pid").write_text(str(os.getpid()))
db, printer = Db(), Db("print")
redis = Redis() if not DO & {"nolock", "dblock"} else None
start, speed = (float(x) for x in db.run("SELECT extract(epoch FROM start), speed FROM night")[0])
mark = uuid.uuid4().hex[:4] if "mark" in DO else ME           # four signs, so that you can read it. Take the full value in real life
number, lost = 0, threading.Event()

TAKE = """
if redis.call('SET', KEYS[1], ARGV[1], 'NX', 'PX', ARGV[2]) then
  return redis.call('INCR', KEYS[2])
end
return 0"""
LONGER = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('PEXPIRE', KEYS[1], ARGV[2])
end
return 0"""
DELETE = """
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0"""


def clock(): s = 7200 + (time.time() - start) * speed; return f"{int(s // 3600):02}:{int(s // 60 % 60):02}:{int(s % 60):02}"
def say(text): print(clock(), f"server {ME}:", text)
def sleep(seconds): time.sleep(max(0, seconds) / speed)
def ms(): return int(LIMIT * 1000 / speed)


def take():
    """True: this server has the lock now"""
    global number
    if "nolock" in DO: return True
    if "dblock" in DO: return db.run("SELECT pg_try_advisory_lock(11)")[0][0] == "t"
    if "number" in DO: number = redis.run("EVAL", TAKE, 2, LOCK, "number:invoices", mark, ms()); return number > 0
    if "nolimit" in DO: return redis.run("SET", LOCK, mark, "NX") == "OK"
    return redis.run("SET", LOCK, mark, "NX", "PX", ms()) == "OK"


def give_back():
    if "nolock" in DO: return
    if "dblock" in DO:
        try: db.run("SELECT pg_advisory_unlock(11)"); return say("gives the lock back")
        except (OSError, RuntimeError): return say("no connection, so no lock to give back")
    if "mark" in DO: say(f"deletes the lock only if it says {mark}: {redis.run('EVAL', DELETE, 1, LOCK, mark)}")
    else: say(f"DEL {LOCK}: {redis.run('DEL', LOCK)}")


def helper():
    """Each ten seconds: 30 seconds again, if the lock still has our mark. With no yes for 20 seconds, the job must stop"""
    yes, mine, wait = time.time(), Redis(), LIMIT / 3
    while True:
        sleep(wait); asked = time.time(); left = yes + LIMIT * 2 / 3 / speed - asked
        try:
            mine.s.settimeout(max(.01, min(LIMIT / 6 / speed, left)))
            said = mine.run("EVAL", LONGER, 1, LOCK, mark, ms())
        except OSError:                                         # no answer: nobody knows who has the lock
            said = None
            try: mine = Redis(limit=LIMIT / 6 / speed)          # a new connection, so that no old answer comes later
            except OSError: pass
        if said == 1: yes = asked; wait = LIMIT / 3; say("helper: 30 seconds again"); continue
        if said == 0: say("helper: 0, this is not our lock any more"); return lost.set()
        wait = 1; say("helper: no answer")
        if time.time() - yes >= LIMIT * 2 / 3 / speed - .01: say("helper: no yes for 20 seconds"); return lost.set()


def send(rows):
    """One letter for each (customer, amount). With "rule", each letter has a key, and the print company prints each key one time"""
    key = f"'{MONTH}-' || c" if "rule" in DO else "NULL"
    printer.run(f"""INSERT INTO letters (key, customer, amount, sent_by) SELECT {key}, c, a, $3
                    FROM unnest($1::int[], $2::int[]) t (c, a) ON CONFLICT (key) DO NOTHING""",
                "{" + ",".join(r[0] for r in rows) + "}", "{" + ",".join(r[1] for r in rows) + "}", ME)


def hundred(at):
    """The customers at+1 to at+100. False: an old number, so nothing was done"""
    global made
    db.run("BEGIN")                                             # the row of the job and the invoices: both, or none
    if "number" in DO:
        db.run("UPDATE jobs SET up_to = $2::int, number = $3::int WHERE month = $1 AND number <= $3::int", MONTH, at + 100, number)
        if db.count == 0: db.run("ROLLBACK"); say(f"up to customer {at + 100:,} with number {number}: UPDATE 0"); return False
    rule = "ON CONFLICT (customer, month) WHERE state <> 'cancelled' DO NOTHING" if "rule" in DO else ""
    rows = db.run(f"""INSERT INTO invoices (customer, month, amount, state) SELECT id, $1, amount, 'open' FROM customers
                      WHERE id BETWEEN $2::int AND $3::int ORDER BY id {rule} RETURNING customer, amount""", MONTH, at + 1, at + 100)
    db.run("COMMIT")                                            # only then the letters
    if "dies1" in DO and at == 1400: say("saved customers 1,401 to 1,500, dies before the letters"); os._exit(9)
    if "error" in DO and at == ALL - 100: raise RuntimeError("the print company refuses the last letters")
    if rows:
        send(rows)
        if "dies2" in DO and at == 1400: say("sent the letters 1,401 to 1,500, dies before it notes this"); os._exit(9)
        db.run("UPDATE invoices SET state = 'sent' WHERE month = $1 AND customer = ANY($2::int[]) AND state = 'open'", MONTH, "{" + ",".join(r[0] for r in rows) + "}")
    made += len(rows)
    return True


made = 0
def work():
    db.run("INSERT INTO jobs VALUES ($1, 0, 0, false) ON CONFLICT DO NOTHING", MONTH)
    if "number" in DO and "readfirst" not in DO:                # first our number into the row, and only then read how far the job is
        row = db.run("UPDATE jobs SET number = $2::int WHERE month = $1 AND number <= $2::int RETURNING done, up_to", MONTH, number)
        if not row: return say(f"number {number} into the row: UPDATE 0, stops")
    else: row = db.run("SELECT done, up_to FROM jobs WHERE month = $1", MONTH)
    done, at = row[0]; at = int(at)
    if done == "t": return say("November is done, so nothing to do")
    say(f"begins with customer {at + 1:,}")
    if "wait" in DO: sleep(3)
    while at < ALL:
        began = time.time()
        if lost.is_set(): return say(f"stops before customer {at + 1:,}")
        if not hundred(at): return say("stops")
        at += 100; sleep(1 - (time.time() - began) * speed)     # one hundred in each second
    db.run("UPDATE jobs SET done = true WHERE month = $1 AND number <= $2::int", MONTH, number or 2**31 - 1)
    say(f"done, {made:,} invoices made here")


time.sleep(max(0, start - time.time()))                         # the timer: two o'clock. The clocks of three servers are never equal
sleep({"one": 0, "two": .3}.get(ME, .6)); waits = False
while not take():
    if time.time() > start + 150 / speed: sys.exit(say("no lock for 150 seconds, gives up"))
    if not waits: waits = True; say("the lock is taken, asks again each second")
    sleep(1)
if "nolock" not in DO: say("has the lock" + (f", mark {mark}" if "mark" in DO else "") + (f", number {number}" if number else ""))
if "helper" in DO: threading.Thread(target=helper, daemon=True).start()
try: work()
except Exception as e: say(f"error: {e}")
finally: give_back()
