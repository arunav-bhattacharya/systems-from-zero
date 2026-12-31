#!/usr/bin/env python3
"""filmcut.py: cut the large films into pieces for the upload. site/filmjoin.js joins them, so the viewer sees one film.

Cloudflare takes no static file over 25 MiB, and a film in 1440p has 25 to 45 MiB. Do not compress it more: the text gets soft.
Each mp4 over 24 MiB gets pieces of 8 MiB next to it (NAME.mp4.p00, .p01 ...). film-pieces.json lists their sizes, and
.assetsignore keeps the whole film out of the upload. A jump in the film is also faster, because the worker reads only the
piece with that second.

usage: python3 tools/filmcut.py [WEB_FOLDER]      after the build and before the deploy (tools/ship.sh does it). Safe to run again.

Keep the pieces and film-pieces.json out of git (gitignore-lines.txt of this folder has the lines): the whole film is there already.
After the deploy, test the address of one film: bytes=0-1, a range over a cut (bytes=8388600-8388615) and the last bytes give
206, and the same bytes as the file. Then jump over a cut in Chrome and in Safari."""
import json, pathlib, sys

WEB = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "web").resolve()
MAX, PIECE = 24 * 2 ** 20, 8 * 2 ** 20
MARK = "# films that go up in pieces (filmcut.py writes the lines below)"


def cut(f):
    """The pieces of one film; it writes only when the film changed. It gives their sizes."""
    size, mtime = f.stat().st_size, f.stat().st_mtime
    want = [min(PIECE, size - a) for a in range(0, size, PIECE)]
    if len(want) > 99: sys.exit(f"{f}: {size / 2 ** 20:.0f} MiB is too large for a lesson film")
    have = sorted(f.parent.glob(f.name + ".p[0-9][0-9]"))
    def other():      # the start of an mp4 lists all its frames, so another film with the same size differs here (a film from the store has an old date)
        with f.open("rb") as a, have[0].open("rb") as b: return a.read(2 ** 20) != b.read(2 ** 20)
    if [p.stat().st_size for p in have] != want or any(p.stat().st_mtime < mtime for p in have) or other():
        for p in have: p.unlink()
        with f.open("rb") as src:
            for i in range(len(want)): (f.parent / f"{f.name}.p{i:02d}").write_bytes(src.read(PIECE))
    return want


def main():
    if not WEB.is_dir(): sys.exit(f"no folder {WEB}")
    sizes, large = {}, set()
    for f in sorted((WEB / "video/film").rglob("*.mp4")):      # only the films with chapters: the older videos are on the GitHub release
        if f.stat().st_size > MAX:
            sizes["/" + f.relative_to(WEB).as_posix()] = cut(f); large.add(f)
    for p in WEB.rglob("*.mp4.p[0-9][0-9]"):      # a film that is small now, or gone
        if p.with_suffix("") not in large: p.unlink()
    (WEB / "film-pieces.json").write_text(json.dumps(sizes, separators=(",", ":")) + "\n")
    ig = WEB / ".assetsignore"; rules = (ig.read_text() if ig.exists() else "").split(MARK)[0].rstrip("\n")
    ig.write_text((rules + "\n" if rules else "") + "\n".join([MARK, *sizes]) + "\n")
    print("films in pieces:", len(large))


if __name__ == "__main__": main()
