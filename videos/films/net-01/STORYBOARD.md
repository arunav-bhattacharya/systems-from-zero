# The network: storyboard

**Claim:** Before a request leaves, a new connection needs three round trips: the name, the connection and the key. Keep the connection open, and only one trip is left.

**The idea:** Ivo waits two seconds for a ticket, and the log of the server says 20 ms. The telephone shows one time, in steps 3 and 4, that the things before the question are longer than the question. Then the film follows one request: name, port, packet, router, MAC address, header. After this it counts the round trips, measures them with curl, and keeps the connection open.

| Real thing | In the story |
|---|---|
| DNS, the name | Look for the number |
| TCP, the connection | Dial and say hello |
| TLS, the key | Agree on a secret language |
| Keep-alive | Stay on the line |

## Where the comparison stops

1. On the telephone, one line goes to one person. In a network, each packet goes its own way from router to router.
2. The network of the film is a small copy in Docker (labs/env/net/cityline.sh). Its router holds each packet for 500 ms, as an example for a weak signal. The outputs are real runs.
3. The count of four trips is for HTTPS with TLS 1.3 over TCP and a name that the phone does not know yet. Older TLS needs one trip more, and QUIC needs fewer.
4. The company, the names and the addresses are examples. Real way lengths and times are different.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | One click, four round trips |  | 41 s |
| 2 | Twenty milliseconds, two seconds |  | 29 s |
| 3 | One question by telephone |  | 27 s |
| 4 | Stay on the line |  | 22 s |
| 5 | From a name to a number |  | 33 s |
| 6 | Which program? |  | 28 s |
| 7 | Small pieces |  | 36 s |
| 8 | The way has more than one cable |  | 27 s |
| 9 | The number of a card |  | 29 s |
| 10 | 156 bytes on the cable |  | 36 s |
| 11 | What a router changes |  | 26 s |
| 12 | There and back |  | 33 s |
| 13 | The second trip: a connection |  | 26 s |
| 14 | The third trip: a key |  | 39 s |
| 15 | Count the trips |  | 32 s |
| 16 | Four times in one line |  | 27 s |
| 17 | The second request |  | 28 s |
| 18 | The repair |  | 30 s |
| 19 | The full way |  | 27 s |
| 20 | When is this important? |  | 25 s |
| 21 | Dos and don'ts |  | 34 s |
| 22 | Ivo again, and your turn |  | 22 s |

Total: about 10:55.

### 1. One click, four round trips

**Picture:** Ivo on a platform beside a train with open doors, his phone in his hand. The app Cityline: one ticket, a wheel that turns, two seconds, the train is gone. Behind the scene: three barriers in one line before a ticket window, each with its word: name, connection, key. All three are closed and clay. The window behind them has a green lamp: 20 ms. At the title the barriers stand open in green, and one line goes from the phone to the window.

1. Ivo is on a platform. He buys a ticket in the app, and his train is ready to leave.
2. The wheel turns for two seconds. The doors close, and the train goes without him.
3. In the office, the log of the server is green: each ticket needs only twenty milliseconds.
4. Nobody looks at the way between the phone and the server. So nobody repairs the app.
5. The cause: before the question leaves, the phone makes three other trips over the network.
6. The topic is the network: what happens between your click and the answer.
7. In this video, you follow one request, you read its addresses, and you see where the time goes.

### 2. Twenty milliseconds, two seconds

**Picture:** Tom, a round portrait. A message: on the platform, a ticket needs two seconds. The log of the server: four lines with 20 ms. Then his own measurement on the phone: 2,029 ms. A bar with a small green part, 20 ms, and a long part with a question mark.

1. Tom is a developer at Cityline, and his team builds this app.
2. A message comes in: on the platform, a ticket needs two seconds.
3. Tom opens the log of the server. Each line shows one ticket and its time.
4. Twenty milliseconds, each time. So the server is quick.
5. Then he measures on a phone, on the platform: two thousand and twenty-nine milliseconds.
6. So the time is lost between the phone and the server. But where?

### 3. One question by telephone

**Picture:** You at the left with a telephone, a small shop at the right. Four parts come one after the other on a line of time: look for the number, dial and say hello, agree on a secret language, ask. The last part is short and green.

1. Think of a shop. You want to ask it one question: when do you close today?
2. First, you look for its number.
3. Then you dial, and you wait until somebody says hello.
4. Then the two of you agree on a secret language, so nobody else understands you.
5. Only now you can ask, and the answer comes at once.
6. The question was short. The three things before it were long.

### 4. Stay on the line

**Picture:** The same line of time two times. Above: after the first question the line ends, and for the second question all four parts come again. Below: the line stays, and the second question is only the small green part.

1. Now you have a second question. But you ended the call after the first one.
2. So you do it all again: the number, the hello, the secret language.
3. It is better to stay on the line. Then you only ask.
4. The app of Ivo ends the call after each click. Now look at the same thing in the network.

### 5. From a name to a number

**Picture:** The phone with the name tickets.cityline.test. An arrow to the network bounces back: no name. Then a name server: a card with two lines, name and number. The terminal: getent, 10.10.2.20.

1. The app of Ivo knows only a name: the ticket server of Cityline.
2. But the network cannot send to a name. It can only send to a number.
3. This number is called the IP address. Each computer in a network has one.
4. So the phone asks another server first: which number has this name?
5. The answer is ten, ten, two, twenty. In this small network, each name has its own number.
6. The system that gives this answer is called DNS. And this is the first trip over the network.

### 6. Which program?

**Picture:** One computer as a house with three doors: 22, 80, 5432. Behind each door a program: remote login, web server, database. The request arrives at the house and does not know where to go. Then it goes to door 80.

1. The IP address leads to one computer. But many programs work on it.
2. One gives web pages, one is a database. Which one gets the request?
3. Each program that waits for requests has its own number on this computer. It is called a port.
4. Port eighty is for web pages. Port five thousand four hundred and thirty-two is PostgreSQL.
5. So an IP address and a port together lead to one program on one computer.

### 7. Small pieces

**Picture:** A cable. A long picture block fills it, and a small ticket waits behind it, clay. Then the picture is cut into ten pieces, and the ticket goes between two of them. One piece falls out, and only this piece comes again.

1. Ivo’s phone is not alone on the cable. Somebody else sends a large picture.
2. We say cable here, but the first part of the way can also be a radio signal.
3. If the picture goes as one long block, the ticket must wait behind it.
4. So each computer cuts a long message into small pieces. Such a piece is called a packet.
5. A picture of fourteen thousand four hundred bytes goes out as ten packets.
6. Now the ticket goes between two of them.
7. And if one packet is lost, the computer sends only this one again.

### 8. The way has more than one cable

**Picture:** The phone at the left, the server at the right, no common cable. Between them a computer with two network cards: router. The packet goes in at one side and out at the other.

1. The phone and the server have no common cable. So how does a packet get there?
2. Between them stands a computer that is a part of two networks.
3. It takes the packet from one side, and gives it to the other side.
4. Such a computer is called a router. On a real way through the internet, there can be ten or more.
5. Tom builds a small copy of the network, with one router.

### 9. The number of a card

**Picture:** The same way with four network cards: phone, two at the router, server. Each card has its own number. A table with two cables: IP address the same in both rows, MAC address new in each row.

1. The IP address names the end of the way. But on the first cable, the router must take the packet.
2. Each computer has a network card, and each card has a number of its own: the MAC address.
3. On the first cable, the packet carries the number of the router’s card.
4. On the second cable, it carries the number of the server’s card.
5. So the MAC address is new on each cable, and the IP address stays the same.

### 10. 156 bytes on the cable

**Picture:** The terminal with the request: four lines, 90 bytes. Then tcpdump: length 156. A long bar with four parts: MAC 14, IP 20, port 32, request 90. The sum 14 + 20 + 32 = 66.

1. Tom wants to see all this. With the program tcpdump, he looks at the packets on the cable.
2. The request for the ticket is a short text of ninety bytes. Here, one letter is one byte.
3. But on the cable, the packet has one hundred and fifty-six bytes. What are the other sixty-six?
4. In front of the text are three small blocks: the ports, the IP addresses and the MAC addresses.
5. Such a block is called a header. Thirty-two, twenty and fourteen bytes: together sixty-six.
6. The router reads only the headers that it needs. It does not need the ticket.

### 11. What a router changes

**Picture:** The same packet two times, before the router and behind it, as two columns with four rows: MAC from and to, IP, port, lives 64 and 63. The MAC row is marked as new, the others stay.

1. Tom looks at the same packet two times: before the router, and behind it.
2. The MAC addresses are new, because this is another cable.
3. The IP addresses, the ports and the text are the same.
4. One small number changed too: sixty-four before the router, and sixty-three behind it.
5. Each router takes one away. At zero, the packet is deleted, so it cannot go in a circle forever.

### 12. There and back

**Picture:** A line of time. The packet goes from the phone to the server, and the answer comes back. Both together get a mark: round trip. The terminal with ping: 501 ms. Two bars: office 11 ms, platform 501 ms.

1. Now the addresses are clear. So where do the two seconds go?
2. A packet needs time for the way to the server, and the answer needs time for the way back.
3. There and back together are one round trip. From now on, a trip always means there and back.
4. A small program measures it: it sends a short message, and waits for the answer.
5. From the office, a round trip to the server needs eleven milliseconds.
6. On the platform, the signal is weak. There, it needs five hundred and one.

### 13. The second trip: a connection

**Picture:** Packets 1, 2, 3 arrive as 3, 1, and 2 is lost. Then a small table: each byte has a number. Before the first byte: hello from the phone, hello from the server. Under it: one round trip.

1. Packets can get lost, and they can come in the wrong order.
2. So each byte gets a number, and the other side says which bytes it has.
3. But first, both sides must agree that they start to count.
4. The phone sends a hello, and the server sends a hello back. This is one round trip.
5. Now they have a connection. The rules for it are called TCP.

### 14. The third trip: a key

**Picture:** A router on the way opens the packet and reads: card 4242. Clay. Then two keys at both ends, and the same packet has only signs without meaning. The router shrugs. Under it: one more round trip.

1. One problem is left. Each router on the way can read the text in the packet.
2. When Ivo pays, the text has the number of his bank card.
3. So the phone and the server agree on a secret key. This costs one more round trip.
4. They never send the key itself, so no router on the way can read it.
5. With this key, they change the text, so that only the two of them can read it.
6. This is called encryption, and its rules in the network are called TLS.
7. And the encrypted request goes to another port: four hundred and forty-three, and not eighty.

### 15. Count the trips

**Picture:** Four blocks of 500 ms on a line: name, connection, key, request. At the end a thin green part: 20 ms of work. The sum below: 4 x 500 + 20 = 2,020. Then the same for the office: 4 x 11 + 20 = 64.

1. So count the trips of one click: the name, the connection, the key.
2. And only then the request itself. This is trip number four.
3. Four trips of five hundred milliseconds are two seconds. The work is only twenty milliseconds.
4. Tom measured almost the same time on the platform.
5. In the office, four trips are forty-four milliseconds. So nobody sees the problem at the desk.
6. The phone keeps the name for some minutes. So the next click can need one trip less, but not more.

### 16. Four times in one line

**Picture:** The terminal: curl with a format for the times, the output line: name 0.501606 connection 1.002381 key 1.508075 answer 2.029117. Under it the four blocks with the same numbers.

1. Tom does not guess. The program curl sends the same request, and it prints the times.
2. The name is there after half a second. The connection is there after one second.
3. The key is there after one and a half seconds, and the answer after two.
4. Each number counts from the start. So each step needs half a second more.
5. The work of the server is only in the last step.

### 17. The second request

**Picture:** The terminal: one curl with two requests. The first line as before. The second line: name 0, connection 0, key 0, answer 0.521036. Two bars: 2.03 s and 0.52 s.

1. Now Tom sends two requests with one command. The second one uses the same connection.
2. For the second one, the name needs no time. The connection is open, and the key is there.
3. The answer comes after zero point five two seconds: one trip, and the work.
4. A connection that stays open for the next request is called keep-alive.
5. It is the same as on the telephone: stay on the line, and only ask.

### 18. The repair

**Picture:** Two small pieces of code. Left, clay: for each click a new client. Right, green: one client for the app. Then a line of time: Ivo opens the page, the three trips go out while he reads, he presses, and only one trip is left.

1. Why does the app connect each time? One part of the app talks to the server: the client.
2. The app makes a new client for each click, and a new client has no open connection.
3. Tom changes this: one client for the full app, and it keeps its connection open.
4. And the client connects when Ivo opens the page, before he presses the button.
5. So the three trips go out while Ivo reads. After his click, only one trip is left.

### 19. The full way

**Picture:** One map: the name becomes an IP address, the packet with its three headers, the router, the server with its port. Under it the four trips with their words: DNS, TCP, TLS, request.

1. Look at the full way, with all the words.
2. DNS turns the name into an IP address. TCP makes the connection, and TLS makes the key.
3. Then the request goes out as a packet, with a header for the port, the IP and the MAC address.
4. Each router reads the IP address, and sends the packet to the next card.
5. And at the end, the port leads to the right program.

### 20. When is this important?

**Picture:** A table with three rows: phone or far away: count the trips first. Two programs in one building: a trip under 1 ms, look at the work. One request in an hour: no open connection helps.

1. You meet this in each app that talks to a server, and in each service that calls another one.
2. If the server is far away, or the signal is weak, count the trips first.
3. Between two servers in one building, a trip is under one millisecond. Look at the work first.
4. For one request in an hour, an open connection does not help. It closes before the next one.

### 21. Dos and don'ts

**Picture:** The board with the dos and the don'ts. Do: measure at the phone. Do: one client for the app. Do: connect before the click. Don't: a new client for each request. Don't: test only in the office. Don't: a card number without encryption.

1. Do measure at the phone, because the log of the server does not see the way.
2. Do use one client for the full app, because it keeps its connections open.
3. Do connect before the user presses the button, because then only one trip is left.
4. Do not make a new client for each request. It pays again for a connection and a key.
5. Do not test only in the office, because a trip is short there.
6. And do not send a card number without encryption, because each router can read it.

### 22. Ivo again, and your turn

**Picture:** Ivo on the platform, the train with open doors. He opens the page, three small green lamps: name, connection, key. He presses, the ticket is there after 0.5 s. Then the terminal with the curl command: Your turn.

1. Ivo opens the ticket page, and the app connects at once.
2. He presses the button, and half a second later, he has his ticket.
3. The doors are still open.
4. Now it is your turn. Run curl with these four times against a page of your own.
5. Which part is the way, and which part is work?
