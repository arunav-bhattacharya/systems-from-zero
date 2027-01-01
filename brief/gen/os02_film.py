#!/usr/bin/env python3
"""The script of the film of os-02, "Please stop, and nobody hears it". Run: python3 brief/gen/os02_film.py
It writes videos/films/os-02/story.json. Each output that the film shows is in brief/runs/os-02/film.log: a small photo shop in Java (Snapbook.java) in a container, started by a script with and without the word exec."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
S = []
def step(title, picture, *lines, **k): S.append({"title": title, "picture": picture, **k, "lines": list(lines)})

step("Please stop, and nobody hears it",
     "Grace at her desk before a wall of folders. On her laptop: the release is green, and three paid orders are missing. Behind the scene: a speaking tube goes from the top floor of a house to the cellar. On the floor between them sits a doorman. Below him, a red cork is in the tube. In the cellar, somebody works on. At the title the cork is out, the words arrive, and three papers lie in a tray with a green tick.",
     "Grace is at her desk. Snapbook makes photo books, and today it gets a new version.",
     "The new version starts well, and the release is green. But three customers paid, and get no book.",
     "It happens at each release. Two or three orders of a thousand: it looks like an accident.",
     "At a release, the old version gets a message: please stop.",
     "But another program sits between, and it does not pass the message on.",
     "The topic is processes and signals: how a program starts, and how it stops.",
     "In this video, you read who started a program, and you make it stop with no loss.",
     open={"problem": "Each release of a photo shop loses two or three paid orders. The message “please stop” goes to another program, and the shop never hears it.",
           "topic": "Processes and signals", "promise": "You read who started a program, you stop it with a message, and you find the one word that saves the orders."})
step("A number that is too round",
     "Grace, a round portrait. The log of the old version: three orders open, then nothing: the last lines are missing. A list of four releases, each stop: 10 seconds. A mark at ten.",
     "Grace is a developer at Snapbook. She reads the log of the old version.",
     "Three orders are open: paid, but only in memory. Then the log ends, with no last line.",
     "She looks at the last four releases. Each time, the old version needed ten seconds to stop.",
     "A program that works has good days and bad days. Ten, ten, ten and ten is too round.",
     "So somebody counts to ten, and then ends the program. Who is it?")
step("A cinema closes",
     "A cinema at night. A friendly voice: “Please leave, we close.” Four people take their coats. A clock: ten minutes. Then the light goes out.",
     "Think of a cinema at night. A friendly voice says: please leave, we close.",
     "The people hear it. They take their coats, and they go.",
     "After ten minutes, the light goes out. Now nobody asks any more.",
     "So there are two ways to end: first the voice, and then the light.")
step("One room hears nothing",
     "The same cinema with two rooms. The voice reaches the office at the front. Behind it, a closed door, and a second room, where people still watch the film. After ten minutes their light goes out too, and their coats are still there.",
     "Now this cinema has a second room, behind a closed door.",
     "The voice comes only to the first room. The man there hears it, and he tells nobody.",
     "In the second room, the people watch their film.",
     "After ten minutes, the light goes out, and their coats are still in the room.",
     "This is the release of Snapbook. The coats are the three orders.")
step("A program with a number",
     "The same file Snapbook.java two times. Two boxes in the memory of the computer, number 6 and number 7, each with its own three orders. The terminal with ps: PID 6, PID 7.",
     "Now the computer. Grace starts the same program two times, so that she has one for each test.",
     "Which one does she mean, when she wants to stop one?",
     "The computer gives each program that runs a number: here six and seven.",
     "A program that runs, with its number, its memory and its open files, is called a process.",
     "The number has a short name, PID. Each of the two has its own three orders in its memory.")
step("Who started it?",
     "The output of ps with the second column, PPID. A tree: number 1 at the top, under it 6, 7 and 51. Number 51 is ps itself.",
     "The list has a second number. It says who started the process: its parent.",
     "Both have the parent number one. Here this is the shell, the program that reads her commands.",
     "Even the list itself is a process, number fifty-one, for a short moment.",
     "Each process has a parent, and only the first one has none. So all of them make a tree.",
     "Keep the first one in mind. It becomes important.")
step("How a shell starts a program",
     "A shell, number 67. Step 1: it copies itself, number 68, still a shell. Step 2: the copy loads ls over itself and keeps its number 68. The first shell is still there and waits.",
     "The command ls shows the files of a folder. Shell number sixty-seven starts it in two steps.",
     "First, the shell makes a copy of itself. The copy has a new number, sixty-eight.",
     "Then the copy loads the program ls over itself. The number stays, and the shell in it is gone.",
     "The first step is called fork, and the second one is called exec.",
     "The old shell is still there, and it waits for the end of its child.")
step("Why two steps?",
     "The line: ls os > list.txt. Between fork and exec, the copy opens the file and puts it in the place of the screen. Then ls writes, as always, and the lines go into the file.",
     "Why does the shell not start ls in one step?",
     "Look at this line: the output of ls must go into a file, and not on the screen.",
     "Between the two steps, the copy is still a shell. So it can open the file, and change the output.",
     "Then it loads ls. And ls writes as always, and knows nothing about the file.",
     "So exec changes the program, but the number and the open files stay. You need this later.")
step("The end is a number",
     "The small shell with two commands. ls os: status 0, green. ls /nope: status 2, clay. A build with three steps: it stops at the 2.",
     "When a program ends, it leaves one number for its parent: the exit status.",
     "Zero means that all is well. This ls finds no folder, so it ends with two.",
     "The shell waits for this number, and then it shows you the next line.",
     "A build does the same. It stops at the first step that does not end with zero.")
step("A child that nobody asks",
     "ps: number 80, state Z, zombie, defunct. Its memory is empty, only the number 80 and the status 7 are there. After 3 seconds the parent asks, and the line is gone.",
     "But a parent can forget to ask. Then the child has ended, and its number is still in the list.",
     "It has no memory and does no work. Only its number and its exit status wait.",
     "Such a process is called a zombie. In the list, it has the letter Z.",
     "This child ended with seven. When the parent asks, it gets the seven, and the zombie is gone.",
     "One is no problem. But the computer has a limit for numbers, and thousands can fill it.")
step("Ask, or force",
     "A process that runs, with no keyboard. Two messages: 15, TERM, please stop, and 9, KILL, the end. 15 goes to the program, 9 goes to the kernel, and the program sees nothing.",
     "Now the other direction. A program runs, and you want to tell it something from outside.",
     "For this, a process can get a small message with a number: a signal.",
     "Number fifteen asks: please stop. Its name is TERM. The program can save its work first.",
     "Number nine does not ask. Its name is KILL. The system takes the program away.",
     "The program cannot stop a nine, and it does not even see it.",
     "These are the voice and the light of the cinema.")
step("Grace asks",
     "The terminal: kill -TERM 6. The program: please stop: no new orders. Order 1041 saved, 1042 saved, 1043 saved. Status 143. A small sum: 128 + 15 = 143.",
     "Grace sends fifteen to process number six. The command is called kill, but here it only asks.",
     "The program hears it. It takes no new orders, and it saves the three open ones.",
     "Then it ends, with the status one hundred and forty-three.",
     "This is one hundred and twenty-eight and fifteen. So you can read which message ended it.")
step("Grace uses force",
     "The terminal: kill -KILL 7. Killed, status 137. No order line. 128 + 9 = 137. The three orders of number 7 are gone.",
     "Then she sends nine to process number seven.",
     "No order is saved, and no last line comes. The program had no time for it.",
     "The status is one hundred and thirty-seven: one hundred and twenty-eight and nine.",
     "Grace looks at the last release again. Its status is one hundred and thirty-seven too.",
     "So the shop did not hear the question, or it was too slow.")
step("The shop in a package",
     "A package: Java, the files of the shop, and a start command. Docker starts it and stops it. The terminal: time docker stop -t 10 snapbook: 10.15 seconds, 137. A line of time: TERM at 0, KILL at 10.",
     "The shop runs in a container. This is a package with Java, the files and a start command.",
     "So it runs in the same way on each computer. Docker is the tool that starts and stops it.",
     "To stop it, Docker sends fifteen, and waits for ten seconds. Then it sends nine.",
     "So Docker counts to ten. Grace tries it: ten seconds, and one hundred and thirty-seven.",
     "But Docker asks first. Whom does it ask?")
step("Who is number one?",
     "The terminal: docker exec snapbook ps. Number 1: /bin/sh env/os/start.sh. Number 7, parent 1: java ... Snapbook.java. The tree with two boxes. The arrow with 15 goes to number 1.",
     "She looks at the list inside the container.",
     "Number one is not Java. Number one is a small script: the start script.",
     "Java is number seven, and its parent is number one.",
     "A container has one first process, and Docker sends the message only to this one.",
     "So the fifteen goes to the script, and not to the shop.")
step("The script hears it, and does nothing",
     "start.sh with three lines: echo, java, echo. The shell stands at line 3 and waits for its child. 15 arrives at the shell and stops there, clay. Number 7 works on. At second 10, the 9 ends all.",
     "The script has three lines. The one in the middle starts Java.",
     "The shell made a copy, the copy became Java, and now the shell waits for its child.",
     "The fifteen comes to the shell. But the shell has no plan for it, and it tells nobody.",
     "A normal process ends at a fifteen with no plan. But for number one, the system drops the message.",
     "So Java works on. After ten seconds the nine comes, and it ends all processes of the container.")
step("One word",
     "The same script with one new word before java: exec. The shell does not make a copy: it becomes Java itself. The list: number 1 is java. The arrow with 15 goes directly to the shop.",
     "The cure is one word in the script: exec, directly before Java.",
     "Now the shell does not make a copy. It loads Java over itself.",
     "You know this step: the program changes, and the number stays. So Java is number one.",
     "Grace looks at the list again. The script is gone, and number one is Java.",
     "Now the message goes to the shop itself.")
step("The shop needs a plan",
     "Code of the shutdown hook in a few lines. Then the version with no hook: 0.14 seconds, 143, no order saved, clay. Then with the hook.",
     "But to hear is not enough. First, Grace tests a shop that has no plan for the end.",
     "Java itself hears the fifteen, and it ends in a tenth of a second. But the three orders are gone.",
     "So the program needs a piece of code that runs at the end. In Java, this is a shutdown hook.",
     "It takes no new orders, and then it saves each open one.",
     "Three orders need two hundred milliseconds each. So less than one second is enough.")
step("The stop takes less than a second",
     "The terminal: time docker stop -t 10 snapbook: 0.73 seconds. 143. docker logs: please stop, order 1041 saved, 1042 saved, 1043 saved. Two bars: 10.15 s and 0.73 s.",
     "Now both parts are there, and Grace stops the container again.",
     "It takes zero point seven seconds, in place of ten.",
     "The log has its last lines: three orders, and each one is saved.",
     "And the status is one hundred and forty-three: the shop heard the message.")
step("When Java starts other programs",
     "Left: java is number 1, and five zombies under it, sleep defunct. Right: docker run --init, a small helper is number 1, java is number 7, no zombie. A warning: --init and a script without exec: 0.13 s, and no order saved.",
     "One special case is left. Another Java program starts scripts, and each leaves a child behind.",
     "A child with no parent goes to number one. Here this is Java, and Java never asks for it.",
     "So five zombies stay in the list.",
     "For such a program, Docker has a small helper, the option init. It is number one, and it asks.",
     "It also passes the fifteen on, but only to its own child. So you still need the word exec.")
step("Second by second",
     "Two lines of time from second 0 to second 10. Above, before: 15 at 0, the script does nothing, 9 at 10, three orders lost. Below, after: 15 at 0, no new orders, three orders saved at 0.2, 0.4, 0.6, end at 0.7.",
     "Look at both stops, second by second.",
     "Before: the fifteen comes at zero, and it stops at the script. At ten, the nine ends all.",
     "After: the fifteen comes at zero, directly to Java.",
     "The shop takes no new orders, saves three orders, and ends before the first second is over.",
     "The nine does not come, because nobody is left.")
step("When is this important?",
     "A table with three rows: a program with work in its memory: a hook and exec. Each order is in the database before the answer: a hard end loses nothing. A program that only calculates and can start again: no plan needed.",
     "You need this when a program has work in its memory that nobody else has.",
     "It is better to write each order to the database before you say thank you.",
     "Then a hard end loses no order. This is also the only help when the power goes out.",
     "And a program that only calculates, and that can start again, needs no plan.")
step("Dos and don'ts",
     "The board with the dos and the don'ts. Do: exec before the last program of a start script. Do: save open work in a hook, in less than ten seconds. Do: look at the time and the last log lines of a stop. Don't: start with KILL. Don't: keep paid orders only in memory. Don't: believe a green release.",
     "Do write exec before the main program in a start script, because then it gets the message.",
     "Do save open work at the end, and be quicker than ten seconds, because then the nine comes.",
     "Do look at the time and the log of each stop, because they show if the work is saved.",
     "Do not begin with a nine, because the program cannot save its work.",
     "Do not keep a paid order only in memory, because a power cut sends no message.",
     "And do not trust a green release alone, because it looks only at the new version.")
step("The next release, and your turn",
     "Grace before the wall of folders. The next release: stop 0.7 s, status 143, 0 orders lost. Then the card: Your turn: time docker stop, with one of your containers.",
     "The repaired version is live. At the release after it, its own stop takes less than one second.",
     "No order is lost, and all three customers get their book.",
     "Now it is your turn. Take one container of your own, and stop it with a clock.",
     "Does it need ten seconds? Then it did not hear the message, or its work took too long.")

story = {
 "slug": "os-02", "lesson": "os-02", "title": "Processes and signals", "style": 2,
 "claim": "A program can stop cleanly only if the message “please stop” reaches it. So the first process of a container must be your own program.",
 "idea": "Each release of a photo shop loses two or three paid orders, and each stop takes exactly ten seconds. The cinema shows one time, in steps 3 and 4, a voice, a light, and a room that hears nothing. Then the film builds a process, its parent, fork and exec, the exit status and the two signals. In the container, a script is number one and keeps the message. One word, exec, makes the shop number one, and a shutdown hook saves the orders.",
 "map": [["The signal 15, TERM", "The friendly voice"], ["The signal 9, KILL", "The light goes out"], ["The ten seconds", "The ten minutes between them"], ["The open orders", "The coats"], ["The script that is number one", "The first room, which tells nobody"]],
 "limits": [
  "In a cinema, people see that the light is out. A program that gets a 9 sees nothing: it is gone in the same moment.",
  "Snapbook is a small program of the lab with three orders and 200 ms for each. The outputs are real runs in Docker on Linux.",
  "Ten seconds is the default of docker stop for Linux containers in the documents of Docker. Your Docker can have another number, and Kubernetes waits for 30 seconds.",
  "The ten seconds of the last four releases, and two or three orders of a thousand, are examples.",
  "Some shells load the last command over themselves without the word exec. The script of the film has one more line after Java, so this does not happen."],
 "poster": "1.9", "say": {}, "fine": [],
 "view": {"open": [1], "analogy": [3, 4], "back": [11], "job": [12, 14, 19], "where": [2, 22], "when": [22], "dos": [23],
  "hard": {"what a process is": [5, 6], "how a shell starts a program": [7, 8], "how a program ends": [9, 10], "ask or force": [11, 12, 13], "why the shop hears nothing": [14, 15, 16], "one word and a plan": [17, 18, 19, 21]}},
 "steps": S}
(ROOT / "videos/films/os-02").mkdir(parents=True, exist_ok=True)
(ROOT / "videos/films/os-02/story.json").write_text(json.dumps(story, ensure_ascii=False, indent=1) + "\n")
