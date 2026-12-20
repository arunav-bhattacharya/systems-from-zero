"""The stage of lesson os-12: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/os12.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: one Linux machine of your bank at night. It runs the payments program and the nightly job, each in a
   container, told as a block of flats with two flats.
2. The people: Mia, who lives in the payments flat (the payments program), and Sam, who lives in the flat of the
   nightly job. The building's one power supply is the kernel.
3. The stake: last night, Sam's job made copies until Mia's program could not start a thread.
4. The search: one flat, from near. Inside, `sleep` is PID 1; from the host it is PID 33284, and `uname -r` is the
   same on the two sides: a container is a process on the one kernel.
5. The first fix: walls (namespaces). unshare gives a shell its own hostname, PIDs and network, and Sam's copies still
   use up the tasks of the one kernel: a wall hides, and it limits nothing.
6. The turn: the meter with its own fuse (the cgroup): pids.max 20 stops fork number 20, memory.max 64M kills the hog
   with exit code 137, in Sam's flat only. The limits: house rules (capabilities, seccomp) limit root; the furnished
   flat (overlay) keeps each change in the tenant's own boxes; the JVM must read the meter to size its heap.
7. The return: the next night, Sam's job stops at its own fuse, and Mia's program starts its threads and notices
   nothing. In your code: what did your JVM detect?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the analogy of the lesson (`analogy` of
the record), the block of flats of the video: walls and letterbox, the meter with its own fuse, the house rules, the
furnished flat. The picture breaks at the wiring: the flats share one power supply here on purpose, so the stage
shows the break (one kernel for the two containers). The heap is a Gauge, the course picture of a value against a
limit.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The one power supply (the kernel) stands in the middle,
on the centre line. The two flats are a mirror pair at the front left and the front right, on links along u = 0 and
v = 0. Each flat has its meter with a fuse at its outer side, a mirror pair. The house rules stand at the back, on the
centre line. Mia's heap gauge (back left) and Sam's task count (back right) are a mirror pair.
"""

K_A, K_B = "ka", "kb"   # the power supply (the kernel) to Mia's flat and to Sam's flat

MIA = {"shirt": "green", "skin": "light", "hair": "#6b4a2e", "bun": True, "face": "right"}
SAM = {"shirt": "orange", "skin": "deep", "hair": "#1f1a17", "face": "left"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric block of flats, cut open. Mia's flat, the payments program, is at the front left, and Sam's "
           "flat, the nightly job, at the front right. Each flat has a numbered door, a letterbox and a sofa, and a "
           "meter with a fuse at its side. One power supply in the middle feeds the two flats. A card with the house "
           "rules stands at the back, between a heap gauge and a task count.",
    "legend": [["the one kernel feeds each flat", "req"], ["a fork or a page that the fuse stops", "kill"],
               ["an answer that comes back", "back"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 420]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-215, 160], "phone": [0, 160]},
        "right": {"wide": [215, 160], "phone": [0, 185]},
    },
    "things": {
        "kernel": {"kind": "Generator", "at": [-5, 4], "phone": [-5, -2], "name": "One kernel", "opts": {"n": 1, "on": True}},
        "flatA": {"kind": "Flat", "at": [-5, -7], "phone": [-9, 6], "name": "Mia, payments",
                  "opts": {"num": "1", "tenant": MIA, "wall": "green"}},
        "flatB": {"kind": "Flat", "at": [6, 4], "phone": [4, -1], "name": "Sam, nightly job",
                  "opts": {"num": "1", "tenant": SAM, "wall": "sand"}},
        "fuseA": {"kind": "FuseBox", "at": [-11, -10], "phone": [-4, 12], "name": "Mia's meter",
                  "opts": {"state": "closed", "word": "none"}},
        "fuseB": {"kind": "FuseBox", "at": [10, 11], "phone": [-1, -7], "name": "Sam's meter",
                  "opts": {"state": "closed", "word": "none"}},
        "rules": {"kind": "RuleCard", "at": [-10, 9], "phone": [1, 7], "name": "House rules",
                  "opts": {"word": "rules", "tone": "red", "lines": 3}},
        "heap": {"kind": "Gauge", "at": [-17, 1], "phone": [-7, 16], "name": "Mia's heap", "opts": {"value": .25}},
        "tasks": {"kind": "Tally", "at": [-1, 17], "phone": [1, 7], "name": "Sam's tasks",
                  "opts": {"total": "0", "marks": 0}},
    },
    "links": {
        K_A: ["kernel", "flatA", {"heads": "end"}],
        K_B: ["kernel", "flatB", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a container is a process on the one kernel
            "part": 0,
            "title": "Two flats, one power supply: two containers on one kernel",
            "chips": ["`docker run` of `sleep`", "PID 1 inside, PID 33284 outside", "A kernel bug reaches each container"],
            "show": ["kernel", "flatA", "flatB"],
            "beats": [
                {"say": "Night at your bank: one machine runs the payments program and the nightly job, each in a container.",
                 "mark": ["flatA", "flatB"],
                 "notes": [["top", "one machine, two containers", "sand"]]},
                {"say": "Picture a block of flats. Mia lives in the payments flat, and Sam in the flat of the nightly job.",
                 "mark": ["flatA"]},
                {"say": "Inside, `ps` shows `sleep` as PID 1. From the host, the same process is PID 33284.",
                 "voice": "Inside, P S shows sleep as process one. From the host, it has a number above thirty-three thousand.",
                 "mark": ["flatA"],
                 "notes": [["left", "PID 1 inside, 33284 outside", "plain"]]},
                {"say": "`uname -r` prints the same kernel on the two sides. No second kernel starts.",
                 "voice": "The uname command prints the same kernel on the two sides. No second kernel starts.",
                 "mark": ["kernel"], "move": [[K_A, "req", 0], [K_B, "req", 300]],
                 "notes": [["right", "one kernel: 6.12.76-linuxkit", "sand"]]},
                {"say": "Last night, Sam's job made copies, and then Mia's program failed to start a thread. Why?",
                 "mark": ["flatB"],
                 "notes": [["top", "Sam's copies, Mia's threads fail", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: namespaces are the walls and the letterbox
            "part": 1,
            "title": "Walls give each flat its own door number, and they limit nothing",
            "chips": ["`unshare --pid --uts --net`", "Own hostname, PID 1, no network", "Hidden tasks still use the kernel"],
            "callout": ["warn", "Rule", "A namespace hides. It does not limit."],
            "show": ["kernel", "flatA", "flatB"],
            "beats": [
                {"say": "The walls and the letterbox are namespaces. Each tenant sees only their own rooms, and each door says 1.",
                 "voice": "The walls and the letterbox are namespaces. Each tenant sees only their own rooms, and each door says one.",
                 "mark": ["flatA", "flatB"]},
                {"say": "`unshare` gives a shell new walls. It names itself `ledger-box`, and the box keeps `box-priv`.",
                 "voice": "Unshare gives a shell new walls. It names itself ledger box, and the box outside keeps its own name.",
                 "mark": ["flatB"],
                 "notes": [["top", "ledger-box inside, box-priv outside", "sand"]]},
                {"say": "Inside, `ps -e` lists 2 processes, with `bash` as PID 1. The box has 3.",
                 "voice": "Inside, P S lists two processes, with bash as process one. The box has three.",
                 "mark": ["flatB"],
                 "notes": [["left", "2 processes inside, 3 outside", "plain"]]},
                {"say": "The new network has only a loopback, switched off. The box has 11 devices.",
                 "voice": "The new network has only a loopback, switched off. The box has eleven devices.",
                 "mark": ["flatB"],
                 "notes": [["right", "inside: lo DOWN, no eth0", "plain"]]},
                {"say": "Sam's copies had small PIDs behind their walls. Each copy was still a task of the one kernel.",
                 "mark": ["kernel"], "move": [[K_B, "req", 0], [K_B, "req", 250], [K_B, "req", 500]],
                 "notes": [["top", "seeing less is not using less", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the cgroup is the meter with its own fuse
            "part": 2,
            "title": "Each flat has a meter, and its fuse trips for that flat only",
            "chips": ["`pids.max` 20, `memory.max` 64M", "Fork 20 fails; the hog exits 137",
                      "No limits: neighbours share a leak"],
            "show": ["kernel", "flatA", "flatB", "fuseA", "fuseB", "tasks"],
            "set": {"tasks": {"total": "0", "marks": 0}},
            "beats": [
                {"say": "The meter with its own fuse is the cgroup. Sam's flat gets `pids.max` 20 and `memory.max` 64M.",
                 "voice": "The meter with its own fuse is the cgroup. Sam's flat gets a limit of twenty tasks and sixty-four megabytes.",
                 "mark": ["fuseB"], "set": {"fuseB": {"word": "20"}}},
                {"say": "`forks.c` got 19 children, and fork number 20 failed with `EAGAIN`.",
                 "voice": "The fork demo got nineteen children, and fork number twenty failed with a try-again error.",
                 "mark": ["tasks"], "set": {"tasks": {"total": "19", "marks": 10}},
                 "move": [[K_B, "kill", 0]],
                 "notes": [["right", "fork 20: EAGAIN", "danger"]]},
                {"say": "`hog.c` held 48 MB. The next block of 16 MB tripped the fuse: exit code 137.",
                 "voice": "The hog demo held forty-eight megabytes. The next block of sixteen tripped the fuse: exit code one three seven.",
                 "mark": ["fuseB"], "set": {"fuseB": {"word": "64M", "state": "open"}},
                 "notes": [["top", "Killed: exit code 137", "danger"]]},
                {"say": "First the kernel reclaims memory in the group. Then the OOM killer runs in that group only.",
                 "voice": "First the kernel reclaims memory in the group. Then the out-of-memory killer runs in that group only.",
                 "mark": ["fuseB"],
                 "notes": [["right", "memory.events: oom_kill 1", "plain"]]},
                {"say": "Mia's fuse stays on. Her program starts its threads and notices nothing.",
                 "mark": ["flatA", "fuseA"], "move": [[K_A, "req", 0]],
                 "notes": [["left", "Mia: threads start", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: house rules (capabilities, seccomp) and the furnished flat (overlay)
            "part": 3,
            "title": "House rules limit root, and the tenant's boxes leave with them",
            "chips": ["`--cap-drop CHOWN`, `docker diff`", "`date -s`: Operation not permitted",
                      "Data outside a volume is lost"],
            "show": ["kernel", "flatA", "flatB", "rules"],
            "beats": [
                {"say": "Root in a container is root with fewer powers. `chown` works, and `date -s` fails: Operation not permitted.",
                 "voice": "Root in a container is root with fewer powers. Changing an owner works, and setting the clock fails: operation not permitted.",
                 "mark": ["rules"],
                 "notes": [["top", "date -s: Operation not permitted", "danger"]]},
                {"say": "The house rules are capabilities. The flat has 14, with `cap_chown` and no `cap_sys_time`.",
                 "voice": "The house rules are capabilities. The flat has fourteen, with the power to change owners and not to set the clock.",
                 "mark": ["rules"],
                 "notes": [["left", "14 capabilities, no clock", "plain"]]},
                {"say": "The seccomp filter removes whole calls, such as `unshare` and `mount`.",
                 "voice": "The seccomp filter removes whole calls, such as unshare and mount.",
                 "mark": ["rules"]},
                {"say": "The furnished flat is the overlay: 7 read-only image layers, and an empty upper layer for the tenant.",
                 "voice": "The furnished flat is the overlay: seven read-only image layers, and an empty upper layer for the tenant.",
                 "mark": ["flatA"],
                 "notes": [["right", "7 image layers, 1 upper layer", "sand"]]},
                {"say": "Mia's changes go into her own boxes. `docker rm` takes them away, and the image stays the same.",
                 "voice": "Mia's changes go into her own boxes. Docker remove takes them away, and the image stays the same.",
                 "mark": ["flatA"], "set": {"flatA": {"boxes": 3}}},
            ],
        },
        {   # chapter 5, part 5: the JVM reads the meter; back to the first scene
            "part": 4,
            "title": "Mia's JVM reads her meter, and sizes its heap from the limit",
            "chips": ["`java -XshowSettings:system`", "1 GB limit: 256 MB heap, 2 CPUs",
                      "Support off: 1,984 MB heap, exit 137"],
            "callout": ["insight", "Rule", "Check what the JVM detected. Do not assume that it saw the container."],
            "show": ["kernel", "flatA", "flatB", "fuseA", "fuseB", "heap", "tasks"],
            "set": {"fuseA": {"word": "1 GB"}, "fuseB": {"word": "20"}, "tasks": {"total": "19", "marks": 10}},
            "beats": [
                {"say": "Mia's JVM reads the meter of her flat at start: `memory.max` and `cpu.max`.",
                 "voice": "At start, Mia's JVM reads the meter of her flat: the memory limit and the CPU limit.",
                 "mark": ["fuseA"]},
                {"say": "Under 1 GB and 1.5 CPUs, it chose a 256 MB heap and 2 CPUs.",
                 "voice": "Under one gigabyte and one and a half CPUs, it chose a heap of a quarter gigabyte and two CPUs.",
                 "mark": ["heap"], "set": {"heap": {"value": .25}},
                 "notes": [["left", "1 GB limit: 256 MB heap", "mint"]]},
                {"say": "With container support off, it sized itself for the machine: a 1,984 MB heap, twice the limit.",
                 "voice": "With container support off, it sized itself for the machine: almost two gigabytes, twice the limit.",
                 "mark": ["heap"], "set": {"heap": {"value": 1}},
                 "notes": [["right", "support off: 1,984 MB heap", "danger"]]},
                {"say": "That JVM runs until its heap grows past 1 GB. Then the fuse trips: exit code 137.",
                 "voice": "That JVM runs until its heap grows past one gigabyte. Then the fuse trips: exit code one three seven.",
                 "mark": ["fuseA"], "set": {"fuseA": {"state": "open"}}},
                {"say": "Next night, Sam's job stops at its own fuse, and Mia notices nothing. What did your JVM detect?",
                 "mark": ["flatA", "fuseB"], "set": {"fuseA": {"state": "closed"}, "fuseB": {"state": "open"}, "heap": {"value": .25}},
                 "move": [[K_A, "req", 0]],
                 "notes": [["top", "each container with its own limits", "mint"],
                           ["right", "Sam: stopped at his own fuse", "mint"]]},
            ],
        },
    ],
}
