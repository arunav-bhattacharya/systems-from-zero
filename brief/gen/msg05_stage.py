"""The stage of lesson msg-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the coat rail of the topic `accounts` in your coffee-shop app, at the morning rush: 6 hooks, and a
   notebook on each hook.
2. The people: Anna and Ben, two copies of the payment service (two producers), and Omar, who adds a Go service.
3. The stake: one account lands in two notebooks, and its refund is booked before its payment.
4. The search: one ticket, `acct-17`, from near: how does a clerk pick the hook, with no question to anybody?
5. The first fix: key the payout records by merchant, and add hooks when the readers fall behind. One hook gets 4.26
   times the average, and 8 hooks in place of 6 move about three keys in four.
6. The turn: key by account (skew 1.03), use one rule in every client (murmur2), and keep the count of hooks fixed,
   as Redis Cluster keeps its 16,384 slots.
7. The return: the next morning, each account fills one notebook, in order. In your code: is the partition count of
   each keyed topic fixed?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coat rail of the lesson on Redis
Cluster (a ticket always picks the same hook = a key hashed to a slot), with the café notebook (a log) on each hook.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is in the middle. Anna (front left) and Ben
(front right) are a mirror pair with links to the rail along u = 0 and v = 0. Omar (back left) has a link along v = 0;
the card with the rule is his mirror (back right). The gauge of the spread is on the centre line at the front.
"""

A_R, B_R, O_R = "ar", "br", "or"     # Anna to the rail, Ben to the rail, Omar to the rail

RULE = {"title": "the rule", "rows": ["murmur2", "sign bit", "% count"]}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. A long coat rail with six numbered hooks stands in the middle, and a small notebook "
           "hangs on each hook. Anna stands in front of the rail on the left, and Ben on the right. Omar stands at the "
           "back on the left, and a card with the rule stands at the back on the right. A gauge stands at the front.",
    "legend": [["a payment with its key", "req"], ["a payment from a client with another rule", "poison"]],
    "view": {"wide": [-350, -206, 700, 400], "phone": [-170, -226, 340, 470]},
    "slots": {
        "top": {"wide": [0, -172], "phone": [0, -208]},
        "left": {"wide": [-170, 150], "phone": [0, 196]},
        "right": {"wide": [170, 150], "phone": [0, 226]},
    },
    "things": {
        "rail": {"kind": "NoteRail", "at": [0, 0], "phone": [0, 0], "name": "Coat rail: accounts", "tag": "over",
                 "opts": {"hooks": 6, "lines": 1}},
        "anna": {"kind": "Person", "at": [0, -9], "phone": [0, -8], "name": "Anna, copy 1",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [9, 0], "phone": [8, 0], "name": "Ben, copy 2",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "omar": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Omar, Go service", "tag": "over",
                 "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "laptop", "skin": "medium",
                          "hair": "#2b211c"}},
        "card": {"kind": "NoteCard", "at": [-1, 10], "phone": [-2, 9], "name": "The rule", "tag": "over", "opts": RULE},
        "gauge": {"kind": "Gauge", "at": [6, -6], "phone": [6, -6], "name": "Spread", "opts": {"value": 0.3}},
    },
    "links": {
        A_R: ["anna", "rail", {"heads": "end"}],
        B_R: ["ben", "rail", {"heads": "end"}],
        O_R: ["omar", "rail", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the key picks the partition
            "part": 0,
            "title": "The key picks the hook, and nobody asks",
            "chips": ["murmur2, the sign bit, `% 6`", "`acct-17` goes to partition 2 from each copy",
                      "Two rules for one key: a refund before its payment"],
            "show": ["rail", "anna", "ben", "card"],
            "links": {O_R: "hide"},
            "beats": [
                {"say": "At the morning rush, your coffee-shop app hangs each card payment on a coat rail of 6 hooks.",
                 "voice": "At the morning rush, your coffee shop app hangs each card payment on a coat rail of six hooks.",
                 "mark": ["rail"],
                 "notes": [["top", "6 hooks: the 6 partitions of accounts", "sand"]]},
                {"say": "Anna takes `acct-17`. The account number is the ticket, and it picks the notebook on hook 2.",
                 "voice": "Anna takes account seventeen. The account number is the ticket, and it picks the notebook on hook two.",
                 "mark": ["anna"], "set": {"rail": {"pick": 2}}, "move": [[A_R, "req", 0]]},
                {"say": "In the code, murmur2 hashes the key to -1871546916. Clear the sign bit, and the remainder by 6 is 2.",
                 "voice": "In the code, murmur two hashes the key to a large negative number. Clear the sign bit, and the remainder by six is two.",
                 "mark": ["card"], "set": {"rail": {"pick": 2}},
                 "notes": [["right", "275936732 % 6 = 2", "plain"]]},
                {"say": "Ben, a second copy, also gets hook 2. Nobody asks anybody.",
                 "voice": "Ben, a second copy, also gets hook two. Nobody asks anybody.",
                 "mark": ["ben"], "set": {"rail": {"pick": 2}}, "move": [[B_R, "req", 0]],
                 "notes": [["right", "the same key, the same hook, everywhere", "mint"]]},
                {"say": "But if two clerks pick two hooks for one account, its refund can come before its payment.",
                 "mark": ["rail"], "set": {"rail": {"pick": 2}},
                 "notes": [["top", "two hooks for one key: the refund first", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: order per key, none across the topic
            "part": 1,
            "title": "One notebook keeps the order of a key",
            "chips": ["One key, one partition", "`acct-42` in send order; the whole stream broke at read 100",
                      "Two copies that send for one account race"],
            "show": ["rail", "anna", "ben", "card"],
            "links": {O_R: "hide"},
            "beats": [
                {"say": "The payment and the refund of `acct-42` both go to hook 3, in the order that they arrive.",
                 "voice": "The payment and the refund of account forty-two both go to hook three, in the order that they arrive.",
                 "mark": ["rail"], "set": {"rail": {"pick": 3, "lines": [1, 1, 1, 2, 1, 1]}},
                 "move": [[A_R, "req", 0], [A_R, "req", 700]]},
                {"say": "One reader takes each notebook, so the refund never comes first. In the code, a notebook is a partition.",
                 "mark": ["rail"], "set": {"rail": {"pick": 3, "lines": [1, 1, 1, 2, 1, 1]}},
                 "notes": [["left", "a notebook: one partition, one log", "sand"]]},
                {"say": "Across notebooks, nothing keeps an order. A reader of all 6 got seq 5 right after seq 990.",
                 "voice": "Across notebooks, nothing keeps an order. A reader of all six got sequence five right after sequence nine hundred ninety.",
                 "mark": ["rail"], "set": {"rail": {"pick": -1, "lines": [2, 2, 2, 2, 2, 2]}},
                 "notes": [["top", "the whole stream broke at read 100", "danger"]]},
                {"say": "The promise is the order of arrival at the leader. Two copies that send for one account at once race.",
                 "mark": ["anna", "ben"], "set": {"rail": {"pick": 3, "lines": [2, 2, 2, 2, 2, 2]}},
                 "move": [[A_R, "req", 0], [B_R, "req", 0]],
                 "notes": [["left", "let one copy own each account", "plain"]]},
                {"say": "So every copy must compute the same hook. Does each one?",
                 "mark": ["card"], "set": {"rail": {"lines": [2, 2, 2, 2, 2, 2]}}},
            ],
        },
        {   # chapter 3, part 3: Math.abs and other client libraries
            "part": 2,
            "title": "Math.abs and another client pick wrong",
            "chips": ["`Math.abs`, or the librdkafka default", "`acct-17`: 0 in place of 2",
                      "One account in two partitions"],
            "show": ["rail", "anna", "ben", "card"],
            "set": {"rail": {"lines": 2}},
            "links": {O_R: "hide"},
            "beats": [
                {"say": "A test tool predicts hooks with `Math.abs` in place of the sign bit. For `acct-17`, it says 0, not 2.",
                 "voice": "A test tool predicts hooks with math dot abs in place of the sign bit. For account seventeen, it says zero, not two.",
                 "mark": ["card"], "set": {"card": {"title": "the tool", "rows": ["Math.abs", "% 6 = 0", "not 2"], "mark": "bad"},
                                          "rail": {"pick": 2, "bad": [0]}},
                 "notes": [["right", "1871546916 % 6 = 0", "danger"]]},
                {"say": "About half of all hashes are negative, so the tool is wrong for many keys.",
                 "mark": ["card"], "set": {"card": {"title": "the tool", "rows": ["Math.abs", "% 6 = 0", "not 2"], "mark": "bad"}}},
                {"say": "Then Omar adds a Go service. Its client library, librdkafka, hashes with CRC32 by default.",
                 "voice": "Then Omar adds a Go service. Its client library hashes with C R C thirty-two by default.",
                 "mark": ["omar"], "add": ["omar"], "links": {O_R: "solid"}, "move": [[O_R, "poison", 0]],
                 "notes": [["left", "consistent_random: CRC32, not murmur2", "danger"]]},
                {"say": "Now one account can land in two notebooks, and its refund can come before its payment again.",
                 "mark": ["rail"], "add": ["omar"], "links": {O_R: "solid"},
                 "move": [[A_R, "req", 0], [O_R, "poison", 300]],
                 "notes": [["top", "one account, two partitions", "danger"]]},
                {"say": "The fix is one setting: `partitioner=murmur2_random`. And a payment with no key?",
                 "voice": "The fix is one setting: partitioner, murmur two random. And a payment with no key?",
                 "mark": ["omar"], "add": ["omar"], "links": {O_R: "solid"}, "move": [[O_R, "req", 0]],
                 "notes": [["left", "partitioner=murmur2_random", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: records with no key go in runs
            "part": 3,
            "title": "No key: one hook for a run, then another",
            "chips": ["No key: the sticky partitioner", "1,000 records in 3 or 4 runs",
                      "The javadoc still says round-robin"],
            "show": ["rail", "anna", "ben", "omar", "card"],
            "set": {"rail": {"lines": 1}},
            "links": {O_R: "hide"},
            "beats": [
                {"say": "Clicks and logs have no key, so any hook is good. What matters is a full batch.",
                 "mark": ["rail"]},
                {"say": "So the producer stays on one hook for a run of 16 KB, then moves to another.",
                 "voice": "So the producer stays on one hook for a run of sixteen kilobytes, then moves to another.",
                 "mark": ["rail"], "set": {"rail": {"pick": 1, "lines": [1, 3, 1, 1, 1, 1]}},
                 "move": [[A_R, "req", 0], [A_R, "req", 400], [A_R, "req", 800]]},
                {"say": "On the test Mac, 1,000 records with no key came in only 3 or 4 runs.",
                 "voice": "On the test Mac, one thousand records with no key came in only three or four runs.",
                 "mark": ["rail"], "set": {"rail": {"pick": 4, "lines": [1, 3, 1, 1, 3, 1]}},
                 "move": [[A_R, "req", 0], [A_R, "req", 400]],
                 "notes": [["left", "runs of 200, 348, 348 and 104", "plain"]]},
                {"say": "In the code, this is the sticky partitioner. Since Kafka 3.3, it also leans away from slow hooks.",
                 "voice": "In the code, this is the sticky partitioner. Since Kafka three point three, it also leans away from slow hooks.",
                 "mark": ["rail"], "set": {"rail": {"lines": [1, 3, 1, 1, 3, 1]}},
                 "notes": [["top", "sticky: a switch after 16384 bytes", "sand"]]},
                {"say": "A payment with a key always goes to its own hook. So which key goes on the ticket?",
                 "mark": ["ben"], "set": {"rail": {"lines": [1, 3, 1, 1, 3, 1]}}},
            ],
        },
        {   # chapter 5, part 5: choose the key for order, then for spread
            "part": 4,
            "title": "Key by account, not by shop",
            "chips": ["Key: the account id, not the merchant id", "Skew 4.26 against 1.03",
                      "More consumers do not help a hot key"],
            "callout": ["insight", "Rule", "Choose the key for the order that you need. Then measure the spread."],
            "show": ["rail", "anna", "ben", "omar", "card", "gauge"],
            "links": {O_R: "hide"},
            "beats": [
                {"say": "The payout job wants each shop together, so Ben keys the payout records by merchant id.",
                 "mark": ["ben"], "move": [[B_R, "req", 0], [B_R, "req", 500]]},
                {"say": "But merchant `m-1` brings 30% of the payments, and one reader reads its hook alone.",
                 "voice": "But merchant M one brings thirty percent of the payments, and one reader reads its hook alone.",
                 "mark": ["rail"], "set": {"rail": {"hot": 4}, "gauge": {"value": 0.92}},
                 "move": [[B_R, "req", 0], [B_R, "req", 300], [B_R, "req", 600]]},
                {"say": "On 12 partitions, the busiest got 4.26 times the average. That is a hot key.",
                 "voice": "On twelve partitions, the busiest got four point two six times the average. That is a hot key.",
                 "mark": ["gauge"], "set": {"rail": {"hot": 4}, "gauge": {"value": 0.92}},
                 "notes": [["left", "busiest 35,460, average 8,333", "danger"]]},
                {"say": "Key by account id, and the skew drops to 1.03. Each balance still stays in order.",
                 "voice": "Key by account id, and the skew drops to one point zero three. Each balance still stays in order.",
                 "mark": ["gauge"], "set": {"rail": {"lines": 2, "hot": -1}, "gauge": {"value": 0.18}},
                 "notes": [["left", "account id: busiest 8,550, skew 1.03", "mint"]]},
                {"say": "Then the traffic grows, and the readers fall behind. Why not add two hooks?",
                 "mark": ["rail"], "set": {"rail": {"lines": 3, "hot": -1}, "gauge": {"value": 0.18}}},
            ],
        },
        {   # chapter 6, part 6: keep the partition count fixed; back to the first scene
            "part": 5,
            "title": "Keep 6 hooks: new hooks move most keys",
            "chips": ["6 partitions to 8", "About three keys in four move",
                      "Old records stay behind, with no warning"],
            "callout": ["warn", "Rule", "Choose the partition count of a keyed topic one time."],
            "show": ["rail", "anna", "ben", "omar", "card"],
            "set": {"rail": {"lines": 2}},
            "links": {O_R: "hide"},
            "beats": [
                {"say": "On a test rail, Ben grows 6 hooks to 8. The hash of `acct-1` stays, but the divisor changes.",
                 "voice": "On a test rail, Ben grows six hooks to eight. The hash of account one stays, but the divisor changes.",
                 "mark": ["rail"], "set": {"rail": {"hooks": 8, "fresh": [6, 7], "lines": [2, 2, 2, 2, 2, 2, 0, 0]}}},
                {"say": "So `acct-1` moves from hook 2 to hook 6, and about three keys in four move.",
                 "voice": "So account one moves from hook two to hook six, and about three keys in four move.",
                 "mark": ["rail"], "set": {"rail": {"hooks": 8, "fresh": [6, 7], "pick": 6, "bad": [2],
                                                    "lines": [2, 2, 2, 2, 2, 2, 1, 0]}},
                 "move": [[B_R, "req", 0]],
                 "notes": [["left", "10,000 keys: 7,200 to 7,800 moved", "danger"]]},
                {"say": "Its old lines wait on hook 2, so its new lines can come first.",
                 "voice": "Its old lines wait on hook two, so its new lines can come first.",
                 "mark": ["rail"], "set": {"rail": {"hooks": 8, "fresh": [6, 7], "pick": 6, "bad": [2],
                                                    "lines": [2, 2, 2, 2, 2, 2, 1, 0]}},
                 "notes": [["top", "no warning from the command", "danger"]]},
                {"say": "The real rail keeps its 6 hooks. Redis Cluster keeps a fixed count: 16,384 slots.",
                 "voice": "The real rail keeps its six hooks. Redis Cluster keeps a fixed count: sixteen thousand three hundred eighty-four slots.",
                 "mark": ["rail"], "set": {"rail": {"hooks": 6, "fresh": [], "pick": -1, "bad": [], "lines": 2}},
                 "notes": [["left", "to grow: stop the producers, or a new topic", "plain"]]},
                {"say": "The next morning, each account fills one notebook, in order. Is the partition count of your keyed topic fixed?",
                 "mark": ["rail"], "set": {"rail": {"hooks": 6, "fresh": [], "pick": 2, "bad": [], "lines": 2}}, "move": [[A_R, "req", 0], [B_R, "req", 400]],
                 "notes": [["top", "one rule, one count, in every client", "mint"]]},
            ],
        },
    ],
}
