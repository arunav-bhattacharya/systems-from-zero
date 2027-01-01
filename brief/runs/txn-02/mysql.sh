#!/usr/bin/env bash
# The same two sales in MySQL 8.4, with the normal level.  bash mysql.sh > mysql.log 2>&1
cd "$(dirname "$0")"; source lib.sh; mysql_up; source $L02/consoles.sh; consoles mysql
R="WHERE id = 7"
first "SELECT VERSION(), @@transaction_isolation;"
first "CREATE TABLE plants (id INT PRIMARY KEY, name VARCHAR(20), n INT);"; first "INSERT INTO plants VALUES (7, 'rose', 10);"
say "1 the program calculates"
first "START TRANSACTION;"; first "SELECT n FROM plants $R;"; second "START TRANSACTION;"; second "SELECT n FROM plants $R;"
first "UPDATE plants SET n = 7 $R;"; second_waits "UPDATE plants SET n = 8 $R;"; first "COMMIT;"; second_goes_on; second "COMMIT;"; first "SELECT n FROM plants $R;"
say "2 the database calculates, also with an old snapshot"; first "UPDATE plants SET n = 10 $R;" > /dev/null; echo "(10 again)"
second "START TRANSACTION;"; second "SELECT n FROM plants $R;"; first "UPDATE plants SET n = n - 3 $R;"; second "SELECT n FROM plants $R;"; second "UPDATE plants SET n = n - 2 $R;"; second "SELECT n FROM plants $R;"; second "COMMIT;"
say "3 lock at the read"; first "UPDATE plants SET n = 10 $R;" > /dev/null; echo "(10 again)"
first "START TRANSACTION;"; first "SELECT n FROM plants $R FOR UPDATE;"; second "START TRANSACTION;"; second_waits "SELECT n FROM plants $R FOR UPDATE;"; first "UPDATE plants SET n = 7 $R;"; first "COMMIT;"; second_goes_on; second "UPDATE plants SET n = 5 $R;"; second "COMMIT;"; first "SELECT n FROM plants $R;"
close_consoles; docker rm -fv $M > /dev/null
echo; echo "== end of mysql.sh"
