"""The seven figures of the page enc-03. The numbers are from brief/runs/enc-03 (demos.log and film.log) and from the order of the SEC."""
from fig2 import bars, compare, figure, flow, sequence


def lost(wide):
    return sequence("Sequence with three parties. The profile page saves the phone in the row of Edith. The next day, the settings page reads the full document, and knows two of its three fields. It writes two fields back. The phone is gone.",
        [(("Profile page", "Profile"), "mint"), (("Settings page", "Settings"), "sky"), (("Row of Edith", "Row 42"), "lilac")],
        [("call", 0, 2, ("save the phone", "save phone")), ("note", 2, ("lang, text, phone", "3 fields"), "stone"), ("call", 1, 2, ("read all", "read all")), ("reply", 2, 1, ("three fields", "3 fields")),
         ("note", 1, ("it knows lang and text", "knows 2"), "stone"), ("call", 1, 2, ("write all it knows", "write 2")), ("note", 2, ("lang, text", "2 fields"), "acc")], wide=wide)


LOST = figure("The settings page reads three fields and writes two", "One number and two programs, from the top to the bottom.", lost(True), lost(False), "The order of the steps from Monday to Tuesday. `SaveDemo` shows the same row before and after.")

R1 = [("1 change", 50.4, "50.4%", "peach"), ("2 changes", 74.7, "74.7%", "peach"), ("5 changes", 96.6, "96.6%", "peach")]
L1 = "Bar chart of the phone numbers that are gone when three of six copies are old: 50.4 percent after one change, 74.7 percent after two, 96.6 percent after five."
GONE = figure("In the middle of an update, five changes delete nearly all numbers", "Share of 10,000 phone numbers that are gone. Three of six copies are old.", bars(R1, 100, L1, 2), bars(R1, 100, L1, 2, wide=False),
              "`CopiesDemo` on the test Mac. Calculated: 50%, 75% and 96.9%. With the repaired old program: 0%.")


def doc(one):
    def draw(s, x, y):
        s.text(x + 80, y + 12, "before", "cap"); s.text(x + 240, y + 12, "after", "cap")
        rows = [("lang: en", "lang: en"), ("text: normal", "text: large"), ("phone: ...142", "phone: ...142" if one else "no phone")]
        for i, (a, b) in enumerate(rows):
            ry = y + 22 + i * 44
            s.card(x + 8, ry, 138, 34, a, "lilac")
            if one and i == 1 or not one and i < 2: s.line(x + 150, ry + 17, x + 172, ry + 17, "ln", True)
            s.card(x + 174, ry, 138, 34, b, ("mint" if i == 1 else "lilac") if one else ("acc" if i == 2 else "peach"))
    return draw


L2 = "The document of Edith before and after one change of the letters, in two ways. With the full record written back, the language and the letters are written again, and the phone is missing. With one field, only the letters are written, and the language and the phone stay."
V2 = [("The full record", doc(False)), ("One field", doc(True))]
FIELD = figure("With one field, the program does not touch the phone", "The document of Edith before and after. An arrow means: the program wrote this field.", compare(L2, 154, *V2), compare(L2, 154, *V2, wide=False),
               "From the two runs of `SaveDemo`, with `old` and with `field`.")

W3 = [(("1 Add", "1 Add the column"), ("new: empty", "the new place is empty"), "lilac"), (("2 Both", "2 Write both places"), ("read the old", "read the old one"), "mint"),
      (("3 Fill", "3 Fill, and count"), ("then count", "the old rows, in parts"), "mint"), (("4 Read new", "4 Read the new place"), ("by a switch", "behind a switch"), "acc"), (("5 Remove", "5 Take the old one away"), ("old: gone", "first stop the writes"), "peach")]
L3 = "The five steps of expand and contract: add the column, write both places, fill the old rows and count, read the new place behind a switch, and take the old place away."
FIVE = figure("Up to and with step four, the way back is quick", "The five steps, in their order. Each step fits the program before it and after it.", flow(L3, W3), flow(L3, W3, wide=False),
              "Steps 2 and 4 and the start of step 5 are releases. Before the next step, all copies must run the new program.")


def line(wide):
    return sequence("Sequence with four parties. At second 0, the report reads the table and stays open. At second 1, ALTER asks for the table and waits. At second 2, a reader asks and waits behind ALTER. At second 8, the report ends. ALTER is ready after 7 seconds, and the reader after 6.",
        [(("Report", "Report"), "stone"), (("ALTER", "ALTER"), "peach"), (("A reader", "Reader"), "sky"), (("Table", "Table"), "lilac")],
        [("call", 0, 3, ("second 0: reads, stays open", "0 s: reads")), ("call", 1, 3, ("second 1: waits", "1 s: waits")), ("call*", 2, 3, ("2: waits too", "waits")),
         ("call", 0, 3, ("second 8: ends", "8 s: ends")), ("reply", 3, 1, ("ready, 7.0 s", "7.0 s")), ("reply", 3, 2, ("the row, 6.0 s", "6.0 s"))], wide=wide)


LINE = figure("The reader fits with the report, but it stands behind ALTER", "Three connections and one table, from the top to the bottom.", line(True), line(False), "PostgreSQL 18.7 on the test Mac, three runs: ALTER 7.0 s, reader 6.0 s.")

R5 = [("one command", 414, "414 ms", "peach"), ("100 parts", 25, "25 ms", "mint"), ("no filling", 11, "11 ms", "stone")]
L5 = "Bar chart of the slowest save of a customer: 414 milliseconds beside one command, 25 milliseconds beside 100 parts, 11 milliseconds with no filling."
FILL = figure("In parts, a save waits 25 ms, and not 414", "The slowest of the saves that ran beside the filling of 500,000 customers.", bars(R5, 414, L5, 1), bars(R5, 414, L5, 1, wide=False),
              "The middle one of three runs on the test Mac. About 100 saves came in each second. With no filling: one run.")


def server(old):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "an order with the switch", "peach", sub="the same for each server")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "the eighth server" if old else "seven servers", "sky", sub="old code: Power Peg" if old else "the new program")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if old: s.card(x + 20, y + 164, 280, 46, "orders without an end", "acc", sub="no program stops them")
        else: s.card(x + 20, y + 164, 280, 46, "the order is handled", "mint", sub="as planned")
    return draw


L6 = "One order goes to two kinds of servers. Seven servers have the new program and handle it. The eighth server still has the old code, Power Peg, and sends orders without an end."
V6 = [("Seven servers with the new program", server(False)), ("One server with the old code", server(True))]
KNIGHT = figure("One switch had two meanings, and one server knew only the old one", "The same order on two programs at Knight Capital, 2012.", compare(L6, 214, *V6), compare(L6, 214, *V6, wide=False),
                "From the order of the SEC, release 34-70694, paragraphs 13 to 17. Not measured.")
