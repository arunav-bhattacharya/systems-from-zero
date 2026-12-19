# Deploy to Cloudflare

The site is static: `web/index.html`, one JSON file per lesson in `web/lessons/`, `web/search.json`, the fonts, and the
voice of each lesson stage in `web/stage/`. `wrangler.jsonc` in the repo root tells Cloudflare to serve the `web/` folder
as a Worker with static assets. The only code is `site/worker.js`, which runs first for `/video/*` and `/stage/*` and
answers HTTP range requests (206 Partial Content), so the videos and the stage voice play in Safari and seek in every
browser. There is no sign-in: anyone with the link can read every lesson, and each visitor's progress is saved in their
own browser (`localStorage`, key `sfz-v1`).

## Where the media live

| Files | Where | Served by |
|---|---|---|
| Lesson videos (narrated Manim): `web/video/<slug>.mp4` | GitHub release `videos`, file `<slug>.mp4` | `site/worker.js` fetches it from GitHub and passes the Range header through |
| Concept videos (story videos): `web/video/story/<id>.mp4` | GitHub release `videos`, file `story-<id>.mp4` | the same, `/video/story/<id>.mp4` maps to `story-<id>.mp4` |
| Posters, captions, story `.json`: `web/video/*.jpg`, `*.vtt`, `web/video/story/*.{jpg,vtt,json}` | Cloudflare assets | `site/worker.js`, with byte ranges |
| Stage voice: `web/stage/<id>/*.mp3` (copied from `content/stage/<id>/` by the build) | Cloudflare assets | `site/worker.js`, with byte ranges |

`web/.assetsignore` keeps every MP4 out of the deploy.

**Decision (December 2026): the concept-video MP4s follow the lesson videos onto the GitHub release.** JVM Workbench keeps
its story MP4s in the asset store (each under the 25 MiB limit of one asset; `videos/story/render.sh` still keeps each
file under 25 MiB). Here the lesson videos already live on the release behind the worker, so one place for all MP4s is
simpler than two: one upload path (`tools/ship.sh`), one `.assetsignore` rule, one worker branch, no asset-size limit to
watch, and a deploy that never uploads hundreds of MB of video. The release holds one flat list of files, so a story
video gets the prefix `story-`, which keeps it apart from a lesson video with the same name. The site counts a concept
video only when its four files exist (`web/video/story/<id>.mp4`, `.jpg`, `.vtt`, `.json`), and `tools/ship.sh` uploads
each finished story MP4 that the release does not have yet:

```bash
tools/ship.sh "Concept video for txn-07" txn-07
```

A remade video keeps its link: name its file after `--` and the upload replaces the file of the same name on the release
(`tools/ship.sh "Remake the 2PC video" txn-07 -- web/video/two-phase-commit.mp4`, or by hand:
`gh release upload videos web/video/<slug>.mp4 --clobber`). After a new media folder goes live, check that it answers
`206` (`curl -sI -H 'Range: bytes=0-1' <site>/video/story/txn-07.mp4 | head -1`).

Cloudflare's dashboard changes now and then, so button names may differ a little from these steps.

## Option A: GitHub Actions deploys on every push (set up once)

The repo has `.github/workflows/ci.yml`. On every push to `main` it validates the lessons, checks that the
committed `web/` matches a fresh build, runs every lab's reference solutions, and then runs `wrangler deploy`.
The deploy step needs two secrets from your Cloudflare account:

1. Create an API token. In the Cloudflare dashboard, open **My Profile** → **API Tokens** → **Create Token**,
   use the **Edit Cloudflare Workers** template, pick your account, then **Create Token**. Copy it (it is shown once).
2. Find your Account ID under **Workers & Pages** (right-hand panel).
3. In the GitHub repo, open **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
   and add `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID`.
4. Push to `main`, or open **Actions** → **ci** → **Run workflow**.

Without the secrets, the deploy step is skipped and the checks still run.

## Option B: let Cloudflare watch the repo

In **Workers & Pages** → **Create** → **Import a repository**, pick this repo, set the production branch to `main`,
no build command, deploy command `npx wrangler deploy`, root directory `/`. Use this instead of Option A, not as well.

## Option C: deploy from your Mac

```bash
npx wrangler login
```

```bash
npx wrangler deploy
```

`wrangler login` opens a browser to approve access once. `wrangler deploy` prints the site's URL at the end.

## Changing the course later

1. Edit lessons in `content/lessons/<id>.json` (or the site in `site/`).
2. Check and rebuild (`site/build.py` needs `pip install markdown pygments`; when this `python3` lacks them, it runs
   itself again with a Python that has them, such as `/usr/local/bin/python3`, or `SITE_PY`):

   ```bash
   python3 site/validate.py --all
   ```

   ```bash
   python3 site/build.py
   ```

3. Commit `content/` and `web/` together and push. Or commit `content/` and let `tools/ship.sh` build from the commit,
   check one page, commit `web/`, push, upload new MP4s to the release and deploy:

   ```bash
   tools/ship.sh "<message>" <lesson id>
   ```

## If something goes wrong

- "Worker name does not match": make the dashboard name and `"name"` in `wrangler.jsonc` the same.
- The page shows old content: run `python3 site/build.py` and commit `web/`.
- A lesson says "Couldn't load this lesson": its `web/lessons/<id>.json` is missing; rebuild and commit.
