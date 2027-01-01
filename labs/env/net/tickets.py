#!/usr/bin/env python3
"""The ticket server of lesson net-01: HTTP on port 80 and HTTPS on port 443, in plain Python.
Each ticket needs 20 ms of work, and the server writes this time into its log. Started by env/net/cityline.sh."""
import http.server, ssl, sys, threading, time


class Ticket(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"      # keeps the connection open for the next request
    wbufsize = -1                      # one answer = one write
    disable_nagle_algorithm = True

    def do_GET(self):
        start = time.perf_counter()
        time.sleep(0.0195)
        body = b"ticket 4711: platform 3\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
        print(f"{time.strftime('%H:%M:%S')} {self.path} 200 {round((time.perf_counter() - start) * 1000)} ms", flush=True)

    def log_request(self, *args):
        pass


def serve(port, context=None):
    server = http.server.ThreadingHTTPServer(("0.0.0.0", port), Ticket)
    if context:
        server.socket = context.wrap_socket(server.socket, server_side=True, do_handshake_on_connect=False)
    server.serve_forever()


tls = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
tls.load_cert_chain(sys.argv[1], sys.argv[2])
threading.Thread(target=serve, args=(80,), daemon=True).start()
serve(443, tls)
