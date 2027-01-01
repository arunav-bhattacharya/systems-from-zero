#!/usr/bin/env bash
# Each output that the film of os-07 shows. Run from the labs folder: bash ../brief/runs/os-07/film.sh > ../brief/runs/os-07/film.log 2>&1
P=os/src/demo/java/sfz/os/l07/demo; I=sfz-labbox:1
photos() { # memory of the container, command
  docker rm -f photos > /dev/null 2>&1; echo "\$ docker run --memory $1 ... ${*:2}"
  docker run --name photos --memory $1 --memory-swap $1 -v "$PWD":/labs -w /labs $I "${@:2}" > /tmp/out.txt 2>&1
  (( $(wc -l < /tmp/out.txt) > 14 )) && { head -2 /tmp/out.txt; echo ...; }; tail -n 9 /tmp/out.txt; echo
  echo "\$ docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' photos"; docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' photos; }
box() { docker run --rm ${2:+--memory $2 --memory-swap $2} -v "$PWD":/labs -w /labs $I bash -c "gcc -O2 -o /tmp/cow os/c/l07/cow.c; gcc -O2 -o /tmp/promise os/c/l07/promise.c; $1"; }
echo "== 1 ten photos in the test"; photos 1g java -Xmx800m $P/Poster.java 10
echo "== 2 the night"; photos 1g java -Xmx800m $P/Poster.java 2400
echo "== 3 cow"; box '/tmp/cow 512 4; /tmp/cow 512 4 | grep -e memcpy -e returned'
echo "== 4 a file in memory"; box "java $P/MapFile.java"
echo "== 5 two promises of 12 GB, and one of 100 GB"; box '/tmp/promise 12 0 6 & sleep 2; /tmp/promise 12 0; wait; /tmp/promise 100 0'
echo "== 6 a limit of 256 MB"; box 'cat /sys/fs/cgroup/memory.max /sys/fs/cgroup/memory/memory.limit_in_bytes 2> /dev/null; /tmp/promise 4 1024; echo "status $?"; grep -h oom_kill /sys/fs/cgroup/memory.events /sys/fs/cgroup/memory/memory.oom_control 2> /dev/null' 256m
echo "== 7 who must leave"; box '/tmp/promise 1 160 20 > /dev/null & big=$!; sleep 2; ps -o pid,rss,cmd; /tmp/promise 1 128; echo "the small one: status $?"; wait $big; echo "the large one: status $?"' 256m
echo "== 8 the heap is full, then the container is full"; photos 256m java $P/Hog.java; photos 256m java -Xmx1g $P/Hog.java
echo "== 9 the full process at night"; photos 1g java -Xmx800m $P/Poster.java 2400 watch
echo "== 9b ten photos"; photos 1g java -Xmx800m $P/Poster.java 10 watch
echo "== 10 the cure: a container of 1536 MB"; photos 1536m java -Xmx800m $P/Poster.java 2400 watch; photos 1536m java -Xmx800m $P/Poster.java 2400
docker rm photos > /dev/null
