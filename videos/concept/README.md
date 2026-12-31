# Concept videos of Systems from Zero

One folder for each video (`txn-07/`): `story.json` (the words), `parts.js` and `scenes.js` (the pictures). `cast.js` has the people. `cv.json` has the paths of this Mac.
Run each step with `python3 engine/cv.py txn-07 check` (also `voice time look review frames listen render publish`).

## engine/
A copy of the engine of the skill `concept-video`, with the approved object look of AI Engineer from zero (its `engine2`, 23 December 2026). When that look is in the plugin, take the plugin's files again and keep only these local changes:

- `js/objects-travel.js`: the travel agency, the airline desk, the hotel desk, the office book, the suitcase.
- `js/pro.js`: the pose `call` (a phone at the ear, hand `ear`), and `scene` in `P.view` (another view in a window).
- `js/objects-clinic.js`: `P.clock` and `P.radiator` for other files.
- `js/kit.js`: what leaves at a word stays in its place until it is gone, and a new object starts 0.1 s later, so two values are never on each other.
- `js/deck.css`, `js/ui.js`, `js/kit.js`: rounder cards and labels with a softer shadow (`lift1`, `lift2`).
