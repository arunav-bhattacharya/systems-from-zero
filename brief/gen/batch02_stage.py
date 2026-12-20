"""The stage of lesson batch-02: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch02.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your desk, the morning after a busy day of the payments API. The log has 2,000,000 lines, one receipt
   for each line in a shoebox, and each receipt names a path. You want the five busiest paths.
2. The people: Ivy, who picks the path off each receipt (the map), and Leo, who brings equal paths together and counts
   them on the label of a tray.
3. The stake: the first count shows `/v1/authorizations` on 95,760 separate lines, each count 4 or less, and nothing
   reports an error.
4. The search: one step from near. `uniq -c` compares each line only with the line before it, so equal paths must sit
   together.
5. The first fix that fails: skip the sort, and keep one tray for each path (a hash map). The log has 351,305 distinct
   paths, a tray costs 111 bytes on the JVM, and a 64 MB heap dies after about 617,000 paths.
6. The turn: sort armfuls into stacks (73 runs), then merge the tops of the stacks. The sort used 6.8 MB and did not
   fail. A pipe of 65,536 bytes between the stages keeps memory flat.
7. The return: the desk the next morning. The slow stage was the UTF-8 sort (5.38 to 5.63 s); with `LC_ALL=C` it takes
   0.96 to 1.03 s, and Ivy has the five paths in about a second. In your code: how many distinct keys go into the next
   HashMap?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson, the shoebox
of receipts with one tray for each key on the table (sql-04: a tray is a group), and sorted armfuls of receipts as
runs. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The shoebox and Leo are on the centre line. Ivy and the
pile of sorted stacks are a mirror pair, and so are the tray and the stopwatch. The pipeline runs box -> Ivy (u = -9),
Ivy -> Leo -> tray (v = -3); the sorted stacks go between Leo and the pile (u = 3).
"""

A, B, C, T = "a", "b", "c", "t"     # box to Ivy, Ivy to Leo, Leo to the pile, Leo to the tray

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric desk. An open shoebox of receipts stands at the back in the middle. Ivy stands on the left and "
           "takes receipts from the box. Leo stands in the middle and passes them on to a wooden tray with a count on "
           "its label, at the front right. A pile of sorted receipts stands on the right, and a stopwatch at the front "
           "left.",
    "legend": [["a receipt, one log line", "req"], ["a sorted stack, a run", "write"]],
    "view": {"wide": [-335, -215, 700, 410], "phone": [-155, -150, 340, 440]},
    "slots": {
        "top": {"wide": [0, -195], "phone": [0, 205]},
        "left": {"wide": [-215, 110], "phone": [0, 234]},
        "right": {"wide": [215, 110], "phone": [0, 263]},
    },
    "things": {
        "box": {"kind": "Shoebox", "at": [-9, 9], "phone": [-6, 6], "name": "Shoebox: the log", "tag": "over",
                "opts": {"fill": 3}},
        "ivy": {"kind": "Person", "at": [-9, -3], "phone": [-6, -2], "name": "Ivy",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "leo": {"kind": "Person", "at": [3, -3], "phone": [2, -2], "name": "Leo",
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                         "hair": "#6b4a2e"}},
        "pile": {"kind": "ReceiptPile", "at": [3, 9], "phone": [2, 6], "name": "Sorted stacks",
                 "opts": {"receipts": 0}},
        "tray": {"kind": "LabelTray", "at": [8, -3], "phone": [6, -2], "name": "Tray of one path",
                 "opts": {"receipts": 2, "total": ""}},
        "watch": {"kind": "Stopwatch", "at": [3, -9], "phone": [2, -6], "name": "Stopwatch", "opts": {"value": .3}},
    },
    "links": {
        A: ["box", "ivy", {"heads": "end"}],
        B: ["ivy", "leo", {"heads": "end"}],
        C: ["leo", "pile", {"heads": "end"}],
        T: ["leo", "tray", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: count without a sort (the stake), then sort first
            "part": 0,
            "title": "Unsorted, one path counts 95,760 times",
            "chips": ["`awk | sort | uniq -c | sort -rn`", "Top path: `/v1/authorizations`, 100,759",
                      "No sort: 95,760 lines, no error"],
            "show": ["box", "ivy", "leo", "tray", "pile", "watch"],
            "set": {"tray": {"total": "", "bad": False}},
            "beats": [
                {"say": "Yesterday the API wrote 2,000,000 log lines, one receipt each in the shoebox.",
                 "voice": "Yesterday the A P I wrote two million log lines, one receipt each in the shoebox.",
                 "mark": ["box"],
                 "notes": [["top", "a receipt is one log line, with a path", "sand"]]},
                {"say": "Ivy wants the five busiest paths. She picks the path off each receipt, and Leo counts runs.",
                 "mark": ["ivy"], "move": [[A, "req", 0], [B, "req", 500], [T, "req", 1000]]},
                {"say": "The tray shows `/v1/authorizations` on 95,760 separate lines, each count 4 or less.",
                 "voice": "The tray shows the authorizations path on ninety-five thousand seven hundred sixty separate "
                          "lines, each count four or less.",
                 "mark": ["tray"], "set": {"tray": {"total": "4", "bad": True}},
                 "notes": [["top", "95,760 lines for one path", "danger"]]},
                {"say": "Nothing reports an error. The count step compares each line only with the line before it.",
                 "mark": ["leo"],
                 "notes": [["right", "uniq -c: only the line before", "plain"]]},
                {"say": "So Leo sorts first: 100,759. In the code, a sort brings equal keys together.",
                 "voice": "So Leo sorts first: one hundred thousand seven hundred fifty-nine. In the code, a sort brings "
                          "equal keys together.",
                 "mark": ["tray"], "set": {"tray": {"total": "100759", "bad": False}},
                 "move": [[B, "req", 0], [T, "req", 500]],
                 "notes": [["top", "sorted: 100,759 for one path", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: small programs and pipes
            "part": 1,
            "title": "A full pipe makes the writer wait",
            "chips": ["One process for each stage, joined by `|`", "A pipe holds 65,536 bytes",
                      "A slow stage slows each stage before it"],
            "show": ["box", "ivy", "leo", "tray", "pile", "watch"],
            "set": {"tray": {"total": "100759", "bad": False}},
            "beats": [
                {"say": "Each does one job. In the code, each stage is a process, and a pipe joins them.",
                 "mark": ["ivy", "leo"], "move": [[A, "req", 0], [B, "req", 400], [T, "req", 800]],
                 "notes": [["top", "awk | sort | uniq -c", "plain"]]},
                {"say": "The pipe holds 65,536 bytes. When it is full, Ivy waits for Leo.",
                 "voice": "The pipe holds sixty-five thousand five hundred thirty-six bytes. When it is full, Ivy waits "
                          "for Leo.",
                 "mark": ["ivy"], "move": [[B, "req", 0], [B, "req", 250], [B, "req", 500]],
                 "notes": [["left", "a pipe holds 65,536 bytes", "plain"]]},
                {"say": "A slow stage slows the stages before it, and memory does not fill: backpressure.",
                 "mark": ["leo"],
                 "notes": [["top", "backpressure: the writer waits", "mint"]]},
                {"say": "When the reader leaves after three lines, Ivy stops at once: 0.008 s.",
                 "voice": "When the reader leaves after three lines, Ivy stops at once: zero point zero zero eight "
                          "seconds.",
                 "mark": ["ivy"],
                 "notes": [["left", "head -3: 0.008 s; full file 0.47 s", "mint"]]},
                {"say": "Ivy is the map, the sort is the shuffle, the count is the reduce. Can Leo skip the sort?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 3, part 3: a tray for each path, the hash map (the first fix that fails)
            "part": 2,
            "title": "A tray for each path: 64 MB runs out",
            "chips": ["`awk '{n[$7]++}'`, a hash map", "JVM: 111 bytes for each entry",
                      "`OutOfMemoryError` after about 617,000"],
            "show": ["box", "ivy", "leo", "tray", "pile", "watch"],
            "set": {"tray": {"total": "", "bad": False}},
            "beats": [
                {"say": "Leo tries one tray for each path, and adds one to its label: a hash map.",
                 "mark": ["tray"], "move": [[B, "req", 0], [T, "req", 500], [T, "req", 900]],
                 "set": {"tray": {"total": "+1"}},
                 "notes": [["top", "one tray for each key: a hash map", "sand"]]},
                {"say": "One pass gives the same five lines, in 41 MB.",
                 "voice": "One pass gives the same five lines, in forty-one megabytes.",
                 "mark": ["tray"],
                 "notes": [["right", "awk map: 41 MB", "mint"]]},
                {"say": "Five status codes need five trays, but the log has 351,305 distinct paths.",
                 "voice": "Five status codes need five trays, but the log has three hundred fifty-one thousand three "
                          "hundred five distinct paths.",
                 "mark": ["tray"],
                 "notes": [["top", "351,305 distinct paths", "plain"]]},
                {"say": "On the JVM, a tray costs 111 bytes. A 64 MB heap died after about 617,000 paths.",
                 "voice": "On the J V M, a tray costs one hundred eleven bytes. A sixty-four megabyte heap died after "
                          "about six hundred seventeen thousand paths.",
                 "mark": ["leo"], "set": {"tray": {"total": "OOM", "bad": True}},
                 "notes": [["top", "64 MB: OutOfMemoryError at about 617,000", "danger"]]},
                {"say": "Each key stays on the table to the end. Leo needs less memory.",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 4, part 4: sorted stacks and a merge, the external sort (the turn)
            "part": 3,
            "title": "Sorted stacks, then a merge: 6.8 MB",
            "chips": ["`sort -S 4M --batch-size`", "73 runs; a fan-in of 2 writes 144 files",
                      "More passes as the input grows"],
            "callout": ["insight", "Rule", "Count the distinct keys first. If they do not fit, sort."],
            "show": ["box", "ivy", "leo", "tray", "pile", "watch"],
            "set": {"tray": {"total": "", "bad": False}, "pile": {"receipts": 0}},
            "beats": [
                {"say": "Leo sorts an armful that fits his desk, and puts the stack aside: a run.",
                 "mark": ["pile"], "set": {"pile": {"receipts": 2}}, "move": [[C, "write", 0], [C, "write", 600]],
                 "notes": [["top", "a run: one sorted stack", "sand"]]},
                {"say": "With a buffer of 4 MB, the 46 MB of paths made 73 runs.",
                 "voice": "With a buffer of four megabytes, the forty-six megabytes of paths made seventy-three runs.",
                 "mark": ["pile"], "set": {"pile": {"receipts": 5}},
                 "move": [[C, "write", 0], [C, "write", 300], [C, "write", 600]],
                 "notes": [["right", "73 runs on the disk", "plain"]]},
                {"say": "Then he merges the tops of the stacks, smallest first. In the code, that is an external merge sort.",
                 "mark": ["leo"], "set": {"pile": {"receipts": 5}},
                 "move": [[C, "write", 0, "back"], [C, "write", 400, "back"], [T, "req", 900]],
                 "notes": [["top", "merge: take the smallest top receipt", "plain"]]},
                {"say": "Merge two stacks at a time, and the sort writes 144 files. Merge 64, and it writes 74.",
                 "voice": "Merge two stacks at a time, and the sort writes one hundred forty-four files. Merge sixty-four, "
                          "and it writes seventy-four.",
                 "mark": ["pile"], "set": {"pile": {"receipts": 5}},
                 "notes": [["right", "fan-in 2: 144 files; 64: 74 files", "plain"]]},
                {"say": "The sort used 6.8 MB of memory and did not fail. But is it fast?",
                 "voice": "The sort used six point eight megabytes of memory and did not fail. But is it fast?",
                 "mark": ["leo"], "set": {"pile": {"receipts": 1}, "tray": {"total": "100759"}},
                 "notes": [["top", "6.8 MB of memory, and no failure", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the slow stage; back to the first scene
            "part": 4,
            "title": "The UTF-8 sort is the slow stage",
            "chips": ["`LC_ALL=C sort`", "UTF-8 sort 5.38 to 5.63 s; C 0.96 to 1.03 s",
                      "A UTF-8 locale: about 5 times as slow"],
            "show": ["box", "ivy", "leo", "tray", "pile", "watch"],
            "set": {"tray": {"total": "100759", "bad": False}, "watch": {"value": .1}},
            "beats": [
                {"say": "Ivy times each stage. Reading the log takes a tenth of a second.",
                 "mark": ["watch"], "move": [[A, "req", 0]],
                 "notes": [["left", "cat: 0.08 to 0.10 s", "plain"]]},
                {"say": "In a UTF-8 locale, the sort takes 5.38 to 5.63 seconds.",
                 "voice": "In a U T F eight locale, the sort takes five point three eight to five point six three "
                          "seconds.",
                 "mark": ["leo"], "set": {"watch": {"value": .9}},
                 "notes": [["top", "UTF-8 sort: 5.38 to 5.63 s", "danger"]]},
                {"say": "With `LC_ALL=C`, the sort takes 0.96 to 1.03 seconds.",
                 "voice": "With L C all set to C, the sort takes zero point nine six to one point zero three seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": .2}},
                 "notes": [["top", "LC_ALL=C: 0.96 to 1.03 s", "mint"]]},
                {"say": "On a laptop, Adam Drake counted chess results in about 12 seconds. Hadoop took 26 minutes.",
                 "voice": "On a laptop, Adam Drake counted chess results in about twelve seconds. Hadoop took twenty-six "
                          "minutes.",
                 "mark": ["box"],
                 "notes": [["right", "Drake: 12 s; Hadoop: 26 minutes", "plain"]]},
                {"say": "Next morning, Ivy has the paths in about a second. How many distinct keys go into your next HashMap?",
                 "voice": "Next morning, Ivy has the paths in about a second. How many distinct keys go into your "
                          "next hash map?",
                 "mark": ["tray"],
                 "notes": [["top", "distinct keys times bytes, against the heap", "mint"]]},
            ],
        },
    ],
}
