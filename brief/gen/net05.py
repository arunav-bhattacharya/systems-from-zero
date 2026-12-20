"""Lesson net-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/net05.py

The running example: the two machines `app` (fd00:10:6::10) and `api` (fd00:10:6::20, a web server on port 8080) on
the dual-stack link `dual` of env/net.yml, and a refund allowlist that compares addresses as text. Each number and
each output in the text comes from a run in Linux (the lab box image, kernel 6.12 linuxkit) in Docker on the test
Mac (Apple M2 Max), or from a source that the text names. The runs are listed in brief/retrofit/net-05.md.
"""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/net/src"
read = lambda p: (ROOT / p).read_text()


def sh(title, src):
    """The shell commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


DIAL = f"{lab}/demo/java/sfz/net/l05/demo/Dial.java"
RFC = "https://www.rfc-editor.org/rfc/"

# ------------------------------------------------------------------ part 1
S0 = """Parse an IPv6 address into its 128 bits before you compare it. The same address has many text forms, and a compare of two strings sees two machines.

The example of this lesson is a refund service. It accepts refunds only from machines on an allowlist. The allowlist has `fd00:10:6::10`, the machine `app` of the lab network. The JVM prints the address of that caller as `fd00:10:6:0:0:0:0:10`. A compare of the two strings says no, and the service refuses its own machine.

An IPv6 address is 128 bits. The text form has eight groups of 16 bits in hex, with a colon between the groups. Two rules make it shorter:

1. A group can drop its leading zeros: `0010` is `10`, and `0000` is `0`.
2. One run of zero groups can become `::`. It stands for as many zero groups as it takes to make eight.

Both rules are optional. So `fd00:10:6::20`, `FD00:0010:6::0020` and `fd00:10:6:0:0:0:0:20` are one address. `::` can occur only one time, because `2001:db8::1::2` does not say how many zeros go on each side.

RFC 5952 picks one text form, the canonical form. Use it each time that you print or store an address:

- lower-case hex, and no leading zeros in a group;
- `::` replaces the longest run of two or more zero groups;
- when two runs have the same length, `::` replaces the first run;
- a single zero group stays `0`.

On the test Mac, Python printed `2001:0db8:0000:0000:0001:0000:0000:0001` as `2001:db8::1:0:0:1`. The two runs of two zero groups tie, so the first run became `::`.

A block of addresses has a prefix length, as in IPv4. In `fd00:10:6::/64`, the first 64 bits name the network, and the last 64 bits, the interface ID, name one card in it. Most IPv6 networks are a /64, because a machine builds its own interface ID of 64 bits.

Next action: write the full form of `fd00:10:6::10` on paper, and then run the box."""

def fig0_wide():
    s = Svg(700, 196, "The address fd00:10:6::20 in full: eight groups of 16 bits. The first four groups are the 64-bit "
                      "network prefix and the last four are the interface ID. The run of four zero groups, from group 4 "
                      "to group 7, becomes ::, so the canonical form is fd00:10:6::20.")
    s.text(350, 16, "fd00:10:6::20 in full: 8 groups of 16 bits, in hex", "cap mute")
    groups = ["fd00", "0010", "0006", "0000", "0000", "0000", "0000", "0020"]
    for i, g in enumerate(groups):
        s.card(26 + i * 82, 26, 74, 36, g, "lilac" if g == "0000" else "stone", "code")
    s.line(26, 72, 346, 72, "ln-b")
    s.line(354, 72, 674, 72, "ln-b")
    s.text(186, 90, "network prefix, 64 bits", "cap")
    s.text(514, 90, "interface ID, 64 bits", "cap")
    s.card(272, 102, 320, 32, ":: replaces 4 zero groups", "acc")
    s.card(250, 150, 200, 34, "fd00:10:6::20", "sky", "code")
    return s.svg()


def fig0_phone():
    s = Svg(340, 262, "The address fd00:10:6::20 in full: eight groups of 16 bits, four for the network prefix and four "
                      "for the interface ID. The four zero groups become ::, so the canonical form is fd00:10:6::20.")
    groups = ["fd00", "0010", "0006", "0000", "0000", "0000", "0000", "0020"]
    for i, g in enumerate(groups):
        r, c = divmod(i, 4)
        s.card(13 + c * 80, 10 + r * 66, 74, 34, g, "lilac" if g == "0000" else "stone", "code")
    s.text(170, 62, "network prefix, 64 bits", "cap")
    s.text(170, 128, "interface ID, 64 bits", "cap")
    s.card(40, 146, 260, 32, ":: = the 4 zero groups", "acc")
    s.card(70, 198, 200, 34, "fd00:10:6::20", "sky", "code")
    s.text(170, 252, "the canonical form", "cap mute")
    return s.svg()

FIG0 = figure(
    "Four zero groups become ::, so 39 characters shrink to 13",
    "The address of `api` in full, its two halves, and its canonical form.",
    fig0_wide(), fig0_phone(),
    "RFC 5952, section 4. The run of zero groups crosses the line between the prefix and the interface ID: `::` does not care.")

TRY0 = sh("in labs/", r"""
docker compose -f env/net.yml up -d app api
docker compose -f env/net.yml exec app ip -6 addr show eth0
docker compose -f env/net.yml exec app python3 -c 'import ipaddress as i; a = i.ip_address("fd00:10:6::10"); print(a.exploded); print(a.compressed); print(i.ip_address("2001:0db8:0000:0000:0001:0000:0000:0001"))'
""")

# ------------------------------------------------------------------ part 2
S1 = """Count the IPv6 addresses on the card of `app`: the box above showed two. In IPv6, one card has several addresses at the same time, and each address has a scope: the distance where it is valid.

The first bits of an address give its kind:

| Prefix | Kind | Scope | Nearest IPv4 kind |
|---|---|---|---|
| `fe80::/10` | link-local | one link | 169.254.0.0/16 |
| `fc00::/7`, in practice `fd00::/8` | unique local | your networks, never the internet | 10.0.0.0/8 |
| `2000::/3` | global unicast | the internet | public addresses |
| `::1` | loopback | this machine | 127.0.0.1 |
| `ff00::/8` | multicast | a group of cards | broadcast |

A link is the set of cards that send to each other with no router between them. IPv6 has no broadcast. A card joins multicast groups, and only the members get a packet for a group. `ff02::1` is each machine on the link, and `ff02::2` is each router.

Docker gave `app` the unique local address `fd00:10:6::10`. The Linux kernel made the link-local address itself, from the MAC address of the card. On the test Mac, the MAC was `c6:79:04:29:14:05`, and the address was `fe80::c479:4ff:fe29:1405`. The recipe is modified EUI-64, from RFC 4291:

1. Invert bit `0x02` of the first byte. `c6` becomes `c4`.
2. Put the two bytes `ff fe` in the middle of the six bytes.
3. Put `fe80::` in front of the eight bytes.

The same interface ID follows a laptop from network to network, so an observer can follow the laptop.

Each link uses the same prefix `fe80::/64`. So a machine with two cards cannot tell which card a link-local address is on. You name the card, the zone, after a `%`: `fe80::e4a7:d8ff:fe37:ed43%eth0`. On the test Mac, a ping with no zone printed a warning and got no reply. With `%eth0`, the reply came in 0.097 ms.

Next action: read the MAC of `app` with the box, and work out its link-local address before you look."""

def fig1_wide():
    s = Svg(700, 196, "The MAC address c6:79:04:29:14:05 of app becomes the interface ID c479:04ff:fe29:1405: bit 0x02 of "
                      "the first byte flips, so c6 becomes c4, and the bytes ff and fe go in the middle. With fe80:: in "
                      "front, the link-local address is fe80::c479:4ff:fe29:1405.")
    s.text(350, 16, "MAC of app: 6 bytes", "cap mute")
    mac, iid = ["c6", "79", "04", None, None, "29", "14", "05"], ["c4", "79", "04", "ff", "fe", "29", "14", "05"]
    x0 = 91
    for i, b in enumerate(mac):
        if b:
            s.card(x0 + i * 66, 26, 56, 34, b, "stone", "code")
    s.text(350, 82, "flip bit 0x02 of byte 1, put ff fe in the middle", "cap mute")
    for i, b in enumerate(iid):
        s.card(x0 + i * 66, 92, 56, 34, b, "acc" if i == 0 else "butter" if b in ("ff", "fe") else "stone", "code")
    s.text(350, 148, "link-local address: fe80:: and the interface ID", "cap mute")
    s.card(200, 156, 300, 34, "fe80::c479:4ff:fe29:1405", "sky", "code")
    return s.svg()


def fig1_phone():
    s = Svg(340, 196, "The MAC c6:79:04:29:14:05 becomes the interface ID c479:04ff:fe29:1405: c6 becomes c4, and ff fe "
                      "go in the middle. The link-local address is fe80::c479:4ff:fe29:1405.")
    s.text(170, 16, "MAC of app: 6 bytes", "cap mute")
    mac, iid = ["c6", "79", "04", None, None, "29", "14", "05"], ["c4", "79", "04", "ff", "fe", "29", "14", "05"]
    for i, b in enumerate(mac):
        if b:
            s.card(13 + i * 40, 26, 34, 34, b, "stone", "code")
    s.text(170, 82, "flip 0x02, add ff fe", "cap mute")
    for i, b in enumerate(iid):
        s.card(13 + i * 40, 92, 34, 34, b, "acc" if i == 0 else "butter" if b in ("ff", "fe") else "stone", "code")
    s.text(170, 148, "fe80:: and the interface ID", "cap mute")
    s.card(20, 156, 300, 34, "fe80::c479:4ff:fe29:1405", "sky", "code")
    return s.svg()

FIG1 = figure(
    "The kernel flips one bit of the MAC and adds ff fe to make the interface ID",
    "The bytes of the MAC of `app`, the eight bytes of its interface ID, and the link-local address.",
    fig1_wide(), fig1_phone(),
    "Run in Linux on the test Mac. Docker gives the card a new random MAC at each start, so your bytes are different.")

TRY1 = sh("in labs/", r"""
docker compose -f env/net.yml exec app ip -br link show eth0
docker compose -f env/net.yml exec app ip -6 route
docker compose -f env/net.yml exec api ip -6 addr show eth0 scope link

LL=fe80::e4a7:d8ff:fe37:ed43      # put the address of api from the line above here
docker compose -f env/net.yml exec app ping -c 1 $LL
docker compose -f env/net.yml exec app ping -c 1 $LL%eth0
""")

# ------------------------------------------------------------------ part 3
S2 = """A router announces the /64 of the link, and each machine adds its own interface ID. No server lends addresses, and nobody keeps a list. This method is SLAAC, stateless address autoconfiguration (RFC 4862).

In IPv4, a person types the address, or a DHCP server lends it and keeps a table of the leases. IPv6 also has DHCPv6, but SLAAC needs no server:

1. The machine makes its link-local address and checks it.
2. The router multicasts a Router Advertisement to `ff02::1`. It gives the prefix of the link and offers itself as the default router for a time.
3. The machine puts its interface ID behind the prefix.
4. It checks the new address with duplicate address detection (DAD). It asks "who has this address?" from the unspecified address `::`, because it has no address yet. No answer means that the address is free.
5. It adds a default route through the link-local address of the router.

Docker sends no Router Advertisements. So in the box, `api` plays the router with a short Python script, `env/net/send-ra.py`. The script announces `2001:db8:6::/64`, a prefix for documentation, with a router lifetime of 1,800 seconds.

On the test Mac, `app` built `2001:db8:6:0:c479:4ff:fe29:1405`: the prefix and the interface ID of the part above. Its DAD probe left 0.35 seconds after the advertisement. The new default route said `proto ra` and `expires 1794sec`. If no new advertisement comes, the route goes away.

The weak point is trust. Each machine believes each Router Advertisement. A laptop with a bad setup can announce itself as the default router of the full office. RA Guard (RFC 6105) is the fix: a switch drops Router Advertisements that come in on ports of hosts. Not measured; the source is the RFC.

Next action: predict the new address of `app` from its interface ID, and then run the box."""

def fig2(wide):
    return sequence(
        "Sequence with three parties. app sends a router solicitation. api, as the router, sends a router advertisement "
        "with the prefix 2001:db8:6::/64. app builds 2001:db8:6:0:c479:4ff:fe29:1405 from the prefix and its interface "
        "ID, asks the link from :: if somebody has it, gets no answer, and adds a default route through api.",
        [("app", "sky"), (("api, the router", "router"), "stone"), (("other cards", "others"), "stone")],
        [("call", 0, 1, ("router solicitation", "RS")),
         ("call", 1, 0, ("advertisement: 2001:db8:6::/64", "RA: the /64")),
         ("note", 0, ("prefix + own interface ID", "prefix + own ID"), "acc"),
         ("call", 0, 2, ("from ::  who has 2001:db8:6:0:c479:…?", "from ::  who has it?")),
         ("note", 2, "no answer", "stone"),
         ("note", 0, ("default route via api", "route via api"), "mint")], wide=wide)

FIG2 = figure(
    "app builds its global address alone, and the router keeps no list",
    "The messages of SLAAC on the link `dual`, from the top to the bottom.",
    fig2(True), fig2(False),
    "From the tcpdump capture on `app` in Linux on the test Mac. The probe went to the solicited-node group of the new address.")

TRY2 = sh("two terminals, in labs/", r"""
# terminal 1: watch ICMPv6 on app, and stop it with Ctrl-C after the RA
docker compose -f env/net.yml exec app tcpdump -i eth0 -nn icmp6

# terminal 2: api sends one Router Advertisement, then look at app
docker compose -f env/net.yml exec api python3 /labs/env/net/send-ra.py 2001:db8:6::/64
docker compose -f env/net.yml exec app ip -6 addr show eth0
docker compose -f env/net.yml exec app ip -6 route
""")

# ------------------------------------------------------------------ part 4
S3 = """To find the MAC of a neighbor, IPv6 asks only one multicast group. ARP asks each card on the link. The IPv6 method is neighbor discovery (RFC 4861), and its messages are ICMPv6 inside normal IPv6 packets.

The question is a Neighbor Solicitation. It goes to the solicited-node group of the target: `ff02::1:ff` and the last 24 bits of the target address. For `fd00:10:6::20`, that is `ff02::1:ff00:20`. Each machine joins the group of each of its own addresses.

On Ethernet, the frame goes to the MAC `33:33` and the last 32 bits of the group: `33:33:ff:00:00:20`. A card takes such a frame only if it joined the group. So in practice, only the card of the owner gives the packet to its kernel.

The answer, a Neighbor Advertisement, goes back to the asker only. The result goes into the neighbor table, with the states of ARP: REACHABLE, STALE and PROBE.

On the test Mac, `app` flushed its table and pinged `api`. The capture showed the question to `33:33:ff:00:00:20` and the answer from `e6:a7:d8:37:ed:43`, the MAC of `api`. Then `ip -6 neigh` showed `fd00:10:6::20` as REACHABLE.

Two things are different from ARP:

- ARP is a protocol of its own on Ethernet, with EtherType `0x0806`. Neighbor discovery is ICMPv6, with EtherType `0x86dd`, the value of each IPv6 packet.
- ARP sends to `ff:ff:ff:ff:ff:ff`, so each kernel on the link reads the question. Neighbor discovery wakes only the members of one group.

The same messages also do DAD: the probe of the part above went to `ff02::1:ff29:1405`, the group of the new address of `app`.

Next action: flush the neighbor table of `app` with the box, and find the group MAC in the capture."""

def nd(arp):
    def draw(s, x, y):
        s.card(x + 70, y + 4, 180, 46, "app asks for api", "sky",
               sub="to ff:ff:ff:ff:ff:ff" if arp else "to ff02::1:ff00:20")
        names = [("card 1", "reads it" if arp else "drops it", "stone"),
                 ("card 2", "reads it" if arp else "drops it", "stone"),
                 ("api", "answers", "lilac" if arp else "acc")]
        for k, (n, sub, hue) in enumerate(names):
            cx = x + 4 + k * 108
            s.card(cx, y + 104, 96, 46, n, hue, sub=sub)
            if arp or k == 2:
                s.line(x + 160 + (k - 1) * 30, y + 54, cx + 48, y + 98, "ln", True)
    return draw

L3 = ("Two versions of one question. With ARP, app sends to the broadcast MAC, and the kernel of each card reads it. With "
      "neighbor discovery, app sends to the solicited-node group ff02::1:ff00:20, so only the card of api takes the frame "
      "and the other cards drop it.")
FIG3 = figure(
    "Neighbor discovery asks one group, so only the card of api takes the question",
    "Where the question \"which MAC has this address?\" goes. A card is one network card on the link.",
    compare(L3, 152, ("ARP in IPv4", nd(True)), ("Neighbor discovery in IPv6", nd(False))),
    compare(L3, 152, ("ARP in IPv4", nd(True)), ("Neighbor discovery", nd(False)), wide=False),
    "From the capture on `app` in Linux on the test Mac: the solicitation went to `33:33:ff:00:00:20`. The ARP side is the lesson on the link layer.")

TRY3 = sh("two terminals, in labs/", r"""
# terminal 1: empty the neighbor table, then watch neighbor discovery with the MACs
docker compose -f env/net.yml exec app ip -6 neigh flush dev eth0
docker compose -f env/net.yml exec app tcpdump -i eth0 -nn -e 'icmp6 and ip6[40] >= 135'

# terminal 2
docker compose -f env/net.yml exec app ping -c 1 fd00:10:6::20
docker compose -f env/net.yml exec app ip -6 neigh
""")

# ------------------------------------------------------------------ part 5 (no video in this lesson)
S4 = """When a name has an IPv6 and an IPv4 address, race the two connections. Do not wait for one to time out. The race is Happy Eyeballs (RFC 8305), and curl does it. The JVM does not.

A network that runs IPv4 and IPv6 side by side is dual stack. In DNS, the name `api` then has an A record (IPv4) and an AAAA record (IPv6). On the test Mac, `getent ahosts api` gave `fd00:10:6::20` first and `10.10.6.20` second.

The plain client tries the first address, and then the next. If a firewall drops IPv6 packets, each connect waits for the IPv6 timeout first. In Linux on the test Mac, a connect to a dropped IPv6 port failed after 134.2 seconds in three runs. The kernel sends the SYN again 6 times (`net.ipv4.tcp_syn_retries`).

Happy Eyeballs starts the IPv6 connect. If it does not connect within a short delay, it starts an IPv4 connect too, and it keeps the first one that connects. RFC 8305 recommends 250 ms. With IPv6 dropped on `api`, curl 8.5.0 connected over IPv4 after 0.204, 0.207 and 0.201 seconds.

The JVM has its own order. The JDK 25 docs say that `InetAddress.getAllByName` puts IPv4 first by default (`java.net.preferIPv6Addresses=false`). `true` puts IPv6 first, and `system` keeps the order of the operating system.

The JVM does not race. `new InetSocketAddress(host, port)` keeps only the first address, and `Socket.connect` tries only that one. The demo `Dial.java` shows it, with a connect timeout of 3 seconds:

1. Default: it connected to `10.10.6.20` in 2 ms. The JVM never used IPv6, also when IPv6 worked.
2. With `-Djava.net.preferIPv6Addresses=true` and IPv6 dropped: `SocketTimeoutException` after 3,009 to 3,015 ms, in three runs. It did not try IPv4.

So a JVM service that prefers IPv6 needs its own fallback to the next address.

Next action: run `Dial.java` with the box, and predict its first line before you read it."""

def he(jvm):
    def draw(s, x, y):
        s.card(x + 70, y + 4, 180, 46, "JVM, IPv6 first" if jvm else "curl", "sky",
               sub="first address only" if jvm else "races two connects")
        s.card(x + 4, y + 104, 150, 46, "fd00:10:6::20", "acc" if jvm else "stone",
               sub="timeout, 3.0 s" if jvm else "dropped")
        s.card(x + 166, y + 104, 150, 46, "10.10.6.20", "stone" if jvm else "mint",
               sub="never tried" if jvm else "connected, 0.20 s")
        s.line(x + 140, y + 54, x + 80, y + 98, "ln", True)
        if not jvm:
            s.line(x + 180, y + 54, x + 240, y + 98, "ln", True)
    return draw

L4 = ("Two versions of one connect to api while a firewall drops IPv6. curl starts IPv6, then IPv4 after a short delay, "
      "and connects over IPv4 in 0.20 seconds. The JVM with IPv6 first tries only fd00:10:6::20, times out after 3 seconds "
      "and never tries 10.10.6.20.")
FIG4 = figure(
    "curl falls back to IPv4 in 0.2 s, and the JVM waits 3 s and fails",
    "One connect to `api:8080` with its IPv6 port dropped. A card is one address of `api`.",
    compare(L4, 152, ("curl 8.5.0", he(False)), ("Dial.java, JDK 25", he(True))),
    compare(L4, 152, ("curl 8.5.0", he(False)), ("Dial.java, JDK 25", he(True)), wide=False),
    "Three runs each in Linux on the test Mac. With no timeout of its own, a connect to the dropped port waits 134.2 s.")

TRY4 = sh("in labs/", r"""
docker compose -f env/net.yml exec app getent ahosts api
docker compose -f env/net.yml exec app java /labs/net/src/demo/java/sfz/net/l05/demo/Dial.java api 8080

# drop IPv6 on port 8080 of api
docker compose -f env/net.yml exec api ip6tables -A INPUT -p tcp --dport 8080 -j DROP
docker compose -f env/net.yml exec app curl -sv -o /dev/null -w 'connected after %{time_connect} s\n' http://api:8080/ 2>&1 | grep -E 'Trying|Connected|connected after'
docker compose -f env/net.yml exec app java -Djava.net.preferIPv6Addresses=true /labs/net/src/demo/java/sfz/net/l05/demo/Dial.java api 8080
docker compose -f env/net.yml exec api ip6tables -D INPUT -p tcp --dport 8080 -j DROP
""")

# ------------------------------------------------------------------ part 6
S5 = """Check five places in your service before IPv6 traffic comes. Each one worked for years with IPv4 and breaks with the first IPv6 caller.

1. Compare. Parse each address to its bytes before a compare, an allowlist check or a lookup. The refund service of this lesson refused `fd00:10:6:0:0:0:0:10` because its list had `fd00:10:6::10`. On the test Mac, Python said that the two strings differ and the two addresses are equal.
2. Store. A `VARCHAR(15)` column holds an IPv4 address only. The longest text form, `ffff:ffff:ffff:ffff:ffff:ffff:255.255.255.255`, has 45 characters. Or store the 16 bytes.
3. Write it in a URL. Put square brackets around an IPv6 address: `http://[fd00:10:6::20]:8080/`. Without them, curl stopped with `URL rejected: Port number was not a decimal number between 0 and 65535`. Code that splits `host:port` at the first colon breaks in the same way.
4. Log. A server that listens on `::` also accepts IPv4 clients. Python showed the IPv4 client `app` as `::ffff:10.10.6.10`, an IPv4-mapped address. A log search for `10.10.6.10` with a full match does not find it.
5. Limit. Count and block callers by /64, not by address. One machine can use any address of its /64, and Python counts 18,446,744,073,709,551,616 addresses in one /64. A limit for each address limits nothing.

One more change is not in your code. With no NAT, an IPv6 address can be reachable from the internet. Only a real firewall stops that.

Next action: search your code for `split(":")` on an address, and run the box."""

TRY5 = sh("in labs/", r"""
docker compose -f env/net.yml exec app curl -s 'http://[fd00:10:6::20]:8080/'
docker compose -f env/net.yml exec app curl -sS 'http://fd00:10:6::20:8080/'
docker compose -f env/net.yml logs --no-log-prefix api | tail -2
docker compose -f env/net.yml exec app python3 -c '
import ipaddress as i
print("fd00:10:6:0:0:0:0:10" == "fd00:10:6::10")
print(i.ip_address("fd00:10:6:0:0:0:0:10") == i.ip_address("fd00:10:6::10"))'
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "net-05",
 "format": 2,
 "title": "IPv6 for application engineers",
 "minutes": 0,
 "goal": "By the end, you can write each IPv6 address in its canonical form, and explain how a machine gives itself an address. You can also predict which address a JVM service connects to when a name has two.",
 "before": [
  {"id": "net-02", "idea": "ARP finds the MAC behind an IPv4 address with a broadcast question to each card on the link."},
  {"id": "net-03", "idea": "An IPv4 address is 32 bits, and a prefix length such as /24 splits it into the network and the host."}
 ],
 "warmup": {
  "q": "The name `api` has an IPv6 and an IPv4 address, and a firewall drops each IPv6 packet to its port 8080. How long does `curl http://api:8080/` take to connect?",
  "options": ["About 134 seconds, the IPv6 timeout of the kernel", "About 0.2 seconds, and then it connects over IPv4",
              "About 3 seconds, and then it fails", "It fails at once with an error for IPv6"],
  "answer": 1,
  "why": "curl races the two addresses. It starts the IPv6 connect, and after 200 ms with no answer it also starts IPv4. In Linux on the test Mac, it connected over IPv4 after 0.20 seconds in three runs. A client that only waits for the IPv6 connect waited 134.2 seconds."
 },
 "sections": [
  {"h": "Writing a 128-bit address, and the one correct way to shorten it", "body": S0, "figure": FIG0,
   "refs": [{"title": "RFC 5952: A Recommendation for IPv6 Address Text Representation", "url": RFC + "rfc5952.html", "kind": "docs"}],
   "try": {"title": "Read the addresses of app", "minutes": 3,
    "steps": ["From the `labs` folder, start the two machines of the link `dual`: the first line of the box.",
              "Print the IPv6 addresses of `app`.",
              "Write the full form of `fd00:10:6::10` and the canonical form of the long address. Then run the Python line."],
    "code": TRY0,
    "expect": "From one run on the test Mac (the lifetimes trimmed):\n\n```text\n    inet6 fd00:10:6::10/64 scope global nodad\n    inet6 fe80::c479:4ff:fe29:1405/64 scope link\nfd00:0010:0006:0000:0000:0000:0000:0010\nfd00:10:6::10\n2001:db8::1:0:0:1\n```\n\nThe card has two addresses: the unique local address from Docker, and a link-local address that the kernel made. `nodad` means that Docker skipped the duplicate check. Your `fe80::` address is different, because Docker gives the card a new MAC at each start."}},
  {"h": "One card, several addresses, each good for a different distance", "body": S1, "figure": FIG1,
   "refs": [{"title": "RFC 4291: IP Version 6 Addressing Architecture", "url": RFC + "rfc4291.html", "kind": "docs"},
            {"title": "RFC 4193: Unique Local IPv6 Unicast Addresses", "url": RFC + "rfc4193.html", "kind": "docs"}],
   "try": {"title": "Work out a link-local address, then ping it", "minutes": 4,
    "steps": ["Print the MAC of `app`. Work out its link-local address by hand, and compare it with the box above.",
              "Print the link-local address of `api`, and put it in `LL`.",
              "Predict which ping gets a reply. Then run the two pings."],
    "code": TRY1,
    "expect": "From one run on the test Mac (the ping statistics trimmed):\n\n```text\neth0@if34        UP             c6:79:04:29:14:05 <BROADCAST,MULTICAST,UP,LOWER_UP>\nfd00:10:6::/64 dev eth0 proto kernel metric 256 pref medium\nfe80::/64 dev eth0 proto kernel metric 256 pref medium\ndefault via fd00:10:6::1 dev eth0 metric 1024 pref medium\n    inet6 fe80::e4a7:d8ff:fe37:ed43/64 scope link\nping: Warning: IPv6 link-local address on ICMP datagram socket may require ifname or scope-id => use: address%<ifname|scope-id>\n1 packets transmitted, 0 received, 100% packet loss, time 0ms\n64 bytes from fe80::e4a7:d8ff:fe37:ed43%eth0: icmp_seq=1 ttl=64 time=0.097 ms\n```\n\nThe MAC `c6:79:04:29:14:05` gives `fe80::c479:4ff:fe29:1405`. With no zone, ping printed the warning and got no reply. Your MACs and addresses are different."}},
  {"h": "A machine gives itself an address: SLAAC", "body": S2, "figure": FIG2,
   "refs": [{"title": "RFC 4862: IPv6 Stateless Address Autoconfiguration", "url": RFC + "rfc4862.html", "kind": "docs"},
            {"title": "RFC 6105: IPv6 Router Advertisement Guard", "url": RFC + "rfc6105.html", "kind": "docs"}],
   "try": {"title": "Let app build its own address", "minutes": 5,
    "steps": ["Start tcpdump on `app` in terminal 1.",
              "Read `labs/env/net/send-ra.py`. Then run it on `api` in terminal 2.",
              "After 2 seconds, stop tcpdump with Ctrl-C. Print the addresses and routes of `app`."],
    "code": TRY2,
    "expect": "tcpdump on `app`, from one run on the test Mac (the times shortened):\n\n```text\n55.401814 IP6 fe80::c479:4ff:fe29:1405 > ff02::2: ICMP6, router solicitation, length 16\n56.514728 IP6 fe80::e4a7:d8ff:fe37:ed43 > ff02::1: ICMP6, router advertisement, length 48\n56.865570 IP6 :: > ff02::1:ff29:1405: ICMP6, neighbor solicitation, who has 2001:db8:6:0:c479:4ff:fe29:1405, length 32\n```\n\nThe addresses and the routes (the first lines trimmed):\n\n```text\n    inet6 2001:db8:6:0:c479:4ff:fe29:1405/64 scope global dynamic mngtmpaddr\n    inet6 fd00:10:6::10/64 scope global nodad\n    inet6 fe80::c479:4ff:fe29:1405/64 scope link\n2001:db8:6::/64 dev eth0 proto kernel metric 256 expires 86394sec pref medium\ndefault via fe80::e4a7:d8ff:fe37:ed43 dev eth0 proto ra metric 1024 expires 1794sec hoplimit 64 pref medium\n```\n\nThe run also showed each of these lines two times, and a DAD probe of `api` for its own new address. Your times and addresses are different."}},
  {"h": "Neighbor discovery: one group, not each card", "body": S3, "figure": FIG3,
   "refs": [{"title": "RFC 4861: Neighbor Discovery for IP version 6", "url": RFC + "rfc4861.html", "kind": "docs"}],
   "try": {"title": "Watch app find the MAC of api", "minutes": 3,
    "steps": ["In terminal 1, flush the neighbor table of `app`, and start tcpdump.",
              "In terminal 2, ping `api` one time, and read the neighbor table.",
              "In the capture, find the destination MAC of the question. Stop tcpdump."],
    "code": TRY3,
    "expect": "From one run on the test Mac (each line shortened at `ethertype`):\n\n```text\nc6:79:04:29:14:05 > 33:33:ff:00:00:20, ethertype IPv6 (0x86dd), length 86: fd00:10:6::10 > ff02::1:ff00:20: ICMP6, neighbor solicitation, who has fd00:10:6::20, length 32\ne6:a7:d8:37:ed:43 > c6:79:04:29:14:05, ethertype IPv6 (0x86dd), length 86: fd00:10:6::20 > fd00:10:6::10: ICMP6, neighbor advertisement, tgt is fd00:10:6::20, length 32\n```\n\n```text\nfd00:10:6::20 dev eth0 lladdr e6:a7:d8:37:ed:43 REACHABLE\n```\n\nThe question goes to the group MAC `33:33:ff:00:00:20`, and the answer comes back to the MAC of `app` only. The capture showed the question two times. Your MACs are different."}},
  {"h": "One name, two addresses: racing IPv6 against IPv4", "body": S4, "figure": FIG4,
   "refs": [{"title": "RFC 8305: Happy Eyeballs Version 2", "url": RFC + "rfc8305.html", "kind": "docs"},
            {"title": "JDK 25: Networking properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/doc-files/net-properties.html", "kind": "docs"}],
   "try": {"title": "Race IPv6 against IPv4, and watch the JVM not race", "minutes": 6,
    "steps": ["Look up `api`, and run `Dial.java` on `app`. The lab box has JDK 25, which runs one Java file with no build.",
              "Drop IPv6 on port 8080 of `api` with the `ip6tables` line.",
              "Predict the time of curl. Then run curl and `Dial.java` with IPv6 first.",
              "Delete the firewall rule with the last line."],
    "code": TRY4,
    "expect": "From one run on the test Mac (the DGRAM and RAW lines of `getent` trimmed):\n\n```text\nfd00:10:6::20   STREAM api\n10.10.6.20      STREAM\nresolved  10.10.6.20\nresolved  fd00:10:6:0:0:0:0:20\nconnected to 10.10.6.20 in 2 ms\n*   Trying [fd00:10:6::20]:8080...\n*   Trying 10.10.6.20:8080...\n* Connected to api (10.10.6.20) port 8080\nconnected after 0.203735 s\nresolved  fd00:10:6:0:0:0:0:20\nresolved  10.10.6.20\njava.net.SocketTimeoutException: Connect timed out after 3009 ms (tried only fd00:10:6:0:0:0:0:20)\n```\n\ncurl connected after 0.20 seconds in three runs. `Dial.java` with IPv6 first failed after 3,009 to 3,015 ms. Your times can be different."}},
  {"h": "Five places where IPv6 breaks your code", "body": S5,
   "no_figure": "The five checks have the same three properties: a place in the code, the IPv4 habit and the fix. So the part gives them as a numbered list.",
   "try": {"title": "Break a URL, and read the log", "minutes": 3,
    "steps": ["Fetch from `api` with an IPv6 address in brackets, then with no brackets.",
              "Read the last two lines of the log of `api`.",
              "Compare the two forms of one address as strings, and as addresses. Stop with `docker compose -f env/net.yml down`."],
    "code": TRY5,
    "expect": "From one run on the test Mac:\n\n```text\nhello from api\ncurl: (3) URL rejected: Port number was not a decimal number between 0 and 65535\n::ffff:10.10.6.10 - - \"GET / HTTP/1.1\" 200 -\nfd00:10:6::10 - - \"GET / HTTP/1.1\" 200 -\nFalse\nTrue\n```\n\nThe log lines are from the box of the part above, with the date trimmed. The IPv4 client shows as `::ffff:10.10.6.10`."}}
 ],
 "analogy": "Picture a new street. The council puts up one sign with the name of the street, and each house chooses its own number. Before a family uses its number, it calls it once down the street, and if nobody answers, the number is theirs. The sign is the Router Advertisement, the house number is the interface ID, and the call is duplicate address detection. One address also has many spellings, as \"10 High Street\" and \"10 High St.\" name one door. The picture breaks at the sign: anyone on an IPv6 link can put up a sign, and each house believes it.",
 "in_your_world": "You meet IPv6 first in a log line or an allowlist. A caller shows as `::ffff:10.0.3.7` or as eight groups, and a text compare refuses it. Check the address columns of your database for `VARCHAR(15)`, and your rate limiter for a key for each address. In a JVM service, check `java.net.preferIPv6Addresses` and the connect timeout of each client, because the JDK tries one address only. Kubernetes and the large clouds offer dual-stack networks, so a name of your own can get an AAAA record.",
 "mistake": "The usual mistake is to compare or store IPv6 addresses as the text that a library printed. The JVM prints `fd00:10:6:0:0:0:0:10`, a person types `fd00:10:6::10`, and the allowlist refuses its own machine with no error. Parse each address with `InetAddress.getByName` or `ipaddress.ip_address`, and compare the bytes. When you must store text, store the RFC 5952 form, which the lab builds.",
 "worked": {
  "title": "From a MAC address to the canonical link-local address, by hand",
  "steps": [
   {"say": "The card of `app` has the MAC `c6:79:04:29:14:05`. Invert bit `0x02` of the first byte.", "lang": "text",
    "code": "c6 = 1100 0110\n xor 0000 0010\n   = 1100 0100 = c4"},
   {"say": "Put `ff fe` between the third and the fourth byte. Read the eight bytes as four groups of 16 bits.", "lang": "text",
    "code": "c4 79 04 | ff fe | 29 14 05\n= c479:04ff:fe29:1405"},
   {"say": "Put the prefix `fe80::/64` in front, and write all eight groups in full.", "lang": "text",
    "code": "fe80:0000:0000:0000:c479:04ff:fe29:1405"},
   {"say": "Apply RFC 5952. Drop the leading zeros of each group. Then the longest run of zero groups, three groups, becomes `::`.", "lang": "text",
    "code": "fe80:0:0:0:c479:4ff:fe29:1405\nfe80::c479:4ff:fe29:1405\n\nip -6 addr on the test Mac:  inet6 fe80::c479:4ff:fe29:1405/64 scope link"}
  ]
 },
 "lab": {
  "title": "An IPv6 address parser and formatter",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/net/l05/Ipv6.kt", f"{lab}/main/kotlin/sfz/net/l05/Ipv6Kind.kt"],
  "run": "./gradlew :net:test --tests 'sfz.net.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 tests failed. `toBytes`, `exploded` and `fromBytes` are given.",
   "Write `parse`. Split the text at `::`, parse the groups of each half, and fill the gap with zero groups. A dotted IPv4 tail counts as two groups.",
   "Write `format`, the RFC 5952 form. Handle an IPv4-mapped address first. A later zero run must be longer to win.",
   "Write `kind` from the prefixes of `Ipv6Kind`. Then write `fromMac` and `solicitedNode`.",
   "Run the tests until all 14 pass. One test reads a real Neighbor Solicitation that was captured on `app`."
  ],
  "hints": [
   "`\"fd00:10:6\".split(':')` gives three groups, and the empty half of `::1` gives none. With no `::`, you need exactly eight groups.",
   "`Int.toString(16)` drops the leading zeros and prints lower case.",
   "For `format`, walk the groups one time. Keep the start and the length of the current zero run and of the best run. If the best run is shorter than 2, join all eight groups."
  ],
  "done_when": "All 14 tests in `Ipv6Test` pass."
 },
 "drill": {
  "title": "Shorten and sort",
  "minutes": 5,
  "prompt": "No tools. Write each address in RFC 5952 form, and name its kind: link-local, unique local, global, loopback, IPv4-mapped or multicast. (a) `FE80:0000:0000:0000:0202:B3FF:FE1E:8329` (b) `2001:0db8:0000:0000:0000:ff00:0042:8329` (c) `0:0:0:0:0:0:0:1` (d) `fd12:3456:789a:0001:0000:0000:0000:0000` (e) `2001:db8:0:0:1:0:0:1` (f) `0:0:0:0:0:ffff:c0a8:0101` (g) `ff02:0:0:0:0:1:ff00:20`. Then compare with the answer.",
  "answer": {"lang": "text", "src": "(a) fe80::202:b3ff:fe1e:8329    link-local\n(b) 2001:db8::ff00:42:8329      global (the prefix for documentation)\n(c) ::1                         loopback\n(d) fd12:3456:789a:1::          unique local\n(e) 2001:db8::1:0:0:1           global (a tie: the first run gets ::)\n(f) ::ffff:192.168.1.1          IPv4-mapped (c0a8 = 192.168, 0101 = 1.1)\n(g) ff02::1:ff00:20             multicast: the solicited-node group of ...:20\n\nPython's ipaddress module printed each of these forms on the test Mac.\n"}
 },
 "recap": [
  "An IPv6 address is 128 bits with many text forms, so parse it before a compare, and print the RFC 5952 form.",
  "One card has several addresses, and the kernel makes its link-local `fe80::` address from the MAC; that address needs a zone such as `%eth0`.",
  "With SLAAC, a router announces the /64, each machine adds its interface ID and checks the address with DAD, and nobody keeps a list.",
  "Neighbor discovery asks the solicited-node group of the target in place of each card on the link, as ARP does.",
  "Happy Eyeballs races IPv6 against IPv4, and curl connected in 0.2 seconds; the JVM puts IPv4 first by default and tries only the first address.",
  "Before IPv6 traffic comes, check five places: compares, columns, URLs, logs and the limits for each address."
 ],
 "quiz": [
  {"q": "What is the RFC 5952 form of `2001:0db8:0000:0000:0000:0000:0001:0000`?",
   "options": ["2001:db8::1:0", "2001:db8:0:0:0:0:1::", "2001:db8::1::", "2001:db8:0:0:0:0:1:0"],
   "answer": 0,
   "why": "The run of four zero groups is the longest, so it becomes `::`. The last group is a single zero, and it stays `0`. Two `::` make the address impossible to read back, and the full form with zeros is valid but not canonical. Python printed `2001:db8::1:0` on the test Mac."},
  {"q": "A router announces `2001:db8:42:7::/64`. A Linux machine with modified EUI-64 has the MAC `3a:1b:22:4c:5d:6e`. Which address does it give itself?",
   "options": ["2001:db8:42:7:3a1b:22ff:fe4c:5d6e", "2001:db8:42:7::3a1b:224c:5d6e",
               "2001:db8:42:7:381b:22ff:fe4c:5d6e", "fe80::381b:22ff:fe4c:5d6e"],
   "answer": 2,
   "why": "The interface ID inverts bit `0x02` of the first byte, so `3a` becomes `38`, and it puts `ff:fe` in the middle. It goes behind the announced /64. The `fe80::` address is the link-local address that the machine had before the advertisement."},
  {"q": "A JVM service calls a partner whose name has an A and an AAAA record. The IPv6 path drops each packet. The JVM runs with `-Djava.net.preferIPv6Addresses=true`, and the client has a connect timeout of 3 seconds. What occurs?",
   "options": ["Each call tries IPv6 for 250 ms, and then IPv4 succeeds", "Each call fails with a connect timeout after 3 seconds",
               "The first call fails, and the JVM uses IPv4 after it", "Each call succeeds, because the JVM always tries IPv4 first"],
   "answer": 1,
   "why": "`InetSocketAddress` keeps only the first address, which is the IPv6 address with this setting, and `Socket.connect` tries only that one. On the test Mac, `Dial.java` failed after 3,009 to 3,015 ms in three runs. The JDK does no Happy Eyeballs, so the service needs its own fallback."},
  {"q": "In the lesson on the link layer, ARP sent its question to `ff:ff:ff:ff:ff:ff`. Where does IPv6 send the question for the MAC of `fd00:10:6::20`?",
   "options": ["To the MAC `ff:ff:ff:ff:ff:ff`, as ARP does", "To `ff02::1`, each machine on the link",
               "To the router, which knows each MAC", "To `ff02::1:ff00:20`, on the MAC `33:33:ff:00:00:20`"],
   "answer": 3,
   "why": "Neighbor discovery sends the Neighbor Solicitation to the solicited-node group of the target: `ff02::1:ff` and the last 24 bits. The Ethernet frame goes to `33:33` and the last 32 bits of that group. The capture on `app` showed this destination. Only a card that joined the group takes the frame.",
   "from": "net-02"},
  {"q": "A rate limiter allows 100 requests a minute for each client address. An attacker has one IPv6 machine on its own /64. What does the attacker get?",
   "options": ["100 requests a minute, as an IPv4 client gets", "No requests, because IPv6 clients must use NAT",
               "No real limit, because each request can come from a new address of the /64", "Two limits, one for each address family"],
   "answer": 2,
   "why": "A machine can use any address of its /64, and one /64 has 18,446,744,073,709,551,616 addresses. So a key for each address limits nothing. Count and block IPv6 callers by their /64."}
 ],
 "terms": [
  {"term": "Canonical form (RFC 5952)", "plain": "The one text form of an IPv6 address: lower case, no leading zeros, `::` for the longest zero run."},
  {"term": "Interface ID", "plain": "The last 64 bits of an IPv6 address, which name one card in a /64."},
  {"term": "Link-local address", "plain": "An `fe80::` address that each IPv6 card makes for itself, valid on one link only."},
  {"term": "Unique local address", "plain": "A private IPv6 address in `fd00::/8`, never routed on the internet."},
  {"term": "SLAAC", "plain": "A machine builds its own address from the prefix that a router announces, and no server keeps a list."},
  {"term": "Duplicate address detection (DAD)", "plain": "Before it uses an address, a machine asks from `::` if another machine has it."},
  {"term": "Neighbor discovery", "plain": "The ICMPv6 messages that find the MAC of a neighbor, sent to one multicast group in place of ARP."},
  {"term": "Happy Eyeballs", "plain": "A race of an IPv6 and an IPv4 connect, so a broken path costs a short delay, not a full timeout."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the refund allowlist refused `fd00:10:6:0:0:0:0:10` when the list has `fd00:10:6::10`, and how to fix it. Explain it, and add one more IPv6 check for the service.",
  "answer": "The two strings are two text forms of one 128-bit address: `::` stands for the four zero groups that the JVM writes out. The allowlist compares text, so it sees two machines. The fix is to parse each address with `InetAddress.getByName` and compare the bytes, or to store and compare only the RFC 5952 form. One more check: the rate limiter must count IPv6 callers by /64, because one machine can use any address of its /64."
 },
 "deeper": {
  "minutes": 8,
  "body": "The IPv6 header is a fixed 40 bytes, with no header checksum. Options go into extension headers between the header and the payload. Source: RFC 8200.\n\nAn IPv6 router never cuts a packet into pieces. It drops a packet that is too big and sends ICMPv6 Packet Too Big, and only the sender can cut. Each IPv6 link must carry 1,280 bytes or more. A firewall that blocks Packet Too Big breaks large IPv6 transfers. Source: RFC 8200, section 5.\n\nA Router Advertisement has two flags that the script of this lesson leaves off. M sends the machines to DHCPv6 for their addresses, and O sends them to DHCPv6 for other settings only, such as the DNS servers. Source: RFC 4861, section 4.2.\n\nThe lesson on DNS shows where the A and AAAA records of a name come from."
 },
 "sources": [
  {"title": "RFC 8200: Internet Protocol, Version 6 (IPv6) Specification", "url": RFC + "rfc8200.html"},
  {"title": "RFC 5952: A Recommendation for IPv6 Address Text Representation", "url": RFC + "rfc5952.html"},
  {"title": "RFC 4862: IPv6 Stateless Address Autoconfiguration", "url": RFC + "rfc4862.html"},
  {"title": "RFC 8305: Happy Eyeballs Version 2", "url": RFC + "rfc8305.html"},
  {"title": "JDK 25: Networking properties", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/net/doc-files/net-properties.html"}
 ]
}


def minutes(L, video=0):
    """130 words a minute for the parts, the try boxes, 3 a lab step, 1 a question, the drill, the video."""
    words = sum(len(re.sub(r"```.*?```", "", s["body"], flags=re.S).split()) for s in L["sections"])
    t = words / 130 + sum(s["try"]["minutes"] for s in L["sections"] if "try" in s) + 3 * len(L["lab"]["steps"]) \
        + len(L["quiz"]) + 1 + L["drill"]["minutes"] + video
    return words, t


words, t = minutes(L)
L["minutes"] = int(5 * round(t / 5))
# the stage: the lesson in steps, at the top of the page (brief/gen/net05_stage.py)
from net05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/net-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, words, "words", round(t, 1), "min ->", L["minutes"])
