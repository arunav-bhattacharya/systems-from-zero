# Systems from Zero

A 158-lesson course on the systems under a backend service, organized by concept rather than by product. It starts with what we ask of a data system and the network and operating system underneath, then works up from one machine (data models, SQL, storage engines, caches, encodings) to many (replication, partitioning, transactions, faults and clocks, consensus) and to data in motion (logs, streams, batch, derived data and the ethics of it). Products such as PostgreSQL, Cassandra, DynamoDB, MongoDB, Redis, Kafka, Spark and Iceberg appear inside the concept they illustrate, with a few lessons that take one system apart end to end. One lesson a day, about 40 minutes each, with a lab you run on your laptop and tests that tell you when it works.

| # | Part | Track | Lessons | Lab modules |
|---|---|---|---|---|
| 1 | Foundations | What data systems are for | 6 | `sim` |
| 2 | Foundations | Computer networking | 12 | `net` |
| 3 | Foundations | Operating systems | 12 | `os` |
| 4 | Data on one machine | The relational model and SQL | 10 | `sql` |
| 5 | Data on one machine | Data models beyond tables | 9 | `nosql`, `sql` |
| 6 | Data on one machine | Storage engines and query execution | 14 | `internals`, `sql`, `nosql` |
| 7 | Data on one machine | Caching and in-memory data | 10 | `redis` |
| 8 | Data on one machine | Encoding, APIs and workflows | 5 | `flow` |
| 9 | Data across machines | Replication | 8 | `sim`, `sql`, `nosql` |
| 10 | Data across machines | Partitioning | 9 | `sim`, `nosql` |
| 11 | Data across machines | Transactions | 8 | `sql`, `internals`, `redis`, `nosql` |
| 12 | Data across machines | Faults, time and truth | 8 | `sim`, `redis` |
| 13 | Data across machines | Consistency and consensus | 6 | `sim`, `internals` |
| 14 | Moving and deriving data | Messaging and logs | 12 | `kafka`, `redis` |
| 15 | Moving and deriving data | Stream processing | 8 | `sql`, `kafka`, `sim`, `bigdata` |
| 16 | Moving and deriving data | Batch processing and analytics | 15 | `bigdata`, `sim` |
| 17 | Moving and deriving data | Derived data and doing right | 6 | `sim` |

Each lesson has a warm-up question to answer before reading, short parts that each end in a "Try it" you run on your own machine, at least one figure or interactive diagram (a step-through of the mechanism, or a scheduler you drive by hand), a worked example, a lab with tests, a from-memory drill, and a 5-question quiz. One quiz question always comes from an earlier lesson.

The site has the form of [JVM Workbench](https://jvm-workbench.ai-arunav.workers.dev) (the Origin design system):

- **Lesson pages** in three groups: the lesson diagram (when a lesson has one), "Lesson and practice", and "Recap and references", with the same groups in the contents on the right. The interactive diagrams of the first site (step-through diagrams and schedulers you drive by hand) stay in the parts. Each page ends with the date the facts were checked.
- **Videos**: two playlists on one page (`#videos`). Lesson videos (`#videos/lessons`) are the narrated animations of `content/videos.json` (2560x1440, about two minutes each, with captions), in course order; each also sits at the top of the section it explains. Concept videos (`#videos/concept`) are story videos that explain the whole idea of a concept lesson (`content/concept.json`, `brief/STORY.md`); each also has a block on its lesson page. Each video has its own address, and each playlist keeps its place.
- **Cheat sheets**: a home (`#cheatsheets`) with each track's sheet and its topics, and one page per track (`#cheatsheets/<track>`).
- A **glossary**, a **set-up page** for the labs, a **search** over every lesson, lab, quiz, sheet and term, and a **35-minute focus timer** (learn 20, practice 15).
- A **Style menu**: theme (light by default), accent, paper, fonts (Inter by default; Literata, IBM Plex Sans and CMU Serif, the faces of the first look, are choices), sizes, weights and the code theme. The choice stays in the browser.

There is no sign-in. Progress (lessons done, quiz scores, notes) is saved in the browser (`localStorage`, key `sfz-v1`); to move it between devices, use "Copy my progress" and "Import" on the progress page (`#progress`, linked from the course map). Old addresses keep working: every old lesson and track id of `content/course.json` "redirects", and `#sheets`, `#plan`, `#review` and `#practice` (the last two go to the home page: the site no longer has review cards or a practice page).

## Do the labs

You need JDK 25 (plus JDK 21 for the big data labs, which run Spark 4.1) and Docker.

```bash
cd labs
./gradlew :os:solutionTest                                  # proves the setup works (no Docker needed)
./gradlew :sql:test --tests 'sfz.sql.l03.*'                 # lesson sql-03's lab, against your code
./gradlew :kafka:solutionTest --tests 'sfz.msg.l07.*'     # the same tests against the reference answers
docker compose -f env/labbox.yml run --rm box               # a Linux shell with strace, tcpdump, ss, tc, dig
docker compose -f env/postgres.yml up -d                    # Postgres 18 for the SQL Try-its
```

Each lab module is one toolchain (`sim` is plain-Kotlin simulations, `flow` is encodings, gRPC and Temporal, the others are named for what they run), and a lesson's code lives in package `sfz.<track>.l<NN>` of the module it needs. Every module has `src/main` (exercises), `src/test` (the tests), `src/demo` (Try-it programs) and `src/solution` (reference answers with the same names). `test` runs the tests against your code; `solutionTest` runs the same tests against the answers. Labs that need a real Postgres, Kafka, Redis, MongoDB or Cassandra start it with Testcontainers. `labs/env/` holds the Compose files the Try-it steps use.

## Build the site

```bash
pip install markdown pygments
python3 site/validate.py --all    # checks every lesson (format 1 and format 2) against the brief
python3 site/build.py             # writes web/index.html, web/lessons/*.json, web/search.json, web/fonts/, web/stage/
python3 -m http.server 8765 --directory web    # look at it on http://localhost:8765
```

`site/build.py` reads both shapes of a lesson record: format 1 (the first course: opening, closing, sections with figures, steppers and sims) and format 2 (`brief/LESSON2.md`: before, analogy, in_your_world, mistake, figures with a phone drawing, and the lesson diagram `stage`). When `python3` has no `markdown` module, the script runs itself again with a Python that has it. `web/` is committed, so deploying needs no build step. `tools/ship.sh` builds from the commit, checks one page, commits `web/`, pushes, uploads new MP4s to the release and deploys.

Tools for the redo (format 2, stages, story videos): `site/lessoncheck.py` (the text rules, run by `validate.py`), `site/figshot.cjs` and `tools/pagefig.cjs` (figures, wide and phone, light and dark), `site/isofig.cjs` and `site/kit/` (isometric figures), `site/stage/` (the lesson-diagram engine), `site/stageshot.cjs`, `site/stagevoice.py` (the stage voice), `site/storydeck.py`, `videos/story/render.sh` and `tools/renderq.sh` (story videos), `brief/gen/fig2.py` and `brief/gen/flat.py` (figure kits).

## Deploy to Cloudflare

Step-by-step instructions are in [DEPLOY.md](DEPLOY.md). In short, the site is a Cloudflare Worker that serves `web/` as static assets (`wrangler.jsonc`); a small script, `site/worker.js`, runs only for `/video/*` and `/stage/*`. The MP4s aren't uploaded to Cloudflare (`web/.assetsignore` leaves them out): they live on this repo's [`videos` release](https://github.com/arunav-bhattacharya/systems-from-zero/releases/tag/videos), lesson videos as `<slug>.mp4` and concept videos as `story-<id>.mp4`, and the worker fetches each one from GitHub, passes byte-range requests through and labels it `video/mp4` (GitHub labels every download as a generic binary, which Safari won't play). Posters and captions stay in `web/video/`; the worker answers range requests for them and for the stage voice (`/stage/*`) too. When a video is remade, replace its file on the release with `gh release upload videos web/video/<slug>.mp4 --clobber`; its link doesn't change. Either connect this repo in the Cloudflare dashboard with deploy command `npx wrangler deploy`, add `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` as repository secrets so the `ci` workflow deploys after the checks pass, or run `npx wrangler deploy` from the repo root.

## What is in this repo

| Folder | What it holds |
|---|---|
| `content/course.json` | Parts, tracks, lesson order and redirects from the old lesson ids |
| `content/lessons/` | One JSON file per lesson |
| `content/tracks/` | Track intro, cheat sheet, recap and track quiz |
| `labs/` | The Gradle project with every exercise, test, demo and solution, plus `env/` Compose files and the lab box image |
| `site/` | `build.py`, `validate.py`, `app.js`, `style.css`, `origin-style.js` (the Style menu), `worker.js`, `stage/` (the lesson diagram), `kit/` and the check tools |
| `web/` | The built site that Cloudflare serves |
| `videos/` | Manim scenes, the narration kit (Kokoro voice) and the render and audio-check scripts; see `videos/README.md`. `videos/story/` makes the story videos (`render.sh`) |
| `content/videos.json` | Which video sits in which lesson section |
| `brief/` | The writing brief every lesson follows, the concept-rewrite addendum and the concept map (where each lesson came from) |
| `research_notes/`, `reports/` | Fact-checked research behind the lessons (versions as of November 2026) |

All company names, people and numbers in examples are made up.
