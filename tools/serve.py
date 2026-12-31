"""A local server for the preview, with byte ranges, so that a video can seek. serve.py FOLDER PORT

It answers as the worker of the site does (site/worker.js, site/filmjoin.js), but with whole films, and without the older videos of the GitHub release: NAME.voice.mp4 is the film with the
voice alone. It is no file. The server joins it from NAME.mp4, NAME.voice.bin and NAME.voice.json (audio/quiet.py of the plugin concept-video)."""
import http.server, json, os, re, sys


def plan_of(p):
    """The parts of NAME.voice.mp4 as [file, first byte, bytes], or None."""
    if not p.endswith(".voice.mp4") or os.path.isfile(p): return None
    stem = p[:-len(".voice.mp4")]
    film, own, js = stem + ".mp4", stem + ".voice.bin", stem + ".voice.json"
    if not all(os.path.isfile(x) for x in (film, own, js)): return None
    with open(js) as f: J = json.load(f)
    if J["film"] != os.path.getsize(film): return None      # the voice belongs to another film
    P = J["plan"]; out = [(own, 0, P[0])]; b = P[0]
    for i in range(1, len(P), 3):
        out.append((film, P[i], P[i + 1])); out.append((own, b, P[i + 2])); b += P[i + 2]
    return out


class H(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".m4a": "audio/mp4", ".mp4": "video/mp4", ".vtt": "text/vtt", ".webmanifest": "application/manifest+json"}

    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); self.send_header("Accept-Ranges", "bytes"); super().end_headers()

    def do_GET(self):
        p = self.translate_path(self.path); parts = plan_of(p)
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        if m and not (m[1] or m[2]): m = None
        if not parts and (not m or not os.path.isfile(p)): return super().do_GET()
        parts = parts or [(p, 0, os.path.getsize(p))]; n = sum(x[2] for x in parts)
        if not m: a, b = 0, n - 1
        elif m[1]: a, b = int(m[1]), min(int(m[2] or n - 1), n - 1)
        else: a, b = max(0, n - int(m[2])), n - 1      # bytes=-500: the last 500
        if a >= n or a > b:
            self.send_response(416); self.send_header("Content-Range", f"bytes */{n}"); self.send_header("Content-Length", "0"); return self.end_headers()
        self.send_response(206 if m else 200); self.send_header("Content-Type", self.guess_type(p))
        if m: self.send_header("Content-Range", f"bytes {a}-{b}/{n}")
        self.send_header("Content-Length", str(b - a + 1)); self.end_headers()
        at = 0
        try:
            for f, off, size in parts:
                x, y = max(a, at), min(b + 1, at + size)
                if x < y:
                    with open(f, "rb") as src:
                        src.seek(off + x - at); left = y - x
                        while left > 0:
                            d = src.read(min(65536, left))
                            if not d: return
                            self.wfile.write(d); left -= len(d)
                at += size
        except (BrokenPipeError, ConnectionResetError): return

    def log_message(self, *a): pass

    def handle(self):      # a browser that jumps in a film closes its connections: this is no fault
        try: super().handle()
        except (BrokenPipeError, ConnectionResetError): pass


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    os.chdir(sys.argv[1]); http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[2])), H).serve_forever()
