"""50 payments in each second, for 20 seconds, and nobody gives up. Then: how many answers came later than a limit?"""
import threading, time
from ask import ask
took = []
def one():
    t = time.time(); a = ask("http://server:8080/pay", {"account": "test", "to": "limit", "amount": 1}, limit=30); took.append((time.time() - t, a))
ask("http://server:8080/quiet", {"on": True}, 5); start = time.time(); all_ = []
for i in range(1000):
    time.sleep(max(0, start + i / 50 - time.time())); all_.append(threading.Thread(target=one)); all_[-1].start()
for t in all_: t.join()
ask("http://server:8080/quiet", {"on": False}, 5)
times = sorted(t for t, a in took); good = sum((a or "").startswith("paid") for t, a in took)
print(f"1,000 requests, {good:,} good answers. In the middle: {times[500] * 1000:.0f} ms. The slowest: {times[-1]:.1f} s")
for limit in (.5, 1, 2, 3, 5): print(f"limit {limit:3} s: {sum(t > limit for t in times):3} good answers come later")
