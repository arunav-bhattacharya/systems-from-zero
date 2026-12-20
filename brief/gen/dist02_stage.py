"""The stage of lesson dist-02: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/dist02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your sofa on a Saturday. Your friend Mia hikes alone, and she promised to text "all good" each half
   hour.
2. The people: Mia (in the code, the payments machine that sends a heartbeat), you (the watcher), Ben (a friend you
   can ask), and the rescue team (the standby).
3. The stake: call the rescue too soon, and it flies while Mia is fine: two machines do the same work, the double
   charge. Call too late, and she waits alone.
4. The search: the gaps between her texts, on a city walk and in the mountains.
5. The first fix: one fixed wait. 35 minutes suits the city and not the mountains (15 false alarms on the jittery
   link). Her own history (phi) fixes that, and a long rest still looks like a fall.
6. The turn: ask Ben to text her before you accuse her (SWIM), and judge her by a real answer, not by the timer of
   her phone (gray failure, a deep check wired to readiness).
7. The return: the next Saturday a text is late, and you ask Ben and a real question before you call. In your code:
   which question does your health check answer?

The picture is the analogy of the lesson (brief/retrofit/dist-02.md): the hiker who texts "all good", a daily scene
that no other lesson uses. The picture breaks after a false alarm: a paused machine continues its work. Each number
of the stage is a number of the lesson text.

Layout: a place is [u, v]. You stand at the back on the centre line. Mia's mountain is at the left, along u = -4, and
the rescue helicopter is its mirror at the right, along v = 4. Ben stands at the front left, along v = -9 from the
mountain. The stopwatch of the silence is at the front right.
"""

M_Y, Y_H, B_M = "my", "yh", "bm"     # Mia to you, you to the rescue, Ben to Mia

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric scene. You stand at the back with a phone. Mia's mountain, with a hiker on its path, is at "
           "the left, and a rescue helicopter waits at the right. Your friend Ben stands at the front. A stopwatch "
           "at the front shows the silence since the last text.",
    "legend": [["an all good text", "ping"], ["a text that does not come", "empty"], ["a call to the rescue", "req"],
               ["a check through a friend", "msg"], ["an answer", "back"]],
    "view": {"wide": [-350, -150, 700, 354], "phone": [-170, -200, 340, 368]},
    "slots": {
        "top": {"wide": [0, -128], "phone": [0, -178]},
    },
    "things": {
        "you": {"kind": "Person", "at": [-4, 4], "phone": [-3, 3], "name": "You: the watcher",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "phone", "skin": "mid",
                         "hair": "#2b211c"}},
        "mia": {"kind": "Mountain", "at": [-4, -9], "phone": [-3, -4], "name": "Mia: the machine",
                "opts": {"climber": "low"}},
        "heli": {"kind": "Helicopter", "at": [9, 4], "phone": [4, 3], "name": "Rescue: the standby"},
        "ben": {"kind": "Person", "at": [4, -9], "phone": [4, -4], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "phone", "skin": "deep",
                         "hair": "#1f1a17"}},
        "watch": {"kind": "Stopwatch", "at": [9, -3], "phone": [-8, 3], "name": "Silence",
                  "opts": {"value": 0.3}},
    },
    "links": {
        M_Y: ["mia", "you", {"heads": "end"}],
        Y_H: ["you", "heli", {"heads": "end"}],
        B_M: ["ben", "mia", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: a fixed timeout trades speed for false alarms
            "part": 0,
            "title": "One fixed wait cannot suit two walks",
            "chips": ["A heartbeat each second, a timeout T", "1,500 ms: 15 false alarms on the jittery link",
                      "A short T calls a live machine dead"],
            "show": ["you", "mia", "heli", "watch"],
            "beats": [
                {"say": "On Saturday, your friend Mia hikes alone. She texts all good each half hour.",
                 "mark": ["mia"], "move": [[M_Y, "ping", 0]],
                 "notes": [["top", "her text is the heartbeat", "sand"]]},
                {"say": "In the city she is never late, so 35 minutes of silence worries you. That wait is the timeout.",
                 "voice": "In the city she is never late, so thirty-five minutes of silence worries you. That wait is the timeout.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.7}}},
                {"say": "Call too soon, and the rescue flies while Mia is fine: a double charge.",
                 "mark": ["heli"], "set": {"heli": {"fly": True}}, "move": [[Y_H, "req", 0]],
                 "notes": [["top", "a false alarm: the double charge", "danger"]]},
                {"say": "In the code, the lab tried 1,500 ms. The calm link got no false alarm, the jittery link 15.",
                 "voice": "In the code, the lab tried one thousand five hundred milliseconds. The calm link got no false alarm, the jittery link fifteen.",
                 "mark": ["mia"], "set": {"mia": {"storm": True}}, "move": [[M_Y, "ping", 0], [M_Y, "empty", 900]],
                 "notes": [["top", "1,500 ms: 0 calm, 15 jittery", "plain"]]},
                {"say": "A wait of 3,000 ms raised none, and needed 3,009 for a crash. Can the wait learn?",
                 "voice": "A wait of three thousand milliseconds raised none, and needed three thousand nine for a crash. Can the wait learn?",
                 "mark": ["watch"], "set": {"watch": {"value": 0.9}}},
            ],
        },
        {   # chapter 2, part 2: phi accrual
            "part": 1,
            "title": "Her own history sets the wait: phi",
            "chips": ["Phi accrual: the last 1,000 gaps", "Calm 1,569 ms, jittery 3,449 ms, no false alarm",
                      "The history can hold a bad gap"],
            "show": ["you", "mia", "heli", "watch"],
            "set": {"mia": {"storm": True}},
            "beats": [
                {"say": "In the mountains, she is often 40 minutes late, so you give her more time.",
                 "voice": "In the mountains, she is often forty minutes late, so you give her more time.",
                 "mark": ["mia"], "move": [[M_Y, "ping", 0]]},
                {"say": "In the code, the phi accrual detector learns from the last 1,000 gaps. It asks how likely this silence is.",
                 "voice": "In the code, the phi accrual detector learns from the last one thousand gaps. It asks how likely this silence is.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.5}},
                 "notes": [["top", "phi: the chance as a count of zeros", "plain"]]},
                {"say": "Phi 1 is 1 in 10, and phi 8 is 1 in 100 million. Cassandra suspects at 8.",
                 "voice": "Phi one is one in ten, and phi eight is one in one hundred million. Cassandra suspects at eight.",
                 "mark": ["you"],
                 "notes": [["top", "phi 8: 1 in 100 million", "sand"]]},
                {"say": "At phi 8, the lab raised no false alarm, and each link got its own wait from its own history.",
                 "voice": "At phi eight, the lab raised no false alarm, and each link got its own wait from its own history.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.8}},
                 "notes": [["top", "phi > 8: 1,569 ms calm, 3,449 ms jittery", "mint"]]},
                {"say": "Then Mia stops for a long rest.",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 3, part 3: a pause looks like a crash
            "part": 2,
            "title": "A long rest looks like a fall",
            "chips": ["`DetectorDemo pause`: 4 s frozen at 199 s", "Only the 6,000 ms wait stayed quiet",
                      "The woken machine still acts as leader"],
            "show": ["you", "mia", "heli", "watch"],
            "beats": [
                {"say": "Mia sits down for a long lunch, with her phone in her bag. No text comes.",
                 "mark": ["mia"], "move": [[M_Y, "empty", 0]]},
                {"say": "In the code, the lab froze the machine for 4 s. A paused machine and a dead one both send nothing.",
                 "voice": "In the code, the lab froze the machine for four seconds. A paused machine and a dead one both send nothing.",
                 "mark": ["watch"], "dim": ["mia"], "set": {"watch": {"value": 0.9}},
                 "notes": [["top", "a pause looks like a crash", "danger"]]},
                {"say": "Both fixed waits under 4 s raised a false alarm. So did phi 8 and phi 12.",
                 "voice": "Both fixed waits under four seconds raised a false alarm. So did phi eight and phi twelve.",
                 "mark": ["heli"], "dim": ["mia"], "set": {"heli": {"fly": True}}, "move": [[Y_H, "req", 0]]},
                {"say": "Only the 6,000 ms wait stayed quiet, and it needed 6,009 ms for the real crash.",
                 "voice": "Only the six thousand millisecond wait stayed quiet, and it needed six thousand nine milliseconds for the real crash.",
                 "mark": ["watch"], "set": {"watch": {"value": 1}},
                 "notes": [["top", "no alarm for 4 s means no alarm before 4 s", "plain"]]},
                {"say": "After lunch, Mia walks on, sure of her plan. Who else can you ask first?",
                 "mark": ["mia"], "set": {"mia": {"climber": "top"}}, "move": [[M_Y, "ping", 0]]},
            ],
        },
        {   # chapter 4, part 4: SWIM asks others before it accuses
            "part": 3,
            "title": "Ask a friend before you call rescue",
            "chips": ["SWIM: ping, then ping-req to k members", "memberlist: 3 indirect checks, 500 ms for an ack",
                      "The accuser can be the sick one"],
            "callout": ["insight", "Rule", "Ask other members to check before you call a member suspect."],
            "show": ["you", "mia", "heli", "watch", "ben"],
            "beats": [
                {"say": "No text comes, so you ask Ben to text Mia. Ben gets an answer, so Mia is fine.",
                 "mark": ["ben"], "move": [[M_Y, "empty", 0], [B_M, "msg", 500], [B_M, "back", 1300, "back"]],
                 "notes": [["top", "an answer through Ben: not suspect", "mint"]]},
                {"say": "In the code, that is SWIM. A member pings one member, then asks k others before it calls it suspect.",
                 "voice": "In the code, that is swim. A member pings one member, then asks K others before it calls it suspect.",
                 "mark": ["you", "ben"],
                 "notes": [["top", "ping, then ping-req to k members", "plain"]]},
                {"say": "A suspect target refutes it with a higher incarnation number. Only the target can raise it.",
                 "mark": ["mia"], "move": [[M_Y, "ping", 0]]},
                {"say": "Sometimes your own phone is the fault. With Lifeguard, a sick member probes less: over 50 times fewer false alarms.",
                 "voice": "Sometimes your own phone is the fault. With Lifeguard, a sick member probes less: over fifty times fewer false alarms.",
                 "mark": ["you"],
                 "notes": [["top", "Lifeguard: over 50 times fewer false alarms", "sand"]]},
                {"say": "Then one day the texts come on time, and Mia is lost.",
                 "mark": ["mia"], "move": [[M_Y, "ping", 0]]},
            ],
        },
        {   # chapter 5, part 5: gray failure
            "part": 4,
            "title": "The timer says all good, and she is lost",
            "chips": ["Health checks pass, real work fails", "Fan-out 100: 99.8% touch the gray switch",
                      "The one who suffers sees it, the watcher not"],
            "show": ["you", "mia", "heli", "watch", "ben"],
            "set": {"mia": {"storm": True}},
            "beats": [
                {"say": "Mia's phone sends all good by a timer. She took a wrong path, and the texts still come.",
                 "mark": ["mia"], "move": [[M_Y, "ping", 0], [M_Y, "ping", 900]],
                 "notes": [["top", "the checks pass, and the work fails", "danger"]]},
                {"say": "That is a gray failure. The one who suffers sees it, and the watcher does not.",
                 "mark": ["you"],
                 "notes": [["top", "differential observability", "plain"]]},
                {"say": "At Microsoft, heartbeats came through a host agent, and the machines had no network.",
                 "mark": ["watch"]},
                {"say": "In the code, one gray switch of 16 touched 47.6% of requests with a fan-out of 10.",
                 "voice": "In the code, one gray switch of sixteen touched forty-seven point six percent of requests with a fan-out of ten.",
                 "mark": ["you"],
                 "notes": [["top", "fan-out 100: 99.8% touch the gray switch", "plain"]]},
                {"say": "So judge Mia by what she does, not by her timer. Which question shows that?",
                 "mark": ["mia"]},
            ],
        },
        {   # chapter 6, part 6: shallow and deep checks; back to the first scene
            "part": 5,
            "title": "Shallow says alive, deep says able",
            "chips": ["Liveness: restart. Readiness: stop traffic", "Shallow 10 of 10 while users got 0%",
                      "A deep check on liveness restarts all"],
            "callout": ["warn", "Rule", "Wire the deep check to readiness, never to liveness."],
            "show": ["you", "mia", "heli", "watch", "ben"],
            "beats": [
                {"say": "A shallow check asks if Mia's phone is on. A deep check asks her a real question.",
                 "mark": ["you"], "move": [[M_Y, "ping", 0]]},
                {"say": "From 20 s to 50 s, a stuck pool served no user. The shallow check said 10 of 10.",
                 "voice": "From twenty to fifty seconds, a stuck pool served no user. The shallow check said ten of ten.",
                 "mark": ["watch"],
                 "notes": [["top", "shallow: 10 of 10, users: 0%", "danger"]]},
                {"say": "The deep check borrows a connection like a payment does, and said 0 of 10.",
                 "voice": "The deep check borrows a connection like a payment does, and said zero of ten.",
                 "mark": ["mia"], "move": [[M_Y, "empty", 0]],
                 "notes": [["top", "deep: 0 of 10", "mint"]]},
                {"say": "If every copy fails the deep check at once, removing all of them is an outage. It only stops traffic.",
                 "mark": ["heli"],
                 "notes": [["top", "the load balancer fails open", "plain"]]},
                {"say": "Next Saturday a text is late, and you ask Ben first. What does your health check ask?",
                 "mark": ["ben"], "move": [[B_M, "msg", 0], [B_M, "back", 900, "back"]],
                 "notes": [["top", "which question does your check answer?", "mint"]]},
            ],
        },
    ],
}
