# Briefs and checks

Fill each <place> before you send a brief. A brief that points to this skill gives the path of the skill.

### Brief for a lesson writer

```text
You are a lesson writer in <repository path>, branch <branch>. Redo these lessons: <ids>. One lesson completely, then
the next. Models: <finished lesson, its generator, its note>.

Read first: <guide for writers>; the skill lesson-writer with its references; the old lessons, their labs, their videos.

Rules:
- Each number, output and error in the text comes from a run that you made on this computer. Run a timing three times.
  Name the computer. An old claim is not a source.
- A fact that you cannot run stays only with a source that you read now, and the text says so. Do not drop a subject of
  the title. Drop only a claim with no run and no source, and list it.
- Run each command of the text one time as the text gives it.
- Keep the ids, the titles and the part of each video. List each spoken line that is now wrong.
- Choose the figure of each part with references/choose-a-figure.md of the skill origin-design-system: the text decides if
  it needs a figure, and the first "yes" of the seven questions gives the kind. Isometric only when the things have a
  place. The title is the claim. Write the claim, the kind and the reason of each part in the note. Look at each picture, wide and phone, light and dark.
- Do not change tests or solutions, unless one is wrong. Then say so.
- Do not write a stage.

Do not: use git; run the site build; edit <site folder>, <output folder>, the guide, shared kits, or files of other
lessons. Scratch files go in <scratch folder>.

Done when: <validator> gives 0 errors, <figure check> gives 0 problems, <tests> pass, and the note is in <notes folder>.

Report in under 250 words: minutes, parts, the kind of each figure with its reason, changed facts, lines with a source and no run, lab changes and test
results, wrong video lines, missing objects, and what you did not test.
```

### Brief for a stage writer

```text
Add the stage, with no audio, to these lessons: <ids>, in <repository path>. The text of these lessons is final.
Pilot: <lesson id, stage file>.

Read first: the stage section of <guide for writers>; the pilot; the skills venkat-voice and
asd-ste100; the object library.

For each lesson:
1. Copy the record. Write the stage file and take it into the generator. Only the key "stage" of the record changes.
2. A lesson with a concept video: the stage is the map of the page, not a story (one-lesson.md). Skip the seven lines and rule 5.
   Else: the scene is the analogy of this lesson. One scene, one step for each part. Each number is in the lesson text.
   Write the seven lines of the story first, in the docstring of the stage file. Then write the chapters.
3. Write the caption and the voice text. Vary the openers, the questions and the bridges.
4. Make no audio. The voice is a separate job, after all the stages are live. Plan each beat for the time that
   it takes to read it.
5. Read only the captions as one text. It is one story, and the last chapter goes back to the first scene.
6. Checks: <validator> 0 errors; <stage check> 0 problems and you looked at each sheet.

Look for each object in the shared store first (skill iso-objects). New objects go in <your own things file>,
with small edits. Read the file again before each edit: another agent can use it.
Do not: use git; run the site build; change the text, the figures or the labs; touch other lessons.

Report in under 300 words: the seven lines of each story, the step titles, the length of each step, the size, the new objects, each check
result, the full narration of your weakest step, and what you did not test.
```

### Brief for a concept video writer

```text
Write the concept videos of these lessons: <ids>, in <repository path>. The text of each lesson is final.
The stories are agreed: <the list of stories with the cast>. The approved example: <folder of the model film>.

Read first: the skill concept-video with its references (opening, panel, story, style, build, signs, check), its frames and its examples, and the skill asd-ste100.
Your lines in the list of stories and shapes: <file>.

For each lesson:
1. Read the lesson and its lab output. List each number that the video says, with its source. A story is made up; a fact is not.
2. Test each story: say each link with "so"; would a compiler, a test or a review stop it? List the one to five hard ideas, and build each one: need, smallest example with real input and output, one change, name.
   Write story.json: the opening (the problem happens to the right person, the name, the promise), the job of the developer, the comparison one time (10 to 15% of the words), the parts and where a developer meets them,
   the full job, when to use it, dos and don'ts, your turn.
   Run cv.py text: no error. Give the lines of step 1 alone, then STORYBOARD.md to a fresh reader and repair what was not clear.
3. Record the voice, then draw. Each object comes in at its word. Use the real screens (iPhone, GitHub, Claude Code, terminal), and draw boxes plain:
   skin.js gives the material. The opening has the shape of its own topic (panel.md); look at it with cv.py panel. Show each told action at its word.
4. Write signs.txt: red on each problem, green on each cure, blue on each explained thing. Then cv.py signs slides, and look at EVERY slide with its sentence.
   cv.py check empty scan: nothing late, no overlap, no empty card, nothing tilted. Do not render: a fresh checker closes the record first.
   Then the page and the diagram: the lead says the problem of the opening in 40 words or fewer; same parts, same names, same order, not the same sentences (one-lesson.md, scripts/repeat.py).
   Give the whole lesson as one text to a fresh reader, and repair what repeats, jumps or is not clear.
5. Give new objects back to the shared store iso-objects.

Do not: use another look, change the lesson, name a week, a day or a lesson number, touch other lessons, deploy.

Report in under 300 words: the length, the check results, the facts with their sources, the new objects, the full narration of
your weakest step, and what you did not test.
```

### Brief for a film checker

The text is at the end of `references/check.md` of the skill concept-video. Give it to a helper who did not make these films, 8 to 10 films for each helper. The render starts only for films with a record.

### What the coordinator checks on each report

1. Run the validator and the figure check again. Do not trust the report.
2. Draw the scenes again and compare them with the record.
3. For each figure, read the text first and choose the kind. Is it the kind that the writer drew? Then look at each scene: links that end on empty floor, a tag with no object, a word for a thing that is not drawn.
4. Run each command of the lessons and the tests. If a test fails under load, run it again alone, and report both.
5. Compare the title with the content. A subject of the title that is gone is a defect.
6. Make sure that only the files of the writer changed, and that no test or solution changed in silence.
7. For a stage: read the captions as one text. Is it one story with a stake and a return? Read each sentence against the
   lesson text. On the built page: no sound before a click; play, pause, next
   and leaving the page stop or move the voice; 0 console errors; 0 requests to another host.
8. Build from the commit. Check one page at 1280 and 390 px, light and dark.
9. For a concept video: is its record there, and does it name what was repaired? A record with only "right" and zeros needs a second look. Look at the slides of two films of each helper yourself. After the render run cv.py listen, and look at the frames of the finished file. It is 1440 lines high. Watch the opening one time with no sound, then one middle
   step and the end, and read the `.vtt` against the lesson numbers.
10. After the deploy: fetch the live files. Ask for bytes 0 to 1 of an audio file, and expect `206`. For a film in pieces, also ask for bytes over a cut (8388600-8388615), and jump there in Chrome and in Safari.
