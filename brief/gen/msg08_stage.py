"""The stage of lesson msg-08: the lesson in five steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/msg08.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the back office of your coffee-shop app at the morning rush: the coat rail of the topic
   `ledger-rebalance`, 6 hooks with a notebook on each, and the ledger falls behind.
2. The people: Anna, Ben and Nina, three copies of the ledger in one group (c1, c2 and c3), and the manager, who
   answers when a clerk joins or leaves (the group coordinator).
3. The stake: each time a hook changes hands, the new clerk can book lines again: 200 repeats from two joins.
4. The search: one hook, hook 3, from near, at the moment that it changes owner.
5. The first fix: let the hooks move with no handover, in the default eager way. 200 repeats, and 12 hooks handed
   back for 5 moves.
6. The turn: the handover (move the bookmark in `onPartitionsRevoked`), the new protocol that moves only 5 hooks, a
   loop that polls in time, and a fixed name for each clerk (`group.instance.id`). The limit: a crash calls no
   listener, so the key check stays.
7. The return: the next deploy moves no hook, and no line counts twice. In your code: where does your consumer commit
   before a partition leaves?

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the coat rail of the lesson on keys
and partitions, with a notebook on each hook (a partition), clerks who book the lines (consumers, as in the lesson on
the poll loop), and the red bookmark (the committed offset). Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). The rail is in the middle. Anna (front left) and Ben
(front right) are a mirror pair with links to the rail along u = 0 and v = 0. Nina comes in on the centre line at the
front. The manager (back left) has a link along v = 0. The alarm clock of the session timeout and the stopwatch of
the poll interval stand at the back on the right.
"""

A_R, B_R, M_R = "ar", "br", "mr"     # Anna to the rail, Ben to the rail, the manager to the rail

NONE = ["", "", "", "", "", ""]
ALL_A = ["A", "A", "A", "A", "A", "A"]
AB = ["A", "A", "A", "B", "B", "B"]
ABN = ["A", "A", "N", "B", "B", "N"]


def rail(owners, **kw):
    o = {"hooks": 6, "lines": 2, "owners": owners, "pick": -1, "bad": [], "off": [], "ribbon": []}
    o.update(kw)
    return o


STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric back office. A long coat rail with six numbered hooks stands in the middle. A notebook "
           "hangs on each hook, with a round tag for the clerk who owns it. Anna stands at the front on the left, Ben "
           "on the right, and Nina in the middle. The manager stands at the back on the left. An alarm clock and a "
           "stopwatch stand at the back on the right.",
    "legend": [["a clerk joins, or takes a hook", "req"], ["a hook handed back", "back"], ["a line booked again", "poison"],
               ["a heartbeat", "ping"]],
    "view": {"wide": [-350, -206, 700, 420], "phone": [-170, -226, 340, 470]},
    "slots": {
        "top": {"wide": [0, -188], "phone": [0, -208]},
        "left": {"wide": [-196, 150], "phone": [0, 196]},
        "right": {"wide": [196, 150], "phone": [0, 226]},
    },
    "things": {
        "rail": {"kind": "NoteRail", "at": [0, 0], "phone": [0, 0], "name": "Coat rail: ledger-rebalance", "tag": "over",
                 "opts": rail(NONE)},
        "anna": {"kind": "Person", "at": [0, -9], "phone": [0, -8], "name": "Anna, c1",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e"}},
        "ben": {"kind": "Person", "at": [9, 0], "phone": [8, 0], "name": "Ben, c2",
                "opts": {"role": "person", "shirt": "orange", "face": "left", "hold": "none", "skin": "deep",
                         "hair": "#1f1a17"}},
        "nina": {"kind": "Person", "at": [8, -8], "phone": [7, -7], "name": "Nina, c3",
                 "opts": {"role": "person", "shirt": "green", "face": "left", "hold": "none", "skin": "medium",
                          "hair": "#a0703c"}},
        "boss": {"kind": "Waiter", "at": [-9, 0], "phone": [-8, 0], "name": "The manager", "tag": "over",
                 "opts": {"manager": True, "face": "right", "skin": "light", "hair": "#2b211c"}},
        "alarm": {"kind": "AlarmClock", "at": [-2, 11], "phone": [-2, 9], "name": "Session: 45 s"},
        "watch": {"kind": "Stopwatch", "at": [1, 8], "phone": [-10, 6], "name": "Poll limit", "tag": "over",
                  "opts": {"value": 0.3}},
    },
    "links": {
        A_R: ["anna", "rail", {"heads": "both"}],
        B_R: ["ben", "rail", {"heads": "both"}],
        M_R: ["boss", "rail", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a group gives each partition one owner
            "part": 0,
            "title": "Each hook has exactly one clerk",
            "chips": ["One `group.id` for each copy", "c1 had 6; then 3 and 3; then 2, 2 and 2",
                      "A seventh member waits with nothing"],
            "show": ["rail", "anna", "ben", "nina", "boss"],
            "links": {M_R: "hide"},
            "beats": [
                {"say": "At the morning rush, your ledger falls behind. You start more copies with the same `group.id`.",
                 "voice": "At the morning rush, your ledger falls behind. You start more copies with the same group id.",
                 "mark": ["rail"], "set": {"rail": rail(ALL_A, lines=3)},
                 "notes": [["top", "a hook: a partition; a clerk: a member", "sand"]]},
                {"say": "The manager gives each hook to exactly one clerk, so the lines of each notebook stay in order.",
                 "mark": ["boss"], "set": {"rail": rail(ALL_A, lines=3)}},
                {"say": "Anna joins first and gets all 6 hooks. Then Ben joins, and Anna gives up hooks 3, 4 and 5.",
                 "voice": "Anna joins first and gets all six hooks. Then Ben joins, and Anna gives up hooks three, four and five.",
                 "mark": ["anna", "ben"], "set": {"rail": rail(AB, lines=3)},
                 "move": [[A_R, "back", 0, "back"], [B_R, "req", 600]],
                 "notes": [["left", "c2 got 3, 4 and 5 after 0.1 to 1.1 s", "plain"]]},
                {"say": "Then Nina joins. Anna gives up hook 2, and Ben gives up hook 5.",
                 "voice": "Then Nina joins. Anna gives up hook two, and Ben gives up hook five.",
                 "mark": ["nina"], "set": {"rail": rail(ABN, lines=3)},
                 "move": [[A_R, "back", 0, "back"], [B_R, "back", 300, "back"]]},
                {"say": "Five hooks moved, and the others kept their clerk. But what about the lines that Anna read on hook 3?",
                 "voice": "Five hooks moved, and the others kept their clerk. But what about the lines that Anna read on hook three?",
                 "mark": ["rail"], "set": {"rail": rail(ABN, lines=3, pick=3)},
                 "notes": [["top", "a seventh clerk gets no hook", "plain"]]},
            ],
        },
        {   # chapter 2, part 2: commit before a partition leaves
            "part": 1,
            "title": "Move the bookmark before you let go",
            "chips": ["Commit in `onPartitionsRevoked`", "No handover: 440 records processed for 240",
                      "A crash calls no listener"],
            "callout": ["insight", "Rule", "Commit in onPartitionsRevoked: the new owner starts at what you commit."],
            "show": ["rail", "anna", "ben", "nina", "boss"],
            "set": {"rail": rail(AB, lines=3, pick=3)},
            "links": {M_R: "hide"},
            "beats": [
                {"say": "On hook 3, Anna booked lines up to 340, but her bookmark still says 300.",
                 "voice": "On hook three, Anna booked lines up to three hundred forty, but her bookmark still says three hundred.",
                 "mark": ["rail"], "set": {"rail": rail(ALL_A, lines=3, pick=3)}},
                {"say": "Ben starts at the bookmark, so he books lines 300 to 339 again.",
                 "voice": "Ben starts at the bookmark, so he books lines three hundred to three hundred thirty-nine again.",
                 "mark": ["ben"], "move": [[B_R, "poison", 0], [B_R, "poison", 600]],
                 "notes": [["right", "300 to 339: booked two times", "danger"]]},
                {"say": "With no handover, the demo booked 440 lines for 240: 200 repeats.",
                 "voice": "With no handover, the demo booked four hundred forty lines for two hundred forty: two hundred repeats.",
                 "mark": ["rail"], "set": {"rail": rail(ABN, lines=3, bad=[2, 3, 4, 5])},
                 "notes": [["top", "200 repeats from two joins", "danger"]]},
                {"say": "So before Anna lets go, she moves the bookmark. In the code, she commits in `onPartitionsRevoked`.",
                 "voice": "So before Anna lets go, she moves the bookmark. In the code, she commits in on partitions revoked.",
                 "mark": ["anna"], "set": {"rail": rail(AB, lines=3, pick=3, ribbon=[3, 4, 5])},
                 "move": [[A_R, "back", 0, "back"]],
                 "notes": [["left", "the handover: commit, then let go", "mint"]]},
                {"say": "A crash calls no listener, so the key check stays. But how many hooks must move at a join?",
                 "mark": ["rail"], "set": {"rail": rail(AB, lines=3, ribbon=[3, 4, 5])}},
            ],
        },
        {   # chapter 3, part 3: eager, cooperative and the consumer protocol
            "part": 2,
            "title": "Move 5 hooks, not all 12",
            "chips": ["`group.protocol=consumer`", "Eager: 12 handed back; the others: 5",
                      "Cooperative: 3.0 s with no owner"],
            "show": ["rail", "anna", "ben", "nina", "boss"],
            "set": {"rail": rail(ALL_A, lines=3)},
            "beats": [
                {"say": "By default, the client is eager: at each join, each clerk gives back every hook.",
                 "mark": ["rail"], "set": {"rail": rail(NONE, lines=3, off=[0, 1, 2, 3, 4, 5])},
                 "move": [[A_R, "back", 0, "back"]], "links": {M_R: "hide"}},
                {"say": "When Ben joined, Anna gave back all 6. In all, 12 hooks went back for 5 moves.",
                 "voice": "When Ben joined, Anna gave back all six. In all, twelve hooks went back for five moves.",
                 "mark": ["anna"], "set": {"rail": rail(AB, lines=3)},
                 "move": [[A_R, "req", 0], [B_R, "req", 300]], "links": {M_R: "hide"},
                 "notes": [["left", "eager: 12 handed back in each run", "danger"]]},
                {"say": "Cooperative clerks move only 5. But hooks 3, 4 and 5 had no clerk for 3 seconds.",
                 "voice": "Cooperative clerks move only five. But hooks three, four and five had no clerk for three seconds.",
                 "mark": ["rail"], "set": {"rail": rail(["A", "A", "A", "", "", ""], lines=3, off=[3, 4, 5])},
                 "links": {M_R: "hide"},
                 "notes": [["left", "two rounds: 3.0 s with no owner", "danger"]]},
                {"say": "With `group.protocol=consumer`, the broker computes the plan. Five hooks move, with no clerk for 1.1 seconds at most.",
                 "voice": "With the consumer group protocol, the broker computes the plan. Five hooks move, with no clerk for one point one seconds at most.",
                 "mark": ["boss"], "set": {"rail": rail(ABN, lines=3)}, "move": [[M_R, "req", 0]],
                 "notes": [["left", "the consumer protocol: no rounds", "mint"]]},
                {"say": "In Kafka, the clerks join by themselves, and the manager only answers. And a clerk who stops?",
                 "mark": ["boss"], "set": {"rail": rail(ABN, lines=3)}},
            ],
        },
        {   # chapter 4, part 4: two clocks decide when a member is gone
            "part": 3,
            "title": "Two clocks decide that a clerk is gone",
            "chips": ["The session timeout, and `max.poll.interval.ms`", "Limit 4,000 ms; `pay-2` takes 8 s",
                      "`pay-0` to `pay-4` processed two times"],
            "show": ["rail", "anna", "ben", "nina", "boss", "alarm", "watch"],
            "set": {"rail": rail(ABN, lines=3)},
            "links": {M_R: "hide"},
            "beats": [
                {"say": "Anna sends a heartbeat. After 45 seconds of silence, the manager gives her hooks away.",
                 "voice": "Anna sends a heartbeat. After forty-five seconds of silence, the manager gives her hooks away.",
                 "mark": ["alarm"], "move": [[A_R, "ping", 0], [A_R, "ping", 900]],
                 "notes": [["right", "session timeout: 45,000 ms", "plain"]]},
                {"say": "A second clock watches her loop. In the demo, she must poll within 4,000 ms, and `pay-2` takes 8 seconds.",
                 "voice": "A second clock watches her loop. In the demo, she must poll within four thousand milliseconds, and payment two takes eight seconds.",
                 "mark": ["watch"], "set": {"watch": {"value": 0.9}},
                 "notes": [["right", "max.poll.interval.ms: 300,000 by default", "plain"]]},
                {"say": "At 7.4 seconds, Ben gets her hook and starts at offset 0.",
                 "voice": "At seven point four seconds, Ben gets her hook and starts at offset zero.",
                 "mark": ["ben"], "set": {"watch": {"value": 0.9}, "rail": rail(["B", "A", "N", "B", "B", "N"], lines=3, pick=0)},
                 "move": [[B_R, "req", 0]]},
                {"say": "At 10.3 seconds, Anna wakes, books `pay-0` to `pay-4`, and her commit fails. Those 5 payments count twice.",
                 "voice": "At ten point three seconds, Anna wakes, books payments zero to four, and her commit fails. Those five payments count twice.",
                 "mark": ["anna"], "set": {"watch": {"value": 0.9}, "rail": rail(["B", "A", "N", "B", "B", "N"], lines=3, bad=[0])},
                 "move": [[A_R, "poison", 0]],
                 "notes": [["left", "CommitFailedException: unknown member ID", "danger"]]},
                {"say": "Fix the loop, not the clock: put a timeout on the card issuer call. Then comes the deploy.",
                 "mark": ["anna"], "set": {"rail": rail(ABN, lines=3)},
                 "notes": [["left", "or a smaller max.poll.records", "mint"]]},
            ],
        },
        {   # chapter 5, part 5: static members ride out a restart; back to the first scene
            "part": 4,
            "title": "A fixed name keeps the hooks",
            "chips": ["A fixed `group.instance.id`", "Static: c2 printed nothing; c1 back at 7.3 s",
                      "Partition 0 has no reader from 3.6 to 7.3 s"],
            "show": ["rail", "anna", "ben", "nina", "boss", "alarm"],
            "set": {"rail": rail(ABN, lines=3)},
            "links": {M_R: "hide"},
            "beats": [
                {"say": "A deploy restarts each clerk. Anna leaves and joins again as a new clerk.",
                 "mark": ["anna"], "dim": ["anna"], "move": [[A_R, "back", 0, "back"]]},
                {"say": "In the demo, that gave three moves, and the two clerks swapped hooks.",
                 "mark": ["ben"], "move": [[B_R, "req", 0], [B_R, "back", 600, "back"], [A_R, "req", 1200]],
                 "notes": [["right", "dynamic: three moves", "danger"]]},
                {"say": "Anna gets a fixed name. In the code, that is `group.instance.id`, and her hooks wait for her.",
                 "voice": "Anna gets a fixed name. In the code, that is the group instance id, and her hooks wait for her.",
                 "mark": ["rail"], "dim": ["anna"], "set": {"rail": rail(ABN, lines=3, off=[0, 1])},
                 "notes": [["right", "a static member keeps its place", "mint"]]},
                {"say": "Ben does nothing, and Anna gets her hook back at 7.3 seconds. Until then, that hook has no reader.",
                 "voice": "Ben does nothing, and Anna gets her hook back at seven point three seconds. Until then, that hook has no reader.",
                 "mark": ["anna"], "set": {"rail": rail(ABN, lines=3)}, "move": [[A_R, "req", 0]],
                 "notes": [["right", "no reader from 3.6 s to 7.3 s", "plain"]]},
                {"say": "The next deploy moves no hook, and no line counts twice. Where does your consumer commit before a partition leaves?",
                 "mark": ["rail"], "set": {"rail": rail(ABN, lines=3, ribbon=[0, 1, 2, 3, 4, 5])},
                 "notes": [["top", "commit before the hook leaves", "mint"]]},
            ],
        },
    ],
}
