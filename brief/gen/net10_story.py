#!/usr/bin/env python3
"""The story video of net-10, "TLS: a locked line, and a passport for the bank": writes content/story/net-10.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/net10_stage.py): the same coffee shop, the
same people and the same objects, and it plays alone.

The plan:
- The place: a coffee shop. Ben, your payments app, pays 100.00 by card to the bank over the Wi-Fi of the shop.
- The people: Ben (the client) and Nina, who keeps the bank (the server). The Wi-Fi box of the shop (a router) stands between them, and a passport office (a CA) signs passports.
- The stake: the box prints the card number in plain text twice, and it can change amount=100.00 to amount=900.00.
- Steps 1 to 4 (part 1): the payment and the box; the box reads and writes; three needs (confidentiality, integrity, authentication) and AES-GCM; a key exchange with 5, 23, 8, 19 and 2; the box that plays the bank.
- Steps 5 to 7 (part 2): Nina's passport (a certificate, X.509, 45 days); the walk from the leaf to a root of the 117 that Ben trusts, with the four checks of ChainCheck; error 20 with no intermediate.
- Steps 8 to 10 (part 3): the ClientHello with a key share; a sequence diagram of the one round trip; the capture without keys and with the key log (frames 10 and 14); a wrong guess costs one more round trip.
- Steps 11 to 13 (part 4): the box still reads SNI=api.pay.test, and ECH was not in use; the hybrid key share makes the JDK hello 1,614 bytes against 517; a session ticket and early data with no replay protection.
- Steps 14 to 16 (part 5): Ben shows a passport too (mutual TLS); the refusal shows up at his first read as a reset; the three errors and the missing link.
- Step 17: how to do it on your own computer. Step 18: the return.
- The first fix that fails: a key exchange alone. It locks the bytes, but the box makes two exchanges and plays the bank to Ben.
- The turn: Nina shows a passport that an office Ben trusts signed, and she proves her face with her private key (CertificateVerify), in one round trip.
- The real thing: the capture of the box, openssl x509 and verify, ChainCheck.kt, TlsHello.kt, the tshark frames with and without keys, the key share sizes, ApiServer.java and the three error lines of curl and the JDK, in code panels.
- The cost or the limit: one more round trip for a new connection; the box still sees the name and the sizes; the hybrid hello does not fit in one segment; early data can repeat; a refused client certificate looks like a network fault.
- The return: the same coffee shop, and the box sees two hellos, a name and locked records. In your code, look for a TrustManager that accepts each certificate or a curl -k, and read which error your client prints.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from net10_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/net/src"
LESSON = json.loads((ROOT / "content/lessons/net-10.json").read_text())
NOTE = (ROOT / "brief/retrofit/net-10.md").read_text()


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "chain": (LAB / "solution/kotlin/sfz/net/l10/ChainCheck.kt").read_text(),
    "hello": (LAB / "solution/kotlin/sfz/net/l10/TlsHello.kt").read_text(),
    "api": (LAB / "demo/java/sfz/net/l10/demo/ApiServer.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    # the key share table of tshark, with one space in place of each tab, so that a line fits the panel
    "box4s": _try_text(3).replace("\t", " "),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", "") + "\n" + NOTE.replace("`", ""),
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


BX, XN, OB, ON = "bx", "xn", "ob", "on"
BASE = ["box", "ben", "nina", "office", "npass", "bpass"]
NOOFF = {OB: "hide", ON: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the shared key of the key exchange, one copy at each end (a mirror pair)
things["bkey"] = {"kind": "Key", "at": [-10, -1], "phone": None, "name": "key 2", "tag": "over"}
things["nkey"] = {"kind": "Key", "at": [1, 10], "phone": None, "name": "key 2", "tag": "over"}

SEQ_TLS = seq(["Ben", "Nina"], [
    {"from": "Ben", "to": "Nina", "label": "ClientHello + key share"},
    {"from": "Nina", "to": "Ben", "label": "ServerHello + key share", "kind": "reply"},
    {"from": "Nina", "to": "Ben", "label": "EncryptedExtensions", "kind": "reply"},
    {"from": "Nina", "to": "Ben", "label": "Certificate", "kind": "reply"},
    {"from": "Nina", "to": "Ben", "label": "CertificateVerify", "kind": "reply"},
    {"from": "Nina", "to": "Ben", "label": "Finished", "kind": "reply"},
    {"from": "Ben", "to": "Nina", "label": "Finished + GET /"},
    {"from": "Nina", "to": "Ben", "label": "HTTP/1.1 200 OK", "kind": "reply"},
], label="The TLS 1.3 handshake: two hellos in the open, then the locked flight of the server, then the request")

STORY = {
    "slug": "net-10", "lesson": "net-10", "section": 0,
    "title": "A locked line and a passport: how TLS protects one payment",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: the box reads and writes; a key exchange is not enough
        {"part": 0, "title": "Ben pays the bank through a coffee shop box",
         "chips": ["One payment: 100.00 by card", "A Wi-Fi box between Ben and Nina", "Plain HTTP on the path"],
         "show": BASE, "links": NOOFF,
         "beats": [
             {"say": "You sit in a coffee shop. Ben, your payments app, pays 100.00 by card to the bank.",
              "voice": "You sit in a coffee shop. Ben, your payments app, pays one hundred by card to the bank.",
              "mark": ["ben"], "notes": [["top", "one payment: 100.00", "sand"]]},
             {"say": "Nina keeps the bank. In the code, Ben is the client, and Nina is the server.",
              "mark": ["nina"], "notes": [["left", "Ben: the client", "sand"], ["right", "Nina: the server", "sand"]]},
             {"say": "The Wi-Fi box of the shop stands between them. In the code, the box is a router on the path.",
              "mark": ["box"], "notes": [["top", "the box: a router", "sand"]]},
             {"say": "Each byte of the payment goes through the box. Make a guess: what can the box see?",
              "mark": ["box"], "move": [[BX, "req", 0], [XN, "req", 900]]},
         ]},
        {"part": 0, "title": "The box prints the card number twice",
         "chips": ["tcpdump on the router", "192 bytes of plain HTTP", "100.00 can become 900.00"],
         "show": BASE, "links": NOOFF, "set": {"box": {"read": True}},
         "code": {"title": "Output of tcpdump on router", "lines": cut("box1",
             "...eth0  In  IP 10.10.1.10.53904 >...",
             "POST /authorize HTTP/1.1",
             "card=4242424242424242&amount=100.00",
             "...eth2  Out IP 10.10.1.10.53904 >...",
             "POST /authorize HTTP/1.1",
             "card=4242424242424242&amount=100.00")},
         "beats": [
             {"say": "In the lab, the router ran tcpdump. It saw the request two times: once in from Ben, once out to the bank.",
              "voice": "In the lab, the router ran T C P dump. It saw the request two times: once in from Ben, once out to the bank.",
              "mark": ["box"], "line": [0, 3], "move": [[BX, "req", 0], [XN, "req", 900]],
              "notes": [["top", "seen twice: in and out", "danger"]]},
             {"say": "Each copy held the card number and the amount, in plain text.",
              "mark": ["box"], "line": [2, 5], "notes": [["top", "the card number, plain text", "danger"]]},
             {"say": "A box that reads can also write. It can change the amount from 100.00 to 900.00.",
              "voice": "A box that reads can also write. It can change the amount from one hundred to nine hundred.",
              "mark": ["box"], "set": {"box": {"read": True, "bad": True}}, "line": [2],
              "move": [[BX, "req", 0], [XN, "poison", 900]], "notes": [["top", "100.00 becomes 900.00", "danger"]]},
             {"say": "The TCP checksum finds only damage by accident. The box computes a new checksum, and Nina sees nothing wrong.",
              "voice": "The T C P checksum finds only damage by accident. The box computes a new checksum, and Nina sees nothing wrong.",
              "mark": ["nina"], "set": {"box": {"read": True, "bad": True}}},
         ]},
        {"part": 0, "title": "A safe line needs three things from TLS",
         "chips": ["Confidentiality, integrity, authentication", "AES-GCM: one key, and a tag", "How do both ends get the key?"],
         "show": BASE, "links": NOOFF, "set": {"box": {"read": True}},
         "beats": [
             {"say": "So a safe line needs three things. First, nobody on the path can read the bytes.",
              "mark": ["box"], "notes": [["top", "1. confidentiality", "plain"]]},
             {"say": "Second, nobody can change a byte and stay unseen. Third, Ben knows that the bank answered.",
              "mark": ["nina"], "notes": [["left", "2. integrity", "plain"], ["right", "3. authentication", "plain"]]},
             {"say": "TLS, Transport Layer Security, gives the three. It locks the data with a symmetric cipher, such as AES-GCM.",
              "voice": "T L S, Transport Layer Security, gives the three. It locks the data with a symmetric cipher, such as A E S G C M.",
              "mark": ["ben", "nina"], "notes": [["top", "TLS: a locked line", "sand"]]},
             {"say": "One key locks and unlocks. A tag on each record breaks when one bit changes.",
              "mark": ["ben"], "notes": [["top", "a changed bit: bad tag", "plain"]]},
             {"say": "But the box reads each byte. How do Ben and Nina get the same key?",
              "mark": ["box"]},
         ]},
        {"part": 0, "title": "A key exchange gives both ends 2",
         "chips": ["Public numbers 5 and 23", "The box sees 8 and 19", "The box can play the bank"],
         "show": BASE + ["bkey", "nkey"], "links": NOOFF, "set": {"box": {"read": True}},
         "code": {"title": "The key exchange, small numbers", "lines": cut("text",
             "5^6 mod 23 = 8",
             "5^15 mod 23 = 19",
             "19^6 mod 23 = 2",
             "8^15 mod 23 = 2")},
         "beats": [
             {"say": "They use a key exchange. Both sides know two public numbers, 5 and 23.",
              "voice": "They use a key exchange. Both sides know two public numbers, five and twenty-three.",
              "mark": ["ben", "nina"], "notes": [["top", "public: 5 and 23", "plain"]]},
             {"say": "Ben picks a secret, 6, and sends 8. Nina picks a secret, 15, and sends 19.",
              "voice": "Ben picks a secret, six, and sends eight. Nina picks a secret, fifteen, and sends nineteen.",
              "mark": ["ben", "nina"], "line": [0, 1],
              "move": [[BX, "msg", 0], [XN, "msg", 700], [XN, "msg", 1600, "back"], [BX, "msg", 2300, "back"]],
              "notes": [["left", "Ben sends 8", "plain"], ["right", "Nina sends 19", "plain"]]},
             {"say": "Each side mixes the other number with its own secret. Both get 2.",
              "voice": "Each side mixes the other number with its own secret. Both get two.",
              "mark": ["bkey", "nkey"], "line": [2, 3], "notes": [["top", "both ends hold 2", "mint"]]},
             {"say": "The box saw 5, 23, 8 and 19, and never 2. Real TLS uses X25519, the same idea with 32-byte values.",
              "voice": "The box saw five, twenty-three, eight and nineteen, and never two. Real T L S uses X twenty-five five nineteen, the same idea with thirty-two byte values.",
              "mark": ["box"], "notes": [["top", "the box never sees 2", "plain"]]},
             {"say": "But this first fix fails. The box makes one exchange with Ben and one with Nina, and plays the bank to Ben.",
              "mark": ["box"], "set": {"box": {"read": True, "bad": True}},
              "notes": [["top", "first fix fails: two exchanges", "danger"]]},
             {"say": "Ben needs proof of who sent the other half.",
              "mark": ["ben"]},
         ]},
        # ================= part 2: a passport, and a chain back to a root
        {"part": 1, "title": "Nina shows a passport from an office",
         "chips": ["A key pair: private and public", "X.509: a name, a key, two dates", "45 days for api.pay.test"],
         "show": BASE, "links": {OB: "hide"},
         "code": {"title": "openssl x509, in the lab box", "lines": cut("box2",
             "subject=CN = api.pay.test",
             "issuer=O = Pay Test, CN = Pay Test...",
             "notBefore=Dec 20 03:16:19 2026 GMT",
             "notAfter=Feb  3 03:16:19 2027 GMT",
             "X509v3 Subject Alternative Name:",
             "    DNS:api.pay.test")},
         "beats": [
             {"say": "First, a key pair. Nina keeps a private key, and anyone can have her public key.",
              "mark": ["nina"], "notes": [["right", "private key: only Nina", "sand"]]},
             {"say": "Only the private key makes a signature, and anyone can check it with the public key.",
              "mark": ["nina"]},
             {"say": "Now Nina shows a passport. An office that Ben trusts signed her name and her public key.",
              "mark": ["npass"], "move": [[ON, "write", 0]], "notes": [["right", "a signed passport", "sand"]]},
             {"say": "In the code, the passport is a certificate in the X.509 format, and the office is a certificate authority, a CA.",
              "voice": "In the code, the passport is a certificate in the X five oh nine format, and the office is a certificate authority, a C A.",
              "mark": ["office"], "line": [0, 1], "notes": [["top", "office: a CA", "sand"]]},
             {"say": "The name sits in the Subject Alternative Name. The lab certificate was valid for 45 days.",
              "voice": "The name sits in the Subject Alternative Name. The lab certificate was valid for forty-five days.",
              "mark": ["npass"], "line": [2, 3, 4, 5], "notes": [["right", "valid for 45 days", "plain"]]},
         ]},
        {"part": 1, "title": "Ben walks the chain to a trusted root",
         "chips": ["Leaf, intermediate, root", "117 roots in the JDK 25 store", "Four checks at each step"],
         "show": BASE, "set": {"npass": {"stamp": True}},
         "code": {"title": "ChainCheck.kt", "lines": cut("chain",
             "if (cert in roots) {",
             "cert.verify(issuer.publicKey)",
             "if (issuer.basicConstraints < 0)",
             "  return Verdict.NotACa(subject(issuer))",
             "if (!validAt(cert, now))",
             "  return Verdict.Expired(subject(cert))",
             "if (names.none { hostMatches(it, host) })")},
         "beats": [
             {"say": "Ben keeps a list of root offices that he trusts with no proof. The JDK of the lab listed 117.",
              "voice": "Ben keeps a list of root offices that he trusts with no proof. The J D K of the lab listed one hundred seventeen.",
              "mark": ["office"], "links": {OB: "dashed"}, "line": [0], "notes": [["left", "trust store: 117 roots", "plain"]]},
             {"say": "A root signs an intermediate, and the intermediate signs the leaf of Nina. Nina sends her leaf and the intermediate.",
              "mark": ["npass"], "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
              "notes": [["top", "leaf, intermediate, root", "plain"]]},
             {"say": "At each step, Ben checks the signature with the public key of the issuer.",
              "mark": ["ben"], "line": [1]},
             {"say": "Then he checks that the issuer is a CA, and that now is between the two dates.",
              "voice": "Then he checks that the issuer is a C A, and that now is between the two dates.",
              "mark": ["ben"], "line": [2, 3, 4, 5]},
             {"say": "Last, for the leaf, he checks that the host name is in the certificate.",
              "mark": ["npass"], "line": [6], "notes": [["right", "the name: api.pay.test", "plain"]]},
         ]},
        {"part": 1, "title": "Without the intermediate, the walk stops at error 20",
         "chips": ["openssl verify, two times", "No issuer: error 20", "A copy proves nothing"],
         "show": BASE, "set": {"npass": {"stamp": True}}, "links": {OB: "dashed"},
         "code": {"title": "openssl verify, in the lab box", "lines": cut("box2",
             "openssl verify -CAfile root.pem",
             "  -untrusted inter.pem api.pem",
             "api.pem: OK",
             "openssl verify -CAfile root.pem api.pem",
             "error 20 at 0 depth lookup: unable to get...",
             "error api.pem: verification failed")},
         "beats": [
             {"say": "With the intermediate, the walk reaches the root, and openssl says OK.",
              "voice": "With the intermediate, the walk reaches the root, and open S S L says O K.",
              "mark": ["npass"], "line": [0, 1, 2]},
             {"say": "Make a guess: what happens when Nina sends no intermediate?",
              "mark": ["npass"], "line": [3]},
             {"say": "The walk stops at error 20, unable to get local issuer certificate. This is the usual failure.",
              "voice": "The walk stops at error twenty, unable to get local issuer certificate. This is the usual failure.",
              "mark": ["npass"], "set": {"npass": {"bad": True}}, "line": [4, 5],
              "notes": [["right", "no intermediate: error 20", "danger"]]},
             {"say": "Also, a certificate is public, so a copy of it proves nothing.",
              "mark": ["box"], "notes": [["top", "a copy proves nothing", "danger"]]},
             {"say": "The proof comes in the handshake, from the private key. And a short certificate needs a renewal by script.",
              "mark": ["nina"], "notes": [["right", "renew by script", "plain"]]},
         ]},
        # ================= part 3: the handshake in one round trip
        {"part": 2, "title": "Ben's hello guesses the key exchange",
         "chips": ["ClientHello, in the open", "SNI, ALPN and a key share", "ServerHello: one group"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}},
         "code": {"title": "TlsHello.kt", "lines": cut("hello",
             "data class ClientHello(",
             "    val cipherSuites: List<Int>,",
             "    val serverName: String?,",
             "    val alpn: List<String>,",
             "    val keyShares: List<KeyShare>,",
             ")",
             "data class KeyShare(val group: Int,",
             "  val length: Int)")},
         "beats": [
             {"say": "Now the real handshake of TLS 1.3. Ben sends a ClientHello in the open.",
              "voice": "Now the real handshake of T L S one point three. Ben sends a client hello in the open.",
              "mark": ["ben"], "move": [[BX, "msg", 0], [XN, "msg", 700]], "line": [0],
              "notes": [["left", "ClientHello: in the open", "plain"]]},
             {"say": "It lists the cipher suites, the server name and the application protocols.",
              "mark": ["ben"], "line": [1, 2, 3]},
             {"say": "It also carries a guess: a key share for each group that Ben expects. A group is one kind of key exchange.",
              "mark": ["ben"], "line": [4, 6, 7], "notes": [["left", "a key share: a guess", "sand"]]},
             {"say": "Nina picks one group and sends her own share in the ServerHello. Now both ends can compute the keys.",
              "voice": "Nina picks one group and sends her own share in the server hello. Now both ends can compute the keys.",
              "mark": ["nina"], "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
              "notes": [["right", "ServerHello: her share", "plain"]]},
             {"say": "The box cannot compute them. So what comes next?",
              "mark": ["box"], "set": {"box": {"read": True}}},
         ]},
        {"part": 2, "title": "One round trip, and the face check is locked",
         "chips": ["Two hellos in the open", "Certificate and CertificateVerify, locked", "The request after Finished"],
         "flat": {"svg": SEQ_TLS},
         "beats": [
             {"say": "Here is the order. Ben sends his hello with a key share.",
              "n": 1, "hi": ["m0"]},
             {"say": "Nina answers with her hello and her share. From here, each message is locked.",
              "n": 2, "hi": ["m1"]},
             {"say": "She sends her extensions and her certificate chain.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then CertificateVerify: a signature over each handshake byte so far, made with her private key.",
              "voice": "Then certificate verify: a signature over each handshake byte so far, made with her private key.",
              "n": 5, "hi": ["m4"]},
             {"say": "That is the face check of the passport. Only the owner of the private key can make it.",
              "n": 5, "hi": ["m4", "p:Nina"]},
             {"say": "Finished is a code over all the bytes, so a changed message fails.",
              "n": 6, "hi": ["m5"]},
             {"say": "Ben checks the chain, the name and the signature. He sends his Finished and his request in one flight.",
              "n": 7, "hi": ["m6"]},
             {"say": "Then the answer comes back. A new connection waits one round trip for TCP and one for TLS.",
              "voice": "Then the answer comes back. A new connection waits one round trip for T C P and one for T L S.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 2, "title": "Without keys, the box sees only Application Data",
         "chips": ["tshark, without and with keys", "Frame 10: the locked flight", "A wrong guess: one more trip"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}, "box": {"read": True}},
         "code": {"title": "Output of tshark, test Mac", "lines": cut("box3 text",
             "...583 Client Hello (SNI=api.pay.test)",
             "...193 Server Hello",
             "...1224 Application Data",
             "...168 Application Data",
             "With the key log of curl...",
             "...1224 Encrypted Extensions, Certificate...",
             "...168 GET / HTTP/1.1")},
         "beats": [
             {"say": "In the lab, curl called a small Java server, and tshark captured the bytes.",
              "voice": "In the lab, curl called a small Java server, and T shark captured the bytes.",
              "mark": ["box"], "line": [0, 1], "move": [[BX, "msg", 0], [XN, "msg", 700]]},
             {"say": "Without keys, each frame after the ServerHello was only Application Data. The box sees sizes, not content.",
              "voice": "Without keys, each frame after the server hello was only application data. The box sees sizes, not content.",
              "mark": ["box"], "line": [2, 3], "notes": [["top", "sizes, not content", "plain"]]},
             {"say": "With the key log of curl, frame 10 held the four locked messages of Nina.",
              "voice": "With the key log of curl, frame ten held the four locked messages of Nina.",
              "mark": ["npass"], "line": [5], "notes": [["right", "frame 10: the locked flight", "plain"]]},
             {"say": "Frame 14 held the request, right after the Finished of Ben.",
              "voice": "Frame fourteen held the request, right after the Finished of Ben.",
              "mark": ["ben"], "line": [6], "move": [[BX, "req", 0], [XN, "req", 700]]},
             {"say": "If the guess of Ben is wrong, Nina asks for another group. That costs one more round trip.",
              "mark": ["nina"], "notes": [["right", "wrong guess: one more trip", "danger"]]},
             {"say": "A connection pool pays the handshake one time and keeps the connection.",
              "mark": ["ben"]},
         ]},
        # ================= part 4: what still shows, the hybrid share, early data
        {"part": 3, "title": "The box still reads the name of the bank",
         "chips": ["SNI in the open", "The DNS lookup in the open too", "ECH can hide the name"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}, "box": {"read": True}},
         "code": {"title": "Output of tshark, no keys", "lines": cut("box3",
             "...583 Client Hello (SNI=api.pay.test)")},
         "beats": [
             {"say": "The lock has limits. The ClientHello goes in the open, and its SNI names the server.",
              "voice": "The lock has limits. The client hello goes in the open, and its S N I names the server.",
              "mark": ["box"], "line": [0], "move": [[BX, "msg", 0]], "notes": [["top", "SNI=api.pay.test", "danger"]]},
             {"say": "SNI means server name indication. tshark printed the name with no keys at all.",
              "voice": "S N I means server name indication. T shark printed the name with no keys at all.",
              "mark": ["box"], "line": [0]},
             {"say": "The DNS lookup of the same name also goes in the open. So the box knows that you visit your bank.",
              "voice": "The D N S lookup of the same name also goes in the open. So the box knows that you visit your bank.",
              "mark": ["box"], "notes": [["top", "the name and the sizes", "plain"]]},
             {"say": "It also sees the addresses, and the size and time of each record.",
              "mark": ["box"]},
             {"say": "Encrypted Client Hello can hide the name. Neither hello of the lab used it.",
              "mark": ["ben"], "notes": [["left", "ECH: not in use", "plain"]]},
         ]},
        {"part": 3, "title": "A hybrid key share makes a bigger hello",
         "chips": ["X25519MLKEM768, group 4588", "JDK hello 1,614 bytes, curl 517", "MSS 1,460: one segment is too small"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}},
         "code": {"title": "tshark: hellos and key shares", "lines": cut("box4s",
             "583 1 api.pay.test 29 32",
             "193 2  29 32",
             "1680 1 api.pay.test 4588,29 1216,32",
             "1281 2  4588 1120")},
         "beats": [
             {"say": "Someone can record a handshake today and keep it. If a quantum computer breaks X25519 later, the record opens.",
              "voice": "Someone can record a handshake today and keep it. If a quantum computer breaks X twenty-five five nineteen later, the record opens.",
              "mark": ["box"], "notes": [["top", "record now, break later", "danger"]]},
             {"say": "So a client can offer a hybrid group, X25519MLKEM768. It runs two exchanges and mixes the results into one key.",
              "voice": "So a client can offer a hybrid group, X twenty-five five nineteen M L KEM seven sixty-eight. It runs two exchanges and mixes the results into one key.",
              "mark": ["ben"], "notes": [["left", "hybrid: group 4588", "sand"]]},
             {"say": "curl sent one share of 32 bytes, and its hello was 517 bytes inside a frame of 583.",
              "voice": "Curl sent one share of thirty-two bytes, and its hello was five hundred seventeen bytes inside a frame of five hundred eighty-three.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "The JDK sent a hybrid share of 1,216 bytes. Its frame of 1,680 bytes held a hello of 1,614.",
              "voice": "The J D K sent a hybrid share of one thousand two hundred sixteen bytes. Its frame of one thousand six hundred eighty bytes held a hello of one thousand six hundred fourteen.",
              "mark": ["ben"], "line": [2], "move": [[BX, "heavy", 0], [XN, "heavy", 800]],
              "notes": [["left", "JDK hello: 1,614 bytes", "plain"]]},
             {"say": "Nina picked the hybrid group and answered with 1,120 bytes. That is the price of the second lock.",
              "voice": "Nina picked the hybrid group and answered with one thousand one hundred twenty bytes. That is the price of the second lock.",
              "mark": ["nina"], "line": [3]},
             {"say": "The lab network offered segments of 1,460 bytes. So the big hello does not fit in one full segment.",
              "voice": "The lab network offered segments of one thousand four hundred sixty bytes. So the big hello does not fit in one full segment.",
              "mark": ["box"], "notes": [["top", "more than one segment", "plain"]]},
         ]},
        {"part": 3, "title": "Early data saves a trip, and it can repeat",
         "chips": ["A NewSessionTicket in frame 16", "0-RTT: data in the first flight", "No replay protection"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}},
         "code": {"title": "Output of tshark, with keys", "lines": cut("box3",
             "...307 New Session Ticket")},
         "beats": [
             {"say": "After the request, Nina also sent a session ticket, in frame 16.",
              "voice": "After the request, Nina also sent a session ticket, in frame sixteen.",
              "mark": ["nina"], "line": [0], "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]]},
             {"say": "Next time, Ben can show the ticket, skip the certificate, and send data in his first flight.",
              "mark": ["ben"], "notes": [["left", "early data: 0-RTT", "sand"]]},
             {"say": "That is early data. But early data has no protection against a replay between connections.",
              "mark": ["box"], "set": {"box": {"read": True, "bad": True}}, "move": [[BX, "msg", 0], [XN, "poison", 700]],
              "notes": [["top", "the box sends it again", "danger"]]},
             {"say": "So send only a request that is safe to repeat. A status read is safe, and a payment approval is not.",
              "mark": ["ben"], "notes": [["left", "a status read: yes", "mint"], ["right", "an approval: no", "danger"]]},
             {"say": "And one gap is still open: Nina knows nothing about Ben. Which company calls her bank?",
              "mark": ["nina"]},
         ]},
        # ================= part 5: mutual TLS and the errors
        {"part": 4, "title": "Ben shows a passport too: mutual TLS",
         "chips": ["CertificateRequest from Nina", "Ben signs with his private key", "CN=checkout can approve"],
         "show": BASE, "links": {ON: "hide"}, "set": {"npass": {"stamp": True}},
         "code": {"title": "ApiServer.java", "lines": cut("api box5",
             "SSLParameters p =",
             "  tls.getDefaultSSLParameters();",
             "p.setNeedClientAuth(mtls);",
             "params.setSSLParameters(p);",
             "== mTLS, with one",
             "...client CN=checkout,O=Pay Test")},
         "beats": [
             {"say": "An API key proves only that the caller knows a string, and a string can leak.",
              "voice": "An A P I key proves only that the caller knows a string, and a string can leak.",
              "mark": ["ben"]},
             {"say": "So Nina asks for a passport. Her locked first flight adds a CertificateRequest.",
              "voice": "So Nina asks for a passport. Her locked first flight adds a certificate request.",
              "mark": ["nina"], "line": [0, 1, 2, 3], "move": [[XN, "msg", 0, "back"], [BX, "msg", 700, "back"]],
              "notes": [["right", "CertificateRequest", "plain"]]},
             {"say": "Ben sends his own certificate and signs with his private key, before his Finished. In the code, this is mutual TLS.",
              "voice": "Ben sends his own certificate and signs with his private key, before his Finished. In the code, this is mutual T L S.",
              "mark": ["bpass"], "set": {"bpass": {"stamp": True}}, "move": [[BX, "msg", 0], [XN, "msg", 700]],
              "notes": [["left", "Ben's passport", "sand"]]},
             {"say": "Nina walks his chain, as Ben walked hers. Then she maps the name to a caller.",
              "mark": ["nina"], "set": {"bpass": {"stamp": True}}, "line": [4, 5]},
             {"say": "The name checkout, of the company Pay Test, can approve payments.",
              "mark": ["bpass"], "set": {"bpass": {"stamp": True}}, "line": [5],
              "notes": [["left", "CN=checkout,O=Pay Test", "mint"]]},
         ]},
        {"part": 4, "title": "A refused passport shows up at the first read",
         "chips": ["Ben's side ends at Finished", "Nina checks after that", "A reset, not a network fault"],
         "show": BASE, "links": {ON: "hide"}, "set": {"npass": {"stamp": True}},
         "code": {"title": "Output, mTLS with no certificate", "lines": cut("box5",
             "== mTLS, no certificate",
             "curl: (56) OpenSSL SSL_read: ...",
             "...tlsv13 alert certificate required...",
             "failed: java.io.IOException:",
             "...HTTP/1.1 header parser received no bytes",
             "  root cause: ...",
             "...SocketException: Connection reset")},
         "beats": [
             {"say": "The order holds a surprise. Ben sends his certificate and his Finished in one flight, and his side is done.",
              "mark": ["ben"], "move": [[BX, "msg", 0], [XN, "msg", 700]]},
             {"say": "Nina checks the certificate only after that. Make a guess: where does Ben hear a refusal?",
              "mark": ["nina"]},
             {"say": "He hears it at his next read, on the first request. curl reported the error from its read call.",
              "voice": "He hears it at his next read, on the first request. Curl reported the error from its read call.",
              "mark": ["ben"], "set": {"bpass": {"bad": True}}, "line": [0, 1, 2],
              "move": [[XN, "kill", 0, "back"], [BX, "kill", 700, "back"]]},
             {"say": "The JDK said that the header parser received no bytes, with the root cause Connection reset.",
              "voice": "The J D K said that the header parser received no bytes, with the root cause connection reset.",
              "mark": ["ben"], "set": {"bpass": {"bad": True}}, "line": [3, 4, 5, 6],
              "notes": [["left", "Connection reset", "danger"]]},
             {"say": "That looks like a network fault, and it is not one.",
              "mark": ["bpass"], "set": {"bpass": {"bad": True}}, "notes": [["left", "not a network fault", "danger"]]},
         ]},
        {"part": 4, "title": "Each error points to a gap in the chain",
         "chips": ["Wrong name, no intermediate", "PKIX: no chain to a trusted root", "Never trust everything"],
         "show": BASE, "links": NOOFF, "set": {"npass": {"stamp": True}},
         "code": {"title": "Output of the three servers", "lines": cut("box5",
             "== wrong name",
             "...no alternative certificate subject...",
             "...No subject alternative DNS name...",
             "== missing intermediate",
             "...unable to get local issuer certificate",
             "...PKIX path building failed: ...")},
         "beats": [
             {"say": "The lab called three servers with curl and the JDK. A wrong host name gave a clear error about the name.",
              "voice": "The lab called three servers with curl and the J D K. A wrong host name gave a clear error about the name.",
              "mark": ["npass"], "set": {"npass": {"bad": True}}, "line": [0, 1, 2]},
             {"say": "With no intermediate, the JDK said PKIX path building failed.",
              "voice": "With no intermediate, the J D K said P K I X path building failed.",
              "mark": ["npass"], "set": {"npass": {"bad": True}}, "line": [3, 4, 5],
              "notes": [["right", "PKIX path building failed", "danger"]]},
             {"say": "Read PKIX as: no chain to anything that I trust. Then find the gap in the chain.",
              "voice": "Read P K I X as: no chain to anything that I trust. Then find the gap in the chain.",
              "mark": ["ben"], "notes": [["left", "find the gap", "mint"]]},
             {"say": "The usual mistake is to trust everything, with a TrustManager that accepts each certificate.",
              "voice": "The usual mistake is to trust everything, with a trust manager that accepts each certificate.",
              "mark": ["box"], "set": {"box": {"read": True, "bad": True}}, "notes": [["top", "trust all: the box wins", "danger"]]},
             {"say": "That removes the authentication, so the box can play the bank again. Make Nina send her intermediate.",
              "mark": ["nina"], "notes": [["right", "send the intermediate", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "16 tests fail, then pass", "Two files to write"],
         "flat": {"code": {"title": "Terminal", "lines": cut("text box2",
             "docker compose -f env/labbox.yml run --rm box",
             "bash /labs/env/net/pki.sh /tmp/pki",
             "openssl verify -CAfile root.pem api.pem",
             "./gradlew :net:test --tests 'sfz.net.l10.*'",
             "16 tests completed, 16 failed",
             "labs/net/src/main/kotlin/sfz/net/l10/TlsHello.kt",
             "labs/net/src/main/kotlin/sfz/net/l10/ChainCheck.kt",
             "./gradlew :net:test --tests 'sfz.net.l10.*'",
             "All 16 tests in TlsHelloTest and ChainCheckTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, open the lab box with Docker.",
              "line": [0]},
             {"say": "Make the certificates with the script of the lab, and run openssl verify with no intermediate.",
              "voice": "Make the certificates with the script of the lab, and run open S S L verify with no intermediate.",
              "line": [1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 16 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all sixteen tests failed at first.",
              "line": [3, 4]},
             {"say": "In TlsHello, parse the two hellos. In ChainCheck, write the walk: issuer, signature, CA flag, dates, then the name.",
              "voice": "In T L S hello, parse the two hellos. In chain check, write the walk: issuer, signature, C A flag, dates, then the name.",
              "line": [5, 6]},
             {"say": "Run the tests until all 16 pass.",
              "voice": "Run the tests until all sixteen pass.",
              "line": [7, 8]},
         ]},
        {"part": 4, "title": "Back in the coffee shop, the box sees little",
         "chips": ["Two hellos, a name, locked records", "Two passports, two private keys", "Read the root cause"],
         "show": BASE, "set": {"npass": {"stamp": True}, "bpass": {"stamp": True}, "box": {"read": True}},
         "code": {"title": "On your own servers", "lines": cut("text",
             "openssl s_client -showcerts",
             "PKIX path building failed",
             "Connection reset")},
         "beats": [
             {"say": "Back in the coffee shop, Ben pays 100.00 again. The box sees two hellos, a name and locked records.",
              "voice": "Back in the coffee shop, Ben pays one hundred again. The box sees two hellos, a name and locked records.",
              "mark": ["box"], "move": [[BX, "msg", 0], [XN, "msg", 700]],
              "notes": [["top", "no card number, no change", "mint"]]},
             {"say": "Nina proved her face with her private key, and Ben proved his.",
              "mark": ["npass", "bpass"]},
             {"say": "In your code, look for a TrustManager that accepts each certificate, or a curl with the option minus k.",
              "voice": "In your code, look for a trust manager that accepts each certificate, or a curl with the option minus K.",
              "mark": ["ben"], "notes": [["left", "trust all: remove it", "danger"]]},
             {"say": "When a call fails with PKIX path building failed, print what the server sends with openssl s_client.",
              "voice": "When a call fails with P K I X path building failed, print what the server sends with open S S L S client.",
              "mark": ["npass"], "line": [0, 1]},
             {"say": "And when a partner bank asks for mutual TLS, a refusal shows up as Connection reset on the first request.",
              "voice": "And when a partner bank asks for mutual T L S, a refusal shows up as connection reset on the first request.",
              "mark": ["bpass"], "line": [2], "notes": [["left", "reset: check the passport", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "anything", "building", "everything"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/net-10.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
