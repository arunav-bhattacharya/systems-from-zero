"""The stage of lesson net-01: the map of the page. One step for each part, with the name of the part, and one move for each beat.
The things are those of the film (videos/films/net-01): Ivo, the router, the ticket server, the name server and the log of Tom.
The places are those of txn-07, whose stage was checked: one thing in the middle and one on each side."""

CR, RS, RN, RL = "cr", "rs", "rn", "rl"

STAGE = {
    "labels": ["", "", ""],
    "alt": "An isometric floor with a router in the middle. Ivo with his phone stands behind it on the left, and the list of names lies behind it on the right. In front stands Tom on the left, and the ticket server on the right.",
    "legend": [["a question of the phone", "req"], ["an answer", "back"]],
    "view": {"wide": [-350, -176, 700, 410], "phone": [-160, -150, 340, 332]},
    "slots": {"names": {"wide": [182, -142], "phone": [88, -114]}, "mid": {"wide": [0, 70], "phone": [0, -86]},
              "left": {"wide": [-182, 208], "phone": [-88, 152]}, "right": {"wide": [182, 208], "phone": [88, 152]}},
    "things": {
        "ivo": {"kind": "Person", "at": [-13, 0], "phone": [-7, 0], "name": "Ivo",
                "opts": {"role": "customer", "shirt": "slate", "face": "right", "hold": "phone", "skin": "light", "hair": "#4a4542", "scale": 1.25}},
        "names": {"kind": "Ledger", "at": [0, 13], "phone": [0, 7], "name": "Names", "opts": {"rows": 3, "fresh": False, "scale": 1.15}},
        "router": {"kind": "Globe", "at": [0, 0], "phone": [0, 0], "name": "Router", "tag": "over"},
        "tom": {"kind": "Person", "at": [0, -13], "phone": [0, -7], "name": "Tom",
                "opts": {"role": "engineer", "shirt": "teal", "face": "right", "hold": "laptop", "skin": "light", "hair": "#6B4A35", "scale": 1.25}},
        "server": {"kind": "Server", "at": [13, 0], "phone": [7, 0], "name": "Server"},
    },
    "links": {CR: ["ivo", "router", {"heads": "both"}], RS: ["router", "server", {"heads": "both"}], RN: ["router", "names", {"heads": "both"}]},
    "steps": [
        {"part": 0, "title": "Twenty milliseconds, two seconds", "show": ["ivo", "names", "router", "tom", "server"],
         "callout": ["warn", "Rule", "The log of the server does not see the way."],
         "beats": [
             {"say": "Ivo presses the button, and he waits for two seconds.", "mark": ["ivo"], "move": [[CR, "req", 200], [RS, "req", 1100]], "notes": [["mid", "Ivo: 2,029 ms", "danger"]]},
             {"say": "Tom reads the log of the server: twenty milliseconds for each ticket.", "mark": ["server"], "notes": [["right", "work: 20 ms", "mint"]]},
             {"say": "So the time is lost between the phone and the server.", "mark": ["tom", "router"], "notes": [["left", "where are 2 seconds?", "sand"]]},
         ]},
        {"part": 1, "title": "A name, a number, a port", "show": ["ivo", "names", "router", "tom", "server"],
         "beats": [
             {"say": "The phone knows only a name, and the network sends only to numbers.", "mark": ["ivo"], "notes": [["mid", "tickets.cityline.test", "sand"]]},
             {"say": "So it asks a name server, and it gets the IP address.", "mark": ["names"], "move": [[CR, "req", 0], [RN, "req", 700], [RN, "back", 1500, "back"], [CR, "back", 2200, "back"]], "notes": [["names", "10.10.2.20", "mint"]]},
             {"say": "The port leads to one program on this computer: the web server.", "mark": ["server"], "notes": [["right", "port 80", "mint"]]},
         ]},
        {"part": 2, "title": "From cable to cable", "show": ["ivo", "names", "router", "tom", "server"],
         "beats": [
             {"say": "The message goes out in packets, and the first cable ends at the router.", "mark": ["router"], "move": [[CR, "req", 0], [CR, "req", 300]], "notes": [["mid", "card of the router", "sand"]]},
             {"say": "The router gives each packet to the next card.", "mark": ["server"], "move": [[RS, "req", 0], [RS, "req", 300]], "notes": [["right", "card of the server", "sand"]]},
             {"say": "The IP address names the end of the way, so it stays the same.", "mark": ["ivo", "server"], "notes": [["mid", "to 10.10.2.20", "mint"]]},
         ]},
        {"part": 3, "title": "156 bytes on the cable", "show": ["ivo", "names", "router", "tom", "server"],
         "beats": [
             {"say": "Tom looks at the packet: ninety bytes of text, and sixty-six bytes of headers.", "mark": ["tom"], "move": [[CR, "req", 0]], "notes": [["left", "66 + 90 = 156", "sand"]]},
             {"say": "Before the router, the packet has a time to live of sixty-four.", "mark": ["router"], "notes": [["mid", "TTL 64", "plain"]]},
             {"say": "Behind it, the number is sixty-three, and the two MAC addresses are new.", "mark": ["server"], "move": [[RS, "req", 0]], "notes": [["right", "TTL 63, new MAC", "mint"]]},
         ]},
        {"part": 4, "title": "Three trips before the request", "show": ["ivo", "names", "router", "tom", "server"],
         "beats": [
             {"say": "The first trip asks for the name.", "mark": ["names"], "move": [[CR, "req", 0], [RN, "req", 600], [RN, "back", 1300, "back"], [CR, "back", 1900, "back"]], "notes": [["mid", "1: name", "sand"]]},
             {"say": "The second trip makes the connection, so that both sides can count the bytes.", "mark": ["server"], "move": [[CR, "req", 0], [RS, "req", 600], [RS, "back", 1300, "back"], [CR, "back", 1900, "back"]], "notes": [["mid", "2: connection", "sand"]]},
             {"say": "The third trip makes a key, so that no router can read the text.", "mark": ["server"], "move": [[CR, "req", 0], [RS, "req", 600], [RS, "back", 1300, "back"], [CR, "back", 1900, "back"]], "notes": [["mid", "3: key", "sand"]]},
         ]},
        {"part": 5, "title": "Count the trips", "show": ["ivo", "names", "router", "tom", "server"],
         "callout": ["insight", "Rule", "New connection: four round trips and the work."],
         "beats": [
             {"say": "Only now the request goes out, and this is trip number four.", "mark": ["ivo"], "move": [[CR, "req", 0], [RS, "req", 600], [RS, "back", 1300, "back"], [CR, "back", 1900, "back"]], "notes": [["mid", "4: request", "sand"]]},
             {"say": "Four trips of half a second are two seconds.", "mark": ["router"], "notes": [["mid", "4 x 500 ms", "danger"]]},
             {"say": "The server did its work only in the last one.", "mark": ["server"], "notes": [["right", "20 ms", "mint"]]},
         ]},
        {"part": 6, "title": "Keep the connection", "show": ["ivo", "names", "router", "tom", "server"],
         "beats": [
             {"say": "Tom gives the app one client, and its connection stays open.", "mark": ["tom"], "notes": [["left", "one client", "mint"]]},
             {"say": "The app makes the three trips while Ivo reads the page.", "mark": ["ivo"], "move": [[CR, "req", 0], [RS, "req", 500], [RS, "back", 1000, "back"], [CR, "back", 1500, "back"]], "notes": [["mid", "name, connection, key", "plain"]]},
             {"say": "Then he presses the button, and one trip later he has his ticket.", "mark": ["ivo", "server"], "move": [[CR, "req", 0], [RS, "req", 600], [RS, "back", 1300, "back"], [CR, "back", 1900, "back"]], "notes": [["mid", "521 ms", "mint"]]},
         ]},
    ],
}
