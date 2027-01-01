"""Send a request directly to the server, and ask the own kernel: how many bytes have no receipt yet?"""
import fcntl, json, socket, struct, termios
body = json.dumps({"account": "frank", "to": "taxi 88", "amount": 40})
request = f"POST /pay HTTP/1.0\r\nContent-Length: {len(body)}\r\n\r\n{body}".encode()
s = socket.create_connection(("server", 8080)); s.settimeout(2)
s.sendall(request); print("sent:", len(request), "bytes")
import time; time.sleep(.2)
print("without a receipt:", struct.unpack("i", fcntl.ioctl(s, termios.TIOCOUTQ, b"\0" * 4))[0], "bytes")
try: print("answer:", s.recv(1000).decode().split("\r\n\r\n")[-1].strip() or "the other side closed the connection")
except TimeoutError: print("answer: none after 2 seconds")
except OSError as e: print("answer: none,", e.strerror)
