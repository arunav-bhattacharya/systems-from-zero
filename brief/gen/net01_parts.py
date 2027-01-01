"""The seven parts of lesson net-01: one part for each chapter of the film (videos/films/net-01), with Tom, the ticket of Ivo and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """The log of the server says 20 ms, and the phone waits 2,029 ms. Both are true, because they measure two different things:

| Where you measure | What it sees | Here |
|---|---|---|
| In the server | The work on the request | 20 ms |
| At the phone | The work and the way | 2,029 ms |

So do not ask only how quick the server is. Ask what the user feels, and measure there. The difference, about two seconds, is the subject of this lesson.

The boxes use a small copy of the network on your computer. Docker starts three computers: `client` is the name of the phone here, `server` has the tickets and the names, and `router` stands between them. One command makes the way long. Then the router holds each packet of the phone for 500 ms. This number is our example for a weak signal.

One warning for your own measurements: the first request after a start is often slower than the next ones. So measure at least three times, as the box does.

Next action: start the network, and measure one ticket at both ends."""

P1 = """A request needs two numbers before it can leave: the IP address of the computer, and the port of the program.

People use names, such as `tickets.cityline.test`. The network sends only to numbers. DNS is the system that gives the number for a name. The phone asks a name server, and it gets `10.10.2.20`. A name server can be any computer that the phone knows by its number. In our small network, it runs on the same computer as the tickets.

The phone keeps the answer, and the answer itself says how long: here 300 seconds. Until then, the next lookup does not need the network. curl is a new program each time, so in our box it asks again.

The IP address leads to one computer, and many programs work there. Each program that waits for requests has a port on this computer:

| Port | Program |
|---|---|
| 53 | DNS |
| 80 | Web server, text that each router can read |
| 443 | Web server with encryption (HTTPS) |
| 5432 | PostgreSQL |

The phone has a port too, because the answer must find the right program on the phone. The system picks a free one for each connection. In our run it was 57274. So one connection is known by four numbers: two IP addresses and two ports.

Next action: ask for two names, and look at the two ports of one connection."""

P2 = """A message goes out in packets, and each packet goes from cable to cable. The IP address names the end of the way. The MAC address names only the next card.

Each network has a limit for the size of a packet. On most cables it is 1,500 bytes. Two headers of 20 bytes are inside this limit, so 1,460 bytes are left for the text. When the packets also carry a time mark of 12 bytes, as in our run, 1,448 are left.

The phone compares the IP address of the server with its own network. The server is not in it. So the phone sends the packet to a router that it knows:

```text
10.10.2.20 via 10.10.1.2 dev eth0 src 10.10.1.10
```

Read it so: to reach 10.10.2.20, give the packet to 10.10.1.2. The phone needs the MAC address of this router, and it asks for it on the cable. The system keeps the answer in a table, the neighbour table:

```text
10.10.1.2 dev eth0 lladdr 52:2a:18:df:58:8c REACHABLE
```

So two addresses in one packet point to two different computers. The IP address is that of the server. The MAC address is that of the router. This surprises most people when they see it for the first time.

Next action: ask your phone for the way and for the MAC address of the router."""

P3 = """Each layer puts its header in front of the text. The 90 bytes of the request leave the phone as 156 bytes.

| Layer | Bytes | Addresses | Names the thing inside |
|---|---|---|---|
| Ethernet, one cable | 14 | MAC of the phone, MAC of the router | `0x0800`: an IP packet |
| IP, the full way | 20 | 10.10.1.10 to 10.10.2.20 | `6`: TCP |
| TCP, the program | 32 | port 57280 to port 80 | the port |
| HTTP, the request | 90 | the name of the server | |

The receiver opens the headers from the outside to the inside. Each header has one field that names the thing inside it, so the receiver never guesses.

Books number these layers. L2 is the cable, L3 is IP, L4 is TCP, and L7 is the request. A load balancer is a computer that shares the requests among many servers. One that works at L4 sees addresses and ports only. One that works at L7 reads the request.

Now the router. Tom caught the same packet on the phone and on the server:

```text
phone:   92:04:2f:66:5a:55 > 52:2a:18:df:58:8c, ttl 64, id 23873, 10.10.1.10.57280 > 10.10.2.20.80
server:  c2:84:ea:a0:fa:1c > a2:fd:db:2d:5e:ed, ttl 63, id 23873, 10.10.1.10.57280 > 10.10.2.20.80
```

The MAC addresses are new, and the TTL is one lower. TTL means time to live: the number of routers that the packet can still pass. At zero, a router deletes the packet, so it cannot go in a circle forever.

The router also writes a new checksum for the IP header. The IP addresses, the ports and the text are the same. Some routers also change addresses on purpose. This is NAT, and it has a lesson of its own.

Next action: catch the packet on both sides of the router, and find the three differences."""

P4 = """Before the request can leave, the phone makes three round trips. Each one has a reason.

1. The name (DNS). The network cannot send to a name.
2. The connection (TCP). Packets can get lost or come in the wrong order. So TCP gives each byte a number, and the other side says which bytes it has. Both sides first agree on the number where they start. The phone sends a SYN, the server answers with a SYN-ACK, and this is one round trip.
3. The key (TLS). Each router can read the text of a packet. So both sides agree on a secret key. They never send the key itself: each side sends one open number, and both calculate the same key. The phone also checks the certificate of the server. The certificate proves that the server owns the name. With TLS 1.3 this is one round trip, and the older TLS 1.2 needs two.

The third message of TCP, an ACK, goes out together with the next step. So it costs no extra trip.

A round trip has a lower limit, and no better server can change it. Light in a glass cable needs about 5 ms for 1,000 km. So a server that is 6,000 km away costs at least 60 ms for each round trip. The signal of a phone, the routers and the queues on the way come on top. This is arithmetic, and we did not measure it.

Next action: measure one round trip without and with the long way."""

P5 = """`curl -w` prints the time of each step. Each number counts from the start, so subtract the number before it.

```text
name 0.501606  connection 1.002381  key 1.508075  answer 2.029117
```

| Step | Sum | Time |
|---|---|---|
| Name | 0.502 | 502 ms |
| Connection | 1.002 − 0.502 | 501 ms |
| Key | 1.508 − 1.002 | 506 ms |
| Request, work and answer | 2.029 − 1.508 | 521 ms |

Three steps are one round trip and nearly no work. The last step is one round trip and the 20 ms of the server. So the formula for a new connection is short:

```text
time = 4 x round trip + work
     = 4 x 500 + 20 = 2,020 ms
```

If the phone still knows the name from an earlier click, the first trip is not necessary, and three are left.

With a round trip of 11 ms, as in the office, the same formula gives 64 ms. Our three runs there gave 69 to 85 ms, because the encryption also needs some work. This is why the fault stays hidden: nobody complains about 69 ms.

The times tell you where to look. The second step is one round trip and nothing else, so it shows the way. Subtract one round trip from the last step, and the rest is the work of the server. Here it is 521 − 501 = 20 ms.

Next action: run the box, and subtract the numbers yourself."""

P6 = """Keep the connection open, and the next request needs only one round trip. Two requests in one curl show it:

```text
name 0.501284  connection 1.001956  key 1.505802  answer 2.026600
name 0.000015  connection 0.000000  key 0.000000  answer 0.521036
```

The second request found an open connection, so it paid for no name, no connection and no key. HTTP/1.1 keeps a connection open if nobody asks to close it. This is keep-alive.

In your code, one object holds the open connections. It has the name HTTP client, as the part of a program that asks a server, and its store of connections is a connection pool. So the fault of the app has a simple form. It makes a new client for each click, and each new client has an empty pool.

Two more rules help on a long way:

1. Connect early. When Ivo opens the page, the app already knows that he can press the button. So it can connect while he reads.
2. Ask for more in one trip. Ten small requests one after the other need ten round trips.

An open connection is not free. Both sides keep memory for it, and a router or the server closes it after some quiet time. So the client must be ready to connect again.

| Do | Because |
|---|---|
| Measure at the phone | The log of the server does not see the way |
| One client for the full app | It keeps its connections open |
| Connect before the click | Only one trip is left after it |
| Test with a long way | In the office, four trips are only 44 ms |

Next action: compare the two lines, and then run the same curl against a page of your own."""

ANALOGY = ("You call a shop to ask one question. First you look for its number (DNS), you dial and say hello (TCP), and you agree on a secret language (TLS). "
           "If you end the call, the next question needs all of this again. If you stay on the line, you only ask.\n\nThe picture stops here. On the telephone, one line goes to one person. "
           "In a network, each packet goes its own way from router to router.")


def sections(figs, tries, refs):
    return [
        {"h": "Twenty milliseconds, two seconds", "q": "Why does Ivo wait two seconds when the server needs 20 ms?", "next": "What must a request know before it can leave?",
         "steps": [1, 4], "body": P0, "no_figure": "Two places with their numbers are a table. The film shows the log and the telephone.", "try": tries["start"], "box": "analogy"},
        {"h": "A name, a number, a port", "q": "What must a request know before it can leave?", "next": "Who carries the packet to the server?",
         "steps": [5, 6], "still": "6.96", "body": P1, "no_figure": "Ports and their programs are a table. The film shows the name server.", "refs": refs["dns"], "try": tries["name"]},
        {"h": "From cable to cable", "q": "Who carries the packet to the server?", "next": "What is in the packet, and what does a router change?",
         "steps": [7, 9], "still": "9.96", "body": P2, "no_figure": "Two lines of output show the way and the next card. The film shows the cables.", "refs": refs["ip"], "try": tries["way"]},
        {"h": "156 bytes on the cable", "q": "What is in the packet, and what does a router change?", "next": "Why does one click need so many trips?",
         "steps": [10, 11], "still": "10.96", "body": P3, "figure": figs["frame"], "refs": refs["tcpdump"], "try": tries["frame"]},
        {"h": "Three trips before the request", "q": "Why does one click need so many trips?", "next": "Where do the two seconds go?",
         "steps": [12, 14], "still": "14.96", "body": P4, "figure": figs["trips"], "refs": refs["tcp"], "try": tries["ping"]},
        {"h": "Count the trips", "q": "Where do the two seconds go?", "next": "How does the app save three of the four trips?",
         "steps": [15, 16], "still": "16.96", "body": P5, "figure": figs["times"], "refs": refs["curl"], "try": tries["curl"], "box": "world"},
        {"h": "Keep the connection", "q": "How does the app save three of the four trips?", "next": "Read a packet by hand",
         "steps": [17, 22], "still": "17.96", "body": P6, "figure": figs["reuse"], "try": tries["reuse"], "box": "mistake"},
    ]
