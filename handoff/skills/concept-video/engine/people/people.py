"""New drawn people, with the Higgsfield CLI (the user's own plan; never buy credits). Each picture costs about 2 credits, so say the number before you start.

  people.py DIR sheet NAME "who"             one person, four whole figures: stands, reads the phone, worried, hands on a keyboard
  people.py DIR group NAME "1: ... 2: ..."   up to four different people without a name (a bank, a kitchen). NAME@left when they look to the left
  people.py DIR place KEY NAME "place" left|right     the person of the sheet NAME in a place, for an opening -> KEY-1. The other side of the page is empty
  people.py DIR worried KEY "she ..."        an edit of KEY-1: only the face and one hand change -> KEY-2
  people.py DIR blinkview KEY                a large detail of the face, to measure the eyes for KIT.ink.lids
  people.py credits

DIR is the folder of the people: assets/people of the plugin, or the folder "people" of cv.json. The pictures as they come lie in DIR/raw: do not put that folder into git."""
import json, os, pathlib, re, subprocess, sys
E = pathlib.Path(__file__).resolve().parent; HOME_SET = E.parents[1] / "assets/people"
HAND = "MEDIUM: a hand-drawn editorial illustration for a serious magazine, by the same hand as the reference picture: thin precise ink line of one even weight, flat areas of muted colour, one single layer of soft shadow, a little fine hatching, light paper grain, small natural eyes, true adult proportions, carefully drawn hands. Clearly drawn, not a photograph, not 3D, never a cartoon. "
OTHER = "The reference shows ONLY the drawing style. Draw a different, invented adult with a different face. "
FOUR = "FOUR full-body drawings of this SAME person side by side in one row, from head to shoes, all at the same size, all feet on the same invisible line, wide empty gaps, nothing overlaps, seen from slightly above, turned three quarters to the right. 1: stands relaxed, arms at the sides, friendly calm face. 2: stands and reads a plain dark smartphone held at chest height. 3: stands and thinks, worried, one hand at the chin, the other arm across the body. 4: stands with both forearms stretched forward at waist height, hands open and flat as on a keyboard, looks down at the hands. "
CLEAR = "Transparent background. No furniture, no floor, no shadow on the ground, no text, no letters, no numbers, no logo, no brand mark."
PAL = "COLOURS of the place: only white, very pale cool blue, soft slate blue, a little navy, and very light cool oak. No orange, no pink, no violet, no yellow, no green walls. The place is pale and quiet, about a third of the strength of the person, so that the person stands out. Natural skin. "
END = " Only this one person. No text, no letters, no numbers, no logo, no brand mark; every paper and screen is blank."


def order(out, prompt, ref, *more):
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["higgsfield", "generate", "create", "gpt_image_2_6", "--prompt", prompt, "--image", str(ref), "--aspect_ratio", "16:9", "--resolution", "2k", "--quality", "high", "--output_format", "png", *more, "--wait", "--json"], capture_output=True, text=True)
    try: j = json.loads(r.stdout); j = j[0] if isinstance(j, list) else j; url = j["result_url"]
    except Exception: sys.exit("no picture: " + (r.stderr or r.stdout)[-400:])
    subprocess.run(["curl", "-sSfL", "--max-time", "120", "-o", str(out), url], check=True); return out


def cut(*a): subprocess.run(["node", str(E / "cut.cjs"), *map(str, a)], check=True, env={**os.environ, "NODE_PATH": os.environ.get("NODE_PATH") or os.path.expanduser("~/.cache/explainer-video/node_modules")})


def raw(d, name):
    for x in (d, HOME_SET):
        for p in (x / f"raw/{name}.png", x / f"places/{name}.webp", x / f"{name}-1.webp"):
            if p.exists(): return p
    sys.exit(f"no picture of {name}")


def credits(): print(re.sub(r"\S+@\S+", "<account>", subprocess.run(["higgsfield", "account", "status"], capture_output=True, text=True).stdout.strip()))


if __name__ == "__main__":
    if len(sys.argv) < 3: (credits() if sys.argv[1:] == ["credits"] else print(__doc__)); sys.exit()
    d, what, name, *a = sys.argv[1:]; d = pathlib.Path(d).resolve()
    if what == "sheet": cut(d, order(d / f"raw/{name}.png", HAND + OTHER + a[0] + " " + FOUR + CLEAR, HOME_SET / "places/zoe-office-1.webp", "--background", "transparent"))
    elif what == "group": cut(d, order(d / f"raw/{name}.png", HAND + OTHER + "Different invented adults, full body from head to shoes, side by side with wide empty gaps, same scale, feet on the same invisible line, seen from slightly above, turned three quarters to the " + ("LEFT" if name.endswith("@left") else "RIGHT") + ". " + a[1 - 1] + " " + CLEAR, HOME_SET / "places/zoe-office-1.webp", "--background", "transparent"))
    elif what == "place":
        who, where, side = a; o = "RIGHT" if side == "left" else "LEFT"
        cut(d, "--place", order(d / f"raw/{name}-1.png", f"The reference shows one person. Draw this SAME person: same face, hair, skin and clothes. {HAND}{PAL}SCENE, wide 16:9 picture: the person is in the {side.upper()} 38 percent of the picture, turned three quarters to the {o.lower()}, large, the top of the head at one eighth of the picture height, calm friendly face. {where} The {o} 60 percent of the picture is empty, pure white (#FFFFFF); the place fades out softly and completely into it." + END, raw(d, who)))
    elif what == "worried":
        cut(d, "--place", order(d / f"raw/{name}-2.png", "Edit the reference picture. Keep everything exactly as it is: drawing style, place, colours, light, framing, clothes, position and size of the person, and the empty white space. Change only this: " + a[0] + " Subtle, adult, not dramatic." + END, raw(d, f"{name}-1")))
    elif what == "blinkview": print("Cut the face out of", raw(d, f"{name}-1"), "with ffmpeg (crop, then scale=...:flags=neighbor), four times as large, and measure the eyes there. The example opening-drawn/office.js has the numbers of Zoe.")
    else: sys.exit(__doc__)
    if what != "blinkview": credits()
