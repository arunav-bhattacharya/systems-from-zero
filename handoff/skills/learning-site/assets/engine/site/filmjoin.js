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
