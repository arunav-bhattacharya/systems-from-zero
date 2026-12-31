# A new computer, a new site

## The computer

Run `python3 $CV DIR doctor`. It says what is missing. Ask him before you install: `setup` downloads Python packages, playwright-core, and at the first use the voice model and the speech model (about 4 GB).

| Need | For | Where it works |
|---|---|---|
| ffmpeg, Node 20 or newer, Google Chrome | Stills, checks, the video | macOS, Linux |
| numpy, scipy | The score | All |
| faster-whisper, soundfile | The time of each word, the speech check | All |
| mlx-audio and the my-clone-voices skill | The voice | A Mac with Apple Silicon |

The Python packages go into `~/.cache/concept-video/venv`. If this computer already has them in another place, name that place in `cv.json` and download nothing.

**A second Mac.** It can record or render one video while this one does another. Copy the story folder and the work folder with `rsync`, run the stage there over `ssh`, and copy the result back. Never copy a story folder back over the one that a writer changes. Keep the second Mac on power, and ask him before the first use.

No Apple Silicon: run `voice` on his Mac, copy the folder `voice/` of the work folder, and go on here. The other stages do not need the voice model.

## The site

Put one `cv.json` above the folders of the videos. All keys can stay out; these are the ones that a site usually sets:

```json
{
  "work": "../.work/{lesson}",
  "publish": "../web/video/{lesson}",
  "limit_mb": 48,
  "style": 2,
  "terminal": "zsh",
  "records": "checks",
  "python": {"voice": "~/.cache/concept-video/venv/bin/python"},
  "say": {"SQL": "sequel"},
  "avoid": "\\bchapter \\d+\\b",
  "shared": ["cast.js"],
  "font": "Google Sans Flex",
  "mono": "Maple Mono Normal",
  "score": "soft marimba",
  "hand": "Hanken Grotesk",
  "page": "#FFFFFF"
}
```

- `style`: 2 is the look of all new films: drawn people, drawn openings, titles in the hero colour, the counter without "Step". Without this key a film keeps its old look. Never mix both in one film: after a change of `style`, run `time`, and film all steps again.
- `terminal`: `"zsh"` is the look of all new films: oh-my-zsh, with the colours of fast-syntax-highlighting for the commands. `"homebrew"`, or no key, is the old green on black, so an old film does not change when it is made again. The key can also stand in `story.json`. A film with `"zsh"` needs a `commands.txt` (`references/build.md`, "Terminals"). A site that has its own `term.js` in `shared`: take it out there, and delete the file `parts-lines.js` of each film.
- `records`: the folder with the record of each checked film. With it, no film is made before its check is closed (`references/check.md`). Always set it.
- `course`: a pattern for the numbers of this course that must not be in a picture, for example `"\\bw\\d\\dd\\d+\\b"`. `scan` looks for it, and for the id of the lesson, "week 8" and "lesson 3".
- `people`: a folder with drawn people of this site only (`references/people.md`).
- Paths start at the folder of `cv.json`. `{lesson}` and `{slug}` come from `story.json`.
- Put the work folder into `.gitignore`: it holds the takes and the parts, a few hundred MB for each video. Put `story.json`, `scenes.js` and `parts.js` into git.
- `shared`: script files of the site that each video loads before its own `parts.js`, for example the looks of the cast.
- `font`, `page`: the look of all films of the site. The values above are the standard, so a site can leave them out. The engine keeps the font files in `~/.cache/concept-video/fonts`. Any font of Google Fonts works by its name. Never use an Apple system font in a film that others see.
- `CV_FONT` and `CV_PAGE` in the shell change both for one try.
- `limit_mb`: the largest film file, in MiB. 48 keeps the light compression of a film in 1440p and stays under the warning of GitHub (50). Cloudflare takes a static file only up to 25 MiB: cut the film into pieces of 8 MiB for the upload and join them in the worker (in AI Engineer from zero: `redo/pipeline/pieces.py` and `joined()` in `worker/index.js`; tested in Chrome and with the engine of Safari, no pause at a cut). Without such a worker set 24: then `publish` makes the file smaller until it fits.
- `publish` writes `<slug>.mp4`, `.vtt`, `.jpg` and `.json` (title, claim, length). The clean video has no captions in the picture, because the player of the site shows the `.vtt`. `review` has them in the picture, because he watches it as a file on his phone.
- A video file over 30 MiB does not reach his phone. Make a smaller copy with `-crf 24`.
- Use the player in `engine/player/`: copy `player.js` and `player.css` to the site, and call `VideoPlayer.playlist(frame, items, options)`. The top of `player.js` tells how. If the site has a player already, give it the same behavior. Each video of the site must have the same player.
- **The score.** The viewer can switch it off, make it louder or quieter, and choose from a list; the default is "Soft marimba AI 2". `"score": "soft marimba"` mixes exactly this track into the film, 19 dB under the voice, so a TV and each phone play it with no extra work, and `<slug>.json` names it in `score` (the player needs it as `mix`). The default score must be the one inside the film: on 27 December 2026 the film had another score inside, the page played the default as a second sound beside it, and his Samsung TV got only the score, or only the voice, or nothing. Any other value of `score` composes music for the film (`audio/score.py`). `publish` also writes `<slug>.voice.bin` and `<slug>.voice.json`, about 5 MiB: the voice alone, and the plan that joins it with the pictures of the same film (`audio/quiet.py`). A small server part makes `<slug>.voice.mp4` from them (`voiced()` in `worker/index.js` of AI Engineer from zero); a site with no such part can make the file with `quiet.py join`. Give the player `voice` and `scores`, and its note button does the rest: at the normal setting it plays the film, else the voice alone with a track beside it. The tracks are music files of the same loudness (-25 LUFS) with a list in a .json, so a new score needs no new film and no new page (`redo/pipeline/addscore.py` there).
- A score must move: a new chord each 6 to 8 seconds, only notes that fit it, a short phrase and then rest. Two chords for ten minutes sounded weird to him. For a new score or a new balance run `cv.py DIR mix publish`: one to two minutes, no new pictures.
- An iPhone does not let a page set the volume of a sound. Thus the player sends the track through Web Audio there.
- The controls lie in the picture, as on YouTube: a large play button on the poster, a thin line for the place, play, next, sound, time, captions, speed and full screen. No row of buttons goes under the video. A mouse move or a touch shows them. They go away after 2.5 to 3 seconds while the video plays, and they stay while it is paused. A click on the picture plays or pauses on a computer. On a phone, two quick touches on a side go 10 seconds back or forward.
- In full screen, the name of the video shows with the controls, at the top left. It does not show at the start of a video.
- The thumbnail of each film is the end of its opening: the name of the topic in large letters, and the drawing with the cure (`publish` makes it, `poster` makes only the thumbnail).
- One `<video>` element plays each video of a playlist: change its `src`, its poster and its `<track>`. The frame around it goes to full screen, not the `<video>`. Thus the full screen, the controls and the name stay when the next video starts.
- Full screen follows the way the phone is held, upright or on its side. Do not turn the picture and do not lock the screen.
- On an iPhone, always keep your own controls and the name. Safari and Chrome there give a page box no full screen, and the full screen of a `<video>` (`webkitEnterFullscreen`) has the controls of Apple. So the frame covers the window (`fvOpen` in `player.js`). In a browser tab a small bar of the browser stays. Let the invisible page behind the video scroll, because a swipe up makes that bar small, and make the page black, because the bar takes its color.
- To lose the bar too, let the site open from the Home Screen: a `manifest.webmanifest` with `"display": "standalone"` and `"scope": "/"`, without `start_url` (the icon opens the page where it was made), an `apple-touch-icon` of 180 px, and both links in the head of each page. The controls keep clear of the camera with `env(safe-area-inset-*)`. The progress of the learner is kept apart from the browser, so tell the learner to export and import it.
- Test the phone with an iPhone user agent and with no full screen for page boxes, then on a real iPhone. Ask where the tester opened it: in a tab or from the Home Screen.
- Give each video a "Mark as watched" button under the player and a tick in the playlist. The site marks a video after 90%. The learner can also mark it, or take the mark back, and the count changes at once. When the learner takes a mark back, also forget the parts that played. If not, the video is marked again after one second.
- The pace is already in the voice (199.2 words a minute, plus or minus 2%), so the player starts a concept video at 1x and shows it as 1x: never write 0.9 or 0.95 on the site. When the pace of the site changes, change `pace`, `slowest` and `fastest` by the same part and run `time render publish` again: the takes have the natural speed, so no new voice is necessary. Until a film is made again, the player can run it slower by that part and still show 1x, but never on a TV: with AirPlay or Cast ask only for a speed that the viewer chose, and set 1 before the TV takes the film. If the other videos of the site start slower, give the videos whose `.json` has `pace` their own start speed and their own kept choice.

## Many films

The order that works. Each step saves the next one from being done two times:

1. **One pilot film,** complete, with its record. He looks at it, changes one thing at a time, and says yes. No second film before that.
2. **One list for all lessons,** before any drawing: the opening in one sentence (who, what goes wrong, why, what it costs), the right screen, the shape of the panel, the everyday story, the person and the place. No shape two times, no neighbours with the same person. Test each story against real life (`references/opening.md`): on the first site 77 of 160 openings had to change. He says yes to the list.
3. **Storyboards** and a fresh reader for each.
4. **Voice** in one queue.
5. **Drawings,** by helpers in parallel, 8 to 10 films each. The pilot is their model. New shared objects go into one file for each place, so that two writers never change the same file.
6. **The check** by other helpers, film by film (`references/check.md`), with `slides`, signs, scans and the record. When all panels are final, the second round: each opening against its own film.
7. **Render** in a queue, and only when `engine/check/site.py` names no film without a record: first all the thinking, then all the computer work. A step that did not change is not made again (`render 3,7`). The heavy steps wait for each other by themselves (the locks in `cv.json`), so two sessions cannot overload the computer.
8. **Release in groups,** core lessons first, then course order, and look at samples of the finished films. After each group tell him in some lines what is live and what is left, and keep one status page current.

When one rule changes (a font, the speed), change it in the engine or in `cv.json`, look at one film, and then make all films again in one round. Collect the changes: each round costs all renders.
