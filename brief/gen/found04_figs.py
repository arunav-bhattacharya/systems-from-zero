"""The five figures of the page found-04. The numbers are from brief/runs/found-04/demos.log."""
import math
from fig2 import bars, figure, flow, sequence

SPREAD = [("the average", 50.8, "50.8", "stone"), ("the middle", 21, "21", "stone"), ("p99", 457, "457", "stone"), ("the largest", 67725, "67,725", "acc")]
ROWS = [(n, math.log10(v), t, h) for n, v, t, h in SPREAD]
L0 = "Bars: followers in the small network, each step is ten times more. Average 50.8, middle 21, p99 457, largest account 67,725."
GSPREAD = figure("The average is 51, and the largest account has 67,725", "Followers of 100,000 people. Each step to the right is ten times more.",
                 bars(ROWS, 5, L0, 3), bars(ROWS, 5, L0, 3, wide=False), "From `TimelineCostDemo`.")


def read(wide):
    return sequence("Sequence with a phone, the program of Postly and the posts. The phone opens the home list. The program looks into the row of Ana and gets her posts, then into the row of Ben. It puts them in order and sends one list.",
        [("Your phone", "sky"), ("Postly", "mint"), (("the posts", "posts"), "lilac")],
        [("call", 0, 1, ("open the home list", "open")), ("call*", 1, 2, ("new posts of Ana?", "Ana?")), ("reply", 2, 1, ("12:01", "12:01")), ("call", 1, 2, ("new posts of Ben?", "Ben?")), ("reply", 2, 1, ("12:03", "12:03")),
         ("note", 1, ("the newest first", "sort"), "stone"), ("reply", 1, 0, ("Ben, then Ana", "Ben, Ana"))], wide=wide)


GREAD = figure("Two people to follow, two lookups for one read", "From the top to the bottom. With 200 people to follow, 200 lookups stand in the middle.", read(True), read(False), "The example of the film.")

LW = "The way of one post: Ben writes, the post goes into the record one time, its number goes into the home list of each follower, and a read is one lookup."
ST = [("1 write", "Ben shares it", "sky"), ("the record", "one post", "lilac"), ("200 copies", "to followers", "acc"), ("1 lookup", "for a read", "mint")]
GWRITE = figure("The work is done one time, before somebody reads", "One post with 200 followers, and then one read.", flow(LW, ST), flow(LW, ST, wide=False), "20 posts x 200 followers = 4,000 copies in a second.")

LB = "Bars: how long David waits after the post of the singer. One queue: 299 seconds. Ten times the servers: 29 seconds. Small posts first: less than 1 second. Hybrid: less than 1 second."
RB = [("one queue", 299, "299 s", "acc"), ("ten times the servers", 29, "29 s", "stone"), ("small posts first", 0, "under 1 s", "stone"), ("hybrid", 0, "under 1 s", "mint")]
GWAIT = figure("David waits for the work of the singer", "Seconds until his five friends see the photo.", bars(RB, 299, LB, 0), bars(RB, 299, LB, 0, wide=False), "From `CopyQueueDemo` with `one`, `more`, `small` and `mix`. Only the last one makes no copies for the singer.")

LH = "Bars: the slowest post and the work in the small network with a threshold. Copy at each post: 13.5 seconds. Hybrid with 50,000: 9.5 seconds. Hybrid with 25,000: 4.7 seconds. The promise is 5 seconds."
RH = [("copy all posts", 13.5, "13.5 s", "stone"), ("hybrid, 50,000", 9.5, "9.5 s", "stone"), ("hybrid, 25,000", 4.7, "4.7 s", "mint")]
GHYBRID = figure("Only the right threshold keeps the promise of 5 seconds", "The slowest post of the small network. Its servers make 5,000 copies in a second.", bars(RH, 13.5, LH, 2), bars(RH, 13.5, LH, 2, wide=False), "From `TimelineCostDemo` with two thresholds. 5,000 x 5 = 25,000.")
