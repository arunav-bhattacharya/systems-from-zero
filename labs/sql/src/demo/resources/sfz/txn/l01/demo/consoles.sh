# Lesson txn-01: two consoles of PostgreSQL in one terminal. It needs the function `db` of the first box of the page.
#   source sql/src/demo/resources/sfz/txn/l01/demo/consoles.sh      (in the labs folder, in bash or zsh)
#   consoles            open the first and the second console, both new
#   first  "SELECT 1;"  send one command to the first console, and print its answer
#   second "SELECT 1;"  the same for the second console
#   kill_first          stop the program of the first console in the middle (kill -9), and open a new one
#   close_consoles      close both
# Each console is one connection and it stays open. So a BEGIN in one of them is open until its COMMIT.
CONSOLES=$(mktemp -d)

_open_console() {  # name
  [ -p "$CONSOLES/$1.in" ] || mkfifo "$CONSOLES/$1.in"
  : > "$CONSOLES/$1.out"
  if [ "$1" = first ]; then exec 7<>"$CONSOLES/first.in"; else exec 8<>"$CONSOLES/second.in"; fi
  ( db exec -T db sh -c "echo \$\$ > /tmp/console-$1; exec psql -X -q -U sfz -d fernpay -P pager=off 2>&1" \
      < "$CONSOLES/$1.in" > "$CONSOLES/$1.out" 2>&1 & )
  _ask "$1" "\\set QUIET off" > /dev/null
}

_ask() {  # name, command: send it, wait for its answer, print the answer
  _from=$(wc -l < "$CONSOLES/$1.out")
  _mark="done-$RANDOM-$RANDOM"
  if [ "$1" = first ]; then printf '%s\n\\echo %s\n' "$2" "$_mark" >&7; else printf '%s\n\\echo %s\n' "$2" "$_mark" >&8; fi
  _n=0
  until grep -q "$_mark" "$CONSOLES/$1.out"; do
    sleep 0.05; _n=$((_n + 1))
    if [ $_n -gt 200 ]; then echo "(no answer after 10 seconds: this console waits)"; return; fi
  done
  tail -n "+$((_from + 1))" "$CONSOLES/$1.out" | grep -v "$_mark" | sed '/^$/d'
}

_kill_console() { db exec -T db sh -c "kill -9 \$(cat /tmp/console-$1) 2>/dev/null; rm -f /tmp/console-$1" < /dev/null > /dev/null 2>&1; sleep 0.3; }

first()  { echo "first>  $1"; _ask first "$1"; }
second() { echo "second> $1"; _ask second "$1"; }
close_consoles() { _kill_console first; _kill_console second; }
consoles() { close_consoles; _open_console first; _open_console second; }
kill_first() { echo "first>  (killed)"; _kill_console first; _open_console first; }
