"""The stage of lesson os-11: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os11.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the payment server of a shop chain at opening time. 2,000 card readers stay connected, told as a
   restaurant with 2,000 tables (a table is a connection, the guests' order is the bytes that arrive).
2. The people: Tom, a waiter (a thread, later the event loop). The kitchen behind the window is the kernel; it has
   no name.
3. The stake: one waiter stands at each table (a platform thread for each connection): 2,028 threads, 232 to 240 MB,
   for tables that are mostly quiet.
4. The search: one table, from near. A waiter at an empty table sleeps until the guests order (a blocking read: state
   S, 0.00 s of CPU).
5. The first fix: send the other waiters home, and let Tom ask each table "ready yet?" (non-blocking reads in a
   loop). His reads fail 5.32 to 5.39 million times a second, and he burns a full CPU.
6. The turn: a bell on each table (epoll): Tom registers each bell one time, sits, and walks only to the tables that
   rang. The limits: an edge bell rings one time, so he takes the full order (read until EAGAIN); in Java, the
   Selector is Tom with the bells; for the disk, order slips at the kitchen window and a tray of dishes (io_uring),
   which the Docker box refused.
7. The return: the next opening time, 2,000 card readers connect, and Tom with the bells serves them all. In your
   code: does your container allow io_uring before you choose it?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson (`analogy` of
the record), the restaurant of the video: a waiter for each table, a waiter who asks "ready yet?", a bell on each
table, and the kitchen window with order slips and a tray of dishes. The order slips are the Rail, the course picture
of a queue of work (found-03, os-03). The picture breaks at the bell: a bell is free, a socket on an interest list
costs the kernel memory; the stage keeps to the order of events, where the picture and the kernel agree.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Tom stands in the middle, on the centre line. The two
tables are a mirror pair at the front, with their bells between them and Tom, on links along u = 0 and v = 0. The
order rail (back left) and the kitchen window (back right) are a mirror pair, with links to Tom along v = 0 and
u = 0. The memory gauge (left) and the thread count (right) are a mirror pair, in steps 1 to 4.
"""

B1, B2, T_R, H_T = "b1t", "b2t", "tr", "ht"   # the bells to Tom, Tom to the order rail, the kitchen window to Tom

WAITER = {"skin": "medium", "hair": "#2b211c", "shirt": "blue"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric restaurant. Tom, a waiter, stands in the middle. Two tables stand at the front left and the "
           "front right, each with a brass bell between it and Tom. An order rail with paper slips stands at the back "
           "left, and the kitchen window with a shelf for dishes at the back right. A memory gauge and a thread count "
           "stand at the two sides.",
    "legend": [["Tom asks, or a bell rings", "req"], ["a read that fails at once", "empty"],
               ["a dish or a result comes back", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 420]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-215, 160], "phone": [0, 154]},
        "right": {"wide": [215, 160], "phone": [0, 179]},
    },
    "things": {
        "tom": {"kind": "Waiter", "at": [-2, 2], "phone": [-2, 2], "name": "Tom, waiter",
                "opts": dict(WAITER, face="left")},
        "t1": {"kind": "DinnerTable", "at": [-2, -9], "phone": [-2, -6], "name": "Table 1", "opts": {"plates": []}},
        "t2": {"kind": "DinnerTable", "at": [9, 2], "phone": [6, 2], "name": "Table 2", "opts": {"plates": []}},
        "b1": {"kind": "Bell", "at": [-2, -4], "phone": [-2, -2]},
        "b2": {"kind": "Bell", "at": [4, 2], "phone": [2, 2]},
        "w1": {"kind": "Waiter", "at": [-2, -4], "phone": [-2, -2],
               "opts": {"skin": "light", "hair": "#6b4a2e", "face": "right"}},
        "w2": {"kind": "Waiter", "at": [4, 2], "phone": [2, 2],
               "opts": {"skin": "deep", "hair": "#1f1a17", "face": "left", "bun": True}},
        "rail": {"kind": "Rail", "at": [-13, 2], "phone": [-11, 4], "name": "Order slips",
                 "opts": {"orders": [], "slots": 6}},
        "hatch": {"kind": "WallHatch", "at": [-2, 13], "phone": [-4, 11], "name": "Kitchen window",
                  "opts": {"items": 0}},
        "gauge": {"kind": "Gauge", "at": [-16, -4], "phone": [-13, 3], "name": "Memory", "opts": {"value": .9}},
        "count": {"kind": "Tally", "at": [4, 16], "phone": [-3, 13], "name": "Threads",
                  "opts": {"total": "2028", "marks": 10}},
    },
    "links": {
        B1: ["b1", "tom", {"heads": "end"}],
        B2: ["b2", "tom", {"heads": "end"}],
        T_R: ["tom", "rail", {"heads": "end"}],
        H_T: ["hatch", "tom", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a blocking read is a waiter who stands at one table
            "part": 0,
            "title": "A waiter stands at each table and sleeps until the guests order",
            "chips": ["`read()` on an empty socket", "State `S`, 0.00 s of CPU", "2,028 threads, 232 to 240 MB"],
            "show": ["t1", "t2", "w1", "w2", "gauge", "count"],
            "set": {"gauge": {"value": .2}, "count": {"total": "2", "marks": 2}},
            "links": {B1: "hide", B2: "hide", T_R: "hide", H_T: "hide"},
            "beats": [
                {"say": "Opening time: 2,000 card readers stay connected to your payment server. Each is a table in a restaurant.",
                 "voice": "Opening time: two thousand card readers stay connected to your payment server. Each is a table in a restaurant.",
                 "mark": ["t1", "t2"],
                 "notes": [["top", "2,000 card readers, 2,000 tables", "sand"]]},
                {"say": "A blocking `read()` is a waiter who stands at one table until the guests order.",
                 "voice": "A blocking read is a waiter who stands at one table until the guests order.",
                 "mark": ["w1"]},
                {"say": "`ps` shows him asleep in state `S`. The read returns after 1.00 s, with 0.00 s of CPU.",
                 "voice": "P S shows him asleep in state S. The read returns after one second, with no CPU time.",
                 "mark": ["w1"], "set": {"t1": {"plates": ["full"]}},
                 "notes": [["left", "read: 1.00 s, CPU 0.00 s", "mint"]]},
                {"say": "One waiter for each table: 2,028 threads, and 2,000 of them asleep in `wait_woken`.",
                 "voice": "One waiter for each table: two thousand and twenty-eight threads, and two thousand of them asleep.",
                 "mark": ["count"], "set": {"count": {"total": "2028", "marks": 10}}},
                {"say": "They cost no CPU, and still the server used 232 to 240 MB. Can one waiter serve each table?",
                 "voice": "They cost no CPU, and still the server used about two hundred forty megabytes. Can one waiter serve each table?",
                 "mark": ["gauge"], "set": {"gauge": {"value": .9}},
                 "notes": [["right", "232 to 240 MB for quiet tables", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the spin loop fails, the bell (epoll) works
            "part": 1,
            "title": "Tom stops asking each table and walks only to the bell that rang",
            "chips": ["`epoll_ctl(ADD)`, then `epoll_wait`", "Only the ready sockets come back",
                      "A spin loop burns 1.00 s of CPU"],
            "show": ["tom", "t1", "t2", "gauge", "count"],
            "set": {"gauge": {"value": .2}, "count": {"total": "1", "marks": 1}},
            "links": {T_R: "hide", H_T: "hide"},
            "beats": [
                {"say": "Send the other waiters home. Tom alone runs from table to table and asks: ready yet?",
                 "mark": ["tom"], "add": ["b1", "b2"], "set": {"b1": {"dim": True}, "b2": {"dim": True}},
                 "move": [[B1, "empty", 0, "back"], [B2, "empty", 300, "back"], [B1, "empty", 600, "back"]],
                 "notes": [["top", "O_NONBLOCK: EAGAIN at once", "plain"]]},
                {"say": "His reads failed 5.32 to 5.39 million times in one second, for 8 bytes.",
                 "voice": "His reads failed more than five million times in one second, for eight bytes.",
                 "mark": ["tom", "gauge"], "set": {"gauge": {"value": .5}},
                 "move": [[B2, "empty", 0, "back"], [B1, "empty", 300, "back"]],
                 "notes": [["top", "5.32 to 5.39 million EAGAIN", "danger"]]},
                {"say": "So each table gets a bell. `epoll_ctl(ADD)` puts each bell on the interest list one time.",
                 "voice": "So each table gets a bell. One epoll call puts each bell on the interest list one time.",
                 "mark": ["b1", "b2"], "set": {"b1": {"dim": False}, "b2": {"dim": False}, "gauge": {"value": .2}}},
                {"say": "The guests at table 1 order, and its bell rings. The kernel puts that socket on the ready list.",
                 "voice": "The guests at table one order, and its bell rings. The kernel puts that socket on the ready list.",
                 "mark": ["b1"], "set": {"b1": {"ringing": True}, "t1": {"plates": ["full"]}}, "move": [[B1, "req", 0]],
                 "notes": [["left", "the bell is the ready list", "sand"]]},
                {"say": "`epoll_wait` slept 1.01 s and returned 1. The read took 40 µs, and no read failed.",
                 "voice": "Epoll wait slept for one second and returned one socket. The read took forty microseconds, and no read failed.",
                 "mark": ["tom"], "set": {"b1": {"ringing": False}},
                 "notes": [["right", "0 EAGAIN, CPU 0.00 s", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: level and edge, the bell that rings one time
            "part": 2,
            "title": "An edge bell rings one time, so Tom takes the full order at once",
            "chips": ["`EPOLLET` on a non-blocking fd", "Level reports again; edge, one time",
                      "6 KB stay, and the client waits"],
            "callout": ["warn", "Rule", "In edge mode, read each socket until EAGAIN before you wait again."],
            "show": ["tom", "t1", "t2", "b1", "b2", "gauge", "count"],
            "set": {"gauge": {"value": .2}, "count": {"total": "1", "marks": 1}, "t2": {"plates": ["full", "full", "full"]}},
            "links": {T_R: "hide", H_T: "hide"},
            "beats": [
                {"say": "Table 2 sends an order of 10 KB in one go. Then it waits for the answer, and sends nothing more.",
                 "voice": "Table two sends an order of ten kilobytes in one go. Then it waits for the answer, and sends nothing more.",
                 "mark": ["t2"], "set": {"b2": {"ringing": True}}, "move": [[B2, "req", 0]],
                 "notes": [["top", "10 KB in the queue", "sand"]]},
                {"say": "Tom reads 4 KB and sits down again. Where are the other 6 KB?",
                 "voice": "Tom reads four kilobytes and sits down again. Where are the other six kilobytes?",
                 "mark": ["tom"], "set": {"t2": {"plates": ["full", "full"]}, "b2": {"ringing": False}},
                 "notes": [["top", "4 KB read, 6 KB left", "plain"]]},
                {"say": "Level-triggered, the default: the bell rings again while data is left, and Tom comes back for the rest.",
                 "mark": ["b2"], "set": {"b2": {"ringing": True}}, "move": [[B2, "req", 0]],
                 "notes": [["left", "level: rings while data is left", "mint"]]},
                {"say": "Edge-triggered: the bell rings one time for each arrival. No new data comes, so the 6 KB wait for ever.",
                 "voice": "Edge-triggered: the bell rings one time for each arrival. No new data comes, so the six kilobytes wait for ever.",
                 "mark": ["b2", "t2"], "set": {"b2": {"ringing": False}},
                 "notes": [["right", "edge: the 6 KB wait for ever", "danger"]]},
                {"say": "So in edge mode, Tom reads until `EAGAIN` before he sits down.",
                 "voice": "So in edge mode, Tom reads until the queue is empty before he sits down.",
                 "mark": ["tom"], "set": {"t2": {"plates": []}}},
            ],
        },
        {   # chapter 4, part 4: Java's Selector and virtual threads
            "part": 3,
            "title": "Java's Selector is Tom with the bells: 19 threads, not 2,028",
            "chips": ["`Selector` or virtual threads", "19 threads, 51 to 53 MB", "A blocking call stops the loop"],
            "show": ["tom", "t1", "t2", "b1", "b2", "gauge", "count"],
            "set": {"gauge": {"value": .9}, "count": {"total": "2028", "marks": 10}},
            "links": {T_R: "hide", H_T: "hide"},
            "beats": [
                {"say": "Java has the same waiters. A platform thread for each connection gave 2,028 threads and 232 to 240 MB.",
                 "voice": "Java has the same waiters. A platform thread for each connection gave over two thousand threads and about two hundred forty megabytes.",
                 "mark": ["count", "gauge"]},
                {"say": "One thread with a `Selector` is Tom with the bells: 19 threads, 51 to 53 MB.",
                 "voice": "One thread with a selector is Tom with the bells: nineteen threads, about fifty-two megabytes.",
                 "mark": ["tom"], "set": {"count": {"total": "19", "marks": 10}, "gauge": {"value": .2}},
                 "move": [[B1, "req", 0], [B2, "req", 400]],
                 "notes": [["top", "a Selector is epoll", "sand"]]},
                {"say": "Nothing in that loop can block. One handler that waits for the bank stops all 2,000 tables.",
                 "voice": "Nothing in that loop can block. One handler that waits for the bank stops all two thousand tables.",
                 "mark": ["tom"],
                 "notes": [["left", "one blocking call stops the loop", "danger"]]},
                {"say": "Virtual threads keep the blocking code and put the bells under it: 33 threads, 73 to 75 MB.",
                 "voice": "Virtual threads keep the blocking code and put the bells under it: thirty-three threads, about seventy-four megabytes.",
                 "mark": ["count", "gauge"], "set": {"count": {"total": "33", "marks": 10}, "gauge": {"value": .3}},
                 "notes": [["right", "virtual: 33 threads, 73 to 75 MB", "mint"]]},
                {"say": "A bell tells Tom that a table is ready. What tells him that a dish is done?",
                 "mark": ["tom"]},
            ],
        },
        {   # chapter 5, part 5: io_uring, the order slips and the tray; back to the first scene
            "part": 4,
            "title": "Order slips go in at the kitchen window, and dishes come back",
            "chips": ["`io_uring_enter` for a group of reads", "186k to 205k reads a second",
                      "Docker's seccomp filter refuses it"],
            "callout": ["insight", "Rule", "epoll tells you a socket is ready. io_uring tells you the work is done."],
            "show": ["tom", "t1", "t2", "b1", "b2", "rail", "hatch"],
            "beats": [
                {"say": "A file on the disk always counts as ready, so a bell cannot watch it: `Errno 1`.",
                 "voice": "A file on the disk always counts as ready, so a bell cannot watch it: epoll refuses it.",
                 "mark": ["hatch"],
                 "notes": [["top", "epoll of a file: Errno 1", "danger"]]},
                {"say": "With io_uring, Tom pins order slips at the kitchen window: the submission queue.",
                 "voice": "With io U ring, Tom pins order slips at the kitchen window: the submission queue.",
                 "mark": ["rail"], "set": {"rail": {"orders": ["4K", "4K", "4K", "4K"]}},
                 "move": [[T_R, "req", 0], [T_R, "req", 300]]},
                {"say": "The kitchen puts each dish on the shelf, the completion queue. One `io_uring_enter` took about 11 reads.",
                 "voice": "The kitchen puts each dish on the shelf, the completion queue. One enter call took about eleven reads.",
                 "mark": ["hatch"], "set": {"hatch": {"items": 4}, "rail": {"orders": []}},
                 "move": [[H_T, "back", 0], [H_T, "back", 300]],
                 "notes": [["right", "186k to 205k reads a second", "mint"]]},
                {"say": "In the everyday Docker box, the seccomp filter refused it: Operation not permitted.",
                 "mark": ["rail"], "set": {"rail": {"closed": True}},
                 "notes": [["left", "everyday box: not permitted", "danger"]]},
                {"say": "Next opening time, 2,000 card readers connect, and Tom serves them all with the bells. Does your container allow io_uring?",
                 "voice": "Next opening time, two thousand card readers connect, and Tom serves them all with the bells. Does your container allow io U ring?",
                 "mark": ["tom"], "set": {"b1": {"ringing": True}}, "move": [[B1, "req", 0], [B2, "req", 400]]},
            ],
        },
    ],
}
