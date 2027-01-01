"""The network between two computers, as a program: it passes requests and answers on, or it breaks them. python net.py server
The file /tmp/mode says what it does now: good, lose-request, slow-request, lose-answer, slow-answer, two-copies, or a number: so many of 100 messages get lost."""
import pathlib, random, socket, sys, threading, time
TO, MODE = sys.argv[1], pathlib.Path("/tmp/mode"); MODE.write_text("good")
SLOW = 5
way, back, lock = random.Random(1), random.Random(2), threading.Lock()      # the same losses in each run


def all_of(s):
    """One full request: the head, and as many bytes as it says."""
    data = b""
    while b"\r\n\r\n" not in data:
        if not (x := s.recv(65536)): return b""
        data += x
    head, body = data.split(b"\r\n\r\n", 1)
    size = next((int(l.split(b":")[1]) for l in head.split(b"\r\n") if l.lower().startswith(b"content-length")), 0)
    while len(body) < size: body += s.recv(65536)
    return head + b"\r\n\r\n" + body


def to_server(request):
    try:
        with socket.create_connection((TO, 8080)) as s:
            s.sendall(request); answer = b""
            while x := s.recv(65536): answer += x
            return answer
    except OSError: return b""


def lost(dice, mode):
    with lock: return mode.isdigit() and dice.random() < int(mode) / 100


def one(client):
    request = all_of(client); mode = MODE.read_text().strip()
    if not request: return client.close()
    if mode == "lose-request" or lost(way, mode): return wait(client)
    if mode == "slow-request": time.sleep(SLOW)
    if mode == "two-copies": to_server(request)
    answer = to_server(request)
    if not answer or mode == "lose-answer" or lost(back, mode): return wait(client)
    if mode == "slow-answer": time.sleep(SLOW)
    try: client.sendall(answer)
    except OSError: pass                                                    # the phone gave up already
    client.close()


def wait(client):
    """A lost message: nothing comes, until the phone gives up."""
    try: client.recv(1)
    except OSError: pass
    client.close()


with socket.create_server(("", 8080), backlog=512) as door:
    while True: threading.Thread(target=one, args=(door.accept()[0],), daemon=True).start()
