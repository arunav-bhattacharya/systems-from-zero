"""The stage of lesson cache-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee counter, where card payments come in, with the slip rail of found-03 and enc-04.
2. The people: Leo, the barista (the server, as in enc-04), a thief with a stolen card, and Omar, whose checkout
   program pays and refunds (the client, as in enc-04).
3. The stake: the thief tries code after code on one card, and a card that is refused for good locks out its owner.
   Later, Omar's card pays two times for one coffee.
4. The search: one card, from near: the tally of its tries, and what happens where two minutes meet.
5. The first fix: a tally card that Leo bins each minute (a fixed window). A faint between the count and the deadline
   leaves a tally that never ends, and the edge of two minutes lets in 10 tries in 1.4 seconds.
6. The turn: one move for the count and its deadline, the times of the last 60 seconds, and a jar of 10 tokens for the
   honest bursts. For payments, the slip number goes on the rail before the charge (the idempotency key), with a
   hash of the order and the name of its owner. The limit: a charge, then a crash, and Redis cannot know.
7. The return: back at the counter, the thief stops at five tries and Omar pays once. In your code: which retry has
   no key?

The picture is the analogy of the lesson (brief/retrofit/cache-08.md): the coffee counter with slips on a rail, a
tally card for each customer card, and a jar of 10 tokens. The slip number is the idempotency key, as in enc-04,
model-03 and sql-09. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The places are nine cells apart (eight on the phone).
Leo stands at his desk in the centre. The customer (the thief, later Omar) comes from the left along V = 0, and the
bank is up to the right along U = 0: a mirror pair. The slip rail is down to the left along U = 0, and the tally (later
the jar of tokens) is down to the right along V = 0: a second mirror pair. The hourglass (a TTL) is at the front, on the
centre line.
"""

T_L, O_L, L_T, L_J, L_R, L_B = "tl", "ol", "lt", "lj", "lr", "lb"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee counter. Leo, the barista, stands at a desk in the centre. A customer comes from the "
           "left: first a thief with a stolen card, later Omar. A safe for the bank is behind Leo to the right. A slip "
           "rail is in front of him to the left, and a paper tally or a jar of tokens to the right. An hourglass stands "
           "at the front.",
    "legend": [["a try or a request", "req"], ["a count or a slip in Redis", "write"], ["a charge at the bank", "msg"],
               ["an answer", "back"]],
    "view": {"wide": [-350, -178, 700, 380], "phone": [-170, -204, 340, 460]},
    "slots": {
        "top": {"wide": [0, -152], "phone": [0, -180]},
        "left": {"wide": [-236, 178], "phone": [0, 200]},
        "right": {"wide": [236, 178], "phone": [0, 228]},
    },
    "things": {
        "leo": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Leo",
                "opts": {"sign": "coffee", "skin": "light", "hair": "#6b4a2e", "shirt": "green"}},
        "thief": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Thief",
                  "opts": {"role": "person", "shirt": "purple", "face": "right", "hold": "none", "skin": "mid",
                           "hair": "#1f1a17"}},
        "omar": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Omar",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "phone", "skin": "mid",
                          "hair": "#2b211c"}},
        "bank": {"kind": "Vault", "at": [0, 9], "phone": [0, 8], "name": "Bank"},
        "rail": {"kind": "Rail", "at": [0, -9], "phone": [0, -8], "name": "Slip rail",
                 "opts": {"orders": [], "slots": 4}},
        "tally": {"kind": "Tally", "at": [9, 0], "phone": [8, 0], "name": "Tally: card 7",
                  "opts": {"total": "0", "marks": 0}},
        "jar": {"kind": "Bucket", "at": [9, 0], "phone": [8, 0], "name": "Jar of tokens",
                "opts": {"fill": 1}},
        "glass": {"kind": "Hourglass", "at": [9, -9], "phone": [8, -8], "name": "TTL"},
    },
    "links": {
        T_L: ["thief", "leo", {"heads": "end"}],
        O_L: ["omar", "leo", {"heads": "end"}],
        L_T: ["leo", "tally", {"heads": "end"}],
        L_J: ["leo", "jar", {"heads": "end"}],
        L_R: ["leo", "rail", {"heads": "both"}],
        L_B: ["leo", "bank", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: one counter per card, with a deadline
            "part": 0,
            "title": "A faint leaves a tally that never ends",
            "chips": ["`INCR` and `EXPIRE` in one script, or `INCREX`", "A crash between the two: `TTL` is -1",
                      "The card is refused for good"],
            "show": ["leo", "thief", "bank", "rail", "tally"],
            "set": {"tally": {"total": "0", "marks": 0}},
            "links": {O_L: "hide", L_J: "hide"},
            "beats": [
                {"say": "At your coffee counter, a thief tries a stolen card with code after code.",
                 "mark": ["thief"], "move": [[T_L, "req", 0], [T_L, "req", 700], [T_L, "req", 1400]],
                 "notes": [["top", "card testing: one card, many codes", "danger"]]},
                {"say": "The rule allows 5 tries a minute for each card, so Leo keeps a tally for card 7.",
                 "voice": "The rule allows five tries a minute for each card, so Leo keeps a tally for card seven.",
                 "mark": ["tally"],
                 "notes": [["top", "the tally card: a counter in Redis", "sand"]]},
                {"say": "Leo adds 1, then sets a deadline of 60 seconds. Once, he faints between the two moves.",
                 "voice": "Leo adds one, then sets a deadline of sixty seconds. Once, he faints between the two moves.",
                 "mark": ["leo"], "set": {"tally": {"total": "1", "marks": 1}},
                 "move": [[L_T, "write", 0]],
                 "notes": [["right", "INCR: 1, then TTL: -1", "danger"]]},
                {"say": "The tally has no deadline, so nobody bins it. After 5 tries, the card is refused for good.",
                 "voice": "The tally has no deadline, so nobody bins it. After five tries, the card is refused for good, thief or owner.",
                 "mark": ["tally"], "set": {"tally": {"total": "5", "marks": 5}},
                 "notes": [["top", "no TTL: the counter never resets", "danger"]]},
                {"say": "In the code, the count and its deadline go in one command. But what happens where two minutes meet?",
                 "mark": ["glass"], "add": ["glass"], "set": {"tally": {"total": "1", "marks": 1}},
                 "notes": [["top", "one command: TTL 60 right after it", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the sliding window
            "part": 1,
            "title": "Ten tries get in where two minutes meet",
            "chips": ["A sorted set of the times of the last 60 s", "Fixed window: 10 in 1.4 s; sliding: 5",
                      "Separate steps let in 5 to 22 of 32"],
            "show": ["leo", "thief", "bank", "rail", "tally", "glass"],
            "set": {"tally": {"total": "0", "marks": 0}},
            "links": {O_L: "hide", L_J: "hide"},
            "beats": [
                {"say": "The tally starts again each minute, so the thief tries 5 times before the minute ends and 5 after.",
                 "voice": "The tally starts again each minute, so the thief tries five times before the minute ends and five after.",
                 "mark": ["thief"], "set": {"tally": {"total": "5", "marks": 5}},
                 "move": [[T_L, "req", 0], [T_L, "req", 500], [T_L, "req", 1000], [L_T, "write", 1500]],
                 "notes": [["left", "5 at 0:59.0, then 5 at 1:00.0", "plain"]]},
                {"say": "The rule said 5 a minute, and the card got 10 tries in 1.4 seconds.",
                 "voice": "The rule said five a minute, and the card got ten tries in one point four seconds.",
                 "mark": ["tally"], "set": {"tally": {"total": "10", "marks": 10}},
                 "notes": [["top", "fixed window: 10 of 10 let in", "danger"]]},
                {"say": "So Leo writes the time of each try, and counts only the tries of the last 60 seconds.",
                 "voice": "So Leo writes the time of each try, and counts only the tries of the last sixty seconds.",
                 "mark": ["tally"], "set": {"tally": {"total": "5", "marks": 5}},
                 "move": [[L_T, "write", 0]],
                 "notes": [["top", "sliding window: 5 of 10 let in", "mint"]]},
                {"say": "In the code, the card is a sorted set. As separate commands, 32 tries at once let in 5 to 22.",
                 "voice": "In the code, the card is a sorted set. As separate commands, thirty-two tries at once let in five to twenty-two.",
                 "mark": ["leo"],
                 "notes": [["right", "check-then-act: 5 to 22 of 32", "danger"]]},
                {"say": "One script lets in exactly 5. But an honest shop sends refunds in bursts.",
                 "voice": "One script lets in exactly five. But an honest shop sends refunds in bursts.",
                 "mark": ["leo"],
                 "notes": [["right", "one Lua script: exactly 5", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: a token bucket, or GCRA
            "part": 2,
            "title": "A jar of 10 tokens allows a burst",
            "chips": ["A hash of `tokens` and `ts`, or one GCRA time", "A burst of 10, then 2 a second",
                      "5 a minute refuses honest bursts"],
            "show": ["leo", "omar", "bank", "rail", "jar", "glass"],
            "set": {"jar": {"fill": 1, "drip": False}},
            "links": {T_L: "hide", L_T: "hide"},
            "beats": [
                {"say": "Omar's shop sends its refunds at once: 40 in one second. A limit of 5 a minute refuses most.",
                 "voice": "Omar's shop sends its refunds at once: forty in one second. A limit of five a minute refuses most.",
                 "mark": ["omar"], "move": [[O_L, "req", 0], [O_L, "req", 250], [O_L, "req", 500], [O_L, "req", 750]],
                 "notes": [["top", "40 refunds in one second", "plain"]]},
                {"say": "So Leo puts a jar on the counter. It holds 10 tokens and gains one every 500 ms.",
                 "voice": "So Leo puts a jar on the counter. It holds ten tokens and gains one every five hundred milliseconds.",
                 "mark": ["jar"], "set": {"jar": {"fill": 1, "drip": True}},
                 "notes": [["right", "the jar: a token bucket", "sand"]]},
                {"say": "Each refund takes a token. Omar spends 10 at once, then gets 2 each second.",
                 "voice": "Each refund takes a token. Omar spends ten at once, then gets two each second.",
                 "mark": ["jar"], "set": {"jar": {"fill": 0.1, "drip": True}},
                 "move": [[O_L, "req", 0], [L_J, "write", 300], [O_L, "req", 900], [L_J, "write", 1200]],
                 "notes": [["top", "a burst of 10, then 2 a second", "mint"]]},
                {"say": "In the code, the jar is a Redis hash, and one script refills it at each request.",
                 "mark": ["jar"],
                 "notes": [["right", "tokens and ts, TTL 5 s", "plain"]]},
                {"say": "GCRA keeps one time and agrees on each request. Then a payment of Omar times out.",
                 "voice": "G C R A keeps one time and agrees on each request. Then a payment of Omar times out.",
                 "mark": ["leo"],
                 "notes": [["top", "both: 10, 10 of 20, 10", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: the idempotency key
            "part": 3,
            "title": "The slip number stops a second charge",
            "chips": ["`SET idem:k-7f3a <pending> NX GET PX 30000`", "The retry finds `PENDING` and gets 409",
                      "`GET`, charge, `SET`: both servers charge"],
            "show": ["leo", "omar", "bank", "rail", "tally", "glass"],
            "set": {"tally": {"total": "5", "marks": 5}, "rail": {"orders": [], "slots": 4}},
            "links": {T_L: "hide", L_J: "hide"},
            "beats": [
                {"say": "Omar pays, and Leo asks the bank. The bank takes 120 ms, and Omar waits only 100 ms.",
                 "voice": "Omar pays, and Leo asks the bank. The bank takes one hundred twenty milliseconds, and Omar waits only one hundred milliseconds.",
                 "mark": ["omar"], "move": [[O_L, "req", 0], [L_B, "msg", 600]],
                 "notes": [["top", "bank 120 ms; Omar waits 100 ms", "plain"]]},
                {"say": "So Omar orders again, and the card pays two times.",
                 "mark": ["bank"], "move": [[O_L, "req", 0], [L_B, "msg", 600]],
                 "notes": [["top", "two charges for one coffee", "danger"]]},
                {"say": "Now Omar keeps the slip number of the first order. Before the charge, Leo pins that number on the rail.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["7f3a"], "slots": 4}},
                 "move": [[O_L, "req", 0], [L_R, "write", 600]],
                 "notes": [["left", "the slip number: the idempotency key", "sand"]]},
                {"say": "The retry finds the slip and gets 409 Conflict. After the charge, the slip says `DONE` for 24 hours.",
                 "voice": "The retry finds the slip and gets a conflict answer. After the charge, the slip says done for twenty-four hours.",
                 "mark": ["rail"], "move": [[O_L, "req", 0], [L_R, "back", 500, "back"], [O_L, "back", 1000, "back"]],
                 "notes": [["left", "PENDING: 409; DONE: the stored answer", "mint"]]},
                {"say": "In the code, the slip is the idempotency key. What if the same key comes with a new payment?",
                 "mark": ["rail"],
                 "notes": [["top", "one SET NX GET claims the key", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: fingerprint, deadline and owner; back to the first scene
            "part": 4,
            "title": "Each slip holds a hash and an owner",
            "chips": ["`P|<hash>|<token>`, finish with `SET ... IFEQ`", "Wrong hash: 422; a late decline gets nil",
                      "A charge, then a crash: Redis cannot know"],
            "callout": ["warn", "Rule", "Write DONE only if the key still holds your own PENDING."],
            "show": ["leo", "omar", "bank", "rail", "tally", "glass"],
            "set": {"tally": {"total": "5", "marks": 5}, "rail": {"orders": ["7f3a"], "slots": 4}},
            "links": {T_L: "hide", L_J: "hide"},
            "beats": [
                {"say": "A client bug reuses an old key for a new payment. So the slip also holds a hash of the order.",
                 "mark": ["rail"], "move": [[O_L, "req", 0], [L_R, "back", 600, "back"]],
                 "notes": [["left", "a different hash gets 422", "danger"]]},
                {"say": "A pending slip ends after 30 seconds, so a crash does not block each retry.",
                 "voice": "A pending slip ends after thirty seconds, so a crash does not block each retry.",
                 "mark": ["glass"],
                 "notes": [["right", "PENDING has its own TTL: 30 s", "plain"]]},
                {"say": "But a slow first try can return late. So the slip also names its owner.",
                 "mark": ["rail"], "move": [[L_R, "write", 0]],
                 "notes": [["left", "P|h-4f1c|t-1: state, hash, owner", "sand"]]},
                {"say": "In the code, `SET IFEQ` writes `DONE` only if the slip still holds its own `PENDING`.",
                 "voice": "In the code, the finish writes done only if the slip still holds its own pending value.",
                 "mark": ["rail"],
                 "notes": [["left", "the late IFEQ of attempt 1: (nil)", "mint"]]},
                {"say": "Back at the counter, the thief stops at 5 tries, and Omar pays once. Which retry in your code has no key?",
                 "voice": "Back at the counter, the thief stops at five tries, and Omar pays once. Which retry in your code has no key?",
                 "mark": ["omar"],
                 "notes": [["top", "which retry in your code has no key?", "mint"]]},
            ],
        },
    ],
}
