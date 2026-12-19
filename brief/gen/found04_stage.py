"""The stage of lesson found-04: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/found04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the mail room of your social app at the morning rush. Each person wants new letters fast.
2. The people: Cleo, who comes for her mail; Zoe, a sender with 67,725 followers; Ben, who follows 4,000 senders.
3. The stake: the room is planned for the mean sender (50.8 followers), and Zoe has more than 1,300 times that.
4. The search: one letter of Zoe on its way to Cleo, from near: count the lookups and the copies.
5. The first fix: one pile per sender costs 400 million lookups a second; one pigeonhole per person makes a read one
   lookup, but one post of Zoe keeps the clerks busy for 13.5 seconds, and the mail behind it waits.
6. The turn: senders above copies a second times the deadline (25,000 followers) put their letters on a table by the
   door, and each follower takes one on the way out. The slowest delivery drops to 4.7 seconds. The limit: a read
   costs 3.1 lookups, and the heavy follower Ben still gets a copy of each letter, so he gets half of them.
7. The return: the next morning, Cleo gets her mail in time, and Zoe posts again. In your code: which key is your Zoe?

The picture is the analogy of the lesson (brief/retrofit/found-04.md): the mail room of the video `home-timeline`.
One pile per sender is fan-out on read, one pigeonhole per person is fan-out on write (a materialized view), and the
table by the door is the merge at read time of the hybrid. It breaks at lossy fan-out, and the stage says so.
Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Zoe stands at the back on the centre line, Cleo at the
front on the centre line. The pile (left) and the pigeonholes (right) are a mirror pair, with links along u = -7,
v = -4, v = 7 and u = 4. The table by the door stands in front, right of Cleo, with a link along v = -4. Ben stands where Cleo
stands, in the last chapter only: he is the other reader.
"""

A_P, P_C, A_H, H_C, T_C, H_B = "ap", "pc", "ah", "hc", "tc", "hb"

ROOM = ["ana", "pile", "holes", "cleo"]
HIDE_ALL = {A_P: "hide", P_C: "hide", A_H: "hide", H_C: "hide", T_C: "hide", H_B: "hide"}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric mail room. Zoe, a sender, stands at the back. A tray with a pile of letters stands on the "
           "left, and a rack of pigeonholes stands on the right. Cleo stands at the front. In front of her are a small "
           "table by a door, with letters on it.",
    "legend": [["a letter or a copy: a write", "req"], ["a lookup when a person reads", "back"],
               ["a post with many copies to make", "heavy"]],
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},
    "slots": {
        "top": {"wide": [0, -154], "phone": [0, -196]},
        "left": {"wide": [-218, -86], "phone": [0, 103]},
        "right": {"wide": [218, -86], "phone": [0, 129]},
    },
    "things": {
        "ana": {"kind": "Person", "at": [-7, 7], "phone": [-7, 7], "name": "Zoe",
                "opts": {"role": "person", "shirt": "orange", "face": "right", "hold": "none", "skin": "medium",
                         "hair": "#2b211c"}},
        "pile": {"kind": "LetterTray", "at": [-7, -4], "phone": [-7, -1], "name": "Piles per sender",
                 "opts": {"letters": 3}},
        "holes": {"kind": "Trays", "at": [4, 7], "phone": [1, 7], "name": "Pigeonholes",
                  "opts": {"bins": [{"n": 1}, {"n": 2}, {"n": 1}, {"n": 2}, {"n": 1}, {"n": 0}]}},
        "cleo": {"kind": "Person", "at": [4, -4], "phone": [1, -1], "name": "Cleo",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "light",
                          "hair": "#a0703c", "bun": True}},
        "ben": {"kind": "Person", "at": [4, -4], "phone": [1, -1], "name": "Ben",
                "opts": {"role": "person", "shirt": "blue", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17", "glasses": True}},
        "table": {"kind": "HallTable", "at": [10, -4], "phone": [5, -1], "name": "Table by the door",
                  "opts": {"letters": 0}},
    },
    "links": {
        A_P: ["ana", "pile", {"heads": "end"}],
        P_C: ["pile", "cleo", {"heads": "end"}],
        A_H: ["ana", "holes", {"heads": "end"}],
        H_C: ["holes", "cleo", {"heads": "end"}],
        T_C: ["table", "cleo", {"heads": "end"}],
        H_B: ["holes", "ben", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: the load parameters, and the stake
            "part": 0,
            "title": "The mean sender has 50.8 followers, and Zoe has 67,725",
            "chips": ["The demo prints followers per account", "Mean 50.8, p50 21, max 67,725",
                      "The mean hides the key that breaks it"],
            "show": ROOM,
            "links": dict(HIDE_ALL),
            "beats": [
                {"say": "It is the morning rush in the mail room of your social app. Cleo wants her letters fast.",
                 "mark": ["cleo"],
                 "notes": [["top", "the mail room: the home timelines", "sand"]]},
                {"say": "A rate is not enough, so you count the followers of each sender.",
                 "mark": ["pile"],
                 "notes": [["top", "a load parameter: followers per sender", "plain"]]},
                {"say": "The mean sender has 50.8 followers, and the median sender has 21.",
                 "voice": "The mean sender has fifty point eight followers, and the median sender has twenty-one.",
                 "mark": ["pile"],
                 "notes": [["left", "mean 50.8, p50 21", "plain"]]},
                {"say": "Then you find Zoe. She has 67,725 followers, more than 1,300 times the mean.",
                 "voice": "Then you find Zoe. She has about sixty-eight thousand followers, more than thirteen hundred times the mean.",
                 "mark": ["ana"],
                 "notes": [["top", "max: Zoe, with 67,725 followers", "danger"]]},
                {"say": "In the code, that is a count per key, and Zoe is its maximum. So how does Cleo get her mail today?",
                 "mark": ["ana"]},
            ],
        },
        {   # chapter 2, part 2: fan-out on read, the piles
            "part": 1,
            "title": "Cleo's visit costs one lookup for each sender that she follows",
            "chips": ["`posts` joined with `follows`", "50.8 lookups per read, 4,000 at most",
                      "400 million lookups a second"],
            "show": ROOM,
            "links": {A_H: "hide", H_C: "hide", T_C: "hide", H_B: "hide", A_P: "solid", P_C: "solid"},
            "beats": [
                {"say": "The room keeps one pile for each sender. Zoe's letter goes on her own pile.",
                 "mark": ["pile"], "move": [[A_P, "req", 0]],
                 "notes": [["left", "one pile per sender", "sand"]]},
                {"say": "Cleo comes in. A clerk goes through the pile of each sender that she follows.",
                 "mark": ["cleo"], "move": [[P_C, "back", 0], [P_C, "back", 600], [P_C, "back", 1200]]},
                {"say": "In the code, the piles are a `posts` table. A read costs 50.8 lookups on average, 4,000 at most.",
                 "voice": "In the code, the piles are a posts table. A read costs fifty point eight lookups on average, four thousand at most.",
                 "mark": ["pile"],
                 "notes": [["top", "fan-out on read: 50.8 lookups per read", "plain"]]},
                {"say": "Take 2 million reads a second, with 200 follows each: 400 million lookups a second.",
                 "voice": "Take two million reads a second, with two hundred follows each: four hundred million lookups a second.",
                 "mark": ["cleo"], "move": [[P_C, "back", 0], [P_C, "back", 400], [P_C, "back", 800]],
                 "notes": [["top", "2,000,000 x 200 = 400 million lookups", "danger"]]},
                {"say": "A read waits for its slowest lookup: 87% of reads wait. Can the clerks sort the mail early?",
                 "voice": "A read waits for its slowest lookup: eighty-seven percent of reads wait. Can the clerks sort the mail early?",
                 "mark": ["cleo"],
                 "notes": [["top", "87% of reads wait for a slow lookup", "danger"]]},
            ],
        },
        {   # chapter 3, part 3: fan-out on write, the pigeonholes
            "part": 2,
            "title": "Pigeonholes make each read one lookup, and each post costly",
            "chips": ["A ready-made timeline for each user", "1.16 million writes, 345 times less",
                      "31 million followers: about 108 s"],
            "show": ROOM,
            "links": {A_P: "hide", P_C: "hide", T_C: "hide", H_B: "hide", A_H: "solid", H_C: "solid"},
            "beats": [
                {"say": "So each person gets a pigeonhole, and a clerk copies each letter to each follower.",
                 "mark": ["holes"], "move": [[A_H, "req", 0], [A_H, "req", 500], [A_H, "req", 1000]],
                 "set": {"holes": {"bins": [{"n": 2}, {"n": 3}, {"n": 2, "hit": True}, {"n": 3}, {"n": 2}, {"n": 1}]}},
                 "notes": [["right", "one pigeonhole per person", "sand"]]},
                {"say": "Cleo takes her mail in one move. In the code, the pigeonhole is a materialized view.",
                 "mark": ["cleo"], "move": [[H_C, "back", 0]],
                 "notes": [["top", "fan-out on write: 1 lookup per read", "mint"]]},
                {"say": "The model needs about 1.16 million writes a second: 345 times less work.",
                 "voice": "The model needs about one point one six million writes a second: three hundred and forty-five times less work.",
                 "mark": ["holes"]},
                {"say": "Twitter ran it in 2012: 3.5 seconds at the median to reach 1 million followers.",
                 "voice": "Twitter ran it in twenty twelve: three and a half seconds at the median to reach one million followers.",
                 "mark": ["holes"]},
                {"say": "Then a pop singer with 31 million followers posts: about 108 seconds of copies. Zoe is next.",
                 "voice": "Then a pop singer with thirty-one million followers posts: about one hundred and eight seconds of copies. Zoe is next.",
                 "mark": ["ana"], "move": [[A_H, "heavy", 0]],
                 "notes": [["top", "31 million copies: about 108 s", "danger"]]},
            ],
        },
        {   # chapter 4, part 4: the celebrity, the threshold and the table by the door
            "part": 3,
            "title": "Zoe's letters wait on a table by the door, and mail is on time",
            "chips": ["`celebrityThreshold` = W x d", "Above 25,000 followers: merge at read",
                      "Each read costs 3.1 lookups"],
            "callout": ["insight", "Rule", "No sender with more than W x d followers can arrive in time. Merge those at read time."],
            "show": ROOM + ["table"],
            "links": {A_P: "hide", P_C: "hide", H_B: "hide", A_H: "solid", H_C: "solid", T_C: "solid"},
            "set": {"holes": {"bins": [{"n": 2}, {"n": 3}, {"n": 2}, {"n": 3}, {"n": 2}, {"n": 1}]}},
            "beats": [
                {"say": "The clerks copy 5,000 letters a second. Zoe's post alone needs 13.5 seconds.",
                 "voice": "The clerks copy five thousand letters a second. Zoe's post alone needs thirteen and a half seconds.",
                 "mark": ["ana"], "move": [[A_H, "heavy", 0]],
                 "notes": [["top", "67,725 / 5,000 = 13.5 s", "danger"]]},
                {"say": "The letters behind her wait too, so Cleo's mail is late. That is the celebrity problem.",
                 "mark": ["cleo"]},
                {"say": "So you draw a line: copies a second times the deadline. That is 25,000 followers.",
                 "voice": "So you draw a line: copies a second times the deadline. That is twenty-five thousand followers.",
                 "mark": ["ana"],
                 "notes": [["top", "the line: W x d = 25,000 followers", "plain"]]},
                {"say": "Above the line, letters go on the table by the door. Followers take one on the way out.",
                 "mark": ["table"], "set": {"table": {"letters": 2}}, "move": [[T_C, "back", 700]],
                 "notes": [["right", "the table by the door: merge at read", "sand"]]},
                {"say": "The slowest delivery is now 4.7 seconds, and reads cost a bit more. Who gets too many copies now?",
                 "voice": "The slowest delivery is now four point seven seconds, and reads cost a bit more. Who gets too many copies now?",
                 "mark": ["cleo"], "move": [[T_C, "back", 0], [H_C, "back", 300]],
                 "notes": [["top", "slowest delivery: 4.7 s, not 13.5 s", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: the heavy follower, lossy fan-out; back to the first scene
            "part": 4,
            "title": "Ben follows 4,000 senders, so he gets half of his copies",
            "chips": ["`min(2000 / follows, 1)`", "4,000 follows: half of the writes",
                      "No mail room drops letters"],
            "show": ["ana", "pile", "holes", "ben", "table"],
            "links": {A_P: "hide", P_C: "hide", H_C: "hide", A_H: "solid", T_C: "hide", H_B: "solid"},
            "set": {"table": {"letters": 2}},
            "beats": [
                {"say": "Ben follows 4,000 senders. Each of their letters means one more copy for him.",
                 "voice": "Ben follows four thousand senders. Each of their letters means one more copy for him.",
                 "mark": ["ben"], "move": [[A_H, "req", 0], [H_B, "req", 300], [H_B, "req", 800]],
                 "notes": [["top", "Ben: 4,000 follows", "sand"]]},
                {"say": "Bluesky gives each user a share: `min(2000 / follows, 1)`. Ben gets half of his copies.",
                 "voice": "Bluesky gives each user a share: two thousand divided by the follows, at most one. Ben gets half of his copies.",
                 "mark": ["ben"],
                 "notes": [["top", "min(2000 / follows, 1): Ben gets half", "plain"]]},
                {"say": "Its fan-out jobs for large accounts took 5 to 10 minutes before, and less than 10 seconds after.",
                 "voice": "Its fan-out jobs for large accounts took five to ten minutes before, and less than ten seconds after.",
                 "mark": ["holes"],
                 "notes": [["top", "5 to 10 minutes, then less than 10 s", "mint"]]},
                {"say": "Here the picture breaks: no mail room throws letters away. A skipped post costs its reader almost nothing.",
                 "mark": ["holes"]},
                {"say": "Next morning, Cleo has her mail in time. In your code, which key is your Zoe?",
                 "mark": ["cleo"], "remove": ["ben"], "add": ["cleo"],
                 "links": {H_B: "hide", H_C: "solid", T_C: "solid"},
                 "notes": [["top", "which key in your code is your Zoe?", "mint"]]},
            ],
        },
    ],
}
