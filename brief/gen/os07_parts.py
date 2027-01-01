"""The seven parts of lesson os-07: one part for each chapter of the film (videos/films/os-07), with Zoe, the poster job and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """An exit status of 137 means that a signal 9 ended the program. Read the status before you read the log, because the log can look innocent.

| What you see | Who ended the program |
|---|---|
| Status 1, and an error with a line of code | Java itself |
| Status 143 (128 + 15) | Somebody asked with `TERM` |
| Status 137 (128 + 9) | Somebody used `KILL`: often the kernel, when the memory was full |

Docker gives you one more fact. `docker inspect` has the field `State.OOMKilled`. It is `true` when the kernel ended a program of the container because of its memory limit. OOM is short for out of memory.

With 137 and `false`, look for another sender. A stop with a time limit that ran out also ends with 137.

The job of this lesson is `Poster.java`. Each photo needs 200 KB in the heap, and 128 KB for its place on the poster, outside the heap. The test has 10 photos, and the night has 2,400.

Next action: run the test and the night, and read both answers of `docker inspect`."""

P1 = """A request for memory gives a program addresses, and no memory. The kernel gives a real page of 4 KB at the first touch.

So each program has two numbers. VIRT is the promised memory, and RES or RSS is the touched memory.

`fork` makes the same kind of promise. It copies the page table, the list that says which page is where. It does not copy the pages. Both programs then see the same pages, and the kernel marks each one as read-only.

At the first write to a shared page, the processor stops the program. The kernel copies this one page, and the program goes on. This is copy-on-write.

`cow.c` shows it with 512 MB, which is 131,072 pages:

| Moment | Shared | Private to the copy | PSS of the copy |
|---|---|---|---|
| After `fork` | 512 MB | 0 MB | 256 MB |
| After a write into each fourth page | 384 MB | 128 MB | 320 MB |

PSS is the proportional set size. It counts a page that two programs share as half a page for each. So you can add PSS. The RSS says 513 MB for both programs all the time, and its sum is too large.

Copy-on-write is not free. In our run, each copied page took about 2 µs. When a large program forks and then gets many writes, its memory grows. Redis does this for a snapshot.

Next action: run the box, and find the line with 128 MB."""

P2 = """`mmap` shows a file as memory. The call comes back at once, and the pages of the file come at the first touch.

The kernel keeps file data in free memory, in the page cache. A normal `read` copies the bytes from there into your program. With `mmap`, your program sees the pages of the page cache themselves, with no second copy.

`MapFile.java` maps a file of 256 MB. Linux counts two kinds of touched memory for it. `RssAnon` is memory with no file behind it, such as the heap. `RssFile` is memory from files.

| Moment | RssAnon | RssFile |
|---|---|---|
| Before `map` | 77 MB | 33 MB |
| After `map` | 77 MB | 33 MB |
| After a read in each page | 77 MB | 289 MB |

A write has two forms:

- Shared: the write changes the file, and each program that maps it sees the change.
- Private: the first write copies the page, as after `fork`. The file does not change.

Pages of a file and pages of the heap also differ when memory is short. The kernel can drop a page of a file that nobody changed, and read it again later. A page of the heap has no file. Without swap, a place on the disk for such pages, the kernel cannot take it back.

Next action: run the box, and say which letter is in the file at the end."""

P3 = """Overcommit means that the kernel promises more memory than the computer has. Linux does this by default, because most programs touch only a part of what they ask for.

On our computer with 16,087 MB, two programs asked for 12 GB each. Both got a yes. The file `/proc/meminfo` has the sum of all promises in the line `Committed_AS`: it went from 1,372 MB to 25,948 MB.

Then one program asked for 100 GB in one piece, and the answer was `Cannot allocate memory`. The setting `vm.overcommit_memory` decides this:

| Value | Rule of the kernel |
|---|---|
| 0, the default | Say no only to a request that is clearly too large |
| 1 | Always say yes |
| 2 | Keep all promises under a fixed limit |

On the test Mac, the value in the Docker machine was 1, and 100 GB got a yes too. So your box can show another answer.

Value 2 looks safe, but then a `fork` of a large program can fail when much memory is still free.

The price of a promise is the place of the failure. A program can check a no. But a broken promise shows up later, in a simple write into memory, and there your code cannot check anything.

Next action: run the box, and compare `Committed_AS` with `MemTotal`."""

P4 = """When a container reaches its memory limit, the kernel first takes back pages. If this is not enough, the OOM killer sends signal 9 to one program of the container.

The limit counts touched pages, and not promises. In a container of 256 MB, `promise.c` got a yes for 4 GB. It touched 192 MB, and was gone before 256.

The killer chooses by size:

1. Each program gets a score from its touched memory, as a share of the memory that it may use.
2. The kernel adds `oom_score_adj`, a setting from -1000 to 1000. With -1000, a program is never chosen.
3. The program with the highest score gets the signal.

So the program that asked last is often not the one that leaves. In our run, a sleeping program with 160 MB had to go, because a small one grew to 128 MB. The small one ended with status 0.

The kernel counts each end. On a computer with cgroup v2, the count is in `/sys/fs/cgroup/memory.events`, in the line `oom_kill`. With the older cgroup v1, it is in `memory.oom_control`. A cgroup is the record of the kernel for one group of programs, here one container.

Next action: run the box, and guess who leaves before you read the last two lines."""

P5 = """A Java program in a container has two limits, and the one that is full first decides how the program ends.

| Limit | Who sets it | What it counts | The end |
|---|---|---|---|
| Heap, `-Xmx` | You, for Java | Objects of the program | `OutOfMemoryError`, a line of code, here status 1 |
| Container, `--memory` | You, for Docker | All touched memory of all programs in it | No error, status 137 |

`Hog.java` collects arrays of 1 MB until something stops it. We ran it in a container of 256 MB:

- With no `-Xmx`, Java took about half of the container for its heap: 121 MB. The heap was full first.
- With `-Xmx1g`, the limit of the heap was 989 MB. The container was full first, after the line `holding 160 MB`.

Java needs memory outside the heap too: classes, compiled code, a stack for each thread, and direct buffers. Libraries for pictures, compression and networks often use such buffers.

So a larger `-Xmx` is the wrong answer to 137. It gives the heap more of a container that is already too small.

Next action: run the box, and write down who stopped each run."""

P6 = """Measure the full process at its largest moment, and give the container this number and some room.

The night with 2,400 photos, in a large container:

| Part | Memory | Who shows it |
|---|---|---|
| Heap in use: 469 MB of photos, and old data | 544 MB | The graph of the heap |
| Poster, outside the heap | 300 MB | Only the full process |
| Java itself, and free room of the heap | 251 MB | Only the full process |
| Sum | 1,095 MB | `VmRSS` in `/proc/self/status` |

The container had 1,024 MB. The test with 10 photos needed 98 MB, so it did not show the problem.

The log stops early for another reason. The job collects its lines and writes blocks of 8 KB. The last block was not full when the signal came. In our run, the log ended in the line after photo 1,693, and the job was at about photo 2,000. So do not take the last line as the place of the fault.

Two cures work:

- **More room:** `--memory 1536m`. All 2,400 photos were ready, with status 0.
- **Less need:** make the poster in parts, so that fewer photos are in memory at the same time.

A program that takes more and more memory, and never gives it back, has a memory leak. More room only moves its end to a later hour.

Next action: run the night with both containers. Then look at one container of your own."""

ANALOGY = ("An airline sells 110 tickets for a plane with 100 seats, because on most days ten people do not come (overcommit). A ticket is a promise of memory, and a person at the gate is a touched page. "
           "One day, all come. The staff send away the people with the most luggage (the OOM killer chooses the largest program).\n\n"
           "The picture stops here. A real airline asks who wants to stay, and pays for it. The kernel asks nobody, and the program gets no time to say a word.")


def sections(figs, tries, refs):
    return [
        {"h": "A line with no end", "q": "What does the number 137 tell Zoe?", "next": "What is a promise of memory?",
         "steps": [1, 5], "body": P0, "no_figure": "Three ends with their numbers are a table. The film shows the airline.", "refs": refs["inspect"], "try": tries["night"], "box": "analogy"},
        {"h": "A copy that copies nothing", "q": "What is a promise of memory?", "next": "Can a file be such a promise too?",
         "steps": [6, 9], "still": "8.96", "body": P1, "figure": figs["cow"], "refs": refs["smaps"], "try": tries["cow"]},
        {"h": "A file as memory", "q": "Can a file be such a promise too?", "next": "How much does the kernel promise?",
         "steps": [10, 10], "still": "10.96", "body": P2, "figure": figs["maps"], "refs": refs["mmap"], "try": tries["map"]},
        {"h": "More promises than memory", "q": "How much does the kernel promise?", "next": "What happens when the limit is full?",
         "steps": [11, 11], "still": "11.96", "body": P3, "figure": figs["promise"], "refs": refs["over"], "try": tries["promise"]},
        {"h": "Who must leave?", "q": "What happens when the limit is full?", "next": "What does Java do with its own limit?",
         "steps": [12, 14], "still": "14.96", "body": P4, "figure": figs["kill"], "refs": refs["oom"], "try": tries["leave"]},
        {"h": "Two limits of a Java program", "q": "What does Java do with its own limit?", "next": "How much memory does the night need?",
         "steps": [15, 15], "still": "15.96", "body": P5, "no_figure": "Two limits with their ends are a table. The film shows both containers.", "refs": refs["java"], "try": tries["hog"], "box": "mistake"},
        {"h": "Calculate the night", "q": "How much memory does the night need?", "next": "Find out why a container ended with 137",
         "steps": [16, 23], "still": "17.96", "body": P6, "figure": figs["sum"], "refs": refs["docker"], "try": tries["cure"], "box": "world"},
    ]
