"""Official SVG icons -> small, safe drawing strings.
   python3 -I iconpack.py <folder with the svg files> <out.json>
Keeps only g, path, circle, ellipse, rect and polygon with their geometry, transform, fill and stroke. Everything else goes: metadata, ids, styles, text, scripts."""
import json, pathlib, re, sys
import xml.etree.ElementTree as ET

SRC, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
GEO = {"path": ["d"], "circle": ["cx", "cy", "r"], "ellipse": ["cx", "cy", "rx", "ry"], "rect": ["x", "y", "width", "height", "rx", "ry"], "polygon": ["points"], "g": []}
PAINT = ["fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "fill-rule", "opacity", "fill-opacity", "stroke-opacity", "stroke-miterlimit", "stroke-dasharray"]
num = lambda s: re.sub(r"-?\d*\.\d+(?:e-?\d+)?", lambda m: ("%.3f" % float(m.group(0))).rstrip("0").rstrip(".") or "0", s)


def walk(e, texts):
    tag = e.tag.split("}")[-1]
    if tag == "text":
        texts.append("".join(e.itertext()).strip())
        return ""
    if tag not in GEO:
        return ""
    a = {k: v for k, v in e.attrib.items()}
    st = dict(p.split(":", 1) for p in a.get("style", "").split(";") if ":" in p)
    st = {k.strip(): v.strip() for k, v in st.items()}
    if st.get("display") == "none":
        return ""
    out = [f'{k}="{num(a[k])}"' for k in GEO[tag] if k in a]
    if "transform" in a:
        out.append(f'transform="{num(a["transform"])}"')
    for k in PAINT:
        v = st.get(k, a.get(k))
        if v is None or (k.startswith("stroke") and st.get("stroke", a.get("stroke")) in (None, "none") and k != "stroke") or (k in ("opacity", "fill-opacity", "stroke-opacity") and float(v) == 1) or (k == "stroke" and v == "none") or (k == "stroke-dasharray" and v == "none"):
            continue
        assert re.fullmatch(r"[#\w.,()\s%-]+", v) and "url" not in v, (k, v)
        out.append(f'{k}="{num(v)}"')
    kids = "".join(walk(c, texts) for c in e)
    if tag == "g" and not kids:
        return ""
    return f"<{tag}{' ' if out else ''}{' '.join(out)}" + (f">{kids}</{tag}>" if tag == "g" else "/>")


res = {}
for f in sorted(SRC.rglob("*.svg")):
    root, texts = ET.parse(f).getroot(), []
    body = "".join(walk(c, texts) for c in root)
    if f.name == "etcd.svg" and f.parent.name == "cncf":      # its colour stands in a style sheet
        body = f'<g fill="#419eda">{body}</g>'
    res[f"{f.parent.name}/{f.stem}"] = {"box": [round(float(x), 3) for x in root.get("viewBox").replace(",", " ").split()], "svg": body, "text": texts}
OUT.write_text(json.dumps(res))
print(len(res), "icons,", sum(len(v["svg"]) for v in res.values()) // 1024, "KB;", {k: v["text"] for k, v in res.items() if v["text"]})
