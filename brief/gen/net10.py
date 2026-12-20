"""Lesson net-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net10.py

The running example: the payments app sends a card authorization to the bank `api.pay.test` (a made-up name), and
the Wi-Fi box of a café sits on the path. In the lab, the box is the host router of labs/env/net.yml, and the bank is
`ApiServer.java` with the certificates of labs/env/net/pki.sh. Each number and each output comes from a run on the
test Mac (Apple M2 Max, lab box: Ubuntu 24.04, OpenSSL 3.0.13, curl 8.5.0, tshark 4.2.2, OpenJDK 25.0.5.1) or from a
source that the text names. The runs are listed in brief/retrofit/net-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, bars, compare, figure

lab = "labs/net/src"
RFC = "https://www.rfc-editor.org/rfc/"
BOX = "docker compose -f env/labbox.yml run --rm box"
D = "labs/net/src/demo/java/sfz/net/l10/demo"


def bash(title, src, file=None):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


START = """fuser -k -n tcp 8443 8444 8445 2>/dev/null; [ -f /tmp/pki/root.pem ] || bash /labs/env/net/pki.sh /tmp/pki > /dev/null
grep -q api.pay.test /etc/hosts || echo '127.0.0.1 api.pay.test' >> /etc/hosts
java /labs/net/src/demo/java/sfz/net/l10/demo/ApiServer.java /tmp/pki > /tmp/server.log &
until grep -q listening /tmp/server.log 2>/dev/null; do sleep 0.5; done"""

# ------------------------------------------------------------------ part 1
S0 = """Each router on the path can read a plain HTTP request and change it. The box below shows it: the router of the lab network prints a card number.

The lab network has three hosts. The host client plays the payments app, and the host server plays the bank. The host router plays the Wi-Fi box of a café between them. On the test Mac, in Linux on this Mac, router saw the request two times: once in from client and once out to server. Both copies had `card=4242424242424242&amount=100.00` in plain text.

A router that can read can also write. It can change `amount=100.00` to `amount=900.00`. The TCP checksum finds only damage by accident, and the router can compute a new one. It can also answer in place of the bank.

So a safe connection needs three things:

1. Confidentiality: nobody on the path can read the bytes.
2. Integrity: nobody can change a byte, and stay unseen.
3. Authentication: the client knows that the bank answered.

TLS (Transport Layer Security) gives the three. It locks your data with a symmetric cipher such as AES-GCM: one key locks and unlocks. AES-GCM also adds a tag to each record, so a changed bit breaks the tag.

But how do the two ends get the same key, if the router reads each byte? With a key exchange. Here it is with small numbers. Both sides know two public numbers, 5 and 23.

1. The client picks a secret, 6, and sends `5^6 mod 23 = 8`.
2. The server picks a secret, 15, and sends `5^15 mod 23 = 19`.
3. The client computes `19^6 mod 23 = 2`, and the server computes `8^15 mod 23 = 2`.

Both ends now hold 2. The router saw 5, 23, 8 and 19, and never 2. Real TLS uses X25519, the same idea on a curve, with 32-byte public values.

A key exchange alone does not stop a router that plays the bank to you and you to the bank. It makes two exchanges, and reads all between them. The client needs proof of who sent the other half. That proof is the certificate of the next part.

Next action: run the box, and count the copies of the card number that router prints."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the client keeps the secret 6 and sends 8. The router sees 5, 23, 8 and 19. The "
        "server keeps the secret 15 and sends 19. The client computes 19 to the power 6 mod 23, which is 2, and the "
        "server computes 8 to the power 15 mod 23, also 2.",
        [(("Client", "Client"), "sky"), (("Router (café box)", "Router"), "stone"), (("Server (bank)", "Server"), "lilac")],
        [("note", 0, ("secret 6", "secret 6"), "butter"),
         ("call", 0, 2, ("5^6 mod 23 = 8", "8")),
         ("note", 2, ("secret 15", "secret 15"), "butter"),
         ("reply", 2, 0, ("5^15 mod 23 = 19", "19")),
         ("note", 1, ("sees 5, 23, 8, 19", "sees 8, 19"), "stone"),
         ("note", 0, ("19^6 mod 23 = 2", "19^6: 2"), "acc"),
         ("note", 2, ("8^15 mod 23 = 2", "8^15: 2"), "mint")], wide=wide)


FIG0 = figure(
    "Both ends compute the key 2, and the router sees only 8 and 19",
    "A key exchange with small numbers, from the top to the bottom. 5 and 23 are public.",
    fig0(True), fig0(False),
    "Each number was computed with `pow` in Python on the test Mac. Real TLS uses X25519, with 32-byte public values.")

TRY0 = bash("in labs/", """
docker compose -f env/net.yml up -d client router server
docker compose -f env/net.yml exec server ip route replace 10.10.1.0/24 via 10.10.2.2
docker compose -f env/net.yml exec -d router sh -c 'tcpdump -i any -nn -A -l "tcp port 8080 and tcp[tcpflags] & tcp-push != 0" > /tmp/seen.txt 2>/dev/null'
sleep 1
docker compose -f env/net.yml exec client curl -s -o /dev/null -d 'card=4242424242424242&amount=100.00' http://10.10.2.20:8080/authorize
sleep 1
docker compose -f env/net.yml exec router sh -c 'pkill tcpdump; grep -a -o -E "(.*IP 10.10.1.10.*|POST /authorize HTTP/1.1|card=[0-9]+&amount=[0-9.]+)" /tmp/seen.txt'
""")

# ------------------------------------------------------------------ part 2
S1 = """A certificate ties a public key to a name, and a certificate authority (CA) signs it. The client walks the chain of signatures up to a root CA that it already trusts.

First, a key pair: a private key that the owner keeps, and a public key that anyone can have. A signature made with the private key can be checked with the public key. Only the owner can make it, and anyone can check it.

A certificate is a short signed document in the X.509 format (RFC 5280): this public key belongs to this name, between two dates. The box below makes one for `api.pay.test` with `env/net/pki.sh`. On the test Mac, its name was in the Subject Alternative Name (SAN), and it was valid for 45 days.

Why trust the CA? Each client has a trust store: a list of root CA certificates that it trusts with no proof. The JDK 25 of the lab box listed 117 of them. A root signs an intermediate CA, and the intermediate signs the leaf certificate of the server. The server sends its leaf and its intermediate. The client walks up from the leaf until it reaches a root in its store.

At each step the client checks four things:

1. The signature checks out with the public key of the issuer.
2. The issuer has `CA:TRUE`.
3. Now is between the two dates.
4. For the leaf: the host name is in the SAN.

A copy of a certificate proves nothing, because a certificate is public. The proof comes in the handshake: the server signs the conversation with its private key, and the private key never leaves the server.

The usual failure is a server that sends no intermediate. On the test Mac, `openssl verify` without the intermediate failed with error 20, `unable to get local issuer certificate`. A JDK client gets the same failure from such a server, as the last box of this lesson shows.

A certificate also has an end date that anyone can read. The lab certificate ends 45 days after you make it. Automate the renewal, because nobody renews a short certificate by hand on time.

Next action: run the box, and guess which `openssl verify` fails before you read the output."""


def chain(missing):
    def draw(s, x, y):
        s.card(x + 70, y + 4, 180, 40, "root.pem", "lilac", sub="in the trust store")
        if missing:
            s.card(x + 70, y + 66, 180, 40, "inter.pem", "stone", sub="not sent")
        else:
            s.card(x + 70, y + 66, 180, 40, "inter.pem", "mint", sub="sent by the server")
            s.line(x + 160, y + 62, x + 160, y + 50, "ln", True)
        s.card(x + 70, y + 128, 180, 40, "api.pem", "sky", sub="the leaf")
        if missing:
            s.card(x + 60, y + 186, 200, 32, "error 20: no issuer", "acc")
        else:
            s.line(x + 160, y + 124, x + 160, y + 112, "ln", True)
            s.card(x + 100, y + 186, 120, 32, "api.pem: OK", "mint")
    return draw


L1 = ("Two versions of one check. With the intermediate, api.pem points up to inter.pem, which points up to root.pem "
      "in the trust store, and the result is OK. Without the intermediate, the walk stops at api.pem and the result is "
      "error 20.")
V1 = [("With the intermediate", chain(False)), ("Without the intermediate", chain(True))]
FIG1 = figure(
    "With no intermediate, the walk from the leaf stops before the root",
    "The same leaf checked two times. An arrow points from a certificate to its issuer.",
    compare(L1, 222, *V1), compare(L1, 222, *V1, wide=False),
    "From `openssl verify` in the lab box on the test Mac, with the certificates of `env/net/pki.sh`.")

TRY1 = bash("in the lab box", """
bash /labs/env/net/pki.sh /tmp/pki
cd /tmp/pki
openssl x509 -in api.pem -noout -subject -issuer -dates -ext subjectAltName
openssl verify -CAfile root.pem -untrusted inter.pem api.pem
openssl verify -CAfile root.pem api.pem
""")

# ------------------------------------------------------------------ part 3 (the video "tls-handshake" sits here)
S2 = """The TLS 1.3 handshake takes one round trip. The client guesses the key exchange and sends its key share in its first message, so it does not have to ask first.

TLS 1.3 is RFC 9846 (July 2026), which obsoletes RFC 8446. TLS calls each kind of key exchange a group. The messages, in order:

1. ClientHello, in the open. It has the versions, the cipher suites and the server name (SNI, server name indication). It also has the application protocols (ALPN) and the key shares: public values for the groups that the client guesses.
2. ServerHello, in the open. The server picks one group and sends its own key share. Both ends can now compute the keys. The router cannot.
3. Locked from here: EncryptedExtensions, Certificate (the chain), CertificateVerify and Finished. CertificateVerify is a signature over each handshake byte so far, made with the private key of the leaf. Finished is a code over all the bytes, so a changed message fails.
4. The client checks the chain, the name and the signature. It sends its own Finished, and its first request in the same flight.

The box below captures one request from curl to `ApiServer.java`. Without keys, tshark showed each frame after the ServerHello as "Application Data". With the key log of curl, the same frames got their names. Frame 10 held the four locked messages of the server, and frame 14 held `GET /`, right after the Finished of the client.

So a new connection waits one round trip for TCP and one round trip for TLS before the request goes. A connection pool pays this one time and keeps the connection.

If the guess is wrong, the server sends a HelloRetryRequest with a group that it accepts. The client pays one more round trip for a second ClientHello.

The box also shows two strange details. tshark calls the ClientHello "TLSv1", and empty Change Cipher Spec records go by. RFC 9846 keeps both so that old network boxes on the path let TLS 1.3 through. It calls this middlebox compatibility mode.

Next action: run the box, and match each frame to a message of the figure."""


def fig2(wide):
    return sequence(
        "Sequence with two parties: the client sends ClientHello with SNI and a key share. The server sends ServerHello "
        "with its key share. Then the server sends EncryptedExtensions, Certificate, CertificateVerify and Finished, "
        "locked. The client sends Finished and GET in one flight, and the server answers 200 OK.",
        [(("Client (curl)", "Client"), "sky"), (("Server (api.pay.test)", "Server"), "lilac")],
        [("call", 0, 1, ("ClientHello: SNI, x25519 key share", "ClientHello, key share")),
         ("reply", 1, 0, ("ServerHello: x25519 key share", "ServerHello, key share")),
         ("note", 1, ("both ends have the keys", "keys ready"), "butter"),
         ("reply*", 1, 0, ("Certificate, CertificateVerify, Finished", "Cert, Verify, Finished")),
         ("call", 0, 1, ("Finished + GET / (one flight)", "Finished + GET /")),
         ("reply", 1, 0, ("200 OK, locked", "200 OK"))], wide=wide)


FIG2 = figure(
    "The certificate and the signature travel locked, one round trip after the ClientHello",
    "The TLS messages of one curl request, from the top to the bottom. Only the two hellos are in the open.",
    fig2(True), fig2(False),
    "From tshark with the key log of curl, in the lab box on the test Mac: frames 4, 6, 10, 12, 14 and 18.")

TRY2 = bash("in the lab box", START + """
tcpdump -i lo -nn --immediate-mode -w /tmp/tls.pcap 'tcp port 8443' 2>/dev/null &
sleep 1
SSLKEYLOGFILE=/tmp/keys.log curl -s --cacert /tmp/pki/root.pem https://api.pay.test:8443/
sleep 1; kill %%
tshark -r /tmp/tls.pcap -Y tls 2>/dev/null
tshark -r /tmp/tls.pcap -o tls.keylog_file:/tmp/keys.log -Y tls 2>/dev/null
""", f"{D}/ApiServer.java")

# ------------------------------------------------------------------ part 4
S3 = """A router on the path still sees the server name, the addresses, and the size and time of each record. The ClientHello is in the open, and its SNI names the server.

On the test Mac, tshark printed `SNI=api.pay.test` with no keys at all. The DNS lookup of the same name also goes in the open, as the lesson on DNS showed. So the Wi-Fi box knows that you visit your bank, and about how much you download.

Encrypted Client Hello (ECH, RFC 9849, March 2026) hides the name. The client locks its real ClientHello with a key that the server publishes in DNS. It sends it inside an outer ClientHello that names only a shared front server. Neither ClientHello of the box below had the `encrypted_client_hello` extension.

The second change is in the key share. Someone can record a handshake today and keep it. If a large quantum computer can break X25519 later, the recording opens. So a client can offer a hybrid group, X25519MLKEM768 (RFC 10024, August 2026, number 4588). It runs X25519 and ML-KEM-768 side by side, and mixes the two results into one key. An attacker must break the two.

The price is size. On the test Mac:

1. curl (OpenSSL 3.0.13) sent one key share, x25519, of 32 bytes. Its ClientHello was 517 bytes of TCP payload.
2. The JDK 25 HttpClient sent two shares: X25519MLKEM768 of 1,216 bytes, and x25519 of 32 bytes. Its ClientHello was 1,614 bytes.
3. `ApiServer.java` picked the hybrid group for the JDK, with a share of 1,120 bytes, and x25519 for curl.

RFC 10024 gives the same share sizes: 1,184 bytes of ML-KEM and 32 of X25519 from the client, 1,088 and 32 from the server. In the lab network, the SYN offered an MSS of 1,460 bytes, so a 1,614-byte hello does not fit in one full-size segment.

A NewSessionTicket also went by in frame 16 of the last box. A client can show it next time to skip the certificate, and even send data in its first flight: 0-RTT, or early data. RFC 9846 says that early data has no protection against a replay between connections. So send only a request that is safe to repeat as early data. A status read is safe. A payment approval is not.

Next action: run the box, and compare the two ClientHello sizes with the figure."""

ROWS3 = [("JDK ClientHello", 1614, "1,614 B", "sky"), ("hybrid key share", 1216, "1,216 B", "peach"),
         ("curl ClientHello", 517, "517 B", "sky"), ("x25519 key share", 32, "32 B", "peach")]
L3 = ("Bar chart of bytes: the JDK ClientHello 1,614, its hybrid key share 1,216, the curl ClientHello 517, the "
      "x25519 key share 32. A dashed mark at 1,460, the MSS of the lab network.")
FIG3 = figure(
    "The hybrid key share makes the JDK ClientHello larger than one full segment",
    "Bytes of TCP payload for each ClientHello, and bytes of each key share. The dashed mark is the MSS of the lab network.",
    bars(ROWS3, 1700, L3, 0, ref=(1460, "MSS 1,460")), bars(ROWS3, 1700, L3, 0, wide=False, ref=(1460, "MSS 1,460")),
    "From tshark in the lab box on the test Mac, and the SYN of the lab network. The share sizes agree with RFC 10024.")

TRY3 = bash("in the lab box", START + """
tcpdump -i lo -nn --immediate-mode -w /tmp/hello.pcap 'tcp port 8443' 2>/dev/null &
sleep 1
curl -s --cacert /tmp/pki/root.pem https://api.pay.test:8443/ > /dev/null
java /labs/net/src/demo/java/sfz/net/l10/demo/Handshake.java https://api.pay.test:8443/ --ca /tmp/pki/root.pem
sleep 1; kill %%
tshark -r /tmp/hello.pcap -Y 'tls.handshake.type == 1 or tls.handshake.type == 2' -T fields -E header=y \\
  -e frame.len -e tls.handshake.type -e tls.handshake.extensions_server_name \\
  -e tls.handshake.extensions_key_share_group -e tls.handshake.extensions_key_share_key_exchange_length 2>/dev/null
""", f"{D}/Handshake.java")

# ------------------------------------------------------------------ part 5
S4 = """In mutual TLS (mTLS), the server also asks for a certificate, and the client proves its name with its own private key. A bank uses it to know which company calls.

An API key proves only that the caller knows a string, and a string can leak. A private key that never leaves one machine is harder to leak. With mTLS, the server adds a CertificateRequest to its locked first flight. The client answers with its own Certificate and CertificateVerify, before its Finished. The server walks the chain of the client, as the client walked the chain of the server. Then it maps the name to a caller: `CN=checkout,O=Pay Test` can approve payments.

The order holds a surprise. The client sends its certificate and its Finished in one flight, and its side of the handshake is done. The server checks the certificate after that. So a rejected client hears about it at its next read, on the first request. On the test Mac, curl reported the error from `SSL_read`, and the JDK reported `HTTP/1.1 header parser received no bytes`, with the root cause `Connection reset`. That looks like a network fault, and it is not one.

The box below starts three servers and calls each one with curl and the JDK. These were the results on the test Mac:

| What is wrong | curl says | the JDK says |
|---|---|---|
| The host name is not in the certificate | `no alternative certificate subject name matches target host name` | `No subject alternative DNS name matching localhost found.` |
| The server sends no intermediate | `unable to get local issuer certificate` | `PKIX path building failed` |
| mTLS, and the client has no certificate | `tlsv13 alert certificate required` | `HTTP/1.1 header parser received no bytes` |

A CA that the client does not trust gives the same PKIX error as a missing intermediate. Read it as "no chain to anything that I trust", and find the missing link. `openssl s_client -connect host:443 -servername host -showcerts` prints what the server sends.

Next action: run the box, and guess each error before you read it."""


def fig4(wide):
    return sequence(
        "Sequence with two parties: the server sends its flight with a CertificateRequest. The client sends no "
        "certificate, its Finished and GET in one flight, and thinks the handshake is done. The server checks, finds no "
        "certificate, and sends the alert certificate required. The client sees the error only when it reads the answer.",
        [(("Client (no certificate)", "Client"), "sky"), (("Server (--mtls)", "Server"), "lilac")],
        [("call", 0, 1, ("ClientHello", "ClientHello")),
         ("reply", 1, 0, ("ServerHello, CertificateRequest, Finished", "Hello, CertRequest")),
         ("call", 0, 1, ("no certificate, Finished + GET /", "Finished + GET /")),
         ("note", 0, ("handshake done, for the client", "done, it thinks"), "stone"),
         ("note", 1, ("checks: no certificate", "no certificate"), "stone"),
         ("reply*", 1, 0, ("alert: certificate required", "alert: cert required")),
         ("note", 0, ("error at the read: Connection reset", "read: reset"), "peach")], wide=wide)


FIG4 = figure(
    "The client learns of a rejected certificate only when it reads the answer",
    "The messages of a call with no client certificate to the `--mtls` server, from the top to the bottom.",
    fig4(True), fig4(False),
    "From curl (`SSL_read: ... tlsv13 alert certificate required`) and `Handshake.java` (`Connection reset`) on the test Mac.")

TRY4 = bash("in the lab box", """
fuser -k -n tcp 8443 8444 8445 2>/dev/null; [ -f /tmp/pki/root.pem ] || bash /labs/env/net/pki.sh /tmp/pki > /dev/null
grep -q api.pay.test /etc/hosts || echo '127.0.0.1 api.pay.test' >> /etc/hosts
D=/labs/net/src/demo/java/sfz/net/l10/demo
java $D/ApiServer.java /tmp/pki --port 8443 > /tmp/s1.log &
java $D/ApiServer.java /tmp/pki --port 8444 --mtls > /tmp/s2.log &
java $D/ApiServer.java /tmp/pki --port 8445 --chain api.pem > /tmp/s3.log &
until [ "$(cat /tmp/s1.log /tmp/s2.log /tmp/s3.log 2>/dev/null | grep -c listening)" = 3 ]; do sleep 0.5; done
echo "== wrong name";            curl -sS --cacert /tmp/pki/root.pem https://localhost:8443/ 2>&1 | head -1
java $D/Handshake.java https://localhost:8443/ --ca /tmp/pki/root.pem
echo "== missing intermediate";  curl -sS --cacert /tmp/pki/root.pem https://api.pay.test:8445/ 2>&1 | head -1
java $D/Handshake.java https://api.pay.test:8445/ --ca /tmp/pki/root.pem
echo "== mTLS, no certificate";  curl -sS --cacert /tmp/pki/root.pem https://api.pay.test:8444/ 2>&1 | head -1
java $D/Handshake.java https://api.pay.test:8444/ --ca /tmp/pki/root.pem
echo "== mTLS, with one";        curl -sS --cacert /tmp/pki/root.pem --cert /tmp/pki/checkout-chain.pem --key /tmp/pki/checkout.key https://api.pay.test:8444/
java $D/Handshake.java https://api.pay.test:8444/ --ca /tmp/pki/root.pem --cert /tmp/pki/checkout-chain.pem --key /tmp/pki/checkout.key
""")

E_PLAIN = """From one run, with the TCP options cut:

```text
03:17:20.915907 eth0  In  IP 10.10.1.10.53904 > 10.10.2.20.8080: Flags [P.], seq 4149851614:4149851806, ack 3753065247, win 502, length 192: HTTP: POST /authorize HTTP/1.1
POST /authorize HTTP/1.1
card=4242424242424242&amount=100.00
03:17:20.915908 eth2  Out IP 10.10.1.10.53904 > 10.10.2.20.8080: Flags [P.], seq 0:192, ack 1, win 502, length 192: HTTP: POST /authorize HTTP/1.1
POST /authorize HTTP/1.1
card=4242424242424242&amount=100.00
```

router saw the request two times: in from lan on `eth0`, and out to wan on `eth2`. Each copy has the card number and the amount in 192 bytes of plain HTTP. This ran in Linux on the test Mac. Your interface names and numbers can be different."""

E_CERT = """From one run, with the list of ten files cut:

```text
subject=CN = api.pay.test
issuer=O = Pay Test, CN = Pay Test Issuing CA 1
notBefore=Dec 20 03:16:19 2026 GMT
notAfter=Feb  3 03:16:19 2027 GMT
X509v3 Subject Alternative Name:
    DNS:api.pay.test
api.pem: OK
CN = api.pay.test
error 20 at 0 depth lookup: unable to get local issuer certificate
error api.pem: verification failed
```

With the intermediate, the chain reaches the root. `-untrusted` means "use these to build the chain, but do not trust them alone". Without it, openssl finds no issuer for `api.pem`: error 20. Your dates can be different."""

E_HS = """From one run:

```text
hello from api.pay.test, no client certificate
    4   0.000971    127.0.0.1 → 127.0.0.1    TLSv1 583 Client Hello (SNI=api.pay.test)
    6   0.077993    127.0.0.1 → 127.0.0.1    TLSv1.3 193 Server Hello
    8   0.078051    127.0.0.1 → 127.0.0.1    TLSv1.3 72 Change Cipher Spec
   10   0.079180    127.0.0.1 → 127.0.0.1    TLSv1.3 1224 Application Data
   12   0.079744    127.0.0.1 → 127.0.0.1    TLSv1.3 146 Change Cipher Spec, Application Data
   14   0.079805    127.0.0.1 → 127.0.0.1    TLSv1.3 168 Application Data
   16   0.082169    127.0.0.1 → 127.0.0.1    TLSv1.3 307 Application Data
   18   0.122967    127.0.0.1 → 127.0.0.1    TLSv1.3 227 Application Data
   20   0.123082    127.0.0.1 → 127.0.0.1    TLSv1.3 90 Application Data
    4   0.000971    127.0.0.1 → 127.0.0.1    TLSv1 583 Client Hello (SNI=api.pay.test)
    6   0.077993    127.0.0.1 → 127.0.0.1    TLSv1.3 193 Server Hello
    8   0.078051    127.0.0.1 → 127.0.0.1    TLSv1.3 72 Change Cipher Spec
   10   0.079180    127.0.0.1 → 127.0.0.1    TLSv1.3 1224 Encrypted Extensions, Certificate, Certificate Verify, Finished
   12   0.079744    127.0.0.1 → 127.0.0.1    TLSv1.3 146 Change Cipher Spec, Finished
   14   0.079805    127.0.0.1 → 127.0.0.1    HTTP 168 GET / HTTP/1.1
   16   0.082169    127.0.0.1 → 127.0.0.1    TLSv1.3 307 New Session Ticket
   18   0.122967    127.0.0.1 → 127.0.0.1    HTTP 227 HTTP/1.1 200 OK
   20   0.123082    127.0.0.1 → 127.0.0.1    TLSv1.3 90 Alert (Level: Warning, Description: Close Notify)
```

Without keys, each frame after the Server Hello is "Application Data": a router sees sizes, not content. With the key log, frame 10 is the locked flight of the server. Frame 12 is the Finished of the client, and frame 14 is the request. Your times can be different."""

E_HELLO = """From one run (tshark puts tabs between the columns):

```text
200 HTTP_1_1  TLSv1.3 TLS_AES_256_GCM_SHA384  174 ms
hello from api.pay.test, no client certificate
frame.len	tls.handshake.type	tls.handshake.extensions_server_name	tls.handshake.extensions_key_share_group	tls.handshake.extensions_key_share_key_exchange_length
583	1	api.pay.test	29	32
193	2		29	32
1680	1	api.pay.test	4588,29	1216,32
1281	2		4588	1120
```

Type 1 is a ClientHello, type 2 a ServerHello. curl offers group 29 (x25519) with 32 bytes. The JDK offers group 4588 (X25519MLKEM768) with 1,216 bytes, and x25519 as a fallback. The server picks 4588 and answers with 1,120 bytes. A frame here is 66 bytes larger than its TCP payload. So the JDK hello is 1,614 bytes of payload. tshark 4.2.2 prints the number 4588, because it has no name for the group."""

E_ERR = """From one run:

```text
== wrong name
curl: (60) SSL: no alternative certificate subject name matches target host name 'localhost'
failed: javax.net.ssl.SSLHandshakeException: (certificate_unknown) No subject alternative DNS name matching localhost found.
  root cause: java.security.cert.CertificateException: No subject alternative DNS name matching localhost found.
== missing intermediate
curl: (60) SSL certificate problem: unable to get local issuer certificate
failed: javax.net.ssl.SSLHandshakeException: (certificate_unknown) PKIX path building failed: sun.security.provider.certpath.SunCertPathBuilderException: unable to find valid certification path to requested target
  root cause: sun.security.provider.certpath.SunCertPathBuilderException: unable to find valid certification path to requested target
== mTLS, no certificate
curl: (56) OpenSSL SSL_read: OpenSSL/3.0.13: error:0A00045C:SSL routines::tlsv13 alert certificate required, errno 0
failed: java.io.IOException: HTTP/1.1 header parser received no bytes
  root cause: java.net.SocketException: Connection reset
== mTLS, with one
hello from api.pay.test, client CN=checkout,O=Pay Test
200 HTTP_1_1  TLSv1.3 TLS_AES_256_GCM_SHA384  168 ms
hello from api.pay.test, client CN=checkout,O=Pay Test
```

The error of the third case comes from `SSL_read`, the read of the answer, and not from the handshake. With the client certificate, the server prints the name of the caller."""

L = {
 "id": "net-10",
 "format": 2,
 "title": "TLS 1.3, certificates and mTLS",
 "minutes": 65,
 "goal": "By the end, you can say what a router on the path can read with and without TLS. You can check a certificate chain and follow the TLS 1.3 handshake. You can also turn on mutual TLS and read its errors.",
 "before": [
  {"id": "net-07", "idea": "A new TCP connection costs one round trip for its handshake before any data goes."},
  {"id": "net-09", "idea": "A DNS answer gives an address, but nothing in it proves who answers at that address."}
 ],
 "warmup": {
  "q": "curl sends a request to `https://api.pay.test` over TLS 1.3, and a router records each packet. With no keys, what does tshark show of the request?",
  "options": ["The full request, because the keys travel in the first packets",
              "The server name in the ClientHello, and \"Application Data\" for the request",
              "Nothing, because each packet is locked from the first byte",
              "The path `/authorize`, but not the body"],
  "answer": 1,
  "why": "On the test Mac, tshark printed `Client Hello (SNI=api.pay.test)` and then only \"Application Data\" frames. The ClientHello is in the open. The keys never cross the wire: each end computes them from its own secret and the key share of the other end."
 },
 "sections": [
  {"h": "What the café's Wi-Fi box can read, and change", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 9846: The Transport Layer Security (TLS) Protocol Version 1.3", "url": RFC + "rfc9846.html", "kind": "docs"}],
   "try": {"title": "Read a card number from the router", "minutes": 4,
    "steps": ["From the `labs` folder, run the first line. It starts client, router and server.",
              "Run the next two lines. They route the replies through router and start tcpdump there.",
              "Run the rest. Before you read it, guess how many times router prints the card number."],
    "code": TRY0, "expect": E_PLAIN}},
  {"h": "Proving who answered: a certificate, and a chain back to someone you trust", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 5280: Internet X.509 Public Key Infrastructure Certificate and CRL Profile", "url": RFC + "rfc5280.html", "kind": "docs"}],
   "try": {"title": "Make a small CA and check a chain", "minutes": 4,
    "steps": [f"From the `labs` folder, open the lab box: `{BOX}`.",
              "Run the first two lines. `pki.sh` makes a root, an intermediate and two leaf certificates with openssl.",
              "Run the rest. Guess which `openssl verify` fails, and with which error."],
    "code": TRY1, "expect": E_CERT}},
  {"h": "The TLS 1.3 handshake: one round trip, then everything is locked", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 9846: The Transport Layer Security (TLS) Protocol Version 1.3", "url": RFC + "rfc9846.html", "kind": "docs"}],
   "try": {"title": "Capture a handshake and unlock it", "minutes": 5,
    "steps": ["In the lab box, run the first four lines. They start `ApiServer.java` on port 8443.",
              "Run the capture lines. `SSLKEYLOGFILE` makes curl write the secrets of the connection to a file.",
              "Read the two tshark outputs: first as a router sees it, then with the keys."],
    "code": TRY2, "expect": E_HS}},
  {"h": "What the router still sees, and why the hello got bigger", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 9849: TLS Encrypted Client Hello", "url": RFC + "rfc9849.html", "kind": "docs"},
            {"title": "RFC 10024: Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS", "url": RFC + "rfc10024.html", "kind": "docs"}],
   "try": {"title": "Compare two ClientHello messages", "minutes": 4,
    "steps": ["In the lab box, run the first four lines to start the server, if it does not run.",
              "Guess the number of key shares that curl and the JDK each send.",
              "Run the rest, and read the size and the groups of each hello."],
    "code": TRY3, "expect": E_HELLO}},
  {"h": "Mutual TLS: the server checks the client's certificate too", "body": S4, "figure": FIG4,
   "refs": [{"title": "RFC 9846, section 4.3.2: Certificate Request", "url": RFC + "rfc9846.html", "kind": "docs"}],
   "try": {"title": "Make three TLS errors on purpose", "minutes": 4,
    "steps": ["In the lab box, run the lines up to `until`. They start three servers on 8443, 8444 and 8445.",
              "Run the four pairs of calls. Guess each error before you read it.",
              "Match each error to the table above."],
    "code": TRY4, "expect": E_ERR}}
 ],
 "analogy": "A certificate is a passport. A government that you trust (the CA) ties a name to a photo (the public key) and signs it, with two dates. At the border, the officer checks the marks of the government, the dates and the face. In TLS the face check is the signature in CertificateVerify, which only the private key can make.\n\nThe picture breaks in one place. A certificate is public, so a copy of it proves nothing. Only the private key proves the owner.",
 "in_your_world": "You meet TLS at each `https://` call of your services. A Java client that fails with `PKIX path building failed` while a browser works usually talks to a server that sends no intermediate: check with `openssl s_client -showcerts`. A partner bank that asks for mTLS gives your service a client certificate. A rejected one shows up as `Connection reset` on the first request.",
 "mistake": "The usual mistake is to fix a PKIX error by trusting everything: a TrustManager that accepts each certificate, or `curl -k`. That removes the authentication, so a router on the path can play the bank again. The fix: find the missing link. Make the server send its intermediate, or add the private root CA to the trust store of that one client.",
 "compare": {
  "title": "Two clients say hello to the same server",
  "a": {"label": "curl 8.5.0 with OpenSSL 3.0.13", "lang": "text", "title": "from the capture of the box in part 4",
        "src": "ClientHello      517 bytes of TCP payload\nSNI              api.pay.test\nkey shares       x25519 (29): 32 bytes\n\nserver picked    x25519, 32-byte share"},
  "b": {"label": "JDK 25 HttpClient", "lang": "text", "title": "from the capture of the box in part 4",
        "src": "ClientHello      1,614 bytes of TCP payload\nSNI              api.pay.test\nkey shares       X25519MLKEM768 (4588): 1,216 bytes\n                 x25519 (29): 32 bytes\nserver picked    X25519MLKEM768, 1,120-byte share"},
  "note": "Both clients talked to the same JDK 25 server on the test Mac. The server chooses from what the client offers. The JDK also sends an x25519 share, so a server with no ML-KEM can take x25519 with no HelloRetryRequest. The price is a larger hello on each new connection."
 },
 "worked": {
  "title": "Read a TLS failure and find the missing link",
  "steps": [
   {"say": "A Java service calls a partner and fails. Read the root cause, not only the first line.", "lang": "text",
    "code": "failed: javax.net.ssl.SSLHandshakeException: (certificate_unknown) PKIX path building failed: ...\n  root cause: ...SunCertPathBuilderException: unable to find valid certification path to requested target"},
   {"say": "PKIX means that the client built no chain to a root in its trust store. Look at what the server sends.", "lang": "bash",
    "code": "openssl s_client -connect api.pay.test:8445 -servername api.pay.test -showcerts </dev/null"},
   {"say": "Count the certificates. One leaf and no intermediate is the server fault of the lab: the `--chain api.pem` server. Two certificates with an unknown root is a trust store fault.", "lang": "text",
    "code": "server sends: api.pem only           -> make it send api-chain.pem (leaf + intermediate)\nserver sends: api.pem + inter.pem    -> add the private root to this client's trust store\nname not in the SAN                  -> call the name in the certificate, or get a new certificate"}
  ]
 },
 "lab": {
  "title": "A ClientHello parser and a certificate chain checker",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l10/TlsHello.kt", f"{lab}/main/kotlin/sfz/net/l10/ChainCheck.kt",
            f"{lab}/main/kotlin/sfz/net/l10/TlsNames.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 failed. `TlsNames.kt` is complete.",
   "In `TlsHello.kt`, write `parseClientHello`. Reject a record that is longer than the bytes that you have.",
   "Write `parseServerHello` with the same walk over the extensions.",
   "In `ChainCheck.kt`, write `hostMatches`, then `check`: issuer, signature, CA flag, dates, then the name.",
   "Run the tests until all 16 pass."
  ],
  "hints": [
   "Read a length into a variable before you move the position of the `ByteBuffer`.",
   "Names can be copied: `forged.pem` names the real intermediate as its issuer. Only `cert.verify(issuer.publicKey)` proves the signature.",
   "For `*.pay.test`, the host must end with `.pay.test`, and the rest in front must be one label with no dot."
  ],
  "done_when": "All 16 tests in `TlsHelloTest` and `ChainCheckTest` pass."
 },
 "drill": {
  "title": "Name the messages of a TLS 1.3 handshake",
  "minutes": 5,
  "prompt": "Close the lesson. Write the messages of one TLS 1.3 handshake with no client certificate, in order. Mark each one as open or locked, and name the message that proves the server has the private key. Then compare with the answer.",
  "answer": {"lang": "text", "src": "client -> server   ClientHello          open    (SNI, key shares)\nserver -> client   ServerHello          open    (one key share)\nserver -> client   EncryptedExtensions  locked\nserver -> client   Certificate          locked  (leaf + intermediate)\nserver -> client   CertificateVerify    locked  <- the proof: a signature with the private key\nserver -> client   Finished             locked\nclient -> server   Finished + request   locked  (one flight)\n"}
 },
 "recap": [
  "A router on the path reads and can change plain HTTP, and a key exchange gives both ends a key that never crosses the wire.",
  "A certificate ties a name to a public key, and the client walks the chain from the leaf to a root in its trust store.",
  "The TLS 1.3 handshake takes one round trip, and each message after the ServerHello is locked.",
  "The ClientHello stays in the open with the server name, and a hybrid key share makes the JDK hello 1,614 bytes.",
  "With mTLS the server checks a client certificate, and a rejected client sees the error at its first read."
 ],
 "quiz": [
  {"q": "A client sends a key share for one group, and the server accepts none of the groups of the client. What occurs?",
   "options": ["The server sends a HelloRetryRequest, and the client sends a second ClientHello", "The connection falls back to plain HTTP",
               "The server picks a group and computes the key of the client", "The handshake goes on with no key"],
   "answer": 0,
   "why": "RFC 9846 gives the HelloRetryRequest for this case: the server names a group that it accepts, and the client starts again with a second ClientHello. It costs one more round trip. The JDK sends an x25519 share next to the hybrid one to make this rare."},
  {"q": "A Java service fails with `PKIX path building failed`, and the same URL works in a browser. What is the usual cause?",
   "options": ["The server certificate is out of date", "The server sends no intermediate certificate",
               "The JDK does not support TLS 1.3", "The host name is not in the SAN"],
   "answer": 1,
   "why": "An old certificate and a wrong name give other messages, as the box of part 5 shows. On the test Mac, the server with only its leaf gave `PKIX path building failed` in the JDK and error 20 in openssl. No browser was tested for this lesson."},
  {"q": "A server rejects the certificate of an mTLS client. Where does the JDK client see the error?",
   "options": ["In the ClientHello", "In the ServerHello",
               "At the first read of the answer, as `Connection reset`", "It sees no error"],
   "answer": 2,
   "why": "The client sends its certificate and its Finished in one flight, and its side of the handshake is done. The server checks after that and sends an alert. On the test Mac, the JDK reported `HTTP/1.1 header parser received no bytes`, caused by `Connection reset`."},
  {"q": "Which part of an HTTPS request can a router on the path read with no keys?",
   "options": ["The path and the headers", "The server name in the ClientHello",
               "The body, if it is smaller than one record", "The response code"],
   "answer": 1,
   "why": "The ClientHello and the ServerHello are in the open. tshark printed `SNI=api.pay.test` with no keys, and showed each later frame as \"Application Data\". The path, the headers, the body and the response code are inside the locked records. ECH can hide the name, if the two ends support it."},
  {"q": "Your program opens a new TCP connection with TLS 1.3 to a server. How many round trips go by before the client can send its request?",
   "options": ["None", "One, for TCP and TLS together", "Two: one for TCP, one for TLS", "Three: TCP, TLS and a key check"],
   "answer": 2,
   "why": "The TCP handshake takes one round trip, and the ClientHello goes after it. The ClientHello and the answer of the server take the second round trip. The client then sends its Finished and the request in one flight. A pooled connection skips both.",
   "from": "net-07"}
 ],
 "terms": [
  {"term": "TLS", "plain": "Transport Layer Security: the protocol that locks a connection and proves the server."},
  {"term": "Key exchange", "plain": "Two public values that let both ends compute one key that never crosses the wire."},
  {"term": "Certificate", "plain": "A signed X.509 document that ties a name to a public key, between two dates."},
  {"term": "Certificate authority (CA)", "plain": "An issuer that signs certificates; a root CA is in the trust store of the client."},
  {"term": "Trust store", "plain": "The list of root CA certificates that a client trusts with no proof."},
  {"term": "SNI", "plain": "Server name indication: the host name in the ClientHello, in the open."},
  {"term": "Key share", "plain": "The public value of one group, sent in a hello before the other end chooses."},
  {"term": "mTLS", "plain": "Mutual TLS: the server also checks a client certificate."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We use HTTPS, so the café Wi-Fi sees nothing of our app.\" Explain what the Wi-Fi box sees and what it cannot see or change.",
  "answer": "The box sees the two addresses, the size and time of each record, and the whole ClientHello, with the server name in SNI. The DNS lookup of the name also went in the open. It cannot read the path, the headers or the body, because they go in locked records after the ServerHello. It cannot change a byte unseen, because each record has a tag. It cannot play the server, because it has no private key to make the CertificateVerify signature. ECH hides the name only if both ends support it."
 },
 "deeper": {
  "minutes": 10,
  "body": "Forcing a HelloRetryRequest. `openssl s_client -groups secp384r1:x25519` against a server that accepts only x25519 sends a share for secp384r1 first. The server answers with a HelloRetryRequest, and a second ClientHello follows. Not run for this lesson.\n\nThe lesson \"HTTP/1.1, HTTP/2 and HTTP/3 over QUIC\" starts from here. ALPN in the ClientHello decides the HTTP version of a connection."
 },
 "sources": [
  {"title": "RFC 9846: The Transport Layer Security (TLS) Protocol Version 1.3", "url": RFC + "rfc9846.html"},
  {"title": "RFC 5280: Internet X.509 Public Key Infrastructure Certificate and CRL Profile", "url": RFC + "rfc5280.html"},
  {"title": "RFC 9849: TLS Encrypted Client Hello", "url": RFC + "rfc9849.html"},
  {"title": "RFC 10024: Post-Quantum Traditional (PQ/T) Hybrid Key Agreement Mechanisms for TLS", "url": RFC + "rfc10024.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/net10_stage.py)
from net10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
