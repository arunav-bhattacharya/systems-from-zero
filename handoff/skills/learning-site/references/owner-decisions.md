# What the owner wants

[O] is a request of the owner. [W] is a working rule. Read this file first, in full.

**[O]** is a request or a decision of the owner. **[W]** is a working rule that we added; change it if you have a good
reason. When an older playbook (`~/.claude/playbooks/`) does not agree with this file, this file wins.

### Content

- [O] Redo each lesson with the skill `lesson-writer`. Do not only edit the old text.
- [O] Redo the text first. The other work follows it.
- [O] From the skill of the owner: measure each number first; no key and no cost in a lab; text for a reader with little time
  (the action first, numbered steps, one next action); one figure with a reason for each concept; no calendar words.
- [W] A fact that you cannot run stays only with a source that you read now, and the page says "Not measured. Source: ...".
- [W] Keep the lesson id, the title and each subject. List what you removed, and why.
- [O] Each analogy (lesson, stage story, story video) comes from a picture that the reader already knows or from a common
  day-to-day scene, as close to the topic as possible: the things in the picture do what the system does. Reuse the
  picture of an earlier lesson or course for the same idea before you make a new one.
- [O] Titles are short and simple, and still name the idea of the lesson: a page title, a heading, a "try it" title and a
  stage step title have 40 characters at most; a figure title has 48 at most.

### Page

- [O] The Origin design system is the baseline for all pages and all diagrams.
- [O] No switch to the old look. Put the old font in the Style menu as one more choice.
- [O] The summary after the title is smaller than the regular text, on each page.
- [O] Group each page: Lesson diagram; Lesson and practice; Recap and references. The TOC shows the same groups.
- [O] The text of the TOC and of the sidebar is a bit smaller, as on the model site.
- [O] Thin scroll bars. On the sidebar and on the TOC they are hidden when the reader does not scroll.
- [O] The next and previous buttons follow the accent colour.
- [O] On the home page, the "Start:" button of the hero and the Lessons button of the top bar have the accent colour.
- [O] The top bar is one clean row, as on AI Engineer from Zero: icons for the pages, not text links, and the name of
  each page shows on hover (and on keyboard focus). Search sits behind an icon. On a phone the icons are a second row.
- [O] The course map is the roadmap of AI Engineer from Zero: one line, a node for each track (or section), its lessons
  on its two sides, with done and next marks; the list of tracks is the second view.
- [O] The home page has a key diagram, as on AI Engineer from Zero: one picture of the whole course that plays on its
  own, and an "About this course" section (what the labs need, your data, the voice and the code, questions and
  problems, facts, licence).
- [O] There is no hamburger. The home page has no course list. On each other page the list hides with the button in its
  head («) and comes back from the "Course" tab at the left edge, as on AI Engineer from Zero; on a phone a "Course
  contents" row over the page opens it.
- [O] The top bar has a Lessons icon that opens lesson 1, shows "Lesson N of M" on a lesson page, has no line under it,
  and the last word of the brand sits on the accent highlighter (as "from zero" on AI Engineer from Zero).
- [O] The hero has two columns, as on AI Engineer from Zero: the text on the left, the key diagram on the right.

### Style menu

- [O] The reader can change the style, as on the model site: theme, accent, paper, fonts, sizes, weights, code theme.
- [O] Playpen Sans at weight 350 is the default font for text and for diagrams. The Style card is clean, with no
  control taken away.

### Figures and isometric scenes

- [O] Choose the best kind of diagram for each text with `references/choose-a-figure.md` of `origin-design-system`. Do it
  for each new figure, and check the figures that exist. `figures.md` has the method.
- [O] The course has isometric 3D diagrams, not only flat ones.
- [O] The objects have a meaning, and they match real life: a cook at a stove, a rail of orders, a door with a sign.
- [W] The stage at the top of the page is the isometric view of each lesson. In the parts, a figure is isometric only when
  the things of the text have a place. An analogy is not a reason. A part with no relations has no figure.

### Stage: the lesson in steps

- [O] An isometric diagram is the first thing on the page. It gives the full lesson in steps, as on the model site.
- [O] Each lesson diagram tells one story, and the story carries the full idea of the page. The order of the ideas is
  from `venkat-voice`, the sentences obey `asd-ste100`, and the drawing is isometric in the style of Origin.
- [O] While the voice speaks, the sentence that it says has the accent colour as its fill.
- [O] Roll it out to the other lessons (approved after the pilot).
- [O] Draw each stage first, with no audio, and publish it silent. The voice is a separate job that comes after
  all the drawings.
- [O] Each isometric object comes from the shared store `~/workspace/claude-code/iso-objects` (skill `iso-objects`).
  Draw a new object only when none fits, and give it back to the store. 2026-12-23: all objects have one look, like an
  Apple product picture: round corners, even walls, a thick base that is equal in all rooms, thin lines in the tone of the
  thing, colours that stand out from the page, only a drop shadow (no light through windows), people with a natural
  stance and a polite face, and a bright ring under the thing that the voice names.
- [W] Add the stage after the text of the lesson is final. A later change of the text breaks finished audio.

### Voice

- [O] The stage has an audio narration: the style of `venkat-voice`, in sentences that obey `asd-ste100`.
- [O] From the skills of the owner: the voice is the clone Algieba, and no other voice.
- [W] No sound before the reader asks for it. The choice is remembered.

### Video

- [O] 2026-12-26, the check before the render: "Update all the slides before the final render", "I don't want to redo these videos again." Every slide is looked at with its sentence, by the maker and by
  a fresh checker, and each film has a record before it is made.
- [O] 2026-12-26, visual cues: "Ensure you give visual cues whenever you are explaining something or explaining a problem." Red with a cross on the wrong thing, green with a tick on the cure, blue on the
  explained thing, each at its word. The opening shows "Expected" and "Wrong".
- [O] 2026-12-26, the picture shows the voice: "It says Grandfather takes a book in the lap and reads, but nothing like that happens." Each told action is seen.
- [O] 2026-12-26, true stories: "The code will not compile if that method doesn't exist. It is a wrong example." Each opening is tested against real life before the voice. A coding agent stands in a
  terminal, not in a chat on a phone, and each tool looks the same in all films.
- [O] 2026-12-26, no template for the opening: "I don't like to have the same template for all of the opening scene to look the same", and "not every opening scene needs to have" the panel. It comes only where
  the cause is hidden, and each one is an object of its own topic. The words "Behind the scene" are small, grey and at the right. The phone or the terminal gets small after its last new line.
- [O] 2026-12-27, words for beginners: "You can do better in explaining what is a node, what is a cluster, what is a pod, what is a kubelet." One step of the film for each new word, one big picture with a camera
  that goes in and comes back out, calmer pauses, numbers that grow in front of the viewer. "You can do the same in the lessons as well": the zoom picture (`page.md`).
- [O] 2026-12-27, known things: "Update them to show appropriate images like pods, containers, API server, etcd, kubelet, etc. which is generally identified and referenced across industry", "not one size
  fits all", "a consistent style, but not the same image again and again. Only use it if they are appropriate", in the Apple style. In the films: `known.js` of `concept-video` (3.6 or newer), 85 kinds.
  A figure or a lesson diagram of the page follows the same rule: a thing that the industry knows has its known sign.
- [O] 2026-12-27, names: the app of a story has a real name with its own sign ("Bookshop"), not "web shop" or "App 1".
- [O] 2026-12-27, terminals: "The terminal screens on the lesson pages should use the oh-my-zsh default theme" (`page.md`, "Frame of the page"). That day the films kept black with green text; the point "the terminals of the films" below replaces this.
- [O] 2026-12-27, command colours: "Does oh-my-zsh have syntax highlighting theme. Can you enable that on the site", then "Fast". The words of a command have the colours of fast-syntax-highlighting. The Style menu also has Standard, Catppuccin
  and Off. "Options become cyan and paths magenta, for each new reader" (`page.md`).
- [O] 2026-12-27, code blocks: "The code block in the lesson should use Intellij Islands theme". The real editor: tab, line numbers, line of the caret, the colours of each language. It replaces the simpler frame with the title on it.
- [O] 2026-12-27, the default code font: "The site doesn't have the Maple Mono Font", then "Maple Mono Normal". It is the default for code and terminals on the pages, with joined signs. It replaces JetBrains Mono as the default; JetBrains Mono stays in the menu.
- [O] 2026-12-27, one example: "explain further how an image is created with an example as well, how Docker fits in here". A thing that the lesson uses gets its own explanation: what it is, how it is made, who does which job, a figure, and a box in
  which the reader makes one. The same example goes through the full film, the page and the diagram: what one step makes, a later step uses (`one-lesson.md`).
- [O] 2026-12-27, commands in a film: "Close the small gaps: I add docker tag and a spoken line for kind load". Each command on the screen has its words in the voice, and no command that the job needs is missing.
- [O] 2026-12-27, one map and the length: "maps all the components in one picture", "lesson and video both". One map of all parts comes near the end of the explanation, in the film and on the page. "Its ok if the size of the video grows": a film gets
  longer when a word needs its own step.
- [O] 2026-12-27, the terminals of the films: "Use oh-my-zsh. It replaces the film in the lesson, and all later films get this terminal look", "update the video also to use fast". Light text on near-black, the prompt and the Fast colours of the page. This
  replaces "the terminal is black" with green text and "terminal in Homebrew" below.
- [O] 2026-12-27, typed commands: "animate the writing of the commands on the terminal at some places", "Don't do it everywhere", "Don't make the animation slow because of this", "easy on human eyes to follow it". A few important commands are typed
  letter by letter, about 45 ms for a letter, only while the voice speaks.
- [O] 2026-12-27, the code font: "Use Maple Mono Normal, signs joined", in all films, and in the list of the Style menu (there each other font keeps the signs apart). He also likes Maple Mono, Paper Mono and
  Fragment Mono; all are in the menu. Code blocks have a size of their own (14 px), not that of the text. A code block takes each colour from its own theme, also when the page is light and the code is dark.
- [O] 2026-12-27, the videos on the home page: a button "Watch the videos" beside the start button opens the core playlist, and a section "Video playlists" shows the core videos and one playlist for each section.
  Texts about the core videos have no number of videos and no hours: "make it sound generic". The core list has 24 of 160 videos: also cost, memory, a judge model, workflow or agent, and when training is worth it.
- [O] 2026-12-27, chapter pictures: the first chapter of a lesson shows the opening (person, problem, expected and wrong), not its last slide.
- [O] 2026-12-27, order: "First do the core lessons in the order it is there in the course, then do the rest in course order again." Batches go live small, with a status page.
- [O] 2026-12-26, fonts and speed of the films: Google Sans Flex for all text, Hanken Grotesk in the panel ("Stick with that"), DM Mono for code and terminals (Maple Mono Normal since 27 December). "~200 (+/- 2%) words per min is good. Keep it
  that way"; the site shows it as 1x.
- [O] 2026-12-25 night, the final form of the opening: person, the screen of the person, and what happens behind the scene. "Keep everything aligned and straight."
  Titles larger and less bold. "Don't change the font from the Hero Title onwards."
- [O] 2026-12-26, the score: the viewer switches the background score off, makes it louder or quieter, and chooses another one. "By default use Soft marimba AI 2." New scores come in without a new film.
- [O] 2026-12-25 evening, the people: "It looks way too childish and generic." From four directions (3D film, drawing, painting, photo) he took the editorial drawing, also for the small people in the slides
  and in the comparisons. "You can reuse a fixed set of characters. Around 50 different characters should suffice." Only the people come from an image service; objects are drawn in code.
- [O] 2026-12-25 evening: titles in the colour of the hero title; the counter without the word Step; complete films, one at a time, until the pilot is approved.
- [O] 2026-12-25, the opening: each video starts with a scene that hooks. "You should onboard the person onto the topic by clearly stating the issue". The person is the one to whom it happens:
  "having Grace chatting on phone is confusing as she is the developer". "Too much drop shadow" and a red that is "very bright" were refused.
- [O] 2026-12-25, real screens: a chat stands in an iPhone (full or half), an issue or a pull request looks like GitHub, the coding assistant looks like
  Claude Code, and the terminal is black (since 27 December 2026: the oh-my-zsh look).
- [O] 2026-12-25, the material of all boxes: "Consider Apple style there as well. Everything can have a richer look while still having a slightly muted
  color." `skin.js` of `concept-video` does it.
- [O] 2026-12-25, sharp films: "Ensure the text and diagrams come out clear and crisp in the final render that goes in the site". 1440p, compressed one time
  and lightly. One film for the viewer, never one file for each chapter. It must play well in Safari too.
- [O] 2026-12-25, one model, then all: the owner looked at one film five times and changed one thing each time. Then: "Follow the same for all the other
  videos." Core lessons first, then course order.
- [O] 2026-12-23: each new video is a concept video, made with the skill `concept-video` (`video.md`). The owner
  approved it with "What MCP is" on AI Engineer from zero, and asked for the same on all concept videos and on other learning
  sites. Flat software plus one short comparison from daily life in soft 3D, a small cast.
- [O] 2026-12-24: the third version of "What MCP is" is the pattern for all videos. His words: the older one "lacks how each concept relates to
  the daily work of a developer"; the comparison came back "too many times", so it comes one time and the film goes "in one direction"; add "when to
  use MCP, dos and don'ts"; if another lesson has a topic, name that lesson. "Near and far", "the full job, step by step" and "ask who
  decides" were not clear: say each part in one plain sentence. White page, "it looks more professional that way". Round arrows.
  Code in Islands Dark, terminal in Homebrew (since 27 December 2026: oh-my-zsh with the Fast colours). Logos of real products are welcome.
- [O] 2026-12-24: one video with chapters for each lesson; the sets of short videos go away. Film, page and diagram have the same parts (`one-lesson.md`).
  A board shows each lesson.
- [O] 2026-12-23: deploy the site after each finished video or group of videos. The concept videos have a playlist page of their own.
- [O] The lines below are the older decisions for the story video (JVM Workbench). They hold for that set (`video-story.md`), whose pilot was conc-01.
  The rules about facts, real code, UML and names hold for each video.
- [O] The story video continues the lesson diagram, with the same place, people and objects, and it plays alone.
- [O] It explains the whole concept of the page, with no time cap: 4 minutes is not a limit, and 9 minutes is not a
  limit either. "If some concept needs some more time, let it go beyond 9 mins" (AI Engineer, from zero).
- [O] On a site that already has short videos, change no existing video. Add story videos only to the concept lessons
  ("concept videos"), with the real thing shown after the story, after a list and a pilot that the owner approves.
- [O] Concept videos have their own playlist next to the lesson videos, and a block on the lesson page.
- [O] Each core lesson gets a concept video; builds and lessons about the use of a tool do not. The owner approves
  the list first.
- [O] Real-life objects in isometric scenes explain the concept, in very easy plain English.
- [O] Along with the story and the concept, the video talks about the actual thing: the real API, the real mechanism,
  and the real code and output of the lesson, in a code panel.
- [O] A video need not be all isometric: a step can show a UML class diagram, a sequence diagram, a large code block
  or text when that suits the topic and the narration better. Design patterns use UML class diagrams; reactive streams
  use sequence diagrams where they help; every other topic uses code samples along with the concepts.
- [O] UML looks "more appealing" and moves with the voice: the owner chose "Role pastels" with no outline (header band
  lilac for interface or abstract, sky for a class, mint for a context; a lighter body of the same hue). Each sentence
  marks the smallest part it names (a member, a link, a class), and the mark animates. Pattern lessons also get UML class
  diagrams in the lesson text and in the lesson diagram ("In the code" beats), when they do not have them.
- [O] The narration obeys `asd-ste100`. The story is simple, and each name is common and easy to say.
- [O] Keep the existing videos as their own version with their own name ("Manim" and "Spotlight" here). The story video
  is the new version. The reader can choose the version.
- [O] Make one sample video, deploy it with its lesson, and send the link. Make the rest only after the go-ahead.
- [O] Add a page with a video playlist that plays the videos in order, as on the model site.
- [O] Two playlists, concept videos and lesson videos, each with its own page, order, place and totals, and each plays on to
  its own end (2026-12-23; before that, one page with a switch).
- [O] Cheat sheets: a home of its own with links to each sheet and to each topic in it, and one page for each section
  (track), so the content of one page stays in check. A sheet page has its contents on the right, as on a lesson page.
- [O] No review cards on the site: no Review page, no card deck, no card preview on a lesson, no card count, and no
  flashcards in a lesson record.
- [O] No Practice page: no mixed practice set, no route, no link. The lesson quiz and the track quiz stay.
- [O] The font lists of the Style menu also offer Mandali, Huninn, Sono, Comic Mono, Serious Shanns, Fantasque Sans
  Mono and Recursive Mono Casual (Recursive with the MONO and CASL axes on). Each loads only when a reader picks it. The font lists are
  tinted blue (`--pick`, `--pick-ink` in `site/style.css`), so they read apart from the switches around them.
- [O] Audio and video in the Style menu, as on AI Engineer from Zero: "Video style" (Iso 3D or Manim; AI Engineer from Zero says House 3D), "Background
  score" (On or Off) and "Score level" (12 dB softer to 12 dB louder; "As mixed" plays the file as made). Iso 3D shows
  the story video of a lesson, Manim its older videos; a lesson with one of them only shows that one, so the older
  videos stay as the backup. Each story video has a score of its own, played beside it and dipped under each sentence.
- [O] Listen to this lesson: the whole lesson as one audio track in the Algieba voice, under the goal, as on AI
  Engineer from Zero. Pilot one lesson first; the owner says yes before the rest.

### Film, page and diagram as one lesson (December 2026)

- [O] The comparison only gives a sense of the topic. It does not take most of the time, and the film does not go back and forth.
- [O] Say when, how and where the topic is used, as it fits, with dos and don'ts.
- [O] Break a complex topic into smaller ideas, with examples from the work of a developer. The lesson text has these ideas too.
- [O] Film, lesson and diagram feel like one learning experience and do not repeat each other.
- [O] The lead of the page says the problem of the opening in clear words, 40 words at most, no riddle.

### Way of work

- [O] Give a plan first: how, which skill for which purpose, and an estimate of the time.
- [O] Use parallel subagents. The owner chose the model Opus 5.5, at medium effort, for them. Use a
  separate subagent for the object library, for the stage, for page changes and for the playlist.
- [O] Pilot first, for each new kind of work. Then the rest.
- [O] Put each lasting decision back into the skill that owns it (for example into `lesson-writer`).
- [O] Chat replies are short: skill `caveman`. Lesson text, code, commits and documents stay normal prose.
- [O] Default branch `main`. Concise and clear answers.
- [O] At the end, clean up: keep each thing that this repo, another repo or a later session can use again (scripts,
  voice clips, raw renders, voice takes, isometric objects in the shared store, the skill package); delete only
  one-off output (screenshots, still images for a check, build copies, lab build output). Ask before a deletion.
- [O] After each release, list what is completed and what is pending.
- [W] The coordinator does all git work, all builds and all deploys. A writer does none of these.

### Approvals

| Wait for the owner | Do it without a new question |
|---|---|
| The plan; the pilot lesson; the first new video; the first stage with a voice; a roll-out to all lessons | The next batch of work that the owner approved |
| Merge to `main`; delete content, branches or old videos; a new history of the repository; a new host; a new cost; public or private | Commit, push and deploy checked batches on the work branch, when the owner approved this |
| A voice, a font or a service that needs a key, a licence or money | Fixes of your own errors |

The report of a subagent is not an approval of the owner.
