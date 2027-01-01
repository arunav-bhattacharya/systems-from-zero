import java.sql.*;
import java.util.*;

/**
 * The page of Ivo's card, with and without the token. Two databases of up.sh: main (port 55431) and copy A (port 55432).
 * java -cp postgresql-42.7.14.jar brief/runs/repl-03/Page.java [payments]
 */
public class Page {
    static Connection main, copy;
    static final int LIMIT_MS = 200, PAUSE_MS = 10;
    record Answer(int balance, String from, double waitMs) {}

    /** Save the payment in the main database. The answer is the token: the position of the log after the COMMIT. */
    static String pay(long card, int amount) throws SQLException {
        main.setAutoCommit(false);
        try (var a = main.prepareStatement("INSERT INTO payments (card, amount) VALUES (?, ?)"); var b = main.prepareStatement("UPDATE cards SET balance = balance + ? WHERE id = ?")) {
            a.setLong(1, card); a.setInt(2, amount); a.executeUpdate();
            b.setInt(1, amount); b.setLong(2, card); b.executeUpdate();
        }
        main.commit();
        main.setAutoCommit(true);
        try (var st = main.createStatement(); var rs = st.executeQuery("SELECT pg_current_wal_insert_lsn()")) { rs.next(); return rs.getString(1); }
    }

    static boolean ready(String token) throws SQLException {
        try (var st = copy.prepareStatement("SELECT pg_last_wal_replay_lsn() >= ?::pg_lsn")) {
            st.setString(1, token);
            try (var rs = st.executeQuery()) { rs.next(); return rs.getBoolean(1); }
        }
    }

    static String position(Connection db, String f) throws SQLException {
        try (var st = db.createStatement(); var rs = st.executeQuery("SELECT " + f)) { rs.next(); return rs.getString(1); }
    }

    static int balance(Connection db, long card) throws SQLException {
        try (var st = db.prepareStatement("SELECT balance FROM cards WHERE id = ?")) {
            st.setLong(1, card);
            try (var rs = st.executeQuery()) { rs.next(); return rs.getInt(1); }
        }
    }

    /** The cure: wait for the copy, but not longer than the limit. Then ask the main database. */
    static Answer page(long card, String token) throws Exception {
        long start = System.nanoTime();
        while (!ready(token)) {
            if ((System.nanoTime() - start) / 1e6 > LIMIT_MS) return new Answer(balance(main, card), "main", (System.nanoTime() - start) / 1e6);
            Thread.sleep(PAUSE_MS);
        }
        return new Answer(balance(copy, card), "copy", (System.nanoTime() - start) / 1e6);
    }

    static void run(String name, int payments) throws Exception {
        int old = 0, fromMain = 0, wrong = 0, sum = balance(main, 7); var waits = new ArrayList<Double>();
        for (int i = 0; i < payments; i++) {
            String token = pay(7, 1); sum++;
            if (balance(copy, 7) != sum) old++;                       // no token: look at once
            Answer a = page(7, token);
            if (a.balance() != sum) wrong++;
            if (a.from().equals("main")) { fromMain++; if (!name.startsWith("3 s")) System.out.println("   from main: token " + token + ", copy at " + position(copy, "pg_last_wal_replay_lsn()") + ", written on main " + position(main, "pg_current_wal_lsn()")); }
            waits.add(a.waitMs());
        }
        Collections.sort(waits);
        System.out.printf("%s: %d payments. No token: %d old balances. With the token: %d old balances, %d times from main, wait: middle %.0f ms, longest %.0f ms%n",
            name, payments, old, wrong, fromMain, waits.get(payments / 2), waits.get(payments - 1));
    }

    static void delay(String d) throws Exception {
        try (var st = copy.createStatement()) { st.execute("ALTER SYSTEM SET recovery_min_apply_delay = '" + d + "'"); st.execute("SELECT pg_reload_conf()"); }
        Thread.sleep(1_000);
    }

    public static void main(String[] args) throws Exception {
        int n = args.length > 0 ? Integer.parseInt(args[0]) : 1_000;
        main = DriverManager.getConnection("jdbc:postgresql://127.0.0.1:55431/sfz", "sfz", "sfz");
        copy = DriverManager.getConnection("jdbc:postgresql://127.0.0.1:55432/sfz", "sfz", "sfz");
        delay("0");      run("no delay", n);
        delay("50ms");   run("50 ms behind", n / 10);
        delay("3s");     run("3 s behind", n / 10);
        delay("0");      Thread.sleep(3_000);
        String token = pay(7, 50); Answer a = page(7, token);
        System.out.printf("one payment: token %s, balance %d from %s after %.1f ms%n", token, a.balance(), a.from(), a.waitMs());
    }
}
