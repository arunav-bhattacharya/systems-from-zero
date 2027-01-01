"""The web part of the two servers: one request, one answer, one line in the log for each."""
import json, queue, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pg import Db

quiet = False
def log(text):
    if not quiet: print(time.strftime("%H:%M:%S"), text)


def serve(database, answer):
    free = queue.LifoQueue()                                 # 20 connections to the database, and each request borrows one
    for _ in range(20): free.put(None)
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            r = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            db = free.get()
            try: db = db or Db(database); code, text = answer(db, self.path, r)
            except Exception as e: code, text, db = 500, f"error: {e}", None; log(text)
            finally: free.put(db)
            try: self.send_response(code); self.end_headers(); self.wfile.write((text + "\n").encode())
            except OSError: log("nobody takes the answer: the other side closed the connection")
        def log_message(self, *a): pass
    class Server(ThreadingHTTPServer): request_queue_size = 512; daemon_threads = True
    log("ready"); Server(("", 8080), Handler).serve_forever()
