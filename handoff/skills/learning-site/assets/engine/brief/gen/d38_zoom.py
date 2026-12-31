"""The picture of lesson d38 that the reader goes into: cluster, node, kubelet, Pod, container, control plane. It is the big picture of the film (steps 7 to 11), drawn for the page.

One drawing for a wide screen and one for a phone. Each stop has a view (the part of the drawing that fills the frame), one or two plain sentences, and a command that shows the same thing in the cluster
of the reader. The page (site/app.js, "zoom") moves the viewBox. The commands and their answers are from a real run (brief/runs/d38b/zoom.log)."""
import re
from d38_map import Map, tiles, NAMES
import d38_map

d38_map.NAMES = NAMES + [n for n in ("cluster", "bookshop") if n not in NAMES]
SAY = "A cluster with a control plane and two nodes. On each node runs a kubelet. In the nodes stand three Pods. Each Pod has a name, and in it stands one container with the bookshop."
PODS = (("web-9mpr6", 0, 0), ("web-pkdvv", 0, 1), ("web-tpjdm", 1, 0))


class World(Map):
    def group(self, stop, inside=""):
        """inside: n0, n1 = the node in which the thing is, p0 = the Pod that the picture shows near. The rest gets paler"""
        self.out.append(f'<g data-act="zoom" data-z="{stop}" data-in="{inside}">')

    def end(self):
        self.out.append("</g>")

    def nm(self, x, y, s, anchor="middle"):
        self.out.append(f'<text class="lbl zt" x="{x:g}" y="{y:g}"' + ("" if anchor == "start" else f' text-anchor="{anchor}"') + f'>{s}</text>')

    def box(self, x, y, w, h, cls, r):
        self.out.append(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}"/>')

    def pod(self, x, y, w, h, name, u, inside):
        """u = the size of one unit of the picture: the Pod is a box, in it the container, in it the app"""
        self.group("pod", inside); self.box(x, y, w, h, "zb pd", 9 * u); self.tile("pod", x + 15 * u, y + 15 * u, 19 * u); self.nm(x + 29 * u, y + 19.5 * u, name, "start"); self.end()
        cx, cy, cw, ch = x + 9 * u, y + 30 * u, w - 18 * u, h - 39 * u; n = int(cw // (8 * u))
        self.group("container", inside)
        self.out.append(f'<g class="known"><rect x="{cx:g}" y="{cy:g}" width="{cw:g}" height="{ch:g}" rx="{4 * u:g}" fill="#2C86B8" stroke="#1F6690" stroke-width="{1.2 * u:g}"/><path d="' + "".join(f"M{cx + (i + 1) * cw / (n + 1):.1f} {cy + 5 * u:.1f}v{ch - 10 * u:.1f}" for i in range(n))
                        + f'" stroke="#8CC3E0" stroke-opacity=".55" stroke-width="{1.4 * u:g}" fill="none"/><rect x="{cx + cw / 2 - 17 * u:g}" y="{cy + ch / 2 - 17 * u:g}" width="{34 * u:g}" height="{34 * u:g}" rx="{5 * u:g}" fill="#fff"/></g>')
        self.tile("bookshop", cx + cw / 2, cy + ch / 2, 25 * u); self.end()


def draw(w, h, frame, cp, cps, z, nodes, ku, spot, pod, u, head):
    s = World(w, h, SAY); s.acc = 1      # the accent of this picture is the button of the stop
    s.group("cluster"); s.box(*frame, "zb cl", 14); s.tile("cluster", frame[0] + 19, frame[1] + 17, 22); s.nm(frame[0] + 35, frame[1] + 22, "Cluster", "start"); s.end()
    s.group("plane"); s.box(*cp, "zb cpl", 11); s.tile("control-plane", cp[0] + 20, cp[1] + 19, 24); s.nm(cp[0] + 37, cp[1] + 24, "Control plane", "start")
    for (n, t), (x, y) in zip((("api", "API server"), ("etcd", "etcd"), ("controller", "Controllers"), ("scheduler", "Scheduler")), cps):
        s.tile(n, x, y, z); s.nm(x, y + z / 2 + 16, t)
    s.end()
    for i, (x, y, nw, nh) in enumerate(nodes):
        s.group("node", f"n{i}"); s.box(x, y, nw, nh, "card nd", 9); s.nm(x + 12, y + 18, f"Node {i + 1}", "start")
        s.out.append("".join(f'<rect x="{x + nw - 92 + k * 20:g}" y="{y + 9:g}" width="16" height="9" rx="2" class="bay"/>' for k in range(3)) + f'<circle cx="{x + nw - 17:g}" cy="{y + 13.5:g}" r="4" class="lamp"/>'); s.end()
        s.group("kubelet", f"n{i}"); s.tile("kubelet", x + ku[0], y + ku[1], z); s.nm(x + ku[0], y + ku[1] + z / 2 + 16, "kubelet"); s.end()
    for name, n, i in PODS:
        s.pod(nodes[n][0] + spot[0] + i * spot[2], nodes[n][1] + spot[1], *pod, name, u, f"n{n}" + (" p0" if name == PODS[0][0] else ""))
    p, k = (nodes[0][0] + spot[0], nodes[0][1] + spot[1]), (nodes[0][0] + ku[0], nodes[0][1] + ku[1])
    views = {"cluster": [0, 0, w, h], "node": list(nodes[0]), "kubelet": [k[0] - z * 1.5, k[1] - z * 1.2, z * 3, z * 2.7], "pod": [*p, *pod], "container": [p[0] + 9 * u, p[1] + 36 * u, pod[0] - 18 * u, pod[1] - 51 * u], "plane": [cp[0], cp[1], cp[2], min(cp[3], 270)]}
    return {"svg": s.svg(), "views": {a: [round(q, 1) for q in v] for a, v in views.items()}}


wide = draw(700, 372, (4, 4, 692, 364), (16, 40, 178, 316), ((60, 122), (150, 122), (60, 246), (150, 246)), 46, ((206, 40, 478, 152), (206, 204, 478, 152)), (50, 72), (104, 32, 124), (114, 108), 1.0, 0)
phone = draw(340, 560, (3, 3, 334, 554), (12, 36, 316, 124), ((52, 102), (130, 102), (208, 102), (286, 102)), 42, ((12, 170, 316, 184), (12, 364, 316, 184)), (42, 88), (84, 40, 118), (110, 132), 1.0, 0)
ZOOM = {
    "title": "Go into the cluster",
    "lead": "Press a name, or a thing in the picture. The picture goes there and tells you what it is.",
    "wide": wide, "phone": phone,
    "stops": [
        {"id": "cluster", "icon": "cluster", "name": "Cluster", "text": "A **cluster** is a group of servers that works like one large computer. You give your plan to the cluster, and not to one server. The cluster chooses the server.", "cmd": "kubectl cluster-info"},
        {"id": "node", "icon": "node", "name": "Node", "text": "A **node** is one server of the cluster: your own machine, or a rented one in a cloud. It gives your apps a processor, memory and a network. In kind, a node is a container that plays a server.", "cmd": "kubectl get nodes"},
        {"id": "kubelet", "icon": "kubelet", "name": "kubelet", "text": "The **kubelet** is a small program on each node. It asks the API server which Pods its node must run, starts them, and reports back. Without a kubelet, the cluster cannot use the server.", "cmd": "docker exec devops-worker pgrep -a kubelet"},
        {"id": "pod", "icon": "pod", "name": "Pod", "text": "A **Pod** is a thin box around your container, with a name and a network address of its own. One Pod is one copy of your app. A lost Pod is not repaired: a new one comes, with a new name.", "cmd": "kubectl get pods -o wide"},
        {"id": "container", "icon": "container", "name": "Container", "text": "A **container** is your program, packed with the files and the settings that it needs. It starts from an image, and it runs in a Pod.", "cmd": "docker exec devops-worker crictl ps"},
        {"id": "plane", "icon": "control-plane", "name": "Control plane", "text": "The **control plane** decides. It has four main programs: the API server is the door, etcd keeps the plan, the controllers compare plan and facts, and the scheduler picks a node.", "cmd": "kubectl get pods -n kube-system"},
    ],
    "caption": "Go from the outside to the inside: the cluster holds nodes, a node holds Pods, a Pod holds a container, and the container holds your app.",
}
for q in ZOOM["stops"]:      # the sign on the button of the stop
    t = tiles()[q["icon"]]; g = "".join(f'<linearGradient id="zi{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for i, (a, b) in t["defs"].items())
    q["sign"] = f'<svg viewBox="-12 -12 24 24" aria-hidden="true"><g class="known"><defs>{g}</defs>' + re.sub(r"url\(#", "url(#zi", t["svg"].replace('class="own" ', "")) + "</g></svg>"
if __name__ == "__main__":
    print(len(wide["svg"]), len(phone["svg"]), wide["views"])
