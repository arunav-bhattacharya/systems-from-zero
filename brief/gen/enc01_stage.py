"""The stage of lesson enc-01: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/enc01.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: you move house. Anna packs at the old house, and Ben unpacks at the new house.
2. The people: Anna packs the boxes (the writer), Ben unpacks them (a reader), and Nina unpacks a second copy (a
   second reader).
3. The stake: on the first evening, the fridge note says "pans: left cupboard", and the left cupboard of the new
   kitchen is empty. The note was an address that only the old kitchen knew.
4. The search: one box, from near: what goes in it, and what its labels say.
5. The first fix: a box that names its own helper (Java serialization). A stranger's box runs its helper before Ben
   looks. Then a plain list that each reader reads (JSON): a long id rounds, and a new item splits the readers.
6. The turn: pack the values themselves, each with its label, in a tight binary box. The labels are still 45 of 84
   bytes, and only an order that Anna and Ben agree on first (a schema) drops them: 39 bytes.
7. The return: the next evening, the pans are in the new cupboard, and each id has its 19 digits. In your code:
   which id still travels as a JSON number?

The picture is the analogy of the lesson (brief/retrofit/enc-01.md): packing for a move. The note on the fridge is a
reference, the box is the row of bytes, and each label is a field name. Each number of the stage is a number of the
lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The box is on the centre line, Anna and Ben are a
mirror pair at the back with links along v = 0 and u = 0, and the two houses stand behind them. The fridge (left)
and the stranger's box (right) are a mirror pair, and the guard stands on the link from the stranger's box to Ben.
Nina (right front) and the packing list (left front) are a mirror pair.
"""

A_X, X_B, X_N, P_B = "ax", "xb", "xn", "pb"   # Anna to the box, the box to Ben, the box to Nina, the stranger's box to Ben

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric floor for a move. Anna stands at the back left in front of the old house, and Ben stands at "
           "the back right in front of the new house. An open box stands between them in the middle. A fridge stands at the left, and a parcel from a stranger and a guard house stand at the right. Nina "
           "stands at the right front, and a packing list stands at the left front.",
    "legend": [["values that go into the box", "write"], ["a box that goes to a reader", "msg"],
               ["a box from a stranger", "poison"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [-3, -193]},
        "bottom": {"wide": [0, 136], "phone": [0, -168]},
    },
    "things": {
        "oldh": {"kind": "House", "at": [-16, 0], "phone": None, "name": "Old house"},
        "newh": {"kind": "House", "at": [0, 16], "phone": None, "name": "New house"},
        "anna": {"kind": "Person", "at": [-8, 2], "phone": [-12, 6], "name": "Anna",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [-2, 8], "phone": [-6, 12], "name": "Ben",
                "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "box": {"kind": "BigBox", "at": [-2, 2], "phone": [-6, 6], "name": "The box", "opts": {"label": 12, "tag": "pans"}},
        "fridge": {"kind": "Fridge", "at": [-8, -8], "phone": [2, -2], "name": "Fridge note",
                   "opts": {"food": 0}},
        "parcel": {"kind": "Parcel", "at": [8, 8], "phone": [-6, 6], "name": "Stranger's box",
                   "opts": {"label": "?", "tone": "violet"}},
        "bar": {"kind": "BorderBar", "at": [3, 8], "phone": None, "name": "Allow list",
                "opts": {"sign": "allow", "open": False}},
        "nina": {"kind": "Person", "at": [6, 2], "phone": [2, 6], "name": "Nina",
                 "opts": {"role": "person", "shirt": "purple", "face": "left", "hold": "none", "skin": "mid",
                          "hair": "#2b211c"}},
        "list": {"kind": "NoteCard", "at": [-2, -6], "phone": [-6, -2], "name": "Packing list",
                 "opts": {"title": "schema", "rows": ["paymentId", "merchant", "tags"]}},
    },
    "links": {
        A_X: ["anna", "box", {"heads": "end"}],
        X_B: ["box", "ben", {"heads": "end"}],
        X_N: ["box", "nina", {"heads": "end"}],
        P_B: ["parcel", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a reference means nothing in another place
            "part": 0,
            "title": "The fridge note points to a cupboard that is empty here",
            "chips": ["`merchant`, `currency`, `tags` hold addresses", "An encoder writes each value into bytes",
                      "A raw copy points to the wrong memory"],
            "show": ["oldh", "newh", "anna", "ben", "box", "fridge"],
            "links": {X_N: "hide", P_B: "hide"},
            "set": {"box": {"goods": False}},
            "beats": [
                {"say": "You move house. Anna packs at the old house, and Ben unpacks at the new one.",
                 "mark": ["anna", "ben"],
                 "notes": [["top", "one move: the old house to the new house", "sand"]]},
                {"say": "On the fridge, a note says \"pans: left cupboard\". Anna packs the note, and not the pans.",
                 "voice": "On the fridge, a note says: pans, left cupboard. Anna packs the note, and not the pans.",
                 "mark": ["fridge"],
                 "notes": [["bottom", "pans: left cupboard", "sand"]]},
                {"say": "That evening, Ben opens the left cupboard of the new kitchen. It is empty.",
                 "mark": ["ben"],
                 "notes": [["bottom", "the left cupboard here is empty", "danger"]]},
                {"say": "In the code, the note is a reference. The fields `merchant`, `currency` and `tags` of the payment hold addresses.",
                 "voice": "In the code, the note is a reference. Three fields of the payment hold addresses, and an address means nothing in another process.",
                 "mark": ["fridge"],
                 "notes": [["top", "an address works in one process only", "plain"]]},
                {"say": "So Anna packs the pans themselves into a box. But who tells Ben how to unpack it?",
                 "mark": ["box"], "set": {"box": {"goods": True}}, "move": [[A_X, "write", 0]],
                 "notes": [["top", "encoding: the values go into bytes", "mint"]]},
            ],
        },
        {   # chapter 2, part 2: Java serialization, the box names its own helper
            "part": 1,
            "title": "A stranger's box names a helper, and the helper runs first",
            "chips": ["`ObjectInputStream.readObject()`", "The class in the bytes runs before the cast",
                      "A gadget chain runs a command"],
            "callout": ["warn", "Rule", "Never decode Java serialization from a stranger. Allow only the classes that you name."],
            "show": ["oldh", "newh", "anna", "ben", "box", "fridge"],
            "links": {X_N: "hide", P_B: "hide"},
            "beats": [
                {"say": "Anna tries the easy way first: her box names the helper who unpacks it.",
                 "mark": ["box"], "move": [[X_B, "msg", 0]]},
                {"say": "In the code, this is Java serialization. The payment took 309 bytes, and the bytes name its class.",
                 "voice": "In the code, this is Java serialization. The payment took three hundred nine bytes, and the bytes name its class.",
                 "mark": ["box"],
                 "notes": [["top", "309 bytes, starting with ac ed 00 05", "plain"]]},
                {"say": "Then a box from a stranger comes to the door. It names a different helper.",
                 "mark": ["parcel"], "add": ["parcel"], "remove": ["box"], "links": {P_B: "solid", A_X: "hide", X_B: "hide"}, "move": [[P_B, "poison", 0]],
                 "notes": [["bottom", "the bytes name AuditHook", "danger"]]},
                {"say": "That helper works before Ben looks in the box. `AuditHook` printed its line before the `ClassCastException`.",
                 "voice": "That helper works before Ben looks in the box. The hook printed its line before the class cast error.",
                 "mark": ["ben"],
                 "notes": [["bottom", "readObject ran, then the cast failed", "danger"]]},
                {"say": "So Ben puts a guard at the door with a list of allowed helpers. Now the hook never runs.",
                 "mark": ["ben"], "add": ["bar"],
                 "notes": [["bottom", "filter status: REJECTED", "mint"]]},
            ],
        },
        {   # chapter 3, part 3: JSON, plain values, and a long id that rounds
            "part": 2,
            "title": "Ben's browser reads the id as a double, and 4017 becomes 4000",
            "chips": ["`JSON.parse` in a browser", "Near the id, the doubles are 256 apart",
                      "Two payments get one id, with no error"],
            "show": ["oldh", "newh", "anna", "ben", "box", "fridge"],
            "links": {X_N: "hide", P_B: "hide"},
            "beats": [
                {"say": "So Anna writes a plain list in JSON. Each reader reads it, and no helper runs.",
                 "voice": "So Anna writes a plain list in Jason. Each reader reads it, and no helper runs.",
                 "mark": ["box"], "move": [[X_B, "msg", 0]],
                 "notes": [["top", "JSON: 116 bytes of text", "plain"]]},
                {"say": "Each box has the payment id 1849204436731904017. Ben's browser makes it a double.",
                 "voice": "Each box has a payment id of nineteen digits. Ben's browser makes it a double.",
                 "mark": ["ben"],
                 "notes": [["top", "sent: 1849204436731904017", "sand"]]},
                {"say": "Near that id, doubles are 256 apart. So Ben's screen shows an id that ends in 4000, a different payment.",
                 "voice": "Near that id, doubles are two hundred fifty-six apart. So Ben's screen shows an id that ends in four thousand, a different payment.",
                 "mark": ["ben"],
                 "notes": [["top", "read: 1849204436731904000", "danger"]]},
                {"say": "The next id ends in 4100, and shows the same id. No error comes.",
                 "voice": "The next id ends in four thousand one hundred, and shows the same id. No error comes.",
                 "mark": ["ben"],
                 "notes": [["top", "4017 and 4100 both show 4000", "danger"]]},
                {"say": "The fix is quotes: a string keeps all 19 digits. But what about an item that nobody listed?",
                 "voice": "The fix is quotes: a string keeps all nineteen digits. But what about an item that nobody listed?",
                 "mark": ["ben"],
                 "notes": [["top", "as a string: all 19 digits", "mint"]]},
            ],
        },
        {   # chapter 4, part 4: JSON has no schema, so each reader guesses
            "part": 3,
            "title": "One new item passes Ben and stops Nina, because no list says it",
            "chips": ["Node and Jackson read one record", "`tipMinor` gives Node 6 keys",
                      "Jackson fails on the field it does not know"],
            "show": ["oldh", "newh", "anna", "ben", "box", "fridge", "nina", "list"],
            "links": {P_B: "hide"},
            "beats": [
                {"say": "Anna adds a tip of 200 to the box. Nothing in JSON says which items a box must have.",
                 "voice": "Anna adds a tip of two hundred to the box. Nothing in Jason says which items a box must have.",
                 "mark": ["box"], "move": [[A_X, "write", 0]],
                 "notes": [["top", "new field: tipMinor = 200", "plain"]]},
                {"say": "Ben reads it in Node, and his record has 6 keys. He keeps the tip.",
                 "voice": "Ben reads it in Node, and his record has six keys. He keeps the tip.",
                 "mark": ["ben"], "move": [[X_B, "msg", 0]],
                 "notes": [["top", "Node: 6 keys", "mint"]]},
                {"say": "Nina reads the same box with Jackson and a Kotlin class. She stops with `UnrecognizedPropertyException`.",
                 "voice": "Nina reads the same box with Jackson and a Kotlin class. She stops with an unrecognized property error.",
                 "mark": ["nina"], "move": [[X_N, "msg", 0]],
                 "notes": [["top", "Jackson: Unrecognized field \"tipMinor\"", "danger"]]},
                {"say": "A box with no `tags` stops Nina too. In the code, a packing list is a schema, and JSON carries none.",
                 "voice": "A box with no tags stops Nina too. In the code, a packing list is a schema, and Jason carries none.",
                 "mark": ["list"],
                 "notes": [["top", "a schema: the fields and their types", "sand"]]},
                {"say": "JSON Schema writes the list down. And each label in the box still takes room.",
                 "voice": "Jason Schema writes the list down. And each label in the box still takes room.",
                 "mark": ["list"],
                 "notes": [["top", "JSON Schema: the list, written down", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: binary JSON keeps the names; back to the first scene
            "part": 4,
            "title": "A tighter box still spells each label: 45 of its 84 bytes",
            "chips": ["MessagePack, CBOR, BSON", "84 bytes, and the names take 45",
                      "No names only with a schema"],
            "callout": ["insight", "Rule", "Each name in each record costs bytes. To drop the names, agree on a schema first."],
            "show": ["oldh", "newh", "anna", "ben", "box", "fridge", "list", "nina"],
            "links": {P_B: "hide"},
            "beats": [
                {"say": "So Anna packs tighter, with MessagePack. The id goes in as a number: 9 bytes, not 19 digits.",
                 "voice": "So Anna packs tighter, with MessagePack. The id goes in as a number: nine bytes, not nineteen digits.",
                 "mark": ["box"], "move": [[A_X, "write", 0]],
                 "notes": [["top", "JSON 116, CBOR 85, MessagePack 84 bytes", "plain"]]},
                {"say": "The box drops from 116 bytes to 84. But each label is still in it.",
                 "voice": "The box drops from one hundred sixteen bytes to eighty-four. But each label is still in it.",
                 "mark": ["box"]},
                {"say": "The labels take 45 of the 84 bytes. The five values alone take 39.",
                 "voice": "The labels take forty-five of the eighty-four bytes. The five values alone take thirty-nine.",
                 "mark": ["box"],
                 "notes": [["top", "the names: 45 of 84 bytes", "danger"], ["bottom", "no names: 39 bytes", "mint"]]},
                {"say": "With no labels, Anna and Ben must agree on the order first. That agreement is a schema.",
                 "mark": ["anna", "ben"]},
                {"say": "Next evening, the pans are in the new kitchen. In your code, which id still travels as a JSON number?",
                 "voice": "Next evening, the pans are in the new kitchen. In your code, which id still travels as a Jason number?",
                 "mark": ["ben"], "move": [[X_B, "msg", 0]],
                 "notes": [["top", "which of your ids is a JSON number?", "mint"]]},
            ],
        },
    ],
}
