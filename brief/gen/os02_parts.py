"""The seven parts of lesson os-02: one part for each chapter of the film (videos/films/os-02), with Grace, the photo shop and the same
numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """Two numbers tell you how a program ended: the time of its stop, and its exit status. Read them first.

| Stop of the shop | Time | Status | Orders saved |
|---|---|---|---|
| Before the repair | 10.15 s | 137 | 0 of 3 |
| After the repair | 0.73 s | 143 | 3 of 3 |

A container is a closed package that runs: here Java, the shop and a start command. Docker starts and stops it.

A time of nearly exactly ten seconds is not work. It is a clock that ran out. Docker asks a container to stop, waits, and then ends it by force. The documents of Docker give ten seconds as the default for Linux containers. In the boxes, `-t 10` sets this number, because your Docker can have another one.

The shop of this lesson is `Snapbook.java`. It has three paid orders in its memory. It saves them only at its end, and each one needs 200 ms. The start script is `env/os/start.sh`.

Next action: start the shop as the old release did, and stop it with a clock."""

P1 = """A process is a program that runs, together with the record that the kernel keeps for it. The record has the memory, the open files, the parent and the state.

Each process has a number, the PID. The PPID is the number of its parent, the process that started it. So all processes make a tree, and number 1 is at the top. A container has a tree of its own, with its own number 1.

`ps` shows one letter for the state in the column `STAT`:

| Letter | State |
|---|---|
| `R` | It runs, or it waits for a free processor |
| `S` | It sleeps until something happens, such as the end of a child |
| `D` | It waits for a disk, and nobody can interrupt it |
| `Z` | It ended, and its parent did not ask for its status yet |

The second letter gives more: `l` is a program with more than one thread, and `s` is the leader of a session.

Linux shows the same record as a file, `/proc/<pid>/status`. This helps in a container that has no `ps`.

Next action: start the shop two times, and find the two numbers and their parent."""

P2 = """A shell starts a program with three system calls: `fork`, `execve` and `wait`.

1. `fork` copies the shell. The copy gets a new PID, its own copy of the memory, and the same open files.
2. `execve` loads a new program into the copy. The PID, the parent and the open files stay. The old program is gone, so a good `execve` never returns.
3. `wait` lets the shell sleep until the child ends, and gives it the exit status.

The gap between the first two is the reason for two calls. In this gap, the copy still runs the code of the shell. So it can open a file, change the folder or set a limit, and the new program needs to know nothing.

`tinysh.c` is a shell with 50 lines, and `strace` shows its calls for `ls os > /tmp/list.txt`:

```text
67    clone(..., flags=...|SIGCHLD, ...) = 68
67    wait4(68,  <unfinished ...>
68    openat(AT_FDCWD, "/tmp/list.txt", O_WRONLY|O_CREAT|O_TRUNC, 0644) = 3
68    dup2(3, 1)                        = 1
68    execve("/usr/bin/ls", ["ls", "os"], ...) = 0
```

On Linux, `fork` uses the system call `clone`. Number 68 opens the file as descriptor 3, and `dup2` puts it in the place of descriptor 1, the output. Then `ls` writes to descriptor 1, as always. On a Mac with an Apple chip, the trace has `dup3` in place of `dup2`.

If there is no such program, `execve` fails, and the copy ends with status 127.

Next action: run the small shell, and find the line between `clone` and `execve` that changes the output."""

P3 = """When a process ends, the kernel frees its memory at once. It keeps the PID and the exit status until the parent asks with `wait`. In this time, the process is a zombie.

| Exit status | Meaning |
|---|---|
| 0 | All is well |
| 1 to 125 | The program says what went wrong |
| 127 | The shell did not find the program |
| 128 + n | Signal number n ended the process |

You cannot kill a zombie, because it is dead already. It uses no processor and nearly no memory, but it holds a PID. Only its parent can remove it, or the end of its parent.

Sometimes the parent ends first. Then the child is an orphan, and the kernel gives it a new parent. This is number 1 of the container, or a nearer process that asked for this job (a subreaper). In the box, the orphan prints both parents:

```text
child 13: my parent is 12
parent 12: exiting without waiting
child 13: my parent is now 1
```

So number 1 has a second job: it must ask for children that it never started. A normal Linux computer has a program for this job, such as systemd. A Java program does not do it.

Next action: make a zombie and an orphan, and read who their parents are."""

P4 = """A signal is a small message with a number. The kernel delivers it to a process, and another process can send it with `kill`.

| Number | Name | What it means | Can the program react? |
|---|---|---|---|
| 1 | `HUP` | The terminal closed | Yes |
| 2 | `INT` | You pressed Ctrl and C | Yes |
| 9 | `KILL` | The end | No |
| 15 | `TERM` | Please stop | Yes |
| 17 | `CHLD` | A child ended | Yes |

For 15, a program can have a handler, a piece of code for this signal. With no handler, a normal process ends. For 9, no handler is possible. So a program that does not react to 15 can always be stopped.

Java has handlers for 1, 2 and 15. Each of them starts your shutdown hooks, and then Java ends with 128 plus the number. So 143 is 128 + 15, and 137 is 128 + 9.

Look at 137 with care. It can be the end of a clock, as in this story. It can also be the kernel, when a container uses more memory than its limit. The time helps you: a stop after ten seconds is the clock.

Next action: send 15 to one shop and 9 to the other one, and count the saved orders."""

P5 = """Docker sends the signal only to the first process of the container, number 1. So look who this is:

```text
    PID    PPID CMD
      1       0 /bin/sh env/os/start.sh
      7       1 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java
```

Number 1 is the shell of the script. It waits for Java, and it has no handler for 15. Two rules of Linux now work together:

1. Number 1 of a container gets only the signals for which it has a handler. All others are dropped, so the shell does not even end. Only `KILL` and `STOP` from outside always work.
2. When number 1 ends, the kernel ends all other processes of the container with 9.

With `exec java`, the shell loads Java over itself. The number 1 stays, and now it is the shop:

```text
    PID    PPID CMD
      1       0 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java
```

The same fault can hide in a Dockerfile. It has two forms of the start command:

| Form | Number 1 |
|---|---|
| `ENTRYPOINT java -jar app.jar` | `/bin/sh -c ...` in front of Java |
| `ENTRYPOINT ["java", "-jar", "app.jar"]` | Java |

Some shells load a last command over themselves, also with no `exec`. You saw it in the box with `ps`. Do not rely on this: look at the list.

Next action: start the shop with `exec`, look at number 1, and stop it with a clock."""

P6 = """The message arrives now. So the program needs a plan for its end, a shutdown hook:

```java
Runtime.getRuntime().addShutdownHook(new Thread(() -> {
    for (int order : open) save(order);
}));
```

Three numbers show what each part does:

| Container | Time | Status | Orders saved |
|---|---|---|---|
| Script, no `exec` | 10.15 s | 137 | 0 |
| Java is number 1, no hook | 0.14 s | 143 | 0 |
| Java is number 1, with the hook | 0.73 s | 143 | 3 |

The second row is easy to miss. The stop is quick and the status looks good, and the orders are gone. So test the saved work, and not only the time.

Keep the hook short. The clock of Docker runs, and in Kubernetes the default is 30 seconds. A server with open requests first takes no new ones, then finishes the open ones, and then closes its connections. Spring Boot and Quarkus can do this for you, when you set a time for it.

If your program starts other programs, use `docker run --init`. Then a small helper is number 1, and it asks for each orphan. But the helper sends the signal only to its own child. With `--init` and `start.sh` without `exec`, the shell ended, the stop took 0.13 seconds, and no order was saved.

A hook is not a promise. A power cut or a 9 sends no message. So write a paid order to the database before you answer the customer. Then the hook only makes the end friendly.

Next action: stop the shop with no hook, count the zombies with and without `--init`, and then stop a container of your own."""

ANALOGY = ("A cinema closes at night. First a friendly voice says: please leave, we close (the signal `TERM`). People take their coats (save the open orders). Ten minutes later, the light goes out (the signal `KILL`). "
           "The voice can come only to the first room, and the man there tells nobody (a script that is number 1). Then the people in the second room lose their coats.\n\n"
           "The picture stops here. In a cinema, people see that the light is out. A program that gets a `KILL` sees nothing: it is gone in the same moment.")


def sections(figs, tries, refs):
    return [
        {"h": "A number that is too round", "q": "What do ten seconds and 137 tell Grace?", "next": "What is a process, and who started it?",
         "steps": [1, 4], "body": P0, "no_figure": "Two stops with their numbers are a table. The film shows the cinema.", "refs": refs["stop"], "try": tries["slow"], "box": "analogy"},
        {"h": "A program with a number", "q": "What is a process, and who started it?", "next": "How does a shell start a program?",
         "steps": [5, 6], "still": "6.96", "body": P1, "no_figure": "The letters of `ps` are a table. The film shows the tree.", "refs": refs["proc"], "try": tries["ps"]},
        {"h": "Copy, then load", "q": "How does a shell start a program?", "next": "What is left when a program ends?",
         "steps": [7, 8], "still": "8.96", "body": P2, "figure": figs["fork"], "refs": refs["fork"], "try": tries["tinysh"]},
        {"h": "The end is a number", "q": "What is left when a program ends?", "next": "How do you tell a program to stop?",
         "steps": [9, 10], "still": "10.96", "body": P3, "figure": figs["zombie"], "refs": refs["wait"], "try": tries["zombie"]},
        {"h": "Ask, or force", "q": "How do you tell a program to stop?", "next": "Why does the shop in the container hear nothing?",
         "steps": [11, 13], "still": "12.96", "body": P4, "no_figure": "Five signals with their numbers are a table. The film shows the two ways.", "refs": refs["signal"], "try": tries["signals"]},
        {"h": "Who is number one?", "q": "Why does the shop in the container hear nothing?", "next": "What must the shop do with the message?",
         "steps": [14, 17], "still": "16.96", "body": P5, "figure": figs["one"], "refs": refs["ns"], "try": tries["exec"], "box": "mistake"},
        {"h": "Save what is open", "q": "What must the shop do with the message?", "next": "Find out why a hook did not run",
         "steps": [18, 24], "still": "21.96", "body": P6, "figure": figs["times"], "refs": refs["k8s"], "try": tries["init"], "box": "world"},
    ]
