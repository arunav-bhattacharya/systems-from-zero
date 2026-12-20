"""The stage of lesson msg-12: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg12.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop at the morning rush. The barista calls out each drink, and the settlement workers add
   each payment to the payout of its shop.
2. The people: Anna, Ben and Nina, three settlement workers (w1, w2 and w3), and a customer who listens.
3. The stake: the customer leaves, the third call returns 0, and the order p-983 is gone. A slow listener is cut off.
4. The search: one call, from near: who hears it, and what stays after it.
5. The first fix: write each order in the notebook, a stream, where each reader keeps a bookmark. It grows in memory,
   and a worker who crashes leaves lines with its initials that nobody takes.
6. The turn: in a group, each line goes to one worker, who writes initials next to it; XACK crosses them out. A
   recovery loop takes over old initials after an idle time, and past a limit a line goes on the manager's spike.
   Redis 8.2 to 8.8 add commands that act more like a queue. The limit: one key, in memory, on one server.
7. The return: the next morning, nothing is lost. In your code: who takes over the lines of a dead worker?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the barista who calls out a drink is the
loudspeaker of the course (an event for the listeners of that moment), the notebook with bookmarks is the course
picture for a log and its readers, and the manager's spike is the dead-letter topic of the lesson on dead letters. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook stands in the middle, its open face to
the front left. Nina (left) and Anna (right) are a mirror pair behind it, and the customer (left) and Ben (right) are
a mirror pair in front, each with a link to the notebook. The spike stands behind Nina, and the loudspeaker, the
bookmark and the alarm clock stand at the front, below the face of the notebook, so that nothing covers its lines.
"""

PA, PB, PN, PC, HC, NS = "pa", "pb", "pn", "pc", "hc", "ns"

ALL = ["page", "anna", "ben", "nina", "cust", "horn", "spike", "clock", "bm"]
P = lambda t, k="ink", **kw: dict(t=t, k=k, **kw)


def page(*xs, **kw):
    return dict(lines=list(xs), nonum=True, **kw)


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop. An open notebook stands upright in the middle. Nina and Anna stand at desks behind "
           "it, Ben at a desk in front on the right, and a customer in front on the left. The manager's spike stands at "
           "the back. A loudspeaker on a post, a red bookmark and an alarm clock stand at the front.",
    "legend": [["a call", "msg"], ["an entry read", "req"], ["an XACK", "back"], ["a dead letter", "write"]],
    "view": {"wide": [-400, -268, 700, 540], "phone": [-170, -240, 340, 524]},
    "slots": {
        "top": {"wide": [-50, -250], "phone": [0, -222]},
        "left": {"wide": [-250, 250], "phone": [0, 236]},
        "right": {"wide": [150, 250], "phone": [0, 264]},
    },
    "things": {
        "anna": {"kind": "ServiceDesk", "at": [0, 12], "phone": [0, 8], "name": "Anna, w1", "tag": "over",
                 "opts": {"sign": "settle", "skin": "light", "hair": "#6b4a2e", "bun": True, "shirt": "green"}},
        "ben": {"kind": "ServiceDesk", "at": [12, -1], "phone": [8, -1], "name": "Ben, w2",
                "opts": {"sign": "settle", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "horn": {"kind": "Horn", "at": [8, -14], "phone": [5, -8], "name": "Barista's call"},
        "spike": {"kind": "SlipPin", "at": [-12, 10], "phone": [-8, 10], "name": "Manager's spike", "tag": "over",
                  "opts": {"slips": []}},
        "page": {"kind": "LogPage", "at": [0, 0], "phone": [0, 0], "name": "Notebook: a stream",
                 "opts": page()},
        "nina": {"kind": "ServiceDesk", "at": [-12, 0], "phone": [-8, 0], "name": "Nina, w3", "tag": "over",
                 "opts": {"sign": "settle", "skin": "medium", "hair": "#2b211c", "shirt": "orange"}},
        "cust": {"kind": "Person", "at": [-2, -14], "phone": [-1, -8], "name": "Customer",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#a0703c"}},
        "clock": {"kind": "AlarmClock", "at": [15, -10], "phone": [9, -6], "name": "Idle time"},
        "bm": {"kind": "Bookmark", "at": [-4, -18], "phone": None, "name": "Last ID", "opts": {"text": ""}},
    },
    "links": {
        PA: ["page", "anna", {"heads": "end"}],
        PB: ["page", "ben", {"heads": "end"}],
        PN: ["page", "nina", {"heads": "end"}],
        PC: ["page", "cust", {"heads": "end"}],
        HC: ["horn", "cust", {"heads": "end"}],
        NS: ["nina", "spike", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: pub/sub keeps nothing
            "part": 0,
            "title": "A call that nobody hears is gone",
            "chips": ["`SUBSCRIBE` and `PUBLISH`", "PUBLISH returns 1, 1, then 0",
                      "A slow listener is cut off at 32 MB"],
            "show": ALL,
            "links": {PA: "hide", PB: "hide", PN: "hide", PC: "hide", NS: "hide"},
            "beats": [
                {"say": "It is the morning rush at your coffee shop. The barista calls out each drink when it is ready.",
                 "mark": ["horn"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0]],
                 "notes": [["top", "the call: PUBLISH to a channel", "sand"]]},
                {"say": "A customer who listens hears it. In the code, PUBLISH returns 1: one listener.",
                 "voice": "A customer who listens hears it. In the code, publish returns one: one listener.",
                 "mark": ["cust"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0]],
                 "notes": [["left", "PUBLISH returned 1, then 1", "plain"]]},
                {"say": "Then the customer leaves. The third call returns 0, and p-983 is gone.",
                 "voice": "Then the customer leaves. The third call returns zero, and P nine eight three is gone.",
                 "mark": ["horn"], "remove": ["cust"], "set": {"horn": {"on": True}},
                 "notes": [["left", "PUBLISH returned 0; nothing stored", "danger"]]},
                {"say": "A slow listener is cut off too, at 32 MB of unread calls.",
                 "voice": "A slow listener is cut off too, at thirty-two megabytes of unread calls.",
                 "mark": ["horn"], "remove": ["cust"],
                 "notes": [["left", "client-output-buffer-limit: 32 MB", "danger"]]},
                {"say": "So pub/sub fits a status screen that can load again. What if a lost payment costs money?",
                 "voice": "So pub sub fits a status screen that can load again. What if a lost payment costs money?",
                 "mark": ["horn"], "remove": ["cust"],
                 "notes": [["top", "at-most-once: a lost call is gone", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: a stream is a log in one key
            "part": 1,
            "title": "Write each order in the notebook",
            "chips": ["`XADD`, `XRANGE`, `XREAD`", "IDs like `1797788392162-0`; the trim drops p-981",
                      "A stream lives in memory on one server"],
            "show": ALL,
            "set": {"page": page(P("p-981"), P("p-982"), P("p-983"))},
            "links": {PA: "hide", PB: "hide", PN: "hide", NS: "hide"},
            "beats": [
                {"say": "So each order goes into the notebook. In the code, XADD adds an entry to a stream.",
                 "voice": "So each order goes into the notebook. In the code, X add adds an entry to a stream.",
                 "mark": ["page"], "set": {"page": page(P("p-981"), P("p-982"), P("p-983", "new"))},
                 "links": {PC: "hide"},
                 "notes": [["top", "the notebook: a stream in one key", "sand"]]},
                {"say": "Each entry gets an ID: the clock in milliseconds, a dash, and a counter.",
                 "mark": ["page"], "links": {PC: "hide"},
                 "notes": [["top", "1797788392162-0: clock time, counter", "plain"]]},
                {"say": "A read deletes nothing. The customer keeps a bookmark at the last ID and reads on from there after a break.",
                 "mark": ["cust"], "set": {"bm": {"text": "", "fresh": True}},
                 "move": [[PC, "req", 0], [PC, "req", 500]],
                 "notes": [["left", "XREAD from the last ID: nothing missed", "mint"]]},
                {"say": "The notebook grows in memory, so trim it. XTRIM with MAXLEN 2 drops the oldest, p-981.",
                 "voice": "The notebook grows in memory, so trim it. X trim with a max length of two drops the oldest, P nine eight one.",
                 "mark": ["page"], "set": {"page": page(P("p-981", "gone"), P("p-982"), P("p-983")), "bm": {"text": ""}},
                 "links": {PC: "hide"},
                 "notes": [["left", "XTRIM payments MAXLEN 2 printed 1", "plain"]]},
                {"say": "Now the settlement workers share one notebook. How do they split the lines?",
                 "mark": ["anna", "ben"], "set": {"page": page(P("p-982"), P("p-983")), "bm": {"text": ""}},
                 "links": {PC: "hide"}},
            ],
        },
        {   # chapter 3, part 3: a group and its pending list
            "part": 2,
            "title": "Initials mark who took each line",
            "chips": ["`XREADGROUP ... >`, then `XACK`", "w1: 1-1, 1-2; w2: 1-3, 1-4; 4 pending",
                      "A crash before XACK settles a line again"],
            "callout": ["insight", "Rule", "Key each settlement by the payment id: a line can come back."],
            "show": ALL,
            "set": {"page": page(P("1-1"), P("1-2"), P("1-3"), P("1-4")), "bm": {"text": ""}},
            "links": {PN: "hide", PC: "hide", NS: "hide"},
            "beats": [
                {"say": "Anna and Ben read as one group. Each line goes to one worker, who writes initials next to it.",
                 "mark": ["page"], "move": [[PA, "req", 0], [PB, "req", 500]],
                 "set": {"page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2"), P("1-4", i="w2"))},
                 "notes": [["top", "the group settlers: each entry once", "sand"]]},
                {"say": "Anna gets 1-1 and 1-2, and Ben gets 1-3 and 1-4. A third read of Ben returns nil.",
                 "voice": "Anna gets the first two lines, and Ben gets the next two. A third read of Ben returns nil.",
                 "mark": ["ben"],
                 "set": {"page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2"), P("1-4", i="w2"))},
                 "notes": [["right", "XPENDING: 4 pending, 2 and 2", "plain"]]},
                {"say": "The initials are the pending entries list. Ben confirms 1-3 and 1-4 with XACK, which crosses them out.",
                 "voice": "The initials are the pending entries list. Ben confirms lines three and four with X ack, which crosses them out.",
                 "mark": ["page"], "move": [[PB, "back", 0, "back"]],
                 "set": {"page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2", done=True), P("1-4", i="w2", done=True))},
                 "notes": [["right", "XACK returned 2", "mint"]]},
                {"say": "A read with ID 0 returns 1-1 and 1-2 of Anna again, with a count of 2.",
                 "voice": "A read with I D zero returns the two lines of Anna again, with a count of two.",
                 "mark": ["anna"], "move": [[PA, "req", 0]],
                 "set": {"page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2", done=True), P("1-4", i="w2", done=True))},
                 "notes": [["left", "read with 0: own pending entries", "plain"]]},
                {"say": "Then Anna crashes, and two lines keep the initials of Anna.",
                 "mark": ["anna"], "set": {"anna": {"sleep": True}, "page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2", done=True), P("1-4", i="w2", done=True))},
                 "notes": [["left", "at-least-once: 1-1 can settle again", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: claim a dead worker's entries
            "part": 3,
            "title": "Take over old initials after a wait",
            "chips": ["`XAUTOCLAIM settle settlers w3 30000 0-0`", "0 claimed at once; 3 after 1.1 s",
                      "A poison entry is claimed without end"],
            "show": ALL,
            "set": {"anna": {"sleep": True}, "bm": {"text": ""},
                    "page": page(P("p-1", i="w1"), P("p-2", i="w1"), P("p-3", i="w1"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
            "links": {PC: "hide"},
            "beats": [
                {"say": "In the demo, Anna reads 3 entries and crashes. Ben reads 2 and confirms them.",
                 "voice": "In the demo, Anna reads three entries and crashes. Ben reads two and confirms them.",
                 "mark": ["anna"], "move": [[PA, "req", 0], [PB, "req", 400], [PB, "back", 1200, "back"]],
                 "links": {NS: "hide"}},
                {"say": "Nina asks for entries idle for at least 1000 ms. The first try claims 0.",
                 "voice": "Nina asks for entries idle for at least one thousand milliseconds. The first try claims zero.",
                 "mark": ["clock"], "links": {NS: "hide"},
                 "notes": [["right", "idle 5 ms: not idle long enough", "plain"]]},
                {"say": "1.1 seconds later, Nina claims all 3. The initials change to w3, and each count goes to 2.",
                 "voice": "One point one seconds later, Nina claims all three. The initials change to W three, and each count goes to two.",
                 "mark": ["nina"], "set": {"clock": {"ringing": True},
                                           "page": page(P("p-1", i="w3"), P("p-2", i="w3"), P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
                 "move": [[PN, "req", 0], [PN, "req", 400], [PN, "req", 800]], "links": {NS: "hide"},
                 "notes": [["right", "claimed 3; next cursor 0-0", "mint"]]},
                {"say": "Redis never acts on the count, so a poison entry is claimed again and again.",
                 "mark": ["page"], "links": {NS: "hide"},
                 "set": {"page": page(P("p-1", "red", i="w3"), P("p-2", i="w3"), P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
                 "notes": [["top", "no timer, no limit: that is your code", "danger"]]},
                {"say": "Past a limit, copy it to a dead-letter stream and XACK it in one MULTI/EXEC. Can Redis do more?",
                 "voice": "Past a limit, copy it to a dead-letter stream and X ack it in one multi exec block. Can Redis do more?",
                 "mark": ["spike"], "move": [[NS, "write", 0]],
                 "set": {"spike": {"slips": ["p-1"]},
                         "page": page(P("p-1", "gone"), P("p-2", i="w3"), P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
                 "notes": [["right", "the spike: a dead-letter stream", "sand"]]},
            ],
        },
        {   # chapter 5, part 5: Redis 8.2 to 8.8; back to the first scene
            "part": 4,
            "title": "Redis 8 moves the stream toward a queue",
            "chips": ["`XACKDEL`, `CLAIM`, `IDMP`, `XNACK`", "XNACK FAIL: 1-1 back, delivery count 2",
                      "Still one key, in memory, on one server"],
            "callout": ["warn", "Rule", "A history that many teams read again belongs in Kafka."],
            "show": ALL,
            "set": {"anna": {"sleep": True}, "bm": {"text": ""}, "spike": {"slips": ["p-1"]},
                    "page": page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-5"))},
            "links": {PC: "hide", NS: "hide"},
            "beats": [
                {"say": "Redis 8.2 to 8.8 added four commands. XNACK gives a line back, and FAIL keeps its count.",
                 "voice": "Redis eight point two to eight point eight added four commands. X nack gives a line back, and fail keeps its count.",
                 "mark": ["page"], "set": {"page": page(P("1-1"), P("1-2", i="w1"), P("1-5"))},
                 "notes": [["top", "FAIL is the RELEASE of a share group", "sand"]]},
                {"say": "A read with CLAIM returns old lines first, then new ones: one loop for both.",
                 "voice": "A read with claim returns old lines first, then new ones: one loop for both.",
                 "mark": ["nina"], "move": [[PN, "req", 0], [PN, "req", 500]],
                 "set": {"page": page(P("1-1", i="w3"), P("1-2", i="w1"), P("1-5", i="w3"))},
                 "notes": [["right", "1-1 first, then the new 1-5", "plain"]]},
                {"say": "IDMP makes a retry of XADD add nothing. XACKDEL confirms and deletes in one step.",
                 "voice": "I D M P makes a retry of X add add nothing. X ack del confirms and deletes in one step.",
                 "mark": ["page"], "move": [[PN, "back", 0, "back"]],
                 "set": {"page": page(P("1-2", i="w1"))},
                 "notes": [["right", "XACKDEL: only 1-2 of w1 stays pending", "mint"]]},
                {"say": "But the notebook stays one key, in memory, on one server.",
                 "mark": ["page"], "set": {"page": page(P("1-2", i="w1"))},
                 "notes": [["top", "one key, in memory, on one server", "danger"]]},
                {"say": "The next morning, nothing is lost. In your code, who takes over the lines of a dead worker?",
                 "mark": ["horn"], "set": {"horn": {"on": True}, "anna": {"sleep": False}, "page": page(P("1-2", i="w1"))},
                 "links": {PC: "solid"}, "move": [[HC, "msg", 0], [PC, "req", 600]],
                 "notes": [["top", "who claims the lines of a dead worker?", "mint"]]},
            ],
        },
    ],
}
