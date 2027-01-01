"""The stage of lesson os-02: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/os-02): Docker, number 1 in the middle, the shop, its open orders, and Grace.
The places are those of txn-07, whose stage was checked: one thing in the middle and one on each side."""

D1, S1, O1 = "d1", "s1", "o1"
ALL = ["docker", "orders", "one", "grace", "shop"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a gate in the middle, the first process of a container. Docker stands behind it on the left, and a tray with open orders behind it on the right. In front stands Grace on the left, and the photo shop on the right.",
    "legend": [["please stop: TERM", "req"], ["saved", "back"], ["the end: KILL", "kill"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-160, -150, 340, 332]},
    "slots": {"orders": {"wide": [182, -142], "phone": [88, -114]}, "docker": {"wide": [-182, -142], "phone": [-88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "docker": {"kind": "Server", "at": [-13, 0], "phone": [-7, 0], "name": "Docker"},
        "orders": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Orders", "opts": {"rows": 3, "fresh": False, "scale": 1.15}},
        "one": {"kind": "Gate", "at": [0, 0], "phone": [0, 0], "name": "Number 1", "tag": "over"},
        "grace": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Grace",
                  "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "deep", "hair": "#1F1A17", "scale": 1.25}},
        "shop": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "Shop"},
    },
    "links": {D1: ["docker", "one", {"heads": "end"}], S1: ["one", "shop", {"heads": "both"}], O1: ["one", "orders", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "A number that is too round", "show": ALL,
         "beats": [
             {"say": "Docker stops the old version of the shop at each release.", "mark": ["docker"], "move": [[D1, "req", 0]], "notes": [["docker", "docker stop", "sand"]]},
             {"say": "The stop needs ten seconds, and the status is one hundred and thirty-seven.", "mark": ["one"], "move": [[D1, "kill", 0], [S1, "kill", 700]], "notes": [["mid", "10.15 s, 137", "danger"]]},
             {"say": "Three paid orders are gone.", "mark": ["orders"], "notes": [["orders", "3 lost", "danger"]]},
         ]},
        {"part": 1, "title": "A program with a number", "show": ALL,
         "beats": [
             {"say": "A program that runs is a process, and each process has a number.", "mark": ["shop"], "notes": [["right", "number 7", "sand"]]},
             {"say": "A second number says who started it.", "mark": ["one", "shop"], "notes": [["right", "parent: 1", "plain"]]},
             {"say": "At the top of the tree is number one.", "mark": ["one"], "notes": [["mid", "first process", "sand"]]},
         ]},
        {"part": 2, "title": "Copy, then load", "show": ALL,
         "beats": [
             {"say": "A shell starts a program in two steps. First it copies itself.", "mark": ["one"], "notes": [["mid", "fork", "sand"]]},
             {"say": "Then the copy loads the new program over itself.", "mark": ["shop"], "move": [[S1, "req", 0]], "notes": [["right", "exec", "mint"]]},
             {"say": "The number and the open files stay, and the shell waits.", "mark": ["one", "shop"], "notes": [["mid", "wait", "plain"]]},
         ]},
        {"part": 3, "title": "The end is a number", "show": ALL,
         "beats": [
             {"say": "A process that ends leaves one number for its parent.", "mark": ["shop"], "move": [[S1, "back", 0, "back"]], "notes": [["right", "exit status", "sand"]]},
             {"say": "Zero means that all is well.", "mark": ["one"], "notes": [["mid", "0", "mint"]]},
             {"say": "Until the parent asks, the process is a zombie.", "mark": ["shop"], "notes": [["right", "zombie", "danger"]]},
         ]},
        {"part": 4, "title": "Ask, or force", "show": ALL,
         "beats": [
             {"say": "Grace sends fifteen: please stop. The shop can save its orders.", "mark": ["grace", "orders"], "notes": [["left", "15, TERM", "mint"], ["orders", "3 saved", "mint"]]},
             {"say": "Then the status is one hundred and forty-three.", "mark": ["shop"], "notes": [["right", "143", "mint"]]},
             {"say": "Nine does not ask. The program is gone, and nothing is saved.", "mark": ["shop"], "notes": [["left", "9, KILL", "danger"], ["right", "137", "danger"]]},
         ]},
        {"part": 5, "title": "Who is number one?", "show": ALL,
         "callout": ["warn", "Rule", "Docker sends the message only to number 1."],
         "beats": [
             {"say": "Docker sends the message only to number one, and this is the start script.", "mark": ["docker", "one"], "move": [[D1, "req", 0]], "notes": [["mid", "start.sh", "sand"]]},
             {"say": "The script has no plan for it, and it tells nobody.", "mark": ["one", "shop"], "notes": [["mid", "start.sh: dropped", "danger"]]},
             {"say": "With the word exec, the shop itself is number one.", "voice": "With the command exec, the shop itself is number one.", "mark": ["one", "shop"], "move": [[D1, "req", 0], [S1, "req", 600]], "notes": [["mid", "exec java", "mint"]]},
         ]},
        {"part": 6, "title": "Save what is open", "show": ALL,
         "callout": ["insight", "Rule", "exec brings the message, and the hook saves the work."],
         "beats": [
             {"say": "The shop hears the message, and it takes no new orders.", "mark": ["shop"], "move": [[D1, "req", 0], [S1, "req", 600]], "notes": [["right", "shutdown hook", "sand"]]},
             {"say": "It saves the three open ones.", "mark": ["orders"], "move": [[O1, "back", 0], [O1, "back", 300], [O1, "back", 600]], "notes": [["orders", "3 saved", "mint"]]},
             {"say": "The stop needs less than one second, and no order is lost.", "mark": ["docker"], "notes": [["docker", "0.73 s, 143", "mint"], ["orders", "3 saved", "mint"]]},
         ]},
    ],
}
