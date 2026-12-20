"""The stage of lesson derive-06: the lesson in six steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/derive06.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the payment desk of your café, where the notebook keeps each card payment and a fraud model checks it.
2. The people: Ana, an honest customer from street B (`cust-017`); Sam, the reviewer who answers for each hold.
3. The stake: the model holds Ana's payment, because past checks looked at street B more often. Later Ana asks the café
   to erase her, and her data is in more places than the notebook.
4. The search: measure the flags for each group, keep a record of each hold for Sam, and keep fewer fields.
5. The first fix: a tombstone for Ana's key. A reader from the start still gets her email, and an event keyed by order
   number keeps her name.
6. The turn: each customer gets one key card in the key box, and the notebook keeps her name in that code. Sam shreds
   Ana's card, and each copy becomes unreadable at once. The copy of the key box in the safe brings her back, so the
   list of shredded cards is applied after each restore.
7. The return: Ana pays at the desk again, and her old lines stay unreadable. In your code: which copies of a
   customer do you keep?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the café notebook of the lessons on the
log, nearest to "erase from a log that never changes", with each customer's name in a code. The key box is the key
store, the shredder forgets a key (crypto-shredding), the safe holds the key backup, the list of shredded cards is the
erasure ledger, and the photocopies are the other copies (topics, tables, backups). It breaks at the law, and the
callout of the last step says so. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The notebook is on the centre line at the back. The card on
the left (the model card in step 1, the list of shredded cards in step 6) and the photocopies on the right are a mirror
pair, with links from the notebook along u = -8 and v = 8. Sam (front left) and Ana (front right) are a mirror pair. The
sheet of each step (the decision record, the fields, the calendar, the key box) stands on the centre line at the front.
The safe, the key box and the shredder stand in a row along V (u = 6), and their links run along that row.
"""

B_L, B_R, S_K, K_X = "bl", "br", "sk", "kx"    # notebook to the left card, notebook to the copies, safe to key box, key box to shredder

NAMES = ["Ana", "Tom", "Ana", "Lee", "Kim", "Ana", "Tom", "Lee"]
CODED = ["xqz", "pfa", "xqz", "mov", "rtw", "xqz", "pfa", "mov"]
SAM = {"role": "person", "shirt": "purple", "face": "right", "hold": "none", "skin": "mid", "hair": "#2b211c"}
ANA = {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "light", "hair": "#6b4a2e", "bun": True}
MODEL_A = {"title": "model A", "rows": ["A: 2.3%", "B: 8.3%", "186 of 211"], "mark": "bad"}
MODEL_B = {"title": "model B", "rows": ["A: 4.0%", "B: 4.3%", "188 of 211"], "mark": "ok"}
FIELDS = ["line", "line", "line", "line", "line", "line"]
CROSSED = ["line", "crossed", "line", "crossed", "line", "line"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric café payment desk. An open notebook of card payments stands at the back. A card stands on the "
           "left and a pile of photocopies on the right, each with a line from the notebook. Sam stands at the front "
           "left and Ana at the front right. In turn, the front holds a record sheet, a sheet of fields, a calendar, "
           "and a safe, a key box and a shredder.",
    "legend": [["a line copied from the notebook", "msg"], ["a key card", "mine"]],
    "view": {"wide": [-350, -250, 700, 470], "phone": [-170, -245, 340, 515]},
    "slots": {
        "top": {"wide": [0, -228], "phone": [0, 246]},
    },
    "things": {
        "book": {"kind": "LogPage", "at": [-8, 8], "phone": [-12, 12], "name": "Notebook: the log", "tag": "over",
                 "opts": {"lines": NAMES}},
        "model": {"kind": "NoteCard", "at": [-8, -3], "phone": [-10, 2], "name": "Model card", "tag": "over",
                  "opts": MODEL_A},
        "list": {"kind": "NoteCard", "at": [-8, -3], "phone": [-10, 2], "name": "Shredded list", "tag": "over",
                 "opts": {"title": "shredded", "rows": ["Ana", "", ""]}},
        "copies": {"kind": "CopyStack", "at": [3, 8], "phone": [-3, 11], "name": "Copies", "opts": {"n": 3}},
        "sam": {"kind": "Person", "at": [-2, -13], "phone": [-1, -8], "name": "Sam", "opts": SAM},
        "ana": {"kind": "Person", "at": [13, 2], "phone": [8, 1], "name": "Ana", "opts": ANA},
        "rec": {"kind": "LineSheet", "at": [6, -6], "phone": [7, -7], "name": "Decision record",
                "opts": {"title": "holds", "lines": ["line", "line"]}},
        "sheet": {"kind": "LineSheet", "at": [6, -6], "phone": [7, -7], "name": "Fields kept",
                  "opts": {"title": "fields", "lines": FIELDS}},
        "leaf": {"kind": "DayLeaf", "at": [6, -6], "phone": [7, -7], "name": "Law dates", "opts": {"month": "Feb", "day": "10"}},
        "keys": {"kind": "KeyBox", "at": [6, -6], "phone": [7, -10], "name": "Key box", "opts": {"cards": 5}},
        "safe": {"kind": "Vault", "at": [6, -12], "phone": [7, -15], "name": "Safe: key copy"},
        "shred": {"kind": "Shredder", "at": [6, 0], "phone": [7, -5], "name": "Shredder"},
    },
    "links": {
        B_L: ["book", "model", {"heads": "end"}],
        B_R: ["book", "copies", {"heads": "end"}],
        S_K: ["safe", "keys", {"heads": "end"}],
        K_X: ["keys", "shred", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a model repeats its past records
            "part": 0,
            "title": "The model holds Ana's honest payment",
            "chips": ["Model A: behaviour plus a postcode score", "False positives: 2.3% in A, 8.3% in B",
                      "A proxy carries the group in"],
            "show": ["book", "model", "sam", "ana"],
            "links": {B_R: "hide", S_K: "hide", K_X: "hide"},
            "beats": [
                {"say": "Ana from street B pays by card at your coffee shop. The fraud model holds her payment.",
                 "mark": ["ana"],
                 "notes": [["top", "Ana: honest, and held", "danger"]]},
                {"say": "The model learned from past checks, which looked at street B more often.",
                 "mark": ["book"], "move": [[B_L, "msg", 0], [B_L, "msg", 600]],
                 "notes": [["top", "past records hold past decisions", "sand"]]},
                {"say": "In the demo, fraud is 1% in each group. Model A adds a postcode score.",
                 "voice": "In the demo, fraud is one percent in each group. Model A adds a postcode score.",
                 "mark": ["model"],
                 "notes": [["top", "20,000 payments, 30% from B", "plain"]]},
                {"say": "Model A flags 2.3% of honest A customers, and 8.3% in B. Its postcode score is a proxy.",
                 "voice": "Model A flags two point three percent of honest A customers, and eight point three percent in B. Its postcode score is a proxy.",
                 "mark": ["model"],
                 "notes": [["top", "3.6 times the false alarms in B", "danger"]]},
                {"say": "Model B, on behaviour only, flags 4.0% and 4.3%. So who answers for Ana's hold?",
                 "voice": "Model B, on behaviour only, flags four point zero and four point three percent. So who answers for Ana's hold?",
                 "mark": ["model"], "set": {"model": MODEL_B},
                 "notes": [["top", "model B catches 188 of 211, A 186", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: someone answers for each decision
            "part": 1,
            "title": "Sam answers for each hold",
            "chips": ["A decision record with its request ID", "Sam overturns the hold from the record",
                      "A score alone leaves the reviewer guessing"],
            "show": ["book", "sam", "ana", "rec"],
            "links": {B_L: "hide", B_R: "hide", S_K: "hide", K_X: "hide"},
            "beats": [
                {"say": "Article 22 of the GDPR covers decisions made only by software. The person can get a human and contest it.",
                 "voice": "Article twenty-two of the G D P R covers decisions made only by software. The person can get a human and contest it.",
                 "mark": ["ana"],
                 "notes": [["top", "Uber: €824,990,000, 2018 to 2022", "danger"]]},
                {"say": "So the café writes a decision record for each hold: inputs, model version, score, reason and request ID.",
                 "voice": "So the shop writes a decision record for each hold: inputs, model version, score, reason and request I D.",
                 "mark": ["rec"], "set": {"rec": {"title": "holds", "lines": ["line", "line", ["new", True]]}},
                 "notes": [["top", "the decision record", "sand"]]},
                {"say": "Sam works the review queue and can overturn a hold.",
                 "mark": ["sam"], "set": {"rec": {"title": "holds", "lines": ["line", "line", ["new", True]]}},
                 "notes": [["top", "review queue: people who can overturn", "plain"]]},
                {"say": "Ana sees why the model held her payment. She contests it, and corrects the data that it used.",
                 "mark": ["ana"], "set": {"rec": {"title": "holds", "lines": ["line", "line", ["new", True]]}},
                 "notes": [["top", "contest path: see why, contest, correct", "mint"]]},
                {"say": "With the inputs and the model version, Sam rebuilds the decision. But what does the coffee shop keep about Ana?",
                 "mark": ["rec"], "set": {"rec": {"title": "holds", "lines": ["line", "line", ["new", True]]}},
                 "notes": [["top", "a score alone: the reviewer guesses", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: collect less, and keep it shorter
            "part": 2,
            "title": "Keep the total, not each line",
            "chips": ["Store a total, give each dataset a date", "Keep 4 fields, not each raw event",
                      "A stand-in key is not anonymous"],
            "show": ["book", "sam", "ana", "sheet"],
            "links": {B_L: "hide", B_R: "hide", S_K: "hide", K_X: "hide"},
            "beats": [
                {"say": "Ana's card lines show the pharmacy, the clinic and the bar. Nobody typed her health.",
                 "mark": ["book"],
                 "notes": [["top", "card data shows health, religion, debts", "danger"]]},
                {"say": "Consent is one lawful basis of six. Withdrawing it must be as easy as giving it.",
                 "mark": ["ana"],
                 "notes": [["top", "Art. 7(3): as easy to withdraw as to give", "plain"]]},
                {"say": "Article 5(1) gives three rules. Use data only for its purpose, keep only what you need, and keep it no longer.",
                 "voice": "Article five gives three rules. Use data only for its purpose, keep only what you need, and keep it no longer.",
                 "mark": ["sheet"], "set": {"sheet": {"title": "fields", "lines": CROSSED}},
                 "notes": [["top", "purpose, minimisation, storage limits", "sand"]]},
                {"say": "So the feature keeps one total, not each line. Each dataset gets a date when it goes.",
                 "mark": ["sheet"], "set": {"sheet": {"title": "fields", "lines": CROSSED}},
                 "notes": [["top", "one total in place of each event", "mint"]]},
                {"say": "The notebook writes Ana under a stand-in key, still personal data. And if Ana asks to be erased?",
                 "mark": ["book"], "set": {"sheet": {"title": "fields", "lines": CROSSED}, "book": {"lines": CODED}},
                 "notes": [["top", "Recital 26: a stand-in key is not anonymous", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: what the law asks of systems
            "part": 3,
            "title": "Ana asks the café to erase her",
            "chips": ["Art. 17: erase, with exceptions", "764 controllers checked: \"average\"",
                      "A source from 2024 has old AI Act dates"],
            "callout": ["warn", "Limit", "This is not legal advice. Take each decision to a lawyer."],
            "show": ["book", "sam", "ana", "leaf", "safe"],
            "set": {"book": {"lines": CODED}},
            "links": {B_L: "hide", B_R: "hide", S_K: "hide", K_X: "hide"},
            "beats": [
                {"say": "Ana asks the café to erase her data. Article 17(1) says without undue delay.",
                 "voice": "Ana asks the coffee shop to erase her data. Article seventeen, paragraph one, says without undue delay.",
                 "mark": ["ana"],
                 "notes": [["top", "Art. 17(1): erase without undue delay", "plain"]]},
                {"say": "Article 17(3) has exceptions, so the café keeps its financial records by law.",
                 "voice": "Article seventeen, paragraph three, has exceptions, so the coffee shop keeps its financial records by law.",
                 "mark": ["book"],
                 "notes": [["top", "Art. 17(3): a legal duty to keep records", "sand"]]},
                {"say": "A report from 10 February 2026 checked 764 controllers. Their level was average.",
                 "voice": "A report from the tenth of February, two thousand twenty-six, checked seven hundred sixty-four controllers. Their level was average.",
                 "mark": ["leaf"],
                 "notes": [["top", "32 authorities, 764 controllers: average", "danger"]]},
                {"say": "Half the authorities raised concerns about backups. Erasure requests must be applied again on restored systems.",
                 "mark": ["safe"],
                 "notes": [["top", "keep track of erasure requests", "sand"]]},
                {"say": "High-risk AI duties for credit scoring apply from 2 December 2027. Where does each copy of Ana live?",
                 "voice": "High-risk AI duties for credit scoring apply from the second of December, two thousand twenty-seven. Where does each copy of Ana live?",
                 "mark": ["leaf"], "set": {"leaf": {"month": "Dec", "day": "2"}},
                 "notes": [["top", "AI Act, Annex III: from 2 December 2027", "plain"]]},
            ],
        },
        {   # chapter 5, part 5: each copy keeps data its own way
            "part": 4,
            "title": "A tombstone leaves Ana's email",
            "chips": ["`retention.ms`, compaction, a tombstone", "The reader gets the email, then null",
                      "An event keyed by order keeps the name"],
            "show": ["book", "sam", "ana", "copies"],
            "set": {"book": {"lines": CODED}},
            "links": {B_L: "hide", S_K: "hide", K_X: "hide"},
            "beats": [
                {"say": "The notebook is one copy of Ana. A delete there misses the topics, tables and backups.",
                 "mark": ["copies"], "move": [[B_R, "msg", 0], [B_R, "msg", 600]],
                 "notes": [["top", "each copy has its own way out", "plain"]]},
                {"say": "A Kafka topic with time retention deletes old segments after 7 days by default.",
                 "voice": "A Kafka topic with time retention deletes old segments after seven days by default.",
                 "mark": ["copies"],
                 "notes": [["top", "retention.ms = 604,800,000 ms: 7 days", "sand"]]},
                {"say": "The coffee shop writes a tombstone for Ana's key. A reader from the start still gets her email.",
                 "mark": ["copies"], "set": {"copies": {"n": 3, "red": True}},
                 "notes": [["top", "ana@example.com, then null", "danger"]]},
                {"say": "The cleaner skips the active segment, which closes after 7 days on a quiet topic.",
                 "voice": "The cleaner skips the active segment, which closes after seven days on a quiet topic.",
                 "mark": ["copies"], "set": {"copies": {"n": 3, "red": True}},
                 "notes": [["top", "set segment.ms, max.compaction.lag.ms", "mint"]]},
                {"say": "An `OrderPlaced` event keyed by order number keeps her name. How do you erase copies that you cannot edit?",
                 "voice": "An order placed event, keyed by order number, keeps her name. How do you erase copies that you cannot edit?",
                 "mark": ["copies"], "set": {"copies": {"n": 3, "red": True}},
                 "notes": [["top", "the tombstone has another key", "danger"]]},
            ],
        },
        {   # chapter 6, part 6: crypto-shred the copies you cannot edit; back to the first scene
            "part": 5,
            "title": "Sam shreds Ana's key card",
            "chips": ["One AES-GCM key for each customer", "24 of 24, then 0, then 24 after a restore",
                      "A key backup brings the customer back"],
            "callout": ["warn", "Limit", "No source settles whether a deleted key is an erasure in law."],
            "show": ["book", "sam", "ana", "copies", "keys", "safe", "shred"],
            "set": {"book": {"lines": CODED}},
            "links": {B_L: "hide"},
            "beats": [
                {"say": "Each customer gets one key card in the key box. The notebook keeps Ana's name in her code.",
                 "mark": ["keys"], "set": {"keys": {"cards": 5, "pick": 2}},
                 "notes": [["top", "1,000 events, 50 customers, AES-GCM", "plain"]]},
                {"say": "Before the erase, all 24 lines of Ana decrypt. Sam shreds her card, and none decrypt.",
                 "voice": "Before the erase, all twenty-four lines of Ana decrypt. Sam shreds her card, and none decrypt.",
                 "mark": ["shred", "keys"], "set": {"keys": {"cards": 5, "gone": [2]}, "shred": {"card": True, "strips": 1}},
                 "move": [[K_X, "mine", 0]],
                 "notes": [["top", "decryptable: 24, then 0", "mint"]]},
                {"say": "Each copy now shows `[erased]`, and merchant totals stay the same. But the safe keeps a key copy.",
                 "voice": "Each copy now shows erased, and merchant totals stay the same. But the safe keeps a key copy.",
                 "mark": ["copies"], "set": {"keys": {"cards": 5, "gone": [2]}, "shred": {"strips": 1}, "copies": {"n": 3, "grey": True}},
                 "notes": [["top", "the log still replays", "sand"]]},
                {"say": "A restore from the safe brings all 24 back. Sam applies the list of shredded cards after each restore.",
                 "voice": "A restore from the safe brings all twenty-four back. Sam applies the list of shredded cards after each restore.",
                 "mark": ["safe", "list"], "add": ["list"],
                 "set": {"keys": {"cards": 5}, "shred": {"strips": 1}, "copies": {"n": 3, "grey": True}},
                 "move": [[S_K, "mine", 0]],
                 "notes": [["top", "restore: 24; with the list: 0", "danger"]]},
                {"say": "Ana pays at the desk again, and her old lines stay unreadable. Which copies does your code keep?",
                 "mark": ["ana", "copies"],
                 "set": {"keys": {"cards": 5, "gone": [2]}, "shred": {"strips": 1}, "copies": {"n": 3, "grey": True}},
                 "notes": [["top", "which copies does your code keep?", "mint"]]},
            ],
        },
    ],
}
