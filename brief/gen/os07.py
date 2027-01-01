"""Lesson os-07, the page of the film "Promises of memory" (brief/FILM.md). Run: python3 brief/gen/os07.py

The running example is the one of the film: a night job (Poster.java) in a container with 1,024 MB, and the small C programs cow.c and promise.c.
Each output is from a run on Linux, 31 December 2026 (brief/runs/os-07), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import os07_figs as F
from os07_parts import ANALOGY, sections
from os07_stage import STAGE

MAN = "https://man7.org/linux/man-pages/"
lab = "labs/os/src"
OVERCOMMIT = "https://docs.kernel.org/mm/overcommit-accounting.html"
OOMADJ = MAN + "man5/proc_pid_oom_score_adj.5.html"
CGROUP2 = "https://docs.kernel.org/admin-guide/cgroup-v2.html"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


TRIES = {
 "night": {"title": "Run the test, then the night", "minutes": 5,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on.", "Run the box. It runs the job two times in a container of 1 GB.", "Compare the last lines and the two answers of `docker inspect`."],
  "code": sh("terminal", """
docker image inspect sfz-labbox:1 > /dev/null || docker compose -f env/labbox.yml build box
D=os/src/demo/java/sfz/os/l07/demo
job() { docker rm -f photos > /dev/null 2>&1; docker run --name photos --memory $1 --memory-swap $1 -v "$PWD":/labs -w /labs sfz-labbox:1 "${@:2}" 2>&1 | tail -n 6; echo; docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' photos; }

job 1g java -Xmx800m $D/Poster.java 10
job 1g java -Xmx800m $D/Poster.java 2400
"""),
  "expect": "```text\nresizing photo 10\nposter is ready: 10 photos\n\n0 false\nresizing photo 1692\nresizing photo 1693\nresizing photo \n137 true\n```\n\nThe last lines of each run. The test is ready, and the night ends in the middle of a line. Your last number can be different."},
 "cow": {"title": "Copy 512 MB with fork", "minutes": 4,
  "steps": ["`box` runs commands in a new container.", "Write down how much memory of its own the copy has after `fork`.", "Run the box. The 4 means: write into each fourth page."],
  "code": sh("terminal", """
box() { docker run --rm --memory "${2:-2g}" --memory-swap "${2:-2g}" -v "$PWD":/labs -w /labs sfz-labbox:1 bash -c "$1"; }
box "gcc -O2 -o /tmp/cow os/c/l07/cow.c; /tmp/cow 512 4"
"""),
  "expect": "```text\ncopying 512 MB with memcpy: 194 ms\nparent before fork     Rss  513 MB  Pss  512 MB  Shared    0 MB  Private  512 MB\nfork returned in the child after 4.0 ms\nchild after fork       Rss  513 MB  Pss  256 MB  Shared  512 MB  Private    0 MB\nchild wrote to 32768 of 131072 pages: 32768 page faults in 66 ms (2.02 us each)\nchild after writes     Rss  513 MB  Pss  320 MB  Shared  384 MB  Private  128 MB\nparent after child exit Rss  513 MB  Pss  512 MB  Shared    0 MB  Private  512 MB\n```\n\nYour times are different. On the test Mac, `memcpy` took 24 to 28 ms, and `fork` about 1 ms."},
 "map": {"title": "Map a file, and write two letters", "minutes": 4,
  "steps": ["Read `MapFile.java`. It writes `S` through a shared map, and `P` through a private one.", "Guess which letters are in the file at the end.", "Run the box. The program deletes its file in `/tmp`."],
  "code": sh("terminal", """
box "java $D/MapFile.java"
"""),
  "expect": "```text\nbefore map     RssAnon   77 MB   RssFile   33 MB\nafter map      RssAnon   77 MB   RssFile   33 MB\nafter reading  RssAnon   77 MB   RssFile  289 MB\nmaps: 7ff9dc000000-7ff9ec000000 r--s 00000000 00:2b 804562                     /tmp/ledger.dat\nfile bytes 0-1: 'S' 0   private mapping sees 'S' 'P'\n```\n\nThe map costs nothing, and the reads bring in 256 MB. Only `S` is in the file."},
 "promise": {"title": "Ask for 12 GB two times", "minutes": 3,
  "steps": ["`promise.c` asks for memory. With 0 as the second number, it touches nothing.", "Run the box. The first program keeps its promise for six seconds.", "Compare `Committed_AS` with `MemTotal`."],
  "code": sh("terminal", """
box "gcc -O2 -o /tmp/p os/c/l07/promise.c; /tmp/p 12 0 6 & sleep 3; /tmp/p 12 0; wait; /tmp/p 100 0"
"""),
  "expect": "```text\nafter mmap       CommitLimit   8043 MB   Committed_AS   13660 MB   MemTotal 16087 MB\nafter mmap       CommitLimit   8043 MB   Committed_AS   25948 MB   MemTotal 16087 MB\nmmap: Cannot allocate memory\n```\n\nThese are the important lines. The last one comes only with the setting 0 or 2. With 1, as in the Docker machine of the test Mac, even 100 GB gets an address. With less memory than 12 GB, ask for less."},
 "leave": {"title": "Fill a container, alone and with a neighbour", "minutes": 4,
  "steps": ["The first line fills a container of 256 MB alone.", "In the second line, the large program touches 160 MB and sleeps. The small one comes later.", "Guess which one gets the signal 9. Then run the box."],
  "code": sh("terminal", """
box "gcc -O2 -o /tmp/p os/c/l07/promise.c; /tmp/p 4 1024; echo status \\$?" 256m
box "gcc -O2 -o /tmp/p os/c/l07/promise.c; /tmp/p 1 160 20 > /dev/null & sleep 4; /tmp/p 1 128; echo small: status \\$?; wait \\$!; echo large: status \\$?" 256m
"""),
  "expect": "```text\ntouched   64 MB, RSS   65 MB\ntouched  128 MB, RSS  129 MB\ntouched  192 MB, RSS  193 MB\nstatus 137\ntouched   64 MB, RSS   65 MB\ntouched  128 MB, RSS  129 MB\nsmall: status 0\nlarge: status 137\n```\n\nThe important lines. Bash also writes a line with the word `Killed`. The large program asked for nothing in that moment."},
 "hog": {"title": "Let Java stop, then let the kernel stop", "minutes": 3,
  "steps": ["Write down for each line who stops the program.", "Run the box, and compare the two last lines of each run."],
  "code": sh("terminal", """
job 256m java $D/Hog.java
job 256m java -Xmx1g $D/Hog.java
"""),
  "expect": "```text\nException in thread \"main\" java.lang.OutOfMemoryError: Java heap space\n\n1 false\nholding 128 MB\nholding 160 MB\n\n137 true\n```\n\nThe important lines. In the first run, the box can show only the end of the error, with lines that start with `at`."},
 "cure": {"title": "Measure the night, and give it room", "minutes": 5,
  "steps": ["With `watch`, the job prints its memory in place of the log.", "Run the box, and compare `heap in use` with `full process` in each line.", "Look at a container of your own with the last line. Use its name."],
  "code": sh("terminal", """
job 1g java -Xmx800m $D/Poster.java 2400 watch
job 1536m java -Xmx800m $D/Poster.java 2400 watch
docker rm photos
# docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' my-container
"""),
  "expect": "```text\nphoto 1600   heap in use 325 of 773 MB   full process  759 MB\nphoto 2000   heap in use 449 of 773 MB   full process  879 MB\n\n137 true\nphoto 2400   heap in use 544 of 773 MB   full process 1095 MB\nposter is ready: 2400 photos\n\n0 false\n```\n\nThe last lines of each run. Java shows 773 MB for `-Xmx800m`, because one part of the heap always stays empty."},
}
REFS = {
 "inspect": [{"title": "Docker docs: docker container inspect", "url": "https://docs.docker.com/reference/cli/docker/container/inspect/", "kind": "docs"}],
 "smaps": [{"title": "proc_pid_smaps(5), Linux manual page", "url": MAN + "man5/proc_pid_smaps.5.html", "kind": "docs"}, {"title": "fork(2), Linux manual page", "url": MAN + "man2/fork.2.html", "kind": "docs"}],
 "mmap": [{"title": "mmap(2), Linux manual page", "url": MAN + "man2/mmap.2.html", "kind": "docs"}],
 "over": [{"title": "Overcommit accounting (kernel documentation)", "url": OVERCOMMIT, "kind": "docs"}],
 "oom": [{"title": "proc_pid_oom_score_adj(5), Linux manual page", "url": OOMADJ, "kind": "docs"}, {"title": "Control Group v2: memory (kernel documentation)", "url": CGROUP2, "kind": "docs"}],
 "java": [{"title": "The java command: -Xmx and other options", "url": "https://docs.oracle.com/en/java/javase/21/docs/specs/man/java.html", "kind": "docs"}],
 "docker": [{"title": "Docker docs: limits for memory", "url": "https://docs.docker.com/engine/containers/resource_constraints/", "kind": "docs"}],
}
FIGS = {"cow": F.COW, "maps": F.MAPS, "promise": F.PROMISE, "kill": F.KILL, "sum": F.SUM}

L = {
 "id": "os-07",
 "format": 2,
 "title": "Copy-on-write, mmap and the OOM killer",
 "film": "os-07",
 "terminal": {"dir": "labs"},
 "minutes": 65,
 "lead": "A night job is gone with no error. Its log stops in the middle of a line, and only the number 137 is left. The kernel promised more memory than the container had.",
 "goal": "By the end, you can read the status 137, and explain why `fork` needs only some milliseconds for a program with 512 MB. You can also say who must leave when the memory is full, and calculate the memory of a container.",
 "before": [
  {"id": "os-02", "idea": "`fork` copies a process, and a status over 128 means that a signal ended it. 9 is `KILL`."},
  {"id": "os-06", "idea": "A request for memory gives addresses. The kernel gives a page of 4 KB at the first touch."}
 ],
 "warmup": {
  "q": "A Java program in a container of 1,024 MB has `-Xmx800m`. Its heap graph never goes over 450 MB. Can the program still end because its memory is full?",
  "options": ["No, the heap has enough room", "No, Java writes an `OutOfMemoryError` first", "Yes, because memory outside the heap counts for the container", "Yes, because `-Xmx` is too small"],
  "answer": 2,
  "why": "The container counts each touched page of the process. The heap is only one part of it. In the film, 449 MB of the heap were in use, and the full process had 879 MB. Some photos later, the kernel ended it with 137."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet this in each container with a memory limit. In Kubernetes, `kubectl describe pod` shows the last state with the reason `OOMKilled` and the exit code 137. Compare the limit with the memory of the full process under real load, and not with the graph of the heap. Redis and PostgreSQL use `fork`, so their memory can look larger than it is. Add PSS, and not RSS.",
 "mistake": "The usual mistake is to answer a 137 with a larger `-Xmx`, or to set the heap as large as the container. Then the heap can take more, and the container is full even earlier. Java also needs classes, compiled code, stacks and direct buffers outside the heap. Measure the full process with the real work, and make the container larger than this number.",
 "compare": {
  "title": "One program, two heap limits, in a container of 256 MB",
  "a": {"label": "Heap 121 MB: Java stops", "lang": "text", "title": "java Hog.java",
        "src": "holding 32 MB\nholding 64 MB\nholding 96 MB\nException in thread \"main\" java.lang.OutOfMemoryError: Java heap space\n\tat sfz.os.l07.demo.Hog.main(Hog.java:15)\n\n1 false\n"},
  "b": {"label": "Heap to 989 MB: the kernel stops it", "lang": "text", "title": "java -Xmx1g Hog.java",
        "src": "holding 32 MB\nholding 64 MB\nholding 96 MB\nholding 128 MB\nholding 160 MB\n\n137 true\n"},
  "note": "The last line is the answer of `docker inspect`: the status, and the field `OOMKilled`. Only the left side tells you the line of code."
 },
 "worked": {
  "title": "Why was the poster job gone?",
  "steps": [
   {"say": "Look at the status first. 137 is 128 + 9, and `true` says that the kernel ended a program because of the memory limit.", "lang": "text",
    "code": "$ docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' photos\n137 true"},
   {"say": "Compare the heap with the full process. The heap has room, but the process is near the limit of 1,024 MB.", "lang": "text",
    "code": "photo 1600   heap in use 325 of 773 MB   full process  759 MB\nphoto 2000   heap in use 449 of 773 MB   full process  879 MB"},
   {"say": "Measure the whole night in a larger container, and take the sum apart. Each of the 2,400 photos has 128 KB on the poster, which is 300 MB.", "lang": "text",
    "code": "heap in use      544 MB\nposter           300 MB   (2400 x 128 KB)\nthe rest         251 MB   (1095 - 544 - 300)\nfull process    1095 MB   >  1024 MB"},
   {"say": "Give the container more than the full need, and run the night again.", "lang": "text",
    "code": "$ docker run --memory 1536m ... java -Xmx800m .../Poster.java 2400\nposter is ready: 2400 photos\n$ docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' photos\n0 false"}
  ]
 },
 "lab": {
  "title": "Build a copy-on-write memory model with an OOM killer",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/os/l07/CopyOnWrite.kt", f"{lab}/test/resources/sfz/os/l07/cow-512m.txt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 failed. `cow-512m.txt` is a real run of `cow.c` that one test replays.",
   "Write `fork`: the child gets a read-only entry on the same frame for each page of the parent.",
   "Write `write`, the decisions of the fault handler: `ZERO_FILL`, `NONE`, `REUSE` or `COPY`. Return `KILLED` when `frameFor` gives null.",
   "Write `smaps` and `oomVictim`.",
   "Run the tests again: all 9 pass. Read the last test: a snapshot child whose parent rewrites each page."
  ],
  "hints": [
   "In `fork`, set `pte.writable = false` on the entry of the parent before you make `Pte(pte.frame, writable = false)` for the child, and call `ram.share` on the frame.",
   "In the `COPY` case, release the old frame only after you have the new one. If `frameFor` returns null, the old frame still belongs to this entry.",
   "PSS is the sum of `1.0 / ram.refCount(frame)`. Badness is `rss + oomScoreAdj * ram.limit / 1000`; use `>=`, so a newer process wins a tie."
  ],
  "done_when": "All 9 tests in `CopyOnWriteTest` pass with `./gradlew :os:test --tests 'sfz.os.l07.*'`."
 },
 "drill": {
  "title": "Add up shared memory",
  "minutes": 4,
  "prompt": "Close the lesson. A parent with 512 MB forks. The child writes to one page in four. Write `Shared`, `Private` and `Pss` of the child, and the RAM that the two use together. Then write what decides which process the OOM killer chooses.",
  "answer": {"lang": "text",
             "src": "after fork:    child Shared 512 MB, Private 0,      Pss 256 MB\nafter writes:  child Shared 384 MB, Private 128 MB, Pss 384/2 + 128 = 320 MB\nparent:        Shared 384 MB, Private 128 MB, Pss 320 MB\ntogether:      384 + 128 + 128 = 640 MB = 320 + 320 (add PSS, not RSS: 513 + 513)\n\nOOM victim: the highest score = memory in RAM and swap, as a share of the limit,\n            plus oom_score_adj (-1000 to 1000); -1000 is never chosen"}
 },
 "recap": [
  "A request for memory is only a promise. A real page comes at the first touch.",
  "After `fork`, both programs see the same pages. Only a page that one of them changes is copied.",
  "With `mmap`, a file is memory. The kernel can drop an unchanged page of it and read it again.",
  "Overcommit means more promises than memory. At a full limit, the OOM killer ends the largest program with signal 9.",
  "The heap is only a part of a Java program. So make the container larger than the full process with the real work."
 ],
 "quiz": [
  {"q": "A Java program with 2 GB of touched memory in 4 KB pages starts a command with `fork` and then `exec`. What does that `fork` cost with copy-on-write?",
   "options": ["A 2 GB copy, which `exec` then drops", "A page table for 2 GB, and few page copies",
               "Nothing, because the child shares the page table", "Half of 2 GB, because only the heap is copied"],
   "answer": 1, "from": "os-02",
   "why": "`fork` copies the page table, about 1 MB of entries for each 512 MB of pages, and marks each entry read-only. The child writes a few pages before `exec`, so few pages are copied. Each process needs its own table, so the child cannot share the table of the parent."},
  {"q": "A program and three forked copies each show RSS 900 MB in `ps`. `smaps_rollup` gives each one `Pss` 300 MB. How much RAM do the four use together?",
   "options": ["3.6 GB: four times 900 MB", "900 MB: they all use the same memory",
               "About 1.2 GB: the sum of the PSS values", "300 MB: PSS is the shared part"],
   "answer": 2,
   "why": "PSS splits each shared page among its sharers, so the PSS values add up to the real total. RSS counts a shared page in full in each process. In `cow.c`, RSS said 513 MB for each process while the two used 640 MB, the sum of their PSS."},
  {"q": "A program maps a 1 GB file with `MapMode.PRIVATE` and changes a few entries in memory for a test. What happens to the file on disk?",
   "options": ["The kernel writes the changed pages to the file later", "Nothing: each changed page became a private copy",
               "The write fails, because the mapping is private", "The file changes, and other mappers see it at once"],
   "answer": 1,
   "why": "A private mapping is copy-on-write. The first write to a page copies it into an anonymous page of the process, and the file stays as it was. In `MapFile`, the private write `P` never reached the file."},
  {"q": "A container with a 2 GB limit runs a JVM with `-Xmx1800m`. After hours, it exits with 137, and the log has no exception. `docker inspect` shows `OOMKilled` `true`. What happened?",
   "options": ["An `OutOfMemoryError` was thrown, and its log line was lost", "The JVM crashed in its own native code",
               "The kernel killed the JVM when its RSS reached 2 GB", "The orchestrator stopped it for a health check"],
   "answer": 2,
   "why": "137 is `SIGKILL`. The heap can grow to 1,800 MB, and the JVM also needs memory outside the heap. So the total RSS reached the limit first. `memory.events` of the cgroup shows the `oom_kill`. In the lab box, `-Xmx1g` in 256 MB gave the same result."},
  {"q": "In one container, a JVM with 1.2 GB in RAM and a 50 MB script share a 1.5 GB limit. The script asks for 300 MB more, and the kernel cannot take back enough pages. Both have `oom_score_adj` 0. Which process dies?",
   "options": ["The JVM: it has by far the highest score", "The script: it asked for the memory",
               "Both, because the whole group is over its limit", "Neither: the request gets a no"],
   "answer": 0,
   "why": "The OOM killer chooses by memory, not by the last request. The JVM holds far more of the allowed memory, so its score is the highest. Under overcommit, the request of the script returns an address, and the failure comes later, in a page fault."}
 ],
 "terms": [
  {"term": "Page", "plain": "A piece of memory of 4 KB. The kernel gives memory page by page."},
  {"term": "Copy-on-write", "plain": "Two programs share a page, and it is copied only when one of them writes to it."},
  {"term": "mmap", "plain": "A call that shows a file, or new empty memory, at addresses of a program."},
  {"term": "RSS and PSS", "plain": "The touched memory of a program. PSS divides shared pages among all who share them."},
  {"term": "Overcommit", "plain": "The kernel promises more memory than the computer has."},
  {"term": "Memory limit", "plain": "The number of touched bytes that one container may have."},
  {"term": "OOM killer", "plain": "The part of the kernel that ends a program when the memory is full."},
  {"term": "Heap", "plain": "The memory where Java keeps the objects of a program. Its limit is `-Xmx`."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our service died with exit code 137, so raise `-Xmx`.\" Explain what 137 means, why a larger heap makes it worse, and what you check.",
  "answer": "137 is 128 plus 9: a `SIGKILL`. If `OOMKilled` is `true`, the OOM killer sent it, because the RSS of the process passed the cgroup limit. The heap is only part of the JVM, so a larger `-Xmx` lets the heap push the total over the limit sooner. I check `oom_kill` in `memory.events`, then the RSS under load, and I keep the heap well under the limit."
 },
 "deeper": {
  "minutes": 8,
  "body": "A cgroup has a soft limit too: `memory.high`. Over this number, the kernel slows the programs of the group and takes pages back, but it ends nobody. `memory.max` is the hard limit of this lesson.\n\nA program can change its own risk with `oom_score_adj`. Databases often use this, so that the kernel chooses another program first.\n\nJava can show its memory outside the heap. Start it with `-XX:NativeMemoryTracking=summary`, and ask with `jcmd <pid> VM.native_memory`. It shows classes, threads, code and direct buffers, but not the memory that a C library takes by itself."
 },
 "sources": [
  {"title": "Overcommit accounting (kernel documentation)", "url": OVERCOMMIT},
  {"title": "proc_pid_oom_score_adj(5), Linux manual page", "url": OOMADJ},
  {"title": "Control Group v2 (kernel documentation)", "url": CGROUP2},
  {"title": "mmap(2), Linux manual page", "url": "https://man7.org/linux/man-pages/man2/mmap.2.html"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/os-07.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
