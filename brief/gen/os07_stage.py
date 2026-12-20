"""The stage of lesson os-07: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os07.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the kitchen of your cafe at the morning shift. Nina cooks from one recipe binder of 512 MB.
2. The people: Nina (the parent), Leo (the new cook, the child of a fork) and Omar, the manager (the kernel, the same
   Omar as in the hotel of the lesson on virtual memory).
3. The stake: Leo needs his own copy of the binder now, and a full copy takes 24 to 28 ms.
4. The search: one page, from near: a sticker "ask before you write" on each page, and a copy of one page at the
   first write (copy-on-write). The same rule holds for a printed cookbook on the shelf (a file mapping).
5. The first fix that fails: Omar promises a copy to each cook and buys paper only when a cook writes. The promise
   is cheap (100 GB on a box of 7,935 MB), until the paper runs out inside a plain write.
6. The turn: when the paper of the shift (the cgroup limit) runs out, Omar sends home the cook with the most pages,
   with no warning (SIGKILL). A heap well under the limit fails first with an error that the code sees.
7. The return: the next shift, the kitchen is calm again. In your code: does a container exit with 137 and no stack
   trace? Read memory.events before you raise -Xmx.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the kitchen of the lesson (`analogy`
of the record, and the video `cow-oom`), extended to the paper that runs out and the cook who is sent home (the OOM
killer), so one picture covers the lesson. Omar is the kernel, as in the hotel of os-06.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The binder stands on the centre line and Omar on the
centre line at the front. Nina and Leo are a mirror pair with links to the binder along u = -4 and v = 4. The paper
gauge and the copier are a mirror pair at the front. The shelf of printed cookbooks and the sticker are a mirror
pair at the back.
"""

NB, LB, LC, OL, ON = "nb", "lb", "lc", "ol", "on"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cafe kitchen. An open recipe binder stands in the middle. Nina stands at a chopping board at "
           "the left and Leo at the right. Omar, the manager, stands at the front, between a paper gauge at the left "
           "and a copier at the right. A shelf of printed cookbooks and a sticky note stand at the back.",
    "legend": [["a cook reads a page", "req"], ["a cook writes a page", "write"], ["one page is copied", "heavy"],
               ["SIGKILL", "kill"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -210, 340, 440]},
    "slots": {
        "left": {"wide": [-218, -140], "phone": [0, 180]},
        "right": {"wide": [218, -140], "phone": [0, 210]},
    },
    "things": {
        "binder": {"kind": "RecipeBook", "at": [-4, 4], "phone": [-4, 4], "name": "Recipe binder"},
        "shelf": {"kind": "Shelf", "at": [-8, 5], "phone": [-8, 5], "name": "Cookbooks", "tag": "over"},
        "sticker": {"kind": "StickyNote", "at": [-5, 8], "phone": [-5, 8], "name": "Sticker", "tag": "over",
                    "opts": {"total": "ask"}},
        "nina": {"kind": "Cook", "at": [-4, -6], "phone": [-4, -5], "name": "Nina",
                 "opts": {"station": "board", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "leo": {"kind": "Cook", "at": [6, 4], "phone": [5, 4], "name": "Leo",
                "opts": {"station": "board", "skin": "medium", "hair": "#2b211c", "face": "left"}},
        "gauge": {"kind": "Gauge", "at": [1, -10], "phone": [1, -9], "name": "Shift paper",
                  "opts": {"value": 0.3}},
        "copier": {"kind": "CopyMachine", "at": [10, -1], "phone": [9, -1], "name": "Copier", "opts": {"sheets": 0}},
        "omar": {"kind": "Waiter", "at": [6, -6], "phone": [5, -5], "name": "Omar, manager",
                 "opts": {"manager": True, "skin": "medium", "hair": "#2b211c"}},
    },
    "links": {
        NB: ["nina", "binder", {"heads": "both"}],
        LB: ["leo", "binder", {"heads": "both"}],
        LC: ["leo", "copier", {"heads": "end", "prefer": "V"}],
        OL: ["omar", "leo", {"heads": "end", "prefer": "V"}],
        ON: ["omar", "nina", {"heads": "end", "prefer": "U"}],
    },
    "steps": [
        {   # chapter 1, part 1: fork copies the table, not the binder
            "part": 0,
            "title": "Leo starts in about 1 ms because nobody copies the binder",
            "chips": ["`fork` of a 512 MB process", "Child runs 1.1 to 1.2 ms after `fork`",
                      "Each write fault copies a page"],
            "show": ["binder", "nina", "leo", "copier", "gauge", "omar"],
            "links": {OL: "hide", ON: "hide"},
            "beats": [
                {"say": "Nina cooks from the recipe binder at the morning shift. Leo, a new cook, needs a copy.",
                 "mark": ["leo"], "move": [[NB, "req", 0, "back"]],
                 "notes": [["left", "one binder: 512 MB", "sand"]]},
                {"say": "A full copy takes 24 to 28 ms. Yet Leo starts 1.1 to 1.2 ms after the fork.",
                 "voice": "A full copy takes about twenty-five milliseconds. Leo starts after about one millisecond.",
                 "mark": ["leo"], "move": [[LB, "req", 0, "back"]],
                 "notes": [["right", "memcpy 24 to 28 ms; child after 1.1 ms", "plain"]]},
                {"say": "Omar, the manager, shares the binder and puts a sticker on each page: ask before you write.",
                 "mark": ["sticker"], "add": ["sticker"],
                 "notes": [["left", "sticker: ask before you write", "sand"]]},
                {"say": "In the code, Omar is the kernel and a sticker is a read-only entry. A write copies one page.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 1}},
                 "move": [[LB, "write", 0], [LC, "heavy", 700]],
                 "notes": [["right", "a write fault copies one 4 KB page", "sand"]]},
                {"say": "Their PSS adds up to 640 MB, not 1 GB. And what if the binder is a file?",
                 "voice": "Their P S S adds up to six hundred forty megabytes, not one gigabyte. And what if the binder is a file?",
                 "mark": ["binder"], "set": {"copier": {"sheets": 1}},
                 "notes": [["right", "Shared 384, Private 128, Pss 320", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: a file mapping: shared or private
            "part": 1,
            "title": "A shared map writes into the book, and a private map into a copy",
            "chips": ["`MAP_SHARED` and `MAP_PRIVATE`", "`RssFile` 22 MB, then 278 MB",
                      "An anonymous page can only go to swap"],
            "show": ["binder", "shelf", "sticker", "nina", "leo", "copier", "gauge", "omar"],
            "links": {OL: "hide", ON: "hide"},
            "beats": [
                {"say": "Nina maps a printed cookbook from the shelf with `mmap`. She reads its pages where they stand, with no copy.",
                 "voice": "Nina maps a printed cookbook from the shelf. She reads its pages where they stand, with no copy.",
                 "mark": ["shelf"], "move": [[NB, "req", 0, "back"]],
                 "notes": [["left", "mmap of a file: no read() copy", "plain"]]},
                {"say": "In the code, the shelf is the page cache. `RssFile` grew from 22 MB to 278 MB after one read in each page.",
                 "voice": "In the code, the shelf is the page cache. The file part of R S S grew from twenty-two to two hundred seventy-eight megabytes.",
                 "mark": ["shelf"],
                 "notes": [["left", "RssFile: 22 MB, then 278 MB", "sand"]]},
                {"say": "With a shared map, Nina writes S in the cookbook, and each cook sees it.",
                 "mark": ["nina"], "move": [[NB, "write", 0]],
                 "notes": [["right", "MAP_SHARED: the file gets S", "mint"]]},
                {"say": "With a private map, Leo writes P on a copy of the page. The cookbook does not change.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 2}}, "move": [[LC, "heavy", 0]],
                 "notes": [["right", "MAP_PRIVATE: P stays in a copy", "plain"]]},
                {"say": "Omar also promises a copy to each cook. How many promises can he keep?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 3, part 3: overcommit
            "part": 2,
            "title": "Omar promises 100 GB of paper in a kitchen with 7,935 MB",
            "chips": ["`mmap` of 100 GB, `vm.overcommit_memory=1`", "`Committed_AS` 103,504 MB, `CommitLimit` 4,991",
                      "A broken promise has no error code"],
            "show": ["binder", "sticker", "nina", "leo", "copier", "gauge", "omar"],
            "links": {OL: "hide"},
            "beats": [
                {"say": "Omar promises copies and buys paper only when a cook writes. Most promises are never collected.",
                 "mark": ["omar"], "move": [[ON, "msg", 0]]},
                {"say": "In the lab box, `mmap` of 100 GB said yes, with 7,935 MB of RAM.",
                 "voice": "In the lab box, a map of one hundred gigabytes said yes, with almost eight gigabytes of RAM.",
                 "mark": ["gauge"],
                 "notes": [["left", "promised 100 GB, RAM 7,935 MB", "danger"]]},
                {"say": "In the code, `Committed_AS` rose from 1,104 MB to 103,504 MB, far past `CommitLimit` at 4,991 MB.",
                 "voice": "In the code, the committed total rose to about one hundred gigabytes, far past the limit of about five gigabytes.",
                 "mark": ["gauge"],
                 "notes": [["right", "Committed_AS 103,504 MB", "plain"]]},
                {"say": "The box runs mode 1: always say yes. A broken promise comes due in a plain write, where no call can return an error.",
                 "voice": "The box runs mode one: always say yes. A broken promise comes due in a plain write, where no call can return an error.",
                 "mark": ["leo"], "move": [[LB, "write", 0]],
                 "notes": [["right", "the bill comes in a page fault", "danger"]]},
                {"say": "So what does Omar do when the paper runs out?",
                 "mark": ["omar"]},
            ],
        },
        {   # chapter 4, part 4: the OOM killer in a cgroup
            "part": 3,
            "title": "When the paper runs out, Omar sends home the biggest cook",
            "chips": ["A 256 MB limit: `memory.max` 268435456", "`Killed`, exit 137, `oom_kill 1`",
                      "The victim cannot clean up"],
            "callout": ["warn", "Rule", "Exit code 137 with no exception is the kernel. Read memory.events first."],
            "show": ["binder", "sticker", "nina", "leo", "copier", "gauge", "omar"],
            "links": {ON: "hide"},
            "set": {"gauge": {"value": 0.55}},
            "beats": [
                {"say": "Now the shift gets 256 MB of paper. Leo reserves 4 GB and writes 192 MB.",
                 "voice": "Now the shift gets two hundred fifty-six megabytes of paper. Leo reserves four gigabytes and writes one hundred ninety-two megabytes.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.95}}, "move": [[LB, "write", 0]],
                 "notes": [["left", "the shift: 256 MB of paper", "sand"]]},
                {"say": "Omar tries to free paper first. Then he sends Leo home with no warning: `SIGKILL`.",
                 "voice": "Omar tries to free paper first. Then he sends Leo home with no warning: a kill signal.",
                 "mark": ["leo"], "set": {"gauge": {"value": 0.95}}, "move": [[OL, "kill", 0]],
                 "notes": [["right", "SIGKILL: no clean-up", "danger"]]},
                {"say": "In the code, the shift is a cgroup with `memory.max`. The shell printed `Killed`, with exit code 137.",
                 "voice": "In the code, the shift is a control group with a memory limit. The shell printed killed, with exit code one hundred thirty-seven.",
                 "mark": ["gauge"], "dim": ["leo"], "set": {"gauge": {"value": 0.95}},
                 "notes": [["right", "exit 137, oom_kill 1", "danger"]]},
                {"say": "Omar picks by size, not by guilt. A 1 GB service next to a 50 MB script loses.",
                 "voice": "Omar picks by size, not by guilt. A one gigabyte service next to a fifty megabyte script loses.",
                 "mark": ["omar"], "dim": ["leo"],
                 "notes": [["left", "badness 0 to 1000, plus oom_score_adj", "plain"]]},
                {"say": "And a JVM has two limits. Which one fills first?",
                 "mark": ["leo"]},
            ],
        },
        {   # chapter 5, part 5: two limits for a JVM; back to the first scene
            "part": 4,
            "title": "A heap under the limit fails with an error, a big heap is killed",
            "chips": ["`Hog`, then `Hog` with `-Xmx1g`", "Exit 1 with `OutOfMemoryError`, or exit 137",
                      "`-Xmx` as large as the container"],
            "show": ["binder", "sticker", "nina", "leo", "copier", "gauge", "omar"],
            "links": {ON: "hide"},
            "beats": [
                {"say": "Next shift, Leo runs `Hog` in the same 256 MB kitchen, with a 121 MB heap.",
                 "voice": "Next shift, Leo runs the hog program, with a heap of one hundred twenty-one megabytes.",
                 "mark": ["leo"], "set": {"gauge": {"value": 0.5}}, "move": [[LB, "write", 0]]},
                {"say": "The heap fills first. Leo gets an `OutOfMemoryError` that his code sees, and exit code 1.",
                 "voice": "The heap fills first. Leo gets an out of memory error that his code sees, and exit code one.",
                 "mark": ["leo"], "set": {"gauge": {"value": 0.5}},
                 "notes": [["left", "-Xmx limit: OutOfMemoryError, exit 1", "mint"]]},
                {"say": "With `-Xmx1g`, the heap outgrows the kitchen. After 224 MB, Omar kills the JVM: exit code 137.",
                 "voice": "With a one gigabyte heap, the heap outgrows the kitchen. After two hundred twenty-four megabytes, Omar kills it: exit one hundred thirty-seven.",
                 "mark": ["omar"], "set": {"gauge": {"value": 0.95}}, "move": [[OL, "kill", 0]],
                 "notes": [["right", "-Xmx1g: SIGKILL, exit 137, oom_kill 2", "danger"]]},
                {"say": "Keep the heap well under the limit, and size the limit from RSS under load.",
                 "voice": "Keep the heap well under the limit, and size the limit from R S S under load.",
                 "mark": ["gauge"], "set": {"gauge": {"value": 0.5}}},
                {"say": "The kitchen is calm again. Does your container exit with 137 and no stack trace?",
                 "voice": "The kitchen is calm again. Does your container exit with one hundred thirty-seven and no stack trace?",
                 "mark": ["binder"], "set": {"gauge": {"value": 0.3}},
                 "notes": [["left", "exit 137 and no trace? read memory.events", "mint"]]},
            ],
        },
    ],
}
