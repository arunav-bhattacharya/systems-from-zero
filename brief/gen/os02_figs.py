"""The four figures of the page os-02. The numbers are from brief/runs/os-02/film.log."""
from fig2 import sequence, flow, bars, figure

P = [(("Shell, number 67", "Shell 67"), "sky"), ("Kernel", "stone"), (("Copy, number 68", "Copy 68"), "mint")]
R = [("call", 0, 1, ("clone (fork)", "clone")), ("reply", 1, 0, "68"), ("call", 0, 1, ("wait4: sleep", "wait4")),
     ("call", 2, 1, ("openat list.txt", "openat")), ("call*", 2, 1, ("dup2(3, 1)", "dup2(3,1)")), ("call", 2, 1, ("execve /usr/bin/ls", "execve ls")),
     ("note", 2, ("ls writes to 1", "writes to 1"), "mint", ("ends with 0", "ends: 0")), ("reply", 1, 0, ("68 ended with 0", "68, status 0"))]
L = ("Sequence with three parties. Shell 67 calls clone, and the kernel returns 68. The shell sleeps in wait4. The copy 68 opens list.txt as descriptor 3, "
     "puts it on descriptor 1 with dup2, and loads ls with execve. ls ends with 0, and wait4 gives this status to the shell.")
FORK = figure(
    "The copy changes the output between fork and exec",
    "The system calls of `ls os > /tmp/list.txt` in the small shell, from the top to the bottom.",
    sequence(L, P, R), sequence(L, P, R, wide=False),
    "From `strace -f` of `tinysh` in the lab box. The numbers change in each run.")


def states(wide):
    return flow("Flow of one child in three states: it runs; after its end it is a zombie that keeps its number and its exit status; after its parent asks with "
                "wait, the number is free.",
                [("Runs", ("number 80", "number 80"), "mint"), ("Zombie", ("keeps 80 and status 7", "80, status 7"), "acc"), ("Gone", ("the parent asked", "parent asked"), "stone")], wide=wide)


ZOMBIE = figure(
    "A process that ended keeps its number until its parent asks",
    "The states of the child of `zombie.c`.",
    states(True), states(False),
    "From the run of the box: 3 seconds as a zombie, and then the parent got the status 7.")

P1 = [("Docker", "sky"), (("number 1: the script", "1: script"), "stone"), (("number 7: the shop", "7: shop"), "mint")]
R1 = [("call", 0, 1, ("second 0: TERM (15)", "0 s: TERM")), ("note", 1, ("no handler: dropped", "dropped"), "stone"), ("note", 2, ("works on, hears nothing", "works on"), "mint"),
      ("call*", 0, 1, ("second 10: KILL (9)", "10 s: KILL")), ("call", 1, 2, ("the kernel ends all", "ends all")), ("note", 2, ("3 orders lost", "3 lost"), "peach")]
L1 = ("Sequence with three parties: Docker, the script that is number 1, and the shop that is number 7. At second 0, Docker sends TERM to the script, which has no handler, "
      "so the signal is dropped, and the shop works on. At second 10, Docker sends KILL. The kernel ends all processes, and three orders are lost.")
ONE = figure(
    "The message stops at number 1, and the shop never hears it",
    "`docker stop -t 10` with the script as number 1.",
    sequence(L1, P1, R1), sequence(L1, P1, R1, wide=False),
    "From a run in Docker: the stop took 10.15 seconds, with the status 137.")

T = [("script is number 1", 10150, "10.15 s, 0 saved", "peach"), ("exec, no hook", 140, "0.14 s, 0 saved", "stone"), ("exec and hook", 730, "0.73 s, 3 saved", "mint")]
L2 = "Bar chart of three stops: the script as number 1 needs 10.15 seconds and saves nothing, exec with no hook 0.14 seconds and nothing, exec and a hook 0.73 seconds and all three orders."
TIMES = figure(
    "Only exec and a hook together save the three orders",
    "The time of `docker stop -t 10` for three containers.",
    bars(T, 10150, L2, 0), bars(T, 10150, L2, 0, wide=False),
    "One run for each container, in Docker on Linux.")
