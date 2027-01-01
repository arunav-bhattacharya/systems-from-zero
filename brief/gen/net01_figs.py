"""The four figures of the page net-01. Each number is from brief/runs/net-01/film.log."""
from fig2 import Svg, bars, sequence, figure

def frame_wide():
    s = Svg(700, 150, "Anatomy of the 156-byte frame: an Ethernet header of 14 bytes with type 0x0800, an IPv4 header of "
                      "20 bytes with protocol 6, a TCP header of 32 bytes with destination port 80, and the 90 bytes of the request.")
    s.text(350, 18, "one frame, 156 bytes, as tcpdump captured it", "cap mute")
    x = 10
    for t, sub, hue, w, a in [("Ethernet", "14 bytes", "stone", 125, "type 0x0800"), ("IPv4", "20 bytes", "lilac", 125, "protocol 6"),
                              ("TCP", "32 bytes", "mint", 150, "port 80"), ("Request", "90 bytes", "acc", 250, "the request")]:
        s.card(x, 32, w, 54, t, hue, sub=sub)
        s.text(x + w / 2, 112, a, "lbl")
        s.text(x + w / 2, 132, "names the inside" if a != "the request" else "what the server reads", "cap sm mute")
        x += w + 10
    return s.svg()


def frame_phone():
    s = Svg(340, 270, "Anatomy of the 156-byte frame: Ethernet 14 bytes with type 0x0800, IPv4 20 bytes with protocol 6, "
                      "TCP 32 bytes with port 80, and the 90 bytes of the request.")
    s.text(170, 16, "one frame, 156 bytes", "cap mute")
    for i, (t, sub, hue, a) in enumerate([("Ethernet", "14 bytes", "stone", "type 0x0800"), ("IPv4", "20 bytes", "lilac", "protocol 6"),
                                          ("TCP", "32 bytes", "mint", "port 80"), ("Request", "90 bytes", "acc", "the request")]):
        y = 28 + i * 60
        s.card(40, y, 150, 50, t, hue, sub=sub)
        s.text(206, y + 30, a, "lbl", "start")
    return s.svg()



FRAME = figure(
    "Three headers and the request make one packet of 156 bytes",
    "The packet of the ticket, from the first byte on the cable to the last. Under each header: the field that names the thing inside it.",
    frame_wide(), frame_phone(),
    "Caught with tcpdump on the phone of the small network: `length 156`, and the text starts at byte 66. The TCP header has 12 bytes of time marks.")

ROWS = [("call", 0, 1, ("which number has this name?", "name?")), ("reply", 1, 0, "10.10.2.20"),
        ("call", 0, 1, ("hello (SYN)", "SYN")), ("reply", 1, 0, ("hello (SYN-ACK)", "SYN-ACK")),
        ("call", 0, 1, ("agree on a key", "key?")), ("reply", 1, 0, ("key and certificate", "key")),
        ("call*", 0, 1, ("GET /ticket", "GET")), ("reply", 1, 0, ("the ticket", "ticket"))]
SEQ = ("Sequence with two parties, the phone and the server. Four times, the phone sends a message and waits for the answer: the name, the connection, "
       "the key, and at last the request for the ticket.")
TRIPS = figure(
    "The request is only trip number four",
    "The messages of one click on a new connection, from the top to the bottom.",
    sequence(SEQ, [("Phone", "sky"), ("Server", "mint")], ROWS), sequence(SEQ, [("Phone", "sky"), ("Server", "mint")], ROWS, wide=False),
    "Each pair of arrows is one round trip. In the small network, the names and the tickets are on the same server.")

T = [("Name", 502, "502 ms", "stone"), ("Connection", 501, "501 ms", "stone"), ("Key", 506, "506 ms", "stone"), ("Request, answer", 521, "521 ms", "sky")]
LT = "Bar chart of the four steps of one request: name 502 ms, connection 501 ms, key 506 ms, request and answer 521 ms."
TIMES = figure(
    "Each of the four steps needs one round trip of 500 ms",
    "The time of each step of one request over the long way, in ms.",
    bars(T, 521, LT, 3), bars(T, 521, LT, 3, wide=False),
    "From `curl -w` in the small network, with a round trip of 500 ms. Each step is the difference of two numbers of the output. The server worked 20 ms.")

U = [("New connection", 2027, "2,027 ms", "stone"), ("Open connection", 521, "521 ms", "mint")]
LU = "Bar chart: the first request on a new connection needs 2,027 ms, and the second one on the same connection needs 521 ms."
REUSE = figure(
    "On an open connection, the same request needs 521 ms and not 2,027 ms",
    "Two requests in one curl, with a round trip of 500 ms.",
    bars(U, 2027, LU, 1), bars(U, 2027, LU, 1, wide=False),
    "From `curl -w` with two addresses in one command. The second request had zero for the name, the connection and the key.")
