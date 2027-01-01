#!/usr/bin/env bash
# A real cut in one direction: the kernel of the server throws away each packet that goes to the phone. Packets of the phone still come in.
# iptables comes from the image kindest/node, which was on this Mac.  bash cut.sh > cut.log 2>&1
cd "$(dirname "$0")"; source lib.sh; up
S=$(dc ps -q server); PH=$(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$(dc ps -q phone)")
ipt() { docker run --rm --network container:$S --cap-add NET_ADMIN --entrypoint iptables kindest/node:v1.37.0 "$@"; }
cat > "${TMPDIR:-/tmp}/open.py" <<'P'
import fcntl, json, os, socket, struct, termios, time
body = json.dumps({"account": "frank", "to": "taxi 88", "amount": 40})
request = f"POST /pay HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode()
s = socket.create_connection(("server", 8080)); s.settimeout(3); print("phone: the connection is open"); open("/tmp/open", "w").close()
while not os.path.exists("/tmp/cut"): time.sleep(.05)
s.sendall(request); time.sleep(1); print("phone: sent", len(request), "bytes, without a receipt:", struct.unpack("i", fcntl.ioctl(s, termios.TIOCOUTQ, b"\0" * 4))[0])
try: print("phone: answer", s.recv(1000))
except TimeoutError: print("phone: no answer after 4 seconds")
t = time.time()
try: socket.create_connection(("server", 8080), 3); print("phone: a new connection works")
except OSError as e: print(f"phone: a new connection does not open ({e}, {time.time() - t:.0f} s)")
P
say "1 the connection is open, then the way back is cut, then the phone sends"
mark; dc exec -T phone sh -c "cat > /tmp/open.py; rm -f /tmp/cut /tmp/open" < "${TMPDIR:-/tmp}/open.py"; dc exec -T phone python -u /tmp/open.py & sleep 2
ipt -A OUTPUT -d $PH -j DROP; dc exec -T phone touch /tmp/cut; wait; table; slog
ipt -L OUTPUT -v -n | sed 's/^/kernel of the server: /'; ipt -F OUTPUT
say "2 the way back works again"
sleep 1; dc exec -T phone python receipt.py; table
echo; echo "== end of cut.sh"
