"""signmap.py: figures with the known signs of the films (videos/films/signs/tiles.cjs), for the map of a system on a page.

    from signmap import Map
    m = Map(700, 330, "What a screen reader says", signs="database server log lock lock-open")
    m.tile("database", 180, 34, 30, "wallets")        # the middle, the size, a name below it
    m.way("M200 80H290", (298, 80), 0)                 # an arrow: its path, its tip, the angle of the head
Each drawing has its own ids for the colours, because a hidden drawing (the phone one on a wide screen) gives no colours to the other one."""
import functools, json, pathlib, re, subprocess
from fig2 import Svg

R = pathlib.Path(__file__).resolve().parents[2]


@functools.cache
def signs(names):
    out = subprocess.run(["node", str(R / "videos/films/signs/tiles.cjs"), "-", ",".join(names.split())], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


class Map(Svg):
    def __init__(self, w, h, label, signs):
        super().__init__(w, h, label); self.names, self.key, self.defs = signs, f"m{w}", {}

    def tile(self, name, x, y, z, text=None, sub=None, sm=False):
        """One sign, z units wide, with its middle at (x, y)."""
        s = signs(self.names)[name]; inner = re.search(r"</title><defs>(.*?)</defs>(.*)</svg>", s, re.S)
        for g in re.findall(r"<linearGradient id=\"([^\"]+)\".*?</linearGradient>", inner[1], re.S):
            self.defs[g] = re.search(rf'<linearGradient id="{g}".*?</linearGradient>', inner[1], re.S)[0].replace(f'id="{g}"', f'id="{self.key}{g}"')
        body = re.sub(r"url\(#([^)]+)\)", rf"url(#{self.key}\1)", inner[2])
        self.out.append(f'<g class="known" transform="translate({x:g} {y:g}) scale({z / 24:g})">{body}</g>')
        if text: self.text(x, y + z / 2 + 17, text, "lbl sm" if sm else "lbl")
        if sub: self.text(x, y + z / 2 + 33, sub, "cap sm mute")

    def way(self, d, tip=None, a=0, cls="ln"):
        self.out.append(f'<path class="{cls}" d="{d}"/>')
        if tip: self.out.append(f'<path class="ah" transform="translate({tip[0]:g} {tip[1]:g}) rotate({a})" d="M0 0L-9 4L-9 -4Z"/>')

    def svg(self):
        s = super().svg(); i = s.index(">") + 1
        return s[:i] + f'<defs class="known">{"".join(self.defs.values())}</defs>' + s[i:]
