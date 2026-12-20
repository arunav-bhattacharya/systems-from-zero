"""The stage of lesson derive-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: launch day of your wallet app. A user picks a handle, such as @ana, and friends send money to it.
2. The people: Mia (user u-17) and Leo (user u-43). Both ask for @ana at the same moment.
3. The stake: both get @ana. The handles sheet holds two lines for ana, and no session reports an error.
4. The search: the sheet from near. Each sign-up reads an empty line for ana, so there is no row to hold, as on the
   booking sheet of the lesson on phantoms. 64 app servers give 31 handles a second owner.
5. The first fix: a notebook on each hook of the coat rail, but the hook is picked by the user ID. The claims of Mia
   and Leo land on two hooks, two clerks say yes: 1,137 handles for 200 names.
6. The turn: the handle picks the hook, so one clerk reads both claims in order, and Leo hears no. Money moves the same
   way: one logged request with an ID, which the clerk of the credit drops when it comes again. A late balance heals;
   an extra 645,600 cents never heal.
7. The return: the next launch day, @ana has one owner, and the money count is 400,000 again. Some rules wait for a
   check and a sorry, as an airline overbooks. In your code: which rule needs one clerk?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coat rail of the lesson on keys and
partitions (msg-05, msg-08), with a notebook (a partition of the log) on each hook and one clerk (a processor) for each
hook. The handles sheet is the booking sheet of the lesson on phantoms (txn-03): a race on an empty line. Each number of
the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is on the centre line, a little to the back, and
the handles sheet is on the centre line at the back. Mia (left) and Leo (right) are a mirror pair: each has a link to
the rail (along v = 2 and u = -2) and a link to the sheet (along u = -14 and v = 14). The checkpoint camera (step 3) and
the results card (steps 4 and 5) never show together, so they share one place on the centre line at the front. On the
phone the sheet sits two cells further back than the links want, so that the name of the rail stays clear of it.
"""

M_R, L_R, M_S, L_S = "mr", "lr", "ms", "ls"     # Mia to the rail, Leo to the rail, Mia to the sheet, Leo to the sheet

MIA = {"role": "person", "shirt": "green", "face": "right", "hold": "none", "skin": "light", "hair": "#6b4a2e", "bun": True}
LEO = {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep", "hair": "#1f1a17"}
CENTS = {"title": "cents", "rows": []}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric cloakroom. A coat rail with four numbered hooks stands in the middle, and a small notebook hangs "
           "on each hook. A paper sheet of handles stands at the back. Mia stands on the left and Leo on the right, each "
           "with a line to the rail and a line to the sheet. At the front stands an old camera or a card with results.",
    "legend": [["a claim or a request", "req"], ["an answer", "back"], ["a line written on the sheet", "write"]],
    "view": {"wide": [-350, -326, 700, 558], "phone": [-170, -296, 340, 606]},
    "slots": {
        "top": {"wide": [-190, -296], "phone": [0, 290]},
    },
    "things": {
        "rail": {"kind": "NoteRail", "at": [-2, 2], "phone": [0, 0], "name": "Coat rail: the log", "tag": "over",
                 "opts": {"hooks": 4, "lines": 1}},
        "sheet": {"kind": "LineSheet", "at": [-14, 14], "phone": [-11, 11], "name": "Handles sheet", "tag": "over",
                  "opts": {"title": "handles", "lines": ["line", "line", "free"]}},
        "mia": {"kind": "Person", "at": [-14, 2], "phone": [-9, 0], "name": "Mia, u-17", "opts": MIA},
        "leo": {"kind": "Person", "at": [-2, 14], "phone": [0, 9], "name": "Leo, u-43", "opts": LEO},
        "cam": {"kind": "OldCamera", "at": [7, -7], "phone": [8, -8], "name": "Checkpoint"},
        "card": {"kind": "NoteCard", "at": [7, -7], "phone": [8, -8], "name": "Results card", "opts": CENTS},
    },
    "links": {
        M_R: ["mia", "rail", {"heads": "both"}],
        L_R: ["leo", "rail", {"heads": "both"}],
        M_S: ["mia", "sheet", {"heads": "both"}],
        L_S: ["leo", "sheet", {"heads": "both"}],
    },
    "steps": [
        {   # chapter 1, part 1: check-then-insert gives @ana two owners
            "part": 0,
            "title": "Two sign-ups each find @ana free",
            "chips": ["`SELECT`, then `INSERT`", "Each `SELECT` finds 0 rows", "Two owners for `ana`, and no error"],
            "show": ["mia", "leo", "sheet"],
            "links": {M_R: "hide", L_R: "hide"},
            "beats": [
                {"say": "On launch day of your wallet app, Mia and Leo ask for the handle `@ana` at the same moment.",
                 "voice": "On launch day of your wallet app, Mia and Leo ask for the handle ana at the same moment.",
                 "mark": ["mia", "leo"],
                 "notes": [["top", "u-17 and u-43 both want @ana", "sand"]]},
                {"say": "Each sign-up reads the handles sheet first. The line for `ana` is empty, so each one writes.",
                 "voice": "Each sign-up reads the handles sheet first. The line for ana is empty, so each one writes.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", "free"]}},
                 "move": [[M_S, "back", 0, "back"], [L_S, "back", 200, "back"], [M_S, "write", 1500], [L_S, "write", 1700]]},
                {"say": "Now the sheet holds two lines for `ana`, and no session reports an error.",
                 "voice": "Now the sheet holds two lines for ana, and no session reports an error.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", ["clash", True], ["clash", True]]}},
                 "notes": [["top", "2 rows for ana, and no error", "danger"]]},
                {"say": "In the code, the sheet is the table `handles`. A writer waits for a row that exists, and none did.",
                 "voice": "In the code, the sheet is the handles table. A writer waits for a row that exists, and none did.",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", "clash", "clash"]}},
                 "notes": [["top", "no row yet, so nothing to lock", "plain"]]},
                {"say": "In the lab, 64 servers raced, and 31 handles got a second owner. Who decides for `@ana`?",
                 "voice": "In the lab, sixty-four servers raced, and thirty-one handles got a second owner. Who decides for ana?",
                 "mark": ["mia", "leo"], "set": {"sheet": {"lines": ["line", "line", "clash", "clash"]}},
                 "notes": [["top", "64 servers: 31 handles with 2 owners", "danger"]]},
            ],
        },
        {   # chapter 2, part 2: the handle picks the hook, and one clerk reads it in order
            "part": 1,
            "title": "The handle picks one hook and one clerk",
            "chips": ["`floorMod(hashCode, partitions)`", "`ana` on hook 0: 200 owners for 200",
                      "Key by user ID: 937 extra owners"],
            "callout": ["insight", "Rule", "Let the value that the rule is about pick the hook."],
            "show": ["rail", "mia", "leo"],
            "set": {"sheet": {"lines": ["line", "line", "free"]}},
            "links": {M_S: "hide", L_S: "hide"},
            "beats": [
                {"say": "You hang a notebook on each of 4 hooks, one clerk for each. A colleague picks the hook by user ID.",
                 "voice": "You hang a notebook on each of four hooks, one clerk for each. A colleague picks the hook by user I D.",
                 "mark": ["rail"], "add": ["rail"],
                 "notes": [["top", "a notebook on each hook, one clerk each", "sand"]]},
                {"say": "The claims land on two hooks, and two clerks say yes. That gave 1,137 handles for 200 names.",
                 "voice": "The claims land on two hooks, and two clerks say yes. That gave one thousand one hundred thirty-seven handles for two hundred names.",
                 "mark": ["rail"], "set": {"rail": {"pick": [1, 2], "bad": [1, 2]}},
                 "move": [[M_R, "req", 0], [L_R, "req", 200], [M_R, "back", 1600, "back"], [L_R, "back", 1800, "back"]],
                 "notes": [["top", "keyed by user ID: 937 extra owners", "danger"]]},
                {"say": "Key by the handle, and both claims land on hook 0. Its clerk reads them in order.",
                 "voice": "Key by the handle, and both claims land on hook zero. Its clerk reads them in order.",
                 "mark": ["rail"], "set": {"rail": {"pick": 0, "lines": [2, 1, 1, 1], "bad": []}},
                 "move": [[M_R, "req", 0], [L_R, "req", 300]],
                 "notes": [["top", "hash of ana: 96,724, so hook 0", "plain"]]},
                {"say": "Mia gets `@ana`, and Leo hears no.",
                 "voice": "Mia gets ana, and Leo hears no.",
                 "mark": ["mia", "leo"], "set": {"rail": {"pick": 0, "lines": [2, 1, 1, 1]}, "sheet": {"lines": ["line", "line", ["new", True]]}},
                 "add": ["sheet"], "move": [[M_R, "back", 0, "back"], [L_R, "back", 400, "back"]],
                 "notes": [["top", "keyed by handle: 200 owners for 200", "mint"]]},
                {"say": "In the code, a hook is a partition, and its clerk is a processor. Can clerks move money too?",
                 "mark": ["rail"], "set": {"rail": {"pick": 0, "lines": [2, 1, 1, 1]}, "sheet": {"lines": ["line", "line", "new"]}},
                 "notes": [["top", "a hook: a partition; a clerk: a processor", "sand"]]},
            ],
        },
        {   # chapter 3, part 3: one logged request moves the money, and the request ID stops the replay
            "part": 2,
            "title": "One logged line moves Mia's 8.00",
            "chips": ["`Requested(t-9, w-03, w-12, 800)`", "Clerk 3 drops the replayed credit",
                      "No ID check: money is made up"],
            "show": ["rail", "mia", "leo", "cam"],
            "set": {"rail": {"lines": 1}},
            "links": {M_S: "hide", L_S: "hide"},
            "beats": [
                {"say": "Next day, Mia sends 8.00 from `w-03` to Leo's `w-12`.",
                 "voice": "Next day, Mia sends eight from W zero three to Leo's W twelve.",
                 "mark": ["mia"],
                 "notes": [["top", "w-03 is on hook 1, w-12 on hook 3", "plain"]]},
                {"say": "She writes `Requested(t-9)` for 800 cents into notebook 1. It happens fully or not at all.",
                 "voice": "She writes requested, T nine, for eight hundred cents into notebook one. It happens fully or not at all.",
                 "mark": ["rail"], "set": {"rail": {"pick": 1, "lines": [1, 2, 1, 1]}}, "move": [[M_R, "req", 0]],
                 "notes": [["top", "Requested(t-9, w-03, w-12, 800)", "plain"]]},
                {"say": "Clerk 1 takes out 800 and writes `Credit(t-9)` into notebook 3. Clerk 3 adds it to `w-12`.",
                 "voice": "Clerk one takes out eight hundred and writes credit, T nine, into notebook three. Clerk three adds it to W twelve.",
                 "mark": ["rail"], "set": {"rail": {"pick": [1, 3], "lines": [1, 2, 1, 2]}},
                 "move": [[M_R, "back", 1200, "back"]],
                 "notes": [["top", "Accepted, and Credit(t-9) on hook 3", "plain"]]},
                {"say": "Clerk 1 faints, restarts from the checkpoint and sends the credit again. Clerk 3 knows `t-9` and drops it.",
                 "voice": "Clerk one faints, restarts from the checkpoint and sends the credit again. Clerk three knows T nine and drops it.",
                 "mark": ["cam"], "set": {"rail": {"pick": 3, "lines": [1, 2, 1, 2], "off": [1]}, "cam": {"flash": True}},
                 "notes": [["top", "t-9 is known: the copy is dropped", "mint"]]},
                {"say": "In the code, `t-9` is the request ID. What does Leo see in between?",
                 "voice": "In the code, T nine is the request I D. What does Leo see in between?",
                 "mark": ["leo"], "set": {"rail": {"lines": [1, 2, 1, 2]}},
                 "notes": [["top", "22 crashes: 854 credits, 764 accepted", "plain"]]},
            ],
        },
        {   # chapter 4, part 4: a late answer heals, a wrong answer stays
            "part": 3,
            "title": "A late answer heals; a wrong one stays",
            "chips": ["Timeliness and integrity", "`balance += delta` ends at 1,045,600",
                      "Eventually consistent hides a bug"],
            "show": ["rail", "mia", "leo"],
            "set": {"rail": {"lines": [1, 2, 1, 2]}},
            "links": {M_S: "hide", L_S: "hide"},
            "beats": [
                {"say": "Leo looks at `w-12` too early, and the 8.00 is in neither wallet. Some steps later, it arrives.",
                 "voice": "Leo looks at his wallet too early, and the eight is in neither wallet. Some steps later, it arrives.",
                 "mark": ["leo"], "move": [[L_R, "back", 0, "back"]],
                 "notes": [["top", "a stale read of w-12: it heals", "plain"]]},
                {"say": "That is timeliness, and it heals. A colleague tries two separate writes with `balance += delta`.",
                 "voice": "That is timeliness, and it heals. A colleague tries two separate writes with balance plus equals delta.",
                 "mark": ["rail"], "add": ["card"],
                 "notes": [["top", "a debit and a credit as two writes", "plain"]]},
                {"say": "The 40 wallets start with 400,000 cents. With crashes and retries, the count ends at 1,045,600.",
                 "voice": "The forty wallets start with four hundred thousand cents. With crashes and retries, the count ends at one million forty-five thousand six hundred.",
                 "mark": ["card"], "set": {"card": {"title": "cents", "rows": ["1,045,600"], "mark": "bad"}},
                 "notes": [["top", "no fault at all: still 905,600", "danger"]]},
                {"say": "With request IDs, the logged line ends at 400,000. The extra 645,600 never heals.",
                 "voice": "With request I Ds, the logged line ends at four hundred thousand. The extra six hundred forty-five thousand six hundred never heals.",
                 "mark": ["card"], "set": {"card": {"title": "cents", "rows": ["1,045,600", "847,400", "400,000"]}},
                 "notes": [["top", "no ID check: 847,400; with it: 400,000", "mint"]]},
                {"say": "That is integrity. Does each rule need one clerk?",
                 "mark": ["rail"], "set": {"card": {"title": "cents", "rows": ["1,045,600", "847,400", "400,000"]}}},
            ],
        },
        {   # chapter 5, part 5: check late and say sorry; back to the first scene
            "part": 4,
            "title": "Some rules can wait for a sorry",
            "chips": ["A merge test: invariant confluent", "Overbook by no more than 15%",
                      "Checks in app code: 70 duplicates"],
            "callout": ["insight", "Rule", "Use one clerk only for a rule that a merge can break."],
            "show": ["rail", "mia", "leo", "sheet", "card"],
            "set": {"rail": {"lines": 1}, "sheet": {"lines": ["line", "line", "new"]},
                    "card": {"title": "decider?", "rows": ["row: no", "unique: yes", "floor: yes"]}},
            "links": {M_R: "hide", L_R: "hide", M_S: "hide", L_S: "hide"},
            "beats": [
                {"say": "An airline sells more seats than the plane has, and later pays some passengers to fly later."},
                {"say": "That later step is a compensating action. The rule allows overbooking by no more than 15%.",
                 "voice": "That later step is a compensating action. The rule allows overbooking by no more than fifteen percent.",
                 "notes": [["top", "a known state, with a process", "sand"]]},
                {"say": "A check on one row survives a merge. A unique handle does not, so `@ana` keeps one clerk.",
                 "voice": "A check on one row survives a merge. A unique handle does not, so ana keeps one clerk.",
                 "mark": ["card"], "set": {"rail": {"pick": 0}},
                 "notes": [["top", "a unique value needs one decider", "plain"]]},
                {"say": "Uniqueness checked in app code let 70 duplicates in. A unique index let none in.",
                 "voice": "Uniqueness checked in app code let seventy duplicates in. A unique index let none in.",
                 "mark": ["sheet"],
                 "notes": [["top", "app code: 70; unique index: 0", "plain"]]},
                {"say": "Next launch day, `@ana` has one owner, and the count is 400,000. Which rule in your code needs one clerk?",
                 "voice": "Next launch day, ana has one owner, and the count is four hundred thousand. Which rule in your code needs one clerk?",
                 "mark": ["sheet"], "set": {"sheet": {"lines": ["line", "line", ["new", True]]}, "card": {"title": "cents", "rows": ["400,000"], "mark": "ok"}},
                 "notes": [["top", "which rule needs one clerk?", "mint"]]},
            ],
        },
    ],
}
