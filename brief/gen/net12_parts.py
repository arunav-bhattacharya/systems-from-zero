"""The seven parts of lesson net-12: one part for each chapter of the film (videos/films/net-12), with Emma, the ticket shop and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """The log of thirty days has thirty errors. Each one is the first ticket of a morning, and each one says `Connection reset`.

Read the three facts of this log before you look for a cause:

| Fact | What it tells you |
|---|---|
| Only the first ticket fails | The fault needs a quiet time before it |
| `Connection reset` | The other side threw the connection away |
| The second try works | The server is well |

A test with many requests never finds such a fault, because it is never quiet. So the test must wait.

The boxes of this page use a small copy on your computer. Docker starts three computers: `client` is the app, `router` is the computer in the middle, and `server` has two ticket servers, `ticket-a` and `ticket-b`. The word `app` in the boxes is a short name for a command on the computer of the app.

Next action: start the copy, and send four requests to one address."""

P1 = """A load balancer gives many servers one address. It gives each new connection or each request to one server of its list.

Without it, the app needs the address of each server. DNS can give more than one address for a name. But each phone keeps the answer until its time ends, so a dead server stays in use.

The balancer in our box takes turns: first ticket-a, then ticket-b, then ticket-a again. This rule has the name round robin. Other rules exist. For example, the balancer can take the server with the fewest open connections.

A dead server must leave the list. So the balancer sends a small question to each server at fixed times, here `GET /health` every 5 seconds:

```text
02:57:22  lb: health check 10.10.2.20:8082: no answer, 1 of 2
02:57:27  lb: health check 10.10.2.20:8082: no answer, 2 of 2, out of the list
02:57:32  lb: health check 10.10.2.20:8082: answer 200, in the list again
```

Two numbers decide how long customers see the fault: the time between two questions, and the count of bad answers. With 5 seconds and 2 answers, a dead server gets requests for 5 to 10 seconds. A shorter time finds it earlier, but then one slow answer can take a good server out of the list.

Next action: stop ticket-b, and count the seconds until no request fails."""

P2 = """A layer 4 balancer shares connections, and a layer 7 balancer shares requests. This decides how the work is spread, and what the log of the server shows.

| | Layer 4 (L4) | Layer 7 (L7) |
|---|---|---|
| Reads | IP addresses and ports | The HTTP request |
| Chooses a server | When a connection opens | For each request |
| Can add a header | No | Yes |
| Encryption | Can pass it on and not open it | Must open it to read the request |

The app of the box sends four requests on one connection. Behind L4, all four went to ticket-a. Behind L7, they went to a, b, a, b.

So think about L4 when a program has few long connections. With four connections, it reaches at most four servers, also when twenty are in the list.

Each ticket uses two connections: app to balancer, and balancer to server. So in our copy, the log of ticket-a shows `10.10.2.2`, the address of the balancer, for each customer. Some L4 balancers keep the address of the caller. A Network Load Balancer of AWS does this for some kinds of servers. The L7 balancer adds the real address in a header:

```text
ticket-b GET /ticket from 10.10.2.2:58068, X-Forwarded-For: 203.0.113.7, 10.10.1.10
```

Read this line with care. The app wrote `203.0.113.7` itself, and it is false. The balancer added `10.10.1.10` at the end. So count from the right, and trust only the entries that your own balancers wrote.

Next action: send the same four requests through both kinds."""

P3 = """A pool keeps a connection that it believes is good. A balancer forgets a connection that is quiet for too long, and it does not tell the pool. The next request on this connection fails.

These are the clocks of the night at Cityline:

| Time | Event | Pool | Balancer |
|---|---|---|---|
| 01:00:00 | Last ticket | open | open |
| 01:05:50 | 350 quiet seconds | open | forgotten |
| 05:30:00 | First ticket of the day | open | sends a reset |
| 05:30:20 | Second try | new connection | new connection |

The number 350 is real. It is the default for TCP of a Network Load Balancer of AWS. Its page says that the client then receives a reset (RST). Other computers on the way, such as a router with NAT or a firewall, also forget. Some of them send nothing. Then the request waits until its own limit.

Nobody waits 350 seconds for a test. So the box makes the night short: the balancer forgets after 5 seconds, and `Caller.java` sends at 0, 2 and 9 seconds.

One more thing is easy to miss. The same test with `GET` has no error. The HTTP client of Java got the same reset, but it may send a `GET` again, because a second `GET` is safe. So it opened a new connection and told nobody. The fault is there in both cases, and you see it only with `POST`.

Next action: run the short night, and find the two moments in the log of the balancer."""

P4 = """Two things make the first ticket of the morning work. The pool closes quiet connections before the balancer does, and a second try is safe.

First the clock of the pool. Set it lower than the clock of the balancer. At Cityline this is 300 seconds against 350. In the box, it is 4 seconds against 5.

After 4 quiet seconds, the pool does not use the connection again, so the next ticket gets a new one. The pool can close the old one a little later. So leave a gap between the two clocks. The cost is one new hello after a quiet time.

Then the second try. Before you send a request again, ask how far the first one came:

| What happened | Did the server get it? | Send it again? |
|---|---|---|
| Connection refused | No | Yes, after a pause |
| No connection in time | No | Yes, after a pause |
| Reset, or no answer in time | You do not know | Only if the request is idempotent |
| An answer such as 400 | Yes | No, the next answer is the same |

Idempotent means that two equal requests have the same effect as one. The standard of HTTP (RFC 9110) gives this name to `GET`, `HEAD`, `OPTIONS`, `TRACE`, `PUT` and `DELETE`. `POST` is not in the list.

A purchase is a `POST`. A number for each purchase makes it safe, for example 7001. The app sends this number with each try. The servers keep the numbers and their answers in one shared database, because the second try can reach the other server. This is an idempotency key.

The pool cannot remove each risk. A server can also close a connection in the same moment in which the app sends. So you need both: the right order of the clocks, and a safe second try.

Next action: set the pool to 4 seconds, and send the same three tickets."""

P5 = """One limit is not enough, because one call has more than one wait. `Timeouts.java` has a limit of 1 second for the connection and a limit of 1 second for the answer. One of its calls still needed 10 seconds.

| Call | Time | Which limit stopped it |
|---|---|---|
| 1. An address with no computer | 1.0 s | Connection |
| 2. A server that waits 3 s | 1.0 s | Answer |
| 3. An answer in 20 small pieces | 10.0 s | None |
| 4. The same, with a deadline of 2 s | 2.0 s | Full call |

The limit for the answer of the Java client ends when the first lines of the answer arrive. The body can take as long as it likes. This is so up to Java 25. From Java 26, this limit also covers the body. So give the full call a limit too, a deadline.

How long is each limit? Measure first:

1. Connection: a few round trips. In one building, this is some milliseconds.
2. Answer: a little more than the p99 of the server. With a p99 of 400 ms, 1 second is enough.
3. Full call: the time that the customer still waits. With one more try this is 1 + 0.1 + 1 = 2.1 seconds. The 1 second for the answer includes the time for the connection.

A second try also makes more work. Three programs in a row with three tries each send 3 x 3 x 3 = 27 requests for one click. So only the program directly before the fault tries again. It waits a random time first, and it stops when more than about 10% of its requests are second tries. The book of Google about its operations gives the last two rules.

Next action: guess the four times, and then run the program."""

P6 = """Put all clocks on one line, and the right order is easy to see.

```text
one call:          connection 0.3 s  <  answer 1 s  <  full call 2.1 s
quiet connection:  pool 300 s        <  balancer 350 s  <  server 400 s
```

The rule for a quiet connection has one reason. The side that sends the next request must be the first to close. Then it never sends into a dead connection. The app sends to the balancer, so the pool of the app is shorter than the balancer. An L7 balancer has a pool of its own and sends to the server, so the balancer is shorter than the server.

Three clocks have nearly the same name, and they do different work:

1. HTTP keep-alive uses one connection for many requests.
2. TCP keepalive sends small empty packets on a quiet connection. On Linux, the first one goes after 7,200 seconds by default. This is later than 350, so it does not help here.
3. The idle timeout is the quiet time after which a side closes or forgets a connection.

| Do | Because |
|---|---|
| A limit for the full call | Small pieces pass all other limits |
| The pool closes first | The balancer does not tell you |
| A number for each purchase | Then a second try is safe |
| A test with a quiet time | Traffic hides this fault |

The last box shows why the pause before a second try is random. It is a calculation with 1,000 clients and a server that is down for 250 ms.

Next action: run it, stop the copy, and write down the three idle times of your own system."""

ANALOGY = ("You call a taxi office. You wait one minute for an answer, and not one hour (a limit). No answer comes, so you call again after a short pause (a second try). "
           "You say your order number each time, so only one taxi comes (a number for each purchase). You know only the number of the office, and the office gives you a free taxi (a load balancer).\n\n"
           "The picture stops here. You hear when a telephone line is dead. A program sees it only when it sends something.")


def sections(figs, tries, refs):
    return [
        {"h": "Thirty mornings", "q": "What do thirty equal errors tell Emma?", "next": "Who stands between the app and the two servers?",
         "steps": [1, 4], "body": P0, "no_figure": "Three facts of a log are a table. The film shows the log and the taxi office.", "try": tries["start"], "box": "analogy"},
        {"h": "One address, two servers", "q": "Who stands between the app and the two servers?", "next": "What does a balancer share, and what does the server see?",
         "steps": [5, 7], "still": "7.96", "body": P1, "no_figure": "Three lines of a log show the health check. The film shows the turns.", "refs": refs["lb"], "try": tries["health"]},
        {"h": "Connections or requests", "q": "What does a balancer share, and what does the server see?", "next": "Why does the first ticket of the morning fail?",
         "steps": [8, 9], "still": "9.96", "body": P2, "figure": figs["hops"], "refs": refs["xff"], "try": tries["kinds"]},
        {"h": "The quiet night", "q": "Why does the first ticket of the morning fail?", "next": "What makes the first ticket work?",
         "steps": [10, 13], "still": "13.96", "body": P3, "figure": figs["reset"], "refs": refs["nlb"], "try": tries["night"]},
        {"h": "Close first, and try again safely", "q": "What makes the first ticket work?", "next": "Which limits does one call need?",
         "steps": [14, 16], "still": "16.96", "body": P4, "no_figure": "Four cases and their answers are a table. The film shows the two clocks.", "refs": refs["idem"], "try": tries["pool"], "box": "mistake"},
        {"h": "A limit for each wait", "q": "Which limits does one call need?", "next": "In which order do the clocks stand?",
         "steps": [17, 19], "still": "18.96", "body": P5, "figure": figs["limits"], "refs": refs["limits"], "try": tries["limits"]},
        {"h": "All clocks on one line", "q": "In which order do the clocks stand?", "next": "Read the log of the reset",
         "steps": [20, 23], "still": "20.96", "body": P6, "figure": figs["jitter"], "refs": refs["sre"], "try": tries["jitter"], "box": "world"},
    ]
