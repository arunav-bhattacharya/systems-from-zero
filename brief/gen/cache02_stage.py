"""The stage of lesson cache-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the post office of your payments service, with one clerk for all windows (Redis). The pods of the
   service bring their questions to the windows: was this payment already charged?
2. The people: Rosa, the one clerk (the main thread), and the two pods of the service, pod A and pod B, at their
   windows.
3. The stake: a retry reaches pod B, and pod B must know at once what pod A did. One slow job makes each window wait,
   and the nightly count of payments comes out wrong.
4. The search: one job, from near: Rosa takes the next window that has paper, does the whole job, puts the reply out,
   and takes the next window.
5. The first fix: more hands. A clerk for each window needs a lock for each parcel. Helpers (I/O threads) move paper,
   and they never make one job faster. "Each command is atomic" read as "my code is atomic": GET, add one, SET loses
   counts.
6. The turn: one clerk does whole jobs and needs no lock. Each form gives each length first (RESP). One job does the
   read, the add and the write (INCR).
7. The return: the next night, each run of the count prints 8000. In your code: where do you GET, then SET?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the post office of the lesson on JDBC,
now with one clerk for all windows, as the note brief/retrofit/cache-02.md names it. The lesson on Redis
transactions (txn-06) uses the same clerk Rosa and the same two pods. The windows are the connections, a job is a
command. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Rosa is on the centre line. Pod A (left, link along
u = -3) and pod B (right, link along v = 3) are a mirror pair. The helpers (left, link along v = 3) and the hash table
(right, link along u = -3) are a mirror pair at the back. The counter card is on the centre line in front, and the
hourglass (step 2) and the form (step 4) take one place on the centre line at the front.
"""

A, B, H, T = "a", "b", "h", "t"   # pod A-Rosa, pod B-Rosa, Rosa-helpers, Rosa-hash table

ALL = ["rosa", "pa", "pb", "trays", "card"]
FORM = {"title": "form", "rows": ["*2", "$3 GET", "$10"], "color": "#f5c95c"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric post office with one clerk, Rosa, at a counter in the middle. Pod A stands at a window on the "
           "left, and pod B on the right. A rack of cubbies, the hash table, stands behind on the right, and a paper "
           "tally for the count of payments stands in front.",
    "legend": [["a command from a pod", "req"], ["a reply", "back"], ["a chore for a helper", "msg"]],
    "view": {"wide": [-350, -186, 700, 410], "phone": [-170, -236, 340, 506]},
    "slots": {
        "top": {"wide": [0, -168], "phone": [0, -218]},
        "left": {"wide": [-215, 196], "phone": [0, 214]},
        "right": {"wide": [215, 196], "phone": [0, 244]},
    },
    "things": {
        "rosa": {"kind": "PostCounter", "at": [-3, 3], "phone": [-3, 3], "name": "Rosa, the clerk",
                 "opts": {"parcel": False, "skin": "medium", "hair": "#2b211c", "bun": True}},
        "pa": {"kind": "Person", "at": [-3, -8], "phone": [-3, -7], "name": "Pod A",
               "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "phone", "skin": "light",
                        "hair": "#5a3a24"}},
        "pb": {"kind": "Person", "at": [8, 3], "phone": [7, 3], "name": "Pod B",
               "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "phone", "skin": "deep",
                        "hair": "#1f1a17"}},
        "helpers": {"kind": "HelperRow", "at": [-9, 3], "phone": [-8, 3], "name": "Helpers", "tag": "over",
                    "opts": {"place": "bench", "people": ["idle", "idle", "idle"]}},
        "trays": {"kind": "Trays", "at": [-3, 9], "phone": [-3, 8], "name": "Hash table", "tag": "over",
                  "opts": {"bins": [{"n": 2}, {"n": 1}, {"n": 3}, {"n": 1}, {"n": 2}, {"n": 1}]}},
        "card": {"kind": "Tally", "at": [4, -4], "phone": [4, -4], "name": "auths:today",
                 "opts": {"total": "0", "marks": 0}},
        "glass": {"kind": "Hourglass", "at": [7, -7], "phone": [7, -7], "name": "A slow job"},
        "form": {"kind": "NoteCard", "at": [7, -7], "phone": [6, -6], "name": "RESP form", "opts": FORM},
    },
    "links": {
        A: ["pa", "rosa", {"heads": "both"}],
        B: ["pb", "rosa", {"heads": "both"}],
        H: ["rosa", "helpers", {"heads": "end"}],
        T: ["rosa", "trays", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: memory skips the machinery of disks
            "part": 0,
            "title": "Bookkeeping, not RAM, slows a database",
            "chips": ["Redis: plain structures in memory", "Shore: 640 a second, then about 12,700",
                      "A GET round trip: 229 to 250 microseconds"],
            "show": ALL,
            "set": {"card": {"total": "0", "marks": 0}},
            "links": {H: "hide"},
            "beats": [
                {"say": "A card reader gets no answer and retries. The retry reaches pod B, a copy of your service.",
                 "mark": ["pb"], "move": [[B, "req", 0]],
                 "notes": [["top", "was this payment already charged?", "danger"]]},
                {"say": "Pod B must know at once if pod A charged it. So both ask one shared map: Redis.",
                 "mark": ["rosa"], "move": [[A, "req", 0], [B, "req", 300], [A, "back", 900, "back"], [B, "back", 1200, "back"]],
                 "notes": [["left", "a HashMap in one pod: invisible to others", "plain"]]},
                {"say": "Why is it fast? A disk database spent most of its work on bookkeeping, even in RAM.",
                 "mark": ["rosa"],
                 "notes": [["right", "buffer manager 34.6%, locks 16.3%", "plain"]]},
                {"say": "With that bookkeeping taken out, one thread did about 12,700 transactions a second, not 640.",
                 "voice": "With that bookkeeping taken out, one thread did about twelve thousand seven hundred transactions a second, not six hundred forty.",
                 "mark": ["rosa"],
                 "notes": [["right", "640 a second, then about 12,700", "mint"]]},
                {"say": "In the code, Rosa keeps plain hash tables in memory. How does one clerk serve each window?",
                 "mark": ["trays"], "move": [[T, "back", 0, "back"]],
                 "notes": [["top", "an in-memory store: plain structures", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: one thread runs each command to its end
            "part": 1,
            "title": "One clerk runs each job to its end",
            "chips": ["The event loop and `epoll_wait`", "Each command is atomic, with no lock",
                      "One 3-second command stops each client"],
            "callout": ["insight", "Rule", "Each command is atomic, and a slow one makes each client wait."],
            "show": ALL,
            "set": {"card": {"total": "0", "marks": 0}},
            "links": {H: "hide"},
            "beats": [
                {"say": "A clerk for each window needs locks, or two counts of 41 both become 42.",
                 "voice": "A clerk for each window needs locks, or two counts of forty-one both become forty-two.",
                 "mark": ["card"],
                 "notes": [["top", "a thread for each connection: locks", "danger"]]},
                {"say": "So Rosa works alone. She asks which windows have paper waiting, and sleeps until one does.",
                 "mark": ["rosa"],
                 "notes": [["left", "epoll_wait: which ones have bytes?", "sand"]]},
                {"say": "She does one whole job, puts the reply out, and takes the next window. In the code, that is the event loop.",
                 "mark": ["rosa"],
                 "move": [[A, "req", 0], [A, "back", 700, "back"], [B, "req", 1200], [B, "back", 1900, "back"]]},
                {"say": "So no client ever sees a job half done. But a job of 3 seconds makes each window wait 3 seconds.",
                 "voice": "So no client ever sees a job half done. But a job of three seconds makes each window wait three seconds.",
                 "mark": ["glass"], "add": ["glass"], "move": [[A, "req", 0], [B, "req", 300]],
                 "notes": [["right", "KEYS *: each client waits", "danger"]]},
                {"say": "A GET takes about 0.3 microseconds of her time. Can helpers make her faster?",
                 "voice": "A get takes about zero point three microseconds of her time. Can helpers make her faster?",
                 "mark": ["rosa"], "remove": ["glass"]},
            ],
        },
        {   # chapter 3, part 3: more threads, and one runs commands
            "part": 2,
            "title": "Helpers move paper; only Rosa runs jobs",
            "chips": ["`io-threads` (default 1), `UNLINK`", "Six threads, and one runs commands",
                      "I/O threads do nothing for one slow `HGETALL`"],
            "show": ALL + ["helpers"],
            "set": {"card": {"total": "0", "marks": 0}, "helpers": {"people": ["idle", "idle", "idle"]}},
            "beats": [
                {"say": "Rosa is not alone: the lab server had six threads. Only her thread runs commands.",
                 "mark": ["helpers"],
                 "notes": [["top", "six threads, one runs commands", "plain"]]},
                {"say": "After `UNLINK`, a helper frees the memory of a huge key. A plain `DEL` makes Rosa do it while each window waits.",
                 "voice": "After unlink, a helper frees the memory of a huge key. A plain del makes Rosa do it while each window waits.",
                 "mark": ["helpers"], "set": {"helpers": {"people": ["chop", "idle", "idle"]}},
                 "move": [[H, "msg", 0]],
                 "notes": [["left", "UNLINK: bio_lazy_free frees it", "mint"]]},
                {"say": "Helpers can also read and write the paper for many windows. In the code, those are the I/O threads, off by default.",
                 "voice": "Helpers can also read and write the paper for many windows. In the code, those are the I O threads, off by default.",
                 "mark": ["helpers"], "set": {"helpers": {"people": ["chop", "chop", "chop"]}},
                 "move": [[H, "msg", 0], [A, "req", 300], [B, "req", 600]],
                 "notes": [["right", "io-threads: 1 by default", "plain"]]},
                {"say": "But a helper never runs a job, and never makes one job faster.",
                 "mark": ["rosa"]},
                {"say": "So which step is busy: the paper or the job? And what does the paper look like?",
                 "mark": ["pa"], "set": {"helpers": {"people": ["idle", "idle", "idle"]}}},
            ],
        },
        {   # chapter 4, part 4: commands travel as RESP
            "part": 3,
            "title": "Each form gives each length first",
            "chips": ["RESP: `*2`, `$3 GET`, `$10 payment:42`", "After `HELLO 3`, `%2` in place of `*4`",
                      "A reply type that surprises your code"],
            "show": ["rosa", "pa", "pb", "trays", "form"],
            "set": {"card": {"total": "0", "marks": 0}},
            "links": {H: "hide"},
            "beats": [
                {"say": "Paper reaches a window with no marks between forms. Two forms can come in one read, or half of one.",
                 "mark": ["pa"], "move": [[A, "req", 0], [A, "req", 250]]},
                {"say": "So each form gives its length first: an array of 2, then a string of 3 bytes, GET.",
                 "voice": "So each form gives its length first: an array of two, then a string of three bytes, get.",
                 "mark": ["form"],
                 "notes": [["left", "*2, then $3 GET", "sand"]]},
                {"say": "Then a string of 10 bytes, `payment:42`. In the code, that is RESP.",
                 "voice": "Then a string of ten bytes, payment forty-two. In the code, that is R E S P.",
                 "mark": ["form"],
                 "notes": [["top", "RESP: each length first", "sand"]]},
                {"say": "After `HELLO 3`, a hash comes back as a map, `%2`. It is not a flat list, `*4`.",
                 "voice": "After hello three, a hash comes back as a map of two pairs. It is not a flat list of four.",
                 "mark": ["pb"], "move": [[B, "back", 0, "back"]],
                 "notes": [["right", "HELLO 3: %2 in place of *4", "plain"]]},
                {"say": "You rarely read it yourself. But who writes these forms for your Java code?",
                 "mark": ["pa"]},
            ],
        },
        {   # chapter 5, part 5: Jedis, Lettuce, and the lost counts; back to the first scene
            "part": 4,
            "title": "GET, then SET kept 1 count in 5",
            "chips": ["A Jedis pool of 8, or one Lettuce connection", "8,000 calls left 1,644, 1,639 and 1,612",
                      "Atomic is one command, not three"],
            "callout": ["warn", "Rule", "Use one command, such as INCR, or a script."],
            "show": ALL,
            "set": {"card": {"total": "0", "marks": 0}},
            "links": {H: "hide"},
            "beats": [
                {"say": "Jedis lends each call one of 8 open windows. Lettuce lets many calls share one window.",
                 "voice": "Jedis lends each call one of eight open windows. Lettuce lets many calls share one window.",
                 "mark": ["pa", "pb"],
                 "notes": [["left", "Jedis: a pool of 8 connections", "plain"], ["right", "Lettuce: one shared connection", "plain"]]},
                {"say": "A nightly job counts payments from 8 threads: GET, add one, SET.",
                 "voice": "A nightly job counts payments from eight threads: get, add one, set.",
                 "mark": ["card"], "move": [[A, "req", 0], [B, "req", 200], [A, "back", 700, "back"], [B, "back", 900, "back"]]},
                {"say": "We expect 8,000. Three runs print 1,644, 1,639 and 1,612.",
                 "voice": "We expect eight thousand. Three runs print one thousand six hundred forty-four, one thousand six hundred thirty-nine, and one thousand six hundred twelve.",
                 "mark": ["card"], "set": {"card": {"total": "1,644", "marks": 3}},
                 "notes": [["top", "8,000 calls, 1,644 counted", "danger"]]},
                {"say": "Between a GET and its SET, Rosa served other windows. `INCR` does the read, the add and the write as one job.",
                 "voice": "Between a get and its set, Rosa served other windows. Incr does the read, the add and the write as one job.",
                 "mark": ["rosa"], "move": [[A, "req", 0], [A, "back", 600, "back"]]},
                {"say": "Next night, each run prints 8000. Where does your code GET, then SET?",
                 "voice": "Next night, each run prints eight thousand. Where does your code get, then set?",
                 "mark": ["card"], "set": {"card": {"total": "8000", "marks": 5}},
                 "notes": [["top", "INCR: 8000 in each run", "mint"]]},
            ],
        },
    ],
}
