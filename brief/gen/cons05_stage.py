"""The stage of lesson cons-05: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cons05.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your shop at night. The payout job `settlement` can run on three copies, and only one may pay the shops
   tonight. The office lends the one pen: the right to pay.
2. The people: Anna, Ben and Nina, three cashiers (pod-a, pod-b and pod-c). The office is the coordination service.
3. The stake: two copies pay on one night, so the shops get paid twice, and the office cannot see a cashier who froze.
4. The search: one loan, from near: the numbered name on the staff list, the loan number, the call to the next cashier.
5. The first fix that fails: trust the pen. Anna freezes past her lease, wakes, and still writes (Jepsen lost about 18%
   of confirmed updates that way).
6. The turn: the loan number (the create revision) is a fencing token, and the payout ledger refuses a lower number in
   the same step as the write. The limit: the office itself runs Raft, so it can stop writes, and a client can send a
   committed payout again.
7. The return: the next night, one copy pays and the ledger checks each token. In your code: does the resource check
   the token, and what does your client retry?

The picture is the analogy of the lesson (brief/retrofit/cons-05.md and the key "analogy"): Anna and Ben of the lesson
on leases (dist-05), the office that lends the one pen for a time, a book where each loan gets the next number, the
staff list, and the call to the next cashier. The layout is the layout of dist-05. Inside the office, three clerks keep
the book (the three servers of the service), which steps 5 and 6 open. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The office desk stands on the centre line at the back,
the payout ledger on the centre line at the front, and the pen between them. Anna and Ben are a mirror pair, with links
to the office (u = -5, v = 5) and to the ledger (v = -6, u = 6). Nina stands behind the office on the left (v = 5), and
the lease hourglass is her mirror. When the office opens, its clerks node 1 and node 3 stand in those two places, with
links along v = 5 and u = -5.
"""

AM, BM, NM, AT, BT, O1, O3 = "am", "bm", "nm", "at", "bt", "o1", "o3"

ANNA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"}
BEN = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
NINA = {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "medium", "hair": "#3b2a20"}
OFFICE = {"skin": "medium", "hair": "#2b211c", "glasses": True}

SHOP = ["office", "pen", "ledger", "anna", "ben", "nina"]
INSIDE = ["office", "node1", "node3", "ledger", "anna", "ben"]


def office(sign, **o):
    return dict(OFFICE, sign=sign, **dict({"bad": False, "clerk": True}, **o))


def node(k, sign, **o):
    looks = {"node1": {"skin": "light", "hair": "#a0703c"}, "node3": {"skin": "mid", "hair": "#3b2a20", "bun": True}}[k]
    return dict(looks, sign=sign, **dict({"bad": False, "clerk": True}, **o))


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric shop floor at night. The office desk stands at the back, and one pen in a holder stands in "
           "front of it. The payout ledger, a paper tally, stands at the front. Anna stands at the left and Ben at the "
           "right. Nina waits behind the office on the left, and an hourglass for the loan stands on the right. Later, "
           "two more office clerks stand in those two places.",
    "legend": [["a cashier calls the office", "req"], ["the pen on its way to a cashier", "mine"],
               ["a payout written to the ledger", "write"], ["a call between office clerks", "msg"]],
    "view": {"wide": [-350, -204, 700, 392], "phone": [-170, -214, 340, 384]},
    "slots": {
        "top": {"wide": [0, -186], "phone": [0, -196]},
    },
    "things": {
        "office": {"kind": "ServiceDesk", "at": [-5, 5], "phone": [-5, 5], "name": "Office", "opts": office("")},
        "pen": {"kind": "Pen", "at": [1, -1], "phone": None, "name": "The pen"},
        "ledger": {"kind": "Tally", "at": [6, -6], "phone": [3, -3], "name": "Payout ledger",
                   "opts": {"marks": 4, "total": "0"}},
        "anna": {"kind": "Person", "at": [-5, -6], "phone": [-5, -3], "name": "Anna", "opts": ANNA},
        "ben": {"kind": "Person", "at": [6, 5], "phone": [3, 5], "name": "Ben", "opts": BEN},
        "nina": {"kind": "Person", "at": [-12, 5], "phone": [-11, 5], "name": "Nina", "opts": NINA},
        "glass": {"kind": "Hourglass", "at": [-5, 12], "phone": [-5, 11], "name": "Loan time"},
        "node1": {"kind": "ServiceDesk", "at": [-13, 5], "phone": [-11, 5], "name": "node 1", "opts": node("node1", "")},
        "node3": {"kind": "ServiceDesk", "at": [-5, 13], "phone": [-5, 11], "name": "node 3", "opts": node("node3", "")},
    },
    "links": {
        AM: ["anna", "office", {"heads": "both"}],
        BM: ["ben", "office", {"heads": "both"}],
        NM: ["nina", "office", {"heads": "both"}],
        AT: ["anna", "ledger", {"heads": "end"}],
        BT: ["ben", "ledger", {"heads": "end"}],
        O1: ["office", "node1", {"heads": "both"}],
        O3: ["office", "node3", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: four tools, one small service
            "part": 0,
            "title": "One small office decides who pays",
            "chips": ["Compare-and-set, a counter, sessions, watches", "One of three copies pays each night",
                      "A frozen holder looks dead"],
            "show": SHOP,
            "set": {"office": office("office"), "pen": {"state": "in"}},
            "beats": [
                {"say": "Each night, your payout job `settlement` runs on three copies: Anna, Ben and Nina. If two pay, the shops get paid twice.",
                 "voice": "Each night, your payout job, settlement, runs on three copies: Anna, Ben and Nina. If two pay, the shops get paid twice.",
                 "mark": ["ledger"],
                 "notes": [["top", "pod-a, pod-b, pod-c: one pays tonight", "sand"]]},
                {"say": "They do not vote among themselves. They ask one small office, which lends the one pen.",
                 "mark": ["office"], "move": [[AM, "req", 0], [BM, "req", 150], [NM, "req", 300]],
                 "notes": [["top", "the office: a coordination service", "sand"]]},
                {"say": "Inside, three or five servers keep the office book, and each change goes through consensus.",
                 "mark": ["office"],
                 "notes": [["top", "ZooKeeper, etcd, or KRaft in Kafka 4", "plain"]]},
                {"say": "Anna asks first and gets the pen. In the code, that is compare-and-set, one of four tools.",
                 "mark": ["anna"], "set": {"pen": {"state": "out"}},
                 "move": [[AM, "mine", 0, "back"]],
                 "notes": [["top", "compare-and-set, counter, sessions, watches", "plain"]]},
                {"say": "But the office hears only calls. So how does it know that a cashier is gone?",
                 "mark": ["office"]},
            ],
        },
        {   # chapter 2, part 2: ZooKeeper, znodes, sessions, watches
            "part": 1,
            "title": "A silent cashier is struck off in 30 s",
            "chips": ["An ephemeral sequential znode", "Gone 30 to 32 s after the last heartbeat",
                      "One watch event for two changes"],
            "show": SHOP + ["glass"],
            "set": {"office": office("ZK"), "pen": {"state": "in"}},
            "beats": [
                {"say": "In ZooKeeper, each cashier adds a numbered name to the staff list. Anna gets `n-0000000000`.",
                 "voice": "In Zookeeper, each cashier adds a numbered name to the staff list. Anna's name ends in zero.",
                 "mark": ["anna"], "move": [[AM, "req", 0], [BM, "req", 200]],
                 "notes": [["top", "an ephemeral sequential znode", "plain"]]},
                {"say": "The name stays while its cashier calls in. In the code, that is a session with heartbeats.",
                 "mark": ["glass"], "move": [[AM, "req", 0], [BM, "req", 200], [NM, "req", 400]],
                 "notes": [["top", "session timeout: 30,000 ms", "plain"]]},
                {"say": "Anna stops calling. Her name is gone after 30 to 32 s, in three runs.",
                 "voice": "Anna stops calling. Her name is gone after thirty to thirty-two seconds, in three runs.",
                 "mark": ["anna"], "dim": ["anna"],
                 "notes": [["top", "gone after 32, 32 and 30 s", "danger"]]},
                {"say": "The counter never goes back, so the next name is `n-0000000002`. Ben gets one call for two changes.",
                 "voice": "The counter never goes back, so the next name ends in two. Ben gets one call for two changes.",
                 "mark": ["ben"], "move": [[BM, "req", 0, "back"]],
                 "notes": [["top", "one-shot watch: 1 event, 2 creates", "plain"]]},
                {"say": "So Ben reads the list again after each call. Can the office also number each change in one order?",
                 "mark": ["ben"]},
            ],
        },
        {   # chapter 3, part 3: etcd, revisions, leases, watches
            "part": 2,
            "title": "Each change gets the next revision",
            "chips": ["Revisions, a transaction, a lease", "`CreateRevision` 2, `ModRevision` 3",
                      "A watch is not linearizable"],
            "show": SHOP + ["glass"],
            "set": {"office": office("rev 1"), "pen": {"state": "in"}},
            "beats": [
                {"say": "Now the office runs etcd. Its book numbers each change from revision 1.",
                 "voice": "Now the office runs etcd. Its book numbers each change from revision one.",
                 "mark": ["office"],
                 "notes": [["top", "one revision counter for the full cluster", "plain"]]},
                {"say": "A key made at revision 2 and changed at 3 keeps both numbers. A read at revision 2 still gets 1.09.",
                 "voice": "A key made at revision two and changed at three keeps both numbers. A read at revision two still gets one point zero nine.",
                 "mark": ["office"], "set": {"office": office("rev 3")},
                 "notes": [["top", "CreateRevision 2, ModRevision 3", "plain"]]},
                {"say": "Anna and Ben each ask for the pen in one transaction. Anna gets `SUCCESS`, and Ben gets `FAILURE`.",
                 "voice": "Anna and Ben each ask for the pen in one transaction. Anna gets success, and Ben gets failure.",
                 "mark": ["anna"], "set": {"pen": {"state": "out"}},
                 "move": [[AM, "req", 0], [BM, "req", 100], [AM, "mine", 1200, "back"], [BM, "back", 1300, "back"]]},
                {"say": "The pen is lent for 10 s. With no renewal, a watch prints PUT, then DELETE.",
                 "voice": "The pen is lent for ten seconds. With no renewal, a watch prints put, then delete.",
                 "mark": ["glass"],
                 "notes": [["top", "a lease of 10 s: PUT, then DELETE", "plain"]]},
                {"say": "In the code, the revision orders each change. So who leads tonight, and what if the leader freezes?",
                 "mark": ["office"]},
            ],
        },
        {   # chapter 4, part 4: elect a leader, fence the old one
            "part": 3,
            "title": "The ledger refuses token 1 after token 2",
            "chips": ["The lowest create revision leads", "Token 2 from 4,002 ms; token 1 refused",
                      "A lock alone lost about 18%"],
            "callout": ["insight", "Rule", "The resource checks the token in the same atomic step as the write."],
            "show": SHOP + ["glass"],
            "set": {"office": office("rev 8"), "pen": {"state": "out"}, "ledger": {"total": "1"}},
            "beats": [
                {"say": "Anna gets revision 7 and Ben revision 8. In the code, the lowest create revision leads.",
                 "voice": "Anna gets revision seven and Ben revision eight. In the code, the lowest create revision leads.",
                 "mark": ["anna"], "move": [[AM, "mine", 0, "back"]],
                 "notes": [["top", "Anna leads; Ben watches the key before his", "plain"]]},
                {"say": "When Anna stops cleanly, Ben gets the pen within 1 s. When Ben crashes, Nina waits 55 s.",
                 "voice": "When Anna stops cleanly, Ben gets the pen within one second. When Ben crashes, Nina waits fifty-five seconds.",
                 "mark": ["nina"], "move": [[NM, "mine", 0, "back"]],
                 "notes": [["top", "a crash: takeover after 55, 58, 58 s", "danger"]]},
                {"say": "In the lab, Anna holds token 1 and freezes at 1,200 ms.",
                 "voice": "In the lab, Anna holds token one and freezes at one thousand two hundred milliseconds.",
                 "mark": ["anna"], "dim": ["anna"],
                 "notes": [["top", "a lease of 3,000 ms: Anna froze past it", "danger"]]},
                {"say": "Her lease ends, and Ben leads with token 2 from 4,002 ms.",
                 "voice": "Her lease ends, and Ben leads with token two from four thousand two milliseconds.",
                 "mark": ["ben"], "dim": ["anna"], "set": {"ledger": {"total": "2"}},
                 "move": [[BM, "mine", 0, "back"], [BT, "write", 1200]]},
                {"say": "Anna wakes and writes with token 1, and the ledger refuses it. Kafka needs such an office too.",
                 "voice": "Anna wakes and writes with token one, and the ledger refuses it. Kafka needs such an office too.",
                 "mark": ["ledger"], "move": [[AT, "write", 0]],
                 "notes": [["top", "token 1 after token 2: refused", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: KRaft, Raft inside Kafka
            "part": 4,
            "title": "Kafka keeps its office inside: KRaft",
            "chips": ["`kafka-metadata-quorum.sh describe`", "Epoch 1 to 2, high watermark 78 to 96",
                      "One node of three: no writes"],
            "show": INSIDE,
            "set": {"office": dict(office("leader"), name="node 2"), "node1": node("node1", ""), "node3": node("node3", ""),
                    "ledger": {"total": "2"}},
            "beats": [
                {"say": "Open the office of Kafka 4. Three clerks keep one log with Raft: KRaft.",
                 "voice": "Open the office of Kafka four. Three clerks keep one log with Raft: K Raft.",
                 "mark": ["office"],
                 "notes": [["top", "Kafka 4.0 runs with no ZooKeeper", "plain"]]},
                {"say": "Node 2 leads in epoch 1, and the high watermark is 78. An epoch is a term.",
                 "voice": "Node two leads in epoch one, and the high watermark is seventy-eight. An epoch is a term.",
                 "mark": ["office"], "move": [[O1, "msg", 0, "back"], [O3, "msg", 150, "back"]],
                 "notes": [["top", "LeaderEpoch 1, HighWatermark 78", "plain"]]},
                {"say": "The box stops node 2. One second later, node 1 leads in epoch 2, with a high watermark of 96.",
                 "voice": "The box stops node two. One second later, node one leads in epoch two, with a high watermark of ninety-six.",
                 "mark": ["node1"], "set": {"office": dict(office("stopped", clerk=False, bad=True), name="node 2"),
                                            "node1": node("node1", "leader")},
                 "notes": [["top", "LeaderEpoch 2, HighWatermark 96", "mint"]]},
                {"say": "Then node 1 stops too. The last node has no majority, and a new topic fails after 60 s.",
                 "voice": "Then node one stops too. The last node has no majority, and a new topic fails after sixty seconds.",
                 "mark": ["node3"], "set": {"node1": node("node1", "stopped", clerk=False, bad=True)},
                 "notes": [["top", "no majority: TimeoutException after 60 s", "danger"]]},
                {"say": "In the code, an older epoch is refused, like a lower token. What if one link breaks?",
                 "mark": ["node3"]},
            ],
        },
        {   # chapter 6, part 6: how coordination fails; back to the first scene
            "part": 5,
            "title": "Plan for six minutes with no writes",
            "chips": ["etcd with 3 nodes; jetcd 0.6.0 to 0.8.2", "Read-only for 6 minutes; a payout twice",
                      "Your client retries a committed write"],
            "callout": ["warn", "Rule", "Give each program a plan for no writes, and retry only with an idempotency key."],
            "show": INSIDE,
            "set": {"office": dict(office("etcd"), name="node 2"), "node1": node("node1", "etcd"),
                    "node3": node("node3", "leader"), "ledger": {"total": "2"}},
            "beats": [
                {"say": "In November 2020, a switch at Cloudflare failed partly. Node 1 of etcd lost node 3, the leader.",
                 "voice": "In November twenty twenty, a switch at Cloudflare failed partly. Node one of etcd lost node three, the leader.",
                 "mark": ["node1"],
                 "notes": [["top", "node 1 cannot reach node 3", "danger"]]},
                {"say": "Node 1 asked for votes again and again. Node 2 still heard node 3 and voted for it.",
                 "voice": "Node one asked for votes again and again. Node two still heard node three and voted for it.",
                 "mark": ["office"], "set": {"node1": node("node1", "votes?")},
                 "move": [[O1, "msg", 0, "back"], [O1, "back", 1100], [O3, "msg", 600]]},
                {"say": "The votes tied, so etcd took no writes for 6 minutes. The office was read-only.",
                 "voice": "The votes tied, so etcd took no writes for six minutes. The office was read only.",
                 "mark": ["node3"], "set": {"office": dict(office("no write", bad=True), name="node 2")},
                 "notes": [["top", "no leader node 1 reached: read-only", "danger"]]},
                {"say": "Ben's client, jetcd, resends a payout when an answer is lost. The payout runs two times.",
                 "voice": "Ben's client, jet C D, resends a payout when an answer is lost. The payout runs two times.",
                 "mark": ["ben"], "set": {"office": dict(office("etcd"), name="node 2")},
                 "move": [[BM, "req", 0], [BM, "req", 1000]],
                 "notes": [["top", "fix: retryMaxAttempts(0) and a key", "mint"]]},
                {"say": "The next night, one copy pays, and the ledger checks each token. What does your client retry?",
                 "mark": ["ledger"], "move": [[BT, "write", 0]], "remove": ["node1", "node3"], "add": ["pen", "nina"],
                 "set": {"office": dict(office("etcd"), name="Office"), "pen": {"state": "out"}},
                 "notes": [["top", "token checked in the same step as the write", "mint"]]},
            ],
        },
    ],
}
