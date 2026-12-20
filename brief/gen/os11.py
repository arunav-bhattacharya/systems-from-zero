"""Lesson os-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os11.py

The running example: the payments program keeps one connection open to each of 2,000 card readers, and most of them
are quiet. Each number and each output in the text comes from a run in the lab box (Linux 6.12 in the Docker VM on the
test Mac, an Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/os-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

BOX = "docker compose -f env/labbox.yml run --rm box"
MAN = "https://man7.org/linux/man-pages/"


def box(src, file=None, title="in the lab box"):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


ECHO = "labs/os/src/demo/java/sfz/os/l11/demo/EchoServers.java"

# ------------------------------------------------------------------ part 1
S0 = """A blocking `read()` on an empty socket puts the thread to sleep, and the kernel wakes it when bytes arrive. The sleep costs no CPU. The thread costs memory, and it can wait on one socket only.

A socket gets a file descriptor, as an open file does. The kernel keeps a receive queue for each socket, and its network code adds the bytes that arrive, also when nobody reads. `read()` copies from that queue. If the queue is empty, the kernel puts the thread on the wait queue of the socket and runs other work. When bytes arrive, it wakes the threads on that wait queue.

`wait.c` shows it. A child process plays the bank and writes `APPROVED` after one second. In the lab box, the `read()` of the parent returned after 1.00 s and used 0.00 s of CPU. Half a second in, `ps` showed the parent in state `S`, asleep in the kernel function `unix_stream_read_generic`. `strace -T` timed the `read` at 1.002 s.

The queue has a size. The lab box read `net.ipv4.tcp_rmem` as `4096 131072 6291456`: the minimum, the default and the maximum size of a TCP receive queue, in bytes. When a slow reader lets the queue fill, TCP tells the sender to stop.

Now count the threads. A server with one thread for each connection needs 2,000 threads for 2,000 card readers. `EchoServers` in mode `threads` is that server. With 2,000 quiet clients, it had 2,028 threads, and `ps` showed 2,000 of them asleep in `wait_woken`. Its RSS was 232 to 240 MB in three runs.

Each of those threads is a task of the kernel, with its own stack. Each counts against the limit of tasks of a container, and each wake-up is a context switch.

In a restaurant, this is one waiter for each table, who stands at the table until the guests order. It is easy to run, and the cost grows with the tables, busy or not.

Next action: run the box, and write the state that you expect `ps` to show half a second in."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the parent calls read on the socket, the queue is empty, and the parent sleeps in "
        "state S with no CPU. After one second, the child writes APPROVED, the kernel queues the bytes and wakes the "
        "reader, and read returns 8 bytes after 1.00 s.",
        [(("Parent: read()", "Parent"), "sky"), (("Socket queue", "Queue"), "lilac"), (("Child: bank", "Bank"), "peach")],
        [("call", 0, 1, "read()"), ("note", 0, "asleep, state S", "acc", ("0.00 s of CPU", "0.00 s CPU")),
         ("call", 2, 1, ("APPROVED after 1 s", "after 1 s")), ("note", 1, "bytes queued", "lilac", ("wakes the reader", "wakes reader")),
         ("reply", 1, 0, ("8 bytes after 1.00 s", "8 bytes"))], wide=wide)


FIG0 = figure(
    "A blocking read sleeps with no CPU until the kernel queues the bytes",
    "The order of `wait.c block`, from the top to the bottom.",
    fig0(True), fig0(False),
    "`wait.c block`, `ps` and `strace -T` in the lab box on the test Mac.")

TRY0 = box("""
gcc -O2 -o /tmp/wait os/c/l11/wait.c
/tmp/wait block & sleep 0.5; ps -o pid,stat,wchan:22,comm -C wait; wait
strace -T -e trace=read /tmp/wait block 2>&1 | grep -E '^read|^block'
""")

# ------------------------------------------------------------------ part 2 (the video "epoll" sits here)
S1 = """Make each socket non-blocking, register it with epoll one time, and sleep in `epoll_wait`. The kernel puts a socket on the ready list when bytes arrive, so one thread waits on all 2,000 card readers.

A socket with `O_NONBLOCK` never puts the thread to sleep. `read()` returns data, or fails at once with `EAGAIN`. That alone is worse. `wait.c spin` reads in a loop until the reply comes. In three runs in the lab box, its reads failed 5.32 to 5.39 million times in one second. It used 1.00 s of CPU for 8 bytes.

So the thread needs a call that sleeps until any socket of a set has data:

1. `select()` takes a bitmap of fds, and `poll()` takes a list. Each call passes the full set, and the kernel checks each socket. With 2,000 connections and 3 active, each wake-up checks 2,000.
2. epoll splits sign-up from the wait. `epoll_create1` makes an instance in the kernel. `epoll_ctl(ADD)` puts a socket on its interest list one time. Bytes that arrive put the socket on the ready list. `epoll_wait` sleeps until the ready list has an entry, and returns only the ready sockets.

The epoll(7) man page gives the two lists. On arm64, the call that `strace` shows is `epoll_pwait`.

`wait.c epoll` waits this way. In the lab box, `epoll_pwait` slept for 1.01 s and returned 1. The `read` that came after it took 40 µs, and no read failed. The CPU time was 0.00 s.

A thread that lives in this cycle of wait, handle and wait again is an event loop. In the restaurant, epoll is a bell on each table. The waiter registers each bell one time, sits down, and walks only to the tables that rang.

Here the picture breaks. A bell costs nothing, but each socket on an interest list costs the kernel a little memory. Threads are cheap until there are thousands of them.

Next action: run the box, and write the `EAGAIN` count and the CPU time that you expect for each mode."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: the event loop registers the socket with epoll_ctl ADD and sleeps in epoll_wait. "
        "Bytes arrive on the socket, and the kernel puts it on the ready list. epoll_wait returns 1 ready socket, and the "
        "loop reads 8 bytes.",
        [(("Event loop", "Loop"), "sky"), ("epoll", "butter"), ("Socket", "lilac")],
        [("call", 0, 1, ("epoll_ctl ADD, one time", "epoll_ctl ADD")), ("call", 0, 1, ("epoll_wait: sleep", "epoll_wait")),
         ("call", 2, 1, ("bytes arrive", "bytes")), ("note", 1, "ready list", "acc", ("socket 3 is on it", "socket 3")),
         ("reply", 1, 0, ("1 ready socket", "1 ready")), ("call", 0, 2, ("read: 8 bytes", "read"))], wide=wide)


FIG1 = figure(
    "epoll_wait sleeps until the kernel puts a socket on the ready list",
    "The order of `wait.c epoll`, from the top to the bottom.",
    fig1(True), fig1(False),
    "`strace -T` of `wait.c epoll` in the lab box on the test Mac: `epoll_pwait` slept 1.01 s and returned 1.")

TRY1 = box("""
gcc -O2 -o /tmp/wait os/c/l11/wait.c
/tmp/wait spin
/tmp/wait epoll
strace -T -e trace=epoll_create1,epoll_ctl,epoll_pwait,read /tmp/wait epoll 2>&1 | grep -E '^(epoll|read)'
""")

# ------------------------------------------------------------------ part 3
S2 = """In edge-triggered epoll, read each socket until `EAGAIN` before you wait again. A loop that stops early leaves bytes in the queue, and no event comes for them.

epoll can report a socket in two ways. The epoll(7) man page gives both:

1. Level-triggered is the default. `epoll_wait` reports a socket for as long as it has unread data.
2. Edge-triggered (`EPOLLET`) reports a socket when its state changes, so one time for each arrival of new data.

Take a card reader that sends a request of 10 KB in one go and then waits for the answer. The loop reads 4 KB and waits again.

- Level-triggered: the 6 KB that are left keep the socket on the list. The next `epoll_wait` returns it again, and the loop reads the rest.
- Edge-triggered: no new data arrives, because the client waits for the answer. The next `epoll_wait` sleeps, the 6 KB stay in the queue, and the client waits for ever.

The man page gives the safe way to use `EPOLLET`: make each fd non-blocking, and call `epoll_wait` only after `read` or `write` returned `EAGAIN`. Edge-triggered mode wakes the loop less often, and the price is code that never stops a read early.

The lab model shows the two cases. The test `an edge-triggered loop that reads once per wake-up strands data` fails with a loop that reads once, and the test `an edge-triggered loop that reads until EAGAIN gets everything in one turn` passes with a loop that drains. With the reference answer, the 12 tests of the lab passed on the test Mac.

In the restaurant, an edge-triggered bell rings one time. The waiter takes half the order, sits down, and the bell does not ring again.

Which mode does your code use? Java's `Selector` and the JDK's virtual threads choose for you. Code that calls epoll by hand, or a library flag such as an "edge" option of a server, needs the drain rule.

Next action: read the figure, and say where the 6 KB are after the second `epoll_wait`."""


def mode_panel(edge):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 34, "10 KB arrive, 1 event", "lilac", "cap")
        s.card(x + 40, y + 62, 240, 34, "read 4 KB, wait again", "sky", "cap")
        s.card(x + 40, y + 120, 240, 44, "no event, 6 KB stuck" if edge else "reported again",
               "acc" if edge else "mint", sub="the client waits for ever" if edge else "read the last 6 KB")
        s.line(x + 160, y + 40, x + 160, y + 58, "ln", True)
        s.line(x + 160, y + 98, x + 160, y + 116, "ln", True)
    return draw


L2 = ("Two versions of one loop that reads 4 KB of a 10 KB request and waits again. Level-triggered: the socket is "
      "reported again, and the loop reads the last 6 KB. Edge-triggered: no event comes, and 6 KB stay in the queue.")
V2 = [("Level-triggered", mode_panel(False)), ("Edge-triggered", mode_panel(True))]
FIG2 = figure(
    "Edge-triggered epoll leaves the rest in the queue when a loop stops early",
    "The same 10 KB request and the same 4 KB read, in the two modes of epoll.",
    compare(L2, 170, *V2), compare(L2, 170, *V2, wide=False),
    "From epoll(7). The lab tests of `ReadinessTest` model the two loops.")

# ------------------------------------------------------------------ part 4
S3 = """On Linux, Java's `Selector` is epoll, and a virtual thread that reads a socket also ends in epoll. Write non-blocking code for a `Selector` loop, or plain blocking code on virtual threads.

`EchoServers` sends back each line that it receives. `IdleClients` keeps 2,000 connections open and sends a line on 20 of them each 100 ms. Three runs in the lab box:

| Server | OS threads | RSS | Calls for each echo |
|---|---|---|---|
| A platform thread for each connection | 2,028 | 232 to 240 MB | `read`, `write` |
| One thread with a `Selector` | 19 | 51 to 53 MB | `epoll_pwait`, `read`, `write` |
| A virtual thread for each connection | 33 | 73 to 75 MB | `read` that fails, `epoll_ctl`, `epoll_pwait`, `read`, `write` |

The `Selector` server is Java NIO. `Selector.open()` makes the epoll instance, `register(selector, OP_READ)` is `epoll_ctl(ADD)`, and `select()` is `epoll_pwait`. `strace -c` counted about 1,050 calls of each of `epoll_pwait`, `read` and `write` in 6 seconds.

The price is in the code. Nothing in the loop can block: one handler that waits stops all 2,000 connections. So a call to the bank must go out, and its answer must come back as a callback.

The third server is the code of the first server, started on virtual threads. Its `read()` looks blocking, but the JDK makes the socket non-blocking. `strace -c` showed it: about half of the `read` calls failed (920 of 1,840 in one run), and nearly each failure came with an `epoll_ctl` (1,824). The JDK registers the socket, parks the virtual thread and frees its carrier, as the lesson on threads showed. The kernel saw 33 threads, and 11 or 12 of them were carriers of the `ForkJoinPool`.

So virtual threads give you blocking code and an event loop under it. A parked virtual thread keeps its stack frames on the heap, so its RSS is between the other two servers.

Next action: run the box, and write the thread count that you expect for each mode."""

RSS = [("thread per connection", 239, "239 MB", "sky"), ("virtual threads", 74, "74 MB", "sky"),
       ("one Selector thread", 51, "51 MB", "mint")]
FIG3 = figure(
    "A thread for each connection costs about 3 to 5 times the memory of an event loop",
    "RSS of each echo server with 2,000 quiet clients, the middle run of three, in MB.",
    bars(RSS, 260, "Bar chart: the server with a platform thread for each connection used 239 MB, the virtual-thread server "
                   "74 MB, and the one-thread Selector server 51 MB.", 0),
    bars(RSS, 260, "Bar chart: thread per connection 239 MB, virtual threads 74 MB, one Selector thread 51 MB.", 0, wide=False),
    "`VmRSS` in `/proc/<pid>/status`, lab box on the test Mac. Ranges of three runs: 232 to 240, 73 to 75, 51 to 53 MB.")

TRY3 = box("""
javac -d /tmp/out os/src/demo/java/sfz/os/l11/demo/*.java
for mode in threads nio virtual; do
  java -cp /tmp/out sfz.os.l11.demo.EchoServers $mode 9000 40 & spid=$!
  sleep 1
  java -cp /tmp/out sfz.os.l11.demo.IdleClients 2000 9000 20 > /dev/null & cpid=$!
  sleep 8
  echo "$mode: $(grep -E '^(Threads|VmRSS)' /proc/$spid/status | tr -s ' \\t\\n' ' ')"
  timeout 6 strace -f -c -p $spid -o /tmp/sc.txt 2>/dev/null
  sort -k4 -n -r /tmp/sc.txt | grep -E ' (read|write|epoll_pwait|epoll_ctl|futex)$' | cut -c1-80
  kill $cpid $spid; wait 2>/dev/null
done
""", ECHO)

# ------------------------------------------------------------------ part 5
S4 = """For many disk reads at once, put the requests in an io_uring submission queue and collect the results from its completion queue. Then check that your containers allow it: in the everyday lab box, Docker refused it.

epoll tells you when a socket is ready. A regular file always counts as ready, so epoll does not watch one. In the lab box, Python's `epoll().register` of `/etc/hostname` failed with `PermissionError: [Errno 1] Operation not permitted`. A `read()` of a part of a file that is not in the page cache waits for the disk. So, with plain calls, 32 reads in flight need 32 threads.

io_uring asks a different question: is the work done? The io_uring(7) man page describes two ring buffers that the program and the kernel share:

1. The program adds requests to the submission queue: read this fd, at this offset, into this buffer.
2. The kernel adds a result for each request to the completion queue.
3. `io_uring_enter` tells the kernel to start the work, and it can also wait for a number of results.

epoll is a model of readiness, and io_uring is a model of completion. In the restaurant, The kitchen window with a stack of order slips, and later a tray of dishes, stands for io_uring.

`fio` read random 4 KB blocks from one thread and skipped the page cache. In the privileged lab box, three runs gave 29.4k to 34.6k reads a second with plain `pread`, one at a time. With io_uring and 32 reads in flight, they gave 186k to 205k. With requests in groups of 16, `strace -c` counted 690000 reads and 62601 `io_uring_enter` calls, about 11 reads for each call.

In the everyday box, `fio` failed: `func=io_queue_init, error=Operation not permitted`. `/proc/sys/kernel/io_uring_disabled` read 0, so the kernel allowed io_uring. The refusal came from the seccomp filter of Docker, which the privileged box turns off. The kernel docs give the switch: 0 allows each process, 1 only privileged processes and the group `io_uring_group`, and 2 allows none.

Java's NIO and virtual threads use epoll on Linux. Before you choose an io_uring transport in a library, run it in the container where it will live.

Next action: run the box in the everyday box, then in the privileged box, and compare the lines."""


def fig4(wide):
    return sequence(
        "Sequence with four parties: the program adds 16 read requests to the submission ring, then makes one "
        "io_uring_enter call. The kernel takes the requests and adds 16 results to the completion ring, and the program "
        "reads the results.",
        [("Program", "sky"), (("Submission ring", "Submit"), "peach"), ("Kernel", "mint"), (("Completion ring", "Done"), "lilac")],
        [("call", 0, 1, ("add 16 read requests", "16 requests")), ("call*", 0, 2, ("one io_uring_enter", "enter")),
         ("call", 2, 1, ("take the requests", "take")), ("call", 2, 3, ("add 16 results", "results")),
         ("reply", 3, 0, ("read the results", "read"))], wide=wide)


FIG4 = figure(
    "One io_uring_enter hands the kernel a group of reads",
    "The order of one group of 16 reads through io_uring, from the top to the bottom.",
    fig4(True), fig4(False),
    "From io_uring(7). With groups of 16, `strace -c` of `fio` counted 690000 reads and 62601 calls in the privileged lab box.")

TRY4 = box("""
cat /proc/sys/kernel/io_uring_disabled
python3 -c "import select; select.epoll().register(open('/etc/hostname'), select.EPOLLIN)" 2>&1 | tail -1
fio --name=ledger --filename=/tmp/fio.dat --size=256m --rw=randread --bs=4k --direct=1 --time_based --runtime=5 --ioengine=psync --iodepth=1 2>&1 | grep -E 'IOPS|error='
fio --name=ledger --filename=/tmp/fio.dat --size=256m --rw=randread --bs=4k --direct=1 --time_based --runtime=5 --ioengine=io_uring --iodepth=32 2>&1 | grep -E 'IOPS|error='
rm -f /tmp/fio.dat
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-11",
 "format": 2,
 "title": "I/O models: blocking, epoll and io_uring",
 "minutes": 55,
 "goal": "By the end, you can say how a thread waits for a socket in each I/O model, and what each model costs. You can read an epoll loop safely and choose between a Selector loop and virtual threads.",
 "before": [
  {"id": "os-03", "idea": "A virtual thread parks when it blocks, and frees its carrier, a platform thread, for other virtual threads."},
  {"id": "os-10", "idea": "A file descriptor is a small number that stands for an open file, and also for a socket."}
 ],
 "warmup": {
  "q": "A Java echo server has one platform thread for each connection, and 2,000 quiet clients are connected. How many threads does the kernel see?",
  "options": ["About 12, one for each CPU core", "About 2,000, nearly all asleep in a read",
              "About 2,000, each at full speed", "One, shared by all connections"],
  "answer": 1,
  "why": "In the lab box, the server had 2,028 threads, and `ps` showed 2,000 of them asleep in `wait_woken`. Asleep, they use no CPU, but each is a task with a stack, and the server used 232 to 240 MB. One thread for all connections is what a `Selector` loop gives."
 },
 "sections": [
  {"h": "Waiting for one connection: a blocking read goes to sleep", "body": S0, "figure": FIG0,
   "refs": [{"title": "socket(7), Linux manual page", "url": MAN + "man7/socket.7.html", "kind": "docs"}],
   "try": {"title": "Watch a read sleep", "minutes": 3,
    "steps": ["From the `labs` folder, start the lab box: `" + BOX + "`.",
              "Read `os/c/l11/wait.c`. A child writes `APPROVED` after one second. Mode `block` is a plain `read()`.",
              "Write the state that `ps` shows and the time of the `read`, then run the box."],
    "code": TRY0,
    "expect": "On the test Mac (the pids differ):\n\n```text\n  PID STAT WCHAN                  COMMAND\n   12 S    unix_stream_read_gener wait\n   14 S    hrtimer_nanosleep      wait\nblock got 8 bytes after 1.01 s; read() failed with EAGAIN 0 times; CPU used 0.00 s\nread(3, \"\\177ELF\\2\\1\\1\\3\\0\\0\\0\\0\\0\\0\\0\\0\\3\\0\\267\\0\\1\\0\\0\\0\\360\\206\\2\\0\\0\\0\\0\\0\"..., 832) = 832 <0.000050>\nread(3, \"APPROVED\", 64)                 = 8 <1.001977>\nblock got 8 bytes after 1.00 s; read() failed with EAGAIN 0 times; CPU used 0.00 s\n```\n\nThe two processes sleep (`S`): the parent in the socket read, the child in a timer. The read of the reply took 1.002 s, all asleep, and the CPU time is 0.00 s. The read of 832 bytes is the load of the C library."}},
  {"h": "Waiting for many connections: non-blocking reads and epoll", "body": S1, "figure": FIG1,
   "refs": [{"title": "epoll(7), Linux manual page", "url": MAN + "man7/epoll.7.html", "kind": "docs"}],
   "try": {"title": "Spin, then sleep in epoll", "minutes": 3,
    "steps": ["Read mode `spin` of `wait.c`: `O_NONBLOCK` and `read()` in a loop.",
              "Read mode `epoll`: `O_NONBLOCK`, `epoll_ctl`, then `epoll_wait` before the read.",
              "Write the `EAGAIN` count and the CPU time of each mode, then run the box."],
    "code": TRY1,
    "expect": "On the test Mac (the `EAGAIN` count depends on the CPU and the load):\n\n```text\nspin  got 8 bytes after 1.00 s; read() failed with EAGAIN 5341654 times; CPU used 1.00 s\nepoll_wait returned 1 ready socket(s)\nepoll got 8 bytes after 1.01 s; read() failed with EAGAIN 0 times; CPU used 0.00 s\nread(3, \"\\177ELF\\2\\1\\1\\3\\0\\0\\0\\0\\0\\0\\0\\0\\3\\0\\267\\0\\1\\0\\0\\0\\360\\206\\2\\0\\0\\0\\0\\0\"..., 832) = 832 <0.000032>\nepoll_create1(0)                        = 4 <0.000033>\nepoll_ctl(4, EPOLL_CTL_ADD, 3, {events=EPOLLIN, data={u32=3, u64=3}}) = 0 <0.000029>\nepoll_pwait(4, [{events=EPOLLIN, data={u32=3, u64=3}}], 8, -1, NULL, 8) = 1 <1.009836>\nread(3, \"APPROVED\", 64)                 = 8 <0.000040>\nepoll_wait returned 1 ready socket(s)\nepoll got 8 bytes after 1.01 s; read() failed with EAGAIN 0 times; CPU used 0.00 s\n```\n\nThe spin took a full CPU for a second and 5.3 million failed reads. The epoll version slept in `epoll_pwait` for 1.01 s, and its one `read` found the 8 bytes at once."}},
  {"h": "Level-triggered and edge-triggered epoll: read until EAGAIN", "body": S2, "figure": FIG2,
   "refs": [{"title": "epoll(7), Linux manual page: level-triggered and edge-triggered", "url": MAN + "man7/epoll.7.html", "kind": "docs"}]},
  {"h": "How Java waits: the Selector and virtual threads use epoll", "body": S3, "figure": FIG3,
   "refs": [{"title": "JEP 444: Virtual Threads", "url": "https://openjdk.org/jeps/444", "kind": "docs"},
            {"title": "Java SE 25 API: java.nio.channels.Selector", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/channels/Selector.html", "kind": "docs"}],
   "try": {"title": "One echo server, three ways, 2,000 clients", "minutes": 4,
    "steps": ["Read `EchoServers.java`: `blocking()` serves platform or virtual threads, and `nio()` is the `Selector` loop.",
              "Write the thread count that you expect for each mode.",
              "Run the box in the lab box. It takes about 50 seconds."],
    "code": TRY3,
    "expect": "One run on the test Mac (RSS and the counts change from run to run):\n\n```text\npid 35: threads echo server on port 9000\nthreads: VmRSS: 239348 kB Threads: 2028 \n 98.61   28.147364       31274       900           read\n  0.11    0.031386          34       900           write\n  0.95    0.271502        1859       146        43 futex\npid 2107: nio echo server on port 9000\nnio: VmRSS: 52928 kB Threads: 19 \n  5.59    0.034131          32      1040           write\n  3.33    0.020331          19      1040           epoll_pwait\n  2.64    0.016093          15      1040           read\n 81.08    0.495044        5964        83        37 futex\npid 2166: virtual echo server on port 9000\nvirtual: VmRSS: 72664 kB Threads: 33 \n 80.35    5.119569         530      9658       700 futex\n  8.92    0.568307         208      2728           epoll_pwait\n  1.60    0.102267          55      1840       920 read\n  1.47    0.093518          51      1824           epoll_ctl\n  1.09    0.069554          75       920           write\n```\n\nThe platform-thread server spends its traced time asleep inside `read`. The NIO server makes one `epoll_pwait`, one `read` and one `write` for each echo. In the virtual-thread server, half of the reads fail, and each failure comes with an `epoll_ctl`. Its `futex` calls are carriers that sleep and wake."}},
  {"h": "io_uring: hand the kernel the work, and check that it is allowed", "body": S4, "figure": FIG4,
   "refs": [{"title": "io_uring(7), Linux manual page", "url": MAN + "man7/io_uring.7.html", "kind": "docs"},
            {"title": "Linux kernel docs: io_uring_disabled", "url": "https://docs.kernel.org/admin-guide/sysctl/kernel.html", "kind": "docs"}],
   "try": {"title": "io_uring, refused and then allowed", "minutes": 4,
    "steps": ["Run the box in the everyday lab box.",
              "Type `exit`, and start the privileged box: `docker compose -f env/labbox.yml run --rm box-priv`.",
              "Write which lines you expect to change, then run the box again."],
    "code": TRY4,
    "expect": "In the everyday box on the test Mac:\n\n```text\n0\nPermissionError: [Errno 1] Operation not permitted\n  read: IOPS=29.2k, BW=114MiB/s (120MB/s)(571MiB/5001msec)\nfio: pid=71, err=1/file:engines/io_uring.c:1049, func=io_queue_init, error=Operation not permitted\n```\n\nIn the privileged box:\n\n```text\n0\nPermissionError: [Errno 1] Operation not permitted\n  read: IOPS=34.6k, BW=135MiB/s (142MB/s)(676MiB/5001msec)\n  read: IOPS=186k, BW=725MiB/s (760MB/s)(3625MiB/5001msec)\n```\n\nThe kernel allows io_uring in the two boxes (0). The refusal in the everyday box came from the seccomp filter of Docker. epoll refuses a regular file in the two boxes. With 32 reads in flight, io_uring did about 6 times the reads of one `pread` at a time. The rates change a lot with the load of the Mac."}}
 ],
 "analogy": "A restaurant. One waiter for each table, who stands there until the guests order, is a thread for each connection with a blocking read. One waiter who runs from table to table and asks \"Ready yet?\" is a non-blocking loop that spins. A bell on each table, and one waiter who walks only to the tables that rang, is epoll. The kitchen window with a stack of order slips, and later a tray of dishes, stands for io_uring. The picture breaks at the bell: a bell is free, and each socket on an interest list costs the kernel memory.",
 "in_your_world": "You meet these models in each Java server: a platform thread for each request, a `Selector` loop under a network library, or virtual threads. Run `ps -L -o stat,wchan:22 -p <pid> | sort | uniq -c | sort -rn | head` on a busy service to see where its threads wait.",
 "mistake": "The usual mistake is a call that blocks inside an event loop. Examples are a JDBC query, a `Thread.sleep` or a blocking HTTP call in a handler. One handler that waits stops each connection of that loop. Move the blocking call to a separate pool, or run the code on virtual threads.",
 "compare": {
  "title": "The four ways to wait for a socket",
  "head": ["Model", "Who waits", "Cost of an idle connection", "In the lab box"],
  "rows": [["Blocking read, a thread each", "One thread for each socket", "A thread with a stack", "2,028 threads, 232 to 240 MB"],
           ["Non-blocking spin", "One thread, never asleep", "CPU for each failed read", "5.3 million `EAGAIN` in 1 s"],
           ["epoll, an event loop", "One thread in `epoll_wait`", "A small entry in the kernel", "19 threads, 51 to 53 MB"],
           ["Virtual threads", "A poller in `epoll_wait`", "Stack frames on the heap", "33 threads, 73 to 75 MB"]],
  "note": "The sleep is free in each model. The cost of a quiet connection decides: a thread, CPU, or a small entry."
 },
 "worked": {
  "title": "Tell from outside how a JVM waits on its sockets",
  "steps": [
   {"say": "Count the threads of the server by state and by the kernel function that they sleep in (`wchan`). A server with a thread for each connection has thousands asleep in a socket read.", "lang": "bash",
    "code": "ps -L -o stat,wchan:22 -p $pid | sort | uniq -c | sort -rn | head -3\n#    2000 Sl   wait_woken\n#      27 Sl   futex_wait_queue"},
   {"say": "A virtual-thread server has a few dozen threads. Pair the name of each thread with its `wchan`. The carriers of the `ForkJoinPool` wait on futexes when they have nothing to run.", "lang": "bash",
    "code": "for t in /proc/$pid/task/*; do echo \"$(cat $t/comm) | $(cat $t/wchan)\"; done | sort | uniq -c | sort -rn | head -3\n#      12 ForkJoinPool-1- | futex_wait_queue\n#       1 VM Thread | futex_wait_queue\n#       1 VM Periodic Tas | futex_wait_queue"},
   {"say": "Count the system calls for 6 seconds. One `epoll_pwait`, `read` and `write` for each echo is a `Selector` loop. Failed reads next to `epoll_ctl` calls are virtual threads.", "lang": "bash",
    "code": "timeout 6 strace -f -c -p $pid -o /tmp/sc.txt\nsort -k4 -n -r /tmp/sc.txt | grep -E ' (read|epoll_pwait|epoll_ctl)$'\n#  1.60    0.102267          55      1840       920 read\n#  1.47    0.093518          51      1824           epoll_ctl\n#  8.92    0.568307         208      2728           epoll_pwait"}
  ]
 },
 "lab": {
  "title": "Build the ready list of epoll, then a real Selector echo server",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l11/Readiness.kt", "labs/os/src/main/kotlin/sfz/os/l11/NioEcho.kt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 tests failed.",
   "Read `Readiness.kt`: `Kernel` delivers bytes with `arrive`, answers an empty read with `Again`, and calls `onArrive`.",
   "Write `Epoll.wait`: walk the ready list, oldest first, and count each entry in `examined`. LEVEL keeps a socket with data, EDGE removes it.",
   "Write `EventLoop.turn`: one `wait`, then read each ready socket one time, or with `drain` until `Again`. On `Eof`, close it.",
   "Write `NioEchoServer.loop` in `NioEcho.kt`. The tests connect 200 real clients and check that one thread serves them."
  ],
  "hints": [
   "In `wait`, use the `iterator()` of the ready set and `it.remove()`, so that you can drop entries while you walk them.",
   "`do { ... } while (drain && more)` reads at least one time, and continues only in drain mode while the last read returned data.",
   "In the NIO loop, call `keys.remove()` for each selected key. The `Selector` never clears its selected set, so a key that you leave comes back."
  ],
  "done_when": "All 12 tests in `ReadinessTest` and `NioEchoTest` pass."
 },
 "drill": {
  "title": "A Selector loop from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write the Kotlin for a one-thread echo server on port 9000 with a `Selector`. Accept clients, send back what they send, and handle a client that closes. Then say which line becomes which system call on Linux.",
  "answer": {"lang": "kotlin", "src": "val selector = Selector.open()                                    // epoll_create1\nval server = ServerSocketChannel.open().bind(InetSocketAddress(9000))\nserver.configureBlocking(false)\nserver.register(selector, SelectionKey.OP_ACCEPT)                // epoll_ctl(ADD)\nval buf = ByteBuffer.allocateDirect(4096)\nwhile (true) {\n    selector.select()                                            // epoll_pwait\n    val keys = selector.selectedKeys().iterator()\n    while (keys.hasNext()) {\n        val key = keys.next()\n        keys.remove()                                            // or it comes back next turn\n        if (key.isAcceptable) {\n            val c = server.accept()                              // accept\n            c.configureBlocking(false)\n            c.register(selector, SelectionKey.OP_READ)           // epoll_ctl(ADD)\n        } else if (key.isReadable) {\n            val c = key.channel() as SocketChannel\n            buf.clear()\n            if (c.read(buf) == -1) { key.cancel(); c.close(); continue }   // read; -1: the client closed\n            buf.flip()\n            while (buf.hasRemaining()) c.write(buf)              // write\n        }\n    }\n}"}
 },
 "recap": [
  "A blocking read sleeps with no CPU until the kernel queues the bytes, so 2,000 connections need 2,000 threads.",
  "epoll keeps an interest list and a ready list, so `epoll_wait` returns only the sockets that have data.",
  "Edge-triggered epoll reports one time for each arrival, so the loop must read until `EAGAIN`.",
  "Java's `Selector` is epoll, and virtual threads run blocking code on an event loop that the JDK keeps.",
  "io_uring takes groups of requests and gives back results, and Docker's seccomp filter can refuse it."
 ],
 "quiz": [
  {"q": "A Java program on 8 cores runs 5,000 payments on virtual threads. Each payment waits for the answer of the bank over the network. What do the OS threads do?",
   "options": ["5,000 threads sleep, one in each `read()`",
               "About 8 carriers are mostly idle, and a poller sleeps in `epoll_wait`",
               "One thread spins on non-blocking reads",
               "About 8 carriers each block in `read()` on one socket"],
   "answer": 1, "from": "os-03",
   "why": "The read of a virtual thread is a non-blocking read under it. When it fails with `EAGAIN`, the JDK registers the socket with epoll and parks the virtual thread, which frees its carrier. In the lab box, `strace` showed failed reads next to `epoll_ctl` and `epoll_pwait` calls."},
  {"q": "An edge-triggered epoll loop reads 4 KB from each socket that it gets an event for. A client sends 10 KB in one go, then waits for the answer. What occurs?",
   "options": ["The loop gets three events and reads all 10 KB",
               "The kernel splits the 10 KB into one event for each 4 KB",
               "The loop reads 4 KB, and 6 KB stay in the queue with no event",
               "`epoll_wait` returns an error, because the buffer is too small"],
   "answer": 2,
   "why": "Edge-triggered epoll reports a socket when new data arrives. After one read of 4 KB, nothing new arrives, because the client waits for the answer. The epoll(7) man page gives the rule: read until `EAGAIN`, then wait."},
  {"q": "A server holds 10,000 connections, and in a usual millisecond 5 of them have data. What does one wake-up cost?",
   "options": ["`poll` and `epoll_wait` both check all 10,000 sockets",
               "`poll` checks all 10,000; `epoll_wait` returns the 5 on its ready list",
               "`select` is the fastest, because its bitmap is small",
               "`epoll_wait` checks all 10,000 inside the kernel"],
   "answer": 1,
   "why": "`poll` passes the full set on each call, and the kernel checks each fd. An epoll instance keeps an interest list in the kernel, and arrivals put sockets on the ready list. So `epoll_wait` returns only the 5."},
  {"q": "A Netty handler calls a slow REST API with a blocking HTTP client, and each call takes 2 seconds. What does that do to the event loop of the handler?",
   "options": ["Nothing, because Netty moves each handler to a new thread",
               "Each connection of that loop waits up to 2 seconds",
               "The kernel moves the other sockets to a second loop",
               "Only that one connection waits 2 seconds"],
   "answer": 1,
   "why": "One thread runs the loop for all of its connections. While the handler blocks, the thread does not call `epoll_wait`, so no other ready socket of that loop gets served. Run the call on a separate pool, or use virtual threads."},
  {"q": "A team tries an io_uring transport for their service in a Docker container with the default settings. It fails to start with `Operation not permitted`, and `io_uring_disabled` reads 0. What is the cause?",
   "options": ["The kernel is too old for io_uring",
               "The seccomp filter of Docker refuses the io_uring calls",
               "io_uring works only on files, not on sockets",
               "`io_uring_disabled` 0 means that io_uring is off"],
   "answer": 1,
   "why": "In the lab box, `fio` failed with the same error in the everyday box and worked in the privileged box, which runs without seccomp. `io_uring_disabled` 0 means that the kernel allows each process, so the block comes from the container."}
 ],
 "terms": [
  {"term": "Blocking read", "plain": "A read that puts the thread to sleep until data arrives."},
  {"term": "O_NONBLOCK and EAGAIN", "plain": "A flag that makes a read fail at once with EAGAIN when no data is there, so the thread never sleeps."},
  {"term": "epoll", "plain": "A Linux instance in the kernel with an interest list and a ready list. epoll_wait returns only the ready sockets."},
  {"term": "Event loop", "plain": "A thread that waits for events, handles the ready ones, and waits again."},
  {"term": "Level-triggered and edge-triggered", "plain": "Report a socket while it has data, or one time for each arrival of new data."},
  {"term": "Selector", "plain": "The Java NIO object that waits on many channels. On Linux it uses epoll."},
  {"term": "io_uring", "plain": "Two rings that the program and the kernel share: requests go in, results come out."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why the service needs 240 MB with 2,000 quiet connections, and if a bigger machine fixes it. Explain where the memory goes, and two fixes.",
  "answer": "The service has a platform thread for each connection. Each thread sleeps in a blocking read, with no CPU, but each is a task of the kernel with its own stack, so the memory grows with the connections, busy or not. In the lab box, 2,000 quiet clients gave 2,028 threads and 232 to 240 MB. A bigger machine moves the limit and does not fix it. Fix one: an event loop with a `Selector`, which is epoll on Linux. One thread waits for all sockets and wakes only for the ready ones: 19 threads and about 51 MB in the lab box. The handlers must never block. Fix two: run the same blocking code on virtual threads. The JDK registers each socket with epoll and parks the virtual thread: 33 threads and about 74 MB."
 },
 "deeper": {
  "minutes": 10,
  "body": "`EPOLLONESHOT` reports a socket one time and then switches it off until the program turns it on again with `epoll_ctl(MOD)`. Threads that share one epoll instance use it, so that two threads never handle the same socket together. The epoll(7) man page describes it.\n\nWrites are the other half of an event loop. `write()` on a non-blocking socket can write fewer bytes than you asked for, or fail with `EAGAIN` when the send queue is full. A server then keeps the rest, asks for `OP_WRITE`, and writes again when the kernel reports room. The lab's echo server skips that, because its lines are short.\n\nio_uring has more operations than reads and writes, and a mode in which a kernel thread watches the submission queue. The io_uring(7) man page lists them."
 },
 "sources": [
  {"title": "epoll(7), Linux manual page", "url": MAN + "man7/epoll.7.html"},
  {"title": "io_uring(7), Linux manual page", "url": MAN + "man7/io_uring.7.html"},
  {"title": "OSTEP chapter 33: Event-based Concurrency", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/threads-events.pdf"},
  {"title": "Linux kernel docs: /proc/sys/kernel (io_uring_disabled)", "url": "https://docs.kernel.org/admin-guide/sysctl/kernel.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/os11_stage.py)
from os11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
