"""The seven figures of the page repl-04. The numbers are from brief/runs/repl-04 (film.log, promote.log, speed.log and size.log)."""
from fig2 import bars, compare, figure, flow, sequence


def same(wide):
    return sequence("Sequence with three parties. Mia sends a DELETE with no WHERE to the main database. It answers: DELETE 40000. The change goes into the log and to the copy. About 16 milliseconds later, the copy has 0 rows too.",
        [(("Mia", "Mia"), "sky"), (("Main database", "Main"), "lilac"), (("Copy", "Copy"), "mint")],
        [("call", 0, 1, ("DELETE, no WHERE", "DELETE")), ("note", 1, ("0 rows", "0 rows"), "stone"), ("reply", 1, 0, ("DELETE 40000", "40000")), ("call", 1, 2, ("the same change", "same")),
         ("note", 2, ("0 rows, 16 ms later", "0 rows"), "acc"), ("call", 0, 2, ("how many rows?", "how many rows?")), ("reply", 2, 0, ("0", "0"))], wide=wide)


SAME = figure("The mistake is on the copy before Mia can look", "One command and two databases, from the top to the bottom.", same(True), same(False), "Measured five times: the copy was empty 14 to 18 ms after the `COMMIT`.")


def build(wide):
    return sequence("Sequence with two parties. The new computer asks the main database for all files. The main database sends the files, and then the log since the start of this work. The new one starts with two marks: standby.signal and the address. From then on, the main database sends each new change.",
        [(("Main database", "Main database"), "lilac"), (("New computer", "New computer"), "mint")],
        [("call", 1, 0, ("pg_basebackup", "pg_basebackup")), ("reply", 0, 1, ("all files, 1.5 GB", "all files")), ("reply", 0, 1, ("the log since the start", "the log since the start")),
         ("note", 1, ("standby.signal", "standby.signal"), "acc", ("and the address of main", "and the address of main")), ("call", 0, 1, ("each new change, for ever", "each new change"))], wide=wide)


BUILD = figure("First all files, and then the log", "How an empty computer becomes a copy, from the top to the bottom.", build(True), build(False), "The files of 1.5 GB needed 3.2 s, with both computers in Docker on one Mac.")

P = [(("1 memory", "1 memory of the main database"), ("off", "off"), "lilac"), (("2 disk", "2 disk of the main database"), ("local", "local, and on with no copy named"), "acc"), (("3 memory", "3 memory of the copy"), ("remote_write", "remote_write"), "mint"),
     (("4 disk", "4 disk of the copy"), ("on", "on, with the copy named"), "mint"), (("5 visible", "5 a question on the copy sees it"), ("remote_apply", "remote_apply"), "mint")]
LP = "The way of one payment through five places: memory of the main database, its disk, memory of the copy, its disk, and visible on the copy. Below each place stands the setting that says saved there: off, local, remote_write, on and remote_apply."
PLACES = figure("The word saved can come at five places", "The way of one payment. Places 1 and 2 are in the main database, 3 to 5 in the copy.", flow(LP, P), flow(LP, P, wide=False), "Below each place: its value of `synchronous_commit`. The marked place is the normal one. With no copy named, `on` also means the disk of the main database.")


def payments(new):
    rows = [("9001", "shop 12, 30"), ("9034", "shop 41, 20")] if new else [("9001", "shop 12, 30"), ("9002", "shop 300, 75"), ("9034", "shop 88, 60")]
    def draw(s, x, y):
        for a, b in rows:
            ry = y + 6 + {"9001": 0, "9002": 1, "9034": 2}[a] * 46
            hue = ("acc" if not new else "peach") if a == "9034" else "peach" if a == "9002" else "stone"
            s.card(x + 10, ry, 90, 36, a, hue); s.card(x + 112, ry, 196, 36, b, "peach" if a != "9001" else "stone")
    return draw


L3 = "The payments of two databases after the night. The old main database has 9001 of shop 12, 9002 of shop 300 and 9034 of shop 88. The new main database has 9001 of shop 12 and 9034 of shop 41. 9002 is missing on the new one, and 9034 stands for two different payments."
V3 = [("Old main database", payments(False)), ("New main database", payments(True))]
TWO = figure("Number 9034 is two payments, and 9002 is only on the old one", "The table of the payments at 03:45, in both databases.", compare(L3, 148, *V3), compare(L3, 148, *V3, wide=False), "From part 3 of `promote.log`. The clock of the test was set to the night of the story.")


def store(wide):
    return sequence("Sequence with two parties. At 02:00, the main database sends all files to the store. At 10:15, shop 12 changes its account, and this piece of the log goes to the store. At 14:31:08, the DELETE comes, and its piece goes to the store too.",
        [(("Main database", "Main database"), "lilac"), (("Store", "Store"), "sky")],
        [("call", 0, 1, ("02:00: all files, the backup", "02:00: all files")), ("note", 0, ("10:15: shop 12 changes", "10:15: shop 12"), "stone"), ("call", 0, 1, ("a piece of the log", "a piece of the log")),
         ("note", 0, ("14:31:08: DELETE 40000", "14:31:08: DELETE"), "acc"), ("call", 0, 1, ("the next piece", "the next piece"))], wide=wide)


STORE = figure("The store has the backup, and each change after it", "The day of the mistake, from the top to the bottom.", store(True), store(False), "A piece has 16 MB. With `archive_timeout = 60`, a piece with changes in it goes after one minute at the latest.")


def stop(wide):
    return sequence("Sequence with three parties. The store gives the files of 02:00 and then the log to the restored database. This one stops before the DELETE and has 40,000 accounts. It sends the rows to the main database, and there 39,998 rows go in.",
        [(("Store", "Store"), "sky"), (("Restored database", "Restored"), "mint"), (("Main database", "Main"), "lilac")],
        [("call", 0, 1, ("files of 02:00", "files")), ("call", 0, 1, ("the log", "log")), ("note", 1, ("stops at 14:31:07", "14:31:07"), "acc", ("40,000 accounts", "40,000")),
         ("call", 1, 2, ("the accounts, in a file", "a file")), ("note", 2, ("39,998 rows go in", "+ 39,998"), "stone", ("2 are there already", "2 are there"))], wide=wide)


STOP = figure("The restored database stops before the mistake", "The repair, from the top to the bottom.", stop(True), stop(False), "From parts 9 and 10 of `film.log`. The payments on the main database go on all the time.")

R = [("files of the backup", 1.2, "1.2 s", "stone"), ("the stored log", 1.9, "1.9 s", "peach"), ("the rows back", 0.3, "0.3 s", "stone")]
LR = "Bar chart of a repair in the test: files of the backup 1.2 seconds, the stored log 1.9 seconds, the rows back 0.3 seconds."
TIME = figure("The log needs more time than the files, with four times fewer bytes", "Seconds for each step, with 1.5 GB of files and 356 MB of log.", bars(R, 1.9, LR, 1), bars(R, 1.9, LR, 1, wide=False),
              "One run on the test Mac, `size.log`, with a very quick disk and no network. The log has 1,500,000 payments, one `COMMIT` each.")
