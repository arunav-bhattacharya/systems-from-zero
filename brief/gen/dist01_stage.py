"""The stage of lesson dist-01: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/dist-01): Frank with his phone, the server, its table of the payments, the job with its clock, and the other bank.
The way between Frank and the server is the network. The places are those of repl-04, whose stage was checked: one thing in the middle, four around it."""

FS, ST, SB, JS = "fs", "st", "sb", "js"
BASE = ["frank", "table", "server"]
ALL = ["frank", "table", "job", "server", "bank"]

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with the server in the middle. Frank stands behind it on the left with his phone, and the table of the payments stands behind it on the right. In some steps, a job with a clock stands in front on the left, and another bank stands in front on the right.",
    "legend": [["a request", "req"], ["an answer", "msg"], ["a payment", "write"], ["lost, or paid two times", "heavy"]],
    "view": {"wide": [-337, -176, 700, 410], "phone": [-170, -160, 340, 342]},
    "slots": {"table": {"wide": [182, -142], "phone": [88, -138]}, "frank": {"wide": [-182, -142], "phone": [-88, -118]}, "mid": {"wide": [0, 70], "phone": [0, 62]},
              "left": {"wide": [-182, 208], "phone": [-92, 162]}, "right": {"wide": [182, 208], "phone": [92, 162]}},
    "things": {
        "frank": {"kind": "Person", "at": [-13, 0], "phone": [-8, 0], "name": "Frank",
                  "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "phone", "skin": "light", "hair": "#C9A58C", "scale": 1.25}},
        "table": {"kind": "Cylinder", "at": [0, 13], "phone": [-1, 8], "name": "Payments", "tag": "over"},
        "server": {"kind": "Server", "at": [0, 0], "phone": [0, 0], "name": "Server", "tag": "over"},
        "job": {"kind": "Stopwatch", "at": [0, -13], "phone": [0, -8], "name": "Job"},
        "bank": {"kind": "Server", "at": [13, 0], "phone": [8, 0], "name": "Other bank"},
    },
    "links": {FS: ["frank", "server", {"heads": "both"}], ST: ["server", "table", {"heads": "both"}], SB: ["server", "bank", {"heads": "both"}], JS: ["job", "server", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Two lines in the log", "show": BASE,
         "beats": [
             {"say": "Frank pays forty dollars for his taxi. The server takes the money, and its answer gets lost.", "mark": ["server"], "move": [[FS, "req", 0], [ST, "write", 700], [FS, "heavy", 1500, "back"]], "notes": [["table", "1 payment", "sand"]]},
             {"say": "The app says: no network. So he taps again.", "mark": ["frank"], "move": [[FS, "req", 0]], "notes": [["frank", "No network", "danger"]]},
             {"say": "For the server, this is a new request. So it takes the money again.", "mark": ["table"], "move": [[ST, "write", 0], [FS, "msg", 800, "back"]], "notes": [["table", "2 payments", "danger"]]},
         ]},
        {"part": 1, "title": "Six cases, one silence", "show": BASE,
         "beats": [
             {"say": "A request can get lost or come late on the way there, in the server, and on the way back.", "mark": ["server"], "move": [[FS, "req", 0], [FS, "msg", 900, "back"]], "notes": [["mid", "3 x 2 = 6", "sand"]]},
             {"say": "The phone sees the same six times: nothing.", "mark": ["frank"], "notes": [["frank", "timed out", "danger"]]},
             {"say": "But in four of the six cases, the money is taken. In two of them, it goes only later.", "mark": ["table"], "move": [[ST, "write", 300]], "notes": [["table", "paid: 4 of 6", "danger"]]},
         ]},
        {"part": 2, "title": "Yes, no, unknown", "show": BASE,
         "beats": [
             {"say": "So a request has three ends: yes, no, and unknown. No answer means unknown.", "mark": ["frank"], "notes": [["frank", "unknown", "sand"]]},
             {"say": "If no connection opens, this try never left the phone. But an earlier try can still be on its way.", "mark": ["frank"], "dim": ["server"], "notes": [["frank", "this try: not sent", "sand"]]},
         ]},
        {"part": 3, "title": "The receipt and the limit", "show": BASE,
         "beats": [
             {"say": "TCP gives a receipt when the bytes are in the other computer. But it does not say that a program read them.", "mark": ["server"], "move": [[FS, "req", 0], [FS, "msg", 700, "back"]], "notes": [["mid", "93 bytes wait", "sand"], ["table", "0 payments", "sand"]]},
             {"say": "The server stops for four seconds, and then all answers come. Until then, late and dead look the same.", "mark": ["server"], "dim": ["server"], "notes": [["mid", "late or dead?", "danger"], ["table", "1,000 payments", "sand"]]},
         ]},
        {"part": 4, "title": "Try again, and pay two times", "show": BASE,
         "beats": [
             {"say": "Of one thousand payments, one hundred and seventy-seven have no answer. Eighty-two of them are paid.", "mark": ["table"], "notes": [["frank", "no answer: 177", "sand"], ["table", "82 are paid", "sand"]]},
             {"say": "Now each of these phones sends again. So many people pay two times.", "mark": ["table"], "move": [[FS, "req", 0], [ST, "heavy", 800]], "notes": [["table", "two times", "danger"]]},
         ]},
        {"part": 5, "title": "One key for each payment", "show": BASE,
         "beats": [
             {"say": "Before the first try, the app makes a key for this payment, and saves it in the phone.", "mark": ["frank"], "notes": [["frank", "key 7f3a", "mint"]]},
             {"say": "The server saves the key together with the money, in one transaction.", "mark": ["table"], "move": [[FS, "req", 0], [ST, "write", 800]], "notes": [["table", "7f3a, paid", "mint"]]},
             {"say": "The next request has the same key. The server finds it, takes nothing, and sends the old answer.", "mark": ["server"], "move": [[FS, "req", 0], [FS, "msg", 1200, "back"]], "notes": [["table", "7f3a, paid", "mint"], ["frank", "Paid", "mint"]]},
         ]},
        {"part": 6, "title": "The open payments", "show": ALL,
         "beats": [
             {"say": "Is the money at another bank? Then the server saves the payment as open, and asks the bank with the same key.", "mark": ["bank"], "move": [[ST, "write", 0], [SB, "req", 800]], "notes": [["table", "7f3a, open", "sand"]]},
             {"say": "No answer comes, so the payment stays open. Each minute, a job asks again.", "mark": ["job"], "move": [[JS, "req", 0], [SB, "req", 800], [SB, "msg", 1600, "back"]], "notes": [["left", "each minute", "sand"], ["right", "7f3a, paid", "mint"], ["table", "7f3a, paid", "mint"]]},
             {"say": "Another payment gets no answer for ten minutes. So the job cancels its key, and the bank refuses a late request.", "mark": ["bank"], "move": [[JS, "req", 0], [SB, "req", 800]], "notes": [["right", "91d0, cancelled", "sand"], ["table", "91d0, cancelled", "sand"]]},
         ]},
        {"part": 7, "title": "Give the money back", "show": BASE,
         "callout": ["insight", "Rule", "One payment, one key. Make it before the first try, and send the same one again."],
         "beats": [
             {"say": "Olivia searches the old payments: the same person, receiver and amount, in less than five minutes.", "mark": ["table"], "notes": [["table", "2 pairs", "sand"]]},
             {"say": "Frank gets his forty dollars back. This payment has a key too, so it cannot run two times.", "mark": ["frank"], "move": [[ST, "msg", 0, "back"], [FS, "msg", 700, "back"]], "notes": [["frank", "+ 40", "mint"]]},
         ]},
    ],
}
