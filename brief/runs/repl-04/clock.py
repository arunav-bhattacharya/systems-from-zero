#!/usr/bin/env python3
"""Give the databases of film.sh the clock of the story (Monday, 14 December 2026), without a change of the clock of the computer.
It compiles three small functions (gettimeofday, clock_gettime, time) with clang for Linux on arm64, and writes them as a shared library.
PostgreSQL loads it with LD_PRELOAD. The functions ask the kernel for the time and add the seconds that stand in the file /clock/offset.
Run: python3 clock.py OUTFILE      (needs clang; no linker)"""
import pathlib, struct, subprocess, sys, tempfile
C = r"""
typedef long L;
static inline L sys(L n, L a, L b, L c, L d) {
  register L x8 asm("x8") = n; register L x0 asm("x0") = a; register L x1 asm("x1") = b; register L x2 asm("x2") = c; register L x3 asm("x3") = d;
  asm volatile("svc 0" : "+r"(x0) : "r"(x8), "r"(x1), "r"(x2), "r"(x3) : "memory"); return x0; }
static inline L off(void) {
  volatile char p[16]; p[0]='/';p[1]='c';p[2]='l';p[3]='o';p[4]='c';p[5]='k';p[6]='/';p[7]='o';p[8]='f';p[9]='f';p[10]='s';p[11]='e';p[12]='t';p[13]=0;
  L f = sys(56, -100, (L)p, 0, 0); if (f < 0) return 0;
  volatile char b[24]; L n = sys(63, f, (L)b, 23, 0); sys(57, f, 0, 0, 0);
  L v = 0, s = 1; for (L i = 0; i < n; i++) { char c = b[i]; if (c == '-') s = -1; else if (c >= '0' && c <= '9') v = v * 10 + (c - '0'); }
  return s * v; }
int clock_gettime(int k, L *t) { L r = sys(113, k, (L)t, 0, 0); if (r) return -1; if (k == 0 || k == 5) t[0] += off(); return 0; }
int gettimeofday(L *t, void *z) { L v[2]; sys(113, 0, (L)v, 0, 0); if (t) { t[0] = v[0] + off(); t[1] = v[1] / 1000; } return 0; }
L time(L *t) { L v[2]; sys(113, 0, (L)v, 0, 0); L r = v[0] + off(); if (t) *t = r; return r; }
"""
d = pathlib.Path(tempfile.mkdtemp()); (d / "c.c").write_text(C)
subprocess.run(["clang", "-target", "aarch64-linux-gnu", "-O1", "-fPIC", "-ffreestanding", "-fno-builtin", "-fno-stack-protector", "-fno-vectorize", "-fno-slp-vectorize", "-fno-asynchronous-unwind-tables", "-c", str(d / "c.c"), "-o", str(d / "c.o")], check=True)
o = (d / "c.o").read_bytes(); shoff = struct.unpack_from("<Q", o, 0x28)[0]; n, strx = struct.unpack_from("<HH", o, 0x3C)
S = [struct.unpack_from("<IIQQQQIIQQ", o, shoff + 64 * i) for i in range(n)]; name = lambda s: o[S[strx][4] + s[0]:].split(b"\0")[0].decode()
T = next(s for s in S if name(s) == ".text"); text = o[T[4]:T[4] + T[5]]; ti = S.index(T)
assert not [s for s in S if s[1] in (4, 9) and s[7] == ti and s[5]], "the code has relocations"
Y = next(s for s in S if s[1] == 2); ys = S[Y[6]]; syms = {}
for i in range(Y[5] // 24):
    a, info, _, shn, v, sz = struct.unpack_from("<IBBHQQ", o, Y[4] + 24 * i)
    if info == 0x12 and shn == ti: syms[o[ys[4] + a:].split(b"\0")[0]] = (v, sz)
strs = b"\0"; ent = []
for k, (v, sz) in syms.items(): ent.append((len(strs), v, sz)); strs += k + b"\0"
so = len(strs); strs += b"libclock.so\0"
base = 64 + 56 * 3; pad = lambda x, a: x + b"\0" * (-len(x) % a)
symoff = base; symb = 24 * (len(ent) + 1); stroff = symoff + symb; strb = pad(strs, 8); hoff = stroff + len(strb)
m = len(ent) + 1; h = pad(struct.pack("<II", 1, m) + struct.pack("<I", 1) + struct.pack(f"<{m}I", 0, *[i + 1 if i + 1 < m else 0 for i in range(1, m)]), 16)
toff = hoff + len(h); body = pad(text, 16); doff = (toff + len(body) + 4095) // 4096 * 4096
dyn = b"".join(struct.pack("<QQ", *x) for x in [(14, so), (4, hoff), (5, stroff), (6, symoff), (10, len(strs)), (11, 24), (0, 0)])
sym = b"\0" * 24 + b"".join(struct.pack("<IBBHQQ", a, 0x12, 0, 1, toff + v, sz) for a, v, sz in ent)
eh = b"\x7fELF\x02\x01\x01" + b"\0" * 9 + struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 64, 0, 0, 64, 56, 3, 64, 0, 0)
ph = struct.pack("<IIQQQQQQ", 1, 5, 0, 0, 0, toff + len(body), toff + len(body), 65536) + struct.pack("<IIQQQQQQ", 1, 6, doff, doff + 65536, doff + 65536, len(dyn), len(dyn), 65536) + struct.pack("<IIQQQQQQ", 2, 6, doff, doff + 65536, doff + 65536, len(dyn), len(dyn), 8)
f = eh + ph + sym + strb + h + body; f += b"\0" * (doff - len(f)) + dyn
pathlib.Path(sys.argv[1]).write_bytes(f); print(sys.argv[1], len(f), "bytes,", ", ".join(k.decode() for k in syms))
