# Lesson txn-02: three consoles of PostgreSQL (or two of MySQL) in one terminal. It needs the function `db` of the first box of the page.
#   source sql/src/demo/resources/sfz/txn/l02/demo/consoles.sh      (in the labs folder, in bash or zsh)
#   consoles                 open the first, the second and the third console, all new
#   consoles mysql           the same with MySQL. It needs the function `my`
#   first  "SELECT 1;"       send one command to the first console, and print its answer. Also: second, third
#   first_waits "..."        send a command that must wait for another console, and do not wait for its answer. Also: second_waits
#   first_goes_on            print the answer that comes now. Also: second_goes_on
#   kill_first               stop the program of the first console in the middle (kill -9), and open a new one
#   close_consoles           close all
# Each console is one connection and it stays open. So a BEGIN in one of them is open until its COMMIT.
CONSOLES=$(mktemp -d)
CONSOLE_KIND=postgres

_open_console() {  # name
  [ -p "$CONSOLES/$1.in" ] || mkfifo "$CONSOLES/$1.in"
  : > "$CONSOLES/$1.out"
  case $1 in first) exec 7<>"$CONSOLES/first.in";; second) exec 8<>"$CONSOLES/second.in";; third) exec 9<>"$CONSOLES/third.in";; esac
  if [ "$CONSOLE_KIND" = mysql ]; then
    ( my exec -T db sh -c "echo \$\$ > /tmp/console-$1; exec mysql -n -t -vv --force course 2>&1" < "$CONSOLES/$1.in" > "$CONSOLES/$1.out" 2>&1 & )
    _ask "$1" "SELECT 1;" > /dev/null
  else
    ( db exec -T db sh -c "echo \$\$ > /tmp/console-$1; exec psql -X -q -U sfz -d greenleaf -P pager=off 2>&1" < "$CONSOLES/$1.in" > "$CONSOLES/$1.out" 2>&1 & )
    _ask "$1" "\\set QUIET off" > /dev/null
  fi
}

_send() {  # name, command: send it, with a mark behind it
  _mark="done-$RANDOM-$RANDOM"
  wc -l < "$CONSOLES/$1.out" > "$CONSOLES/$1.from"
  echo "$_mark" > "$CONSOLES/$1.mark"
  if [ "$CONSOLE_KIND" = mysql ]; then _line="\\! echo $_mark"; else _line="\\echo $_mark"; fi
  case $1 in first) printf '%s\n%s\n' "$2" "$_line" >&7;; second) printf '%s\n%s\n' "$2" "$_line" >&8;; third) printf '%s\n%s\n' "$2" "$_line" >&9;; esac
}

_answer() {  # name: wait for the mark, and print what stands before it
  _mark=$(cat "$CONSOLES/$1.mark"); _n=0
  until grep -q "$_mark" "$CONSOLES/$1.out"; do
    sleep 0.05; _n=$((_n + 1))
    if [ $_n -gt 200 ]; then echo "(no answer after 10 seconds: this console waits)"; return; fi
  done
  tail -n "+$(($(cat "$CONSOLES/$1.from") + 1))" "$CONSOLES/$1.out" | grep -v "$_mark" | sed -e '/^$/d' -e '/^--------------$/,/^--------------$/d' -e '/^Bye$/d'
}

_ask() { _send "$1" "$2"; _answer "$1"; }

_waits() {  # name, command: send it, and look after half a second if an answer is there
  printf '%s> %s\n' "$1" "$2"; _send "$1" "$2"; sleep 0.5
  if grep -q "$_mark" "$CONSOLES/$1.out"; then _answer "$1"; else echo "(no answer: this console waits)"; fi
}

_goes_on() { echo "$1> (goes on)"; _answer "$1"; }

_kill_console() {
  if [ "$CONSOLE_KIND" = mysql ]; then _where=my; else _where=db; fi
  $_where exec -T db sh -c "kill -9 \$(cat /tmp/console-$1) 2>/dev/null; rm -f /tmp/console-$1" < /dev/null > /dev/null 2>&1; sleep 0.3
}

first()  { printf 'first> %s\n' "$1";  _ask first "$1"; }
second() { printf 'second> %s\n' "$1"; _ask second "$1"; }
third()  { printf 'third> %s\n' "$1";  _ask third "$1"; }
first_waits()    { _waits first "$1"; }
second_waits()   { _waits second "$1"; }
first_goes_on()  { _goes_on first; }
second_goes_on() { _goes_on second; }
close_consoles() { _kill_console first; _kill_console second; _kill_console third; }
consoles() { close_consoles; if [ "$1" = mysql ]; then CONSOLE_KIND=mysql; else CONSOLE_KIND=postgres; fi; _open_console first; _open_console second; _open_console third; }
kill_first() { echo "first> (killed)"; _kill_console first; _open_console first; }
