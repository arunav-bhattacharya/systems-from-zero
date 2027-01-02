# The work of the two Macs

For a Claude Code session on the Mac, in `~/workspace/claude-code/systems-from-zero`. The owner, 31 December 2026: "The voice and video rendering can happen on the 2 Macs, but the rest can happen on Duet".

Start each round with `git pull --rebase` on the branch `handoff/systems-from-zero`. Only one session works in this folder. Before a heavy job, look what runs, and use the locks (`~/.cache/afz-redo`).

## Job 1: voice and times, when `QUEUE.md` says "words ready"

1. `python3 tools/ready.py <id> words`. If it says NOT READY, write the reason into the row and stop.
2. `python3 build/engine/engine/cv.py videos/films/<id> voice time` (many lessons: `tools/filmq.py voice`, `tools/filmq.py time`).
3. The voice of the diagram and the sound for "Listen to this lesson": `site/stagevoice.py`, `tools/stageq.py`.
4. `bash handoff/scripts/times.sh out <id>`. Commit `handoff/times/<id>/`, `content/stage/<id>/`, and the row. Push.

- After `hearfilm.py`, run `handoff/scripts/hearnumbers.py ID` too: it compares each spoken number (hearfilm leaves numbers out). On found-03 the voice said "two servers can do one" in place of "one thousand". Hear a new take in pieces between its pauses: a listener that knows the full text guesses the missing word. If the recording is right and only the cut is wrong (a number of one sentence stands at the start of the next one), `handoff/scripts/recut.py ID STEP` lists the pauses, and `recut.py ID STEP T1 T2 ...` cuts there; then `filmq.py time`. If the voice runs two sentences together, make a new take.
## Job 1b: a lesson that Duet has drawn with estimated times (since 1 January 2027, evening)

`git pull --rebase` first. `QUEUE.md` says "drawn, estimated times ... READY scenes". Then, two lessons side by side:

0. Before the voice: if the notes have the part "## For the Mac", run `brief/runs/ID/mac.sh`, and repair each sentence and picture whose number changed. For found-04, let a fresh reader and a fresh checker look first: it is the first lesson that Duet made in this way.
1. `tools/filmq.py voice --far ID`, `tools/stageq.py ID --now`, then `tools/filmq.py time --far ID`. Hear all: `hearstage.py`, `hearfilm.py`, `hearnumbers.py` (in `handoff/scripts/`).
2. `tools/far.sh ID slides check empty scan`. Look at every slide with its sentence: the moments moved by some tenths of a second. Repair what is late or too early, here on the Mac.
3. `handoff/scripts/closecheck.sh`, `tools/filmq.py time --far ID` if its mark is missing, `tools/filmq.py render --far ID`, `filmlook.sh`, `flash.py`.
4. Preview (`relref.sh`, `preview.sh`), tracker, then ask the owner for the release of the group in one message.

## Job 2: render and release, when `QUEUE.md` says "drawn and checked"

1. The record `videos/films/checks/<id>.txt` must fit the files: the engine refuses the render if not. Then the lesson goes back to the cloud.
2. `python3 build/engine/engine/cv.py videos/films/<id> render frames listen publish` (many: `tools/filmq.py render`, on the second Mac: `tools/far.sh`).
3. Look at the finished film. `tools/filmstore.py add <id>`, `copy`, `verify`.
4. Release only after the yes of the owner to the list of stories (STOP 2): `tools/ship.sh --dry`, then `SFZ_RELEASE=yes tools/ship.sh "<message>" <id>`. Then `tools/sitecheck.py` on the live site.
5. Fill in the row, commit, push.

The release stays on the Mac: the films are not in git, each deploy replaces all files of the site, and the sign-in for Cloudflare is only there.

## Two lessons side by side (the owner, 1 January 2027: "you can leverage Mac 2 to get things done faster")

- Two lessons are in work at the same time, from two different subjects. While one is drawn, the next one is written.
- This Mac: the tests with Docker and Java, the words, the drawings, the release.
- Docker on Mac 2: it is there (Colima, 10 processors, 20 GB, `postgres:18`, `redis:8.10.3`), only outside the path of ssh: first `export PATH=/opt/homebrew/bin:$PATH`. So a database lab can run there too. Other courses use the same Docker: stop only your own containers, and measure times only when the Mac is quiet.
- Mac 2: each voice (`tools/filmq.py voice --far ID`), each render (`tools/filmq.py render --far ID`), and the heavy checks of a drawn film: `tools/far.sh ID slides check empty scan`. It brings the slides back.
- After the voice: `tools/filmq.py time ID`, and not the engine directly. The render lane waits until this lane has marked the times. For shard-01 it waited 18 minutes for nothing.
- Only one job for one film at a time, because `far.sh` copies the work folder of the film there and back.
- Preview and release while other lessons are in work: `tools/relref.sh <live commit> <unfinished ids>`, then `SFZ_REF=$(cat build/release.ref) tools/preview.sh "..."` or `tools/ship.sh`. The live commit stands in `HANDOFF.md`.
- After each render: `~/.cache/afz-redo/asr-venv/bin/python handoff/scripts/flash.py web/video/film/ID.mp4` (27 s) looks for a broken spot, for example a letter that is wrong in one picture. Look at each spot that it names: most are a dot that flies or a cursor. All 19 films were looked at on 1 January 2027, and none has a broken spot.
