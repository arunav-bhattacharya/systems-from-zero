"""The stage of lesson enc-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/enc04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coffee counter of found-03. Omar orders at the counter, and Leo, the barista, makes the order and
   takes the card.
2. The people: Omar is the customer (the program `checkout`), Leo is the barista (the payment service), and the card
   bank behind Leo is the issuer. Each is on another computer.
3. The stake: Omar orders, waits, hears nothing, and orders again. Leo charges two times, or Omar waits without end.
4. The search: one order across the counter: what goes out, what work occurs, and what comes back.
5. The first fix: order again after the wait (a retry). Each retry with no key charges again: 313 cards of 1,000
   were charged two times, and a new key on each attempt changed nothing.
6. The turn: Omar keeps the slip number of the first order and says "slip 7F" at the second try. Leo finds 7F on the
   rail and gives the same receipt. The slip is the idempotency key, and the rail is the key store.
7. The return: Omar orders again with slip 7F and pays one time. In your code: which retry sends no key?

The picture is the analogy of the lesson (brief/retrofit/enc-04.md). It breaks on memory: a barista remembers a
slip, but a key store forgets a key after a time (24 hours at Stripe). Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Leo stands at the centre. Omar comes from the left along V = 0. The card bank is up to the
right along U = 0, and the slip rail is down to the left on the same line. In step 4, three coffee machines (the
replicas) take the places of the bank, of the rail and of one more place along V = 0. The menu (the contract) is at
the right, and the clock (the deadline) is at the front.
"""

O_L, L_B, L_R = "ol", "lb", "lr"          # Omar to Leo, Leo to the bank, Leo to the rail
L_1, L_2, L_3 = "l1", "l2", "l3"          # Leo to the three machines

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Leo, the barista, stands at a desk in the centre. Omar, the customer, "
           "comes from the left. A safe for the card bank is behind Leo to the right. "
           "An order rail for slips is in front of him to the left. A menu card stands at the right, and an alarm clock stands at the front.",
    "legend": [["a request", "req"], ["a reply", "back"], ["a lost message", "empty"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
    },
    "things": {
        "omar": {"kind": "Person", "at": [-10, 0], "phone": [-8, 0], "name": "Omar: checkout",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "mid",
                          "hair": "#2b211c"}},
        "leo": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Leo: payments",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "bank": {"kind": "Vault", "at": [0, 11], "phone": [-2, 7], "name": "Bank: issuer"},
        "rail": {"kind": "Rail", "at": [0, -10], "phone": [0, -7], "name": "Slip rail: key store",
                 "opts": {"orders": [], "slots": 6}},
        "menu": {"kind": "NoteCard", "at": [9, 1], "phone": [6, 1], "name": "Contract",
                 "opts": {"title": "OpenAPI", "rows": ["POST", "GET", "refunds"]}},
        "clock": {"kind": "AlarmClock", "at": [8, -8], "phone": [6, -5], "name": "300 ms"},
        "m1": {"kind": "CoffeeMachine", "at": [0, 11], "phone": [0, 8], "name": "Copy 1",
               "opts": {"on": True, "cups": 1}},
        "m2": {"kind": "CoffeeMachine", "at": [10, 0], "phone": [7, 0], "name": "Copy 2",
               "opts": {"on": True, "cups": 0}},
        "m3": {"kind": "CoffeeMachine", "at": [0, -10], "phone": [0, -7], "name": "Copy 3",
               "opts": {"on": True, "cups": 0}},
    },
    "links": {
        O_L: ["omar", "leo", {"heads": "end"}],
        L_B: ["leo", "bank", {"heads": "end"}],
        L_R: ["leo", "rail", {"heads": "both"}],
        L_1: ["leo", "m1", {"heads": "end"}],
        L_2: ["leo", "m2", {"heads": "end"}],
        L_3: ["leo", "m3", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a remote call can end with no answer
            "part": 0,
            "title": "Omar orders, hears nothing, and cannot tell what occurred",
            "chips": ["A local call returns or throws", "A remote call can also time out",
                      "Lost, done, or still at work: all look the same"],
            "show": ["omar", "leo", "bank"],
            "beats": [
                {"say": "Omar orders at Leo's counter. In the code, checkout asks payments to charge 4000 cents.",
                 "voice": "Omar orders at Leo's counter. In the code, checkout asks payments to charge four thousand cents.",
                 "mark": ["omar", "leo"], "move": [[O_L, "req", 0]],
                 "notes": [["top", "payments.charge(\"pay-1\", 4000)", "plain"]]},
                {"say": "The call looks local, but it is not. Over the loopback, it cost about 60,000 times a direct call.",
                 "voice": "The call looks local, but it is not. Over the loopback, it cost about sixty thousand times a direct call.",
                 "mark": ["leo"], "move": [[O_L, "req", 0], [O_L, "back", 600, "back"]],
                 "notes": [["top", "direct 1.1 ns, loopback 69 to 74 µs", "sand"]]},
                {"say": "Omar waits 300 ms, and no reply comes. Maybe Leo never heard the order.",
                 "voice": "Omar waits three hundred milliseconds, and no reply comes. Maybe Leo never heard the order.",
                 "mark": ["omar"], "add": ["clock"], "move": [[O_L, "empty", 0]]},
                {"say": "Or Leo charged the card, and the reply was lost. Or the bank still works on it.",
                 "mark": ["bank"], "move": [[L_B, "req", 0], [O_L, "empty", 700, "back"]],
                 "notes": [["top", "lost, charged, or still at work", "danger"]]},
                {"say": "To Omar, the three look the same: a timeout. But first, how do Omar and Leo agree on an order?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 2, part 2: REST and a contract
            "part": 1,
            "title": "The menu is the contract, and old customers must still read it",
            "chips": ["A few HTTP verbs on named URLs", "An OpenAPI file holds the contract",
                      "A removed field breaks old clients"],
            "show": ["omar", "leo", "bank", "menu"],
            "beats": [
                {"say": "Omar orders from the menu. In REST, POST creates a charge, and GET reads it.",
                 "voice": "Omar orders from the menu. In rest, post creates a charge, and get reads it.",
                 "mark": ["menu"], "move": [[O_L, "req", 0], [O_L, "back", 700, "back"]],
                 "notes": [["top", "POST /v1/charges, then 201 Created", "plain"]]},
                {"say": "GET, PUT and DELETE are idempotent, but a second POST makes a second charge.",
                 "voice": "Get, put and delete are idempotent, but a second post makes a second charge.",
                 "mark": ["leo"], "move": [[O_L, "req", 0], [O_L, "req", 500]]},
                {"say": "The menu is an OpenAPI file. A CI step compares it with the last release.",
                 "voice": "The menu is an Open A P I file. A C I step compares it with the last release.",
                 "mark": ["menu"]},
                {"say": "Leo changes first, and some customers stay old for years. A new optional field is safe.",
                 "mark": ["omar"],
                 "notes": [["top", "a removed field breaks old clients", "danger"]]},
                {"say": "Stripe pins each account to a version. The pin 2025-06-15 still got a plain amount of 4000.",
                 "voice": "Stripe pins each account to a version. An old pin still got a plain amount of four thousand.",
                 "mark": ["menu"],
                 "notes": [["top", "pin 2025-06-15: \"amount\":4000", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: a deadline on each call
            "part": 2,
            "title": "Omar gives Leo 300 ms, and Leo passes on the time that is left",
            "chips": ["gRPC sets no deadline by default", "grpc-timeout carries the time left",
                      "DEADLINE_EXCEEDED: the card can be charged"],
            "show": ["omar", "leo", "bank", "clock"],
            "beats": [
                {"say": "In gRPC, a call with no deadline can wait without end. So Omar gives Leo 300 ms.",
                 "voice": "In g R P C, a call with no deadline can wait without end. So Omar gives Leo three hundred milliseconds.",
                 "mark": ["clock"], "move": [[O_L, "req", 0]],
                 "notes": [["top", "withDeadlineAfter(300, MILLISECONDS)", "plain"]]},
                {"say": "Leo works for 120 ms, then calls the bank. The bank gets only the time that is left.",
                 "voice": "Leo works for one hundred twenty milliseconds, then calls the bank. The bank gets only the time left.",
                 "mark": ["bank"], "move": [[L_B, "req", 0]],
                 "notes": [["top", "the issuer got 173 to 176 ms left", "sand"]]},
                {"say": "The bank needs 500 ms. At 305 to 307 ms, Omar gets an error: the time ran out.",
                 "voice": "The bank needs five hundred milliseconds. At about three hundred five, Omar gets an error: the time ran out.",
                 "mark": ["omar"], "set": {"clock": {"ringing": True}}, "move": [[O_L, "kill", 0, "back"]],
                 "notes": [["top", "DEADLINE_EXCEEDED at 305 to 307 ms", "danger"]]},
                {"say": "The bank sees the cancel and stops by 309 to 315 ms. Nobody works for a customer who left.",
                 "voice": "The bank sees the cancel and stops. Nobody works for a customer who left.",
                 "mark": ["bank"], "set": {"clock": {"ringing": True}}, "move": [[L_B, "kill", 0]]},
                {"say": "But that error says only that the time ran out. The card can still be charged.",
                 "mark": ["bank"]},
            ],
        },
        {   # chapter 4, part 4: one connection, one backend
            "part": 3,
            "title": "Three copies of Leo, and one lane sends each order to copy 1",
            "chips": ["One channel, one HTTP/2 connection", "An L4 proxy picks a backend per connection",
                      "300 calls go to one replica"],
            "show": ["omar", "leo", "m1", "m2", "m3"],
            "beats": [
                {"say": "The payment service now runs as three copies. A proxy at the door sends each customer to one copy.",
                 "mark": ["m1", "m2"]},
                {"say": "An L4 proxy picks a copy when the connection opens. A gRPC channel opens one connection.",
                 "voice": "An L four proxy picks a copy when the connection opens. A g R P C channel opens one connection.",
                 "mark": ["leo"], "move": [[O_L, "req", 0], [L_1, "req", 400]]},
                {"say": "So all of Omar's orders go to copy 1. Of 300 calls, the three copies got 300, 0 and 0.",
                 "voice": "So all of Omar's orders go to copy one. Of three hundred calls, copy one got all three hundred.",
                 "mark": ["m1"], "move": [[L_1, "req", 0], [L_1, "req", 300], [L_1, "req", 600]],
                 "notes": [["top", "one channel through L4: 300, 0, 0", "danger"]]},
                {"say": "Balance each call, not each connection. With round_robin in the client, each copy got 100.",
                 "voice": "Balance each call, not each connection. With round robin in the client, each copy got one hundred.",
                 "mark": ["m2"], "move": [[L_1, "req", 0], [L_2, "req", 250], [L_3, "req", 500]],
                 "notes": [["top", "round_robin: 100, 100, 100", "mint"]]},
                {"say": "Now each copy works. But what happens when Omar orders again after a timeout?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 5, part 5: the idempotency key; back to the first scene
            "part": 4,
            "title": "Slip 7F lets Omar order again and pay only one time",
            "chips": ["One key per payment, before the first try", "The server claims the key before the work",
                      "A new key on each try charges again"],
            "callout": ["warn", "Rule", "Retry a charge only with one key, made before the first try."],
            "show": ["omar", "leo", "bank", "rail"],
            "beats": [
                {"say": "Omar hears nothing and orders again. Of 1,000 payments, 30% lost the first reply after the charge.",
                 "voice": "Omar hears nothing and orders again. Of one thousand payments, thirty percent lost the first reply after the charge.",
                 "mark": ["omar"], "move": [[O_L, "req", 0], [O_L, "empty", 500, "back"], [O_L, "req", 1000]]},
                {"say": "With no key, Leo charged again: 1,313 charges, and 313 cards were charged two times.",
                 "voice": "With no key, Leo charged again: one thousand three hundred thirteen charges for one thousand payments.",
                 "mark": ["bank"], "move": [[L_B, "req", 0], [L_B, "req", 500]],
                 "notes": [["top", "no key, or a new key: 313 duplicates", "danger"]]},
                {"say": "So Omar keeps the slip number of the first order. He says \"slip 7F\" at the second try.",
                 "voice": "So Omar keeps the slip number of the first order. He says slip seven F at the second try.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["7F"]}}, "move": [[L_R, "req", 0]]},
                {"say": "Leo finds 7F on the rail and gives the same receipt. The server claims the key before the work.",
                 "voice": "Leo finds seven F on the rail and gives the same receipt. The server claims the key before the work.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["7F"]}},
                 "move": [[O_L, "req", 0], [L_R, "req", 300], [O_L, "back", 800, "back"]],
                 "notes": [["top", "one key: 1,000 charges, 0 duplicates", "mint"]]},
                {"say": "Omar leaves with one coffee and one charge. In your code, which retry sends no key?",
                 "mark": ["omar"], "set": {"rail": {"orders": ["7F"]}},
                 "notes": [["top", "which retry sends no key?", "mint"]]},
            ],
        },
    ],
}
