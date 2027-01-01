"""The page program: it keeps the sum of each shop for the page "Sales today".  python page.py adds|reads FOLDER [SECONDS]
  adds   the version of the opening: a message brings the amount, and the program adds it
  reads  the repaired version: it reads all lines after the last one that it has. A message only says "a new line", and it also looks each SECONDS
The sums are saved in FOLDER/sales.json with one write (a new file, and then its name changes), so a new start goes on with them."""
import http.server, json, os, pathlib, sys, threading, time
HOW, F = sys.argv[1], pathlib.Path(sys.argv[2]); EACH = float(sys.argv[3]) if len(sys.argv) > 3 else 0
RECORD, SAVED, lock = F / "payments.txt", F / "sales.json", threading.Lock()
me = json.loads(SAVED.read_text()) if SAVED.exists() else {"sums": {}, "up_to": 0, "place": 0}
def tell(x): print("page program:", x, flush=True)
def save(): t = F / "sales.new"; t.write_text(json.dumps(me)); os.replace(t, SAVED)
def add(shop, dollars): me["sums"][shop] = me["sums"].get(shop, 0) + int(dollars)
def read(why):
    with lock:
        with open(RECORD, "rb") as f: f.seek(me["place"]); new = f.read()
        new = new[:new.rfind(b"\n") + 1]                 # only full lines
        for l in new.decode().splitlines():
            key, shop, dollars = l.split(" "); add(shop, dollars); me["up_to"] += 1
            tell(f"{why}: line {me['up_to']}, {l}, sum {me['sums'][shop]}")
        if new: me["place"] += len(new); save()
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def answer(self, t): self.send_response(200); self.end_headers(); self.wfile.write(t.encode())
    def do_GET(self): self.answer(str(me["sums"].get(self.path[1:], 0)))
    def do_POST(self):
        text = self.rfile.read(int(self.headers["Content-Length"])).decode()
        if HOW == "adds":
            with lock: key, shop, d = text.split(" "); add(shop, d); save(); tell(f"message {text}, sum {me['sums'][shop]}")
        else: read("message")
        self.answer("ok")
def clock():
    while True: time.sleep(EACH); read("clock")
tell(f"starts ({HOW}), adam {me['sums'].get('adam', 0)}")
if HOW == "reads": read("start")
if EACH: threading.Thread(target=clock, daemon=True).start()
http.server.ThreadingHTTPServer(("127.0.0.1", 8461), H).serve_forever()
