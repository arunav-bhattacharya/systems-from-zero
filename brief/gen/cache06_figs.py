"""The six figures of the page cache-06. The numbers are from brief/runs/cache-06 (demos.log, measure.log, lock.log)."""
from fig2 import bars, figure, flow, sequence

W0 = [(("Phones", "5,000 phones"), ("tap at eight", "tap at eight"), "peach"), (("Four servers", "Four servers"), ("run the program", "run the program"), "sky"),
      (("Redis: a copy", "Redis: a copy"), ("about 1 ms", "about 1 ms"), "acc"), (("Database", "Database"), ("200 ms", "200 ms, 100 at a time"), "butter")]
L0 = "The way of a request: 5,000 phones, four servers, Redis with a copy that answers in about 1 millisecond, and the database that needs 200 milliseconds and answers 100 questions at a time."
WAY = figure("A server asks Redis first, and the database only if the copy is gone", "The way of a request, with the time of each place.", flow(L0, W0), flow(L0, W0, wide=False),
             "Redis never asks the database. The server asks both, one after the other.")


def aside(wide):
    return sequence("Sequence with three parties. The server sends GET concert:7 to Redis and gets nil. It asks the database and gets the page after 200 ms. It sends SET with an end of 3,600 seconds to Redis. The next GET gets the page from Redis in about 1 ms.",
        [(("Server", "Server"), "sky"), (("Redis", "Redis"), "lilac"), (("Database", "DB"), "butter")],
        [("call", 0, 1, ("GET concert:7", "GET")), ("reply", 1, 0, ("nil: a miss", "nil: miss")), ("call", 0, 2, ("SELECT ...", "SELECT")), ("reply", 2, 0, ("the page, after 200 ms", "page, 200 ms")),
         ("call", 0, 1, ("SET concert:7 page EX 3600", "SET EX 3600")), ("call", 0, 1, ("GET concert:7", "GET")), ("reply*", 1, 0, ("the page, about 1 ms: a hit", "hit, 1 ms"))], wide=wide)


ASIDE = figure("Ask, load, put: only the first read needs the database", "Two reads of one page, from the top to the bottom.", aside(True), aside(False), "`PageDemo` on the test Mac: the first read took about 209 to 216 ms, and the others 0.3 to 2.1 ms.")


def late(wide):
    return sequence("Sequence with four parties. Request 1 and request 2 both ask Redis and get nil. Request 1 asks the database, gets the page and puts it into Redis. Request 2 waits for a connection, asks the database too, and does not ask Redis again.",
        [(("Request 1", "No. 1"), "sky"), (("Request 2", "No. 2"), "sky"), (("Redis", "Redis"), "lilac"), (("Database", "DB"), "butter")],
        [("call", 0, 2, ("GET: nil", "GET: nil")), ("call", 1, 2, ("GET: nil", "GET: nil")), ("call", 0, 3, ("SELECT ...", "SELECT")), ("reply", 3, 0, ("the page", "page")),
         ("call", 0, 2, ("SET the page", "SET")), ("note", 1, ("waits for a connection", "waits"), "stone"), ("call*", 1, 3, ("SELECT ..., the same again", "again"))], wide=wide)


LATE = figure("Request 2 looked too early, and it does not look again", "Two of the 5,000 requests, from the top to the bottom.", late(True), late(False), "The order of the steps. The copy is in Redis when request 2 asks the database, but request 2 does not know it.")

R3 = [("no protection", 10.31, "10.3 s", "peach"), ("a list in each server", 0.27, "0.27 s", "mint"), ("a list and a lock", 0.30, "0.30 s", "mint")]
L3 = "Bar chart of the slowest answer for 5,000 phones: 10.3 seconds with no protection, 0.27 seconds with a list in each server, 0.30 seconds with a list and a lock in Redis."
WAIT = figure("The large step is from 5,000 questions to 4", "Time of the slowest of 5,000 phones, with four servers.", bars(R3, 10.31, L3, 1), bars(R3, 10.31, L3, 1, wide=False),
              "The middle one of five runs on the test Mac. The questions to the database: 5,000, then 4, then 1.")


def lock(wide):
    return sequence("Sequence with four parties. Server 3 sends SET lock NX PX 5000 to Redis and gets OK. Server 1 sends the same and gets nil. Server 3 loads the page from the database and puts it into Redis. Server 1 looks into Redis every 50 ms and gets the page, with no question to the database.",
        [(("Server 3", "Srv 3"), "sky"), (("Server 1", "Srv 1"), "sky"), (("Redis", "Redis"), "lilac"), (("Database", "DB"), "butter")],
        [("call", 0, 2, ("SET lock NX PX 5000", "SET lock NX")), ("reply", 2, 0, ("OK: you load", "OK")), ("call", 1, 2, ("SET lock NX PX 5000", "SET lock NX")), ("reply", 2, 1, ("nil: wait", "nil")),
         ("call", 0, 3, ("SELECT ...", "SELECT")), ("reply", 3, 0, ("the page", "page")), ("call", 0, 2, ("SET the page", "SET page")), ("call", 1, 2, ("GET every 50 ms", "GET")),
         ("reply*", 2, 1, ("the page, with no question", "page"))], wide=wide)


LOCK = figure("One server loads, and the others wait for Redis", "Two of the four servers, from the top to the bottom.", lock(True), lock(False), "Not in the drawing: server 3 looks for the page again before it asks the database. `SaleDemo` with `lock`: 1 question to the database in each of five runs with 5,000 phones.")

SAME = ("same end: minute 60", 10000, "10,000", "peach")


def spread(most, least):
    r = [SAME, ("random end: most", most, f"{most}", "acc"), ("random end: fewest", least, f"{least}", "mint")]
    lab = f"Bar chart of entries that end in one minute: 10,000 with the same end, at most {most} and at least {least} with a random end."
    return figure("A random part cuts the worst minute from 10,000 to less than 900", "How many of 10,000 entries end in one minute.", bars(r, 10000, lab, 1), bars(r, 10000, lab, 1, wide=False),
                  "From the box of this part: a random end between 3,240 and 3,959 seconds.")
