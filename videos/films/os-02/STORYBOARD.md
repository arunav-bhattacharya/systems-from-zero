# Processes and signals: storyboard

**Claim:** A program can stop cleanly only if the message “please stop” reaches it. So the first process of a container must be your own program.

**The idea:** Each release of a photo shop loses two or three paid orders, and each stop takes exactly ten seconds. The cinema shows one time, in steps 3 and 4, a voice, a light, and a room that hears nothing. Then the film builds a process, its parent, fork and exec, the exit status and the two signals. In the container, a script is number one and keeps the message. One word, exec, makes the shop number one, and a shutdown hook saves the orders.

| Real thing | In the story |
|---|---|
| The signal 15, TERM | The friendly voice |
| The signal 9, KILL | The light goes out |
| The ten seconds | The ten minutes between them |
| The open orders | The coats |
| The script that is number one | The first room, which tells nobody |

## Where the comparison stops

1. In a cinema, people see that the light is out. A program that gets a 9 sees nothing: it is gone in the same moment.
2. Snapbook is a small program of the lab with three orders and 200 ms for each. The outputs are real runs in Docker on Linux.
3. Ten seconds is the default of docker stop for Linux containers in the documents of Docker. Your Docker can have another number, and Kubernetes waits for 30 seconds.
4. The ten seconds of the last four releases, and two or three orders of a thousand, are examples.
5. Some shells load the last command over themselves without the word exec. The script of the film has one more line after Java, so this does not happen.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | Please stop, and nobody hears it |  | 39 s |
| 2 | A number that is too round |  | 29 s |
| 3 | A cinema closes |  | 20 s |
| 4 | One room hears nothing |  | 25 s |
| 5 | A program with a number |  | 29 s |
| 6 | Who started it? |  | 27 s |
| 7 | How a shell starts a program |  | 29 s |
| 8 | Why two steps? |  | 29 s |
| 9 | The end is a number |  | 23 s |
| 10 | A child that nobody asks |  | 31 s |
| 11 | Ask, or force |  | 32 s |
| 12 | Grace asks |  | 22 s |
| 13 | Grace uses force |  | 25 s |
| 14 | The shop in a package |  | 28 s |
| 15 | Who is number one? |  | 23 s |
| 16 | The script hears it, and does nothing |  | 31 s |
| 17 | One word |  | 25 s |
| 18 | The shop needs a plan |  | 31 s |
| 19 | The stop takes less than a second |  | 19 s |
| 20 | When Java starts other programs |  | 29 s |
| 21 | Second by second |  | 23 s |
| 22 | When is this important? |  | 23 s |
| 23 | Dos and don'ts |  | 36 s |
| 24 | The next release, and your turn |  | 24 s |

Total: about 10:52.

### 1. Please stop, and nobody hears it

**Picture:** Grace at her desk before a wall of folders. On her laptop: the release is green, and three paid orders are missing. Behind the scene: a speaking tube goes from the top floor of a house to the cellar. On the floor between them sits a doorman. Below him, a red cork is in the tube. In the cellar, somebody works on. At the title the cork is out, the words arrive, and three papers lie in a tray with a green tick.

1. Grace is at her desk. Snapbook makes photo books, and today it gets a new version.
2. The new version starts well, and the release is green. But three customers paid, and get no book.
3. It happens at each release. Two or three orders of a thousand: it looks like an accident.
4. At a release, the old version gets a message: please stop.
5. But another program sits between, and it does not pass the message on.
6. The topic is processes and signals: how a program starts, and how it stops.
7. In this video, you read who started a program, and you make it stop with no loss.

### 2. A number that is too round

**Picture:** Grace, a round portrait. The log of the old version: three orders open, then nothing: the last lines are missing. A list of four releases, each stop: 10 seconds. A mark at ten.

1. Grace is a developer at Snapbook. She reads the log of the old version.
2. Three orders are open: paid, but only in memory. Then the log ends, with no last line.
3. She looks at the last four releases. Each time, the old version needed ten seconds to stop.
4. A program that works has good days and bad days. Ten, ten, ten and ten is too round.
5. So somebody counts to ten, and then ends the program. Who is it?

### 3. A cinema closes

**Picture:** A cinema at night. A friendly voice: “Please leave, we close.” Four people take their coats. A clock: ten minutes. Then the light goes out.

1. Think of a cinema at night. A friendly voice says: please leave, we close.
2. The people hear it. They take their coats, and they go.
3. After ten minutes, the light goes out. Now nobody asks any more.
4. So there are two ways to end: first the voice, and then the light.

### 4. One room hears nothing

**Picture:** The same cinema with two rooms. The voice reaches the office at the front. Behind it, a closed door, and a second room, where people still watch the film. After ten minutes their light goes out too, and their coats are still there.

1. Now this cinema has a second room, behind a closed door.
2. The voice comes only to the first room. The man there hears it, and he tells nobody.
3. In the second room, the people watch their film.
4. After ten minutes, the light goes out, and their coats are still in the room.
5. This is the release of Snapbook. The coats are the three orders.

### 5. A program with a number

**Picture:** The same file Snapbook.java two times. Two boxes in the memory of the computer, number 6 and number 7, each with its own three orders. The terminal with ps: PID 6, PID 7.

1. Now the computer. Grace starts the same program two times, so that she has one for each test.
2. Which one does she mean, when she wants to stop one?
3. The computer gives each program that runs a number: here six and seven.
4. A program that runs, with its number, its memory and its open files, is called a process.
5. The number has a short name, PID. Each of the two has its own three orders in its memory.

### 6. Who started it?

**Picture:** The output of ps with the second column, PPID. A tree: number 1 at the top, under it 6, 7 and 51. Number 51 is ps itself.

1. The list has a second number. It says who started the process: its parent.
2. Both have the parent number one. Here this is the shell, the program that reads her commands.
3. Even the list itself is a process, number fifty-one, for a short moment.
4. Each process has a parent, and only the first one has none. So all of them make a tree.
5. Keep the first one in mind. It becomes important.

### 7. How a shell starts a program

**Picture:** A shell, number 67. Step 1: it copies itself, number 68, still a shell. Step 2: the copy loads ls over itself and keeps its number 68. The first shell is still there and waits.

1. The command ls shows the files of a folder. Shell number sixty-seven starts it in two steps.
2. First, the shell makes a copy of itself. The copy has a new number, sixty-eight.
3. Then the copy loads the program ls over itself. The number stays, and the shell in it is gone.
4. The first step is called fork, and the second one is called exec.
5. The old shell is still there, and it waits for the end of its child.

### 8. Why two steps?

**Picture:** The line: ls os > list.txt. Between fork and exec, the copy opens the file and puts it in the place of the screen. Then ls writes, as always, and the lines go into the file.

1. Why does the shell not start ls in one step?
2. Look at this line: the output of ls must go into a file, and not on the screen.
3. Between the two steps, the copy is still a shell. So it can open the file, and change the output.
4. Then it loads ls. And ls writes as always, and knows nothing about the file.
5. So exec changes the program, but the number and the open files stay. You need this later.

### 9. The end is a number

**Picture:** The small shell with two commands. ls os: status 0, green. ls /nope: status 2, clay. A build with three steps: it stops at the 2.

1. When a program ends, it leaves one number for its parent: the exit status.
2. Zero means that all is well. This ls finds no folder, so it ends with two.
3. The shell waits for this number, and then it shows you the next line.
4. A build does the same. It stops at the first step that does not end with zero.

### 10. A child that nobody asks

**Picture:** ps: number 80, state Z, zombie, defunct. Its memory is empty, only the number 80 and the status 7 are there. After 3 seconds the parent asks, and the line is gone.

1. But a parent can forget to ask. Then the child has ended, and its number is still in the list.
2. It has no memory and does no work. Only its number and its exit status wait.
3. Such a process is called a zombie. In the list, it has the letter Z.
4. This child ended with seven. When the parent asks, it gets the seven, and the zombie is gone.
5. One is no problem. But the computer has a limit for numbers, and thousands can fill it.

### 11. Ask, or force

**Picture:** A process that runs, with no keyboard. Two messages: 15, TERM, please stop, and 9, KILL, the end. 15 goes to the program, 9 goes to the kernel, and the program sees nothing.

1. Now the other direction. A program runs, and you want to tell it something from outside.
2. For this, a process can get a small message with a number: a signal.
3. Number fifteen asks: please stop. Its name is TERM. The program can save its work first.
4. Number nine does not ask. Its name is KILL. The system takes the program away.
5. The program cannot stop a nine, and it does not even see it.
6. These are the voice and the light of the cinema.

### 12. Grace asks

**Picture:** The terminal: kill -TERM 6. The program: please stop: no new orders. Order 1041 saved, 1042 saved, 1043 saved. Status 143. A small sum: 128 + 15 = 143.

1. Grace sends fifteen to process number six. The command is called kill, but here it only asks.
2. The program hears it. It takes no new orders, and it saves the three open ones.
3. Then it ends, with the status one hundred and forty-three.
4. This is one hundred and twenty-eight and fifteen. So you can read which message ended it.

### 13. Grace uses force

**Picture:** The terminal: kill -KILL 7. Killed, status 137. No order line. 128 + 9 = 137. The three orders of number 7 are gone.

1. Then she sends nine to process number seven.
2. No order is saved, and no last line comes. The program had no time for it.
3. The status is one hundred and thirty-seven: one hundred and twenty-eight and nine.
4. Grace looks at the last release again. Its status is one hundred and thirty-seven too.
5. So the shop did not hear the question, or it was too slow.

### 14. The shop in a package

**Picture:** A package: Java, the files of the shop, and a start command. Docker starts it and stops it. The terminal: time docker stop -t 10 snapbook: 10.15 seconds, 137. A line of time: TERM at 0, KILL at 10.

1. The shop runs in a container. This is a package with Java, the files and a start command.
2. So it runs in the same way on each computer. Docker is the tool that starts and stops it.
3. To stop it, Docker sends fifteen, and waits for ten seconds. Then it sends nine.
4. So Docker counts to ten. Grace tries it: ten seconds, and one hundred and thirty-seven.
5. But Docker asks first. Whom does it ask?

### 15. Who is number one?

**Picture:** The terminal: docker exec snapbook ps. Number 1: /bin/sh env/os/start.sh. Number 7, parent 1: java ... Snapbook.java. The tree with two boxes. The arrow with 15 goes to number 1.

1. She looks at the list inside the container.
2. Number one is not Java. Number one is a small script: the start script.
3. Java is number seven, and its parent is number one.
4. A container has one first process, and Docker sends the message only to this one.
5. So the fifteen goes to the script, and not to the shop.

### 16. The script hears it, and does nothing

**Picture:** start.sh with three lines: echo, java, echo. The shell stands at line 3 and waits for its child. 15 arrives at the shell and stops there, clay. Number 7 works on. At second 10, the 9 ends all.

1. The script has three lines. The one in the middle starts Java.
2. The shell made a copy, the copy became Java, and now the shell waits for its child.
3. The fifteen comes to the shell. But the shell has no plan for it, and it tells nobody.
4. A normal process ends at a fifteen with no plan. But for number one, the system drops the message.
5. So Java works on. After ten seconds the nine comes, and it ends all processes of the container.

### 17. One word

**Picture:** The same script with one new word before java: exec. The shell does not make a copy: it becomes Java itself. The list: number 1 is java. The arrow with 15 goes directly to the shop.

1. The cure is one word in the script: exec, directly before Java.
2. Now the shell does not make a copy. It loads Java over itself.
3. You know this step: the program changes, and the number stays. So Java is number one.
4. Grace looks at the list again. The script is gone, and number one is Java.
5. Now the message goes to the shop itself.

### 18. The shop needs a plan

**Picture:** Code of the shutdown hook in a few lines. Then the version with no hook: 0.14 seconds, 143, no order saved, clay. Then with the hook.

1. But to hear is not enough. First, Grace tests a shop that has no plan for the end.
2. Java itself hears the fifteen, and it ends in a tenth of a second. But the three orders are gone.
3. So the program needs a piece of code that runs at the end. In Java, this is a shutdown hook.
4. It takes no new orders, and then it saves each open one.
5. Three orders need two hundred milliseconds each. So less than one second is enough.

### 19. The stop takes less than a second

**Picture:** The terminal: time docker stop -t 10 snapbook: 0.73 seconds. 143. docker logs: please stop, order 1041 saved, 1042 saved, 1043 saved. Two bars: 10.15 s and 0.73 s.

1. Now both parts are there, and Grace stops the container again.
2. It takes zero point seven seconds, in place of ten.
3. The log has its last lines: three orders, and each one is saved.
4. And the status is one hundred and forty-three: the shop heard the message.

### 20. When Java starts other programs

**Picture:** Left: java is number 1, and five zombies under it, sleep defunct. Right: docker run --init, a small helper is number 1, java is number 7, no zombie. A warning: --init and a script without exec: 0.13 s, and no order saved.

1. One special case is left. Another Java program starts scripts, and each leaves a child behind.
2. A child with no parent goes to number one. Here this is Java, and Java never asks for it.
3. So five zombies stay in the list.
4. For such a program, Docker has a small helper, the option init. It is number one, and it asks.
5. It also passes the fifteen on, but only to its own child. So you still need the word exec.

### 21. Second by second

**Picture:** Two lines of time from second 0 to second 10. Above, before: 15 at 0, the script does nothing, 9 at 10, three orders lost. Below, after: 15 at 0, no new orders, three orders saved at 0.2, 0.4, 0.6, end at 0.7.

1. Look at both stops, second by second.
2. Before: the fifteen comes at zero, and it stops at the script. At ten, the nine ends all.
3. After: the fifteen comes at zero, directly to Java.
4. The shop takes no new orders, saves three orders, and ends before the first second is over.
5. The nine does not come, because nobody is left.

### 22. When is this important?

**Picture:** A table with three rows: a program with work in its memory: a hook and exec. Each order is in the database before the answer: a hard end loses nothing. A program that only calculates and can start again: no plan needed.

1. You need this when a program has work in its memory that nobody else has.
2. It is better to write each order to the database before you say thank you.
3. Then a hard end loses no order. This is also the only help when the power goes out.
4. And a program that only calculates, and that can start again, needs no plan.

### 23. Dos and don'ts

**Picture:** The board with the dos and the don'ts. Do: exec before the last program of a start script. Do: save open work in a hook, in less than ten seconds. Do: look at the time and the last log lines of a stop. Don't: start with KILL. Don't: keep paid orders only in memory. Don't: believe a green release.

1. Do write exec before the main program in a start script, because then it gets the message.
2. Do save open work at the end, and be quicker than ten seconds, because then the nine comes.
3. Do look at the time and the log of each stop, because they show if the work is saved.
4. Do not begin with a nine, because the program cannot save its work.
5. Do not keep a paid order only in memory, because a power cut sends no message.
6. And do not trust a green release alone, because it looks only at the new version.

### 24. The next release, and your turn

**Picture:** Grace before the wall of folders. The next release: stop 0.7 s, status 143, 0 orders lost. Then the card: Your turn: time docker stop, with one of your containers.

1. The repaired version is live. At the release after it, its own stop takes less than one second.
2. No order is lost, and all three customers get their book.
3. Now it is your turn. Take one container of your own, and stop it with a clock.
4. Does it need ten seconds? Then it did not hear the message, or its work took too long.
