"""Lesson os-02, the page of the film "Processes and signals" (brief/FILM.md). Run: python3 brief/gen/os02.py

The running example is the one of the film: a small photo shop in Java (Snapbook.java) in a container, with a start script (labs/env/os).
Each output is from a run on Linux, 31 December 2026 (brief/runs/os-02), or from arithmetic, or from a source that the text names.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
import os02_figs as F
from os02_parts import ANALOGY, sections
from os02_stage import STAGE

MAN = "https://man7.org/linux/man-pages/"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


TRIES = {
 "slow": {"title": "Stop the shop with a clock", "minutes": 5,
  "steps": ["Open a terminal in the `labs` folder. Docker must be on.", "Run the box. It starts the shop with the old script, and waits until the shop is ready.", "Read the time, the status and the last line of the log."],
  "code": sh("terminal", """
docker image inspect sfz-labbox:1 > /dev/null || docker compose -f env/labbox.yml build box
shop() { docker rm -f snapbook > /dev/null 2>&1; docker run -d --name snapbook -v "$PWD":/labs -w /labs "$@" > /dev/null; sleep 4; }
stop() { time docker stop -t 10 snapbook; docker inspect -f 'status {{.State.ExitCode}}' snapbook; docker logs snapbook; }

shop sfz-labbox:1 env/os/start.sh
stop
"""),
  "expect": "```text\nstatus 137\nstart.sh is number 1\nSnapbook is number 7, open orders: [1041, 1042, 1043]\n\nreal    0m10.164s\n```\n\nIn bash, the time is the line `real`. In zsh, the shell of a Mac, it is the number before `total`. The log ends with three open orders. No line says that one is saved."},
 "ps": {"title": "Two shops, two numbers", "minutes": 3,
  "steps": ["`box` runs commands in a new container. Its shell is number 1.", "Run it, and find the PID and the PPID of both shops."],
  "code": sh("terminal", """
box() { docker run --rm -v "$PWD":/labs -w /labs sfz-labbox:1 bash -c "$1"; }
S=os/src/demo/java/sfz/os/l02/demo/Snapbook.java
box "java $S & java $S & sleep 3; ps -o pid,ppid,stat,cmd"
"""),
  "expect": "```text\n    PID    PPID STAT CMD\n      1       0 Rs   ps -o pid,ppid,stat,cmd\n      7       1 Sl   java os/src/demo/java/sfz/os/l02/demo/Snapbook.java\n      8       1 Sl   java os/src/demo/java/sfz/os/l02/demo/Snapbook.java\n```\n\nEach shop has its own three orders in its own memory. Number 1 is a surprise: it is `ps`, and not the shell. This bash loads its last command over itself. The next part shows how a program can do this."},
 "tinysh": {"title": "A shell with 50 lines", "minutes": 5,
  "steps": ["Read `os/c/l02/tinysh.c`. Find `fork`, `execvp` and `waitpid`.", "Run the first command. It gives four lines to the small shell.", "Run the second command, and find `dup2` or `dup3` in the trace."],
  "code": sh("terminal", """
box "gcc -o /tmp/t os/c/l02/tinysh.c; printf 'ls os\\nls /nope\\nls os > /tmp/list.txt\\nexit\\n' | /tmp/t"
box "gcc -o /tmp/t os/c/l02/tinysh.c; printf 'ls os > /tmp/list.txt\\nexit\\n' | strace -f -e trace=clone,openat,dup2,dup3,execve,wait4 /tmp/t 2>&1 | grep -v -e ENOENT -e '\\.so'"
"""),
  "expect": "```text\ntinysh$ build.gradle.kts\nc\nsrc\n[pid 14 exited with status 0]\ntinysh$ ls: cannot access '/nope': No such file or directory\n[pid 15 exited with status 2]\ntinysh$ [pid 16 exited with status 0]\n```\n\nThe third command shows nothing, because its output went into the file. In the trace, the new number opens the file after `clone` and before `execve`. If `strace` is not possible on your computer, read the trace in the text above."},
 "zombie": {"title": "A zombie and an orphan", "minutes": 3,
  "steps": ["Guess the parent of the orphan after its first parent ended.", "Run the box. The second list comes three seconds after the first one."],
  "code": sh("terminal", """
box "gcc -o /tmp/z os/c/l02/zombie.c; /tmp/z 3 & sleep 2; ps -o pid,ppid,stat,cmd; sleep 3; ps -o pid,ppid,stat,cmd"
box "gcc -o /tmp/o os/c/l02/orphan.c; /tmp/o; sleep 3"
"""),
  "expect": "```text\n     12       1 S    /tmp/z 3\n     14      12 Z    [z] <defunct>\nparent reaped 14, exit status 7\nchild 13: my parent is 12\nparent 12: exiting without waiting\nchild 13: my parent is now 1\n```\n\nThese are the important lines. In the second list, the zombie is gone."},
 "signals": {"title": "Ask one shop, and force the other one", "minutes": 4,
  "steps": ["Write down the two exit statuses that you expect.", "Run the box. `$!` is the PID of the last program that the shell started."],
  "code": sh("terminal", """
box "java $S & sleep 3; kill -TERM \\$!; wait \\$!; echo status \\$?"
box "java $S & sleep 3; kill -KILL \\$!; wait \\$!; echo status \\$?"
"""),
  "expect": "```text\nSnapbook is number 7, open orders: [1041, 1042, 1043]\nplease stop: no new orders\norder 1041 saved\norder 1042 saved\norder 1043 saved\nstatus 143\n```\n\nThe second shop prints only its first line, and then `status 137`. Your numbers can be different."},
 "exec": {"title": "One word more", "minutes": 4,
  "steps": ["Compare the two scripts. The second one has `exec` before `java`. It has no last `echo`, because no line runs after `exec`.", "Start the shop with the second one, and look at number 1.", "Stop it with a clock."],
  "code": sh("terminal", """
cat env/os/start.sh env/os/start-exec.sh
shop sfz-labbox:1 env/os/start-exec.sh
docker exec snapbook ps -A -o pid,ppid,cmd
stop
"""),
  "expect": "```text\n    PID    PPID CMD\n      1       0 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java\nstatus 143\nstart.sh is number 1\nSnapbook is number 1, open orders: [1041, 1042, 1043]\nplease stop: no new orders\norder 1041 saved\norder 1042 saved\norder 1043 saved\n\nreal    0m0.737s\n```\n\nThe first two lines of the log have the same number. The script was number 1, and then Java took its place."},
 "init": {"title": "No hook, and five zombies", "minutes": 5,
  "steps": ["Start the shop with no hook, and stop it. Look at the time and at the orders.", "`Orphaner.java` starts five small scripts, and each one leaves a child. Count the `Z` lines without and with `--init`.", "Take a container of your own. Use the last line with its name, and only on your own computer."],
  "code": sh("terminal", """
shop sfz-labbox:1 java $S nohook
stop; docker rm snapbook
O=os/src/demo/java/sfz/os/l02/demo/Orphaner.java
docker run --rm -v "$PWD":/labs -w /labs sfz-labbox:1 java $O 5
docker run --rm --init -v "$PWD":/labs -w /labs sfz-labbox:1 java $O 5
# time docker stop my-container
"""),
  "expect": "```text\nstatus 143\nSnapbook is number 1, open orders: [1041, 1042, 1043]\n\nreal    0m0.115s\n```\n\nThe stop is quick, and the orders are gone. Then five lines with `Z    [sleep] <defunct>` and the parent 1. With `--init`, number 1 is `/sbin/docker-init`, Java is number 7, and no zombie is left."},
}
REFS = {
 "stop": [{"title": "Docker docs: docker container stop", "url": "https://docs.docker.com/reference/cli/docker/container/stop/", "kind": "docs"}],
 "proc": [{"title": "proc_pid_status(5) manual page", "url": MAN + "man5/proc_pid_status.5.html", "kind": "docs"}],
 "fork": [{"title": "fork(2) manual page", "url": MAN + "man2/fork.2.html", "kind": "docs"}, {"title": "execve(2) manual page", "url": MAN + "man2/execve.2.html", "kind": "docs"}],
 "wait": [{"title": "wait(2) manual page", "url": MAN + "man2/wait.2.html", "kind": "docs"}],
 "signal": [{"title": "signal(7) manual page", "url": MAN + "man7/signal.7.html", "kind": "docs"}],
 "ns": [{"title": "pid_namespaces(7): the init process and signals", "url": MAN + "man7/pid_namespaces.7.html", "kind": "docs"}],
 "k8s": [{"title": "Kubernetes docs: Pod lifecycle, termination of Pods", "url": "https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/", "kind": "docs"},
         {"title": "Docker docs: docker container run --init", "url": "https://docs.docker.com/reference/cli/docker/container/run/", "kind": "docs"}],
}
FIGS = {"fork": F.FORK, "zombie": F.ZOMBIE, "one": F.ONE, "times": F.TIMES}

L = {
 "id": "os-02",
 "format": 2,
 "title": "Processes: fork, exec, wait and signals",
 "film": "os-02",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "Each release of a photo shop loses two or three paid orders, and each stop takes ten seconds. The message \"please stop\" goes to a start script, and the shop never hears it.",
 "goal": "By the end, you can read who started a program, and follow a shell through fork, exec and wait. You can also make a Java program in a container stop with no loss.",
 "before": [
  {"id": "os-01", "idea": "A program asks the kernel for each thing with a system call, and `strace` shows these calls."}
 ],
 "warmup": {
  "q": "A Java program in a container ends with exit status 137 after ten seconds. Its shutdown hook prints a line first, but the log has no such line. What happened?",
  "options": ["The hook needed ten seconds", "Java got `SIGTERM`, and ran its hooks", "Something sent `SIGKILL`, and the hook never ran", "The code called `System.exit(137)`"],
  "answer": 2,
  "why": "137 is 128 + 9, and 9 is `SIGKILL`. Docker asked first, and waited for ten seconds. No program can react to `SIGKILL`, so no Java code ran."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet this in each container image. Look at the last line of your Dockerfile and at your start script. In Kubernetes, `kubectl describe pod` shows the last exit code. You can see 137 after 30 seconds: nobody heard the message, or the hook was too slow. 137 with the reason `OOMKilled`: the memory limit. Spring Boot and Quarkus have a setting for a graceful shutdown, but it starts only when the signal arrives.",
 "mistake": "The usual mistake is a start script or a Dockerfile line that puts a shell in front of Java. All looks well, because the new version starts. The fault shows only at the stop: ten seconds, 137, and lost work. Write `exec java` in the script, or use the form with brackets in the Dockerfile. Then look at number 1 in the running container.",
 "compare": {
  "title": "The same shop with and without one word",
  "a": {"label": "java ...: 10.15 s, 137", "lang": "bash", "title": "the shell is number 1",
        "src": "#!/bin/sh\necho \"start.sh is number $$\"\njava .../Snapbook.java\necho \"start.sh: the program ended\"\n\n# docker logs: no order saved\n"},
  "b": {"label": "exec java ...: 0.73 s, 143", "lang": "bash", "title": "Java is number 1",
        "src": "#!/bin/sh\necho \"start.sh is number $$\"\nexec java .../Snapbook.java\n\n# docker logs: order 1041 saved\n#   order 1042 saved, order 1043 saved\n"},
  "note": "Both are from the boxes of this page. After `exec`, no line of the script runs any more, because the shell is gone. So write `exec` only before the last command."
 },
 "worked": {
  "title": "Why did the hook not run?",
  "steps": [
   {"say": "Look at the processes in the container. Number 1 is the shell, and Java is its child.", "lang": "text",
    "code": "$ docker exec snapbook ps -A -o pid,ppid,cmd\n    PID    PPID CMD\n      1       0 /bin/sh env/os/start.sh\n      7       1 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java"},
   {"say": "Stop the container with a clock. The time is the full limit, and the status is 128 + 9.", "lang": "text",
    "code": "$ time docker stop -t 10 snapbook\n10.15 seconds\n$ docker inspect -f '{{.State.ExitCode}}' snapbook\n137"},
   {"say": "Put the two facts together. The signal 15 went to number 1, and the shell has no handler, so Linux dropped it. At second 10 came the 9. When number 1 ended, the kernel ended Java too.", "lang": "text",
    "code": "second  0   TERM -> number 1 (sh, no handler): dropped\nsecond 10   KILL -> number 1 ends -> the kernel ends number 7 (java)"},
   {"say": "Write `exec` before `java`, and look again. Number 1 is Java, the stop is short, and the log has the last lines.", "lang": "text",
    "code": "      1       0 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java\n0.73 seconds\n143\norder 1041 saved\norder 1042 saved\norder 1043 saved"}
  ]
 },
 "lab": {
  "title": "Model the process table of the kernel",
  "minutes": 15,
  "needs": [],
  "files": ["labs/os/src/main/kotlin/sfz/os/l02/ProcessTable.kt"],
  "run": "./gradlew :os:test --tests 'sfz.os.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 failed.",
   "Read `ProcessTable.kt`. `fork`, `exec` and `handle` are given. Write `shellCode`: one `when` over the two kinds of `ExitStatus`.",
   "Write `exit` with a private helper `terminate(p, status)`. It makes the zombie, gives its children PID 1 as parent, and reaps if `initReaps` is true.",
   "Write `kill` and `waitpid` in the order of their KDoc. No children at all is the error `ECHILD`.",
   "Run the tests until all 10 pass. The last test is the story of a JVM as PID 1."
  ],
  "hints": [
   "`check(condition) { \"ECHILD: ...\" }` throws an `IllegalStateException` with your message, which the tests look for.",
   "Give the children a new parent before you reap. A child that was already a zombie becomes the zombie of init, and an init that reaps removes it in the same step.",
   "Test for `SIGKILL` before you look at the handlers. Collect the PIDs to remove in a list first, then remove them."
  ],
  "done_when": "All 10 tests in `ProcessTableTest` pass."
 },
 "drill": {
  "title": "fork, exec and wait in C, from memory",
  "minutes": 5,
  "prompt": "Close the lesson. Write C that runs `ls -l` in a child process and waits for it. Print its exit status, or the signal that ended it and the number that bash shows. Then compare with the answer.",
  "answer": {"lang": "c", "src": "pid_t pid = fork();\nif (pid < 0) { perror(\"fork\"); exit(1); }\nif (pid == 0) {                              // child\n    execlp(\"ls\", \"ls\", \"-l\", (char *)NULL);\n    perror(\"exec\");                          // runs only if exec failed\n    _exit(127);                              // skip the stdio buffers of the parent\n}\nint status;\nwaitpid(pid, &status, 0);                    // parent: sleep until the child ends\nif (WIFEXITED(status))\n    printf(\"exit code %d\\n\", WEXITSTATUS(status));\nelse if (WIFSIGNALED(status))\n    printf(\"signal %d, bash shows %d\\n\", WTERMSIG(status), 128 + WTERMSIG(status));"}
 },
 "recap": [
  "A process is a program that runs, with a number (PID), a parent, its own memory and its open files.",
  "A shell copies itself (`fork`), changes the copy, loads the program (`exec`), and waits for the exit status.",
  "A process that ended is a zombie until its parent asks. An orphan gets number 1 as its new parent.",
  "`TERM` (15) asks and gives 143, and `KILL` (9) ends the program at once and gives 137.",
  "Docker sends `TERM` only to number 1. So write `exec` before Java, and save open work in a shutdown hook."
 ],
 "quiz": [
  {"q": "`ps` in a container shows 300 lines of `[curl] <defunct>` with PPID 1, and PID 1 is `java -jar app.jar`. What fixes it?",
   "options": ["`kill -9` on each defunct PID", "Run the container with `--init`, so that an init reaps orphans",
               "Wake the zombies with `kill -CONT`", "Give the container more memory"],
   "answer": 1,
   "why": "These are orphans that ended under a PID 1 that waits only for its own children. They are already dead, so no signal changes them. In the lab box, `--init` made `docker-init` PID 1, and no zombie was left. Each zombie holds a PID, not memory."},
  {"q": "A shell runs `java -jar ledger.jar > ledger.log`. Which process opens `ledger.log`, and when?",
   "options": ["The JVM, when it prints its first line", "The kernel, during `execve`",
               "The shell, before `fork`, and it gives the name to java", "The child, after `fork` and before `execve`"],
   "answer": 3,
   "why": "The child still runs the code of the shell after `fork`. It opens the file and puts it on descriptor 1, and then it runs `execve`. The trace of `tinysh` showed `openat` and `dup2` (`dup3` on arm64) in the child, between `clone` and `execve`."},
  {"q": "A Java service has a shutdown hook that saves the payments in memory. Which command skips the hook?",
   "options": ["`kill <pid>`", "`kill -9 <pid>`", "Ctrl-C in its terminal", "`docker stop` on a container where the JVM is PID 1"],
   "answer": 1,
   "why": "`kill -9` sends `SIGKILL`, which no process can catch. Plain `kill` sends `SIGTERM` and Ctrl-C sends `SIGINT`, and the JVM runs its hooks on each. `docker stop` sends `SIGTERM` first, and a JVM as PID 1 has a handler for it. In our run, the hook saved all orders."},
  {"q": "strace on a shell shows `clone(child_stack=NULL, flags=CLONE_CHILD_CLEARTID|CLONE_CHILD_SETTID|SIGCHLD, ...) = 45`. What did the shell do?",
   "options": ["It called `fork`: with no `CLONE_THREAD`, 45 is a new process", "It started thread 45 in its own process",
               "It ran `execve` for a new program", "It sent `SIGCHLD` to process 45"],
   "answer": 0,
   "why": "glibc makes `fork` from `clone`. With no `CLONE_THREAD` and no `CLONE_VM`, the new task gets its own copy of the memory, so it is a new process. `SIGCHLD` in the flags asks the kernel to tell the parent when the child ends.",
   "from": "os-01"},
  {"q": "A Dockerfile ends with `ENTRYPOINT java -jar app.jar` (the shell form). `docker stop -t 30` always takes 30 seconds, and the exit code is 137. Why?",
   "options": ["The JVM takes 30 seconds to run its hooks", "Docker sends `SIGKILL` first and `SIGTERM` after 30 seconds",
               "`sh` is PID 1 and has no `SIGTERM` handler, so the JVM never hears the request", "The JVM ignores `SIGTERM` when it runs in a container"],
   "answer": 2,
   "why": "The shell form runs the command through `sh -c`, so `sh` is PID 1. PID 1 gets only the signals that it handles. Docker waits the full grace period and sends `SIGKILL`. In the worked example, the same test took 10.15 seconds with `-t 10`, and 0.73 seconds with `exec java`."}
 ],
 "terms": [
  {"term": "Process", "plain": "A program that runs, with its number, its memory, its open files and its parent."},
  {"term": "PID and PPID", "plain": "The number of a process, and the number of its parent."},
  {"term": "fork", "plain": "The call that copies a process. The copy gets a new number."},
  {"term": "exec", "plain": "The call that loads a new program into a process. The number and the open files stay."},
  {"term": "Exit status", "plain": "The number that a process leaves for its parent. Zero means that all is well."},
  {"term": "Zombie", "plain": "A process that ended, and whose parent did not ask for its status yet."},
  {"term": "Signal", "plain": "A small message with a number, such as `TERM` (15) or `KILL` (9)."},
  {"term": "Shutdown hook", "plain": "Code that Java runs before it ends, for example after `TERM`."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our pod restarts with exit code 137, so the code has a bug that calls exit with 137.\" Explain what 137 means, two causes, and what you check.",
  "answer": "137 is 128 + 9: the process got `SIGKILL`, and no code chose that number. One cause is a grace period that ended: Kubernetes sent `SIGTERM`, waited 30 seconds by default, and then sent `SIGKILL`. That occurs when the JVM is not PID 1 and never hears `SIGTERM`, or when its hooks take too long. The other cause is the memory limit of the container. I check the entrypoint for the shell form and the reason in `kubectl describe pod`."
 },
 "deeper": {
  "minutes": 8,
  "body": "Does a copy of a large program take long? No. The kernel copies no memory at first. Both processes share the same pages, and a page is copied only when one side writes to it. The lesson on copy-on-write shows this.\n\nJava starts other programs with `ProcessBuilder`. On Linux it does not use a plain `fork`. `strace` shows `clone` with the flags `CLONE_VM` and `CLONE_VFORK`. The child uses the memory of Java until it loads a small helper, `jspawnhelper`, and the helper then loads the program.\n\nA process in a container has two numbers, one inside and one on the computer outside. The lesson on containers shows how."
 },
 "sources": [
  {"title": "fork(2), execve(2) and wait(2), Linux manual pages", "url": MAN + "man2/fork.2.html"},
  {"title": "signal(7), Linux manual page", "url": MAN + "man7/signal.7.html"},
  {"title": "pid_namespaces(7), Linux manual page", "url": MAN + "man7/pid_namespaces.7.html"},
  {"title": "Docker docs: docker container stop", "url": "https://docs.docker.com/reference/cli/docker/container/stop/"},
  {"title": "Kubernetes docs: Pod lifecycle", "url": "https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/"}
 ]
}
L["stage"] = STAGE
dest = ROOT / "content/lessons/os-02.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
