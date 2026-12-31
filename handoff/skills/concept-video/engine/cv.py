#!/usr/bin/env python3
"""Concept video, one command for all steps.   python3 cv.py FOLDER STAGE [STAGE ...]

FOLDER holds the source of one video: story.json (the storyboard and the words), scenes*.js (the pictures), and maybe
parts*.js (drawings and layouts that only this video uses).

  new        make FOLDER with a story.json, scenes, signs and commands.txt to fill in: a small example that runs
  text       check the words and write STORYBOARD.md (length, long sentences, words that the voice reads badly)
  takes      give each step the old take that has its words, also when the step moved (voice does this first)
  voice      record the voice, one take for each step, and cut it into sentences
  time       set the pace, find the time of each word, build the deck, add a pause where a picture needs it
  words      the time of each word while the pictures are still being drawn (time does the same and also looks into the pictures)
  build      build the deck again after a change in the pictures
  people     style 2: who of the fixed set plays each person without a name, and who has no drawing
  look A,B   stills of "step.sentence", for example  look 2.1,2.4  or  look 3  or  look all   -> look.png
  motion S,FROM,TO[,FPS]   frames of step S between two times in seconds, on the clock of the film, without a render   -> motion.png
  pdf        the storyboard as a PDF: the last state of each step and its words, before any voice   -> storyboard.pdf
  check      errors, objects that come late, overlaps, small text, the frame edge, labels on the edge of a room
  empty      cards that stand empty for more than 6 seconds (before the render)
  slides [N,N]   every slide with its sentence, on the clock of the film; three pictures for each sentence of the everyday story   -> slides-1.jpg ...
  signs      signs.txt -> parts-cues.js: red, green and blue signs on the things that the voice explains   -> signs-1.jpg (references/signs.md)
  read [open]    the film as text: what comes, lights up and moves in each sentence; open = only the sentences to look at first
  panel      the opening from its panel to its end, 16 pictures   -> panel.png
  scan       tilted things, large yellow areas, signs on letters or around nothing, texts at an edge, blocks over a title, course numbers in the picture
  record     closes the check of a film: seven lines and the fingerprint of the film. With "records" in cv.json there is no render without it (references/check.md)
  render [N,N]   the clean video (captions stay in the .vtt file); with step numbers, only those steps again
  keep [N,N]     the steps that did not change, taken out of the finished film with no new compression, so that render N,N films only the others
  review [N,N]   the same, with the captions in the picture, to send to a person
  frames     a sheet of frames of the finished video, one for each 4 seconds
  listen     the finished sound against the words: missing words, pauses, levels
  mix        a new score or a new balance under the ready pictures and the ready voice, no new pictures: one minute
  publish    MP4 under the size limit, .vtt, poster and .json into the folder "publish" of cv.json
  poster     only the thumbnail: the end of the opening, with the name of the topic
  objects    a sheet of all 3D objects with their names -> objects.png
  doctor     what this computer has, and what is missing;   setup   install what is missing (it downloads: ask first)

Settings: cv.json in FOLDER or in a folder above it, then ~/.config/concept-video/cv.json. See references/setup.md."""
import fcntl, glob, hashlib, html, itertools, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor

E = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(E)); import zshcolor
LEAD, GAP, TAIL = .8, .7, 1.4      # seconds: before the first sentence of a step, between sentences, after the last one. The same as in video/render.mjs
HOME = pathlib.Path.home(); CACHE = HOME / ".cache/concept-video"
BASE = {"pace": 199.2, "slowest": .789, "fastest": 1.053, "voice": "algieba", "work": "", "publish": "", "limit_mb": 48, "jobs": 6, "fps": 30, "locks": str(CACHE),
        "python": {"voice": str(CACHE / "venv/bin/python"), "hear": str(CACHE / "venv/bin/python"), "score": str(CACHE / "venv/bin/python")},
        "node_modules": str(CACHE / "node_modules"), "refs": "", "records": "", "course": "", "shared": [], "avoid": "", "say": {}, "font": "Google Sans Flex", "weight": "mix", "hand": "Hanken Grotesk", "mono": "Maple Mono Normal", "score": "soft marimba", "straight": True, "style": 1, "terminal": "homebrew", "people": "", "tone": "deep", "page": "#FFFFFF"}
WARM = "#FBFAF7"      # the page colour that is written in the drawings; build() puts the real one in its place
# the weights of a font that Google Fonts has only in fixed steps; all others come as one range
STEPS_OF = {"Livvic": "400;500;600;700"}
# fonts that Google Fonts does not have. Open Runde is free (OFL 1.1) and comes from a pinned address. The two Apple fonts come from this Mac, for a private try only: their license permits only mock-ups of apps
# for Apple systems, so do not publish a film or a page with them, and never copy a font file into a repo
RUNDE = "https://cdn.jsdelivr.net/gh/lauridskern/open-runde@v1.0.1/src/web/OpenRunde-"
INTER = "https://fonts.gstatic.com/s/inter/v21/"      # Inter (OFL 1.1), one file for each weight, with all signs. The owner chose it for his films on 2026-12-25; Open Runde is drawn from it, so both fit the same layout
LOCAL = {"Inter": {"100 474": INTER + "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuLyfMZg.ttf", "475 599": INTER + "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuI6fMZg.ttf", "600 679": INTER + "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuGKYMZg.ttf", "680 900": INTER + "UcCO3FwrK3iLTeHuS_nVMrMxCp50SjIw2boKoduKmMEVuFuYMZg.ttf"},
         "Open Runde": {"100 474": RUNDE + "Regular.woff2", "475 599": RUNDE + "Medium.woff2", "600 679": RUNDE + "Semibold.woff2", "680 900": RUNDE + "Bold.woff2"},
         "Google Sans Flex": dict(zip(("100 474", "475 599", "600 679", "680 900"), ["https://fonts.gstatic.com/s/googlesansflex/v28/t5s6IQcYNIWbFgDgAAzZ34auoVyXkJCOvoOmPWNbN5hF8Ju1x5Vwd0N3l9sIcwowNJwGpVd4AZzz0v6lJ4qFXNZhGjLvDSkV4USKMo6qQzwliVdHAy8Bzg.ttf", "https://fonts.gstatic.com/s/googlesansflex/v28/t5s6IQcYNIWbFgDgAAzZ34auoVyXkJCOvoOmPWNbN5hF8Ju1x5Vwd0N3l9sIcwowNJwGpVd4AZzz0v6lJ4qFXNZhGjLvDSkV4USKMo6qQzwliVdHMS8Bzg.ttf", "https://fonts.gstatic.com/s/googlesansflex/v28/t5s6IQcYNIWbFgDgAAzZ34auoVyXkJCOvoOmPWNbN5hF8Ju1x5Vwd0N3l9sIcwowNJwGpVd4AZzz0v6lJ4qFXNZhGjLvDSkV4USKMo6qQzwliVdH3SgBzg.ttf", "https://fonts.gstatic.com/s/googlesansflex/v28/t5s6IQcYNIWbFgDgAAzZ34auoVyXkJCOvoOmPWNbN5hF8Ju1x5Vwd0N3l9sIcwowNJwGpVd4AZzz0v6lJ4qFXNZhGjLvDSkV4USKMo6qQzwliVdH5CgBzg.ttf"])),
         "SF Pro": {"100 900": "SF-Pro.ttf"}, "SF Pro Rounded": {"100 474": "SF-Pro-Rounded-Regular.otf", "475 599": "SF-Pro-Rounded-Medium.otf", "600 679": "SF-Pro-Rounded-Semibold.otf", "680 900": "SF-Pro-Rounded-Bold.otf"}}
# the hand-drawn font of the opening (KIT.scr, only until the hero title), with its three weights and its size next to the normal font. All are free (OFL 1.1). "hand" in cv.json, or CV_HAND for one try
HANDS = {"Hanken Grotesk": ((400, 500, 600), 1.03, ["https://fonts.gstatic.com/s/hankengrotesk/v12/ieVq2YZDLWuGJpnzaiwFXS9tYvBRzyFLlZg_f_Ncs2Za4Q.ttf", "https://fonts.gstatic.com/s/hankengrotesk/v12/ieVq2YZDLWuGJpnzaiwFXS9tYvBRzyFLlZg_f_NcgWZa4Q.ttf", "https://fonts.gstatic.com/s/hankengrotesk/v12/ieVq2YZDLWuGJpnzaiwFXS9tYvBRzyFLlZg_f_NcbWFa4Q.ttf"]),      # the panel since 26 December 2026 (owner: "I think I like Hanken Grotesk. Stick with that")
         "Kanchenjunga": ((400, 500, 600), 1.0, ["https://fonts.gstatic.com/s/kanchenjunga/v2/RWmPoKKd5fUmrILiWsjCI6TiqQ.ttf", "https://fonts.gstatic.com/s/kanchenjunga/v2/RWmQoKKd5fUmrILiWsjCI6TaXaIiDA.ttf", "https://fonts.gstatic.com/s/kanchenjunga/v2/RWmQoKKd5fUmrILiWsjCI6TacaUiDA.ttf"]),
         "Livvic": ((500, 600, 700), 1.05, ["https://fonts.gstatic.com/s/livvic/v15/rnCq-x1S2hzjrlffm8Aesg.ttf", "https://fonts.gstatic.com/s/livvic/v15/rnCq-x1S2hzjrlfft8cesg.ttf", "https://fonts.gstatic.com/s/livvic/v15/rnCq-x1S2hzjrlff08Yesg.ttf"]),
         "Playpen Sans": ((400, 500, 600), .95, ["https://fonts.gstatic.com/s/playpensans/v22/dg43_pj1p6gXP0gzAZgm4c8XQArSU7ACQSn4IvRhunQ.ttf", "https://fonts.gstatic.com/s/playpensans/v22/dg43_pj1p6gXP0gzAZgm4c8XQArSU7ACQSn4IsZhunQ.ttf", "https://fonts.gstatic.com/s/playpensans/v22/dg43_pj1p6gXP0gzAZgm4c8XQArSU7ACQSn4IipmunQ.ttf"])}
TITLE = {"Google Sans Flex": "https://fonts.gstatic.com/s/googlesansflex/v28/t5svIQcYNIWbFgDgAAzZ34auoVyXkJCOvoOmPWNbN5hF8Ju1x5Vwd0N3l9sIcwowNJwGpVd4AZzz0v6lJ4qFXNZhGjLvDSkV4W6GGn9Q3I8i.woff2"}      # the same font with all weights between 400 and 700, for the titles: a little lighter than semibold (owner, 25 December: "The title on each page can be little less bold and little bigger", "The hero title also can be slightly less bold")
MONO = {"Maple Mono Normal": ["fonts/MapleMonoNormal.ttf"],      # terminal and code since 27 December 2026 (owner: "Use Maple Mono Normal, signs joined"): one file of the engine with all weights (OFL 1.1)
        "DM Mono": ["https://fonts.gstatic.com/s/dmmono/v16/aFTU7PB1QTsUX8KYhh0.ttf", "https://fonts.gstatic.com/s/dmmono/v16/aFTR7PB1QTsUX8KYvumzIYQ.ttf"],      # terminal and code since 26 December 2026 (owner: "use DM Mono font"); the letters are as wide as those of Google Sans Code
        "Google Sans Code": ["https://fonts.gstatic.com/s/googlesanscode/v22/pxihyogzv91QhV44Z_GQBHsGf5PuckJMZfIVTPZaiXEp_ht12EVEHsN1sCQNQGTVsw.ttf", "https://fonts.gstatic.com/s/googlesanscode/v22/pxihyogzv91QhV44Z_GQBHsGf5PuckJMZfIVTPZaiXEp_ht12EVEHsN1sCQNlWPVsw.ttf"]}      # "mono" in cv.json: another font for code. The pages say JetBrains Mono, so it takes this name
JOINED = {"Maple Mono Normal"}
# the score that is mixed into a film ("score" in cv.json). A TV plays only the film, so the score that most people hear must be in it (owner, 27 December 2026: on his TV came only the score, or only the voice). id: its name in the menu of the player; gain in dB
SCORES = {"soft marimba": {"id": "marimba-ai2", "file": "audio/soft-marimba-ai2.mp3", "from": 0.5, "loop": 122.72746, "gain": -10.0}}
# a page without warm paper: the few warm greys of the style become cool ones, or they look dirty next to white
COOL = {"#E1DED7": "#E3E7EF", "#E3E0D9": "#DFE4ED", "#F0EDE6": "#EFF2F7", "#F4F1EB": "#F5F7FA", "stroke:#D5D9E2": "stroke:#C9D1DF"}
# "tone": "bright" (owner, 2026-12-25: "reduce the muteness of the colors ... a little more brighter, including the text and the dialog boxes"). The files are written in the calm tones; this table gives each one its bright tone when the page is built.
# "calm" gives the old ones. Not in it: people, isometric objects (they get a little more colour from BRIGHT_CSS), logos, terminals, code
BRIGHT = dict(q.split(":") for q in """
76A7F0:62A6FF 5B91E6:3A88F7 4680DB:1D70EA 3767B8:1656C2 8FB0EA:7DB0FF 2C4273:1D4FA3 9DB0CF:7C9FDB A9B5CD:9DB9EE 8793AC:7A96CF 8DA3C4:6C9DE8 97B0DC:7FA9EE BFD0EE:B9D3FF A3BFEE:93BEFF 7899D6:5A92EC A9B8D2:9FBAEC 8597B8:7496D6 5E86B0:3D8ADB 6E86AB:4F86D1
1F2A44:0F1B38 111A2E:0A1329 141E36:0A1531 1B2438:0F1932 36425C:23345E 33405E:23345E 5D6A84:44557C 66728C:4A5C86 46536E:33466F 5A6884:43557F 8792A8:6A7CA8 465069:34456E
5C8A67:1C8F4E 4C7A57:167A40 7CC29A:5CD394 4F9E73:22A560 7FA487:43BB7A 7FA287:43BB7A 8FCBA8:74DCA4 5FAE84:33B572 87BFA2:4FB985 93AB90:55C088
A06353:CF4A30 8E4636:BC371F DB836D:EE8268 CF6D57:E1674D C15E4A:D34F35 A14B3A:A93E28 C07F6E:E07A60 E39A86:F49A82 CC705B:DD6147 C79C8C:E9947D C48C7D:E5876D
84749B:8860D0 A394B8:A47FE6 BBA7DB:A183E0 5E9698:2B9FA6 47787B:18808A 72824E:76964C 8E9F66:8CAE68
E3EFE3:D5F1E0 EAF1E8:E0F4E9 F6E9E3:FFE4DA F6E9E4:FFE4DA F4E2DD:FFDDD2 FBE4DC:FFDDD1 E3EAF6:D5E6FF DCE8FC:CDE1FF DCE5F2:C9DAF4 DCE5F4:CFE1FF D3DEEE:B9CEF0 E3EAF4:D3E1F6 C3CAD8:B3C6E9 C9D3E6:B9CDF0 E9E2F1:EADDFF E2DAEA:E3D3FF CCE0E0:BDEBEC DDE4CB:DFEBCB
EFE7FA:EFE4FF E4D8F5:DFCDFF D8C8EF:CDB4FB F8EFDD:FFF2DC F0E3C8:FCE6C4 E8D7B4:F4D4A4 CDB88E:D3AA6E DCEAFE:D9EAFF C8DCFB:BEDAFF B4CDF6:9DC6FF 8FAFE3:629DEE DDF3E7:DAF3E6 C7E9D6:BCE8D1 B1DDC5:98DAB9 E9EEF6:E6EEFA DCE4F0:D2DFF4 CDD8E8:BACCE9 A9B8CF:8CA6D0
2A2147:261052 3A2F1A:3A270C 1B2C52:0C2857 17382A:0A3A24
""".split())
# "deep" (owner, 2026-12-25, after he saw "bright": "The green and orange for do & dont can be darker, and so is the Apple blue theme. Instead of making it brighter can you make them a little darker from the previous muted setting"):
# the calm tones, about 8 points darker. The texts are near black ("The black text for hero text can be darker and so is most of the other text in black"), a second line is one step lighter. This is the tone of his films
DEEP = {**BRIGHT, **dict(q.split(":") for q in """
76A7F0:4F87DC 5B91E6:3B74CE 4680DB:2A63BE 3767B8:1E4B97 8FB0EA:6D97DD 2C4273:20386E 9DB0CF:7E97C0 A9B5CD:8CA3CB 8793AC:6D82AB 8DA3C4:6A8CC0 97B0DC:7698D2 BFD0EE:A6BFEA A3BFEE:82A8E6 7899D6:5680C8 A9B8D2:90A6CC 8597B8:6A82AE 5E86B0:436F9E 6E86AB:506E9C
5C8A67:3A7850 4C7A57:2C6440 7CC29A:55A97B 4F9E73:328058 7FA487:58946E 7FA287:58946E 8FCBA8:66B589 5FAE84:419469 87BFA2:5FA381 93AB90:6B9A78
C9604A:A8452D C9796A:B8624B D58A78:B8624B D98A77:B8624B A06353:A8452D 8E4636:96341F DB836D:CB6B52 CF6D57:BB553D C15E4A:A84430 A14B3A:833222 C07F6E:B8624B E39A86:D77F67 CC705B:BA5740 C79C8C:B97C68 C48C7D:B76E5B
84749B:6B568C A394B8:8672AA BBA7DB:8F77BE 5E9698:3F7E82 47787B:30666B 72824E:5F7040 8E9F66:7A8E54
E3EFE3:CCE5D5 EAF1E8:D9EADD F6E9E3:F6D6C9 F6E9E4:F6D6C9 F4E2DD:F1CABC FBE4DC:F4CBBC E3EAF6:C9D9F2 DCE8FC:BDD3F5 DCE5F2:C6D5EB DCE5F4:C2D5F1 D3DEEE:B7C9E4 E3EAF4:CFDCEE C3CAD8:AFBDD6 C9D3E6:B3C3DF E9E2F1:DBCDED E2DAEA:D1C0E5 CCE0E0:AFD4D5 DDE4CB:CFDCB7
EFE7FA:DACCF1 E4D8F5:C9B7E7 D8C8EF:B7A2DC F8EFDD:BFE6EA F0E3C8:A2D7DD E8D7B4:85C5CD CDB88E:4F97A1 F5ECDB:D3ECEF C9B07F:4F97A1 DCEAFE:BCD4F9 C8DCFB:A2C2F3 B4CDF6:88AFEB 8FAFE3:5E8BD0 DDF3E7:BEE4CE C7E9D6:A2D5B8 B1DDC5:85C4A1 E9EEF6:D5DEED DCE4F0:C2CFE3 CDD8E8:AEBED7 A9B8CF:8396B7
FBFCFF:F5F7FB F1F5FB:DEE6F2 BCCAE1:9DAFCE F3F7FE:E9EFF9 E3ECFA:CFDCF0 A9BBDA:8CA2C8 FDFEFF:F7F9FC EEF3FB:DBE4F2 B4C4DF:98ACCE F6F9FE:EBF1F9 E9F0FB:D5E0F1 9DB4DC:869FCA F4F7FC:E8EEF7 B4C3DD:98ABCA
E6DEEE:CDBBE8 E9E3D8:C5E3E7 D3E3DA:A6D6BB F0D9D3:EBB9A9 E3E7EF:D3DBE9 EDF1F8:DEE6F2
1F2A44:0A0E17 111A2E:06080F 141E36:040609 1B2438:090D16 36425C:1A2132 33405E:1A2132 5D6A84:37435C 66728C:3E4A65 46536E:28334A 5A6884:36425B 8792A8:56627C 465069:2A3347
C4604A:A8452D B4604F:A8452D A24B37:833222 DDA08F:C67F68 F3B3A5:DE947F 5C8FD6:3B74CE 4F87DE:2A63BE 7FA8E8:4F87DC 8FB2E6:6D97DD 8FB0E3:6D97DD A9BEDC:8CA3CB 7FB894:55A97B 9ED9AE:7CC597
1D2026:000000 3A404C:03060E 4C628F:0F2A60 5F89D8:1D4594 3B424F:1A1D24 2A2147:150B2D 3A2F1A:05252B 1B2C52:07122B 17382A:051D10
""".split())}
TONES = {"bright": BRIGHT, "deep": DEEP}
BRIGHT_CSS = """
.part{filter:invert(1) brightness(1) invert(1) saturate(1.12)}.part.rest{filter:invert(1) brightness(.76) invert(1) saturate(1.12)}.part.rest.keep{filter:invert(1) brightness(1) invert(1) saturate(1.12)}.part.rest.code{filter:invert(1) brightness(.84) invert(1) saturate(1.1)}
.part .part{filter:invert(1) brightness(1) invert(1) saturate(1)}.part.dark,.part.dark.rest.keep{filter:brightness(1)}.part.dark.rest,.part.dark.rest.code{filter:brightness(.9)}.part.lk,.part.lk.rest,.part.lk.rest.keep{filter:none}
"""
# the commands of a film with "terminal": "zsh": the colours of the plugin fast-syntax-highlighting on a dark field. zshcolor.py finds the parts of a command. The other colours of this terminal are in js/term.js
ZSH = {"arg0": "#3FD36B", "precommand": "#3FD36B", "subcommand": "#E9CF5E", "reserved": "#E9CF5E", "quoted": "#E9CF5E", "dollar": "#3CCFE0", "option": "#3CCFE0", "variable": "#87D75F", "globbing": "#5C9DFF", "substitution": "#D392F0", "path": "#D392F0", "dir": '#D392F0" text-decoration="underline', "comment": "#808792"}
SAY = {"AI": "A I", "API": "A P I", "APIs": "A P I s", "LLM": "L L M", "LLMs": "L L Ms", "HTTP": "H T T P", "JSON-RPC": "JSON R P C", "GPU": "G P U", "CPU": "C P U", "URL": "U R L", "SDK": "S D K", "RAG": "rag", "KV": "K V"}
NM = os.environ.get("CV_WORK")     # another work folder, to try something beside the real one


def config(folder):
    c = json.loads(json.dumps(BASE)); found = None
    for d in [folder, *folder.parents]:
        if (d / "cv.json").exists(): found = d / "cv.json"; break
    if not found and (HOME / ".config/concept-video/cv.json").exists(): found = HOME / ".config/concept-video/cv.json"
    if found:
        for k, v in json.loads(found.read_text()).items(): c[k] = {**c.get(k, {}), **v} if isinstance(v, dict) else v
    c["_at"] = found.parent if found else folder
    c["python"] = {k: os.path.expanduser(v) for k, v in c["python"].items()}
    for k in ("node_modules", "locks", "refs"): c[k] = os.path.expanduser(c[k])
    return c


def sh(*a, **k): return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k).stdout
def say(t, words): t = re.sub("[“”]", "", t); return re.sub(r"(?<![A-Za-z0-9-])(" + "|".join(sorted(map(re.escape, words), key=len, reverse=True)) + r")(?![A-Za-z0-9-])", lambda m: words[m.group(1)], t)
def lid(t): return hashlib.sha256(t.encode()).hexdigest()[:12]      # the name of a sentence clip (video/media.mjs)
def seconds(p, s=None): return float(sh("ffprobe", "-v", "error", *(["-select_streams", s, "-show_entries", "stream=duration"] if s else ["-show_entries", "format=duration"]), "-of", "csv=p=0", p))
def clock(t): return f"{int(t // 60)}:{int(t % 60):02d}"


def lock(name, n=1):
    """One of n places. The heavy steps of all sessions on this computer share them, so they never run on top of each other.
    First come, first served: who waits holds a ticket (a file with its own lock), and only the oldest ticket may take a free place. A ticket of a dead process has no lock, and it goes away."""
    d = pathlib.Path(C["locks"]); d.mkdir(parents=True, exist_ok=True); tick = None; mine = ""
    def older():      # does somebody wait longer than I do?
        for t in sorted(d.glob(f"{name}.q-*")):
            if t.name == mine: return False
            try: g = open(t, "r+")
            except FileNotFoundError: continue
            try: fcntl.flock(g, fcntl.LOCK_EX | fcntl.LOCK_NB); t.unlink(missing_ok=True)
            except BlockingIOError: return True
            finally: g.close()
        return False
    while True:
        if not older():
            for i in range(n):
                f = open(d / (f"{name}.lock" if n == 1 else f"{name}-{i + 1}.lock"), "a")
                try: fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError: f.close(); continue
                if tick: (d / mine).unlink(missing_ok=True); tick.close()
                return f
        if not tick:
            print(f"  waiting for {name}", flush=True); mine = f"{name}.q-{time.time():.3f}-{os.getpid()}"
            tick = open(d / mine, "w"); fcntl.flock(tick, fcntl.LOCK_EX)
        time.sleep(3)


def eyes(): return lock("eyes", int(os.environ.get("CV_EYES", 4)))      # look and check: some at a time, or the browsers of many videos stop the computer


def node(*a):
    r = subprocess.run(["node", *map(str, a)], capture_output=True, text=True, env={**os.environ, "NODE_PATH": C["node_modules"]})
    out = (r.stdout + ("" if r.returncode == 0 else r.stderr)).strip()
    return r.returncode, out


# ---------------------------------------------------------------- the words
def text():
    """The rules of the narration that a program can check. It prints CHECK lines; STORYBOARD.md is for the person."""
    bad = re.compile(r"\b(here is|there is|here's|there's|week \d+|day \d+|lesson \d+|let us|would|could|might|should|has been|have been|etc)\b|n't\b|\b\w+ing\b" + (f"|{C['avoid']}" if C["avoid"] else ""), re.I)
    fine = {"nothing", "missing", "something", "anything", "everything", "during", "building", "billing", "string", "thing", "king", "ring", "morning", "evening", "meaning", "spring", "bring", "setting", "warning", "ceiling"} | {w.lower() for w in S.get("fine", [])}
    n = 0; T = []
    for i, s in enumerate(STEPS):
        for q, t in enumerate(s["lines"]):
            m = [x.group(0) for x in bad.finditer(t) if x.group(0).lower() not in fine]; why = []
            if len(t.split()) > 20: why.append(f"{len(t.split())} words")
            if len(t) > 98: why.append(f"{len(t)} characters: the caption needs two lines")
            if m: why.append("not in simple English, or bad for the voice: " + ", ".join(m))
            if re.search(r"\d", say(t, WORDS)): why.append("a digit: write the number in words")
            if re.search(r"\b[A-Z] [A-Z][.?]?$", say(t, WORDS)): why.append("spelled letters at the end: the voice swallows them")
            if re.search(r"[—–;]", t): why.append("a dash or a semicolon")
            if why: n += 1; print(f"CHECK {i + 1}.{q + 1} {'; '.join(why)} | {t}")
        T.append(LEAD + TAIL + sum(len(t.split()) for t in s["lines"]) / PACE * 60 + (GAP + .1) * (len(s["lines"]) - 1))
    words = sum(len(t.split()) for s in STEPS for t in s["lines"])
    a = (S.get("view") or {}).get("analogy")
    if a:
        share = 100 * sum(len(t.split()) for s in STEPS[a[0] - 1:a[-1]] for t in s["lines"]) / max(1, words); print(f"the analogy takes {share:.0f}% of the words (10 to 15% is good, 20% at most)")
        if share > 20: n += 1; print(f"CHECK the analogy is too long: {share:.0f}% of the words. A step that puts the real parts on the screen does not count: leave it out of view.analogy")
    print(f"{len(STEPS)} steps, {sum(len(s['lines']) for s in STEPS)} sentences, {words} words, about {clock(sum(T))}, {n} to check")
    o = [f"# {S['title']}: storyboard\n", f"**Claim:** {S['claim']}\n", f"**The idea:** {S.get('idea', '')}\n"]
    if S.get("map"): o += ["| Real thing | In the story |", "|---|---|"] + [f"| {a} | {b} |" for a, b in S["map"]] + [""]
    if S.get("limits"): o += ["## Where the comparison stops\n"] + [f"{i + 1}. {t}" for i, t in enumerate(S["limits"])] + [""]
    o += ["## Steps\n", "| Step | Title | View | About |", "|---|---|---|---|"] + [f"| {i + 1} | {s['title']} | {s.get('shows', '')} | {T[i]:.0f} s |" for i, s in enumerate(STEPS)] + [f"\nTotal: about {clock(sum(T))}.\n"]
    for i, s in enumerate(STEPS): o += [f"### {i + 1}. {s['title']}\n", f"**Picture:** {s.get('picture', '')}\n"] + [f"{q + 1}. {t}" for q, t in enumerate(s["lines"])] + [""]
    (F / "STORYBOARD.md").write_text("\n".join(o))
    return n


# ---------------------------------------------------------------- the voice and the time
def jobs():
    J = []
    for i, s in enumerate(STEPS):
        L = [say(t, WORDS) for t in s["lines"]]; J.append({"id": f"s{i + 1:02d}", "text": " ".join(L), "segs": [{"id": f"s{i + 1:02d}_{k:02d}", "text": t} for k, t in enumerate(L)]})
    (W / "voice").mkdir(parents=True, exist_ok=True); (W / "voice/jobs.json").write_text(json.dumps(J, indent=1)); return J


def refs():
    """The reference clips of the voice: the my-clone-voices skill (a skill folder, or a plugin of the claude.ai account)."""
    tries = [C["refs"], HOME / ".claude/skills/my-clone-voices/refs"] + glob.glob(str(HOME / ".claude/plugins/**/my-clone-voices/refs"), recursive=True) + glob.glob(str(HOME / "Library/Application Support/Claude/local-agent-mode-sessions/*/*/rpm/*/skills/my-clone-voices/refs"))
    return next((pathlib.Path(p) for p in tries if p and (pathlib.Path(p) / f"{C['voice']}.wav").exists()), None)


def takes():
    """A step that moved keeps its voice: the takes are found by their words, not by the number of the step. voice/pool holds
    the takes that no step uses now, so a sentence that comes back needs no new take."""
    J = jobs(); T, G, POOL = W / "voice/takes", W / "voice/segs", W / "voice/pool"; [d.mkdir(parents=True, exist_ok=True) for d in (T, G, POOL)]
    def files(d, g, i): return [d / f"{i}.wav", d / f"{i}.txt", g / f"{i}.json", *sorted(g.glob(f"{i}_*.wav"))]
    for t in sorted(T.glob("s*.txt")):      # every take goes into the pool one time, under a name made of its words
        i, k = t.stem, lid(t.read_text())
        if (T / f"{i}.wav").exists() and not (POOL / f"{k}.wav").exists():
            for f in files(T, G, i):
                if f.exists(): shutil.copy2(f, POOL / f.name.replace(i, k, 1))
    old = new = 0
    for j in J:
        i, k = j["id"], lid(j["text"]); mine = (T / f"{i}.txt").exists() and (T / f"{i}.wav").exists() and (T / f"{i}.txt").read_text() == j["text"]
        if mine: old += 1; continue
        if not (POOL / f"{k}.wav").exists(): new += 1; continue
        for f in files(T, G, i): f.unlink(missing_ok=True)
        for f in files(POOL, POOL, k):
            if f.exists(): shutil.copy2(f, (T if f in (POOL / f"{k}.wav", POOL / f"{k}.txt") else G) / f.name.replace(k, i, 1))
        m = G / f"{i}.json"
        if m.exists(): d = json.loads(m.read_text()); d["segs"] = [x["id"] for x in j["segs"]]; m.write_text(json.dumps(d, indent=1))
        old += 1
    print(f"takes: {old} of {len(J)} steps have their voice, {new} to record", flush=True); return new


def voice():
    J = jobs(); r = refs(); T = W / "voice/takes"; takes()
    later = W / "later.json"      # steps whose words are not approved yet, for example [1, 2]: all other steps get their voice now
    if later.exists() and (no := json.loads(later.read_text())):
        J = [j for j in J if int(j["id"][1:]) not in no]; (W / "voice/jobs.json").write_text(json.dumps(J, indent=1)); print(f"no voice yet for the steps {no}: their words wait for an approval", flush=True)
    old = lambda: all((T / f"{j['id']}.wav").exists() and (T / f"{j['id']}.txt").exists() and (T / f"{j['id']}.txt").read_text() == j["text"] for j in J)      # all takes are there: do not wait for the voice of another video
    if not r: sys.exit(f"no reference clip for the voice {C['voice']}: install the my-clone-voices skill, or set refs in cv.json")
    for k in range(4):
        if not old():
          with lock("machine", int(os.environ.get("CV_VOICES", 1))): subprocess.run([C["python"]["voice"], E / "audio/speak.py", "tts", W / "voice", r, C["voice"]], check=True)
        with lock("asr", C.get("asr", 2)): code = subprocess.run([C["python"]["hear"], E / "audio/align.py", W / "voice/jobs.json", W / "voice/takes", W / "voice/segs"]).returncode
        if code == 0: return
        print(f"  a take was bad, so the voice says it again ({k + 1})", flush=True)
    sys.exit("a take is bad four times: write that sentence in other words")


def clips():
    (W / "clip").mkdir(parents=True, exist_ok=True); pads = json.loads((W / "pads.json").read_text()) if (W / "pads.json").exists() else {}
    more = {f"{i + 1}.{k}": v for i, s in enumerate(STEPS) for k, v in s.get("more", {}).items()}
    for k, v in pads.items(): more[k] = max(more.get(k, 0), v)
    lift = {f"{i + 1}.{k}": v for i, s in enumerate(STEPS) for k, v in s.get("lift", {}).items()}
    (W / "clips.json").write_text(json.dumps({"steps": [s["lines"] for s in STEPS], "beats": [s.get("beat", "SHOW") for s in STEPS], "more": more, "lift": lift, "pace": PACE, "slowest": C["slowest"], "fastest": C["fastest"], "lead": LEAD, "gap": GAP, "tail": TAIL, "slug": SLUG, "title": S["title"]}))
    print(sh(C["python"]["voice"], E / "audio/speak.py", "clips", W).strip(), flush=True)


def times():
    """The time of each word, from the voice. A sentence that has no voice yet, or that changed after its voice, gets an estimate from
    the pace, and draft.json holds the times of the steps, so that `look` and `check` work before the voice is there."""
    tl, wj, q = W / "clip/timeline.json", W / "words.json", 60000 / PACE; old = {}
    if tl.exists() and wj.exists():
        T, R = json.loads(tl.read_text())["scenes"], json.loads(wj.read_text())
        if [[l["text"] for l in s["lines"]] for s in T] == [s["lines"] for s in STEPS]: (W / "draft.json").unlink(missing_ok=True); return wj.read_text()
        old = {l["text"]: r for s, row in zip(T, R) for l, r in zip(s["lines"], row)}
    def est(t): w = re.findall(r"[A-Za-z0-9$.,'’]+", t); return [[re.sub(r"[^a-z0-9]", "", x.lower()), round(i * q)] for i, x in enumerate(w)] + [["$end", round(len(w) * q)]]
    rows = [[old.get(t) or est(t) for t in s["lines"]] for s in STEPS]; at, D = 0, []
    for s, row in zip(STEPS, rows):
        start, L = at, []; at += LEAD
        for t, r in zip(s["lines"], row): L.append({"start": round(at, 3), "end": round(at + r[-1][1] / 1000, 3), "text": t}); at = L[-1]["end"] + GAP
        at = at - GAP + TAIL; D.append({"start": round(start, 3), "end": round(at, 3), "lines": L})
    (W / "draft.json").write_text(json.dumps({"scenes": D})); n = sum(t not in old for s in STEPS for t in s["lines"])
    print(f"  {n} sentences have no voice yet: their word times are an estimate"); return json.dumps(rows)


def font_file(f):
    """A font from an address is kept on this computer after the first time, so a film does not need the network for it."""
    if f.startswith("fonts/"): return (E / f).as_uri()
    if "://" not in f: return "file:///Library/Fonts/" + f
    d = CACHE / "fonts"; d.mkdir(parents=True, exist_ok=True); n = f.rsplit("/", 1)[1]; p = d / (n if len(n) < 120 else hashlib.sha1(f.encode()).hexdigest()[:20] + n[-6:])
    if not p.exists():
        import urllib.request
        q = p.with_suffix(f".{os.getpid()}"); q.write_bytes(urllib.request.urlopen(f, timeout=30).read()); os.replace(q, p)
    return p.as_uri()


def full_room(p, own):
    """The copy of this plugin on claude.ai has small room pictures, because a save there has a limit. people/full.json beside them gives the address of the full
    ones: a room that this film uses is fetched one time and kept on this computer. In the repository there is no full.json, so nothing is fetched."""
    f = p.parent.parent / "full.json"
    if not f.exists() or p.stem.rsplit("-", 1)[0] not in own: return p.as_uri()
    try: return font_file(json.loads(f.read_text())["from"] + p.name)
    except OSError as e: print(f"  {p.name}: only the small picture, the full one did not come ({e})", flush=True); return p.as_uri()


def people():
    """The drawings of the people: assets/people of the plugin, and the folder "people" of cv.json for the people of one site. The addresses are made on the computer that builds the page, so a story works on each Mac."""
    fig, files = {}, {}; own = "".join(p.read_text() for p in [*F.glob("scenes*.js"), *F.glob("parts*.js")])
    for d in [E.parent / "assets/people", *([C["_at"] / C["people"]] if C["people"] else [])]:
        if (d / "list.json").exists():
            for k, v in json.loads((d / "list.json").read_text()).items(): fig[k] = [{**q, "src": (d / f"{k}-{i + 1}.webp").as_uri()} for i, q in enumerate(v)]
        for p in sorted((d / "places").glob("*.webp")): files[p.stem] = full_room(p, own)
    about = {k: v for d in [E.parent / "assets/people", *([C["_at"] / C["people"]] if C["people"] else [])] if (d / "about.json").exists() for k, v in json.loads((d / "about.json").read_text()).items()}
    words = json.dumps(STEPS, ensure_ascii=False); used = [k for k in fig if re.search(rf"\b{k}\b", words)]      # who has a part of its own in this film does not play a second person
    places = {k: {q: v[q] for q in ("side", "hand", "device", "screen") if q in v} for d in [E.parent / "assets/people", *([C["_at"] / C["people"]] if C["people"] else [])] if (d / "places.json").exists() for k, v in json.loads((d / "places.json").read_text()).items()}      # where the phone or the laptop is, for KIT.scr
    return json.dumps({"figures": fig, "files": files, "about": about, "used": used, "places": places})


def terminal(s, c):
    """"zsh" = oh-my-zsh, the look of all new films. "homebrew" = green on black, the look of the films before 27 December 2026. The key stands in story.json or cv.json; CV_TERMINAL for one try"""
    t = os.environ.get("CV_TERMINAL") or s.get("terminal") or c["terminal"]
    return t if t in ("zsh", "homebrew") else sys.exit(f'"terminal" is "{t}": it must be "zsh" or "homebrew" (references/setup.md)')


def lines():
    """commands.txt of the film -> the coloured lines of the terminal (KIT.LINES in js/term.js). One command after the other, an empty line between two of them"""
    f = F / "commands.txt"; M = {}; esc = lambda x: html.escape(x, quote=False)
    for c in re.split(r"\n\s*\n", f.read_text().strip("\n")) if f.exists() else []:
        c = re.sub(r"^\$ ", "", c); m, i = zshcolor.marks(c), 0
        for n, l in enumerate(c.split("\n")):
            z = m[i:i + len(l)]; i += len(l) + 1; runs = ((k, esc("".join(x for _, x in g))) for k, g in itertools.groupby(zip(z, l), key=lambda q: q[0]))
            if l.strip(): M[("$ " if n == 0 else "") + esc(l)] = "".join(f'<tspan fill="{ZSH[k]}">{t}</tspan>' if k in ZSH else t for k, t in runs)
    return M


def commands():
    """A film with "zsh": each command of the scenes must be in commands.txt. The page itself knows it best, so the browser opens the page one time after each change (about a second)"""
    now = hashlib.sha256((W / "deck.html").read_bytes()).hexdigest(); seen = W / "commands.ok"
    if seen.exists() and seen.read_text() == now: return
    with eyes(): code, out = node(E / "tools.cjs", "err", W)
    miss = re.findall(r"no colours for the command: (.*)", out)
    if miss: sys.exit(f"STOP: {F / 'commands.txt'} " + ("does not have" if (F / "commands.txt").exists() else "is not there, and the scenes use") + " these commands:\n" + "\n".join("  " + html.unescape(x)[2 if x.startswith("$ ") else 0:] for x in miss) + '\nWrite each command into the file, without "$ ", with an empty line between two commands and the same line breaks as in the scene. Then build again (references/build.md, "Terminals")')
    if code and "Error" in out and "Cannot find module" in out: print("  the commands are not checked: " + out.splitlines()[0], flush=True); return
    seen.write_text(now)


def build():
    W.mkdir(parents=True, exist_ok=True); js = lambda p: "<script>" + p.read_text().replace("Nunito,sans-serif", font + ",sans-serif").replace("</script", "<\\/script") + "</script>"      # the words on the 3D objects have the font of the film
    sec = "\n".join(f'<section data-say="{"".join(html.escape(t) + "&#10;" for t in s["lines"])}"></section>' for s in STEPS)      # a line break after each line: a line can have two sentences
    objs = sorted((E / "js").glob("objects-*.js")); own = [C["_at"] / p for p in C["shared"]] + sorted(F.glob("parts*.js")) + sorted(F.glob("scenes*.js"))      # shared: files of the site, for example the cast
    font, page = os.environ.get("CV_FONT") or S.get("font") or C["font"], os.environ.get("CV_PAGE") or S.get("page") or C["page"]
    own_js = {p.resolve() for p in own}; cast = {(C["_at"] / p).resolve() for p in C["shared"]}; tone = os.environ.get("CV_TONE") or S.get("tone") or C["tone"]; bright = TONES.get(tone)
    style = int(os.environ.get("CV_STYLE") or S.get("style") or C["style"])      # 2 = the drawn people, the drawn openings and the titles in the hero colour (references/people.md)
    zsh = terminal(S, C) == "zsh"
    if zsh and (two := [p.name for p in own if p.name == "term.js"]): sys.exit('STOP: the engine has term.js now. Take "term.js" out of "shared" in cv.json')
    cv = json.dumps({"titles": [s["title"] for s in STEPS], "pace": PACE, "straight": S.get("straight", C["straight"]), "tone": tone, **({"style": style} if style > 1 else {})}, ensure_ascii=False)
    left = [p.name for p in F.glob('*.js') if p.resolve() not in own_js]
    if left: print(f"  not loaded, only scenes*.js and parts*.js are: {' '.join(left)}", flush=True)
    def look_of(p):      # the font and the page colour are settings of the site (cv.json) or of one video (story.json), or CV_FONT and CV_PAGE for one try
        t = p.read_text().replace("Nunito,sans-serif", font + ",sans-serif").replace("'Nunito'", f"'{font}'").replace('"Nunito"', f'"{font}"')
        if page.upper() != WARM:
            t = t.replace(f"background:{WARM}", f"background:{page}").replace(f"var PAGE = '{WARM}'", f"var PAGE = '{page}'")
            if p.resolve() in own_js: t = re.sub(re.escape(WARM), page, t, flags=re.I)      # a video that wrote the paper colour itself, for example for a box behind a label
            for a, b in COOL.items(): t = t.replace(a, b)
        if bright and p.resolve() not in cast: t = re.sub(r"#([0-9A-Fa-f]{6})\b", lambda m: "#" + bright.get(m.group(1).upper(), m.group(1)), t)      # one pass, so a new tone is never changed again
        return t
    # each other font gets the same height of its small letters, so a wide font does not look larger, and the layouts fit
    js2 = lambda p: "<script>" + look_of(p).replace("</script", "<\\/script") + "</script>"
    web = "" if font in LOCAL else f'family={font.replace(" ", "+")}:wght@{STEPS_OF.get(font, "400..900" if font == "Nunito" else "400..800")}&'
    # weight: full = the letters as they are; fine = the same letters in the finer drawing of the browser; light = one step lighter (text regular, labels medium, titles semibold); lighter = both; mix = text as in fine, labels and titles as in lighter. CV_WEIGHT for one try
    weight = os.environ.get("CV_WEIGHT") or S.get("weight") or C["weight"]; files = LOCAL.get(font, {})
    if len(files) == 4: r, m, b, _ = files.values(); step = {"100 599": r, "600 679": m, "680 900": b}; files = {"light": step, "lighter": step, "mix": {"100 474": r, "475 679": m, "680 900": b}}.get(weight, files)
    fine = "html,text,tspan,.sl{-webkit-font-smoothing:antialiased}" if weight in ("fine", "lighter", "mix") else ""
    face = "".join(f"@font-face{{font-family:'{font}';src:url('{font_file(f)}');font-weight:{w}}}" for w, f in files.items())
    if style > 1:      # the opening: the hand font, and the normal font for its parts that stay beside the title
        hand = os.environ.get("CV_HAND") or S.get("hand") or C["hand"]; ws, k, us = HANDS[hand]
        face += "".join(f"@font-face{{font-family:'{hand}';src:url('{font_file(q)}');font-weight:{w}}}" for w, q in zip(ws, us)) + f".hand{{--hand:'{hand}';--text:'{font}';--h0:{ws[0]};--h1:{ws[1]};--h2:{ws[2]};--hk:{k}}}.hand.norm{{--h0:460;--h1:500;--h2:690;--hk:.95}}"
        if font in TITLE: face += f"@font-face{{font-family:'Title';src:url('{font_file(TITLE[font])}');font-weight:400 700}}"
        heads = f"text.title{{font-size:36px!important;font-weight:530!important{';font-family:Title,' + chr(39) + font + chr(39) + '!important' if font in TITLE else ''}}}" + (f".sl .big{{font-family:Title,'{font}'!important;font-weight:545!important}}" if font in TITLE else "")
    else: heads = ""
    mono = os.environ.get("CV_MONO") or S.get("mono") or C["mono"]
    if mono in MONO: face += "".join(f"@font-face{{font-family:'JetBrains Mono';src:url('{font_file(q)}');font-weight:{w}}}" for w, q in zip(("100 800",) if len(MONO[mono]) == 1 else ("100 474", "475 900") if mono == "DM Mono" else ("100 599", "600 900"), MONO[mono]))
    # joined signs (-> and != are one sign). The plain letters of this font (a, @, $) come from the same feature: without it, or in a line whose letters stand nearer, the playful ones come back. So it is forced everywhere
    if mono in JOINED: heads += ':is(text.mono,[style*="JetBrains Mono"]),:is(text.mono,[style*="JetBrains Mono"]) *{font-variant-ligatures:normal!important;font-feature-settings:"calt" 1,"liga" 1!important}'
    (W / "deck.html").write_text(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(S['title'])}</title>
{'' if mono in MONO and not web else f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{web}{"" if mono in MONO else "family=JetBrains+Mono:wght@500;700&"}display=swap">'}
<style>{face}{look_of(E / 'js/deck.css')}{'' if font == 'Nunito' else 'text{font-size-adjust:.5}text.mono{font-size-adjust:none}'}{BRIGHT_CSS.replace('1.12', '1.12' if tone == 'bright' else '1.05').replace('brightness(.76)', 'brightness(.76)' if tone == 'bright' else 'brightness(.84)') if bright else ''}{fine}{heads}</style></head><body><div id="stage"></div>{sec}
<script>window.CV={cv};window.TIMES={times()}</script>{js2(E / 'js/pro.js')}{''.join(map(js, objs))}{js2(E / 'js/kit.js')}{js2(E / 'js/skin.js')}{js2(E / 'js/ui.js')}{js2(E / 'js/logos.js')}{js2(E / 'js/work.js')}{js2(E / 'js/hook.js')}{js2(E / 'js/studio.js')}{js2(E / 'js/real.js')}{js(E / 'js/known.js')}{js(E / 'js/camera.js')}{f'<script>window.PEOPLE={people()}</script>' + js(E / 'js/ink.js') + js(E / 'js/screen.js') if style > 1 else ''}{js(E / 'js/term.js') + '<script>Object.assign(KIT.LINES,' + json.dumps(lines(), ensure_ascii=False).replace('</', '<' + chr(92) + '/') + ')</script>' if zsh else ''}{''.join(map(js2, own))}<script>START()</script></body></html>""")
    if zsh: commands()


def timing():
    (W / "pads.json").unlink(missing_ok=True); clips()
    with lock("asr", C.get("asr", 2)): print(sh(C["python"]["hear"], E / "audio/hear.py", "words", W).strip(), flush=True)
    build(); code, out = node(E / "tools.cjs", "fit", W); print(out, flush=True)
    if code: sys.exit(1)
    pads = json.loads((W / "pads.json").read_text())
    if pads: clips()
    for k, v in pads.items():      # a movement that is much longer than its sentence: the voice would be silent for that time
        if v > 2: print(f"FAULT sentence {k}: the picture needs {v} s more than the voice. Make that movement shorter, or end it with the sentence", flush=True)
    if any(v > 2 for v in pads.values()): sys.exit(1)


def words():
    """the time of each word while the pictures are still being drawn: as time, but without the look into the pictures. Do time after the drawings"""
    (W / "pads.json").unlink(missing_ok=True); clips()
    with lock("asr", C.get("asr", 2)): print(sh(C["python"]["hear"], E / "audio/hear.py", "words", W).strip(), flush=True)
    (W / "pads.json").write_text("{}")


# ---------------------------------------------------------------- the picture
def look(which="all"):
    build(); n = [len(s["lines"]) for s in STEPS]; L = []
    for x in which.split(","):
        if x == "all": L += [(i + 1, k + 1) for i in range(len(n)) for k in range(n[i])]
        elif "." in x: L.append(tuple(map(int, x.split("."))))
        else: L += [(int(x), k + 1) for k in range(n[int(x) - 1])]
    with eyes(): code, out = node(E / "tools.cjs", "stills", W, ",".join(f"{a}.{b}" for a, b in L)); print(out)
    f = [W / f"stills/{a:02d}-{b:02d}.png" for a, b in L]; per = 12
    for q in range(0, len(f), per):
        name = W / ("look.png" if len(f) <= per else f"look-{q // per + 1}.png"); g = [str(x) for x in f[q:q + per] if x.exists()]
        if g: sheet(g, name); print(name)


def motion(spec):
    """to look at a movement before the film: what falls, what crosses a text, what jumps"""
    build(); s, a, z, *f = spec.split(",")
    with eyes(): code, out = node(E / "motion.cjs", W, s, f[0] if f else 8, a, z, W / "motion.png")
    print(out); return int(code != 0)


def pdf():
    build(); font = os.environ.get("CV_FONT") or S.get("font") or C["font"]; n = sum(len(s["lines"]) for s in STEPS)
    o = {"title": S["title"], "sub": f"Storyboard, {len(STEPS)} steps, {n} sentences. Font: {font}", "note": font, "abc": f"{font}<br>ABCDEFGHIJKLMNOPQRSTUVWXYZ abcdefghijklmnopqrstuvwxyz 0123456789 $25 @ / ? &ldquo; &rdquo;"}
    with eyes(): code, out = node(E / "tools.cjs", "pdf", W, json.dumps(o)); print(out)
    return code


def sheet(files, out, cols=3, w=853):
    """Pictures side by side, with ffmpeg, so that no other program is necessary."""
    n = len(files); cols = min(cols, n); rows = -(-n // cols); h = round(w * 9 / 16)
    inp = [x for f in files for x in ("-i", f)]; f = "".join(f"[{i}:v]scale={w}:{h},pad={w + 12}:{h + 12}:6:6:gray[t{i}];" for i in range(n))
    lay = "|".join(f"{(i % cols) * (w + 12)}_{(i // cols) * (h + 12)}" for i in range(n))
    sh("ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", f + ("".join(f"[t{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=gray[o]" if n > 1 else "[t0]copy[o]"), "-map", "[o]", "-frames:v", "1", "-update", "1", out)


def objects():
    own = [str(p) for p in F.glob("parts*.js") if "PRO.K." in p.read_text() or "P.K" in p.read_text()]; code, out = node(E / "tools.cjs", "objects", W, *([",".join(own)] if own else [])); print(out); return code


def nodraw():
    """style 2: who of the fixed set plays each person without a name, and who has no drawing"""
    build(); code, out = node(E / "tools.cjs", "people", W); print(out); return code


def check():
    build(); names = ["err", "fade", "check", "edge"]
    with eyes(), ThreadPoolExecutor(4) as ex: R = list(ex.map(lambda t: node(E / "tools.cjs", t, W), names))
    for t, (c, o) in zip(names, R): print(f"[{t}] {o}")
    return sum(c != 0 for c, _ in R)


def empty():
    """cards with nothing in them for more than 6 seconds, and steps that open blank. Do it before the render: a film with such a card must be made again"""
    build()
    with eyes(): r, o = node(E / "empty.cjs", W)
    print(o); return int(r != 0)


def render(only=None, captions=False):
    """Each step is a part of its own, some at the same time. Then the parts, the voice and the score become one file."""
    GATE(); T = json.loads((W / "clip/timeline.json").read_text()); X = W / ("part-review" if captions else "part"); X.mkdir(exist_ok=True); N = len(STEPS)
    todo = [int(x) - 1 for x in only.split(",")] if only else range(N); out = W / f"{SLUG}{'-review' if captions else ''}.mp4"
    build(); page = (W / "deck.html").read_text()
    for a in ("set(e.detail.scene, e.detail.beat, true)", "set(0, 0, false); window.READY"): assert page.count(a) == 1, a
    def part(i):
        k = iter(range(N)); s = page.replace("set(e.detail.scene, e.detail.beat, true)", f"set({i}, e.detail.beat, true)").replace("set(0, 0, false); window.READY", f"set({i}, 0, false); window.READY")
        s = re.sub(r"<section data-say=.*?</section>\n?", lambda m: m.group(0) if next(k) == i else "", s); (X / f"p{i}.html").write_text(s); t = time.time()
        code, log = node(E / "video/render.mjs", X / f"p{i}.html", X / f"p{i}.mp4", "--voice", W / "clip/lines", "--fps", C["fps"], *(["--captions"] if captions else []))
        if code: raise SystemExit(f"step {i + 1}: {log}")
        v = seconds(X / f"p{i}.mp4", "v")      # picture and voice get one length, so the joins do not move the sound
        sh("ffmpeg", "-v", "error", "-y", "-i", X / f"p{i}.mp4", "-vn", "-af", f"apad,atrim=0:{v:.4f}", "-ar", "48000", "-ac", "1", X / f"a{i}.wav"); sh("ffmpeg", "-v", "error", "-y", "-i", X / f"p{i}.mp4", "-an", "-c", "copy", X / f"v{i}.mp4")
        print(f"  step {i + 1}: {v:.1f} s in {time.time() - t:.0f} s", flush=True)
    with lock("render", int(os.environ.get("CV_RENDERS", 1))):      # films at the same time: 2 on a computer with 48 GB; look for missing objects after it
        t0 = time.time()
        with ThreadPoolExecutor(int(os.environ.get("CV_JOBS", C["jobs"]))) as ex: list(ex.map(part, sorted(todo, key=lambda i: T["scenes"][i]["start"] - T["scenes"][i]["end"])))
    print(f"{len(todo)} steps drawn in {time.time() - t0:.0f} s"); mix(captions)


def keep(only=None):
    """The parts of the steps that did not change, taken out of the finished film: then "render 2,8" films only the other ones. Nothing is compressed again: render() gives each step its own first key frame, so the film
    can be cut there. The sound of a step is laid again from its takes. For a film whose folder part/ is gone (another computer made it, or it was tidied up). keep = all steps, keep 3,4 = these"""
    src = next((p for p in (W / f"{SLUG}.mp4", target() / f"{SLUG}.mp4", W / "pub" / f"{SLUG}.mp4") if p.exists()), None) or sys.exit("no finished film here: render all steps")
    T = json.loads((W / "clip/timeline.json").read_text())["scenes"]; X = W / "part"; X.mkdir(exist_ok=True); todo = [int(x) - 1 for x in only.split(",")] if only else range(len(T))
    keys = [float(l.split(",")[0]) for l in sh("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "packet=pts_time,flags", "-of", "csv=p=0", src).splitlines() if ",K" in l]
    # A film has more key frames than steps, and one can stand shortly before a step: the nearest one is then the wrong one (28 December 2026: a kept step began with 0.6 seconds of the step before it). So each cut is
    # looked for where the step before it ends: its own length in full frames after the cut before
    cut = [keys[0]]; far = []
    for i, s in enumerate(T[1:], 1):
        want = cut[-1] + math.ceil((T[i]["start"] - T[i - 1]["start"]) * C["fps"] - .01) / C["fps"]; k = min(keys, key=lambda q: abs(q - want)); cut.append(k)
        if abs(k - want) > 1.2 / C["fps"]: far.append((i + 1, round(k - want, 2)))
    if far or len(set(cut)) != len(T): sys.exit(f"{src} was not made from this timeline (step, seconds): {far}. Render all steps")
    with tempfile.TemporaryDirectory(dir=W) as d:
        sh("ffmpeg", "-v", "error", "-i", src, "-map", "0:v", "-c", "copy", "-f", "segment", "-segment_times", ",".join(f"{k - .001:.4f}" for k in cut[1:]), "-reset_timestamps", "1", f"{d}/v%d.mp4")
        if len(list(pathlib.Path(d).glob("v*.mp4"))) != len(T): sys.exit("the cut gave another number of steps: render all steps")
        for i in todo:
            shutil.move(f"{d}/v{i}.mp4", X / f"v{i}.mp4"); v = seconds(X / f"v{i}.mp4", "v"); L = T[i]["lines"]; q = [f"[{n}:a]aresample=48000,aformat=channel_layouts=mono,adelay={round((l['start'] - T[i]['start']) * 1000)}[l{n}]" for n, l in enumerate(L)]
            sh("ffmpeg", "-v", "error", "-y", *[x for l in L for x in ("-i", W / "clip/lines" / l["wav"])], "-filter_complex", ";".join(q) + ";" + "".join(f"[l{n}]" for n in range(len(L))) + f"amix=inputs={len(L)}:normalize=0:duration=longest,apad,atrim=0:{v:.4f}[a]", "-map", "[a]", "-ar", "48000", "-ac", "1", X / f"a{i}.wav")
    print(f"{len(list(todo))} steps taken from {src.name}, with nothing compressed again")


def screen(text):
    """The caption of a sentence: a word that is spelled for the voice gets its real form. cv.json: "captions": {"hippa": "HIPAA"}"""
    for a, b in C.get("captions", {}).items(): text = re.sub(rf"\b{re.escape(a)}\b", b, text)
    return text


def mix(captions=False):
    """The parts, the voice and the score become one file. Alone it takes a minute: for a new score, with no new pictures (cv.py DIR mix publish)."""
    T = json.loads((W / "clip/timeline.json").read_text()); X = W / ("part-review" if captions else "part"); N = len(STEPS); out = W / f"{SLUG}{'-review' if captions else ''}.mp4"; t0 = time.time()
    loop = SCORES.get(C["score"])      # a track that runs in a loop, or music that score.py composes for the length of this film
    if loop:
        sh("ffmpeg", "-v", "error", "-y", "-i", E / loop["file"], "-af", f"aresample=48000,atrim=start={loop['from']}:duration={loop['loop']},asetpts=PTS-STARTPTS,aloop=loop=-1:size={round(loop['loop'] * 48000)},atrim=0:{T['duration'] + 2:.2f}", X / "score.wav")
    else:
        log = subprocess.run([C["python"]["score"], str(E / "audio/score.py"), str(W / "clip/timeline.json"), str(X / "score.wav"), "cinema", "7"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        if log.returncode: raise SystemExit("score: " + log.stdout[-800:])
    for x in "va": (X / f"{x}.txt").write_text("".join(f"file '{x}{i}.{'mp4' if x == 'v' else 'wav'}'\n" for i in range(N)))
    sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", X / "v.txt", "-c", "copy", X / "v.mp4"); sh("ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", X / "a.txt", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", X / "voice.wav")
    def lufs(p, af=""): return float(re.findall(r"^\s+I:\s+(-?[\d.]+) LUFS", subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", af + "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr, re.M)[-1])
    D = seconds(X / "v.mp4"); eq = "anull" if loop else "equalizer=f=2500:t=q:w=1.2:g=-5"; vl = lufs(X / "voice.wav"); under = 19; g = vl - under - lufs(X / "score.wav", eq + ",")      # the score is 19 dB under the voice
    if loop: g = loop["gain"]; under = vl - lufs(X / "score.wav", f"volume={g}dB,")      # as loud as the player plays this track beside a film, so nobody hears a change
    sh("ffmpeg", "-v", "error", "-y", "-i", X / "v.mp4", "-i", X / "voice.wav", "-i", X / "score.wav", "-filter_complex",
       f"[1:a]aformat=channel_layouts=stereo[v];[2:a]{eq},volume={g:.2f}dB,aresample=48000,apad,atrim=0:{D:.3f},afade=t=in:d=1.2,afade=t=out:st={D - 2.5:.3f}:d=2.5,aformat=channel_layouts=stereo[m];[v][m]amix=inputs=2:duration=first:normalize=0[a]",
       "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", out)
    ts = lambda x: f"{int(x // 3600):02d}:{int(x // 60) % 60:02d}:{x % 60:06.3f}"
    (W / f"{SLUG}.vtt").write_text("WEBVTT\n\n" + "\n\n".join(f"{ts(l['start'])} --> {ts(l['end'])}\n{screen(l['text'])}" for s in T["scenes"] for l in s["lines"]) + "\n")
    print(f"{out}: {clock(D)} (timeline {clock(T['duration'])}), {out.stat().st_size / 2 ** 20:.1f} MiB, voice {vl:.1f} LUFS, score {vl - under:.1f} LUFS, in {time.time() - t0:.0f} s")
    if abs(D - T["duration"]) > 1 + N / 30: sys.exit("the video and the timeline have different lengths: render all steps again")


def film(): return next((p for p in (W / f"{SLUG}.mp4", W / f"{SLUG}-review.mp4") if p.exists()), None) or sys.exit("no video yet: render first")


def frames():
    f = film()
    for p in W.glob("frames-*.png"): p.unlink()
    sh("ffmpeg", "-v", "error", "-y", "-i", f, "-vf", "fps=1/4,scale=640:-1,tile=4x6:padding=6:color=gray", W / "frames-%02d.png"); print("\n".join(str(p) for p in sorted(W.glob("frames-*.png"))))


def listen():
    with lock("listen", int(os.environ.get("CV_LISTENS", 1))): print(sh(C["python"]["hear"], E / "audio/hear.py", "listen", W, film()).strip())      # its own place: a finished film does not wait for the voices of other videos


def poster(dst=None):
    """The thumbnail is the end of the opening: the name of the topic in large letters, its meaning and the promises (owner, 2026-12-25). It is the same for each film, so story.json does not choose it."""
    dst = dst or target(); code, out = node(E / "tools.cjs", "poster", W)
    if code: sys.exit(f"no poster: {out}")
    sh("ffmpeg", "-v", "error", "-y", "-i", W / "poster.png", "-q:v", "3", "-update", "1", dst / f"{SLUG}.jpg")


def target():
    d = W / "pub" if os.environ.get("CV_PUB") else pathlib.Path(os.path.normpath(C["_at"] / C["publish"].format(**S))) if C["publish"] else W / "out"; d.mkdir(parents=True, exist_ok=True); return d


def publish():
    dst = target(); src = W / f"{SLUG}.mp4"; big = C["limit_mb"] * 2 ** 20
    if not src.exists(): sys.exit("no clean video: run render first (review has the captions in the picture)")
    tmp = W / "publish.mp4"
    # 1440p, compressed one time and lightly by render(): 25 to 45 MiB. A host with a smaller limit for a file gets it in pieces (or set limit_mb: then it is compressed again until it fits)
    if src.stat().st_size < big: shutil.copy(src, tmp); how = "as rendered"
    else: how = ""
    for crf, snd in () if how else ((22, "112k"), (23, "96k"), (25, "96k"), (27, "96k")):
        sh("ffmpeg", "-v", "error", "-y", "-i", src, "-c:v", "libx264", "-preset", "slower", "-tune", "animation", "-crf", crf, "-pix_fmt", "yuv420p", "-x264-params", "colorprim=bt709:transfer=iec61966-2-1:colormatrix=bt709:range=tv", "-c:a", "aac", "-b:a", snd, "-movflags", "+faststart", tmp); how = f"crf {crf}"
        if tmp.stat().st_size < big: break
    if tmp.stat().st_size >= big: sys.exit("still over the size limit at crf 27")
    shutil.move(tmp, dst / f"{SLUG}.mp4"); shutil.copy(W / f"{SLUG}.vtt", dst / f"{SLUG}.vtt")
    voice = W / "part/voice.wav"      # the same film without the score, for the score button of the player: only the bytes that are different (quiet.py)
    if voice.exists(): print(sh(C["python"]["score"], E / "audio/quiet.py", "make", dst / f"{SLUG}.mp4", voice).strip())
    poster(dst)
    secs = round(seconds(dst / f"{SLUG}.mp4")); (dst / f"{SLUG}.json").write_text(json.dumps({"slug": SLUG, "lesson": S.get("lesson", ""), "title": S["title"], "claim": S["claim"], "secs": secs, "res": "2560,1440", "pace": PACE, **({"keep": 1} if S.get("pace") else {}), **({"voice": 1} if voice.exists() else {}), "score": SCORES.get(C["score"], {}).get("id", "film")}, indent=1, ensure_ascii=False))
    print(f"{dst / SLUG}.mp4: {clock(secs)}, {(dst / f'{SLUG}.mp4').stat().st_size / 2 ** 20:.1f} MiB ({how}), with .vtt, .jpg and .json")


# ---------------------------------------------------------------- a new video, a new computer
def new():
    F.mkdir(parents=True, exist_ok=True)
    if (F / "story.json").exists(): sys.exit(f"{F} has a story.json already")
    for n in ("story.json", "scenes0.js", "scenes.js", "signs.txt", "commands.txt"): shutil.copy(E / "template" / n, F / n)
    s = json.loads((F / "story.json").read_text()); s["slug"] = F.name + "-concept"; s["lesson"] = F.name; (F / "story.json").write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n"); print(f"{F}: fill in story.json first, and let the person agree on it before any picture. The three steps are an example that runs"); C["records"] or print("cv.json has no key \"records\": without it nothing stops a film that nobody checked (references/setup.md)")


def doctor():
    ok = True
    def row(name, good, fix): nonlocal ok; ok = ok and good; print(f"{'ok     ' if good else 'MISSING'} {name}" + ("" if good else f": {fix}"))
    for p in ("ffmpeg", "ffprobe", "node"): row(p, bool(shutil.which(p)), "install it (macOS: brew install ffmpeg node)")
    chrome = any(os.path.exists(p) for p in ("/Applications/Google Chrome.app", "/usr/bin/google-chrome", "/opt/google/chrome/chrome", r"C:\Program Files\Google\Chrome\Application\chrome.exe")); row("Google Chrome", chrome, "install it")
    row("playwright-core", (pathlib.Path(C["node_modules"]) / "playwright-core").exists(), f"cv.py . setup (looked in {C['node_modules']})")
    def has(py, mod): return os.path.exists(py) and subprocess.run([py, "-c", f"import {mod}"], capture_output=True).returncode == 0
    row("score (numpy, scipy)", has(C["python"]["score"], "numpy, scipy"), "cv.py . setup"); row("speech check (faster_whisper, soundfile)", has(C["python"]["hear"], "faster_whisper, soundfile"), "cv.py . setup")
    row("voice model (mlx_audio, soundfile)", has(C["python"]["voice"], "mlx_audio, soundfile"), "cv.py . setup (an Apple Silicon Mac only; on another computer record the voice on such a Mac and copy the folder voice/)")
    row(f"reference clip of the voice {C['voice']}", bool(refs()), "install the my-clone-voices skill, or set refs in cv.json")
    s = json.loads((F / "story.json").read_text()) if (F / "story.json").exists() else {}
    if s and terminal(s, C) == "zsh" and any(re.search(r"\.(cmd|typ|chip)\([^;\n]*?['\"]\$ ", p.read_text()) for p in [*F.glob("scenes*.js"), *F.glob("parts*.js")]): row("commands.txt, the commands of this film", (F / "commands.txt").exists(), "write each command of the scenes into it (references/build.md, \"Terminals\")")
    print("ready" if ok else "not ready"); return 0 if ok else 1


def setup():
    """A Python environment and playwright-core in ~/.cache/concept-video. The models come at the first use (about 4 GB)."""
    CACHE.mkdir(parents=True, exist_ok=True); uv = shutil.which("uv"); v = CACHE / "venv"; mac = sys.platform == "darwin" and os.uname().machine == "arm64"; pk = ["numpy", "scipy", "soundfile", "faster-whisper==1.2.1"] + (["mlx-audio"] if mac else [])
    if not v.exists(): subprocess.run([uv, "venv", "--python", "3.13", v] if uv else [sys.executable, "-m", "venv", v], check=True)
    subprocess.run([uv, "pip", "install", "--python", v / "bin/python", *pk] if uv else [v / "bin/python", "-m", "pip", "install", *pk], check=True)
    subprocess.run(["npm", "install", "--no-audit", "--no-fund", "--prefix", CACHE, "playwright-core@^1.66.0"], check=True)


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"): sys.exit(__doc__)
    F = pathlib.Path(sys.argv[1]).expanduser().resolve(); A = sys.argv[2:]; C = config(F)
    if A[0] in ("new", "doctor", "setup"): sys.exit({"new": new, "doctor": doctor, "setup": setup}[A[0]]())
    S = json.loads((F / "story.json").read_text())
    STEPS = S["steps"]; SLUG = S["slug"]; PACE = float(os.environ.get("CV_PACE") or S.get("pace") or C["pace"]); WORDS = {**SAY, **C["say"], **S.get("say", {})}
    W = pathlib.Path(NM).resolve() if NM else pathlib.Path(os.path.normpath(C["_at"] / C["work"].format(**S))) if C["work"] else F / ".work"; W.mkdir(parents=True, exist_ok=True)
    ALL = {"text": text, "takes": takes, "voice": voice, "time": timing, "words": words, "build": build, "look": look, "motion": motion, "pdf": pdf, "check": check, "empty": empty, "render": render, "keep": keep, "mix": lambda: mix(), "review": lambda o=None: render(o, True), "frames": frames, "listen": listen, "publish": publish, "poster": poster, "objects": objects, "people": nodraw}; fail = 0
    sys.path.insert(0, str(E / "check")); import stages; more, GATE = stages.make(globals()); ALL.update(more)
    while A:
        st = A.pop(0); arg = [A.pop(0)] if st in ("look", "motion", "render", "review", "keep", "slides") and A and re.match(r"^(all|[\d.,]+)$", A[0]) or st == "read" and A[:1] == ["open"] else []
        if st not in ALL: sys.exit(f"no stage {st}\n{__doc__}")
        print(f"[{SLUG}] {st}", flush=True); fail += ALL[st](*arg) or 0
    sys.exit(1 if fail else 0)
