"""The map of lesson d38: all parts of a cluster in one picture, with the same signs as step 9 of the film.

Claim: ask, decide, work. Kind: a system map with three fields, flat, because the fields are parts of a whole and not places in a room.
It shows two programs that the film leaves out: containerd and the full set of programs on each node. Icons: tools/icons (videos/story/known.js)."""
import functools, json, pathlib, re, subprocess
from fig2 import Svg, figure

R = pathlib.Path(__file__).resolve().parents[2]
NAMES = "person shell api etcd controller scheduler kubelet k-proxy container pod phone image control-plane cluster bookshop node".split()


@functools.cache
def tiles():
    out = subprocess.run(["node", str(R / "tools/icons/tiles.cjs"), str(R.parent / "videos/story/known.js"), ",".join(NAMES)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


class Map(Svg):
    """The figure kit with tiles, curved arrows and one set of colours for each drawing (its own ids, because a hidden drawing gives no colours to the other one)."""
    def __init__(self, w, h, label):
        super().__init__(w, h, label); self.key, self.defs, self.sq = f"m{w}", {}, None

    def tile(self, name, x, y, z, text=None, sub=None, sm=False):
        t = tiles()[name]; svg = t["svg"]; sq = re.search(r'<path d="(M12\.00[^"]+)"', svg).group(1); self.sq = self.sq or sq
        svg = svg.replace(f'<path d="{sq}"', f'<use href="#{self.key}sq"')
        for i, c in t["defs"].items():
            self.defs[i] = c; svg = svg.replace(f"url(#{i})", f"url(#{self.key}{i})")
        svg = svg.replace('class="own" ', ""); self.out.append(f'<g class="known" transform="translate({x:g} {y:g}) scale({z / 24:g})">{svg}</g>')
        if text:
            self.text(x, y + z / 2 + 17, text, "lbl sm" if sm else "lbl")
        if sub:
            self.text(x, y + z / 2 + 33, sub, "cap sm mute")

    def way(self, d, tip, a, green=False):
        c = " go" if green else ""; self.out.append(f'<path class="ln{c}" d="{d}"/>')
        if tip:
            x, y = tip; self.out.append(f'<path class="ah" transform="translate({x:g} {y:g}) rotate({a})" d="M0 0L-9 4L-9 -4Z"/>'.replace('"ah"', f'"ah{c}"'))

    def field(self, x, y, w, h, hue, n, word):
        self.rect(x, y, w, h, f"card fld {hue}")
        self.text(x + 14, y + 24, f"{n}  {word}", "lbl", "start")

    def node(self, x, y, w, h, name, at=12):
        self.rect(x, y, w, h, "card nd")
        self.text(x + at, y + 19, name, "lbl sm", "start")
        self.out.append("".join(f'<rect x="{x + w - 92 + i * 20:g}" y="{y + 9:g}" width="16" height="9" rx="2" class="bay"/>' for i in range(3)) + f'<circle cx="{x + w - 17:g}" cy="{y + 13.5:g}" r="4" class="lamp"/>')

    def svg(self):
        g = "".join(f'<linearGradient id="{self.key}{i}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>' for i, (a, b) in self.defs.items())
        s = super().svg(); i = s.index(">") + 1
        return s[:i] + f'<defs class="known"><path id="{self.key}sq" d="{self.sq}"/>{g}</defs>' + s[i:]


SAY = ("A map of a cluster in three fields. Ask: you and the command kubectl. Decide: the control plane with the API server, etcd, the controllers and the scheduler. Work: two nodes, each with a kubelet, "
       "kube-proxy, containerd and a Pod. kubectl, the controllers, the scheduler and the kubelets call the API server, and only the API server uses etcd. containerd gets the image. The requests of the customers go to "
       "kube-proxy and a Pod, and not through the control plane.")
SLOTS = (("kubelet", "kubelet"), ("k-proxy", "kube-proxy"), ("container", "containerd"), ("pod", "Pod"))


def wide():
    s = Map(700, 436, SAY)
    s.field(4, 6, 108, 330, "f1", 1, "Ask"); s.field(122, 6, 260, 330, "f2", 2, "Decide"); s.field(392, 6, 304, 330, "f3", 3, "Work")
    s.text(368, 30, "Control plane", "cap sm", "end")
    s.tile("person", 58, 84, 42, "You"); s.tile("shell", 58, 208, 42, "kubectl", "your order"); s.way("M58 130V174", (58, 183), 90)
    for n, y in ((1, 42), (2, 190)):
        s.node(402, y, 284, 136, f"Node {n}")
        for i, (k, t) in enumerate(SLOTS):
            s.tile(k, (434, 502, 582, 648)[i], y + 70, 40, t, sm=True)
    # who calls whom: each arrow ends at the API server
    s.way("M81 208C130 208 120 118 165 118", (175, 118), 0)
    s.way("M302 92C270 92 268 100 243 100", (234, 100), 180); s.way("M302 262C258 262 284 136 243 136", (234, 136), 180)
    s.way("M412 112C388 112 402 190 368 190H330C276 190 290 118 243 118", (234, 118), 180); s.way("M412 260C388 260 402 190 368 190", None, 0)
    s.tile("api", 204, 116, 50, "API server"); s.card(151, 166, 106, 23, "the one door", "acc", "cap sm"); s.way("M204 194V226", (204, 235), 90)
    s.tile("etcd", 204, 260, 44, "etcd", "keeps the plan"); s.tile("controller", 326, 92, 44, "Controllers", "compare"); s.tile("scheduler", 326, 262, 44, "Scheduler", "picks a node")
    # below the control plane: the customers, and the image
    s.tile("phone", 58, 382, 42, "Customers"); s.way("M84 382H474C494 382 502 374 502 354V341", (502, 331), -90, True); s.text(282, 374, "requests to the shop", "cap sm")
    s.tile("image", 582, 382, 42, "Image"); s.way("M582 357V341", (582, 331), -90)
    return s.svg()


def phone():
    s = Map(340, 812, SAY)
    s.field(4, 6, 332, 104, "f1", 1, "Ask"); s.field(4, 120, 332, 308, "f2", 2, "Decide"); s.field(4, 438, 332, 272, "f3", 3, "Work")
    s.text(322, 144, "Control plane", "cap sm", "end")
    s.tile("person", 90, 56, 40, "You"); s.tile("shell", 170, 56, 40, "kubectl"); s.way("M114 56H138", (146, 56), 0)
    X = (50, 120, 200, 276)
    for n, y in ((1, 474), (2, 590)):
        s.node(12, y, 316, 110, f"Node {n}", 112)
        for i, (k, t) in enumerate(SLOTS):
            s.tile(k, X[i], y + 54, 38, t, sm=True)
    s.way("M170 98V142", (170, 151), 90)
    s.way("M54 316C54 230 84 178 131 178", (141, 178), 0); s.way("M286 316C286 230 256 178 209 178", (199, 178), 180)
    s.way("M50 506C50 482 112 488 112 454V246C112 214 118 194 131 194", (141, 193), 0); s.way("M31 644C22 644 21 636 21 624V516C21 500 34 500 50 499", None, 0)
    s.tile("api", 170, 180, 50, "API server"); s.card(117, 230, 106, 23, "the one door", "acc", "cap sm"); s.way("M170 258V304", (170, 313), 90)
    s.tile("etcd", 176, 338, 44, "etcd", "keeps the plan"); s.tile("controller", 54, 338, 44, "Controllers", "compare"); s.tile("scheduler", 286, 338, 44, "Scheduler", "picks a node")
    s.tile("phone", 120, 764, 40, "Customers"); s.way("M120 740V714", (120, 703), -90, True); s.tile("image", 200, 764, 40, "Image"); s.way("M200 740V714", (200, 703), -90)
    return s.svg()


F3 = figure("Ask, decide, work: the full cluster", "An arrow starts at the one who calls. In the control plane, each arrow goes through the API server.", wide(), phone(),
            "The green way of the customers does not use the control plane. We stopped the API server on the test Mac, and the shop answered 5 of 5 requests.")
if __name__ == "__main__":
    print({k: len(v) for k, v in F3.items()})
