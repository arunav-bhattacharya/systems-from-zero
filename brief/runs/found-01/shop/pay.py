"""The payment program: it writes the line, then it sends a message to the page program. Three tries in one second, and then it gives up.  python pay.py FOLDER KEY SHOP DOLLARS [stop]
stop: the program ends after the line, and before the message (os._exit, as in a crash)."""
import os, pathlib, sys, time, urllib.request
F, line = pathlib.Path(sys.argv[1]), " ".join(sys.argv[2:5])
news = "a new line" if os.environ.get("NEWS") else line      # what the message says: the payment, or only that the file has a new line
def tell(x): print("payment program:", x, flush=True)
with open(F / "payments.txt", "a") as f: f.write(line + "\n")
tell(f"{line}, line written")
if sys.argv[5:] == ["stop"]: tell("stops here"); os._exit(1)
for i in (1, 2, 3):
    try: urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8461/", news.encode()), timeout=0.5).read(); break
    except OSError: tell(f"message: {news}: no answer, try {i}"); time.sleep(0.33)
else: tell("WARNING: message not sent, given up")
tell("the customer sees: done")
