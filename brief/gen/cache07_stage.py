"""The stage of lesson cache-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/cache07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your coffee shop, at the till. The notebook holds the details of each partner shop, and a sticky note by
   the till holds the name of shop m-17, so the till does not open the notebook.
2. The people: Anna and Nina, who change the notebook (the two writers), and Ben, who copies a line to the note after
   a miss (the reader that fills the cache).
3. The stake: the note says Fietsen Utrecht and the notebook says Velo Utrecht, for a full hour, and nobody gets an
   error. For a shop on a fraud list, that is an hour of payments that the system must refuse and accepts.
4. The search: one rename, from near: in which order do the notes go up and come down?
5. The first fix: write a new note at each change (SET). Two writers put the notes up in the wrong order. Take the
   note down (DEL) in its place: a slow copy of Ben still puts the old name back (the stale set).
6. The turn: Ben writes his initials on the empty place before he reads, and a delete rubs them out (a lease). A note
   carries its version, and a delete leaves a blank note with only the version (a tombstone). Nina reads each new line
   of the notebook and takes the notes down (CDC). The limit: a wrong note becomes rare and short, not impossible.
7. The return: the next morning the note agrees with the notebook. In your code: who takes down each cached value,
   and what is its TTL?

The picture is the analogy of the lesson (brief/retrofit/cache-07.md): the café notebook and the sticky note of
found-01 (the notebook is the record, the note is the cache entry), the initials on the empty place for the lease, and
the blank note for the tombstone. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The places are nine cells apart (eight on the phone). The notebook is on the centre line at the back, the note
by the till in the middle, and the hourglass (the TTL) at the front. Ben (left) and Nina (right) are a mirror pair:
each has a link to the notebook and to the note. Anna (front left) and the till (front right) are a second mirror pair,
each with a link to the note.
"""

B_B, B_N, N_B, N_N, A_N, T_N = "bb", "bn", "nb", "nn", "an", "tn"

PEOPLE = {
    "anna": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e"},
    "ben": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "deep", "hair": "#1f1a17"},
    "nina": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium", "hair": "#2b211c"},
}
def N(o):
    """The full state of the note by the till: each step and beat gives it whole, so nothing leaks from a beat before."""
    d = {"text": None, "ver": None, "empty": False, "initials": None, "tomb": False, "bad": False, "fresh": False}
    d.update(o)
    return d


BASE = ["book", "note", "ben", "nina", "anna", "till"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric coffee shop counter. An open notebook lies at the back. In the middle, a small board by the till "
           "holds one sticky note with the name of a shop. Ben stands on the left and Nina on the right, each between "
           "the notebook and the note. Anna stands at the front left, the till at the front right, and an hourglass "
           "for the time to live at the front.",
    "legend": [["a read", "back"], ["a note goes up (SET)", "write"], ["a note comes down (DEL)", "kill"],
               ["initials on the place: a lease", "mine"]],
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
                 "opts": {"text": "Fietsen"}},
        "ben": {"kind": "Person", "at": [-9, 0], "phone": [-8, 0], "name": "Ben", "opts": PEOPLE["ben"]},
        "nina": {"kind": "Person", "at": [0, 9], "phone": [0, 8], "name": "Nina", "opts": PEOPLE["nina"]},
        "anna": {"kind": "Person", "at": [0, -9], "phone": [0, -8], "name": "Anna", "opts": PEOPLE["anna"]},
        "till": {"kind": "Till", "at": [9, 0], "phone": [8, 0], "name": "Till"},
        "glass": {"kind": "Hourglass", "at": [9, -9], "phone": [8, -8], "name": "TTL"},
    },
    "links": {
        B_B: ["ben", "book", {"heads": "both"}],
        B_N: ["ben", "note", {"heads": "end"}],
        N_B: ["nina", "book", {"heads": "both"}],
        N_N: ["nina", "note", {"heads": "end"}],
        A_N: ["anna", "note", {"heads": "end"}],
        T_N: ["till", "note", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: two SETs land in the wrong order; DEL in their place
            "part": 0,
            "title": "Two new notes go up in the wrong order",
            "chips": ["A `SET` of the new name after each save", "Redis keeps the `SET` that arrives last",
                      "The old name stays, and nobody gets an error"],
            "show": BASE,
            "set": {"note": N({"text": "Fietsen"}), "book": {"rows": 6}},
            "links": {B_B: "hide", B_N: "hide", N_B: "hide"},
            "beats": [
                {"say": "A sticky note by the till of your coffee shop holds the name of shop `m-17`.",
                 "voice": "A sticky note by the till of your coffee shop holds the name of shop M seventeen.",
                 "mark": ["note"],
                 "notes": [["top", "notebook: the database; note: the cache", "sand"]]},
                {"say": "Anna renames it `Fietsen Utrecht`. 1 ms later, Nina renames it `Velo Utrecht`, and the notebook keeps hers.",
                 "voice": "Anna renames it Fietsen Utrecht. One millisecond later, Nina renames it Velo Utrecht, and the notebook keeps hers.",
                 "mark": ["anna", "nina"], "set": {"book": {"rows": 8, "fresh": True}},
                 "notes": [["top", "notebook: Velo Utrecht", "plain"]]},
                {"say": "Each writes a new note. Anna stalls, so her old name goes up last.",
                 "mark": ["note"], "set": {"note": N({"text": "Fietsen", "bad": True})},
                 "move": [[N_N, "write", 0], [A_N, "write", 1400]],
                 "notes": [["left", "Nina: Velo, first", "plain"], ["right", "Anna: Fietsen, last", "danger"]]},
                {"say": "In the code, each note is a `SET`, and the last one to arrive wins. Nobody gets an error.",
                 "voice": "In the code, each note is a set command, and the last one to arrive wins. Nobody gets an error.",
                 "mark": ["note"],
                 "notes": [["top", "note: Fietsen; notebook: Velo", "danger"]]},
                {"say": "So they only take it down, with `DEL`. But what if somebody copies the line just before a change?",
                 "voice": "So they only take it down, with a delete. But what if somebody copies the line just before a change?",
                 "mark": ["note"], "set": {"note": N({"empty": True})},
                 "move": [[A_N, "kill", 0], [N_N, "kill", 300]],
                 "notes": [["top", "two DELs, any order: the same empty place", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: the stale set
            "part": 1,
            "title": "A late copy puts the old name back",
            "chips": ["A fill after a miss: `SET ... EX 3600`", "The read before the commit, the fill after the `DEL`",
                      "The old name stays for one hour"],
            "show": BASE,
            "set": {"note": N({"empty": True}), "book": {"rows": 6, "fresh": False}},
            "links": {N_B: "hide", N_N: "hide"},
            "beats": [
                {"say": "Replay the rename with one writer. The note is empty, so Ben copies the old name from the notebook.",
                 "mark": ["ben"], "move": [[B_B, "back", 0, "back"]],
                 "notes": [["left", "Ben reads Fietsen Utrecht, version 1", "plain"]]},
                {"say": "Then his phone rings, and he stops.",
                 "mark": ["ben"],
                 "notes": [["left", "Ben stops before his note", "plain"]]},
                {"say": "Anna writes `Velo Utrecht` in the notebook and takes down the note. The place is empty, so her delete removes nothing.",
                 "voice": "Anna writes Velo Utrecht in the notebook and takes down the note. The place is empty, so her delete removes nothing.",
                 "mark": ["anna"], "set": {"book": {"rows": 7, "fresh": True}}, "move": [[A_N, "kill", 0]],
                 "notes": [["right", "DEL: 0 keys deleted", "plain"]]},
                {"say": "Ben hangs up and puts up his old note. The till reads the old name for one hour, its TTL.",
                 "voice": "Ben hangs up and puts up his old note. The till reads the old name for one hour, its time to live.",
                 "mark": ["note"], "add": ["glass"], "set": {"note": N({"text": "Fietsen", "bad": True})},
                 "move": [[B_N, "write", 0], [T_N, "back", 1600, "back"]],
                 "notes": [["top", "stale for 3600 s", "danger"]]},
                {"say": "In the code, that is a stale set. Can a note go up only next to his initials?",
                 "mark": ["note"],
                 "notes": [["top", "read before the commit, fill after the DEL", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the lease
            "part": 2,
            "title": "The delete rubs out Ben's initials",
            "chips": ["`SET lease:{m-17} <token> NX PX 10000`", "The `DEL` removes the value and the lease",
                      "A crashed reader holds the lease 10 s"],
            "callout": ["insight", "Rule", "A fill must show the lease, and each delete takes the lease away."],
            "show": BASE,
            "set": {"note": N({"empty": True}), "book": {"rows": 6, "fresh": False}},
            "links": {N_B: "hide", N_N: "hide"},
            "beats": [
                {"say": "Now, on a miss, Ben first writes his initials on the empty place, then reads the notebook.",
                 "mark": ["note"], "set": {"note": N({"empty": True, "initials": "B"})},
                 "move": [[B_N, "mine", 0], [B_B, "back", 1400, "back"]],
                 "notes": [["top", "Ben's initials: the lease", "sand"]]},
                {"say": "His phone rings again. Anna writes `Velo Utrecht` and takes the note down, and her delete rubs out his initials.",
                 "voice": "His phone rings again. Anna writes Velo Utrecht and takes the note down, and her delete rubs out his initials.",
                 "mark": ["anna"], "set": {"book": {"rows": 7, "fresh": True}, "note": N({"empty": True})},
                 "move": [[A_N, "kill", 0]],
                 "notes": [["right", "DEL value and lease: 1 keys deleted", "plain"]]},
                {"say": "Ben comes back to no initials, so his old note stays down. The next reader puts up `Velo Utrecht`.",
                 "voice": "Ben comes back to no initials, so his old note stays down. The next reader puts up Velo Utrecht.",
                 "mark": ["note"], "set": {"note": N({"text": "Velo", "fresh": True})},
                 "move": [[T_N, "write", 0]],
                 "notes": [["left", "refused, the lease is gone", "mint"]]},
                {"say": "In the code, the initials are a lease, and one script checks it and fills in one step.",
                 "mark": ["note"],
                 "notes": [["top", "EVAL: check the lease, then SET", "plain"]]},
                {"say": "But some notes go up with no miss first. What stops an old one then?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 4, part 4: versions and the tombstone
            "part": 3,
            "title": "A blank v2 note stops the old copy",
            "chips": ["A hash `{ver, name}` and a version check", "A write wins only if nothing newer is there",
                      "A plain `DEL` leaves nothing to compare"],
            "show": BASE,
            "set": {"note": N({"text": "Velo", "ver": "v2"}), "book": {"rows": 7, "fresh": False}},
            "links": {N_B: "hide", N_N: "hide"},
            "beats": [
                {"say": "Each note now carries the version of the line: `Velo Utrecht`, version 2. An older note does not replace it.",
                 "voice": "Each note now carries the version of the line: Velo Utrecht, version two. An older note does not replace it.",
                 "mark": ["note"],
                 "notes": [["top", "the note holds the version", "sand"]]},
                {"say": "But a plain delete leaves nothing to compare. So the old copy of Ben goes up again.",
                 "mark": ["note"], "set": {"note": N({"text": "Fietsen", "ver": "v1", "bad": True})},
                 "move": [[A_N, "kill", 0], [B_N, "write", 1300]],
                 "notes": [["left", "fill v1 if newer: stored", "danger"]]},
                {"say": "Anna puts up a blank note with only version 2, for 10 seconds. Now the check refuses the old copy of Ben.",
                 "voice": "Anna puts up a blank note with only version two, for ten seconds. Now the check refuses the old copy of Ben.",
                 "mark": ["note"], "set": {"note": N({"tomb": True, "ver": "v2"})},
                 "move": [[A_N, "write", 0], [B_N, "write", 1500]],
                 "notes": [["left", "refused, the cache has seen v2", "mint"]]},
                {"say": "In the code, the blank note is a tombstone, and a script compares versions before each write.",
                 "mark": ["note"],
                 "notes": [["top", "tombstone {ver: 2}, TTL 10 s", "plain"]]},
                {"say": "But what if Anna falls ill after the notebook and before the note?",
                 "mark": ["anna"]},
            ],
        },
        {   # chapter 5, part 5: a crash before the delete, CDC, the TTL; back to the first scene
            "part": 4,
            "title": "The notebook itself sends each delete",
            "chips": ["CDC reads the write-ahead log or the binlog", "Each commit gets its `DEL`, also after a crash",
                      "A wrong copy is rare and short, not impossible"],
            "callout": ["warn", "Rule", "Keep a TTL, and read the database for an answer that must be right."],
            "show": BASE + ["glass"],
            "set": {"note": N({"text": "Fietsen", "bad": True}), "book": {"rows": 7, "fresh": True}},
            "links": {B_B: "hide", B_N: "hide"},
            "beats": [
                {"say": "Anna writes the new name and falls ill before the delete. The old note stays until its TTL ends.",
                 "voice": "Anna writes the new name and falls ill before the delete. The old note stays until its time to live ends.",
                 "mark": ["note"], "dim": ["anna"],
                 "notes": [["top", "COMMIT, crash, no DEL", "danger"]]},
                {"say": "So Nina reads each new line of the notebook and takes down the note of that shop.",
                 "mark": ["nina"], "dim": ["anna"], "set": {"note": N({"empty": True})},
                 "move": [[N_B, "back", 0, "back"], [N_N, "kill", 1500]],
                 "notes": [["right", "a DEL for each commit", "mint"]]},
                {"say": "In the code, Nina is change data capture: a program that reads the binlog and sends each delete.",
                 "mark": ["nina"], "dim": ["anna"],
                 "notes": [["top", "CDC: mcsqueal at Meta, Flux at Uber", "plain"]]},
                {"say": "Late fills still slip in, so keep the version check and a TTL.",
                 "voice": "Late fills still slip in, so keep the version check and a time to live.",
                 "mark": ["glass"], "dim": ["anna"],
                 "notes": [["top", "Uber's default TTL: five minutes", "plain"]]},
                {"say": "Next morning, the note agrees with the notebook. In your service, who takes down each cached value, and when?",
                 "mark": ["note"], "set": {"note": N({"text": "Velo", "ver": "v2", "fresh": True})},
                 "notes": [["top", "who deletes your cached value?", "mint"]]},
            ],
        },
    ],
}
