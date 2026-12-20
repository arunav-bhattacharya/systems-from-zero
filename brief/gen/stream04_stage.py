"""The stage of lesson stream-04: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/stream04.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the head office of your coffee chain. The branches post their paper receipts, and Omar counts the
   payments per second for the chart on the wall.
2. The people: Omar, the head-office clerk who counts (the stream program). The branches and their van bring the
   receipts (the producers and the network).
3. The stake: Omar steps out for one minute (a redeploy) and then reads the backlog at 2,000 a second. The chart shows
   a spike that never was, the alarm rings, and a rule at 1,000 a second blocks the chain.
4. The search: one receipt, from near: the time printed on it (event time) and the time it reaches Omar (processing
   time).
5. The first fix: sort by printed time into trays, and close a tray when Omar's own clock passes its end plus 10 s. It
   fails: after a redeploy his clock says the minute is over before he reads the backlog, so the count goes out as zero.
6. The turn: close a tray when the latest printed time passes its end plus a grace (the watermark). A receipt that comes
   later still goes in the bin and is counted, or the tray waits longer, or Omar sends running totals and the chart
   keeps the last one. The limit: a chart that adds running totals counts 57 receipts as 232.
7. The return: at the next redeploy, the chart shows 100 a second all the way through. In your code: which clock does
   each chart use, and what grace has each window?

The picture is the analogy of the lesson (the key "analogy" of content/lessons/stream-04.json): the branches post their
paper receipts to head office, each bundle travels alone, the printed time is the event time and the day it lands is
the processing time, and head office adds up a period when the latest printed time passes its end plus a few days.
brief/retrofit/stream-04.md still names postcards (the picture of the old lesson); the final lesson text uses the
receipts, and the postcard is the picture of UDP in net-06, so the stage follows the lesson text. The trays with a
label are the trays of GROUP BY (sql-04): a window is a group by time. The bin is the bin of a dropped job (no error),
and the smoke alarm is the alert of found-06. Each number of the stage is a number of the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Omar's desk is in the middle. The post van (back left)
brings the receipts along v = 0, and the watermark card (back right) is its mirror. The two window trays are a mirror
pair in front of Omar (links along u = 0 and v = 0), and both feed the chart at the front on the centre line. The bin of
late receipts (left) and the alarm (right) are the outer mirror pair, with no link.
"""

VO, OA, OB, AC, BC = "vo", "oa", "ob", "ac", "bc"

ALL = ["van", "omar", "card", "trayA", "trayB", "chart", "bin", "alarm"]


def rate(v):
    """The rate chart: a dial, the needle at payments a second by the clock of Omar (2,000 is the top)."""
    return {"value": v / 2000}


FLAT = rate(100)
GAP = rate(0)
SPIKE = rate(2000)
WM = lambda *rows: {"title": "watermark", "rows": list(rows)}

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric head office of a coffee chain. Omar sits at a desk in the middle. A post van with receipts "
           "stands at the back on the left, and a watermark card on the right. Two trays with labels stand in front of "
           "Omar, and a chart dial at the front. A waste bin stands on the left and a smoke alarm on the right.",
    "legend": [["a receipt that arrives", "req"], ["a receipt counted in a tray", "write"],
               ["the backlog at once", "heavy"], ["a count that goes to the chart", "msg"]],
    "view": {"wide": [-350, -230, 700, 470], "phone": [-170, -210, 340, 490]},
    "slots": {
        "top": {"wide": [0, -212], "phone": [0, -192]},
        "left": {"wide": [-236, 200], "phone": [0, 230]},
        "right": {"wide": [236, 200], "phone": [0, 258]},
    },
    "things": {
        "omar": {"kind": "ServiceDesk", "at": [0, 0], "phone": [0, 0], "name": "Omar",
                 "opts": {"sign": "count", "skin": "medium", "hair": "#2b211c", "shirt": "blue"}},
        "van": {"kind": "Van", "at": [-9, 0], "phone": [-8, 0], "name": "Post van", "opts": {"load": True}},
        "card": {"kind": "NoteCard", "at": [0, 9], "phone": [0, 8], "name": "Watermark", "tag": "over",
                 "opts": WM("max -", "grace -")},
        "trayA": {"kind": "LabelTray", "at": [0, -8], "phone": [0, -8], "name": "Window A",
                  "opts": {"total": "", "receipts": 1}},
        "trayB": {"kind": "LabelTray", "at": [8, 0], "phone": [8, 0], "name": "Window B",
                  "opts": {"total": "", "receipts": 1}},
        "chart": {"kind": "Gauge", "at": [8, -8], "phone": [8, -8], "name": "Chart", "opts": FLAT},
        "bin": {"kind": "Bin", "at": [-8, -8], "phone": [4, -12], "name": "Late bin"},
        "alarm": {"kind": "SmokeAlarm", "at": [8, 8], "phone": [12, -4], "name": "Alarm",
                  "opts": {}},
    },
    "links": {
        VO: ["van", "omar", {"heads": "end"}],
        OA: ["omar", "trayA", {"heads": "end"}],
        OB: ["omar", "trayB", {"heads": "end"}],
        AC: ["trayA", "chart", {"heads": "end"}],
        BC: ["trayB", "chart", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 1: a restart invents a spike
            "part": 0,
            "title": "A restart draws a spike that never was",
            "chips": ["A count by the clock of the consumer", "100 a second, then 0, then 2,000",
                      "An alarm rings, and a rule blocks the chain"],
            "show": ["van", "omar", "chart", "alarm", "bin"],
            "set": {"chart": FLAT},
            "beats": [
                {"say": "At head office, Omar counts payments per second for a chart. The branches take 100 a second.",
                 "voice": "At head office, Omar counts payments per second for a chart. The branches take one hundred a second.",
                 "mark": ["omar"], "move": [[VO, "req", 0], [VO, "req", 600]],
                 "notes": [["top", "100 payments a second", "plain"]]},
                {"say": "Omar steps out at 60 s for a redeploy and comes back at 120 s. The receipts wait.",
                 "voice": "Omar steps out at sixty seconds for a redeploy and comes back at one hundred twenty. The receipts wait.",
                 "mark": ["van"], "dim": ["omar"], "set": {"chart": GAP}},
                {"say": "Then he reads 6,000 receipts at 2,000 a second. By his clock, the chart jumps to 2,000.",
                 "voice": "Then he reads six thousand receipts at two thousand a second. By his clock, the chart jumps to two thousand.",
                 "mark": ["chart"], "set": {"chart": SPIKE}, "move": [[VO, "heavy", 0]],
                 "notes": [["right", "by processing time: 2,000 a second", "danger"]]},
                {"say": "The alarm rings, and a rule at 1,000 a second blocks the chain.",
                 "voice": "The alarm rings, and a rule at one thousand a second blocks the chain.",
                 "mark": ["alarm"], "set": {"chart": SPIKE, "alarm": {"ringing": True}},
                 "notes": [["right", "a spike that never was", "danger"]]},
                {"say": "By the printed time, each second shows 100. In the code, which clock does your count use?",
                 "voice": "By the printed time, each second shows one hundred. In the code, which clock does your count use?",
                 "mark": ["omar"], "set": {"chart": FLAT},
                 "notes": [["top", "printed time = event time", "sand"]]},
            ],
        },
        {   # chapter 2, part 2: windows cut a stream into counts
            "part": 1,
            "title": "Two taps 110 s apart land in two trays",
            "chips": ["Tumbling, hopping, sliding, session", "`09:14:20` and `09:16:10` in two windows",
                      "A tumbling window misses a pair at its edge"],
            "show": ["van", "omar", "trayA", "trayB", "chart", "card"],
            "beats": [
                {"say": "So Omar sorts the receipts into trays, or windows, by printed time.",
                 "mark": ["trayA", "trayB"], "move": [[VO, "req", 0], [OA, "write", 600]],
                 "notes": [["top", "a window: a stretch of event time", "sand"]]},
                {"say": "His trays are 5 minutes long. One card taps at 09:14:20, and again at 09:16:10.",
                 "voice": "His trays are five minutes long. One card taps near the end of one tray, then near the start of the next.",
                 "mark": ["trayA"], "set": {"trayA": {"total": "1"}, "trayB": {"total": "1"}},
                 "move": [[OA, "write", 0], [OB, "write", 800]],
                 "notes": [["left", "A: 09:10 to 09:15", "plain"], ["right", "B: 09:15 to 09:20", "plain"]]},
                {"say": "The taps are 110 s apart, but in two trays. So the rule of two taps sees no pair.",
                 "voice": "The taps are one hundred ten seconds apart, but in two trays. So the rule of two taps sees no pair.",
                 "mark": ["trayB"], "set": {"trayA": {"total": "1", "bad": True}, "trayB": {"total": "1", "bad": True}},
                 "notes": [["top", "tumbling windows split the pair", "danger"]]},
                {"say": "Hopping trays overlap and catch the pair, at 5 counts a receipt. Sliding windows catch it too.",
                 "voice": "Hopping trays overlap and catch the pair, at five counts a receipt. Sliding windows catch it too.",
                 "mark": ["trayA", "trayB"], "set": {"trayA": {"total": "2"}, "trayB": {"total": "2"}},
                 "notes": [["top", "hopping: 5 windows for each event", "mint"]]},
                {"say": "In the code, the window kind picks which events share a count. When is a tray done?",
                 "mark": ["card"]},
            ],
        },
        {   # chapter 3, part 3: a watermark says when to emit
            "part": 2,
            "title": "A tray closes when printed times pass",
            "chips": ["Stream time plus a grace of 10 s", "Window 0 to 60 s: final at 70 s with 61",
                      "Grace 0 drops all three stragglers"],
            "callout": ["insight", "Rule", "Close a window by event time, and never by the clock of the program."],
            "show": ALL,
            "set": {"trayA": {"total": ""}, "trayB": {"total": ""}, "bin": {"ticket": ""}},
            "beats": [
                {"say": "First idea: close a tray by Omar's clock, 10 s after its end. A redeploy closes it too early.",
                 "voice": "First idea: close a tray by the clock of Omar, ten seconds after its end. A redeploy closes it too early.",
                 "mark": ["trayA"], "set": {"trayA": {"total": "0", "bad": True}},
                 "notes": [["left", "the count goes out as zero", "danger"]]},
                {"say": "So Omar watches the latest printed time. Past the end plus grace, the tray closes: the watermark.",
                 "mark": ["card"], "set": {"card": WM("max 65 s", "grace 10 s")},
                 "notes": [["top", "watermark: event time, not the clock", "sand"]]},
                {"say": "With 10 s of grace, a straggler of 59 s arrives at 65 s and counts. Window 0 to 60 s closes at 70 s with 61.",
                 "voice": "With ten seconds of grace, a straggler of fifty-nine seconds arrives at sixty-five and counts. The first minute closes at seventy with sixty-one.",
                 "mark": ["trayA"], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}},
                 "move": [[VO, "req", 0], [OA, "write", 600], [AC, "msg", 1400]],
                 "notes": [["left", "window 0 to 60 s: final, 61", "mint"]]},
                {"say": "A later straggler goes in the bin. With grace 0, all three go.",
                 "voice": "A later straggler goes in the bin. With zero grace, all three go.",
                 "mark": ["bin"], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}, "bin": {"ticket": "1"}},
                 "notes": [["left", "dropped: 3, 2 or 1 for grace 0, 10, 60", "danger"]]},
                {"say": "In the code, Kafka Streams calls this stream time plus grace. What happens to the bin?",
                 "mark": ["omar"], "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": "61"}, "bin": {"ticket": "1"}}},
            ],
        },
        {   # chapter 4, part 4: drop, wait or correct; back to the first scene
            "part": 3,
            "title": "Drop, wait, or send early and correct",
            "chips": ["`dropped-records-total`, grace, a trigger", "Six results; a sink that adds them: 232",
                      "A sink that does not know the mode"],
            "show": ALL,
            "set": {"card": WM("max 70 s", "grace 10 s"), "trayA": {"total": ""}, "bin": {"ticket": "1"}},
            "beats": [
                {"say": "A late receipt has three answers. Omar can drop it and count it, or wait with more grace.",
                 "mark": ["bin"],
                 "notes": [["left", "alarm on dropped-records-total", "plain"]]},
                {"say": "Or he sends early totals and corrects them later. One window of 5 minutes gives six results.",
                 "voice": "Or he sends early totals and corrects them later. One window of five minutes gives six results.",
                 "mark": ["trayB"], "set": {"trayB": {"total": "14"}},
                 "move": [[BC, "msg", 0], [BC, "msg", 700], [BC, "msg", 1400]],
                 "notes": [["right", "a trigger: early, on time, late", "plain"]]},
                {"say": "As running totals: 14, 25, 34, 46, 56, 57. The chart keeps the last.",
                 "voice": "As running totals: fourteen, twenty-five, thirty-four, forty-six, fifty-six, fifty-seven. The chart keeps the last.",
                 "mark": ["trayB"], "set": {"trayB": {"total": "57"}},
                 "notes": [["right", "accumulating: keep the last, 57", "mint"]]},
                {"say": "In the code, a sink that adds them shows 232 for 57 receipts. It must know the mode.",
                 "voice": "In the code, a sink that adds them shows two hundred thirty-two for fifty-seven receipts. It must know the mode.",
                 "mark": ["chart"], "set": {"trayB": {"total": "57"}},
                 "notes": [["right", "added running totals: 232", "danger"]]},
                {"say": "At the next redeploy, the chart stays at 100 a second. Which clock does each of your charts use?",
                 "voice": "At the next redeploy, the chart stays at one hundred a second. Which clock does each of your charts use?",
                 "mark": ["chart"], "set": {"trayB": {"total": "57"}, "chart": FLAT},
                 "notes": [["top", "which clock does your chart use?", "mint"]]},
            ],
        },
    ],
}
