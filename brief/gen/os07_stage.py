"""The stage of lesson os-07: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/os-07): the kernel in the middle, a program, a second program, the pages of the memory, and Zoe.
The places are those of os-02, whose stage was checked: one thing in the middle and one on each side."""

D1, S1, O1 = "d1", "s1", "o1"
ALL = ["second", "pages", "kernel", "zoe", "program"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a gate in the middle, the kernel. A second program stands behind it on the left, and the pages of the memory behind it on the right. In front stands Zoe on the left, and a program on the right.",
    "legend": [["asks for memory", "req"], ["a real page", "back"], ["signal 9", "kill"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-160, -150, 340, 332]},
    "slots": {"pages": {"wide": [182, -142], "phone": [88, -114]}, "second": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "second": {"kind": "Server", "at": [-13, 0], "phone": [-7, 0], "name": "Program 2"},
        "pages": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Pages", "opts": {"rows": 3, "fresh": False, "scale": 1.15}},
        "kernel": {"kind": "Gate", "at": [0, 0], "phone": [0, 0], "name": "Kernel", "tag": "over"},
        "zoe": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Zoe",
                "opts": {"role": "engineer", "shirt": "plum", "face": "right", "hold": "laptop", "skin": "light", "hair": "#3A2A22", "scale": 1.25}},
        "program": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "Program 1"},
    },
    "links": {D1: ["second", "kernel", {"heads": "both"}], S1: ["kernel", "program", {"heads": "both"}], O1: ["kernel", "pages", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "A line with no end", "show": ALL,
         "beats": [
             {"say": "The poster job is gone, and its log has no error.", "mark": ["program"], "notes": [["right", "no error", "danger"]]},
             {"say": "Zoe looks at the status: one hundred and thirty-seven.", "mark": ["zoe"], "notes": [["left", "137 = 128 + 9", "sand"]]},
             {"say": "The nine is a signal, and the kernel sent it.", "mark": ["kernel", "program"], "move": [[S1, "kill", 0]], "notes": [["mid", "signal 9", "danger"]]},
         ]},
        {"part": 1, "title": "A copy that copies nothing", "show": ALL,
         "beats": [
             {"say": "With fork, a program makes a copy of itself. No page is copied.", "mark": ["program", "second"], "notes": [["second", "the copy", "sand"]]},
             {"say": "Both programs see the same pages.", "mark": ["pages"], "move": [[O1, "back", 0, "back"], [D1, "back", 600, "back"], [S1, "back", 600]], "notes": [["pages", "shared", "mint"]]},
             {"say": "Only a page that one of them changes is copied.", "mark": ["second", "pages"], "move": [[D1, "req", 0]], "notes": [["pages", "1 new page", "sand"]]},
         ]},
        {"part": 2, "title": "A file as memory", "show": ALL,
         "beats": [
             {"say": "A program asks to see a file as memory.", "mark": ["program"], "move": [[S1, "req", 0, "back"]], "notes": [["right", "mmap", "sand"]]},
             {"say": "At first, nothing is read. Each page comes at its first touch.", "mark": ["pages"], "move": [[O1, "back", 0, "back"], [S1, "back", 600]], "notes": [["pages", "page of a file", "mint"]]},
             {"say": "The kernel can take back a page that nobody changed.", "mark": ["kernel", "pages"], "notes": [["mid", "takes it back", "plain"]]},
         ]},
        {"part": 3, "title": "More promises than memory", "show": ALL,
         "beats": [
             {"say": "One program asks for twelve gigabytes, and the kernel says yes.", "mark": ["program"], "move": [[S1, "req", 0, "back"]], "notes": [["right", "12 GB: yes", "mint"]]},
             {"say": "A second one asks for twelve, and the answer is yes again.", "mark": ["second"], "move": [[D1, "req", 0]], "notes": [["second", "12 GB: yes", "mint"]]},
             {"say": "The computer has only sixteen. This is overcommit.", "mark": ["pages"], "notes": [["pages", "16 GB", "danger"]]},
         ]},
        {"part": 4, "title": "Who must leave?", "show": ALL,
         "callout": ["warn", "Rule", "The kernel looks at the size, and not at who asked last."],
         "beats": [
             {"say": "Two programs share one container. The second one is large, and it sleeps.", "mark": ["second"], "notes": [["second", "160 MB", "sand"]]},
             {"say": "The first one is small, and it touches more and more pages.", "mark": ["program", "pages"], "move": [[S1, "req", 0, "back"], [S1, "req", 400, "back"]], "notes": [["right", "128 MB", "sand"], ["pages", "limit full", "danger"]]},
             {"say": "The kernel sends the nine to the large one.", "mark": ["kernel", "second"], "move": [[D1, "kill", 0, "back"]], "notes": [["second", "137", "danger"], ["right", "0", "mint"]]},
         ]},
        {"part": 5, "title": "Two limits of a Java program", "show": ALL,
         "beats": [
             {"say": "A Java program has two limits: its heap, and the container.", "mark": ["program"], "notes": [["right", "two limits", "sand"]]},
             {"say": "If the heap is full first, Java writes an error with the line of code.", "mark": ["program"], "notes": [["right", "error, status 1", "sand"]]},
             {"say": "If the container is full first, only one hundred and thirty-seven is left.", "mark": ["kernel", "program"], "move": [[S1, "kill", 0]], "notes": [["right", "137", "danger"]]},
         ]},
        {"part": 6, "title": "Calculate the night", "show": ALL,
         "callout": ["insight", "Rule", "Make the container larger than the full process with the real work."],
         "beats": [
             {"say": "Zoe measures the full process, and not only the heap.", "mark": ["zoe", "program"], "notes": [["right", "1,095 MB", "sand"]]},
             {"say": "The container was smaller than this number.", "mark": ["pages"], "notes": [["pages", "1,024 MB", "danger"]]},
             {"say": "With more room, the poster is ready, and the status is zero.", "mark": ["program"], "move": [[O1, "back", 0, "back"], [S1, "back", 600]], "notes": [["pages", "1,536 MB", "mint"], ["right", "0", "mint"]]},
         ]},
    ],
}
