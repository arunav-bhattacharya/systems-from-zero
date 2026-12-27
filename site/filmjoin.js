// filmjoin.js: one film for the viewer, from the pieces that tools/filmcut.py made for the upload.
//
// Cloudflare takes no static file over 25 MiB, and a film in 1440p has 25 to 45 MiB. filmcut.py cuts it into
// NAME.mp4.p00, .p01 ... and lists the sizes in /film-pieces.json. This file joins them: the browser asks for one mp4 and
// gets one mp4, also for a part of it (206). It opens a piece only when the ones before it are sent, and only the pieces
// that the range touches. From AI Engineer from zero (worker/index.js), where it is live and was tested over the cuts in
// Chrome and in the engine of Safari.
//
// Use, in the worker of the site (wrangler.jsonc: "run_worker_first" must have the folder of the films):
//   import { film } from "./filmjoin.js";
//   const whole = await film(request, env); if (whole) return whole;      // null: the film is one file, or it is no film

let LIST = null;   // path -> sizes of the pieces, kept for the life of the isolate; a failed read is not kept
async function piecesOf(env, url) {
  if (!LIST) {
    const r = await env.ASSETS.fetch(new Request(url.origin + "/film-pieces.json"));
    if (r.status === 404) LIST = {}; else if (r.ok) LIST = await r.json(); else return null;
  }
  return LIST[decodeURIComponent(url.pathname)] ?? null;
}

export async function film(request, env) {
  const url = new URL(request.url);
  if (!url.pathname.endsWith(".mp4") || (request.method !== "GET" && request.method !== "HEAD")) return null;
  if (url.pathname.endsWith(".voice.mp4")) {
    const v = await voiced(request, env, url); if (v && v.ok) v.headers.set("cache-control", "public, max-age=604800");
    return v;
  }
  const parts = await piecesOf(env, url).catch(() => null);
  if (!parts) return null;
  const out = await joined(request, env, url, parts);
  if (out.ok) out.headers.set("cache-control", "public, max-age=604800");
  return out;
}

const fixed = (s, n) => {   // a fixed length gives the response a content-length
  if (typeof FixedLengthStream !== "function") return s;
  const f = new FixedLengthStream(n); s.pipeTo(f.writable).catch(() => {}); return f.readable;
};
// Bytes a .. a+n-1 of the asset stream. A BYOB reader skips the start in 1 MB reads (a few calls, little CPU), then the
// range goes out in 256 KB reads, and the read stops after the last byte; a range to the end hands on the rest of the
// stream as it is. Without BYOB reads, a TransformStream does the same chunk by chunk.
// raw: without a fixed length, for a range that goes on in the next piece (two fixed lengths one after the other block each other).
async function slice(body, a, n, size, raw) {
  const end = raw ? (s) => s : fixed;
  let r;
  try { r = body.getReader({ mode: "byob" }); } catch { return sliceChunks(body, a, n, end); }
  if (typeof r.readAtLeast !== "function") { r.releaseLock(); return sliceChunks(body, a, n, end); }
  for (let skip = a; skip > 0;) {
    const len = Math.min(skip, 1 << 20), { value, done } = await r.readAtLeast(len, new Uint8Array(len));
    if (done || !value) break;
    skip -= value.byteLength;
  }
  if (a + n >= size) { r.releaseLock(); return end(body, n); }
  let left = n;
  return end(new ReadableStream({
    async pull(ctrl) {
      const len = Math.min(left, 1 << 18), { value, done } = await r.readAtLeast(len, new Uint8Array(len));
      if (done || !value || !value.byteLength) { ctrl.close(); r.cancel().catch(() => {}); return; }
      left -= value.byteLength; ctrl.enqueue(value);
      if (left <= 0) { ctrl.close(); r.cancel().catch(() => {}); }
    },
    cancel(why) { r.cancel(why).catch(() => {}); },
  }), n);
}

function sliceChunks(body, a, n, end = fixed) {
  let pos = 0, left = n;
  const out = body.pipeThrough(new TransformStream({
    transform(chunk, ctrl) {
      const s = pos; pos += chunk.byteLength;
      if (pos <= a || left <= 0) return;
      const from = Math.max(0, a - s), part = chunk.subarray(from, from + Math.min(left, chunk.byteLength - from));
      left -= part.byteLength; ctrl.enqueue(part);
      if (left <= 0) ctrl.terminate();   // cancels the rest of the asset read
    },
  }));
  return end(out, n);
}

async function joined(request, env, url, parts) {
  const size = parts.reduce((a, b) => a + b, 0), h = new Headers({ "content-type": "video/mp4", "accept-ranges": "bytes" });
  const m = /^bytes=(\d*)-(\d*)$/.exec((request.headers.get("range") || "").trim()), part = m && (m[1] || m[2]);
  const a = !part ? 0 : m[1] ? +m[1] : Math.max(0, size - +m[2]), b = part && m[1] && m[2] ? Math.min(+m[2], size - 1) : size - 1;
  if (a >= size || a > b) { h.set("content-range", `bytes */${size}`); return new Response(null, { status: 416, headers: h }); }
  if (part) h.set("content-range", `bytes ${a}-${b}/${size}`);
  const status = part ? 206 : 200;
  if (request.method === "HEAD") { h.set("content-length", String(b - a + 1)); return new Response(null, { status, headers: h }); }
  const jobs = []; let at = 0;
  parts.forEach((n, i) => { const from = Math.max(a, at), to = Math.min(b, at + n - 1); if (from <= to) jobs.push([i, from - at, to - from + 1, n]); at += n; });
  const open = async ([i, from, n, whole]) => {
    const res = await env.ASSETS.fetch(new Request(`${url.origin}${url.pathname}.p${String(i).padStart(2, "0")}`));
    if (res.status !== 200) throw new Error("a piece is missing");
    return from === 0 && n === whole ? res.body : slice(res.body, from, n, whole, true);
  };
  let first; try { first = await open(jobs[0]); } catch { return new Response("not found", { status: 404 }); }
  if (jobs.length === 1) return new Response(fixed(first, b - a + 1), { status, headers: h });
  const pipe = typeof FixedLengthStream === "function" ? new FixedLengthStream(b - a + 1) : new TransformStream();
  (async () => {
    for (let i = 0; i < jobs.length; i++) await (i ? await open(jobs[i]) : first).pipeTo(pipe.writable, { preventClose: true });
    await pipe.writable.close();
  })().catch((e) => pipe.writable.abort(e).catch(() => {}));      // the viewer closed the page, or jumped to another place
  return new Response(pipe.readable, { status, headers: h });
}

// SLUG.voice.mp4, the film with the voice alone (for another score, or none): its pictures are the bytes of SLUG.mp4, and
// SLUG.voice.bin has only what is different. SLUG.voice.json is the plan. From AI Engineer from zero (worker/index.js).
const PLANS = new Map();
class Tap {   // a stream that gives exactly the bytes that it is asked for. open(i) is its next part, or null
  constructor(open) { this.open = open; this.i = 0; this.r = null; this.rest = null; }
  async read(n) {   // 1 to n bytes
    if (this.rest) { const v = this.rest.subarray(0, n); this.rest = this.rest.byteLength > n ? this.rest.subarray(n) : null; return v; }
    for (;;) {
      if (!this.r) {
        const body = await this.open(this.i++); if (!body) throw new Error("the film ends too early");
        try { this.r = body.getReader({ mode: "byob" }); this.byob = typeof this.r.readAtLeast === "function"; if (!this.byob) { this.r.releaseLock(); this.r = body.getReader(); } }
        catch { this.byob = false; this.r = body.getReader(); }
      }
      const { value, done } = this.byob ? await this.r.readAtLeast(n, new Uint8Array(n)) : await this.r.read();
      if (value && value.byteLength) { if (value.byteLength <= n) return value; this.rest = value.subarray(n); return value.subarray(0, n); }
      if (done) this.r = null;
    }
  }
  stop() { if (this.r) this.r.cancel().catch(() => {}); }
}
async function voiced(request, env, url) {
  const stem = url.pathname.slice(0, -10), get = (p) => env.ASSETS.fetch(new Request(url.origin + p));
  let J = PLANS.get(stem);
  if (!J) { const res = await get(stem + ".voice.json"); if (res.status !== 200) return null; J = await res.json(); PLANS.set(stem, J); }
  const size = J.size, P = J.plan, h = new Headers({ "content-type": "video/mp4", "accept-ranges": "bytes" });
  const m = /^bytes=(\d*)-(\d*)$/.exec((request.headers.get("range") || "").trim()), part = m && (m[1] || m[2]);
  const a = !part ? 0 : m[1] ? +m[1] : Math.max(0, size - +m[2]), b = part && m[1] && m[2] ? Math.min(+m[2], size - 1) : size - 1;
  if (a >= size || a > b) { h.set("content-range", `bytes */${size}`); return new Response(null, { status: 416, headers: h }); }
  if (part) h.set("content-range", `bytes ${a}-${b}/${size}`);
  const status = part ? 206 : 200, all = b - a + 1;
  if (request.method === "HEAD") { h.set("content-length", String(all)); return new Response(null, { status, headers: h }); }
  // the place of byte a: in block k, `left` bytes of it are still to come. Even blocks are from the .bin, odd ones from the film
  const len = (k) => k === 0 ? P[0] : k % 2 ? P[(k - 1) / 2 * 3 + 2] : P[k / 2 * 3], blocks = 1 + (P.length - 1) / 3 * 2;
  let k = 0, pos = 0, own = 0, film = P.length > 1 ? P[1] : 0;
  while (pos + len(k) <= a) { pos += len(k); if (k % 2) film += len(k); else own += len(k); k++; }
  const into = a - pos; if (k % 2) film += into; else own += into;
  let left = len(k) - into, togo = all;
  const url2 = new URL(url); url2.pathname = stem + ".mp4"; const sizes = await piecesOf(env, url2), pieces = Array.isArray(sizes) ? sizes : [J.film];
  let first = 0, off = film; while (first < pieces.length - 1 && off >= pieces[first]) off -= pieces[first++];
  const cut = async (p, from, whole) => { const res = await get(p); if (res.status !== 200) throw new Error("a part is missing"); return from ? slice(res.body, from, whole - from, whole, true) : res.body; };
  const F = new Tap((i) => first + i < pieces.length ? cut(stem + ".mp4" + (Array.isArray(sizes) ? ".p" + String(first + i).padStart(2, "0") : ""), i ? 0 : off, pieces[first + i]) : null);
  const ownAll = P.reduce((s, x, i) => i % 3 ? s : s + x, 0), B = new Tap((i) => i ? null : cut(stem + ".voice.bin", own, ownAll));
  const out = new ReadableStream({
    async pull(ctrl) {
      while (left === 0 && k < blocks - 1) left = len(++k);
      const v = await (k % 2 ? F : B).read(Math.min(left, togo, 1 << 18));
      left -= v.byteLength; togo -= v.byteLength; ctrl.enqueue(v);
      if (togo <= 0) { ctrl.close(); F.stop(); B.stop(); }
    },
    cancel() { F.stop(); B.stop(); },
  });
  return new Response(fixed(out, all), { status, headers: h });
}
