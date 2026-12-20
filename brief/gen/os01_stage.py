"""The stage of lesson os-01: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: a bank hall. The vault holds the disks and the memory, and only the teller goes in. Your program is
   a customer at the glass.
2. The people: Anna, the customer (your program), Ben, the teller (the kernel), and Omar, the guard at the glass
   (seccomp).
3. The stake: Anna cannot touch the vault, so each file costs her one slip and one trip, and a Java visit takes
   about 1,430 slips.
4. The search: one visit, slip by slip: count them, then follow one slip from the glass to the vault and back.
5. The first fix: walk past the glass into the vault (a plain call into the kernel). It skips the check, so the bank
   has one door: the trap. Watch only Anna (strace with no -f), and the service looks stuck.
6. The turn: Omar turns away some forms by their number (seccomp), and Ben writes the time on a board on the wall,
   which Anna reads with no slip (the vDSO).
7. The return: Anna's next visit. She reads the time on the board and queues only for files. In your code: how many
   slips does your service hand in, and for what?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the bank counter of the lesson text and
of the old video. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The vault, Ben and Anna are on the centre line, Anna at
the front. Omar (right) and the board (left) are a mirror pair. A slip goes from Anna to Omar along u = 6, and from
Omar to Ben along v = 5. Anna reads the board along v = -6, and Ben writes it along u = -5. Helper 173 stands on the
centre line in front of Anna.
"""

AG, GT, AB, TB = "ag", "gt", "ab", "tb"     # Anna to Omar, Omar to Ben, Anna to the board, Ben to the board

BOARD_OFF = {AB: "hide", TB: "hide"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric bank hall. A steel vault stands at the back. Ben, the teller, stands at his counter in front "
           "of it. Anna, a customer, stands at the front. Omar, a guard, has a small guard house with a bar on the "
           "right, and a board with the time hangs on the left.",
    "legend": [["a slip: a system call", "req"], ["the answer", "back"], ["a slip turned away", "kill"],
               ["a look at the board", "ping"]],
    "view": {"wide": [-350, -256, 700, 486], "phone": [-170, -272, 340, 500]},
    "slots": {
        "top": {"wide": [0, -236], "phone": [0, -252]},
        "left": {"wide": [-215, -90], "phone": [0, 182]},
        "right": {"wide": [215, -90], "phone": [0, 213]},
    },
    "things": {
        "vault": {"kind": "Vault", "at": [-11, 11], "phone": [-12, 12], "name": "Vault", "tag": "over"},
        "ben": {"kind": "ServiceDesk", "at": [-5, 5], "phone": [-6, 6], "name": "Ben, the teller",
                "opts": {"sign": "slips", "skin": "deep", "hair": "#1f1a17", "glasses": True}},
        "omar": {"kind": "BorderBar", "at": [6, 5], "phone": [1, 6], "name": "Omar, the guard",
                 "opts": {"open": True, "sign": "forms"}},
        "board": {"kind": "WallBoard", "at": [-5, -6], "phone": [-6, -1], "name": "Time board",
                  "opts": {"rows": ["09:41"]}},
        "anna": {"kind": "Person", "at": [6, -6], "phone": [1, -1], "name": "Anna, your program",
                 "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
        "helper": {"kind": "Person", "at": [10, -10], "phone": [5, -5], "name": "Helper 173",
                   "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                            "hair": "#2b211c"}},
    },
    "links": {
        AG: ["anna", "omar", {"heads": "end"}],
        GT: ["omar", "ben", {"heads": "end"}],
        AB: ["anna", "board", {"heads": "end", "variant": "dashed"}],
        TB: ["ben", "board", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: user mode, and a system call as a numbered request
            "part": 0,
            "title": "Anna cannot go into the vault, so each file costs one slip",
            "chips": ["`openat`, `read`, `write`: numbered requests", "The kernel checks, works, returns a number",
                      "A failed call returns -1 and `ENOENT`"],
            "show": ["vault", "ben", "omar", "board", "anna"],
            "links": BOARD_OFF,
            "beats": [
                {"say": "Your program is Anna, a customer in a bank hall. She needs a file from the vault.",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "notes": [["top", "Anna: your program, in user mode", "sand"]]},
                {"say": "Only Ben, the teller, goes in. In the code, Ben is the kernel, and the vault is the hardware.",
                 "mark": ["vault"], "dim": ["omar", "board"],
                 "notes": [["top", "Ben: the kernel, in kernel mode", "sand"]]},
                {"say": "So Anna writes a slip with a form number, `openat`, and pushes it under the glass. The slip is a system call.",
                 "voice": "So Anna writes a slip with a form number, open at, and pushes it under the glass. That is a system call.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["right", "a slip: a numbered request", "plain"]]},
                {"say": "For `/etc/hostname`, Ben returns 3: the number of the open file.",
                 "voice": "For a file that exists, Ben returns three: the number of the open file.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "move": [[GT, "back", 0, "back"], [AG, "back", 700, "back"]],
                 "notes": [["right", "openat of the hostname file = 3", "mint"]]},
                {"say": "For `/etc/nope`, the answer is -1 with `ENOENT`. How many slips does one visit take?",
                 "voice": "For a missing file, the answer is minus one. How many slips does one visit take?",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700], [GT, "back", 1500, "back"], [AG, "back", 2200, "back"]],
                 "notes": [["right", "a missing file = -1 ENOENT", "danger"]]},
            ],
        },
        {   # chapter 2, part 1: count the calls
            "part": 1,
            "title": "A C hello world takes 28 slips, and Java takes about 1,430",
            "chips": ["`strace -c` counts the calls", "Java: 1,424, 1,428 and 1,448", "The start of the JVM is most of it"],
            "show": ["vault", "ben", "omar", "board", "anna"],
            "links": BOARD_OFF,
            "beats": [
                {"say": "You count the slips of one visit with `strace -c`. A C hello world hands in 28.",
                 "voice": "You count the slips of one visit with S trace. A C hello world hands in twenty-eight.",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["top", "C hello world: 28 calls", "plain"]]},
                {"say": "Then Anna runs a Java hello world. The count is about 1,430: 1,424, 1,428 and 1,448 in three runs.",
                 "voice": "Then Anna runs a Java hello world. The count is about one thousand four hundred and thirty, in three runs.",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [AG, "req", 400], [AG, "req", 800], [GT, "req", 700], [GT, "req", 1100]],
                 "notes": [["top", "Java hello world: about 1,430 calls", "danger"]]},
                {"say": "Most slips set up the JVM. `mmap` gets memory 275 times, and `futex` runs 237 to 266 times.",
                 "voice": "Most slips set up the J V M. Map memory runs two hundred and seventy-five times, and futex runs about two hundred and fifty times.",
                 "mark": ["vault"], "dim": ["omar", "board"],
                 "notes": [["top", "275 mmap, 237 to 266 futex", "plain"]]},
                {"say": "The one `write` that prints the line is near the end. Then you ask what one slip does after the glass.",
                 "voice": "The one write that prints the line is near the end. Then you ask what one slip does after the glass.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["top", "one write for the line, then the end", "mint"]]},
            ],
        },
        {   # chapter 3, part 2: the trap
            "part": 2,
            "title": "The bank has one door, and Ben checks each slip at it",
            "chips": ["`svc #0`, number in `x8`", "EL0 to EL1, the check, then `eret`", "156 to 159 ns for each trap"],
            "callout": ["insight", "Rule", "A program never chooses where it lands in the kernel."],
            "show": ["vault", "ben", "omar", "board", "anna"],
            "links": BOARD_OFF,
            "beats": [
                {"say": "Why not walk past the glass? Anna can then land after the check, with full power.",
                 "mark": ["vault"], "dim": ["omar", "board"],
                 "notes": [["top", "a jump into the kernel skips the check", "danger"]]},
                {"say": "So the bank has one door: on arm64, the instruction `svc #0`. This switch is a trap.",
                 "voice": "So the bank has one door: on arm sixty-four, one special instruction. This switch is a trap.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "notes": [["top", "svc #0: the one door, a trap", "plain"]]},
                {"say": "For `write`, Anna puts form 64 in `x8`. The CPU goes from EL0 to EL1.",
                 "voice": "For write, Anna puts form sixty-four in X eight. The CPU goes to kernel mode.",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["right", "x8 = 64, inputs in x0 to x2", "plain"]]},
                {"say": "Ben checks that file 1 is open and that the address is not in the vault. Then he copies 3 bytes.",
                 "voice": "Ben checks that file one is open and that the address is not in the vault. Then he copies three bytes.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "move": [[GT, "back", 1200, "back"], [AG, "back", 1900, "back"]],
                 "notes": [["right", "the address check, then x0 = 3", "mint"]]},
                {"say": "Each trip costs 156 to 159 ns. But who hands in the slips of Java?",
                 "voice": "Each trip costs about one hundred and fifty-seven nanoseconds. But who hands in the slips of Java?",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "notes": [["top", "156 to 159 ns for each trap", "plain"]]},
            ],
        },
        {   # chapter 4, part 3: the JVM trace, the launcher thread waits
            "part": 3,
            "title": "Watch only Anna, and the Java service looks stuck",
            "chips": ["`strace -f`: one TID on each line", "172 starts 173, then waits on `futex`",
                      "`strace -p` with no `-f` shows one line"],
            "show": ["vault", "ben", "omar", "board", "anna", "helper"],
            "links": BOARD_OFF,
            "beats": [
                {"say": "You watch the full visit with `strace -f`. Each slip now has a TID, the number of a person.",
                 "voice": "You watch the full visit with S trace and all its threads. Each slip now names a person.",
                 "mark": ["anna"], "dim": ["omar", "board"],
                 "notes": [["top", "strace -f: 21 TIDs in one trace", "plain"]]},
                {"say": "Anna is 172. She finds `libjvm.so`, starts helper 173 with `clone`, and then waits on a `futex`.",
                 "voice": "Anna is one hundred seventy-two. She finds the J V M, starts helper one hundred seventy-three, and then she waits.",
                 "mark": ["helper"], "dim": ["omar", "board"],
                 "notes": [["top", "172: clone 173, then futex", "plain"]]},
                {"say": "Helper 173 builds the JVM, starts the others, and hands in the one `write`.",
                 "voice": "Helper one hundred seventy-three builds the J V M, starts the others, and hands in the one write.",
                 "mark": ["helper"], "dim": ["omar", "board"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["top", "173 write(1, \"hello from the JVM\\n\", 19)", "mint"]]},
                {"say": "Watch only Anna, with no `-f`, and you see one `futex` line. The service looks stuck.",
                 "voice": "Watch only Anna, with no follow flag: one wait line. The service looks stuck.",
                 "mark": ["anna"], "dim": ["omar", "board", "helper"],
                 "notes": [["top", "no -f: one futex line, then nothing", "danger"]]},
                {"say": "Failed slips are normal: 30 `EAGAIN` and 23 `ENOENT`. But one failure is strange.",
                 "voice": "Failed slips are normal: thirty try again, and twenty-three no such file. But one failure is strange.",
                 "mark": ["ben"], "dim": ["omar", "board"],
                 "notes": [["top", "30 EAGAIN, 23 ENOENT: a normal tail", "plain"]]},
            ],
        },
        {   # chapter 5, part 4: seccomp
            "part": 4,
            "title": "Omar turns away the form `clone3` before Ben sees it",
            "chips": ["Docker's default seccomp profile", "`clone3` gets `ENOSYS`, so glibc uses `clone`",
                      "With `EPERM`, each thread start fails"],
            "show": ["vault", "ben", "omar", "board", "anna"],
            "links": BOARD_OFF,
            "beats": [
                {"say": "One slip asked for `clone3`, and the answer was `ENOSYS`: not implemented. But Ben has `clone3`.",
                 "voice": "One slip asked for clone three, and the answer was: not implemented. But Ben has clone three.",
                 "mark": ["anna"], "set": {"omar": {"open": False}},
                 "move": [[AG, "kill", 0]],
                 "notes": [["right", "clone3 = -1 ENOSYS", "danger"]]},
                {"say": "Omar, the guard, sent it back. In the code, Omar is seccomp, the filter that Docker gives each container.",
                 "mark": ["omar"], "set": {"omar": {"open": False}},
                 "notes": [["right", "Omar: seccomp in filter mode, Seccomp: 2", "sand"]]},
                {"say": "Omar reads only the form number and six values. He turns away about 44 of more than 300 forms.",
                 "voice": "Omar reads only the form number and six values. He turns away about forty-four of more than three hundred forms.",
                 "mark": ["omar"], "set": {"omar": {"open": False}},
                 "notes": [["right", "about 44 of more than 300 calls", "plain"]]},
                {"say": "He says `ENOSYS`, so Anna hands in the older form, `clone`. All 20 threads start.",
                 "voice": "He says not implemented, so Anna hands in the older form, clone. All twenty threads start.",
                 "mark": ["anna"],
                 "move": [[AG, "req", 0], [GT, "req", 700]],
                 "notes": [["right", "20 clone lines, and the JVM runs", "mint"]]},
                {"say": "Anna also asks Ben the time, again and again. Must each look at the clock cost a trip?",
                 "mark": ["board"]},
            ],
        },
        {   # chapter 6, part 5: the vDSO; back to the first scene
            "part": 5,
            "title": "The board on the wall gives the time with no slip",
            "chips": ["`System.nanoTime()` through the vDSO", "17.6 to 18.2 ns, not 157 ns",
                      "strace and seccomp do not see it"],
            "callout": ["tip", "Rule", "The vDSO answers only what the kernel can write ahead of time."],
            "show": ["vault", "ben", "omar", "board", "anna"],
            "beats": [
                {"say": "Anna times each call to the card network, twice for each payment. Each trap costs about 157 ns.",
                 "voice": "Anna times each call to the card network, twice for each payment. Each trap costs about one hundred and fifty-seven nanoseconds.",
                 "mark": ["anna"], "links": BOARD_OFF,
                 "move": [[AG, "req", 0], [GT, "req", 700]]},
                {"say": "So Ben writes the clock on a board, and Anna reads it with no queue. In the code, the board is the vDSO.",
                 "voice": "So Ben writes the clock on a board, and Anna reads it with no queue. In the code, the board is the V D S O.",
                 "mark": ["board"], "set": {"board": {"rows": ["!09:42"]}},
                 "move": [[TB, "write", 0], [AB, "ping", 900]],
                 "notes": [["left", "the board: the vDSO and [vvar]", "sand"]]},
                {"say": "One look costs 17.6 to 18.2 ns. Omar and strace never see it: 1,000,000 looks gave 3 slips.",
                 "voice": "One look costs about eighteen nanoseconds. Omar and S trace never see it: one million looks gave three slips.",
                 "mark": ["board"],
                 "move": [[AB, "ping", 0], [AB, "ping", 600]],
                 "notes": [["left", "17.6 to 18.2 ns for each read", "mint"]]},
                {"say": "On her next visit, Anna reads the board and queues only for files. How many slips does your service hand in?",
                 "mark": ["anna"],
                 "move": [[AB, "ping", 0], [AG, "req", 900], [GT, "req", 1600]],
                 "notes": [["top", "count your own calls with strace -f -c", "mint"]]},
            ],
        },
    ],
}
