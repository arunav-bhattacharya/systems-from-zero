"""The stage of lesson batch-10: the lesson in four steps, at the top of the page (see brief/LESSON2.md, "The stage").

brief/gen/batch10.py reads STAGE and writes it as the key "stage" of the record.

The seven lines of the story:
1. The place: the finance office of your payments company at quarter end. Finance asks what each kind of shop took on
   weekdays and at weekends.
2. The people: Nina, the analyst who keeps the copy for finance (the warehouse).
3. The stake: on the payments database the big read competes with the card readers, each analyst writes the weekend
   logic again, and later a report of closed days changes by 97%.
4. The search: one receipt from near: payment 3 points to one line of the calendar and one line of the shop list.
5. The first fix: write the shop name and category on each receipt (one big table). It reads a little faster, but a
   fix of shop 7 touches 1,958 receipts in all 9 row groups. Overwriting the shop list (type 1) changes a closed
   report by 97%.
6. The turn: keep the star as the record; follow the notebook rule for the shop list (type 2: nobody rubs a line
   out); copy the two small lists to each machine, so their keys skip the boxes of receipts that cannot match
   (11 of 33 row groups read).
7. The return: next quarter, the closed report still says the same. In your code: join each payment to the version
   that was valid on its day.

The picture follows the owner's rule for analogies (brief/LESSON2.md, rule 7): the receipts and the shop list by the
till are the picture of the lesson, the notebook rule "nobody rubs a line out" is the course picture for a record that
only grows, the photocopied list is the picture of the lesson on joins for a broadcast, and the labelled moving boxes
are the picture of the lesson on Parquet for row groups with their min and max. Each number of the stage is a number of
the lesson text.

Layout: a place is [u, v]. Node (u, v) mirrors node (-v, -u). Nina (back; the copier takes her place in the last
step), the receipts (middle) and the row groups (front) are on the centre line. The calendar and the shop list are a
mirror pair, each with a link from the copier (u = -9, v = 9) and a link from the receipts (v = 0, u = 0).
"""

CC, CS, BC, BS = "cc", "cs", "bc", "bs"

CAL = {"title": "dates", "lines": ["line", "line", "line", "line"]}
SHOPS = {"title": "shops", "lines": ["line", "line", "line", "line"]}
BOXES = {"labels": ["1-2", "3-4", "5-6", "7-8"]}
ALL = ["nina", "cal", "shops", "box", "groups"]
LAST = ["copier", "cal", "shops", "box", "groups"]

STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],
    "alt": "An isometric office floor. Nina, the analyst, stands at the back; in the last step a photocopier takes her "
           "place. A calendar sheet and a shop list sheet stand on boards as a mirror pair. A shoebox of receipts is in "
           "the middle, and four labelled moving boxes of stored receipts are at the front.",
    "legend": [["a receipt to its list line", "req"], ["a photocopy of a list", "msg"], ["the keys that can match", "back"]],
    "view": {"wide": [-350, -236, 700, 466], "phone": [-170, -262, 340, 456]},
    "slots": {
        "top": {"wide": [0, -216], "phone": [0, -242]},
        "left": {"wide": [-215, 206], "phone": [0, 148]},
        "right": {"wide": [215, 206], "phone": [0, 176]},
    },
    "things": {
        "copier": {"kind": "CopyMachine", "at": [-9, 9], "phone": [-9, 9], "name": "Copier",
                   "opts": {"sheets": 0}},
        "cal": {"kind": "LineSheet", "at": [-9, 0], "phone": [-9, 2], "name": "Calendar", "tag": "over", "opts": CAL},
        "shops": {"kind": "LineSheet", "at": [0, 9], "phone": [-2, 9], "name": "Shop list", "tag": "over", "opts": SHOPS},
        "box": {"kind": "Shoebox", "at": [0, 0], "phone": [-2, 2], "name": "Receipts", "opts": {"fill": 3}},
        "groups": {"kind": "MovingBoxes", "at": [7, -7], "phone": [2, -2], "name": "Row groups", "opts": BOXES},
        "nina": {"kind": "Visitor", "at": [-9, 9], "phone": [-9, 9], "name": "Nina, analyst",
                 "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light",
                          "hair": "#6b4a2e", "bun": True}},
    },
    "links": {
        CC: ["copier", "cal", {"heads": "end"}],
        CS: ["copier", "shops", {"heads": "end"}],
        BC: ["box", "cal", {"heads": "end"}],
        BS: ["box", "shops", {"heads": "end"}],
    },
    "steps": [
        {   # chapter 1, part 0: a star, one fact table and small dimensions
            "part": 0,
            "title": "Each receipt points to one line per list",
            "chips": ["`fact_payment`, `dim_date`, `dim_merchant`", "One join from a payment to each answer",
                      "OLAP on the payments database slows the card readers"],
            "show": ALL,
            "links": {CC: "hide", CS: "hide"},
            "beats": [
                {"say": "At quarter end, finance asks what each kind of shop took on weekdays and at weekends.",
                 "mark": ["nina"]},
                {"say": "On the payments database, that read slows the card readers, and each analyst writes weekend logic again.",
                 "mark": ["box"],
                 "notes": [["top", "OLAP on the OLTP database", "danger"]]},
                {"say": "Nina keeps a copy: receipts, a calendar and a shop list. Payment 3 points to 4 November and shop 482.",
                 "voice": "Nina keeps a copy: receipts, a calendar and a shop list. Payment three points to the fourth of November and shop four hundred eighty-two.",
                 "mark": ["cal", "shops"], "move": [[BC, "req", 0], [BS, "req", 300]],
                 "set": {"cal": {"lines": ["line", ["new", True], "line", "line"]}, "shops": {"lines": ["line", "line", ["new", True], "line"]}},
                 "notes": [["top", "20261104, a Wednesday", "plain"], ["top", "key 483: shop 482, grocery", "plain"]]},
                {"say": "In the code, the receipts are the fact table, and the two lists are dimensions: a star.",
                 "mark": ["box"],
                 "notes": [["top", "a star: one fact table, small dimensions", "sand"]]},
                {"say": "The star gives the same eight rows. So why not write the names on each receipt?",
                 "mark": ["nina"],
                 "notes": [["top", "8 rows, the same answer, 4 to 8 ms", "mint"]]},
            ],
        },
        {   # chapter 2, part 1: star, snowflake or one big table
            "part": 1,
            "title": "One shop fix rewrites 1,958 receipts",
            "chips": ["A star, or one big table with 18 columns", "1 row of 500, or 1,958 rows in 9 row groups",
                      "A big table copies each description"],
            "show": ALL,
            "links": {CC: "hide", CS: "hide"},
            "beats": [
                {"say": "One big table writes the shop name and category on each receipt, so nobody joins later.",
                 "mark": ["box"]},
                {"say": "It reads a little faster: 4 to 5 ms, against 5 to 9 ms on the star.",
                 "voice": "It reads a little faster: four to five milliseconds, against five to nine milliseconds on the star.",
                 "mark": ["groups"],
                 "notes": [["top", "on disk: star 10.8 MB, big table 14.6 MB", "plain"]]},
                {"say": "Then shop 7 needs a category fix: 1 line of 500 in the shop list.",
                 "voice": "Then shop seven needs a category fix: one line of five hundred in the shop list.",
                 "mark": ["shops"], "set": {"shops": {"lines": ["line", ["new", True], "line", "line"]}},
                 "notes": [["top", "dim_merchant: 1 row of 500", "mint"]]},
                {"say": "In the big table, the fix touches 1,958 receipts, in all 9 row groups.",
                 "voice": "In the big table, the fix touches one thousand nine hundred fifty-eight receipts, in all nine row groups.",
                 "mark": ["groups"], "set": {"groups": {"open": [0, 1, 2, 3]}},
                 "notes": [["top", "dim_merchant: 1 row of 500", "mint"], ["top", "big table: 1,958 rows, 9 of 9 groups", "danger"]]},
                {"say": "So keep the star as the record, and build the big table from it. And what if a shop moves tier?",
                 "mark": ["shops"]},
            ],
        },
        {   # chapter 3, part 2: type 1 or type 2
            "part": 2,
            "title": "Rub a line out, and old totals change",
            "chips": ["Type 1 overwrites, type 2 adds a version", "Type 1: +97% for closed days",
                      "A late payment joined to the current version"],
            "callout": ["warn", "Rule", "Keep each version. Join a payment to the version that was valid on its day."],
            "show": ALL,
            "links": {CC: "hide", CS: "hide"},
            "beats": [
                {"say": "On 4 November, 50 shops move to the high-risk tier. Must old payments count under the old tier?",
                 "voice": "On the fourth of November, fifty shops move to the high-risk tier. Must old payments count under the old tier?",
                 "mark": ["shops"]},
                {"say": "On 3 November, Nina closed the high-tier report.",
                 "voice": "On the third of November, Nina closed the high-tier report.",
                 "mark": ["nina"],
                 "notes": [["top", "3 November: 2,188,311,890 cents", "plain"]]},
                {"say": "Type 1 rubs the old line out and writes the new tier. Asked again, the closed report says 97% more.",
                 "voice": "Type one rubs the old line out and writes the new tier. Asked again, the closed report says ninety-seven percent more.",
                 "mark": ["shops"], "set": {"shops": {"lines": ["line", ["clash", True], "line", "line"]}},
                 "move": [[BS, "req", 0]],
                 "notes": [["top", "type 1: 4,309,588,510 cents, +97%", "danger"]]},
                {"say": "Type 2 keeps the notebook rule: nobody rubs a line out. Shop 1 gets a second line.",
                 "voice": "Type two keeps the notebook rule: nobody rubs a line out. Shop one gets a second line.",
                 "mark": ["shops"], "set": {"shops": {"lines": ["line", "line", "line", "line", ["new", True]]}},
                 "notes": [["top", "type 2: 2,188,311,890 cents, to the cent", "mint"],
                           ["right", "shop 1: key 2 LOW, key 501 HIGH", "plain"]]},
                {"say": "In the code, each receipt keeps the key valid on its day. So how does a warehouse join 4,000,000 receipts?",
                 "voice": "In the code, each receipt keeps the key valid on its day. So how does a warehouse join four million receipts?",
                 "mark": ["box"], "set": {"shops": {"lines": ["line", "line", "line", "line", "new"]}}},
            ],
        },
        {   # chapter 4, part 3: how a warehouse joins a star; back to the first scene
            "part": 3,
            "title": "Copied lists skip 22 of 33 row groups",
            "chips": ["A broadcast join with a filter on the scan", "11 of 33 row groups read, 47,775 rows",
                      "Facts out of date order skip nothing"],
            "show": LAST,
            "set": {"shops": {"lines": ["line", "line", "line", "line", "new"]}},
            "beats": [
                {"say": "In the code, the engine copies the two small lists to each machine: a broadcast join.",
                 "mark": ["copier"], "set": {"copier": {"sheets": 2}},
                 "move": [[CC, "msg", 0], [CS, "msg", 300]]},
                {"say": "From the copies, it knows each key that can match: two weekend days and 50 shops.",
                 "voice": "From the copies, it knows each key that can match: two weekend days and fifty shops.",
                 "mark": ["cal", "shops"], "move": [[BC, "back", 0, "back"], [BS, "back", 300, "back"]],
                 "notes": [["top", "date_key IN (20261101, 20261107)", "plain"], ["top", "a list of 50 shop keys", "plain"]]},
                {"say": "It hands those keys to the scan, and the box labels skip each box with no weekend.",
                 "mark": ["groups"], "set": {"groups": {"open": [0, 3], "skip": [1, 2]}},},
                {"say": "The scan read 11 of 33 row groups and passed 47,775 rows to the join.",
                 "voice": "The scan read eleven of thirty-three row groups and passed forty-seven thousand seven hundred seventy-five rows to the join.",
                 "mark": ["groups"], "set": {"groups": {"open": [0, 3], "skip": [1, 2]}},
                 "notes": [["top", "off: 33 of 33 read, 1,599,756 rows", "danger"]]},
                {"say": "Next quarter, the closed report still says the same. In your code, join each payment to the version valid on its day.",
                 "mark": ["box"],
                 "notes": [["top", "valid_from <= day AND day < valid_to", "mint"]]},
            ],
        },
    ],
}
