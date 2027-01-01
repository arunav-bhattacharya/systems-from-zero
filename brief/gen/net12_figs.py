"""The four figures of the page net-12. The numbers are from brief/runs/net-12/film.log and boxes.log."""
from fig2 import sequence, bars, figure

R0 = [("call", 0, 1, ("connection 1: GET /ticket", "GET /ticket")),
      ("note", 1, "reads the request", "stone"),
      ("call*", 1, 2, ("connection 2: GET + X-Forwarded-For: 10.10.1.10", "+ X-Forwarded-For")),
      ("note", 2, ("caller: 10.10.2.2", "caller: 10.10.2.2"), "stone"),
      ("reply", 2, 1, "200"), ("reply", 1, 0, "200")]
P0 = [(("app 10.10.1.10", "app"), "sky"), (("L7 balancer", "L7"), "lilac"), ("ticket-a", "mint")]
L0 = ("Sequence of three parties. The app at 10.10.1.10 sends GET /ticket on connection 1 to the L7 balancer. The balancer reads it and sends it on "
      "connection 2 to ticket-a, with X-Forwarded-For: 10.10.1.10. ticket-a sees the address 10.10.2.2 of the balancer.")
HOPS = figure(
    "One ticket uses two connections, and the server sees only the balancer",
    "One request through the L7 balancer of the box below.",
    sequence(L0, P0, R0), sequence(L0, P0, R0, wide=False),
    "From a run in the small network. The L4 balancer shows the same caller, and it has no header.")

R1 = [("call", 0, 1, "2 s: POST"), ("call", 1, 2, "POST"), ("reply", 2, 1, "200"), ("reply", 1, 0, "200"),
      ("note", 1, ("7 s: quiet for 5 s, forgets it", "7 s: forgets it"), "stone"),
      ("call", 0, 1, ("9 s: POST on the same connection", "9 s: POST")),
      ("reply*", 1, 0, ("reset", "reset")),
      ("note", 2, ("never sees the POST", "never sees it"), "stone")]
P1 = [(("app, pool 30 s", "app"), "sky"), (("balancer, 5 s", "balancer"), "lilac"), ("ticket-a", "mint")]
L1 = ("Sequence of three parties. At 2 s the app sends a POST through the balancer to ticket-a and gets 200. At 7 s the balancer forgets the quiet "
      "connection. At 9 s the app sends a POST on the same connection, and the balancer answers with a reset. ticket-a never sees this POST.")
RESET = figure(
    "The balancer forgot the connection first, so the next ticket met a reset",
    "The second and the third ticket of the box below.",
    sequence(L1, P1, R1), sequence(L1, P1, R1, wide=False),
    "From a run in the small network, with the default pool of the Java client.")

R2 = [("1. no computer", 1000, "1.0 s", "sky"), ("2. waits 3 s", 1000, "1.0 s", "sky"), ("3. small pieces", 10000, "10.0 s", "peach"), ("4. with a deadline", 2000, "2.0 s", "mint")]
L2 = ("Bar chart of four calls with a limit of 1 second for the connection and for the answer: an address with no computer 1.0 s, a server that waits "
      "3 s 1.0 s, an answer in small pieces 10.0 s, the same with a deadline of 2 s 2.0 s.")
LIMITS = figure(
    "An answer in small pieces passed two limits of 1 second and took 10 seconds",
    "The time of each call of `Timeouts.java`, in seconds.",
    bars(R2, 11000, L2, 2), bars(R2, 11000, L2, 2, wide=False),
    "From a run in the small network. Calls 1 to 4 have the same two limits, and only call 4 has a deadline.")

R3 = [("equal pauses", 1000, "1,000", "peach"), ("random pauses", 155, "155", "mint"), ("possible answers", 100, "100", "stone")]
L3 = "Bar chart of the second tries in the busiest 10 ms: 1,000 with equal pauses and 155 with random pauses. The server can give 100 answers in 10 ms."
JITTER = figure(
    "With equal pauses, 1,000 second tries come in the same 10 ms",
    "Second tries in the busiest 10 ms, and the answers that the server can give in this time.",
    bars(R3, 1100, L3, 0), bars(R3, 1100, L3, 0, wide=False),
    "A calculation with a fixed start number (`Jitter.java`), not a measurement of a real server.")
