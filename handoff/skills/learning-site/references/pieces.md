# The pieces: the list that nothing may leave

103 pieces. **[O]** is a request of the owner: only the owner can drop it. A lesson piece counts again for each lesson.
`scripts/pieces.py` keeps this list as a ledger in the project. With no shell, copy the rows of a phase into your reply
and fill the last column. Made by `scripts/make_pieces.py`; change the table there, not here.

## Plan

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| P1 | site | [W] You opened the site at 1280 and 390 px, and listed its pages, blocks, fonts, videos, checks and deploy | the list | never | process.md step 1 |
| P2 | site | [W] You opened the two model sites, or you said that you cannot | what you saw on each | never | owner-decisions.md |
| P3 | site | [O] The plan names each step, the skill for each step, and an estimate of the time, and the owner approved it | the words of the owner | never | process.md step 2 |
| P4 | site | [O] The plan says when each of these comes: text, Origin look, Style menu, figures, isometric scenes, stage, voice, videos, playlist page | the line of the plan for each one | never | mistakes.md |
| P5 | site | [W] Each companion skill is loaded, or you read its copy in references/companions | skill names: loaded or copy | never | skills.md |
| P6 | site | [O] Pilot first for each new kind of work: lesson, stage with voice, new video | the pilot and the go-ahead for each | never | process.md |
| P7 | site | [O] Default branch is main, the work is on its own branch, and changes of the owner are not touched | branch name, git status | there is no repository | process.md step 3 |
| P8 | site | [O] Chat replies are short (caveman), and files stay normal prose | a look at your last reply and your last file | never | owner-decisions.md |

## Site: look, frame, menu, playlist

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| S1 | site | [O] Origin is the baseline of each page and each diagram: tokens, type, blocks, kit | pages that you opened, light and dark | never | page.md |
| S2 | site | [O] The old look has no switch. The old font is one more choice in the Style menu | the font list of the menu | there is no old site | page.md |
| S3 | site | [O] The Style menu has theme, accent, paper, fonts, sizes, weights, code theme, and keeps the choice after a reload | each control that you used | never | page.md |
| S4 | site | [O] The summary after the title is smaller than the body text, on each page | the two sizes in px, measured | never | page.md |
| S5 | site | [O] Each page has the groups Lesson diagram; Lesson and practice; Recap and references, in this order, and the TOC shows the same groups | a lesson that you opened | never | page.md |
| S6 | site | [O] TOC and sidebar text is smaller than the body text (12 px, not smaller) | the sizes in px, measured | never | page.md |
| S7 | site | [O] Scroll bars are thin. On the sidebar and the TOC they are hidden at rest | rest and scroll, looked at | never | page.md |
| S8 | site | [O] Next and previous follow the accent, with each accent, light and dark | the accents that you tested | never | page.md |
| S9 | site | [W] One column, one right edge (text, code, figures), 700 px or 900 px with the TOC closed | right edges in px, measured | never | page.md |
| S32 | site | [O] Each terminal on a page has the default theme of oh-my-zsh (green arrow, cyan folder, git branch), is dark on each page, and its copy button gives only the commands | the text that the copy button gave, and a picture, wide and phone | the course has no command | page.md |
| S33 | site | [O] The words of a command have colours: Fast is the default, and the Style menu has Standard, Catppuccin and Off. All terminals have them, also the one in a box, in a lab and in the zoom picture | the output of tools/zshcheck.py, and each of the four themes picked one time | the course has no command | page.md |
| S34 | site | [O] Each code block is the editor of IntelliJ IDEA in the theme Islands: file tab with a sign, line numbers, line of the caret, the colours of each language. The copy button gives only the code | a picture, wide and phone, light and dark, and the text that the copy button gave | the course has no code | page.md |
| S35 | site | [O] Code and terminals use Maple Mono Normal with joined signs by default, from own font files with the licence. A browser with the old default changes one time, and each other choice stays | a fresh browser, a browser with the old value, and a browser with another font: the font of a code block in each one | never | page.md |
| S10 | site | [W] At 390 px the sidebar is a drawer, and nothing scrolls sideways | the pages that you opened at 390 px | never | page.md |
| S11 | site | [O] A playlist page plays the videos in course order, keeps the place, has an address for each video, and loads nothing before play | the address, and the next video that started | the site has no video | page.md "Video playlist page" |
| S12 | site | [W] Search, sidebar, TOC, Style menu and playlist work with the keyboard. Old links and the progress of a reader still work | what you pressed and opened | never | acceptance.md |
| S13 | site | [W] A guide for writers is in the repository: format, look, checks, report. It has the last decisions of the owner | the path | one lesson only, with no other writer | process.md step 5 |
| S14 | site | [O] The stage, the object library, the page changes and the playlist each have their own subagent, and the writers work in parallel with the model that the owner chose | agent and work | no subagents in this session | process.md step 6 and 7 |
| S15 | site | [W] Media answer byte ranges with 206, and the site needs no other host | the status of a request for bytes 0 to 1, on the live site | no audio and no video | stage.md "The audio" |
| S16 | site | [W] No key, password or private data is in the repository or on a page | the search that you ran | never | acceptance.md |
| S17 | site | [O] Concept videos and lesson videos have a playlist page each; each keeps its own place and plays on to its own end, and they link to each other | the address of each list and the next video after the last of one list | the site has one kind of video | owner-decisions.md "Video" |
| S18 | site | [O] Cheat sheets have a home that links each sheet and each topic of it, and one page for each track with its contents on the right | the address of the home and of one topic | the site has no cheat sheets | owner-decisions.md "Video" |
| S19 | site | [O] The site has no review cards: no Review page, deck, card preview or card count | a search of the built page for review and cards | never | owner-decisions.md "Video" |
| S20 | site | [O] The site has no Practice page: no route, no link, no mixed set; the lesson and track quizzes stay | a search of the built page for practicePage and data-go="practice" | never | owner-decisions.md "Video" |
| S21 | site | [O] The Style menu offers Mandali, Huninn, Sono, Comic Mono, Serious Shanns, Fantasque Sans Mono and Recursive Mono Casual, and each one shows when picked | each of the seven picked on the page: its face loaded and in use | the site has no Style menu | owner-decisions.md "Video" |
| S22 | site | [O] The Style menu has Audio and video: Video style (Iso 3D or Manim, the missing one falls back to the other), Background score on or off, and Score level; each story video has its score, dipped under each sentence | the menu, a lesson in each style, and the score file of one story video answering 206 | the site has no videos | owner-decisions.md "Video" |
| S23 | site | [O] The top bar is one row of icons for the pages, each with its name on hover and on focus; search opens from an icon; on a phone the icons are a second row and nothing scrolls sideways | a hover on each icon, the search opened, and the bar at 390 px | never | owner-decisions.md "Page" |
| S24 | site | [O] The course map is a roadmap: one line, a node for each track with its lessons on two sides, done and next marks, and a list view | the map wide and at 390 px, with one lesson done | never | owner-decisions.md "Page" |
| S25 | site | [O] The home page has a key diagram of the whole course (content/key.json, a stage record that plays on its own and starts again) and an About this course section with facts that you checked | the home page, the diagram after one full loop, and the About entries | never | owner-decisions.md "Page" |
| S26 | site | [O] There is no hamburger: the home page has no course list; on each other page the list hides with the button in its head and comes back from the Course tab at the left edge (wide) or the Course contents row over the page (phone); the choice stays after a reload | the home page with no list, a lesson with the list hidden, reloaded, and opened again, and the row at 390 px | never | owner-decisions.md "Page" |
| S27 | site | [O] The top bar has a Lessons icon that opens lesson 1, "Lesson N of M" on a lesson page, no line under the bar, and the last word of the brand on the accent highlighter | the bar on the home page and on a lesson, light and dark | never | owner-decisions.md "Page" |
| S28 | site | [O] The hero has two columns, as on AI Engineer from Zero: eyebrow, title with the highlighter, lede, the accent button and an underlined course map link, one line of facts on the left; the key diagram and its caption on the right; one column under 900 px | the home page at 1280 and 390 px | never | owner-decisions.md "Page" |
| S29 | site | [O] Text and diagrams use Playpen Sans at weight 350 by default, and the Style card is clean (a head with Reset, sections Page, Fonts, Audio and video) with each control kept | a fresh browser: body font and weight measured; each control of the card used once | never | owner-decisions.md "Style menu" |
| S30 | site | [O] Listen to this lesson: the whole lesson as one audio track in the Algieba voice, under the goal, with play, position bar, time, Slow, Medium and Fast, the place kept and "Listened" at 90 %; a pilot lesson first, the rest after the owner says yes; seeking works live (the Worker serves /audio/* with byte ranges) | the player on the live pilot: play, a seek to 5:00 that holds, and curl -r 0-1 answering 206 | the owner did not ask for lesson audio | owner-decisions.md "Video" |
| S31 | site | [O] On the home page, the Start button of the hero and the Lessons button of the top bar have the accent colour | the colour of each, read on the live page | never | owner-decisions.md "Page" |

## Text of the lesson

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| L1 | lesson | [O] The lesson is written again with lesson-writer, and not only edited. Text comes before figures, stage and video | the record or file | never | companions/lesson-writer/GUIDE.md |
| L2 | lesson | [O] Each number, output and error comes from a run on this computer, or from a source that you read now, and the page says which | the runs and the sources | never | companions/lesson-writer/references/labs.md |
| L3 | lesson | [O] The labs need no key and no money. Each command of the page ran one time as written. The tests pass | commands and test result | the lesson has no lab | companions/lesson-writer/references/labs.md |
| L4 | lesson | [O] Each part starts with the action or the answer, has numbered steps, and ends with one next action. Times are in minutes. No calendar words | lessoncheck result, 0 problems | never | companions/lesson-writer/references/text.md |
| L5 | lesson | [W] Sentences obey asd-ste100: 20 words in a step, 25 in a description, active, no contraction, one name for one thing | lessoncheck result | never | companions/asd-ste100/GUIDE.md |
| L6 | lesson | [W] The id, the title and each subject are still there. What you removed is listed with the reason | the list | a new lesson | owner-decisions.md |
| L8 | lesson | [O] Each analogy is a picture the reader already knows (an earlier lesson or course) or a day-to-day scene, as close to the topic as possible | the analogy and where the reader met it | the lesson has no analogy | owner-decisions.md "Content" |
| L9 | lesson | [O] The page title, headings, "try it" titles and stage step titles have 40 characters at most; figure titles 48 | the longest title of each kind, counted | never | owner-decisions.md "Content" |
| L10 | lesson | [O] One example goes through the full lesson: what one part makes, a later part uses. A thing that the lesson uses has its own explanation with an example that the reader makes | the example with the parts that use it, and the box that makes it | never | one-lesson.md "One example goes through film, page and diagram" |

## Figures of the parts

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| F1 | lesson | [O] For each part you chose the kind from the text with the seven questions, and wrote the claim, the kind and the reason. A part with no figure has a reason | the table, one line for each part | never | figures.md |
| F2 | lesson | [W] None of the three habits: a chart with two bars, an isometric scene because of the analogy, a grid of words | the check of each figure | never | figures.md |
| F3 | lesson | [O] A part has an isometric scene when its things have a place, and the objects are real things with a meaning | the scenes, or "no part has things with a place" | never | figures.md "Isometric scenes" |
| F4 | lesson | [W] Each figure: the title is the claim, one accent, symmetric, labels with 15% spare room, no link on empty floor | you looked at each picture | never | figures.md |
| F5 | lesson | [W] Each figure has a wide and a phone drawing, light and dark, and the figure check gives 0 problems | the result of the check | never | figures.md |

## Stage: story, voice, highlight

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| D1 | lesson | [O] The stage is the first thing under the head (or it is ready for this place, when the page comes later), isometric, in Origin style, one step for each part | steps and parts | never | stage.md |
| D2 | lesson | [O] The stage is one story for the full page. The seven lines (place, people, stake, search, first fix, turn, return) are written down | the seven lines | never | stage-format.md "The stage is one story" |
| D3 | lesson | [O] You read only the captions as one text: a stake at the start, a first fix that fails, each chapter opens the next, the end is in the first scene | what a reader can say after the captions | never | stage-format.md |
| D4 | lesson | [O] The narration has the order of ideas of venkat-voice and the sentences of asd-ste100. 65 to 90 words in a step | words for each step | never | stage-format.md "The narration of a stage" |
| D5 | lesson | [O] While the voice speaks, its sentence has the full accent as its fill, and the thing that it names has the same accent. Each accent, light and dark | you looked at the page while the stage played. Without audio, press play: the sentences of the beat get the fill | never | stage.md |
| D6 | lesson | [O] The voice is Algieba, and no other. One file for each step, with the time of each sentence | files and lengths | no voice in this session, and the owner knows it | stage.md "The audio" |
| D7 | lesson | [W] No sound before a click. Play, pause, next and leave work. The choice is remembered | what you pressed | no voice in this session, and the owner knows it | stage.md |
| D8 | lesson | [W] Each number of the stage is in the text of the lesson. Each step has a title that is a claim, three answers, and a correct link to its part | validator result | never | stage-format.md "Rules of a stage" |
| D9 | lesson | [W] The stage check gives 0 problems, and you looked at each step, wide and phone, light and dark | the result | never | stage-format.md "Checks of a stage" |
| D11 | lesson | [O] Each stage was drawn and published silent first. The voice came as a separate job after all the drawings | the silent stages on the live page, and the voice queue | never | stage.md "The audio" |
| D12 | lesson | [O] Each object was looked for in the shared store first, and each new object went back to it | the find and the push | the session cannot reach the store | stage-format.md "The objects" |
| D10 | lesson | [W] Two speech-to-text models heard the audio with 0 differences, and a person listened | the result, and who listened | no voice in this session, and the owner knows it | stage.md "The audio" |

## Videos

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| V1 | lesson | [O] The lesson has one video with chapters, one chapter for each part of the page. It replaces the older videos of the lesson, and no old one is left on the page | the files on the page | the lesson has no old video | video.md |
| V2 | lesson | [O] The new video is a concept video, made with the skill concept-video, after the owner approved a pilot. No other form was made | the words of the owner, the mp4, vtt, jpg and json of the video | the owner did not approve the pilot yet, and the report says it | video.md |
| V4 | lesson | [O] The video tells one job of a developer with real tools, in one direction. The comparison comes one time, in 2 to 4 steps near the start. It ends with when to use the thing, dos and don'ts, and one thing to do. It plays alone | the storyboard with its key view, the answers of the fresh reader | never | video.md "The form in short" |
| V5 | lesson | [O] The job is one that a developer has on a normal day, the comparison happens in real life step by step, the person is from the cast of the site, and the narration obeys asd-ste100. cv.py text printed no error | the output of cv.py text, the name of the person | never | video.md "The form in short" |
| V7 | lesson | [O] The video shows the real thing (API, mechanism, output), and each number in it is from the lesson, a measured run or an opened source | the list of numbers with sources | never | video.md |
| V10 | lesson | [O] The software half uses the flat picture that suits the idea: a chat window, a table, a code panel, a sequence diagram, a UML class diagram for a design pattern | the steps with flat pictures, by kind | never | video.md |
| V11 | lesson | [O] UML in Role pastels with no outline; each beat marks the member, link or class that it names, and the mark animates; a pattern lesson has UML class diagrams in its text and in its lesson diagram | a still of a marked member, the page figure, the stage beat | the lesson has no UML | video-story.md "UML looks appealing" |
| V8 | site | [O] The owner approved one film as the model before a second one was made. Then each lesson that the owner named gets its film: core lessons first, then course order, in groups. A board shows the state and the checks of each one | the board and the words of the owner | the site has no concept videos | video.md "On the site" |
| V12 | site | [O] Each core lesson has a concept video, and the core lessons have a playlist page of their own; the owner said which other lessons get one | the list and the words of the owner | the site has no concept lessons | owner-decisions.md "Video" |
| V9 | site | [O] The concept videos have a playlist page of their own, and each concept lesson has a "Concept video" block after the stage; nothing loads before play. The site is deployed after each finished video | the two addresses that you opened, the last deploy | the site has no concept videos | video.md "On the site" |
| V13 | lesson | [O] Film, page and diagram belong together: the parts have the same names and the same order in all three, and they tell the same job of the same person | the output of the script that compares them, or the three lists | the lesson has no video | one-lesson.md |
| V14 | lesson | [O] Film, page and diagram do not repeat each other: each has its own work, and no more than 15% of the page sentences and 25% of the diagram sentences say nearly the same as another one | the output of scripts/repeat.py, and the answers of a fresh reader of the whole lesson | the lesson has no video | one-lesson.md |
| V15 | lesson | [O] The lesson says where a developer meets the topic, how he uses it and when, and builds each hard idea in small steps with a real example | the list of the hard ideas with their steps in the film and their part on the page | never | one-lesson.md |
| V16 | lesson | [O] The film opens with a drawn person in a real place and the screen of this person: the problem is shown and said, then the name of the topic, then the promise. The person is the one to whom it happens. Two signs say Expected (green) and Wrong (red). The last picture shows the cure in green. Everything is straight | the answers of a fresh reader to the lines of step 1 alone, and the motion frames that you looked at | never | companions/concept-video/opening.md |
| V20 | lesson | [O] The story of the opening is true to life: each step follows from the one before, and no compiler, test or review would stop the fault earlier. Each tool has its one look. A panel "Behind the scene" is there only for a hidden cause, and its drawing is an object of this topic that no other film of the site has | the story as a chain of sentences with "so", the line of this film in the list of shapes | never | companions/concept-video/opening.md |
| V21 | site | [O] The note button of the player switches the score off, changes its loudness and offers other scores from a list file; the default is Soft marimba AI 2 | the button that you used on the live site, in Chrome and in Safari | the videos have no score | video.md |
| V22 | lesson | [O] Before the render, the maker and a fresh checker looked at every slide with its sentence: true stories, each told action is seen, a red, green or blue sign on each problem, cure and explained thing. The record of the film is closed (cv.py slides, signs, scan, record) | the record file with its seven lines and its fingerprint | never | companions/concept-video/check.md |
| V17 | lesson | [O] Chats stand in an iPhone, issues and pull requests look like GitHub, the coding assistant looks like Claude Code, the terminal has the oh-my-zsh look with the Fast colours, as on the page. A few important commands are typed while the voice speaks. All other boxes have the calm Apple material of skin.js, and no flat grey box is left | the steps with real screens, and the stills that you looked at | never | companions/concept-video/style.md |
| V23 | lesson | [O] Each thing that the industry knows (Pod, node, etcd, container, database, queue, agent) has its known sign from known.js, each kind its own, and only where it helps; the app of the story has a name and a sign | the list of the things in the film with their sign | the film shows no such thing | owner-decisions.md |
| V24 | lesson | [O] Each new word of the topic has its own step in the film (why, what, a moving example, what happens without it), with a camera that goes into one big picture; the page of a system has the zoom picture with a real command for each stop | the list of the new words with their step, and the zoom picture pressed on a phone | the topic has no new word | owner-decisions.md |
| V25 | lesson | [O] Each command on the screen of the film has its words in the voice, and no command that the job needs is missing. A system with five parts or more has one map of all parts, in the film and on the page | the list of the commands with their sentence, and the step and the figure with the map | the film shows no command and no system | video.md "The form in short" |
| V18 | lesson | [O] The film is one file of 1440p for the viewer, compressed one time and lightly, with right colours in Chrome and Safari. If the host has a size limit, it goes up in pieces and the worker joins them | the height from ffprobe, and on the live site 206 for bytes over a cut and a jump over a cut in Chrome and in Safari | never | video.md "On the site" |
| V19 | lesson | [O] The lead of the page says the problem of the opening scene in clear words, 40 words at most, no riddle, in other sentences than the film | the lead with its number of words, next to the problem sentence of the film | the lesson has no video | one-lesson.md "The page" |
| V6 | lesson | [W] cv.py check empty scan found nothing, the finished film has about 199 words a minute and no blinks, and you looked at its frames | the output of the check, the frames that you opened | never | video.md |
| V3 | lesson | [W] Each spoken line of an old video that is now wrong is in a list for the owner | the list, or "none" | the lesson has no old video | video.md |

## Check, ship, report

| Id | For | What must be true | Proof that closes it | Does not apply when | Read |
|---|---|---|---|---|---|
| L7 | lesson | [W] The page has each block: before you start, guess, parts, comparison, worked example, lab, from memory, quiz, explain it back, remember, key terms, sources, next | the blocks that are missing, with the reason | never | page.md "Order of a lesson page" |
| A5 | site | [O] At the end, one-off output is deleted and each reusable thing is kept, after the owner said yes | the list of what was deleted and what was kept, with sizes | never | owner-decisions.md "Way of work" |
| A1 | lesson | [W] The page is opened at 1280 and 390 px, light and dark: nothing cut, nothing sideways, 0 console errors, labels fit at 115% and weight 600 | the pages that you opened | never | acceptance.md |
| A2 | lesson | [W] The coordinator ran each check again and did not trust the report of a writer. Only the files of the writer changed | the results | no writer, you did the work | briefs.md "What the coordinator checks" |
| A3 | lesson | [W] The build is from the commit. The live page was fetched and opened | the address | the owner did not ask for a deploy | process.md steps 9 and 10 |
| A4 | lesson | [W] The report says what is live, what you checked, and what nobody tested | the report | never | acceptance.md |
| R1 | site | [O] Each lasting decision of the owner is in the skill or guide that owns it | the file and the line | the owner decided nothing new | owner-decisions.md |
| R3 | site | [O] After each release, the report lists what is completed and what is pending | the two lists | never | acceptance.md |
| R2 | site | [W] All lessons have the same format, or the report says which ones do not | the count | one lesson only | acceptance.md |
