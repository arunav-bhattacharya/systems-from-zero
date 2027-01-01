#!/usr/bin/env bash
# Each output that the film of os-02 shows. Run from the labs folder: bash ../brief/runs/os-02/film.sh > ../brief/runs/os-02/film.log 2>&1
R="docker run -v $PWD:/labs -v $PWD/../brief/runs/os-02:/runs -w /labs"
$R --rm sfz-labbox:1 bash /runs/box.sh
stopit() { # name, start command
  docker rm -f snapbook > /dev/null 2>&1; $R -d --name snapbook "${@:2}" > /dev/null; sleep 4
  echo "\$ docker exec snapbook ps -o pid,ppid,cmd -A"; docker exec snapbook ps -o pid,ppid,cmd -A
  echo "\$ time docker stop -t 10 snapbook"; ( TIMEFORMAT='%2R seconds'; time docker stop -t 10 snapbook )
  echo "\$ docker inspect -f '{{.State.ExitCode}}' snapbook"; docker inspect -f '{{.State.ExitCode}}' snapbook
  echo "\$ docker logs snapbook"; docker logs snapbook; docker rm snapbook > /dev/null; }
echo "== 5 start.sh starts java"; cat env/os/start.sh; stopit a sfz-labbox:1 env/os/start.sh
echo "== 6 exec java"; cat env/os/start-exec.sh; stopit b sfz-labbox:1 env/os/start-exec.sh
echo "== 7 exec java, and no hook"; stopit c sfz-labbox:1 java os/src/demo/java/sfz/os/l02/demo/Snapbook.java nohook
echo "== 8 --init in front of the script"; stopit d --init sfz-labbox:1 env/os/start.sh
echo "== 9 Orphaner"; $R --rm sfz-labbox:1 java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5; $R --rm --init sfz-labbox:1 java os/src/demo/java/sfz/os/l02/demo/Orphaner.java 5
