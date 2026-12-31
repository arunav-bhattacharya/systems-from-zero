# The people

[Owner, 25 December 2026] "Can you recreate the human characters. I don't like the way they look now. ... It looks way too childish and generic." He saw four directions (3D film, drawing, painting, photo) and chose: "I like the editorial drawing." So all people of a film are editorial drawings: a thin ink line, flat muted colour, true adult proportions, natural eyes. `"style": 2` in `cv.json` (a whole site) or `story.json` (one film) turns them on. New films always have style 2.

`assets/frames/10-the-people.jpg` shows everybody with the name that the engine knows. `assets/frames/12-the-openings.jpg` shows the 67 people in a place.

## Three places for a person

| Where | How |
|---|---|
| The opening | Large, in a real place: `KIT.ink.room` (`references/opening.md`) |
| Next to cards and code | A round portrait with the name, as in the contacts of an iPhone: `k.work.who('Zoe', x, y, scale, {...})`. A small standing person there had a face that nobody could read |
| In the analogy | A standing person in the room or at the desk: `k.draw('Figure', ...)`. The room keeps its look, only the people are drawings |

A scene that was written for the old figures needs no change. The engine takes the drawing at the same place and at the same height.

## A fixed set, used again and again

[Owner] "Don't need to create different people for every situation, you can reuse a fixed set of characters. Around 50 different characters should suffice." And: "introduce new whenever you have a need to."

- **The set:** 18 people with a name and 25 customers (`cu1` to `cu25`), each with four poses: stands, reads the phone, worried, hands on a keyboard. Then workers with one pose: `bank` 1 to 4, `site` (builder, inspector), `work` (cook, driver, nurse, guard), `work2` (waiter, mechanic, support agent with a headset, librarian). The set is complete: take a new person only when nobody fits.
- **67 openings are drawn:** a person in a place, calm and worried. `assets/people/places.json` lists the person, the side and the place of each one, and `free`: the part of the page, from x to x of 1280, where the picture is white. [Owner, after three films with the same three people] "you can add more characters and setting to the mix for the remaining videos." So take an opening that the last films did not have.
- **Full pictures:** the copy of this plugin on claude.ai has the rooms at 1280 pixels, because a save there has a size limit. The engine fetches the full picture (2560 pixels) of each room that a film uses, one time, from the public repository of the site (`assets/people/full.json`). With no network it uses the small one and says so.
- **People who sit** with the legs visible: `sit` and `sit2` (eight people without a name), `sit3` (Mia, Nina, Alice, Rosa), `sit4` (Kate, Sam, Olivia, Zoe). The scene draws the chair, the engine takes the right person.
- **A person with a name** looks the same in each film. The engine knows the person by the look in `cast.js`.
- **A person without a name** (a clerk, a cook, a customer) is played by somebody of the set. The engine chooses: woman or man, age, skin colour, and nobody who has another part in this film. It is always the same choice.
- **See the choice:** `python3 $CV DIR people`. It prints who plays whom, in which steps, and who has no drawing.
- **Change the choice** in the look of that person in the story: `who: 'Leo'`, or `who: 'bank', nr: 2` for one of the workers.
- **When a new person is right:** the work needs clothes that nobody has. `people` marks these with "in the story with coat" or "apron". Name the worker in the story, for example `who: 'work', nr: 1` for the cook or `who: 'cu13'` for the doctor.
- **Some people are never chosen by the engine:** the customers (`cu1` to `cu25`), so that a new face never changes a film that was checked, and people whose clothes say too much (`only` in `about.json`). Name them in the story when they fit: `who: 'cu4'`.
- **A customer never has the face of a named developer of the same film.**
- **Not drawn:** children, and the named people who are not in `sit3` or `sit4` when they sit. Change the scene so that an adult plays the part, or the person stands or sits behind a desk.

## Two layers that must fit

The worried picture is an **edit of the calm one**, never a second new picture. Then face and one hand change, and all other points stay. If both hands hold something (a letter, a parcel, keys), say that both hands stay: else the thing jumps to another place. Two pictures that were made separately show a second, half-visible hand.

## A new person or a new place

Only the people, and the place around them in an opening, come from Higgsfield. All objects are drawn in code. [Owner] "Dont rely on higgsfield for everything. Just use the human characters from higgsfield."

`engine/people/people.py` makes the pictures and cuts them. Each picture costs about 2 credits of the owner's plan. Say the number before you start, and never buy credits.

```bash
python3 $SKILL/engine/people/people.py DIR sheet Maria "a woman of about 45 years, ..., plain clothes"
python3 $SKILL/engine/people/people.py DIR group kitchen "1: a cook, ... 2: a waiter, ..."
python3 $SKILL/engine/people/people.py DIR place leo-train Leo "PLACE: a quiet train in the morning, ..." left
python3 $SKILL/engine/people/people.py DIR worried leo-train "he is now quietly worried: ..."
```

- `DIR` is `assets/people` of this skill for people that each site can use, or the folder `people` of `cv.json` for one site. Put it into git, but not its folder `raw`.
- Only invented adults. No famous person, no brand on clothes, no stereotype: a name, an age or a skin colour says nothing about the job. Mix them.
- Describe age, skin, hair, clothes and shoes. Plain clothes in muted colours.
- Look at each picture in full size: five fingers, both ears, the same face in all four poses, no letters in the picture.
- Write a new person into `about.json` (`sex`, `age` y, m or o, `skin`), so the engine can choose the person for a part.
- The place has the colours of the slides: white, pale blue, slate, navy, light cool oak. No orange, pink or violet, yellow only in a small thing.

## Rights

Higgsfield claims no ownership of the pictures and does not limit commercial use (terms of 16 December 2026, section 4.4). It may train on them, and nobody may say that a human drew them. Read the terms again before a new site.
