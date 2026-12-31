"""quiet.py : the second sound of a film, the voice without the score, and not a second film.

The player has a button for the score (owner, 2026-12-25). A film without it would need all its pictures a second time, 25 to 45 MiB.
So this writes only what is different: SLUG.voice.bin has a new head of the file (moov) and the voice in blocks of 2 seconds, about
5 MiB, and SLUG.voice.json is the plan: which bytes come from the film and which from SLUG.voice.bin. A server joins them
(worker/index.js on the course site), and each browser, phone and TV sees one normal mp4, SLUG.voice.mp4.

  quiet.py make FILM VOICE [OUT]     VOICE: a .wav or .m4a with the same length. OUT: the folder (the default is the folder of the film)
  quiet.py join FILM OUT.mp4         puts the file together here, for a test or for a site that has no such server
  quiet.py test FILM VOICE           make, join and compare: each picture and each sound is the same as in the sources
  quiet.py softer FILM [OUT]         a voice file from before 26 December 2026 gets 3 dB less, with no new compression ("db" in its .json tells that it is done)
  quiet.py fits FILM VOICE           is this the voice of this film? The length and the loudness over the whole time are compared

The plan: {"size": bytes of the whole, "film": bytes of the film, "plan": [n0, at1, n1, n2, at3, n3 ...]}. Read it in threes:
n0 bytes from SLUG.voice.bin, then n1 bytes of the film from its byte at1, then n2 bytes from SLUG.voice.bin, and so on.
"""
import hashlib, json, pathlib, struct, subprocess, sys, tempfile

STEP = 2.0      # seconds of voice in one block. Players read a file with 1 to 5 s without a jump; fewer blocks are less work for the server
DB = ["-af", "volume=-3.0103dB"]      # the film has the voice in stereo, 3 dB less on each side; a mono file plays with full force on both speakers
U32 = lambda n: struct.pack(">I", n)


def run(*a):
    r = subprocess.run([str(x) for x in a], capture_output=True)
    if r.returncode: sys.exit(f"{a[0]}: {r.stderr.decode()[-600:]}")
    return r.stdout


def boxes(b, a=0, z=None):
    """The boxes on one level: name, first byte, bytes of its head, end"""
    z = len(b) if z is None else z; out = []
    while a + 8 <= z:
        n, t = struct.unpack(">I4s", b[a:a + 8]); h = 8
        if n == 1: n, h = struct.unpack(">Q", b[a + 8:a + 16])[0], 16
        if n == 0: n = z - a
        out.append((t.decode("latin1"), a, h, a + n)); a += n
    return out


def find(b, path, a=0, z=None):
    for name in path.split("/"):
        hit = next((x for x in boxes(b, a, z) if x[0] == name), None)
        if not hit: return None
        a, z = hit[1] + hit[2], hit[3]
    return a, z      # the content of the box


def table(b, trak, name, form):
    a, z = find(b, "mdia/minf/stbl/" + name, *trak); n = struct.unpack(">I", b[a + 4:a + 8])[0]; w = struct.calcsize(">" + form)
    return [struct.unpack(">" + form, b[a + 8 + i * w:a + 8 + i * w + w]) for i in range(n)], a + 8


def track(b, kind):
    """The track of one kind: its box, and for each chunk its place in the file, its first sample, its time and its bytes"""
    ma, mz = find(b, "moov")
    for name, a, h, z in boxes(b, ma, mz):
        if name != "trak": continue
        ha, _ = find(b, "mdia/hdlr", a + h, z)
        if b[ha + 8:ha + 12] != kind: continue
        t = (a + h, z); m, _ = find(b, "mdia/mdhd", *t); scale = struct.unpack(">I", b[m + 12:m + 16] if b[m] == 0 else b[m + 20:m + 24])[0]
        off, at = table(b, t, "stco", "I"); stsc, _ = table(b, t, "stsc", "III"); stts, _ = table(b, t, "stts", "II")
        sa, _ = find(b, "mdia/minf/stbl/stsz", *t); one, n = struct.unpack(">II", b[sa + 4:sa + 12])
        size = [one] * n if one else list(struct.unpack(f">{n}I", b[sa + 12:sa + 12 + 4 * n]))
        times = []; now = 0
        for c, d in stts:
            for _ in range(c): times.append(now / scale); now += d
        chunks = []; s = 0; j = 0
        for i, (o,) in enumerate(off):
            while j + 1 < len(stsc) and stsc[j + 1][0] <= i + 1: j += 1
            k = stsc[j][1]; chunks.append((o, s, k, times[s], sum(size[s:s + k]))); s += k
        assert s == n, f"{kind}: {s} of {n} samples have a place"
        return {"box": b[a:z], "at": a, "chunks": chunks, "size": size, "times": times, "stco": at - a}
    sys.exit(f"no track {kind.decode()} in the file")


def swap(b, path, new):
    """The box with this path gets new content; the boxes around it get their new length"""
    names = path.split("/"); a, z = 0, len(b); heads = []
    for name in names:
        hit = next(x for x in boxes(b, a, z) if x[0] == name); heads.append(hit[1]); a, z = hit[1] + hit[2], hit[3]
    out = bytearray(b[:a] + new + b[z:]); d = len(new) - (z - a)
    for h in heads: out[h:h + 4] = U32(struct.unpack(">I", b[h:h + 4])[0] + d)
    return bytes(out)


def drop(b, path, name):
    a, z = find(b, path); inner = b"".join(b[x[1]:x[3]] for x in boxes(b, a, z) if x[0] != name)
    return swap(b, path, inner)


def names(film, out=None):
    d = pathlib.Path(out) if out else film.parent; return d / f"{film.stem}.voice.bin", d / f"{film.stem}.voice.json"


def make(film, voice, out=None):
    film, voice = pathlib.Path(film), pathlib.Path(voice); F = film.read_bytes()
    with tempfile.TemporaryDirectory() as t:
        q = pathlib.Path(t) / "v.mp4"      # the film with the voice, made by ffmpeg: we take only its track for the voice
        enc = ["-c:a", "copy"] if voice.suffix == ".m4a" else ["-c:a", "aac_at" if b"aac_at" in run("ffmpeg", "-hide_banner", "-encoders") else "aac", "-b:a", "64k", "-ac", "1", *DB]
        run("ffmpeg", "-v", "error", "-y", "-i", film, "-i", voice, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *enc, "-movflags", "+faststart", q); V = q.read_bytes()
    pic, snd = track(F, b"vide"), track(V, b"soun"); top = {x[0]: x for x in boxes(F)}; md = top["mdat"]
    # the voice in blocks: block k has the samples of second k * STEP to (k + 1) * STEP. It goes in before the first picture of this time
    n = len(snd["size"]); sound = b"".join(V[o:o + z] for o, _, _, _, z in snd["chunks"]); at = [0]
    for z in snd["size"]: at.append(at[-1] + z)
    cuts = [0]
    while cuts[-1] < n:
        k = cuts[-1]
        while k < n and snd["times"][k] < len(cuts) * STEP: k += 1
        cuts.append(max(k, cuts[-1] + 1))
    place = []; j = 0; C = pic["chunks"]
    for k in range(len(cuts) - 1):
        while j < len(C) and C[j][3] < k * STEP: j += 1
        place.append(C[j][0] if j < len(C) else md[3])
    # the new track of the voice: one chunk for each block
    box = snd["box"]; k = len(cuts) - 1; stsc = b""; m = 0; last = None
    for i in range(k):
        c = cuts[i + 1] - cuts[i]
        if c != last: stsc += U32(i + 1) + U32(c) + U32(1); m += 1; last = c
    box = swap(box, "trak/mdia/minf/stbl/stsc", U32(0) + U32(m) + stsc); box = swap(box, "trak/mdia/minf/stbl/stco", U32(0) + U32(k) + bytes(4 * k))
    # the new head: the film's own, with the other sound track
    moov = F[top["moov"][1]:top["moov"][3]]; old = track(F, b"soun"); r = old["at"] - top["moov"][1]
    moov = moov[:r] + box + moov[r + len(old["box"]):]; moov = U32(len(moov)) + moov[4:]
    head = F[top["ftyp"][1]:top["ftyp"][3]] + moov; first = md[1] + md[2]; body = md[3] - first + len(sound)
    head_mdat = U32(body + 8) + b"mdat"; base = len(head) + 8; assert base + body < 2 ** 32
    shift = []; add = 0; b = 0      # how far each chunk of pictures moves
    for o, *_ in C:
        while b < k and place[b] <= o: add += at[cuts[b + 1]] - at[cuts[b]]; b += 1
        shift.append(o - first + base + add)
    voice_at = []; add = 0
    for i in range(k): voice_at.append(place[i] - first + base + add); add += at[cuts[i + 1]] - at[cuts[i]]
    H = bytearray(head); m0 = len(F[top["ftyp"][1]:top["ftyp"][3]])
    p = m0 + pic["at"] - top["moov"][1] + (len(box) - len(old["box"]) if pic["at"] > old["at"] else 0) + pic["stco"]; H[p:p + 4 * len(C)] = struct.pack(f">{len(C)}I", *shift)
    s = m0 + r; a, _ = find(bytes(box), "trak/mdia/minf/stbl/stco"); H[s + a + 8:s + a + 8 + 4 * k] = struct.pack(f">{k}I", *voice_at)
    own = [bytes(H) + head_mdat]; plan = [len(own[0])]; pos = first
    for i in range(k):
        x = sound[at[cuts[i]]:at[cuts[i + 1]]]
        if place[i] > pos: plan += [pos, place[i] - pos, len(x)]; pos = place[i]
        else: plan[-1] += len(x)
        own.append(x)
    if pos < md[3]: plan += [pos, md[3] - pos, 0]
    data = b"".join(own); bin_, js = names(film, out); size = len(data) + sum(plan[2::3]); assert sum(plan[0::3]) == len(data)
    bin_.write_bytes(data); js.write_text(json.dumps({"size": size, "film": len(F), "plan": plan, "db": -3}, separators=(",", ":")))
    print(f"{bin_.name}: {len(data) / 2 ** 20:.1f} MiB, {k} blocks of the voice, {size / 2 ** 20:.1f} MiB when it is joined")


def join(film, dst, out=None):
    film = pathlib.Path(film); F = film.read_bytes(); bin_, js = names(film, out); B = bin_.read_bytes(); J = json.loads(js.read_text()); P = J["plan"]
    if J["film"] != len(F): sys.exit(f"{js.name} belongs to another film: run make again")
    r = [B[:P[0]]]; b = P[0]
    for i in range(1, len(P), 3): r.append(F[P[i]:P[i] + P[i + 1]]); r.append(B[b:b + P[i + 2]]); b += P[i + 2]
    x = b"".join(r); assert len(x) == J["size"]; pathlib.Path(dst).write_bytes(x)


def test(film, voice, out=None):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); make(film, voice, t); join(film, t / "q.mp4", t); q = t / "q.mp4"
        e = subprocess.run(["ffmpeg", "-v", "error", "-i", q, "-c", "copy", "-f", "null", "-"], capture_output=True, text=True).stderr
        pic = [run("ffmpeg", "-v", "error", "-i", x, "-map", "0:v", "-c", "copy", "-f", "framemd5", "-") for x in (film, q)]      # each packet with its time
        ref = t / "ref.mp4"; enc = ["-c:a", "copy"] if str(voice).endswith(".m4a") else ["-c:a", "aac_at", "-b:a", "64k", "-ac", "1", *DB]
        run("ffmpeg", "-v", "error", "-y", "-i", film, "-i", voice, "-map", "0:v", "-map", "1:a", "-c:v", "copy", *enc, "-movflags", "+faststart", ref)
        snd = [run("ffmpeg", "-v", "error", "-i", x, "-map", "0:a", "-c", "copy", "-f", "framemd5", "-") for x in (ref, q)]
        ok = [not e, pic[0] == pic[1], snd[0] == snd[1]]; print("no error:", ok[0], "| pictures the same:", ok[1], f"({pic[0].count(chr(10).encode())} lines) | voice the same:", ok[2]); sys.exit(0 if all(ok) else 1)


def softer(film, out=None):
    """Each block of AAC (mono, one channel element) has its loudness in 8 bits after the first 7. A step is 1.505 dB, so two steps less are 3.01 dB: nothing is compressed again."""
    film = pathlib.Path(film); bin_, js = names(film, out); J = json.loads(js.read_text())
    if J.get("db"): return print(f"{js.name}: done before")
    with tempfile.TemporaryDirectory() as t: join(film, pathlib.Path(t) / "q.mp4", out); Q = (pathlib.Path(t) / "q.mp4").read_bytes()
    snd = track(Q, b"soun"); B = bytearray(bin_.read_bytes()); P = J["plan"]; own = [(0, 0, P[0])]; pos = b = P[0]      # place in the whole, place in the .bin, bytes
    for i in range(1, len(P), 3): pos += P[i + 1]; own.append((pos, b, P[i + 2])); pos += P[i + 2]; b += P[i + 2]
    k = n = low = 0; s = 0
    for o, first, c, _, _ in snd["chunks"]:
        a = o
        for z in snd["size"][first:first + c]:
            while own[k][0] + own[k][2] <= a: k += 1
            q = own[k][1] + a - own[k][0]; assert B[q:q + z] == Q[a:a + z]; v = B[q] << 8 | B[q + 1]
            if v >> 13: sys.exit("not a mono block")      # the first 3 bits: 0 is one channel
            g = v >> 1 & 255
            if g >= 2: v -= 2 << 1; B[q], B[q + 1] = v >> 8, v & 255; n += 1
            else: low += 1
            a += z
    J["db"] = -3; new = bin_.with_name(bin_.name + ".new"); new.write_bytes(B); new.replace(bin_); new = js.with_name(js.name + ".new"); new.write_text(json.dumps(J, separators=(",", ":"))); new.replace(js)
    print(f"{bin_.name}: 3 dB less in {n} blocks" + (f", {low} silent ones stay" if low else ""))


def loud(f):
    import numpy as np
    x = np.frombuffer(run("ffmpeg", "-v", "error", "-i", f, "-map", "0:a", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"), np.float32); n = len(x) // 400
    return len(x) / 8000, np.log10(np.sqrt((x[:n * 400].reshape(n, 400) ** 2).mean(1)) + 1e-3)      # the loudness of each 50 ms


def fits(film, voice):
    import numpy as np
    (a, x), (b, y) = loud(film), loud(voice); n = min(len(x), len(y)); parts = [np.corrcoef(p, q)[0, 1] for p, q in zip(np.array_split(x[:n], 12), np.array_split(y[:n], 12))]
    ok = abs(a - b) < .12 and min(parts) > .8; print(f"{'fits' if ok else 'OTHER VOICE'}: length {a:.2f} and {b:.2f} s, the same loudness {min(parts):.2f} to {max(parts):.2f}"); return ok


if __name__ == "__main__":
    r = {"make": make, "join": join, "test": test, "softer": softer, "fits": fits}[sys.argv[1]](*sys.argv[2:]); sys.exit(0 if r in (None, True) else 1)
