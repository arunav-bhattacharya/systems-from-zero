"""The app on the phone. It makes one key for one bill, and saves it before the first try.  python app.py BILL TO AMOUNT"""
import json, pathlib, sys, time, uuid
from ask import ask
bill, to, amount = sys.argv[1], sys.argv[2], int(sys.argv[3])
file = pathlib.Path(f"/tmp/{bill}.json")                     # the memory of the phone: it stays when the app is closed
if file.exists(): key = json.loads(file.read_text())["key"]; print("the key was saved before:", key)
else:
    key = uuid.uuid4().hex[:4]                               # short for the lab. Take the full value in real life
    file.write_text(json.dumps({"key": key})); print("new key, saved:", key)
for wait in (1, 2, 4, 0):
    said = ask("http://net:8080/pay", {"key": key, "account": "frank", "to": to, "amount": amount}, limit=2)
    if said: print("the screen says:", said); break
    if wait: print("no answer. The screen says: We check your payment."); time.sleep(wait)
else: print("no answer. The screen says: We do not know it yet. We send you a message.")
