"""Lesson os-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/os10.py

The running example: the payments program of the cafe, its ledger `ledger.csv` and its log `auth.log`. Each number and
each output in the text comes from a run in the lab box (Linux 6.12 in the Docker VM on the test Mac, an Apple M2 Max)
or from a source that the text names. The runs are listed in brief/retrofit/os-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

BOX = "docker compose -f env/labbox.yml run --rm box"
MAN = "https://man7.org/linux/man-pages/man2/"
KDOC = "https://docs.kernel.org/"


def box(src, file=None, title="in the lab box"):
    c = {"lang": "bash", "title": title, "src": src.strip() + "\n"}
    if file:
        c["file"] = file
    return c


HOLDER = "labs/os/src/demo/java/sfz/os/l10/demo/LogHolder.java"
LEAK = "labs/os/src/demo/java/sfz/os/l10/demo/FdLeak.java"

# ------------------------------------------------------------------ part 1 (the video "inodes-links" sits here)
S0 = """A file is its inode, and a name is only an entry in a folder that points at the inode. Give `ledger.csv` a second name with `ln`, and `stat` shows one inode with 2 links.

Unix splits a file in two:

1. The inode holds the file: type, size, owner, permissions, times, a link count and the list of disk blocks. It has a number and no name.
2. A directory, the Linux word for a folder, is a file of entries. Each entry is a name and an inode number.

To open `/tmp/ledger.csv`, the kernel reads `/` to find `tmp`, reads `tmp` to find `ledger.csv` and its number, and then reads that inode.

Why split them? An auditor wants the 2 GB ledger also as `ledger-2026.csv`, with no copy. With the size stored next to each name, two rows must agree after each write. With an inode, a second name is a second entry with the same number: a hard link. There is one size to change.

So `rm` does not delete a file. It calls `unlink`, which removes one entry and lowers the link count by 1. The kernel frees the inode when the count is 0 and no program has the file open. A rename changes one entry and leaves the inode alone, as the safe replace in the lesson on fsync used.

A symbolic link (symlink) is an inode of its own, and its content is a path. In the lab box, `latest.csv` had its own inode and 10 bytes: the path `ledger.csv`. The kernel looks up that path each time the link is opened. After `rm ledger.csv`, `cat ledger-2026.csv` still printed the record, and `cat latest.csv` failed with `No such file or directory`.

A hard link holds only a number, so it cannot point into another file system. Linux also refuses a hard link to a directory, because it can make a loop of folders.

Next action: run the box, and write the link count that you expect after the `rm`."""


def names_wide():
    s = Svg(700, 186, "Anatomy: the directory /tmp has three entries. ledger.csv and ledger-2026.csv both point at inode 13, "
                      "which has 2 links and 31 bytes. latest.csv points at inode 12, a symlink that holds the path ledger.csv.")
    s.text(160, 18, "directory /tmp: name and inode number", "cap mute")
    s.text(540, 18, "inodes: no names", "cap mute")
    rows = [("ledger.csv", "13"), ("ledger-2026.csv", "13"), ("latest.csv", "12")]
    for i, (n, num) in enumerate(rows):
        y = 34 + i * 48
        s.card(30, y, 200, 36, n, "stone", "code")
        s.card(236, y, 56, 36, num, "stone", "code")
    s.card(420, 40, 240, 70, "inode 13", "acc", sub="file, 2 links, 31 bytes")
    s.card(420, 128, 240, 50, "inode 12", "lilac", sub="symlink, path ledger.csv")
    s.line(296, 52, 414, 66, "ln", True)
    s.line(296, 100, 414, 86, "ln", True)
    s.line(296, 148, 414, 152, "ln", True)
    return s.svg()


def names_phone():
    s = Svg(340, 196, "Anatomy: the entries ledger.csv and ledger-2026.csv point at inode 13 with 2 links. latest.csv "
                      "points at inode 12, a symlink that holds a path.")
    s.text(92, 16, "/tmp entries", "cap mute")
    s.text(272, 16, "inodes", "cap mute")
    rows = [("ledger.csv  13", 32), ("ledger-2026.csv  13", 80), ("latest.csv  12", 142)]
    for t, y in rows:
        s.card(8, y, 176, 36, t, "stone", "lbl sm")
    s.card(214, 40, 118, 64, "inode 13", "acc", sub="2 links, 31 B")
    s.card(214, 136, 118, 48, "inode 12", "lilac", sub="a symlink")
    s.line(188, 50, 208, 62, "ln", True)
    s.line(188, 98, 208, 86, "ln", True)
    s.line(188, 160, 208, 160, "ln", True)
    return s.svg()


FIG0 = figure(
    "Two names point at one inode, and the symlink is an inode that holds a path",
    "The entries of `/tmp` after the box, and the inodes that they point at.",
    names_wide(), names_phone(),
    "`stat` in the lab box on the test Mac: one inode for the two names, 2 links, 31 bytes; the symlink has 10 bytes. Your inode numbers differ.")

TRY0 = box("""
cd /tmp
echo 'auth-7731,4111,120.00,approved' > ledger.csv
ln ledger.csv ledger-2026.csv
ln -s ledger.csv latest.csv
stat -c '%n: inode %i, %h links, %s bytes, %F' ledger.csv ledger-2026.csv latest.csv
rm ledger.csv
cat ledger-2026.csv
cat latest.csv
stat -c '%n: inode %i, %h links' ledger-2026.csv
strace -f -e trace=linkat,symlinkat,unlinkat,renameat2 sh -c 'ln ledger-2026.csv b.csv; ln -s b.csv c.csv; mv b.csv d.csv; rm d.csv c.csv' 2>&1 | grep -E 'link|rename'
""")

# ------------------------------------------------------------------ part 2
S1 = """Open a log one time before `fork`, or open it with `O_APPEND`, and two processes do not write over each other. Two plain opens after `fork` lose records with no error.

`open()` returns a file descriptor (fd), a small number that the program passes to each later call. Behind it, Linux keeps three tables:

1. Each process has an fd table, from fd numbers to open file descriptions.
2. An open file description comes from one `open()` call. It holds the offset, the place of the next byte, and the flags.
3. The description points at the inode.

The open(2) man page gives the rules. A new `open()` makes a new description. A child of `fork` gets duplicates of the fds of its parent, and duplicates share the offset and the flags. `dup2` does the same in one process, and the shell uses it for `>`.

`share.c` makes this visible. The child writes three records of 14 bytes to `auth.log`, and then the parent writes three. In the lab box:

- Open, then fork: the parent read offset 42 before its first write. The file had 84 bytes and six records.
- Fork, then each process opens: the parent started at 0 and wrote over the child. The file had 42 bytes and only the three records of the parent.
- Fork, then each opens with `O_APPEND`: 84 bytes and six records again.

With `O_APPEND`, the kernel moves the offset to the end before each write. The man page says that the move and the write are one atomic step. Java opens a file this way with `FileOutputStream(file, true)`: the box of the next part shows the flag. Write one full record in one `write()` call, so that the move to the end covers the full record.

This also explains `(date; hostname) > out.txt`. The shell opens the file one time, and the two programs share one description, so the second line goes after the first.

`/proc/<pid>/fdinfo/<fd>` prints `pos` and `flags` of a description, and `share.c` reads its offsets there.

Next action: run the box, and write the size of the file that you expect for each mode."""


def tables(shared):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 130, 34, "parent fd 3", "sky", "cap")
        s.card(x + 180, y + 4, 130, 34, "child fd 3", "sky", "cap")
        if shared:
            s.card(x + 80, y + 70, 160, 44, "description", "acc", sub="offset 84")
            s.line(x + 80, y + 40, x + 124, y + 66, "ln", True)
            s.line(x + 240, y + 40, x + 196, y + 66, "ln", True)
            s.line(x + 160, y + 116, x + 160, y + 142, "ln", True)
            s.text(x + 160, y + 204, "file: 84 bytes, 6 records", "cap mute")
        else:
            s.card(x + 10, y + 70, 130, 44, "description", "lilac", sub="offset 42")
            s.card(x + 180, y + 70, 130, 44, "description", "lilac", sub="offset 42")
            s.line(x + 75, y + 40, x + 75, y + 66, "ln", True)
            s.line(x + 245, y + 40, x + 245, y + 66, "ln", True)
            s.line(x + 85, y + 116, x + 120, y + 142, "ln", True)
            s.line(x + 235, y + 116, x + 200, y + 142, "ln", True)
            s.text(x + 160, y + 204, "file: 42 bytes, 3 records", "cap mute")
        s.card(x + 80, y + 146, 160, 34, "inode auth.log", "stone", "cap")
    return draw


L1 = ("Two versions of share.c. Open, then fork: parent fd 3 and child fd 3 point at one description, the offset ends at "
      "84, and the file has 6 records. Fork, then open: each fd points at its own description at offset 42, and the file "
      "has 42 bytes and 3 records.")
V1 = [("Open, then fork", tables(True)), ("Fork, then open", tables(False))]
FIG1 = figure(
    "One open before fork shares one offset, and two opens after fork write over each other",
    "The three tables of `share.c` after the six writes. An arrow is a pointer of the kernel.",
    compare(L1, 214, *V1), compare(L1, 214, *V1, wide=False),
    "Output of `share.c` in the lab box on the test Mac. With `O_APPEND` on the two opens, the right side also ends with 84 bytes.")

TRY1 = box("gcc -O2 -o /tmp/share os/c/l10/share.c && /tmp/share /tmp/auth.log")

# ------------------------------------------------------------------ part 3
S2 = """If a disk stays full after you delete a big log, a running program still has the file open. Truncate the file through `/proc`, and the space comes back without a restart.

The unlink(2) man page gives the rule. When the last name goes and a process still has the file open, the file stays until the last fd closes. The program keeps writing into a file that no folder lists.

`LogHolder` writes 40 MB to `/dev/shm/auth.log` with `O_APPEND`, and keeps one line each second. `/dev/shm` is a small file system in memory, so `df` there shows only this file. In the lab box, after `rm`:

- `df -m /dev/shm` showed 41 MB used. `df` counts the blocks in use.
- `du -sm /dev/shm` showed 0. `du` adds up the files that names reach.
- `/proc/<pid>/fd/4` showed `/dev/shm/auth.log (deleted)`, and `lsof +L1` listed the file with `NLINK 0`.

The `/proc` entry also opens the file. `cp /proc/<pid>/fd/4 /tmp/recovered.log` copied 41943274 bytes back. Then `: > /proc/<pid>/fd/4` truncated the file to 0 bytes, and `df` showed 0 MB used while the program still ran.

Check the flags before you truncate. `fdinfo` showed `flags: 0402001`, and the `02000` in it is `O_APPEND`. So the next line goes to the new end, offset 0. A writer with no `O_APPEND` keeps its old offset, and its next write leaves a hole of 40 MB in front of it.

On a server, this is the disk that `df` calls 98 percent full while `du` finds much less. The lasting fix is in the rotation of logs. A logging library can rename the old file and open a new one. For a program that cannot open its log again, logrotate has the setting `copytruncate`: copy the file, then truncate it in place.

Next action: run the box, and write each `df` line that you expect before you read it."""


FIG2 = figure(
    "After rm, the blocks stay in use until the last open fd lets go",
    "The states of `auth.log` in the box, from left to right, with what `df` and `du` report.",
    flow("Flow in three stages: auth.log has a name and fd 4 is open. After rm it has no name but fd 4 is still open, so df "
         "shows 41 MB and du shows 0. After a truncate through /proc, df shows 0 MB while the program still runs.",
         [("Name and fd 4", "1 link, open", "lilac"),
          ("rm: no name, fd 4 open", ("df 41 MB, du 0 MB", "df 41 MB, du 0 MB"), "acc"),
          ("truncate via /proc", "df 0 MB, still open", "mint")]),
    flow("Flow in three stages: a name and an open fd; after rm no name, df 41 MB and du 0; after a truncate through /proc, df 0 MB.",
         [("Name and fd 4", "1 link, open", "lilac"),
          ("rm: no name, fd 4 open", "df 41 MB, du 0 MB", "acc"),
          ("truncate via /proc", "df 0 MB, still open", "mint")], wide=False),
    "The `df` and `du` lines of the box in the lab box on the test Mac.")

TRY2 = box("""
javac -d /tmp/out os/src/demo/java/sfz/os/l10/demo/LogHolder.java
java -cp /tmp/out sfz.os.l10.demo.LogHolder /dev/shm/auth.log 40 60 & pid=$!
sleep 3
rm /dev/shm/auth.log
df -m /dev/shm; du -sm /dev/shm
ls -l /proc/$pid/fd | grep deleted
lsof +L1
grep -E 'pos|flags' /proc/$pid/fdinfo/4
cp /proc/$pid/fd/4 /tmp/recovered.log; ls -l /tmp/recovered.log
: > /proc/$pid/fd/4
df -m /dev/shm
kill $pid
""", HOLDER)

# ------------------------------------------------------------------ part 4
S3 = """Watch the number of open fds of a service, and close each file and each connection where you open it. A process has a limit, and at the limit each new `open`, `socket` and `accept` fails.

Each fd holds kernel memory, so the kernel limits each fd table with `RLIMIT_NOFILE`. The shell sets it with `ulimit -n`. At the limit, `open` fails with `EMFILE`, and Java reports "Too many open files". Each network connection is an fd too, so a pool of 20 database connections holds 20.

The limit has two values. The kernel enforces the soft limit. A process can raise its soft limit up to the hard limit, and only a privileged process can raise the hard limit.

`FdLeak` opens `/etc/hostname` in a loop and never closes it, up to 5000 times. In the lab box:

1. Under `ulimit -S -n 256`, a soft limit only, it opened 5000 files with no error.
2. Under `ulimit -n 256`, soft and hard, open number 253 failed. The JVM started with 4 fds, so the table was full at 256.

Why did the soft limit stop nothing? `strace` showed the JVM read `{rlim_cur=256, rlim_max=1024*1024}` and set the soft limit to 1048576 before the code ran. The HotSpot flag `MaxFDLimit` does this, and `-XX:+PrintFlagsFinal` showed it `true` by default. So the hard limit decides for a JVM: 1048576 in the lab box.

A high limit does not fix a leak. It moves the failure to a later time. The machine also has a limit for all processes, `fs.file-max`, and the lab box read 812037.

To find a leak, count the fds of the process over time with `ls /proc/<pid>/fd | wc -l`. A count that grows with traffic and never falls is a leak. In Java, `try (...)` closes the resource at the end of the block, and in Kotlin `use {}` does.

Next action: run the box, and say which of the two runs fails before you read the output."""


def limit_panel(hard):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 34, "ulimit -n 256" if hard else "ulimit -S -n 256", "stone", "code")
        s.card(x + 40, y + 62, 240, 44, "JVM start", "sky", sub="soft = hard = 256" if hard else "soft = hard = 1048576")
        s.card(x + 40, y + 130, 240, 44, "open 253: EMFILE" if hard else "5000 opens: no error",
               "acc" if hard else "mint", sub="table full at 256" if hard else "5004 fds open")
        s.line(x + 160, y + 40, x + 160, y + 58, "ln", True)
        s.line(x + 160, y + 108, x + 160, y + 126, "ln", True)
    return draw


L3 = ("Two runs of FdLeak. With a soft limit of 256 only, the JVM raises its soft limit to the hard limit of 1048576, "
      "and 5000 opens work. With soft and hard limits of 256, open number 253 fails with EMFILE.")
V3 = [("Soft limit 256", limit_panel(False)), ("Soft and hard 256", limit_panel(True))]
FIG3 = figure(
    "The JVM lifts its soft limit, so only the hard limit stops a leak",
    "The same `FdLeak` under two limits, from the shell to the result.",
    compare(L3, 180, *V3), compare(L3, 180, *V3, wide=False),
    "`FdLeak` and `strace -e trace=prlimit64` in the lab box on the test Mac.")

TRY3 = box("""
javac -d /tmp/out os/src/demo/java/sfz/os/l10/demo/FdLeak.java
grep 'open files' /proc/self/limits
(ulimit -S -n 256; java -cp /tmp/out sfz.os.l10.demo.FdLeak)
(ulimit -n 256; java -cp /tmp/out sfz.os.l10.demo.FdLeak)
(ulimit -S -n 256; strace -f -e trace=prlimit64 java -version 2>&1 | grep NOFILE)
(ulimit -n 256; strace -f -o /tmp/leak.txt -e trace=openat java -cp /tmp/out sfz.os.l10.demo.FdLeak > /dev/null; grep -m1 EMFILE /tmp/leak.txt)
""", LEAK)

# ------------------------------------------------------------------ part 5
S4 = """After a power cut, ext4 is ready in seconds because it writes each change of its own structure to a journal first. The journal is the notebook of the file system: the same idea as the write-ahead log of a database.

One new block of a file changes three places on the disk. They are the data block, the block bitmap that marks the block as used, and the inode. The disk writes them one at a time. A power cut between two writes leaves a contradiction. An inode can point at a block that the bitmap calls free, and the next file then gets the same block.

The old fix was `fsck`: read each inode and each bitmap after a crash, and repair what disagrees. On a big disk, no program can start until that read is done.

A journal does this instead:

1. Write each changed block of one change to the journal area.
2. Write a commit record. Now the change counts.
3. Copy the blocks to their home places. This is the checkpoint.

After a crash, the mount replays each change that has a commit record and skips the change that has none.

By default, ext4 journals only metadata: inodes, bitmaps, directories. The ext4 docs describe the default `data=ordered`: the data goes to the main file system before its metadata is committed to the journal. So an inode never points at a block with old bytes of another file.

The privileged lab box built a 64 MB ext4 image with `ledger.csv`, its hard link and the symlink. `debugfs` showed the two names with inode 13, and inode 13 with `Links: 2`, `Size: 31` and one extent, `(0):2065`. `dumpe2fs` showed the journal as inode 8 with 4096k. The mounted image ran with `data=ordered` and `commit=5`.

Keep the rule of the lesson on fsync next to this one. The journal keeps the structure correct after a crash. Data that no program forced can still be missing.

Next action: run the box in the privileged lab box, and find inode 13 in the output."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: ext4 writes the new data to its home blocks first, then the changed metadata "
        "blocks to the journal, then a commit record, which makes the change count. Then it copies the metadata to its "
        "home places, the checkpoint. After a crash, it replays committed changes only.",
        [("ext4", "sky"), ("Journal", "butter"), (("Home blocks", "Home"), "lilac")],
        [("call", 0, 2, ("new data first", "data first")), ("call", 0, 1, ("inode, bitmap, entries", "metadata")),
         ("note", 1, "commit record", "acc", ("the change counts", "it counts")),
         ("call", 0, 2, ("checkpoint: copy home", "checkpoint")),
         ("note", 0, "after a crash", "stone", ("replay committed changes", "replay commits"))], wide=wide)


FIG4 = figure(
    "A change counts when its commit record is in the journal",
    "The order of one change in ext4 with `data=ordered`, from the top to the bottom.",
    fig4(True), fig4(False),
    "From the ext4 docs (`data=ordered`, `commit=5`). The privileged lab box showed the journal as inode 8, 4096k.")

TRY4 = box("""
mkdir -p /tmp/src && cd /tmp/src
echo 'auth-7731,4111,120.00,approved' > ledger.csv
ln ledger.csv ledger-2026.csv; ln -s ledger.csv latest.csv
cd /tmp; truncate -s 64M disk.img; mkfs.ext4 -q -F -d /tmp/src disk.img
debugfs -R 'ls -l /' disk.img 2>/dev/null
debugfs -R 'stat ledger.csv' disk.img 2>/dev/null | grep -E 'Inode:|Links|Size:|EXTENTS' -A1 | grep -v -E '^--|Fragment|ctime|Generation'
dumpe2fs -h disk.img 2>/dev/null | grep -E 'Journal (inode|size)|Total journal size'
mkdir -p /mnt/ledger && mount -o loop disk.img /mnt/ledger
cat /proc/fs/ext4/loop*/options | grep -E 'data=|commit='
umount /mnt/ledger
""", title="in the privileged lab box")

# ------------------------------------------------------------------ the record
L = {
 "id": "os-10",
 "format": 2,
 "title": "File systems: inodes, links and file descriptors",
 "minutes": 60,
 "goal": "By the end, you can say what a name, an inode and a file descriptor are. You can find and free a deleted file that a program still holds, and stop two writers from overwriting each other.",
 "before": [
  {"id": "os-02", "idea": "`fork` makes a copy of a process, and `exec` makes a process run a different program."},
  {"id": "os-09", "idea": "To replace a file safely, write a copy, force it, rename it over the old name, and force the folder."}
 ],
 "warmup": {
  "q": "A program writes 40 MB to a log and keeps it open. Somebody runs `rm` on the log. What does `df` show for that file system right after?",
  "options": ["0 MB used, because the file is gone",
              "41 MB used, until the program closes the file",
              "0 MB after the next write of the program fails",
              "41 MB used, until a repair tool runs"],
  "answer": 1,
  "why": "In the lab box, `df` showed 41 MB used and `du` showed 0. `rm` removed the only name, but the open fd still points at the inode, so the kernel keeps the blocks. The program gets no error. A truncate through `/proc` freed the space while the program still ran."
 },
 "sections": [
  {"h": "Names and inodes: a file's name only points to it", "body": S0, "figure": FIG0,
   "refs": [{"title": "inode(7), Linux manual page", "url": "https://man7.org/linux/man-pages/man7/inode.7.html", "kind": "docs"},
            {"title": "unlink(2), Linux manual page", "url": MAN + "unlink.2.html", "kind": "docs"}],
   "try": {"title": "Two names, one inode", "minutes": 4,
    "steps": ["From the `labs` folder, start the lab box: `" + BOX + "`.",
              "Read the box. It makes a hard link and a symlink, deletes the first name, and traces the calls of `ln`, `mv` and `rm`.",
              "Write what each `cat` prints and the link count after `rm`.",
              "Run the box."],
    "code": TRY0,
    "expect": "On the test Mac (your inode numbers differ):\n\n```text\nledger.csv: inode 1717163, 2 links, 31 bytes, regular file\nledger-2026.csv: inode 1717163, 2 links, 31 bytes, regular file\nlatest.csv: inode 1717164, 1 links, 10 bytes, symbolic link\nauth-7731,4111,120.00,approved\ncat: latest.csv: No such file or directory\nledger-2026.csv: inode 1717163, 1 links\n[pid    19] linkat(AT_FDCWD, \"ledger-2026.csv\", AT_FDCWD, \"b.csv\", 0) = 0\n[pid    20] symlinkat(\"b.csv\", AT_FDCWD, \"c.csv\") = 0\n[pid    21] renameat2(AT_FDCWD, \"b.csv\", AT_FDCWD, \"d.csv\", RENAME_NOREPLACE) = 0\n[pid    22] unlinkat(AT_FDCWD, \"d.csv\", 0) = 0\n[pid    22] unlinkat(AT_FDCWD, \"c.csv\", 0) = 0\n```\n\nThe hard link has the inode of the first name. After `rm`, the count is 1 and the data is still there. The symlink fails, because its path is gone. `linkat`, `symlinkat`, `renameat2` and `unlinkat` change entries, and none of them touches the data."}},
  {"h": "Two programs, one file: where the write position lives", "body": S1, "figure": FIG1,
   "refs": [{"title": "open(2), Linux manual page", "url": MAN + "open.2.html", "kind": "docs"}],
   "try": {"title": "One offset or two", "minutes": 3,
    "steps": ["Read `os/c/l10/share.c`. Mode 1 opens before `fork`, mode 2 after, and mode 3 after with `O_APPEND`.",
              "Write the size of the file and the offset of the parent before it writes, for each mode.",
              "Run the box in the lab box."],
    "code": TRY1,
    "expect": "On the test Mac:\n\n```text\n1. open, then fork (one shared description)\n   child wrote 3 records, its offset is now 42\n   parent's offset before it writes: 42\n   parent wrote 3 records, its offset is now 84\n   file: 84 bytes\n...\n2. fork, then each process opens the file\n   child wrote 3 records, its offset is now 42\n   parent's offset before it writes: 0\n   parent wrote 3 records, its offset is now 42\n   file: 42 bytes\n     parent auth 1\n     parent auth 2\n     parent auth 3\n3. fork, then each opens it with O_APPEND\n   child wrote 3 records, its offset is now 42\n   parent's offset before it writes: 0\n   parent wrote 3 records, its offset is now 84\n   file: 84 bytes\n...\n```\n\nIn mode 1, the parent is at 42 before its first byte, because the child moved the shared offset. In mode 2, the parent starts at 0 and writes over the child. In mode 3, `O_APPEND` sends each write to the end, and modes 1 and 3 list all six records."}},
  {"h": "Deleting a file that a program still has open", "body": S2, "figure": FIG2,
   "refs": [{"title": "unlink(2), Linux manual page", "url": MAN + "unlink.2.html", "kind": "docs"},
            {"title": "proc_pid_fd(5), Linux manual page", "url": "https://man7.org/linux/man-pages/man5/proc_pid_fd.5.html", "kind": "docs"}],
   "try": {"title": "Delete a log that a JVM still holds", "minutes": 4,
    "steps": ["Read `LogHolder.java`. It opens `/dev/shm/auth.log` in append mode, writes 40 MB, and logs one line each second.",
              "Read the box. It deletes the file, looks at it from `df`, `du`, `/proc` and `lsof`, then copies and truncates it.",
              "Write each `df` line that you expect, then run the box in the lab box."],
    "code": TRY2,
    "expect": "On the test Mac (the pid and the device differ):\n\n```text\npid 60 wrote 40 MB to /dev/shm/auth.log and keeps it open\nFilesystem     1M-blocks  Used Available Use% Mounted on\nshm                   64    41        24  63% /dev/shm\n0\t/dev/shm\nl-wx------ 1 root root 64 Dec 20 03:13 4 -> /dev/shm/auth.log (deleted)\nCOMMAND PID USER   FD   TYPE DEVICE SIZE/OFF NLINK NODE NAME\njava     60 root    4w   REG   0,83 41943274     0    2 /dev/shm/auth.log (deleted)\npos:\t41943274\nflags:\t0402001\n-rw-r--r-- 1 root root 41943274 Dec 20 03:13 /tmp/recovered.log\nFilesystem     1M-blocks  Used Available Use% Mounted on\nshm                   64     0        64   0% /dev/shm\n```\n\nAfter `rm`, `df` counts 41 MB and `du` finds nothing. `lsof` lists the file with `NLINK 0`. The copy gets each byte back, and the truncate frees the blocks while the JVM still runs."}},
  {"h": "Too many open files: every file and connection uses a descriptor", "body": S3, "figure": FIG3,
   "refs": [{"title": "getrlimit(2), Linux manual page", "url": MAN + "getrlimit.2.html", "kind": "docs"}],
   "try": {"title": "Run out of descriptors", "minutes": 3,
    "steps": ["Read `FdLeak.java`. It opens `/etc/hostname` in a loop with no close, and stops at 5000.",
              "Read the box. It runs `FdLeak` under a soft limit of 256, then under soft and hard limits of 256.",
              "Write which run fails, then run the box in the lab box."],
    "code": TRY3,
    "expect": "On the test Mac (the thread ids differ):\n\n```text\nMax open files            1048576              1048576              files     \nopen file descriptors at start: 4\nopened 5000 files without an error; open file descriptors: 5004\nopen file descriptors at start: 4\nopen number 253 failed: java.io.FileNotFoundException: /etc/hostname (Too many open files)\nopen file descriptors when it failed: 256\n[pid   171] prlimit64(0, RLIMIT_NOFILE, NULL, {rlim_cur=256, rlim_max=1024*1024}) = 0\n[pid   171] prlimit64(0, RLIMIT_NOFILE, {rlim_cur=1024*1024, rlim_max=1024*1024}, NULL) = 0\n195   openat(AT_FDCWD, \"/etc/hostname\", O_RDONLY) = -1 EMFILE (Too many open files)\n```\n\nBefore your code runs, the JVM sets its soft limit to the hard limit. So the first run opens 5000 files. With the hard limit at 256, the kernel returns `EMFILE` at the 253rd open."}},
  {"h": "Surviving a power cut: how a journal keeps the disk consistent", "body": S4, "figure": FIG4,
   "refs": [{"title": "Linux kernel docs: ext4 (data modes, commit)", "url": KDOC + "admin-guide/ext4.html", "kind": "docs"},
            {"title": "OSTEP chapter 42: Crash Consistency: FSCK and Journaling", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/file-journaling.pdf", "kind": "read"}],
   "try": {"title": "Read an inode and the journal off a disk image", "minutes": 4,
    "steps": ["From the `labs` folder, start the privileged box, which can mount an image: `docker compose -f env/labbox.yml run --rm box-priv`.",
              "Read the box. It builds a 64 MB ext4 image, reads it with `debugfs` and `dumpe2fs`, and mounts it.",
              "Write the inode number that you expect for the two names, then run the box."],
    "code": TRY4,
    "expect": "On the test Mac (the dates differ):\n\n```text\n      2   40755 (2)      0      0    4096 20-Dec-2026 03:14 .\n      2   40755 (2)      0      0    4096 20-Dec-2026 03:14 ..\n     11   40700 (2)      0      0   16384 20-Dec-2026 03:14 lost+found\n     12  120777 (7)      0      0      10 20-Dec-2026 03:14 latest.csv\n     13  100644 (1)      0      0      31 20-Dec-2026 03:14 ledger-2026.csv\n     13  100644 (1)      0      0      31 20-Dec-2026 03:14 ledger.csv\n\nInode: 13   Type: regular    Mode:  0644   Flags: 0x80000\nUser:     0   Group:     0   Project:     0   Size: 31\nFile ACL: 0\nLinks: 2   Blockcount: 8\nEXTENTS:\n(0):2065\nJournal inode:            8\nTotal journal size:       4096k\ncommit=5\ndata=ordered\n```\n\nThe two names have inode 13. Inode 13 holds the size, the link count and one extent, and no name. Inode 8 is the journal."}}
 ],
 "analogy": "A library catalogue. Each book has a number, and a catalogue card says \"this title, book 13\". The book is the inode, a card is a directory entry, and a second card for the same book is a hard link. A card that says \"see under Ledger\" is a symlink. A book that a reader borrowed stays in the building after each card is thrown away: that is an open fd on a deleted file. The picture breaks at the folders: a library has one flat catalogue, and a folder can hold folders.",
 "in_your_world": "You meet this when `df` and `du` disagree on a log volume: run `lsof +L1`. You meet it when a service fails with \"Too many open files\" under load: count `ls /proc/<pid>/fd | wc -l` over time. You meet it when two workers append to one file and lines go missing: open it with `O_APPEND`, one record for each write.",
 "mistake": "The usual mistake is to delete a big log to free space while the program still writes it. The space does not come back, and nobody can see the file by name. Truncate the file in place with `: > app.log`. If the name is already gone, find the fd with `lsof +L1` and truncate `/proc/<pid>/fd/<n>`.",
 "compare": {
  "title": "Hard link against symbolic link",
  "head": ["", "Hard link", "Symbolic link"],
  "rows": [["What it holds", "An inode number", "A path, in an inode of its own"],
           ["After `rm` of the first name", "Still opens the data", "Fails: `No such file or directory`"],
           ["Across file systems", "No", "Yes"],
           ["To a directory", "Refused by Linux", "Allowed"],
           ["In the box", "Same inode, 2 links", "Own inode, 10 bytes"]],
  "note": "A hard link is a second name for one inode. A symlink is a small file that holds a path, and the kernel looks up that path each time."
 },
 "worked": {
  "title": "Find what holds a deleted file and free the space",
  "steps": [
   {"say": "Start from the symptom. `df` counts blocks in use, and `du` adds up what names reach. The gap is blocks that no name reaches: here 41 MB.", "lang": "bash",
    "code": "df -m /dev/shm\n# shm                   64    41        24  63% /dev/shm\ndu -sm /dev/shm\n# 0\t/dev/shm"},
   {"say": "Find the program. `lsof +L1` lists open files with fewer than 1 link.", "lang": "bash",
    "code": "lsof +L1\n# java     60 root    4w   REG   0,83 41943274     0    2 /dev/shm/auth.log (deleted)"},
   {"say": "Check the flags before you truncate. They are octal: `01` is write only and `02000` is `O_APPEND`. With `O_APPEND`, the next line goes to the new end.", "lang": "bash",
    "code": "grep -E 'pos|flags' /proc/60/fdinfo/4\n# pos:\t41943274\n# flags:\t0402001"},
   {"say": "Copy the file if you need it, then truncate through `/proc`. The blocks are free at once, and the program keeps logging.", "lang": "bash",
    "code": "cp /proc/60/fd/4 /tmp/recovered.log\n: > /proc/60/fd/4\ndf -m /dev/shm\n# shm                   64     0        64   0% /dev/shm"}
  ]
 },
 "lab": {
  "title": "Build a file system with inodes, links and shared offsets",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l10/FileSystem.kt", "labs/os/src/test/resources/sfz/os/l10/share.txt",
            "labs/os/src/test/resources/sfz/os/l10/deleted-log.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 tests failed.",
   "Read `FileSystem.kt`: `Inode`, `OpenFile` (the description) and `Proc` (a process and its fd table).",
   "Write `link` and `unlink`. A name is an entry in the `entries` map of a directory, and the inode counts `links`.",
   "Write `open` and `close`. `open` refuses with `EMFILE` at the limit and takes the lowest free fd.",
   "Write `write` and `fork`. Three tests replay the three modes of `share.c` against its real output."
  ],
  "hints": [
   "`fork` puts the same `OpenFile` object in the table of the child and adds 1 to its `refs`. A copy of the object gives the child its own offset.",
   "In `write`, handle `APPEND` first: set the offset to `data.length`, then write. `StringBuilder.replace(start, end, text)` writes over the text and grows it.",
   "Lower `inode.openFiles` only when the `refs` of a description reach 0, and then call `release`. That keeps a deleted file alive while a process holds it."
  ],
  "done_when": "All 11 tests in `FileSystemTest` pass."
 },
 "drill": {
  "title": "Draw the tables after a fork and a second open",
  "minutes": 4,
  "prompt": "A process opens `ledger.csv` as fd 3 and forks. The child opens it again as fd 4. The child writes 10 bytes to fd 3 and 5 bytes to fd 4. Then the parent writes 7 bytes to fd 3. No open uses `O_APPEND`. Write the descriptions with their fds, each final offset and the size of the file.",
  "answer": {"lang": "text", "src": "descriptions: 2\n  D1 (the open of the parent, before fork): parent fd 3, child fd 3   refs 2\n  D2 (the second open of the child):        child fd 4                 refs 1\n\nchild writes 10 bytes on fd 3  -> D1 offset 0 -> 10\nchild writes  5 bytes on fd 4  -> D2 offset 0 -> 5   (over bytes 0-4)\nparent writes 7 bytes on fd 3  -> D1 offset 10 -> 17\n\nend: D1 offset 17, D2 offset 5, file size 17\none inode, link count 1, open descriptions 2"}
 },
 "recap": [
  "A file is its inode, a name is a directory entry that points at it, and `rm` removes one entry.",
  "One `open()` makes one description with one offset, `fork` shares it, and `O_APPEND` keeps two writers apart.",
  "A deleted file stays on the disk while a program holds it open, and a truncate through `/proc` frees it.",
  "Each file and each connection uses an fd, and the JVM lifts its soft limit, so only the hard limit stops a leak.",
  "The journal writes each change of metadata with a commit record first, so the mount replays it after a crash."
 ],
 "quiz": [
  {"q": "A shell runs `(date; hostname) > out.txt`. Why does the file get both lines, and `hostname` does not write over `date`?",
   "options": ["The shell opens `out.txt` with `O_APPEND`",
               "The two programs get an fd 1 with one shared description and offset",
               "The kernel always writes at the end of a shared file",
               "The shell collects the two outputs and writes them at the end"],
   "answer": 1, "from": "os-02",
   "why": "The shell opens the file one time, and each program gets fd 1 through `fork` and `exec`. The two fds point at one description, so the second program starts where the first stopped. `>` opens with `O_TRUNC`, not `O_APPEND`; `>>` appends."},
  {"q": "`df` says that `/var` is 98 percent full of 100 GB, but `du -sh /var` adds up to 30 GB. What is the first command to run?",
   "options": ["`fsck`, because the file system is damaged",
               "`lsof +L1`, because deleted files are still open",
               "`dumpe2fs`, because the journal grew",
               "`ls -l`, because `du` skips big files"],
   "answer": 1,
   "why": "`df` counts blocks in use, and `du` counts what names reach. A large gap is blocks that no name reaches, which are deleted files that a program still holds. `lsof +L1` lists them, and a truncate through `/proc/<pid>/fd/<n>` frees the space."},
  {"q": "`/data` holds `rates.csv`, a hard link `rates-backup.csv`, and a symlink `rates-latest.csv` to `rates.csv`. A job runs `mv rates.csv archive/` on the same file system. Which names still open the data?",
   "options": ["`archive/rates.csv` and `rates-backup.csv`",
               "All three names",
               "Only `archive/rates.csv`",
               "`archive/rates.csv` and `rates-latest.csv`"],
   "answer": 0,
   "why": "On one file system, `mv` is a rename: it moves an entry and keeps the inode. The hard link holds the inode number, so it works. The symlink holds the path `rates.csv`, and that name is gone from `/data`."},
  {"q": "A team starts a Java service under `ulimit -S -n 1024`. The service leaks fds, but it fails with \"Too many open files\" only after about one million. Why?",
   "options": ["The kernel ignores a soft limit",
               "The JVM raises its soft limit to the hard limit at start",
               "Each Java stream uses 1000 kernel fds",
               "Network connections do not count as fds"],
   "answer": 1,
   "why": "In the lab box, `strace` showed the JVM read `{rlim_cur=256, rlim_max=1024*1024}` and set the soft limit to the hard limit. The flag `MaxFDLimit` is on by default. So the leak runs to the hard limit, 1048576 in the lab box."},
  {"q": "A program appends records with `write()` and no `fsync`. The power fails two seconds later. ext4 runs with `data=ordered`, and after the restart it is ready with no `fsck`. What can you expect?",
   "options": ["The file is as the last `write()` left it",
               "The file system needs a full `fsck` before use",
               "The structure is correct, but the last records can be missing",
               "The journal discards each file that was open"],
   "answer": 2, "from": "os-09",
   "why": "The journal replays the committed metadata, so the structure is correct. It journals no data, and new data can wait in the page cache until writeback. Records that only reached the page cache are gone. Only `fsync` makes data durable."}
 ],
 "terms": [
  {"term": "Inode", "plain": "The record of a file: type, size, owner, permissions, times, link count and blocks. It has a number and no name."},
  {"term": "Directory entry", "plain": "A name and an inode number in a directory."},
  {"term": "Hard link", "plain": "A second directory entry for the same inode."},
  {"term": "Symbolic link", "plain": "An inode whose content is a path, which the kernel looks up each time."},
  {"term": "File descriptor (fd)", "plain": "A small number in the fd table of a process that points at an open file description."},
  {"term": "Open file description", "plain": "The record that one open() makes: the offset and the flags, and a pointer to the inode."},
  {"term": "O_APPEND", "plain": "A flag of open(): the kernel moves the offset to the end before each write, in one step with the write."},
  {"term": "Journal", "plain": "A log where the file system writes a change with a commit record before it changes the home blocks."}
 ],
 "explain_back": {
  "prompt": "A teammate deleted the 20 GB log of the payments program, and the disk stayed full until the program restarted that night. Explain why, and say what to do next time.",
  "answer": "A file is an inode, and its name is an entry in a directory that points at it. `rm` removed the entry, and the link count fell to 0. But the kernel frees the inode only when no program has the file open. The program still had an fd that pointed at a description, which pointed at the inode. So the 20 GB stayed in use, and the program wrote into a file with no name. The restart closed the fd, and then the space came back. Next time, truncate the file with `: > app.log`. If the name is already gone, find the fd with `lsof +L1` and truncate `/proc/<pid>/fd/<n>`. Check that the program opened the log with `O_APPEND`, so that its next line goes to the new end."
 },
 "deeper": {
  "minutes": 10,
  "body": "A file system can run out of inodes before it runs out of space. ext4 makes a fixed number of inodes when `mkfs` builds it. So a disk of many tiny files can refuse new files with `ENOSPC` while `df -h` shows free blocks. `df -i` shows the use of inodes.\n\nThe rule that keeps a deleted file alive can work for you. A program can create a temporary file, open it and `unlink` it at once. Nobody else can open it by name, and the kernel frees it when the program closes it, also after a crash. Linux also has `O_TMPFILE`, which makes an inode with no name. You can give it a name later with `linkat`: another way to publish a complete file in one step.\n\nThe mount option `data=journal` puts the file data through the journal too, so each block is written two times. The ext4 docs list it with `data=ordered` and `data=writeback`."
 },
 "sources": [
  {"title": "OSTEP chapter 39: Files and Directories", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/file-intro.pdf"},
  {"title": "OSTEP chapter 42: Crash Consistency: FSCK and Journaling", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/file-journaling.pdf"},
  {"title": "open(2), Linux manual page", "url": MAN + "open.2.html"},
  {"title": "unlink(2), Linux manual page", "url": MAN + "unlink.2.html"},
  {"title": "Linux kernel docs: ext4 General Information", "url": KDOC + "admin-guide/ext4.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/os10_stage.py)
from os10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/os-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
