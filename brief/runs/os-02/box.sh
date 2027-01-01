# the part of film.sh that runs inside the lab box (bash is number 1)
c() { echo "box\$ $*"; "$@"; echo "   -> $?"; }
S=os/src/demo/java/sfz/os/l02/demo/Snapbook.java
echo "== 1 two programs, two numbers"
java $S & java $S & sleep 3
ps -o pid,ppid,stat,cmd
echo "== 2 a small shell"
gcc -O2 -o /tmp/tinysh os/c/l02/tinysh.c
printf 'ls os\nls /nope\nls os > /tmp/list.txt\ncat /tmp/list.txt\nexit\n' | /tmp/tinysh
printf 'ls os > /tmp/list.txt\nexit\n' | strace -f -o /tmp/sh.txt -e trace=clone,openat,dup2,dup3,execve,wait4 /tmp/tinysh > /dev/null
grep -v -e ENOENT -e '\.so' /tmp/sh.txt
echo "== 3 ask: TERM, and force: KILL"
set -- $(pgrep -f Snapbook.java); echo "numbers: $*"
echo "box\$ kill -TERM $1"; kill -TERM $1; wait $1; echo "status $?"
echo "box\$ kill -KILL $2"; kill -KILL $2; wait $2; echo "status $?"
echo "== 4 a zombie"
gcc -O2 -o /tmp/zombie os/c/l02/zombie.c; /tmp/zombie 3 & sleep 1; ps -o pid,ppid,stat,cmd; sleep 3; ps -o pid,ppid,stat,cmd
gcc -O2 -o /tmp/orphan os/c/l02/orphan.c; /tmp/orphan; sleep 3
