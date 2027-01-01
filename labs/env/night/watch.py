"""Who has the lock? It looks often, and prints a line for each change, also when the limit is new.  python watch.py SECONDS"""
import sys, time
from pg import Db
from red import Redis
redis, db = Redis(), Db()
start, speed = (float(x) for x in db.run("SELECT extract(epoch FROM start), speed FROM night")[0])
old, left, end = "?", 0, start + float(sys.argv[1]) / speed
while time.time() < end:
    who = redis.run("GET", "lock:invoices"); ms = redis.run("PTTL", "lock:invoices") * speed
    s = 7200 + (time.time() - start) * speed; now = f"{int(s // 3600):02}:{int(s // 60 % 60):02}:{int(s % 60):02}"
    if s >= 7200 and (who != old or ms > left + 1000):
        print(now, "lock:", "nobody" if who is None else f"{who}, {'no limit' if ms < 0 else f'{round(ms / 1000)} s left'}")
        old = who
    if who == old: left = ms
    time.sleep(.2 / speed)
