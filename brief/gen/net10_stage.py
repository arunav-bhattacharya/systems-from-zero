"""The stage of lesson net-10: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/net10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: a café. Ben, your payments app, pays 100.00 by card to the bank on the Wi-Fi of the café.
2. The people: Ben (the client) and Nina, who keeps the bank (the server). Between them stands the Wi-Fi box of the
   café (the router), and a passport office (the CA) signs passports.
3. The stake: the box prints the card number in plain text, and it can change amount=100.00 to amount=900.00.
4. The search: one payment from near: what the box can read at each step.
5. The first fix: a shared key from a key exchange (8 and 19 in the open, 2 at both ends). It locks the bytes, but
   the box can still play the bank to Ben.
6. The turn: Nina shows a passport (a certificate) that an office Ben trusts signed, and she proves her face with her
   private key (CertificateVerify), in one round trip. The limits: the box still reads the name and the sizes, and
   Nina still does not know who Ben is, until Ben shows a passport too (mTLS).
7. The return: the same café, and the box sees two hellos, a name and locked records. In your code: which error does
   your client print for a missing intermediate, and where does a refused client certificate show up?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the passport, the analogy of the lesson
and of its video. A passport office that you trust ties a name to a photo and signs it, and the border checks the face.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The Wi-Fi box (back) and the passport office (front) are
on the centre line. Ben (left) and Nina (right) are a mirror pair, each with a link to the box along u = -4 and v = 4,
and a link to the office along v = -7 and u = 7. Ben's passport and Nina's passport are a mirror pair behind them.
Ben shows his passport only in the last step.
"""

BX, XN, OB, ON = "bx", "xn", "ob", "on"   # Ben-box, box-Nina, office-Ben, office-Nina

ALL = ["box", "ben", "nina", "office", "npass", "bpass"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric café floor. The Wi-Fi box of the café stands at the back in the middle. Ben stands on the "
           "left with his own passport, and Nina keeps the bank desk on the right with her passport. A passport "
           "office with a large stamp stands at the front in the middle.",
    "legend": [["a request", "req"], ["a handshake message", "msg"], ["a changed request", "poison"],
               ["a signature of the office", "write"], ["a refusal", "kill"]],
    "view": {"wide": [-350, -196, 700, 382], "phone": [-170, -236, 340, 506]},
    "slots": {
        "top": {"wide": [0, -176], "phone": [0, -216]},
        "left": {"wide": [-226, -96], "phone": [0, 202]},
        "right": {"wide": [226, -96], "phone": [0, 233]},
    },
    "things": {
        "box": {"kind": "WifiBox", "at": [-4, 4], "phone": [-6, 6], "name": "Café Wi-Fi box"},
        "ben": {"kind": "Person", "at": [-4, -7], "phone": [-6, -2], "name": "Ben, your app",
                "opts": {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "nina": {"kind": "ServiceDesk", "at": [7, 4], "phone": [2, 6], "name": "Nina, the bank",
                 "opts": {"sign": "bank", "skin": "light", "hair": "#6b4a2e", "bun": True}},
        "office": {"kind": "StampDesk", "at": [7, -7], "phone": [6, -6], "name": "Passport office",
                   "opts": {"shirt": "blue", "skin": "medium", "hair": "#2b211c"}},
                "npass": {"kind": "Passport", "at": [11, 6], "phone": [6, -1], "name": "Nina's passport"},
        "bpass": {"kind": "Passport", "at": [-6, -11], "phone": [1, -6], "name": "Ben's passport",
                  "opts": {"cover": "red"}},
    },
    "links": {
        BX: ["ben", "box", {"heads": "both"}],
        XN: ["box", "nina", {"heads": "both"}],
        OB: ["office", "ben", {"heads": "end", "variant": "dashed", "prefer": "V"}],
        ON: ["office", "nina", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the box reads and writes; a shared key is not enough
            "part": 0,
            "title": "The café box reads the card number and can change the amount",
            "chips": ["A plain HTTP request through a router", "The card number in plain text, twice",
                      "The box can change 100.00 to 900.00"],
            "show": ALL,
            "links": {OB: "hide", ON: "hide"},
            "beats": [
                {"say": "In a coffee shop, Ben, your app, pays 100.00 by card to Nina's bank. A Wi-Fi box sits between them.",
                 "voice": "In a coffee shop, Ben, your app, pays one hundred by card to Nina's bank. A Wi-Fi box sits between them.",
                 "mark": ["ben"],
                 "notes": [["top", "one payment: 100.00 by card", "sand"]]},
                {"say": "The request goes as plain HTTP, and the box prints the card number twice.",
                 "voice": "The request goes as plain H T T P, and the box prints the card number twice.",
                 "mark": ["box"], "set": {"box": {"read": True}},
                 "move": [[BX, "req", 0], [XN, "req", 900]],
                 "notes": [["top", "card=4242424242424242, seen twice", "danger"]]},
                {"say": "A box that reads can also write: it can change `amount=100.00` to `amount=900.00`.",
                 "voice": "A box that reads can also write: it can change one hundred to nine hundred.",
                 "mark": ["box"], "set": {"box": {"read": True, "bad": True}},
                 "move": [[BX, "req", 0], [XN, "poison", 900]],
                 "notes": [["top", "amount=100.00 becomes amount=900.00", "danger"]]},
                {"say": "So Ben and Nina run a key exchange in the open. Ben sends 8, Nina sends 19, and both get 2.",
                 "voice": "So Ben and Nina run a key exchange in the open. Ben sends eight, Nina sends nineteen, and both get two.",
                 "mark": ["ben", "nina"], "set": {"box": {"read": True}},
                 "move": [[BX, "msg", 0], [XN, "msg", 700], [XN, "msg", 1600, "back"], [BX, "msg", 2300, "back"]],
                 "notes": [["left", "Ben: secret 6, sends 8", "plain"], ["right", "Nina: secret 15, sends 19", "plain"]]},
                {"say": "The box saw 8 and 19, never 2. But what if the box plays the bank?",
                 "voice": "The box saw eight and nineteen, never two. But what if the box plays the bank?",
                 "mark": ["box"], "set": {"box": {"read": True}},
                 "notes": [["top", "the box sees 8 and 19, never 2", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: a passport, and a chain back to an office that Ben trusts
            "part": 1,
            "title": "Nina shows a passport, and Ben walks it back to a root he trusts",
            "chips": ["A leaf, an intermediate and a root CA", "The lab JDK trusts 117 root CAs",
                      "No intermediate: error 20"],
            "callout": ["tip", "Rule", "Send the intermediate with the leaf, and renew by script."],
            "show": ALL,
            "beats": [
                {"say": "So Nina shows a passport: an office that Ben trusts signed her name and public key.",
                 "mark": ["npass"], "move": [[ON, "write", 0]],
                 "notes": [["right", "a passport for api.pay.test, 45 days", "sand"]]},
                {"say": "In the code, the passport is a certificate, signed by a CA. Ben's JDK trusts 117 roots.",
                 "voice": "In the code, the passport is a certificate, signed by a C A. Ben's J D K trusts one hundred seventeen roots.",
                 "mark": ["office"], "links": {OB: "dashed"},
                 "notes": [["left", "Ben's list: 117 root CAs", "plain"]]},
                {"say": "Ben walks up from her leaf, through the intermediate, to a trusted root.",
                 "mark": ["npass"], "set": {"npass": {"stamp": True}},
                 "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
                 "notes": [["top", "leaf, then intermediate, then root", "plain"]]},
                {"say": "At each step he checks the signature, `CA:TRUE` and the dates, and then the name.",
                 "voice": "At each step he checks the signature, the C A flag and the dates, and then the name.",
                 "mark": ["ben"], "set": {"npass": {"stamp": True}}},
                {"say": "Without the intermediate, the walk stops at error 20. But a copy proves nothing, so who checks the face?",
                 "voice": "Without the intermediate, the walk stops at error twenty. But a copy proves nothing, so who checks the face?",
                 "mark": ["npass"], "set": {"npass": {"bad": True}},
                 "notes": [["right", "no intermediate: error 20", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: the handshake, one round trip
            "part": 2,
            "title": "One round trip: hellos in the open, the face check locked",
            "chips": ["ClientHello with a key share", "Frame 10: four locked messages",
                      "A wrong guess costs one more round trip"],
            "show": ALL,
            "links": {OB: "hide", ON: "hide"},
            "beats": [
                {"say": "Ben's hello carries a guess: a key share for one group. Nina answers with her share.",
                 "mark": ["ben"],
                 "move": [[BX, "msg", 0], [XN, "msg", 700], [XN, "msg", 1700, "back"], [BX, "msg", 2400, "back"]],
                 "notes": [["left", "ClientHello: a key share", "plain"], ["right", "ServerHello: her share", "plain"]]},
                {"say": "Now both ends hold the keys, and the box does not.",
                 "mark": ["box"], "set": {"box": {"read": True}},
                 "notes": [["top", "after ServerHello: Application Data", "plain"]]},
                {"say": "Nina sends her passport, locked. In the code, her signature over the handshake is CertificateVerify, the face check.",
                 "voice": "Nina sends her passport, locked. In the code, her signature over the handshake is certificate verify, the face check.",
                 "mark": ["npass"], "set": {"npass": {"stamp": True}},
                 "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
                 "notes": [["right", "CertificateVerify: the face check", "sand"]]},
                {"say": "Ben checks the chain, the name and the signature, then sends Finished and his request together.",
                 "mark": ["ben"], "set": {"npass": {"stamp": True}},
                 "move": [[BX, "req", 0], [XN, "req", 700]],
                 "notes": [["left", "frame 14: GET / after Finished", "plain"]]},
                {"say": "So a new connection waits one round trip for TCP and one for TLS. But what can the box still read?",
                 "voice": "So a new connection waits one round trip for T C P and one for T L S. But what can the box still read?",
                 "mark": ["box"], "set": {"npass": {"stamp": True}}},
            ],
        },
        {   # chapter 4, part 4: what still shows, and the bigger hello
            "part": 3,
            "title": "The box still reads the name, and the hello grew to 1,614 bytes",
            "chips": ["SNI in the open; ECH can hide it", "JDK hello 1,614 bytes, curl 517",
                      "Early data has no replay protection"],
            "show": ALL,
            "set": {"npass": {"stamp": True}},
            "links": {OB: "hide", ON: "hide"},
            "beats": [
                {"say": "The hello goes in the open, and its SNI names `api.pay.test`.",
                 "voice": "The hello goes in the open, and its S N I names the bank server.",
                 "mark": ["box"], "set": {"box": {"read": True}}, "move": [[BX, "msg", 0]],
                 "notes": [["top", "SNI=api.pay.test, with no keys", "danger"]]},
                {"say": "ECH can hide the name, but the lab hellos did not use it.",
                 "voice": "Encrypted client hello can hide the name; the lab did not use it.",
                 "mark": ["box"], "set": {"box": {"read": True}},
                 "notes": [["top", "no encrypted_client_hello extension", "plain"]]},
                {"say": "Someone can record a handshake today and break it later. So the JDK adds a hybrid share of 1,216 bytes.",
                 "voice": "Someone can record a handshake today and break it later. So the J D K adds a hybrid share of about one thousand two hundred bytes.",
                 "mark": ["ben"],
                 "notes": [["left", "X25519MLKEM768: a 1,216-byte share", "plain"]]},
                {"say": "Its hello grew to 1,614 bytes. The curl hello, with one 32-byte share, was 517.",
                 "voice": "Its hello grew to about one thousand six hundred bytes. The curl hello, with a share of thirty-two bytes, was five hundred seventeen.",
                 "mark": ["ben"], "move": [[BX, "heavy", 0], [XN, "heavy", 800]],
                 "notes": [["left", "1,614 B: more than one 1,460 B segment", "plain"]]},
                {"say": "And Nina still knows nothing about Ben. So which company calls her bank?",
                 "mark": ["nina"]},
            ],
        },
        {   # chapter 5, part 5: mutual TLS; back to the café
            "part": 4,
            "title": "Ben shows a passport too, and a refusal shows at his first read",
            "chips": ["CertificateRequest, then the client certificate", "`CN=checkout,O=Pay Test` can approve",
                      "The refusal looks like a network fault"],
            "callout": ["insight", "Rule", "A refused client certificate shows up at the first read."],
            "show": ALL,
            "set": {"npass": {"stamp": True}},
            "links": {OB: "hide", ON: "hide"},
            "beats": [
                {"say": "Nina wants to know who calls, so she asks for Ben's passport.",
                 "mark": ["nina"], "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
                 "notes": [["right", "CertificateRequest", "plain"]]},
                {"say": "Ben sends his passport and signs with his private key. In the code, this is mutual TLS.",
                 "voice": "Ben sends his passport and signs with his private key. In the code, this is mutual T L S.",
                 "mark": ["bpass"], "set": {"bpass": {"stamp": True}},
                 "move": [[BX, "msg", 0], [XN, "msg", 700]],
                 "notes": [["left", "CN=checkout,O=Pay Test", "sand"]]},
                {"say": "Ben sends Finished. Only then does Nina check his passport.",
                 "mark": ["nina"], "set": {"bpass": {"stamp": True}}},
                {"say": "With no certificate, the JDK saw a reset at its first read. It looks like a network fault, and it is not.",
                 "voice": "With no certificate, the J D K saw a reset at its first read. It looks like a network fault, and it is not.",
                 "mark": ["ben"], "set": {"bpass": {"bad": True}},
                 "move": [[XN, "kill", 0, "back"], [BX, "kill", 700, "back"]],
                 "notes": [["left", "HTTP/1.1 header parser received no bytes", "danger"]]},
                {"say": "Back in the coffee shop, the box sees two hellos, a name and locked records. Which error does your client print?",
                 "mark": ["box"], "set": {"box": {"read": True}},
                 "notes": [["top", "read the error, then find the missing link", "mint"]]},
            ],
        },
    ],
}
