// Systems from Zero: static site on Cloudflare Workers. wrangler.jsonc runs this script first only for /video/* and
// /stage/*; every other path is served straight from the static assets in web/.
//
// 1. The MP4s live on GitHub, as files on the "videos" release of the public repo, not in Cloudflare's asset store
//    (web/.assetsignore keeps them out of every deploy). A lesson video /video/<slug>.mp4 is the release file
//    <slug>.mp4; a concept video (a story video) /video/story/<id>.mp4 is the release file story-<id>.mp4 (one flat
//    list of files on the release, so the prefix keeps the two kinds apart). GitHub answers range requests but labels
//    every download application/octet-stream and as an attachment, and Safari (macOS and iOS) won't play a video
//    labelled that way. So this script fetches the video from GitHub, passes the browser's Range header through, and
//    answers with the right type. Posters (.jpg), captions (.vtt) and the .json of a story video are small and stay in
//    web/video/, so captions come from the site's own origin, which <track> needs.
// 2. Every other file under /video/* and /stage/* (the voice MP3s of a lesson stage) comes from the asset store, which
//    always sends the whole file. A player needs partial answers (206) to seek, and Safari asks for the first two bytes
//    of an audio file and does not play it without a partial answer, so this script cuts the part that was asked for.

import { film } from "./filmjoin.js";

// A remade video replaces its release file under the same URL, so never let Cloudflare cache GitHub's answer
// (it cached an old redirect once and kept serving the replaced file).
const NO_CACHE = { cacheTtl: -1 };
const RELEASE = "https://github.com/arunav-bhattacharya/systems-from-zero/releases/download/videos/";

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    // the films with chapters (web/video/film/): assets in pieces of 8 MiB (tools/filmcut.py), joined here
    if (url.pathname.startsWith("/video/film/")) { const whole = await film(request, env); return whole || assetWithRange(request, env, ctx); }
    const m = /^\/video\/(story\/)?([a-z0-9-]+)\.mp4$/.exec(url.pathname);
    if (!m) return assetWithRange(request, env, ctx);
    return fromRelease(request, (m[1] ? "story-" : "") + m[2] + ".mp4");
  },
};

async function fromRelease(request, name) {
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const upstreamHeaders = {};
    let range = request.headers.get("Range");
    // GitHub's storage refuses suffix ranges ("the last N bytes"), which some players use to read the end of an
    // MP4. Ask for one byte to learn the size, then turn the suffix into an explicit range.
    const suffix = /^bytes=-(\d+)$/.exec((range || "").trim());
    if (suffix) {
      const probe = await fetch(RELEASE + name, { headers: { Range: "bytes=0-0" }, redirect: "follow", cf: NO_CACHE });
      const total = Number((probe.headers.get("Content-Range") || "").split("/")[1]);
      if (!total) return new Response("Video unavailable", { status: 502 });
      range = `bytes=${Math.max(0, total - Number(suffix[1]))}-${total - 1}`;
    }
    if (range) upstreamHeaders["Range"] = range;
    // GitHub redirects to a signed storage URL that changes on every request, so there's nothing to cache by URL.
    const upstream = await fetch(RELEASE + name, { method: request.method, headers: upstreamHeaders, redirect: "follow", cf: NO_CACHE });
    if (upstream.status === 416) {
      const h = { "Accept-Ranges": "bytes" };
      if (upstream.headers.get("Content-Range")) h["Content-Range"] = upstream.headers.get("Content-Range");
      return new Response(null, { status: 416, headers: h });
    }
    if (upstream.status !== 200 && upstream.status !== 206) {
      return new Response(upstream.status === 404 ? "No such video" : "Video unavailable", { status: upstream.status === 404 ? 404 : 502 });
    }

    const headers = new Headers();
    headers.set("Content-Type", "video/mp4");
    headers.set("Accept-Ranges", "bytes");
    // a remade video keeps its URL, so let browsers keep a copy for an hour, not a day
    headers.set("Cache-Control", "public, max-age=3600");
    for (const h of ["Content-Length", "Content-Range", "ETag", "Last-Modified"]) {
      const v = upstream.headers.get(h);
      if (v) headers.set(h, v);
    }
    return new Response(request.method === "HEAD" ? null : upstream.body, { status: upstream.status, headers });
}

const RANGE = /^bytes=(\d*)-(\d*)$/;

async function assetWithRange(request, env, ctx) {
    const res = await env.ASSETS.fetch(request);
    const range = request.headers.get("Range");
    if (!range || res.status !== 200 || !res.body) return withAcceptRanges(res);

    // If-Range: only answer with a part if the file is still the one the browser has
    const ifRange = request.headers.get("If-Range");
    if (ifRange && ifRange !== res.headers.get("ETag") && ifRange !== res.headers.get("Last-Modified")) return withAcceptRanges(res);

    const m = RANGE.exec(range.trim());   // one range only; anything else gets the whole file
    if (!m || (m[1] === "" && m[2] === "")) return withAcceptRanges(res);

    let body = res.body;
    let size = Number(res.headers.get("Content-Length"));
    let buffered = null;
    if (!Number.isFinite(size) || size <= 0) { buffered = await res.arrayBuffer(); size = buffered.byteLength; body = null; }

    let start, end;
    if (m[1] === "") { start = Math.max(0, size - Number(m[2])); end = size - 1; }       // bytes=-500: the last 500
    else { start = Number(m[1]); end = m[2] === "" ? size - 1 : Math.min(Number(m[2]), size - 1); }
    if (start >= size || start > end) {
      if (body) body.cancel();
      return new Response(null, { status: 416, headers: { "Content-Range": `bytes */${size}`, "Accept-Ranges": "bytes" } });
    }

    const length = end - start + 1;
    const headers = new Headers(res.headers);
    headers.set("Content-Range", `bytes ${start}-${end}/${size}`);
    headers.set("Content-Length", String(length));
    headers.set("Accept-Ranges", "bytes");
    if (buffered) return new Response(buffered.slice(start, end + 1), { status: 206, headers });

    const out = new FixedLengthStream(length);
    ctx.waitUntil(copyRange(body, out.writable, start, end + 1));
    return new Response(out.readable, { status: 206, headers });
}

function withAcceptRanges(res) {
  if (res.status !== 200) return res;
  const headers = new Headers(res.headers);
  headers.set("Accept-Ranges", "bytes");
  return new Response(res.body, { status: res.status, statusText: res.statusText, headers });
}

// Copy bytes [from, to) of a stream into a writable stream, then stop reading.
async function copyRange(body, writable, from, to) {
  const reader = body.getReader();
  const writer = writable.getWriter();
  let pos = 0;
  try {
    while (pos < to) {
      const { done, value } = await reader.read();
      if (done) break;
      const s = pos;
      pos += value.byteLength;
      if (pos <= from) continue;
      const a = Math.max(from - s, 0), b = Math.min(to - s, value.byteLength);
      if (b > a) await writer.write(value.subarray(a, b));
    }
    await writer.close();
  } catch (e) {
    try { await writer.abort(e); } catch (_) { /* the browser went away */ }
  } finally {
    reader.cancel().catch(() => {});
  }
}
