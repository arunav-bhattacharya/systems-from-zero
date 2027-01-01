package sfz.enc.l03.demo;

import java.sql.Connection;
import java.util.Random;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.atomic.AtomicReference;

/**
 * A switch is one row of a table. Six copies of a program ask for it every 5 seconds, and keep the answer in memory.
 * The demo sets the switch on and then off, and shows when each copy knows it.
 */
public class SwitchDemo {
    static final int COPIES = 6, EVERY_MS = 5_000;

    /** One turn of the switch: what we wait for, when it began, and who has seen it. */
    record Turn(boolean on, long start, CountDownLatch seen) {}
    static final AtomicReference<Turn> turn = new AtomicReference<>();

    static void copy(int no, int firstWait) {
        boolean known = false;
        try (Connection db = SaveDemo.open(); var st = db.prepareStatement("SELECT is_on FROM switches WHERE name = 'phone_from_column'")) {
            Thread.sleep(firstWait);
            while (true) {
                boolean now;
                try (var rs = st.executeQuery()) { rs.next(); now = rs.getBoolean(1); }
                if (now != known) {
                    known = now;                                   // from here, this copy works in the other way
                    Turn t = turn.get();
                    System.out.printf("copy %d: %-3s after %.1f s%n", no, now ? "on" : "off", (System.nanoTime() - t.start()) / 1e9);
                    t.seen().countDown();
                }
                Thread.sleep(EVERY_MS);
            }
        } catch (Exception e) { throw new IllegalStateException(e); }
    }

    static void set(Connection db, boolean on) throws Exception {
        Turn t = new Turn(on, System.nanoTime(), new CountDownLatch(COPIES));
        turn.set(t);
        try (var st = db.createStatement()) { st.executeUpdate("UPDATE switches SET is_on = " + on + " WHERE name = 'phone_from_column'"); }
        t.seen().await();
    }

    public static void main(String[] args) throws Exception {
        try (Connection db = SaveDemo.open()) {
            try (var st = db.createStatement()) {
                st.execute("CREATE TABLE IF NOT EXISTS switches (name text PRIMARY KEY, is_on boolean NOT NULL)");
                st.execute("INSERT INTO switches VALUES ('phone_from_column', false) ON CONFLICT (name) DO UPDATE SET is_on = false");
            }
            Random dice = new Random();
            for (int i = 1; i <= COPIES; i++) {
                int no = i, wait = dice.nextInt(EVERY_MS);         // the copies did not start at the same moment
                Thread t = new Thread(() -> copy(no, wait));
                t.setDaemon(true);
                t.start();
            }
            Thread.sleep(EVERY_MS + 500);
            set(db, true);
            Thread.sleep(1_000);
            set(db, false);
        }
    }
}
