# Mistakes that we made

Read this before you plan, and again before you report.

| Mistake | Rule |
|---|---|
| We planned the new look for after the text, and the owner had to ask for it | Put the design system and the Style menu in the pilot |
| We then put one isometric scene in each lesson by rule, and most of them hid an order or a difference | Let the text choose the kind. No quota for a kind |
| The first stages were six summaries in a row, with a good picture. The owner asked for a story | Write the seven lines of the story first. Read the captions as one text |
| The spoken sentence had only the pale wash of the accent, and the owner did not see it | Use the full accent, and look at the page while the voice speaks |
| Many charts had two bars and repeated their title | Fewer than three numbers are a sentence. Draw the cause |
| We showed no isometric scenes until the owner asked | List the parts of the model site, and say in the plan when each one comes |
| A writer dropped the main subject of a lesson, because the Mac could not run it | Keep the subject, read a source, label it |
| Scenes passed the tool, but links ended on empty floor | A tool does not see this. Look at each picture |
| The check page had no style for the phone legend, so a correct figure looked broken | Give the check page the same CSS as the real page |
| Audio worked in Chrome, and the server had no byte ranges | Test `206` on the live site for each new media folder |
| A live file gave 404 some seconds after the deploy | Wait 30 seconds and ask again before you look for an error |
| A build script hid an error in a pipe | Use `set -eo pipefail`. Stop on each failed step |
| After a restart, `python3` was another version with no `markdown` module | Write the needed Python into the build script |
| The scratch folder was empty after a restart | Keep long-lived tools in the repository |
| A ship nearly sent a story video whose MP4 existed but whose poster and captions were still being written | Ship a video only when its `.mp4`, `.jpg`, `.vtt` and `.json` all exist |
| After a stop, we freed the locks of two videos that had already finished, so they would render again | Free only the locks of videos with no finished files |
| A status count used the MP4 alone and called a half-written video done | Count a video as done only when all four files exist |
| A shell variable with many file names failed in zsh | Write the paths, or use brace lists |
| `git push` refused the commits because of a private email setting | Use the no-reply address of the GitHub account |
| Timing tests failed with many agents on one computer | Fewer writers, one voice run at a time, and repeat alone |
| A film was compressed until it fitted the 25 MiB of the host, and its text was soft in full screen | 1440p, one light compression. Cut it for the upload and join it in the worker (`video.md`) |
| The developer of the story held the phone of a customer in the opening | Show the person to whom the problem happens |
| A new look of the opening came with strong shadows and a bright red | Show the owner one film, change one thing at a time, and make no second film before the yes |
| Old videos say numbers that are now wrong | List the wrong lines for each lesson, and tell the owner |
| A test session had the rules of the page and no builder, so it made a stage and no lesson page | Start from `assets/engine/` and build the page in the pilot |
| The stake of a story was 0.04 seconds, and people left the queue for it | The stake must be true to the number. If the number is small, count what a busy day makes of it, with a number of the lesson |
| We made 160 films, and then somebody looked at every slide. All were filmed again three times | The check with a record comes before the first render of each film |
| A developer got code out of a chat on a phone, the code called a function that does not exist, and it went live | Test each story: would a compiler, a test or a review stop it? One look for each tool |
| 150 openings had the same white card "Behind the scene" | One list of shapes for the whole site first, one object for each topic |
| The voice said that a person takes a book, and the picture showed only the person | Three pictures for each sentence of the everyday story: does the thing move at its word? |
| A new default font did not show: the browser had saved the old default as if it were a choice | A new default needs one step for old browsers: drop the old value one time, write the result back, and keep each other choice |
| The colours of an editor came from memory, and they were wrong | Take a colour, a theme or a font from its real source file. Compare the result with the real program (`tools/zshcheck.py`) |
| The terminals of a film got a new look, and a small strip with one command kept the old green | After a change of a look, search all places: large windows, small strips, boxes in the text, the zoom picture, the Style menu, the films |
| Two reports of helpers said "all repaired", and the next look found five sentences without a sign in each film | A fresh checker looks at the pictures and believes no report |
