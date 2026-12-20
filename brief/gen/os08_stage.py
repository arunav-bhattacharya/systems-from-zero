"""The stage of lesson os-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: your cafe, which pours milk by the cup and buys it from a wholesaler who sells only full crates.
2. The people: Ivy and Ben, two cooks (two threads). The wholesaler is the kernel (no name).
3. The stake: a trip to the wholesaler for each cup costs about 270 times a cup from the fridge (1,871 to 2,074 ns
   against 7 ns), and later the cafe holds crates that nobody uses (RSS that stays high).
4. The search: the fridge, from near: a cup goes back to the fridge, not to the wholesaler (the free lists of
   malloc); a large order gets its own crate (mmap); the wholesaler takes back only whole crates (fragmentation).
5. The first fix that fails: one fridge for each cook ends the wait at the fridge door, and each fridge keeps the
   leftovers of its own cook: 17 arenas hold 253 MB.
6. The turn: two fridges (MALLOC_ARENA_MAX=2) hold 33 MB, at the price of some waiting.
7. The return: back in the cafe, a JVM shows the same: NMT stays at 145 MB, and RssAnon falls from about 302 MB to
   about 127 MB with two fridges. In your code: is the memory gap of your service outside NMT?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the cafe of the lesson (`analogy` of
the record): a daily scene nearest to buying in bulk and giving out in pieces. The crate stack shows the crates in
the cafe (RSS).

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The shared fridge stands on the centre line. The truck
of the wholesaler (link to the fridge along v = 4) and the crate stack are a mirror pair at the back. Ivy and Ben are
a mirror pair with links to the fridge along u = -4 and v = 4. Their own fridges (the arenas) are a mirror pair at
the front, and the lens of NMT stands on the centre line at the front.
"""

TF, IF, BF, TI, I2, B3 = "tf", "if", "bf", "ti", "i2", "b3"

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cafe. A tall fridge stands in the middle. The truck of the wholesaler stands at the back "
           "left, and a stack of milk crates at the back right. Ivy stands at a board at the left and Ben at the "
           "right. Later, each of them gets a fridge of their own at the front, and a lens stands between them.",
    "legend": [["a cup out: malloc", "req"], ["a cup back: free", "back"], ["a crate from the wholesaler", "heavy"],
               ["a crate back to the wholesaler", "empty"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -210, 340, 440]},
    "slots": {
        "left": {"wide": [-230, -160], "phone": [0, 180]},
        "right": {"wide": [230, -160], "phone": [0, 210]},
    },
    "things": {
        "truck": {"kind": "LoadTruck", "at": [-11, 4], "phone": [-10, 4], "name": "Wholesaler", "tag": "over",
                  "opts": {"load": "box", "fill": 3}},
        "crates": {"kind": "CrateStack", "at": [-4, 11], "phone": [-4, 10], "name": "Crates in the cafe", "tag": "over",
                   "opts": {"n": 2}},
        "fridge": {"kind": "Fridge", "at": [-4, 4], "phone": [-4, 4], "name": "Fridge", "opts": {"food": 2}},
        "ivy": {"kind": "Cook", "at": [-4, -6], "phone": [-4, -5], "name": "Ivy",
                "opts": {"station": "board", "skin": "light", "hair": "#a0703c", "bun": True}},
        "ben": {"kind": "Cook", "at": [6, 4], "phone": [5, 4], "name": "Ben",
                "opts": {"station": "board", "skin": "deep", "hair": "#1f1a17", "face": "left"}},
        "f2": {"kind": "Fridge", "at": [1, -6], "phone": [1, -5], "name": "Ivy's fridge", "opts": {"food": 3}},
        "f3": {"kind": "Fridge", "at": [6, -1], "phone": [5, -1], "name": "Ben's fridge", "opts": {"food": 3}},
        "lens": {"kind": "Lens", "at": [6, -6], "phone": [5, -5], "name": "NMT"},
    },
    "links": {
        TF: ["truck", "fridge", {"heads": "end"}],
        IF: ["ivy", "fridge", {"heads": "both"}],
        BF: ["ben", "fridge", {"heads": "both"}],
        TI: ["truck", "ivy", {"heads": "both", "prefer": "V"}],
        I2: ["ivy", "f2", {"heads": "both"}],
        B3: ["ben", "f3", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: buy in bulk, pour by the cup
            "part": 0,
            "title": "Ivy pours by the cup, because a crate trip costs 270 times more",
            "chips": ["`malloc(64)` against `mmap` of one page", "1,871 to 2,074 ns against 7 ns",
                      "A system call for each block"],
            "show": ["truck", "crates", "fridge", "ivy", "ben"],
            "links": {TI: "hide", I2: "hide", B3: "hide"},
            "beats": [
                {"say": "Your cafe buys milk only in full crates. Ivy and Ben pour it by the cup.",
                 "mark": ["truck"],
                 "notes": [["left", "a crate is a page", "sand"]]},
                {"say": "One page from `mmap` and back took 1,871 to 2,074 ns. A cup from `malloc` took 7 ns.",
                 "voice": "One page from the kernel and back took about two thousand nanoseconds. A cup from malloc took seven.",
                 "mark": ["ivy"], "move": [[IF, "req", 0, "back"]],
                 "notes": [["right", "mmap round 1,871 to 2,074 ns; malloc 7 ns", "plain"]]},
                {"say": "So the fridge keeps what is left. In the code, the fridge holds the free lists of `malloc`.",
                 "voice": "So the fridge keeps what is left. In the code, the fridge holds the free lists of malloc.",
                 "mark": ["fridge"],
                 "notes": [["left", "the fridge: the free lists", "sand"]]},
                {"say": "A freed cup goes on a list, and a new cup comes from one that fits.",
                 "mark": ["fridge"], "move": [[BF, "back", 0], [BF, "req", 900, "back"]]},
                {"say": "When the fridge is empty, Ivy buys a crate with `brk`. Is each order that small?",
                 "voice": "When the fridge is empty, Ivy buys a crate with B R K. Is each order that small?",
                 "mark": ["truck"], "set": {"crates": {"n": 3}}, "move": [[TF, "heavy", 0]],
                 "notes": [["right", "brk moves the end of the heap", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: small from the heap, large from mmap
            "part": 1,
            "title": "A 200 KB order gets a crate of its own from the truck",
            "chips": ["`sizes.c` under `strace`", "`brk` +135,168; `mmap` for 200 KB and 1 MB",
                      "The next 1 MB stays in the heap"],
            "show": ["truck", "crates", "fridge", "ivy", "ben"],
            "set": {"crates": {"n": 3}},
            "links": {I2: "hide", B3: "hide"},
            "beats": [
                {"say": "The first small cup moves the break by 135,168 bytes, with room to spare.",
                 "voice": "The first small cup moves the break by about one hundred thirty-five kilobytes, with room to spare.",
                 "mark": ["fridge"], "move": [[TF, "heavy", 0], [IF, "req", 900, "back"]]},
                {"say": "The next cups, up to 100 KB, come from the fridge, with no call to the wholesaler.",
                 "voice": "The next cups, up to one hundred kilobytes, come from the fridge, with no call to the wholesaler.",
                 "mark": ["ivy"], "move": [[IF, "req", 0, "back"], [IF, "req", 700, "back"]],
                 "notes": [["left", "100 KB: no system call", "mint"]]},
                {"say": "In the code, a block of 128 KB or more gets its own `mmap`. The 200 KB block did.",
                 "voice": "In the code, a block of one hundred twenty-eight kilobytes or more gets its own map. The two hundred kilobyte block did.",
                 "mark": ["truck"], "move": [[TI, "heavy", 0]],
                 "notes": [["right", "200 KB: its own mmap of 208,896 B", "plain"]]},
                {"say": "Ivy returns a 1 MB crate, and it goes back to the truck at once with `munmap`.",
                 "voice": "Ivy returns a one megabyte crate, and it goes back to the truck at once.",
                 "mark": ["truck"], "move": [[TI, "empty", 0, "back"]],
                 "notes": [["right", "free of 1 MB: munmap at once", "mint"]]},
                {"say": "Her next 1 MB comes from the fridge: glibc raised the limit. What about returned cups?",
                 "voice": "Her next one megabyte comes from the fridge: the allocator raised the limit. What about returned cups?",
                 "mark": ["fridge"], "move": [[TF, "heavy", 0]],
                 "notes": [["left", "threshold rises to 1 MB", "plain"]]},
            ],
        },
        {   # chapter 3, part 3: freed memory stays; whole crates only
            "part": 2,
            "title": "Freed milk stays in the fridge, and RSS stays at 195 MB",
            "chips": ["`frag.c 32`, then `malloc_trim(0)`", "RSS 195 MB, then 33 MB",
                      "A kept peak looks like a leak"],
            "show": ["truck", "crates", "fridge", "ivy", "ben"],
            "set": {"crates": {"n": 9}, "fridge": {"food": 3}},
            "links": {TI: "hide", I2: "hide", B3: "hide"},
            "beats": [
                {"say": "After a rush, Ivy holds 200,000 cups of 1,000 bytes. RSS is 195 MB.",
                 "voice": "After a rush, Ivy holds two hundred thousand cups of one thousand bytes. R S S is one hundred ninety-five megabytes.",
                 "mark": ["crates"],
                 "notes": [["right", "RSS 195 MB, heap 192 MB", "plain"]]},
                {"say": "She frees all cups but one in 32. RSS does not move.",
                 "voice": "She frees all cups but one in thirty-two. R S S does not move.",
                 "mark": ["fridge"], "move": [[IF, "back", 0], [IF, "back", 600]],
                 "notes": [["right", "after free: RSS still 195 MB", "danger"]]},
                {"say": "The wholesaler takes back only whole crates, and a crate with one cup in it stays.",
                 "mark": ["crates"],
                 "notes": [["left", "whole pages only: fragmentation", "sand"]]},
                {"say": "In the code, `malloc_trim(0)` hands back the empty pages, and RSS falls to 33 MB.",
                 "voice": "In the code, malloc trim hands back the empty pages, and R S S falls to thirty-three megabytes.",
                 "mark": ["truck"], "set": {"crates": {"n": 2}}, "move": [[TF, "empty", 0, "back"]],
                 "notes": [["right", "after malloc_trim(0): RSS 33 MB", "mint"]]},
                {"say": "A kept peak levels off, and a leak keeps climbing. Then both cooks need the fridge at once.",
                 "mark": ["ivy", "ben"], "set": {"crates": {"n": 2}}},
            ],
        },
        {   # chapter 4, part 4: arenas: one fridge for each cook
            "part": 3,
            "title": "One fridge for each cook ends the wait, and keeps 16 peaks",
            "chips": ["`arenas.c`, `MALLOC_ARENA_MAX`", "17 arenas: 253 MB; 2 arenas: 33 MB",
                      "Each arena keeps its own peak"],
            "callout": ["tip", "Rule", "Free memory belongs to its arena. Fewer arenas, fewer kept peaks."],
            "show": ["truck", "crates", "fridge", "ivy", "ben", "f2", "f3"],
            "set": {"crates": {"n": 2}},
            "links": {TI: "hide"},
            "beats": [
                {"say": "Now 16 cooks share one fridge door. With one arena, 200,000 cups took 291 to 310 ms.",
                 "voice": "Now sixteen cooks share one fridge door. With one arena, two hundred thousand cups took about three hundred milliseconds.",
                 "mark": ["fridge"], "remove": ["f2", "f3"], "move": [[IF, "req", 0, "back"], [BF, "req", 300, "back"]],
                 "notes": [["left", "1 arena: 291 to 310 ms", "danger"]]},
                {"say": "So each cook gets a fridge, and the same work took 68 to 74 ms.",
                 "voice": "So each cook gets a fridge, and the same work took about seventy milliseconds.",
                 "mark": ["f2", "f3"], "add": ["f2", "f3"], "move": [[I2, "req", 0, "back"], [B3, "req", 0, "back"]],
                 "notes": [["left", "17 arenas: 68 to 74 ms", "mint"]]},
                {"say": "In the code, each fridge is an arena, and it keeps the leftovers of its own cook.",
                 "mark": ["f2", "f3"], "set": {"crates": {"n": 9}},
                 "notes": [["right", "an arena keeps its own peak", "sand"]]},
                {"say": "16 cooks with a 16 MB peak each held RSS 253 MB. With `MALLOC_ARENA_MAX=2`, RSS was 33 MB.",
                 "voice": "Sixteen cooks with a sixteen megabyte peak each held two hundred fifty-three megabytes. With at most two arenas, R S S was thirty-three megabytes.",
                 "mark": ["crates"], "set": {"crates": {"n": 9}},
                 "notes": [["right", "RSS 253 MB, then 33 MB", "plain"]]},
                {"say": "Two fridges mean some waiting and few leftovers. What does a JVM see?",
                 "mark": ["fridge"], "set": {"crates": {"n": 2}}},
            ],
        },
        {   # chapter 5, part 5: NMT and RSS of a JVM; back to the first scene
            "part": 4,
            "title": "NMT stays at 145 MB, and RSS falls with two fridges",
            "chips": ["`-XX:NativeMemoryTracking=summary`", "NMT 145 MB; RssAnon 302 MB, then 127 MB",
                      "NMT does not see zlib"],
            "show": ["truck", "crates", "fridge", "ivy", "ben", "f2", "f3", "lens"],
            "set": {"crates": {"n": 9}},
            "links": {TI: "hide"},
            "beats": [
                {"say": "Back in the cafe, a JVM runs 16 threads that compress with zlib through `Deflater`.",
                 "voice": "Back in the cafe, a Java program runs sixteen threads that compress with a C library.",
                 "mark": ["ivy", "ben"], "move": [[I2, "req", 0, "back"], [B3, "req", 0, "back"]]},
                {"say": "In the code, NMT counts only the crates of the JVM. It showed 145 MB.",
                 "voice": "In the code, native memory tracking counts only the crates of the JVM. It showed one hundred forty-five megabytes.",
                 "mark": ["lens"],
                 "notes": [["left", "NMT committed: 145 MB", "plain"]]},
                {"say": "`RssAnon` was about 302 MB. The leftovers sat in the fridges, out of sight of NMT.",
                 "voice": "R S S was about three hundred two megabytes. The leftovers sat in the fridges, out of sight of tracking.",
                 "mark": ["f2", "f3"],
                 "notes": [["right", "RssAnon about 302 MB", "danger"]]},
                {"say": "With two fridges, `RssAnon` fell to about 127 MB, and NMT did not move.",
                 "voice": "With two fridges, R S S fell to about one hundred twenty-seven megabytes, and tracking stayed.",
                 "mark": ["crates"], "set": {"crates": {"n": 4}}, "remove": ["f2", "f3"],
                 "notes": [["right", "2 arenas: about 127 MB", "mint"]]},
                {"say": "The cafe now runs few fridges. Is the memory gap of your service outside NMT?",
                 "voice": "The cafe now runs few fridges. Is the memory gap of your service outside N M T?",
                 "mark": ["fridge"], "set": {"crates": {"n": 4}}, "remove": ["f2", "f3"],
                 "notes": [["left", "is your gap outside NMT?", "mint"]]},
            ],
        },
    ],
}
