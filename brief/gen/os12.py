"""Lesson os-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os12.py

The running example: the payments program and a nightly job run in two containers on one computer. A bug makes the job
copy itself, and the payments program cannot start a thread. Each number and each output in the text comes from a run
on the test Mac (an Apple M2 Max, Docker Engine 29.5.3, Linux 6.12.76-linuxkit in the Docker VM) or from a source that
the text names. The runs are listed in brief/retrofit/os-12.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, flow, compare, figure

MAN = "https://man7.org/linux/man-pages/"
CG = "https://docs.kernel.org/admin-guide/cgroup-v2.html"


def mac(src, title="on your Mac, in the labs folder"):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def priv(src, file=None):
    c = {"lang": "bash", "title": "in the privileged lab box", "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


# ------------------------------------------------------------------ part 1
S0 = """A container is a process on the kernel of the host. Start one and look at it from the two sides to see it.

Start a container that runs `sleep`. Inside, `ps` shows `sleep` as PID 1. On a Mac, Docker runs each container in one Linux VM, the Docker VM. From a second container that shares the process list of that VM (`--pid=host`), the same process was PID 33284 on the test Mac. Its status file said `NSpid: 33284 1`: one number for each side, the outer one first.

`uname -r` printed `6.12.76-linuxkit` on the two sides. No second kernel started.

The problem is old: run many programs on one computer, and let each act as if it were alone. The payments program must not see the processes of the nightly job. A memory leak in the job must not get the payments program killed. A program that an attacker breaks into must not set the clock of the computer.

A virtual machine for each program solves it with a kernel for each program. Each program then pays for a kernel, a start-up and a slice of memory. A container keeps one kernel and uses four features of it:

1. Namespaces give a process its own view: PIDs, hostname, network, mounts.
2. A cgroup limits what it can use: tasks, memory, CPU time.
3. Capabilities and seccomp limit what it can ask the kernel to do.
4. An overlay gives it its own files over a read-only image.

Each one is a kernel feature that works without Docker, and this lesson uses each one by hand.

A block of flats is a good picture. Namespaces are the walls and the letterbox: each tenant sees only their own rooms, and each can number their door 1. The cgroup is the meter, and its fuse trips for one flat only. Capabilities and seccomp are the house rules. The overlay is a furnished flat: the furniture stays with the building.

The picture breaks at the wiring. Each flat has its own wiring, and each container uses the one kernel. So a kernel bug that one container can reach is a bug in each container on the machine. When you need a hard wall, use a virtual machine.

Next action: run the box, and write the PID that you expect inside and outside."""


def fig0(wide):
    lab = ("Anatomy: two containers stand on one kernel, 6.12.76-linuxkit, which is the accent. Each container is a process "
           "with four layers: namespaces, a cgroup, capabilities and seccomp, and an overlay.")
    if wide:
        s = Svg(700, 300, lab)
        for k, (app, pid) in enumerate((("payments", "PID 1 inside"), ("nightly job", "PID 1 inside"))):
            x = 30 + k * 340
            s.card(x, 10, 300, 46, app, "sky", sub=pid)
            for i, (t, hue) in enumerate((("namespaces: its own view", "lilac"), ("cgroup: its limits", "mint"),
                                          ("capabilities, seccomp: rules", "peach"), ("overlay: its own files", "butter"))):
                s.card(x, 64 + i * 40, 300, 34, t, hue, "cap")
        s.card(30, 238, 640, 52, "one kernel, 6.12.76-linuxkit", "acc", sub="one scheduler, one page cache, one OOM killer")
        return s.svg()
    s = Svg(340, 300, lab)
    for k, app in enumerate(("payments", "nightly job")):
        x = 8 + k * 166
        s.card(x, 10, 158, 46, app, "sky", sub="PID 1 inside")
        for i, (t, hue) in enumerate((("namespaces", "lilac"), ("cgroup", "mint"), ("caps, seccomp", "peach"),
                                      ("overlay", "butter"))):
            s.card(x, 64 + i * 40, 158, 34, t, hue, "cap")
    s.card(8, 238, 324, 52, "one kernel", "acc", sub="6.12.76-linuxkit")
    return s.svg()


FIG0 = figure(
    "Two containers are two processes on one kernel",
    "Each container is a process in four layers. The kernel under them is shared.",
    fig0(True), fig0(False),
    "`ps`, `NSpid` and `uname -r` inside and outside a container on the test Mac.")

TRY0 = mac("""
docker run -d --name sfz-os12-ledger --hostname ledger sfz-labbox:1 sleep 300 > /dev/null
docker exec sfz-os12-ledger ps -o pid,ppid,comm
pid=$(docker inspect -f '{{.State.Pid}}' sfz-os12-ledger); echo "host PID: $pid"
docker run --rm --pid=host --cap-add SYS_PTRACE sfz-labbox:1 bash -c "
  ps -o pid,ppid,comm -p $pid
  grep NSpid /proc/$pid/status
  readlink /proc/$pid/ns/pid /proc/$pid/ns/net /proc/$pid/ns/user /proc/1/ns/pid /proc/1/ns/net /proc/1/ns/user
  uname -r"
docker exec sfz-os12-ledger uname -r
docker rm -f sfz-os12-ledger > /dev/null
""")

# ------------------------------------------------------------------ part 2
S1 = """A namespace changes what a process sees. It does not limit what the process uses.

In the privileged lab box, `unshare --pid --fork --mount-proc --uts --net --ipc bash` starts a shell in new namespaces. The shell set its hostname to `ledger-box`, and the box kept the name `box-priv`. Inside, `ps -e` listed 2 processes, with `bash` as PID 1. Outside, the box had 3. `ip link` found only the loopback device, switched off. The box itself had 11 devices, with `eth0` up.

The kernel keeps tables that each process used to share: the PIDs, the hostname, the network devices, the mounts. A namespace is a separate copy of one table. The namespaces(7) man page lists 8 kinds:

| Namespace | The process gets its own |
|---|---|
| pid, uts | PID numbers; hostname |
| mnt, net | list of mounts; network devices, ports, routes |
| ipc, time | shared memory and message queues; offsets of some clocks |
| user | mapping of user and group IDs |
| cgroup | view of the cgroup tree |

Each process is in one namespace of each kind, and `/proc/<pid>/ns/` shows each as a number. A child starts in the namespaces of its parent. `unshare` moves a process into new ones, and `setns` joins existing ones. `docker exec` uses `setns` to put a shell into a running container.

In part 1, the user namespace of the container had the same number as the user namespace of the VM. Docker used no user namespace, so root in the container was root to the kernel.

The PID 1 of a namespace has the jobs of init from the lesson on processes. The pid_namespaces(7) man page says that it adopts the orphans of the namespace. When it exits, the kernel kills each process in the namespace with `SIGKILL`.

Back to the nightly job. Its copies had small PIDs in their own namespace. Each copy was still a task of the one kernel, and the copies used up the task limit that the containers shared.

**Seeing less is not using less. A namespace hides, and it does not limit.**

Next action: start the privileged box, and write which lines you expect to change inside the new namespaces."""


def view_panel(inside):
    def draw(s, x, y):
        s.card(x + 20, y + 4, 280, 40, "hostname ledger-box" if inside else "hostname box-priv", "stone", "cap")
        s.card(x + 20, y + 54, 280, 46, "2 processes" if inside else "3 processes", "acc" if inside else "sky",
               sub="bash is PID 1" if inside else "the processes of the box")
        s.card(x + 20, y + 110, 280, 46, "1 device: lo, down" if inside else "11 devices", "lilac",
               sub="no eth0" if inside else "eth0 is up")
    return draw


L1 = ("Two panels for the same shell. Outside: hostname box-priv, 3 processes, 11 network devices with eth0 up. Inside "
      "new namespaces: hostname ledger-box, 2 processes with bash as PID 1, which is the accent, and only lo, down.")
V1 = [("In the box", view_panel(False)), ("After unshare", view_panel(True))]
FIG1 = figure(
    "unshare gives a shell its own hostname, PIDs and network",
    "What one shell sees before and after it moves into new namespaces.",
    compare(L1, 160, *V1), compare(L1, 160, *V1, wide=False),
    "`hostname`, `ps -e` and `ip link` in the privileged lab box on the test Mac.")

TRY1 = priv("""
echo "outside: $(hostname), $(readlink /proc/self/ns/pid /proc/self/ns/uts /proc/self/ns/net | tr '\\n' ' ')"
unshare --pid --fork --mount-proc --uts --net --ipc bash -c '
  hostname ledger-box
  echo "inside: $(hostname), $(readlink /proc/self/ns/pid /proc/self/ns/uts /proc/self/ns/net | tr "\\n" " ")"
  ps -e
  ip -brief link show lo
  ip -brief link show eth0'
echo "outside again: $(hostname)"
""")

# ------------------------------------------------------------------ part 3
S2 = """A cgroup limits what its processes use. Put a shell in a cgroup with `pids.max` 20 and `memory.max` 64M, and each limit stops it.

`forks.c` makes children until a fork fails. In the privileged lab box, it got 19 children, and fork number 20 failed with `EAGAIN`. `hog.c` takes memory in blocks of 16 MB. It held 48 MB, and the next block got it killed with exit code 137.

A cgroup is a group of processes that the kernel counts and limits together. In cgroup v2, the groups are one tree of folders under `/sys/fs/cgroup`. `mkdir` makes a group. Each process is in one group, listed in the file `cgroup.procs` of that group. Write a PID into that file to move the process. A limit applies to the group and to each group below it.

| Controller | Limit | Use now | Events |
|---|---|---|---|
| pids | `pids.max` | `pids.current` | `pids.events` |
| memory | `memory.max` | `memory.current` | `memory.events` |
| cpu | `cpu.max` | `cpu.stat` | `nr_throttled` in `cpu.stat` |

A limit acts when the resource is spent. The cgroup v2 docs say that a fork or a clone over `pids.max` fails with `EAGAIN`. A thread is a task too, so a thread start fails in the same way. That is the error of the payments program.

Memory works in the order of the figure. A new page that takes `memory.current` over `memory.max` makes the kernel reclaim memory in the group first. If reclaim cannot free enough, the OOM killer of the lesson on memory runs in that group. Exit code 137 is 128 plus 9, the number of `SIGKILL`. `memory.events` counted `oom 1` and `oom_kill 1`. Its `max` count was 35, 37 and 36 in three runs.

`docker run --memory 1g --cpus 1.5` wrote `1073741824` to `memory.max` and `150000 100000` to `cpu.max`: 150 ms of CPU in each 100 ms.

With a `pids.max` on the nightly job, its copies stop at its own limit. The payments program starts its threads and notices nothing.

Give each container limits. Without them, the neighbours share its mistakes.

Next action: run the box, and write the fork number that you expect to fail."""

FIG2 = figure(
    "At memory.max the kernel reclaims first, then kills the biggest process in the group",
    "What occurs when `hog` asks for its fourth block of 16 MB in a group with `memory.max` 64M.",
    flow("Flow in five stages: hog touches a new page; the group goes over memory.max 64M; reclaim finds nothing to "
         "free; the OOM killer sends SIGKILL, which is the accent; the shell sees exit code 137, 128 plus 9.",
         [("touch page", "hog, +16 MB", "sky"), ("over 64M", "memory.max", "lilac"), ("reclaim", "none to free", "stone"),
          ("SIGKILL", "oom_kill 1", "acc"), ("exit 137", "128 + 9", "peach")]),
    flow("Flow: touch a page, over memory.max, reclaim finds nothing, SIGKILL (the accent), exit code 137.",
         [("touch a page", "hog asks for 16 MB more", "sky"), ("over memory.max 64M", None, "lilac"),
          ("reclaim", "nothing to free", "stone"), ("OOM killer: SIGKILL", "oom_kill 1", "acc"),
          ("exit code 137", "128 + 9", "peach")], wide=False),
    "`hog.c` in a cgroup made by hand in the privileged lab box; the order is from the cgroup v2 docs.")

TRY2 = priv("""
gcc -O2 -o /tmp/forks os/c/l12/forks.c && gcc -O2 -o /tmp/hog os/c/l12/hog.c
cd /sys/fs/cgroup
mkdir init; for p in $(cat cgroup.procs); do echo $p > init/cgroup.procs 2>/dev/null; done
echo "+pids +memory +cpu" > cgroup.subtree_control
mkdir ledger
echo 20 > ledger/pids.max; echo 64M > ledger/memory.max; echo 0 > ledger/memory.swap.max
cat ledger/pids.max ledger/memory.max
bash -c 'echo $$ > /sys/fs/cgroup/ledger/cgroup.procs; cat /proc/self/cgroup; /tmp/forks 500'
cat ledger/pids.events
bash -c 'echo $$ > /sys/fs/cgroup/ledger/cgroup.procs; /tmp/hog 256; echo "exit code $?"'
grep -E '^(max|oom|oom_kill) ' ledger/memory.events
""", "labs/os/c/l12/forks.c")

# ------------------------------------------------------------------ part 4
S3 = """Root in a container is root with fewer powers. In the lab box, root changed the owner of a file with `chown`. `date -s 2030-01-01` failed with `Operation not permitted`. With `--cap-drop CHOWN`, `chown` failed in the same way, as root.

Docker used no user namespace, so root in the container is user 0 to the kernel.

The kernel does not check "is this user 0?" before an operation of power. The capabilities(7) man page says that Linux divides the power of root into units, called capabilities. `CAP_CHOWN` changes the owner of any file. `CAP_SYS_TIME` sets the clock. `CAP_NET_BIND_SERVICE` binds ports below 1024. The kernel checks the one capability that each operation needs.

The `CapEff` line of the container was `00000000a80425fb`. `capsh` decoded it into 14 capabilities, with `cap_chown` and no `cap_sys_time`. `--privileged` gives all of them and turns seccomp off. That is the `box-priv` of parts 2 and 3.

seccomp is the filter from the lesson on system calls. The Docker docs say that its default profile turns off about 44 of more than 300 system calls. `unshare`, `mount` and `io_uring_setup` are among them. `clock_settime` is too, and it also needs `CAP_SYS_TIME`. Capabilities decide which operations of power a process can do. The seccomp filter removes whole system calls, in case the kernel has a bug in one of them.

Last, the files. The image `sfz-labbox:1` has 7 read-only layers. The root folder of a container is an overlay mount: the image layers as `lowerdir`, and an empty folder of its own as `upperdir`. The overlayfs docs give the rules:

1. A read finds the name in the top layer that has it.
2. The first write to a lower file copies it up, and the change goes to the copy.
3. A delete writes a whiteout in the upper layer, which hides the lower file.

`docker diff` lists the upper layer, and `docker rm` deletes it. So each container from one image starts with the same files, and the image never changes.

A container never changes its image. Keep data that must stay in a volume, a folder from outside.

Next action: run the box, and write the letters that you expect `docker diff` to print."""


def fig3(wide):
    lab = ("Anatomy of the overlay root of a container, in three layers. At the top, the merged view that the container "
           "sees. In the middle, the upper layer, the accent: changed /etc/environment, added /tmp/settle.csv and a whiteout "
           "for /etc/legal. At the bottom, the 7 read-only layers of the image.")
    w = 640 if wide else 320
    x = 30 if wide else 10
    s = Svg(700 if wide else 340, 230, lab)
    s.card(x, 10, w, 46, "merged view: the / of the container", "sky",
           sub="the top layer that has the name wins" if wide else "the top layer wins")
    s.card(x, 88, w, 54, "upperdir: its own, writable", "acc",
           sub="C /etc/environment, A /tmp/settle.csv, D /etc/legal" if wide else "C environment, A settle.csv, D legal")
    s.card(x, 174, w, 46, "lowerdir: 7 image layers, read-only", "stone",
           sub="shared by each container of sfz-labbox:1" if wide else "shared by each container")
    c = x + w / 2
    s.line(c, 84, c, 62, "ln", True)
    s.line(c, 170, c, 148, "ln", True)
    return s.svg()


FIG3 = figure(
    "A container writes only to its own upper layer, and the image stays the same",
    "The overlay root of the container after one change, one new file and one delete.",
    fig3(True), fig3(False),
    "`docker diff` and `/proc/mounts` on the test Mac; the rules are from the overlayfs docs.")

TRY3 = mac("""
docker run --rm sfz-labbox:1 bash -c 'grep CapEff /proc/self/status; capsh --decode=$(grep CapEff /proc/self/status | cut -f2); touch /tmp/x; chown nobody /tmp/x && echo "chown: ok"; date -s 2030-01-01 > /dev/null'
docker run --rm --cap-drop CHOWN sfz-labbox:1 bash -c 'touch /tmp/x; chown nobody /tmp/x'
docker run -d --name sfz-os12-diff sfz-labbox:1 sleep 120 > /dev/null
docker exec sfz-os12-diff bash -c 'echo "ISSUER=acme-bank" >> /etc/environment; rm /etc/legal; echo ok > /tmp/settle.csv'
docker diff sfz-os12-diff
docker rm -f sfz-os12-diff > /dev/null
""")

# ------------------------------------------------------------------ part 5
S4 = """The JVM reads the cgroup files of its container to size itself. Check what it found with `java -XshowSettings:system -version`.

Under `--memory 1g --cpus 1.5`, JDK 25 chose a 256 MB heap, 2 CPUs and the Serial collector. With `-XX:-UseContainerSupport` in the same container, it chose a 1,984 MB heap and G1. It sized itself for the VM, 7,935 MB and 12 CPUs, in a container that the kernel kills at 1 GB.

`UseContainerSupport` is on by default, the java man page says. At start-up, the JVM reads `memory.max` and `cpu.max`. These runs show the rules:

1. The heap is 25% of `memory.max`, the default of `MaxRAMPercentage`. 1 GB gave 256 MB, and 4 GB gave 1,024 MB.
2. The CPU count is the quota divided by the period, rounded up: 1.5 gave 2.
3. A small heap gets more than 25%: a 256 MB limit gave 126 MB.
4. With 2 CPUs, 1,791 MB gave Serial and 1,792 MB gave G1. With 4 GB and 1 CPU, it was Serial.

The CPU count decides how many threads the JVM starts to collect garbage and to compile code. A JVM that missed its container starts threads for 12 CPUs and a heap twice its limit. It runs until the heap grows past 1 GB, then the OOM killer ends it with exit code 137.

`-Xlog:os+container=debug` shows how the JVM looked. In the lab box, it printed `is_containerized() = true` and `Detected optional cpuset controller entry`.

**Check what the JVM detected. Do not assume that it saw the container.**

The same files answer "why is this container slow?". `cpu.pressure` is pressure stall information, PSI. The PSI docs define two lines. `some` is the share of time when at least one task waited for the CPU. `full` is the time when all of them waited. `total` is the sum in microseconds.

Two busy workers under `--cpus 0.5` waited 7.7 to 8.1 s of 11 s in three runs. `nr_throttled` counted 110 or 111 of 111 periods.

Inside a container, `free` and `/proc/meminfo` describe the whole VM: `free` printed 7,935 MB in a container. The cgroup files describe your container.

Next action: run the box, and write the heap that you expect for each limit."""

FIG4 = figure(
    "With container support off, the JVM takes a heap twice the limit of the container",
    "The default maximum heap that JDK 25 chose, in MB, for each container.",
    bars([("1 GB, 1.5 CPUs", 256, "256 MB", "sky"), ("4 GB, 4 CPUs", 1024, "1,024 MB", "sky"),
          ("1 GB, support off", 1984, "1,984 MB", "sky"), ("256 MB limit", 126, "126 MB", "sky")], 2048,
         "Bars of the default maximum heap: 256 MB for 1 GB and 1.5 CPUs, 1,024 MB for 4 GB and 4 CPUs, 1,984 MB for "
         "1 GB with container support off, which is the accent, and 126 MB for a 256 MB limit.", 2),
    bars([("1 GB, 1.5 CPUs", 256, "256 MB", "sky"), ("4 GB, 4 CPUs", 1024, "1,024 MB", "sky"),
          ("1 GB, support off", 1984, "1,984 MB", "sky"), ("256 MB limit", 126, "126 MB", "sky")], 2048,
         "Bars of the default maximum heap; the accent is 1,984 MB for 1 GB with container support off.", 2, wide=False),
    "`MaxHeapSize` from `-XX:+PrintFlagsFinal`, JDK 25.0.5.1, on the test Mac.")

TRY4 = mac("""
for limits in "--memory 1g --cpus 1.5" "--memory 4g --cpus 4"; do
  echo "== $limits"
  docker run --rm $limits sfz-labbox:1 bash -c 'cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/cpu.max
    java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E " (MaxHeapSize|UseSerialGC|UseG1GC) "
    java -XshowSettings:system -version 2>&1 | grep -E "Effective CPU|Memory Limit"'
done
echo "== --memory 1g --cpus 1.5, container support off"
docker run --rm --memory 1g --cpus 1.5 sfz-labbox:1 bash -c 'java -XX:-UseContainerSupport -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E " (MaxHeapSize|UseG1GC) "'
docker run --rm --cpus 0.5 sfz-labbox:1 bash -c '
  stress-ng --cpu 2 --timeout 12s --quiet & sleep 11
  cat /sys/fs/cgroup/cpu.pressure
  grep -E "nr_periods|nr_throttled" /sys/fs/cgroup/cpu.stat
  wait'
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-12",
 "format": 2,
 "title": "Containers are processes: namespaces and cgroups",
 "minutes": 55,
 "goal": "By the end, you can show that a container is a process on a shared kernel, and name what each of its four layers does. You can set cgroup limits by hand and check what the JVM read from them.",
 "before": [
  {"id": "os-02", "idea": "PID 1 adopts orphans, and `SIGKILL` ends a process at once."},
  {"id": "os-07", "idea": "When memory runs out, the OOM killer ends a process with `SIGKILL`."}
 ],
 "warmup": {
  "q": "A Java program starts in a container limited to 1 GB of memory and 1.5 CPUs, on a VM with 7.9 GB and 12 CPUs. Nobody sets its heap. What does JDK 25 choose?",
  "options": ["A 1,984 MB heap and 12 CPUs, from the VM", "A 256 MB heap and 2 CPUs, from the container",
              "A 1 GB heap and 1 CPU, the exact limits", "A 768 MB heap and 12 CPUs"],
  "answer": 1,
  "why": "The JVM reads `memory.max` and `cpu.max` when it starts. Its heap is 25% of 1 GB, and 1.5 CPUs round up to 2. The lab box printed `MaxHeapSize = 268435456` and `Effective CPU Count: 2`. The VM-sized answer, 1,984 MB, is what it chose with container support off."
 },
 "sections": [
  {"h": "A container is a process on a shared kernel", "body": S0, "figure": FIG0,
   "refs": [{"title": "namespaces(7), Linux manual page", "url": MAN + "man7/namespaces.7.html", "kind": "docs"}],
   "try": {"title": "Find the process of a container from the host", "minutes": 3,
    "steps": ["Run the box on your Mac, from the `labs` folder.",
              "Write the PID that you expect `ps` to show inside, and the `NSpid` line outside.",
              "Compare the namespace numbers of the container with the numbers of the VM."],
    "code": TRY0,
    "expect": "On the test Mac (the PIDs and the namespace numbers change on your machine):\n\n```text\n  PID  PPID COMMAND\n    1     0 sleep\n    7     0 ps\nhost PID: 33284\n  PID  PPID COMMAND\n33284 33263 sleep\nNSpid:\t33284\t1\npid:[4026532705]\nnet:[4026532707]\nuser:[4026531837]\npid:[4026531836]\nnet:[4026531840]\nuser:[4026531837]\n6.12.76-linuxkit\n6.12.76-linuxkit\n```\n\nInside, `sleep` is PID 1. The VM knows it as 33284. Its PID and network namespaces differ from the ones of the VM, and its user namespace is the same one. The kernel version is the same on the two sides."}},
  {"h": "Namespaces: what a process can see", "body": S1, "figure": FIG1,
   "refs": [{"title": "namespaces(7), Linux manual page", "url": MAN + "man7/namespaces.7.html", "kind": "docs"},
            {"title": "pid_namespaces(7), Linux manual page", "url": MAN + "man7/pid_namespaces.7.html", "kind": "docs"}],
   "try": {"title": "Make namespaces with unshare", "minutes": 3,
    "steps": ["From the `labs` folder, start the privileged box: `docker compose -f env/labbox.yml run --rm box-priv`.",
              "Write which lines you expect to change inside the new namespaces.",
              "Run the box."],
    "code": TRY1,
    "expect": "On the test Mac (the namespace numbers change):\n\n```text\noutside: box-priv, pid:[4026533673] uts:[4026533671] net:[4026533675] \ninside: ledger-box, pid:[4026533809] uts:[4026533807] net:[4026533810] \n  PID TTY          TIME CMD\n    1 ?        00:00:00 bash\n    7 ?        00:00:00 ps\nlo               DOWN           00:00:00:00:00:00 <LOOPBACK> \nDevice \"eth0\" does not exist.\noutside again: box-priv\n```\n\nEach namespace number changed, and the hostname changed only inside. `--mount-proc` mounted a new `/proc`, so `ps` sees only the new PID namespace. The new network namespace has only `lo`, switched off. The everyday box refuses `unshare`, because the seccomp filter of Docker blocks it."}},
  {"h": "Cgroups: how much a process can use", "body": S2, "figure": FIG2,
   "refs": [{"title": "Control Group v2, Linux kernel docs", "url": CG, "kind": "docs"}],
   "try": {"title": "A fork bomb and a memory hog in a cgroup that you make", "minutes": 4,
    "steps": ["In the privileged box, from the `labs` folder, read `os/c/l12/forks.c` and `os/c/l12/hog.c`.",
              "Write the fork number that you expect to fail, and the exit code of `hog`.",
              "Run the box. The cgroup goes away when the box exits."],
    "code": TRY2,
    "expect": "On the test Mac (the `max` count of `memory.events` was 35, 37 and 36 in three runs):\n\n```text\n20\n67108864\n0::/ledger\nfork number 20 failed: EAGAIN (Resource temporarily unavailable)\n19 children running\nmax 1\nholding 16 MB\nholding 32 MB\nholding 48 MB\nbash: line 1:    59 Killed                  /tmp/hog 256\nexit code 137\nmax 35\noom 1\noom_kill 1\n```\n\n`forks` replaced the `bash -c` in the same task, so 1 plus 19 children made 20, and fork number 20 failed. `hog` reached 48 MB, and the next block took the group over 64 MB. Reclaim found nothing, and the OOM killer sent `SIGKILL`. A cgroup v2 group that gives controllers to its children holds no processes itself, so the box first moves its own processes into `init`."}},
  {"h": "Limiting root, and giving it files: capabilities, seccomp and an overlay", "body": S3, "figure": FIG3,
   "refs": [{"title": "capabilities(7), Linux manual page", "url": MAN + "man7/capabilities.7.html", "kind": "docs"},
            {"title": "Seccomp security profiles for Docker", "url": "https://docs.docker.com/engine/security/seccomp/", "kind": "docs"},
            {"title": "Overlay Filesystem, Linux kernel docs", "url": "https://docs.kernel.org/filesystems/overlayfs.html", "kind": "docs"}],
   "try": {"title": "Capabilities, then the writable layer", "minutes": 3,
    "steps": ["Run the box on your Mac, from the `labs` folder.",
              "Write which of `chown` and `date -s` you expect to work as root.",
              "Write the letters that you expect `docker diff` to print."],
    "code": TRY3,
    "expect": "On the test Mac:\n\n```text\nCapEff:\t00000000a80425fb\n0x00000000a80425fb=cap_chown,cap_dac_override,cap_fowner,cap_fsetid,cap_kill,cap_setgid,cap_setuid,cap_setpcap,cap_net_bind_service,cap_net_raw,cap_sys_chroot,cap_mknod,cap_audit_write,cap_setfcap\nchown: ok\ndate: cannot set date: Operation not permitted\nchown: changing ownership of '/tmp/x': Operation not permitted\nC /etc\nC /etc/environment\nD /etc/legal\nC /tmp\nA /tmp/settle.csv\n```\n\nRoot had 14 capabilities, with `cap_chown` and no `cap_sys_time`. With `--cap-drop CHOWN`, root cannot `chown`. `docker diff` shows the upper layer: `C` for changed, `A` for added, `D` for deleted, which is a whiteout. The next container from the image starts clean."}},
  {"h": "How Java sizes itself from the limits of the container, and how to check", "body": S4, "figure": FIG4,
   "refs": [{"title": "The java command, JDK 25: UseContainerSupport", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html", "kind": "docs"},
            {"title": "PSI: Pressure Stall Information, Linux kernel docs", "url": "https://docs.kernel.org/accounting/psi.html", "kind": "docs"}],
   "try": {"title": "Read the limits as the JVM does", "minutes": 4,
    "steps": ["Run the box on your Mac, from the `labs` folder. It takes about 40 seconds.",
              "Write the heap that you expect for each limit.",
              "Write what share of the 11 seconds you expect the two workers to wait."],
    "code": TRY4,
    "expect": "On the test Mac (the pressure numbers change with the load of the VM):\n\n```text\n== --memory 1g --cpus 1.5\n1073741824\n150000 100000\n   size_t MaxHeapSize                              = 268435456                                 {product} {ergonomic}\n     bool UseG1GC                                  = false                                     {product} {default}\n     bool UseSerialGC                              = true                                      {product} {ergonomic}\n    Effective CPU Count: 2\n    Memory Limit: 1.00G\n== --memory 4g --cpus 4\n4294967296\n400000 100000\n   size_t MaxHeapSize                              = 1073741824                                {product} {ergonomic}\n     bool UseG1GC                                  = true                                      {product} {ergonomic}\n     bool UseSerialGC                              = false                                     {product} {default}\n    Effective CPU Count: 4\n    Memory Limit: 4.00G\n== --memory 1g --cpus 1.5, container support off\n   size_t MaxHeapSize                              = 2080374784                                {product} {ergonomic}\n     bool UseG1GC                                  = true                                      {product} {ergonomic}\nsome avg10=43.66 avg60=10.55 avg300=2.32 total=7698437\nfull avg10=43.66 avg60=10.55 avg300=2.32 total=7698437\nnr_periods 111\nnr_throttled 110\n```\n\n1 GB and 1.5 CPUs gave 256 MB, 2 CPUs and Serial. 4 GB and 4 CPUs gave 1 GB and G1. With container support off, the heap was 2,080,374,784 bytes, 1,984 MB. `total=7698437` means that tasks waited 7.7 s for the CPU in the 11 s. The group used up its 50 ms in 110 of 111 periods."}}
 ],
 "analogy": "A block of flats. The walls and the letterbox are namespaces: each tenant sees only their own rooms, and each can number their door 1. The meter with its own fuse is the cgroup. The house rules are capabilities and seccomp. The furnished flat is the overlay: the furniture stays with the building, and your changes leave with you. The picture breaks at the wiring: each flat has its own, and each container uses the one kernel.",
 "in_your_world": "Each `docker run` is this lesson: namespaces, a cgroup with the limits that you set, a seccomp profile and an overlay. When a JVM service in a container gets killed with exit code 137, read `memory.events` of its cgroup and run `java -XshowSettings:system -version` in the same image.",
 "mistake": "The usual mistake is to trust that a namespace keeps a neighbour out. A namespace hides processes, and it limits nothing. A container with no `--pids-limit` and no `--memory` can use up the tasks and the memory of the whole machine. Set the limits on each container.",
 "compare": {
  "title": "A namespace against a cgroup",
  "head": ["", "Namespace", "Cgroup"],
  "rows": [["Question", "What can the process see?", "How much can the process use?"],
           ["Made with", "`unshare`, `clone`, `setns`", "`mkdir` in `/sys/fs/cgroup`"],
           ["In the lab box", "2 processes, `bash` is PID 1", "fork number 20 fails with `EAGAIN`"],
           ["Stops a fork bomb", "No", "Yes, at `pids.max`"],
           ["In the flats", "The walls and the letterbox", "The meter and its fuse"]],
  "note": "A container needs the two: the namespace for the view, and the cgroup for the limits."
 },
 "worked": {
  "title": "Find out why a JVM in a container got killed",
  "steps": [
   {"say": "Exit code 137 is 128 plus 9, a `SIGKILL`. Read `memory.events` of the cgroup. An `oom_kill` count above 0 means that the OOM killer of the group ended a process.", "lang": "bash",
    "code": "grep -E '^(max|oom|oom_kill) ' /sys/fs/cgroup/memory.events\n# max 35\n# oom 1\n# oom_kill 1"},
   {"say": "Check what the JVM saw. `Memory Limit` must be the limit of the container, and `Effective CPU Count` its CPUs.", "lang": "bash",
    "code": "java -XshowSettings:system -version 2>&1 | grep -E 'Provider|Effective CPU|Memory Limit'\n#     Provider: cgroupv2\n#     Effective CPU Count: 2\n#     Memory Limit: 1.00G"},
   {"say": "Compare the heap with the limit. A heap near the limit leaves little room for the memory that the JVM uses outside the heap, such as thread stacks.", "lang": "bash",
    "code": "java -XX:+PrintFlagsFinal -version 2>/dev/null | grep -E ' (MaxHeapSize|UseContainerSupport) '\n#    size_t MaxHeapSize   = 268435456\n#      bool UseContainerSupport = true"}
  ]
 },
 "lab": {
  "title": "Model cgroups, PID namespaces and the view of the JVM",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l12/Containers.kt", "labs/os/src/test/resources/sfz/os/l12/cgroup-by-hand.txt", "labs/os/src/test/resources/sfz/os/l12/jvm-limits.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l12.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 tests failed.",
   "Read `Containers.kt`: `Cgroup`, `PidNamespace`, `Task` and `Host`. `fork`, `kill` and the PID 1 rule are written for you.",
   "Write `checkPids`: walk `cg.lineage()`. The first group over `pidsMax` counts `pidsEventsMax` and throws `SysError(\"EAGAIN\", ...)`.",
   "Write `touch`: charge the memory. For each group over `memoryMaxMb`, count `max` and `oom`, and kill the biggest task until it fits.",
   "Write `JvmView.availableProcessors` and `defaultGc`. The tests compare them with the files that the privileged box gave."
  ],
  "hints": [
   "`c.pidsCurrent + 1 > max` is the check: the new task is the one that goes over the limit.",
   "Pick the victim with `c.allTasks().maxWith(compareBy<Task> { it.rssMb }.thenBy { it.hostPid })`, then call `kill(victim, ...)`.",
   "`Math.ceil(quota / period)` turns 1.5 into 2. Server-class means `cpus >= 2 && memoryMb >= 1792`."
  ],
  "done_when": "All 9 tests in `ContainersTest` pass."
 },
 "drill": {
  "title": "A cgroup from memory",
  "minutes": 4,
  "prompt": "Close the lab. As root, on Linux with cgroup v2, make a group `settle`. Give it at most 50 tasks, 256 MB of memory, no swap and half a CPU. Start `java -jar settle.jar` in it. Then write where you look to see if it hit each limit.",
  "answer": {"lang": "bash", "src": "cd /sys/fs/cgroup\necho \"+pids +memory +cpu\" > cgroup.subtree_control   # controllers for the children\nmkdir settle\necho 50 > settle/pids.max\necho 256M > settle/memory.max\necho 0 > settle/memory.swap.max\necho \"50000 100000\" > settle/cpu.max              # 50 ms in each 100 ms\nbash -c 'echo $$ > /sys/fs/cgroup/settle/cgroup.procs; exec java -jar settle.jar'\n\ncat settle/pids.events          # max N: forks or threads refused with EAGAIN\ncat settle/memory.events        # oom_kill N: processes that the OOM killer ended\ngrep throttled settle/cpu.stat  # nr_throttled: periods that used up the budget\ncat settle/cpu.pressure         # how long tasks waited for the CPU"}
 },
 "recap": [
  "A container is a process on the shared kernel, with four layers: namespaces, a cgroup, rules and an overlay.",
  "A namespace gives a process its own copy of a kernel table, so it sees less and still uses the same machine.",
  "A cgroup counts and limits tasks, memory and CPU, and over `memory.max` the OOM killer runs in that group.",
  "Capabilities split the power of root, seccomp removes system calls, and the overlay keeps each change in an upper layer.",
  "The JVM sizes its heap and threads from `memory.max` and `cpu.max`, so check what it detected."
 ],
 "quiz": [
  {"q": "Two containers run on one computer. Container A, limited to 512 MB, leaks memory until it reaches its limit. Container B has no limit and holds 3 GB. Which process does the kernel kill?",
   "options": ["The biggest process of B, because it uses the most memory",
               "The biggest process in the cgroup of A, because A reached its `memory.max`",
               "Nothing, because the next `malloc` of A returns null",
               "The process that asked for memory last, in either container"],
   "answer": 1, "from": "os-07",
   "why": "Over `memory.max`, the kernel reclaims in the group and then runs the OOM killer in that group only. B is outside the group. In the lab box, `hog` was killed in its group with `oom_kill 1`."},
  {"q": "A container has its own PID namespace and no `--pids-limit`. A bug makes a program in it copy itself again and again. What stops it?",
   "options": ["The PID namespace, because it has room for few PIDs",
               "Only a `pids.max` above it, or the task limits of the whole machine",
               "The PID 1 of the container, which reaps the copies",
               "seccomp, which blocks `fork` after a thousand calls"],
   "answer": 1,
   "why": "A namespace renumbers processes and counts nothing. Each copy is a task of the one kernel. In the lab box, a `pids.max` of 20 stopped `forks` at fork number 20 with `EAGAIN`."},
  {"q": "A Java program on JDK 25 runs in a container with 2 GB of memory and half a CPU, with no JVM settings. What does the JVM choose?",
   "options": ["A 512 MB heap, 1 CPU, Serial", "A 1 GB heap, 1 CPU, G1",
               "A 512 MB heap, all the CPUs of the VM, G1", "A 2 GB heap, 1 CPU, G1"],
   "answer": 0,
   "why": "The heap is 25% of 2 GB. Half a CPU rounds up to 1. In the lab box, each run with fewer than 2 CPUs gave Serial, also with 4 GB."},
  {"q": "A program in a default Docker container runs as root and calls `date -s`. What occurs?",
   "options": ["The clock of the host changes, because root is user 0",
               "Only the clock of the container changes",
               "It fails with `Operation not permitted`, because the container has no `CAP_SYS_TIME`",
               "Docker asks for a password"],
   "answer": 2,
   "why": "Docker gave the container 14 capabilities, and `cap_sys_time` was not among them. The Docker seccomp profile also blocks `clock_settime`. The lab box printed `cannot set date: Operation not permitted`."},
  {"q": "A container deletes `/etc/legal`, which came from its image. You start a second container from the same image. Is `/etc/legal` there?",
   "options": ["No, because the delete changed the image",
               "Yes, because the delete only wrote a whiteout in the upper layer of the first container",
               "No, until you restart Docker",
               "Yes, but empty"],
   "answer": 1,
   "why": "The image layers are read-only. The delete wrote a whiteout in the upper layer, which `docker diff` showed as `D /etc/legal`. A new container gets a new, empty upper layer."}
 ],
 "terms": [
  {"term": "Container", "plain": "A process in namespaces and a cgroup, with rules and an overlay, on the shared kernel."},
  {"term": "Namespace", "plain": "A separate copy of one kernel table, such as the PIDs or the network, for the processes in it."},
  {"term": "Cgroup", "plain": "A group of processes that the kernel counts and limits together."},
  {"term": "Capability", "plain": "One unit of the power of root, such as CAP_CHOWN or CAP_SYS_TIME."},
  {"term": "Overlay", "plain": "A mount with read-only lower layers and one writable upper layer."},
  {"term": "PSI", "plain": "Pressure stall information: the share of time that tasks waited for a resource."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Containers keep services apart, so the nightly job cannot hurt the payments program.\" Explain what is true and what is not, with the fix.",
  "answer": "Containers keep the view apart. Namespaces give each container its own PIDs, hostname, network and mounts, so the job cannot see the processes of the payments program. But each container is a process on the one kernel, and a namespace limits nothing. When the job copies itself, each copy is a task of the shared kernel, so the copies can use up the tasks or the memory of the whole machine. Then the payments program cannot start a thread. The fix is a cgroup limit on each container: `--pids-limit` for tasks, `--memory` and `--cpus`. In the lab box, a `pids.max` of 20 stopped a fork bomb at fork number 20 with `EAGAIN`, and the neighbours noticed nothing."
 },
 "deeper": {
  "minutes": 10,
  "body": "A user namespace maps root in the container to an ordinary user outside. Docker did not use one in the lab box: the user namespace numbers were the same inside and outside. The user_namespaces(7) man page describes the mapping.\n\n`memory.high` is a soft limit. Over it, the kernel slows the group down and reclaims hard. The docs say that it never starts the OOM killer. The cgroup v2 docs describe it next to `memory.max`.\n\nThe PSI docs also describe triggers. A program asks the kernel to wake it when a stall goes over a threshold in a time window."
 },
 "sources": [
  {"title": "namespaces(7), Linux manual page", "url": MAN + "man7/namespaces.7.html"},
  {"title": "Control Group v2, Linux kernel docs", "url": CG},
  {"title": "capabilities(7), Linux manual page", "url": MAN + "man7/capabilities.7.html"},
  {"title": "Overlay Filesystem, Linux kernel docs", "url": "https://docs.kernel.org/filesystems/overlayfs.html"},
  {"title": "The java command, JDK 25", "url": "https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/os12_stage.py)
from os12_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-12.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print("wrote", out)
