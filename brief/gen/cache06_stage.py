"""The stage of lesson cache-06: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop on a sale day. The fraud check reads the details of shop m-17 at each payment. The
   notebook in the back office is the database, and the sticky note by the till is the cache entry.
2. The people: Ben, the clerk who reads the note first and walks to the notebook on a miss (cache-aside), and Anna, who
   changes the notebook (the writer). The other clerks are the other copies of the app.
3. The stake: a walk to the notebook takes 133 ms, and a look at the note 0.6 ms. When the note of the busiest shop
   comes down, 100 clerks walk to the notebook at once.
4. The search: one note from near: who puts it up, who takes it down, and when it comes down.
5. The first fix that fails: after a change, each writer puts its new line on the note (SET). Two notes arrive in the
   wrong order, and the old name stays. Notes that go up together also come down together.
6. The turn: commit, then take the note down. Spread the dates, and note the missing shops. The first clerk says "I am
   on it" (single-flight), and across copies Ben's initials go on the empty place (a Redis lock). A clerk refreshes
   early at random (XFetch).
7. The return: on the next sale day, one clerk refreshes the busiest note a little before its date, and the others read
   the old note. In your code: who reloads your hottest key when it expires?

The picture is the analogy of the lesson (brief/retrofit/cache-06.md): the café notebook and the sticky note by the
till of cache-01 and cache-07 (the notebook is the record, the note is the cache entry), with the same objects as
cache-07: the note place by the till, initials on the empty place for a lock, and the hourglass for the TTL. Each
number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line at the back, the note
by the till in the middle, and the hourglass (the TTL) at the front. Ben (left) and Anna (right) are a mirror pair:
each has a link to the notebook and to the note. The other clerks (front left) and the till (front right) are a second
mirror pair, each with a link to the note.
"""

B_B, B_N, A_B, A_N, C_N, T_N = "bb", "bn", "ab", "an", "cn", "tn"

PEOPLE = {
    "ben": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "deep", "hair": "#1f1a17"},
    "anna": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light", "hair": "#6b4a2e"},
}


def N(o):
    """The full state of the note by the till: each step and beat gives it whole, so nothing leaks from a beat before."""
    d = {"text": None, "ver": None, "empty": False, "initials": None, "tomb": False, "bad": False, "fresh": False}
    d.update(o)
    return d


BASE = ["book", "note", "ben", "anna", "clerks", "till", "glass"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop counter. An open notebook lies at the back. In the middle, a small board by the till "
           "holds one sticky note with the name of a shop. Ben stands on the left and Anna on the right, each between "
           "the notebook and the note. A group of other clerks stands at the front left, and the till at the front right. "
           "An hourglass for the time to live stands at the front.",
    "legend": [["a read", "req"], ["an answer", "back"], ["a note goes up (SET)", "write"],
               ["a note comes down (DEL)", "kill"], ["a walk to the notebook", "heavy"]],
    "view": {"wide": [-350, -222, 700, 424], "phone": [-170, -236, 340, 492]},
    "slots": {
        "top": {"wide": [0, -196], "phone": [0, -212]},
        "left": {"wide": [-232, 150], "phone": [0, 200]},
        "right": {"wide": [232, 150], "phone": [0, 228]},
    },
    "things": {
        "book": {"kind": "Ledger", "at": [-9, 9], "phone": [-8, 8], "name": "Notebook", "tag": "over",
                 "opts": {"rows": 6, "fresh": False}},
        "note": {"kind": "TillNote", "at": [0, 0], "phone": [0, 0], "name": "Note by the till",
                 "opts": {"text": "m-17"}},
        "ben": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Ben", "opts": PEOPLE["ben"]},
        "anna": {"kind": "Person", "at": [0, 9], "phone": [0, 8], "name": "Anna", "opts": PEOPLE["anna"]},
        "clerks": {"kind": "Crowd", "at": [0, -9], "phone": [0, -8], "name": "Other clerks", "opts": {"people": 5}},
        "till": {"kind": "Till", "at": [9, 0], "phone": [8, 0], "name": "Till"},
        "glass": {"kind": "Hourglass", "at": [9, -9], "phone": [8, -8], "name": "TTL"},
    },
    "links": {
        B_B: ["ben", "book", {"heads": "both"}],
        B_N: ["ben", "note", {"heads": "both"}],
        A_B: ["anna", "book", {"heads": "end"}],
        A_N: ["anna", "note", {"heads": "end"}],
        C_N: ["clerks", "note", {"heads": "end"}],
        T_N: ["till", "note", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: cache-aside, and the hit ratio
            "part": 0,
            "title": "Read the note first, walk on a miss",
            "chips": ["`GET`, then `SET merchant:m-17 <row> EX 3600`", "Miss 132.57 to 137.56 ms, hit 0.49 to 1.79 ms",
                      "The TTL is how long a wrong name lives"],
            "show": BASE,
            "set": {"note": N({"empty": True})},
            "links": {A_B: "hide", A_N: "hide", C_N: "hide"},
            "beats": [
                {"say": "On a sale day, the fraud check reads shop `m-17` at each payment.",
                 "voice": "On a sale day, the fraud check reads shop M seventeen at each payment.",
                 "mark": ["book"], "move": [[T_N, "req", 0]],
                 "notes": [["top", "the notebook: the database", "sand"]]},
                {"say": "Ben reads the note by the till first. On a miss, he walks to the notebook.",
                 "mark": ["ben"], "set": {"note": N({"text": "m-17"})},
                 "move": [[B_N, "req", 0], [B_B, "heavy", 600], [B_B, "back", 1500, "back"], [B_N, "write", 2400]]},
                {"say": "In the code, that is cache-aside. A miss took about 133 ms, a hit about 0.6 ms.",
                 "voice": "In the code, that is cache-aside. A miss took about one hundred thirty-three milliseconds, a hit about zero point six.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17"})}, "move": [[T_N, "req", 0], [T_N, "back", 700, "back"]],
                 "notes": [["left", "miss 133 ms, hit 0.6 ms", "plain"]]},
                {"say": "So the hit ratio decides: 95% hits give 7.2 ms a read.",
                 "voice": "So the hit ratio decides: ninety-five percent hits give seven point two milliseconds a read.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17"})},
                 "notes": [["left", "95% hits: 7.2 ms; 99%: 1.9 ms", "mint"]]},
                {"say": "The date on the note also limits how long an old name stays. Then Anna renames the shop.",
                 "mark": ["glass"], "set": {"note": N({"text": "m-17"})},
                 "notes": [["right", "EX 3600: an old name lives an hour", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: commit, then take the note down
            "part": 1,
            "title": "Take the note down, never rewrite it",
            "chips": ["Commit, then `DEL merchant:m-17`", "Two deletes in any order leave one empty place",
                      "Two SETs can swap, and v1 stays"],
            "callout": ["insight", "Rule", "Commit, then delete the cached copy. Never write the new row into it."],
            "show": BASE,
            "set": {"note": N({"text": "m-17"})},
            "links": {C_N: "hide"},
            "beats": [
                {"say": "Anna commits v1, and a second save commits v2. Each writer puts its line on the note.",
                 "voice": "Anna commits version one, and a second save commits version two. Each writer puts its line on the note.",
                 "mark": ["anna"], "move": [[A_B, "write", 0], [A_N, "write", 900], [B_N, "write", 1300]]},
                {"say": "The notes arrive as v2, then v1. The old line stays until the date runs out.",
                 "voice": "The notes arrive as version two, then version one. The old line stays until the date runs out.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17", "ver": "v1", "bad": True})},
                 "notes": [["right", "SET v2, then SET v1: v1 stays", "danger"]]},
                {"say": "So Anna commits first, and then takes the note down. Two deletes in any order leave one empty place.",
                 "mark": ["anna"], "set": {"note": N({"empty": True})}, "move": [[A_B, "write", 0], [A_N, "kill", 900]],
                 "notes": [["right", "commit, then DEL: the place stays empty", "mint"]]},
                {"say": "The next read loads v2. In the code, that is cache-aside: commit, then delete.",
                 "voice": "The next read loads version two. In the code, that is cache-aside: commit, then delete.",
                 "mark": ["ben"], "set": {"note": N({"text": "m-17", "ver": "v2", "fresh": True})},
                 "move": [[B_B, "heavy", 0], [B_B, "back", 900, "back"], [B_N, "write", 1700]]},
                {"say": "Write-behind writes the notebook later. Keep it away from money.",
                 "mark": ["book"], "set": {"note": N({"text": "m-17", "ver": "v2"})},
                 "notes": [["top", "write-behind: keep it away from money", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: jitter, and a marker for a missing shop
            "part": 2,
            "title": "Spread the dates, and note the misses",
            "chips": ["`3600 × (1 ± 0.1)` s, and a `<missing>` marker", "Busiest minute: 10,000 keys, then 879",
                      "Each unknown id reaches the database"],
            "show": BASE,
            "set": {"note": N({"text": "m-17", "ver": "v2"})},
            "links": {A_B: "hide", A_N: "hide"},
            "beats": [
                {"say": "After a restart, the clerks put up 50,000 notes in one minute, each dated one hour ahead.",
                 "voice": "After a restart, the clerks put up fifty thousand notes in one minute, each dated one hour ahead.",
                 "mark": ["clerks"], "move": [[C_N, "write", 0], [B_N, "write", 300]]},
                {"say": "An hour later, they all come down in the same minute, and each read misses.",
                 "mark": ["glass"], "set": {"note": N({"empty": True})},
                 "move": [[B_B, "heavy", 0], [B_B, "heavy", 400]],
                 "notes": [["right", "flat TTL: 10,000 keys in minute 60", "danger"]]},
                {"say": "So each date is one hour, plus or minus 10%. The busiest minute fell to 879 keys.",
                 "voice": "So each date is one hour, plus or minus ten percent. The busiest minute fell to eight hundred seventy-nine keys.",
                 "mark": ["glass"], "set": {"note": N({"text": "m-17"})},
                 "notes": [["right", "with jitter: 879 in the busiest minute", "mint"]]},
                {"say": "A scraper asks for shops that do not exist. Each lookup walks to the notebook.",
                 "mark": ["clerks"], "set": {"note": N({"empty": True})},
                 "move": [[C_N, "req", 0], [B_B, "heavy", 700]],
                 "notes": [["left", "cache penetration: nothing to cache", "danger"]]},
                {"say": "In the code, Ben notes a missing shop for 60 seconds. Then the busiest note comes down.",
                 "voice": "In the code, Ben notes a missing shop for sixty seconds. Then the busiest note comes down.",
                 "mark": ["note"], "set": {"note": N({"text": "missing"})},
                 "notes": [["left", "a <missing> marker for 60 seconds", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: the stampede, single-flight and the Redis lock
            "part": 3,
            "title": "One clerk loads, the others wait",
            "chips": ["`SET lock:merchant:m-17 <token> NX PX 2000`", "100 database calls, then 1",
                      "4 pods with single-flight still make 4 calls"],
            "show": BASE,
            "set": {"note": N({"empty": True})},
            "links": {A_B: "hide", A_N: "hide"},
            "beats": [
                {"say": "The note of the busiest shop comes down, and its reload takes 200 ms.",
                 "voice": "The note of the busiest shop comes down, and its reload takes two hundred milliseconds.",
                 "mark": ["note"], "move": [[C_N, "req", 0], [B_N, "req", 200]]},
                {"say": "Each request that misses walks to the notebook. 100 misses made 100 database calls.",
                 "voice": "Each request that misses walks to the notebook. One hundred misses made one hundred database calls.",
                 "mark": ["clerks"], "move": [[B_B, "heavy", 0], [B_B, "heavy", 250], [B_B, "heavy", 500], [B_B, "heavy", 750]],
                 "notes": [["left", "a stampede: 100 misses, 100 queries", "danger"]]},
                {"say": "So the first clerk says: I am on it, wait. In the code, single-flight took 100 calls down to 1.",
                 "voice": "So the first clerk says: I am on it, wait. In the code, single-flight took one hundred calls down to one.",
                 "mark": ["ben"], "move": [[B_B, "heavy", 0], [B_B, "back", 900, "back"]],
                 "notes": [["left", "single-flight: 1 call in one program", "mint"]]},
                {"say": "But 4 copies of the app made 4 calls. So Ben writes his initials on the empty place.",
                 "voice": "But four copies of the app made four calls. So Ben writes his initials on the empty place.",
                 "mark": ["note"], "set": {"note": N({"empty": True, "initials": "BEN"})}, "move": [[B_N, "write", 0]]},
                {"say": "That is a Redis lock with `NX PX 2000`. Across 4 pods, it made 1 call.",
                 "voice": "That is a Redis lock that ends after two seconds. Across four pods, it made one call.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17", "fresh": True})},
                 "move": [[B_B, "heavy", 0], [B_B, "back", 800, "back"], [B_N, "write", 1500]],
                 "notes": [["right", "a Redis lock: 1 call across 4 pods", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: refresh early, at random; back to the first scene
            "part": 4,
            "title": "One clerk refreshes before the date",
            "chips": ["`now - delta * beta * ln(rand()) >= expiry`", "Recomputes per refresh: 30.8, then 2.7",
                      "No tool makes a cached copy correct"],
            "show": BASE,
            "set": {"note": N({"text": "m-17"})},
            "links": {A_B: "hide", A_N: "hide"},
            "beats": [
                {"say": "A key read 10 times a second takes 3 seconds to recompute. On expiry, it gets about 30 recomputes.",
                 "voice": "A key read ten times a second takes three seconds to recompute. On expiry, it gets about thirty recomputes.",
                 "mark": ["glass"], "move": [[C_N, "req", 0], [B_N, "req", 300]]},
                {"say": "So at each read, a clerk decides alone, at random, to refresh early.",
                 "mark": ["ben"], "move": [[B_B, "heavy", 0], [B_B, "back", 900, "back"], [B_N, "write", 1600]]},
                {"say": "In the code, that is XFetch. The note also keeps `delta`, the time of the last recompute.",
                 "voice": "In the code, that is X fetch. The note also keeps delta, the time of the last recompute.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17", "fresh": True})},
                 "notes": [["right", "XFetch: refresh early, at random", "plain"]]},
                {"say": "A plain TTL made 30.8 recomputes per refresh. XFetch made 2.7.",
                 "voice": "A plain time to live made thirty point eight recomputes per refresh. X fetch made two point seven.",
                 "mark": ["note"], "set": {"note": N({"text": "m-17", "fresh": True})},
                 "notes": [["right", "recomputes per refresh: 30.8 to 2.7", "mint"]]},
                {"say": "Next sale day, one clerk refreshes early, and the others read the old note. Who reloads your hottest key?",
                 "mark": ["clerks"], "set": {"note": N({"text": "m-17"})}, "move": [[C_N, "req", 0], [T_N, "req", 300]]},
            ],
        },
    ],
}
