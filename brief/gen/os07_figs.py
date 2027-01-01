"""The five figures of the page os-07. The numbers are from brief/runs/os-07/film.log."""
from fig2 import sequence, bars, compare, figure


def tables(after):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 130, 40, "program", "sky")
        s.card(x + 180, y + 4, 130, 40, "its copy", "sky")
        s.line(x + 75, y + 48, x + 75, y + 104, "ln", True)
        s.card(x + 10, y + 108, 130, 40, "page 3", "butter")
        if after:
            s.card(x + 180, y + 108, 130, 40, "new page 3", "acc")
            s.line(x + 245, y + 48, x + 245, y + 104, "ln", True)
            s.text(x + 160, y + 172, "one page copied", "cap mute")
        else:
            s.line(x + 225, y + 48, x + 120, y + 104, "ln", True)
            s.text(x + 160, y + 172, "one page for both, read-only", "cap mute")
    return draw


L0 = ("Two versions of page 3. After fork, the program and its copy both point to the same page, which is read-only. "
      "After the copy writes, the copy has a new page 3 of its own, and the program still has the old one.")
V0 = [("After fork", tables(False)), ("After the copy writes", tables(True))]
COW = figure("Both programs see one page, until one of them writes", "One page of a program and its copy.",
             compare(L0, 184, *V0), compare(L0, 184, *V0, wide=False), "In the run of `cow.c 512 4`, 32,768 of 131,072 pages were copied: 128 MB.")


def maps(private):
    def draw(s, x, y):
        s.card(x + 90, y + 4, 140, 40, "write 'P'" if private else "write 'S'", "sky")
        s.line(x + 160, y + 48, x + 160, y + 84, "ln", True)
        s.card(x + 60, y + 88, 200, 40, "a private copy" if private else "page of the file", "acc" if private else "butter")
        if not private: s.line(x + 160, y + 132, x + 160, y + 146, "ln", True)
        s.card(x + 60, y + 150, 200, 40, "file: no 'P'" if private else "file: 'S'", "lilac")
        s.text(x + 160, y + 216, "the file does not change" if private else "all who map it see 'S'", "cap mute")
    return draw


L1 = ("Two versions of one write to a mapped file. Shared: the write S goes into the page of the file, and the file gets S. "
      "Private: the write P goes into a private copy, and the file does not change.")
V1 = [("Shared", maps(False)), ("Private", maps(True))]
MAPS = figure("A shared write changes the file, and a private write changes a copy", "Where one write to a mapped file goes.",
              compare(L1, 228, *V1), compare(L1, 228, *V1, wide=False), "From the run of `MapFile`: the file had `S`, and the private side saw `S` and its own `P`.")

R2 = [("Promised to all", 25948, "25,948 MB", "peach"), ("Memory of the computer", 16087, "16,087 MB", "mint")]
L2 = "Bar chart: 25,948 MB are promised to all programs, and the computer has 16,087 MB."
PROMISE = figure("The kernel promised 25,948 MB on a computer with 16,087 MB", "After two programs asked for 12 GB each, and touched nothing.",
                 bars(R2, 25948, L2, 0), bars(R2, 25948, L2, 0, wide=False), "`Committed_AS` and `MemTotal` from `/proc/meminfo`, on Linux in the cloud.")

P3 = [(("promise.c", "promise.c"), "sky"), ("Kernel", "stone"), (("Limit, 256 MB", "256 MB"), "lilac")]
R3 = [("call", 0, 1, ("4 GB, please", "4 GB?")), ("reply", 1, 0, ("yes: addresses", "yes")), ("call", 0, 1, ("write into a page", "write")), ("call", 1, 2, ("count this page", "count")),
      ("reply", 2, 1, ("the limit is full", "full")), ("note", 1, ("too few pages to take back", "no free page"), "stone"), ("call*", 1, 0, ("signal 9", "9"))]
L3 = ("Sequence with three parties. promise.c asks for 4 GB, and the kernel says yes. It writes into a page, and the kernel counts the page for the limit of 256 MB. "
      "The limit is full, the kernel finds too few pages to take back, and it sends signal 9 to the program.")
KILL = figure("The yes comes at the request, and the end comes at a write", "`promise.c 4 1024` in a container with 256 MB, from the top to the bottom.",
              sequence(L3, P3, R3), sequence(L3, P3, R3, wide=False), "From the run: the last line was `touched 192 MB`, and the status was 137.")

R4 = [("Night: full need", 1095, "1,095 MB", "peach"), ("Limit of the container", 1024, "1,024 MB", "stone"), ("Night: only the heap", 544, "544 MB", "sky"), ("Test: full need", 98, "98 MB", "mint")]
L4 = "Bar chart: the night needs 1,095 MB, the container has 1,024 MB, the heap of the night has 544 MB in use, and the test needs 98 MB."
SUM = figure("The heap fits into the container, and the full process does not", "Memory of the poster job with 2,400 photos, and of the test with 10.",
             bars(R4, 1095, L4, 0), bars(R4, 1095, L4, 0, wide=False), "From the runs with `watch`, in a container of 1,536 MB for the night.")
