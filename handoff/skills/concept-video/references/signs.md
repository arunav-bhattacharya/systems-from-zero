# Signs: what is wrong, what is right, what we talk about

[Owner, 26 December 2026] "Ensure you give visual cues whenever you are explaining something or explaining a problem."

A sign sits on a thing that already stands in the picture. A viewer with no sound must see where the problem is.

| Kind | What the viewer sees | When |
|---|---|---|
| `bad` | A red frame and a cross; a blue label turns red | The voice tells a problem: a wrong result, a failure, a loss, a danger, a limit, a thing that does not work |
| `good` | A green frame and a tick; a blue label turns green | The voice tells the cure, the right result, the check that stops the fault |
| `look` | A blue frame | The voice explains a thing that stands there, and nothing points to it |

## The list

Write `signs.txt` in the folder of the film, one sign in a line: `step.sentence | the spoken word | kind | words that stand in the picture | stay or once`.

```text
4.3  | high    | bad  | $12,500             | once
6.2  | search  | look | Search              | once
8.4  | six     | bad  | 6 of 30             | stay
8.6  | code    | good | The code said no    | stay
9.6  | fails   | bad  | One check fails     | stay
14.2 | the#2   | look | =4096               | once
15.3 | manual  | draw | a small label "By hand" beside the list | -
```

- **The spoken word:** small letters, as in the sentence. It is the word that tells the problem or names the thing ("fails", "six"), and not the first word. `the#2` is the second "the".
- **The words in the picture:** a part of one line that is there in this sentence. The frame goes around the smallest box with this line, or around the line. `words##2` is the second line with these words, `=words` frames only these words of a longer line, `#id` is a 3D block.
- **`once`** goes at the end of the sentence. **`stay`** stays as long as the thing: a wrong total stays wrong.
- **`draw`** is a note for you: nothing is there to mark, so draw a small label or card that fits the film, then mark it. The program names these lines until they are done.

`python3 $CV DIR signs` checks the list, writes `parts-cues.js` (never change that file by hand) and makes `signs-1.jpg` with one picture for each sign. The engine reads the same list as `KIT.cues = {"8": [[4, "six", "bad", "6 of 30", 1]]}`: sentence, word, kind, words, 1 = stay.

## A good sign

- **Every sentence that states a problem has red on the exact wrong thing,** and every cure has green, each at its word. No limit for the film: as many as the sentences need, two at most in one sentence. A film of nine minutes has 15 to 30.
- On the thing that IS the problem: the wrong number, the failed line, the empty reply. Not on a person, a title or a name.
- **None where the picture shows it already:** a cross, a tick, a red or green block stands there, or a thing just came in or lit up at that word. If the film has its own sign in the same row, the engine draws only the frame.
- **Never a cross on a question, a name, a title or a right thing.** "It never touches the money" is good. "Do not mix them up" is not a problem.
- No two signs that say the opposite, no frame around half a word or around nothing, no sign on a letter. `scan` finds some of these; look at each picture for the rest.
- Red means wrong and green means right in the whole film. So the drawing under a green tick is not red, and a normal number is not red.
- Step 1 has its own two signs, "Expected" and "Wrong" (`cue` in `KIT.scr`, `references/opening.md`), and none from this list.
