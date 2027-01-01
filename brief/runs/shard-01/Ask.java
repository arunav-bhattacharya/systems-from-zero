import java.sql.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.stream.*;

/**
 * The ten questions of the app, for three ways to split the same 2,000,000 payments. For each question: the servers that the program must ask, the answer, and the time.
 * java -cp postgresql-42.7.14.jar Ask.java [times] [first letters of one question] [ms]: with ms, server 3 is slow on purpose
 */
public class Ask {
    static int slow = 0;      // server 3 waits so many ms before each answer, on purpose
    static Connection[] db = new Connection[5];
    static final ExecutorService four = Executors.newFixedThreadPool(4);
    record Q(String name, String sql, String date, String hash) {}       // date, hash: one or all. By shop: one, if the question names the shop

    static final List<Q> TEN = List.of(
        new Q("1 save a payment", "INSERT INTO T (id, shop_id, invoice, amount, paid_at) VALUES (?, 55, 9000000, 20, '2026-10-05 12:00+00')", "one", "one"),
        new Q("2 the payments of 20 August", "SELECT count(*), max(id) FROM (SELECT id FROM T WHERE shop_id = 55 AND paid_at >= '2026-08-20' AND paid_at < '2026-08-21' ORDER BY paid_at DESC LIMIT 20) x", "one", "all"),
        new Q("3 the sum of March", "SELECT count(*), sum(amount) FROM T WHERE shop_id = 55 AND paid_at >= '2026-03-01' AND paid_at < '2026-04-01'", "one", "all"),
        new Q("4 one payment by its number", "SELECT count(*), sum(amount) FROM T WHERE shop_id = 55 AND id = ID", "all", "one"),
        new Q("5 give money back", "UPDATE T SET refunded = 5 WHERE shop_id = 55 AND id = ID", "all", "one"),
        new Q("6 is invoice ID paid already?", "SELECT count(*), sum(id) FROM T WHERE shop_id = 55 AND invoice = ID", "all", "all"),
        new Q("7 the 20 largest of the year", "SELECT count(*), sum(amount) FROM (SELECT amount FROM T WHERE shop_id = 55 ORDER BY amount DESC LIMIT 20) x", "all", "all"),
        new Q("8 all payments of the year", "SELECT count(*), sum(id) FROM (SELECT * FROM T WHERE shop_id = 55 ORDER BY paid_at) x", "all", "all"),
        new Q("9 all money that went back", "SELECT count(*), sum(refunded) FROM T WHERE shop_id = 55 AND refunded > 0", "all", "all"),
        new Q("10 all shops, 3 March", "SELECT count(*), sum(amount) FROM T WHERE paid_at >= '2026-03-03' AND paid_at < '2026-03-04'", "one", "all"));

    static long[] one(int s, String sql, boolean write, Long newId) throws SQLException {
        if (slow > 0 && s == 3) try (var st = db[s].createStatement()) { st.execute("SELECT pg_sleep(" + slow / 1000.0 + ")"); }
        try (var st = db[s].prepareStatement(sql)) {
            if (newId != null) st.setLong(1, newId);
            if (write) return new long[] { st.executeUpdate(), 0 };
            try (var rs = st.executeQuery()) { rs.next(); return new long[] { rs.getLong(1), rs.getLong(2) }; }
        }
    }
    static List<Integer> servers(Q q, String way, long id) {
        String how = switch (way) { case "by_date" -> q.date; case "by_hash" -> q.hash; default -> q.name.startsWith("10") ? "all" : "one"; };
        if (how.equals("all")) return List.of(1, 2, 3, 4);
        return List.of(switch (way) { case "by_hash" -> Load.byHash(id); case "by_shop" -> Load.byShop(55);
            default -> q.name.startsWith("1 ") ? 4 : q.name.startsWith("2 ") ? 3 : 1; });
    }
    public static void main(String[] a) throws Exception {
        int times = a.length > 0 ? Integer.parseInt(a[0]) : 200; String only = a.length > 1 ? a[1] : ""; slow = a.length > 2 ? Integer.parseInt(a[2]) : 0;
        for (int s = 1; s <= 4; s++) { db[s] = DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + (55440 + s) + "/sfz", "sfz", "sfz"); }
        long id; try (var st = db[1].createStatement(); var rs = st.executeQuery("SELECT min(id) FROM by_date.payments WHERE shop_id = 55")) { rs.next(); id = rs.getLong(1); }
        System.out.printf("shop 55, payment %d%n%-32s", id, "question"); for (String w : List.of("by_date", "by_hash", "by_shop")) System.out.printf("%-26s", w); System.out.println();
        for (Q q : TEN) {
            if (!q.name.startsWith(only)) continue;
            System.out.printf("%-32s", q.name.replace("ID", "" + id)); boolean write = !q.sql.startsWith("SELECT"), insert = q.sql.startsWith("INSERT"); var answers = new TreeSet<String>();
            for (String way : List.of("by_date", "by_hash", "by_shop")) {
                String sql = q.sql.replace("FROM T", "FROM " + way + ".payments").replace("INTO T", "INTO " + way + ".payments").replace("UPDATE T", "UPDATE " + way + ".payments").replace("ID", "" + id);
                double[] ms = new double[times]; int asked = 0; long n = 0, sum = 0;
                for (int i = 0; i < times + 5; i++) {
                    Long fresh = insert ? 9_000_000L + i : null; var to = servers(q, way, insert ? fresh : id); asked = to.size();
                    long t = System.nanoTime(); n = 0; sum = 0;
                    if (to.size() == 1) { long[] r = one(to.get(0), sql, write, fresh); n = r[0]; sum = r[1]; }
                    else { var f = new ArrayList<Future<long[]>>(); for (int s : to) f.add(four.submit(() -> one(s, sql, write, null))); for (var x : f) { long[] r = x.get(); n += r[0]; sum += r[1]; } }
                    if (i >= 5) ms[i - 5] = (System.nanoTime() - t) / 1e6;
                    if (insert) for (int s : to) try (var st = db[s].createStatement()) { st.execute("DELETE FROM " + way + ".payments WHERE id >= 9000000"); }
                }
                Arrays.sort(ms); System.out.printf("%d server%s %6.1f ms%s", asked, asked == 1 ? " " : "s", ms[times / 2], "        "); 
                answers.add(q.name.startsWith("2 ") || q.name.startsWith("7") ? "-" : n + " rows, " + sum);
            }
            System.out.println(answers);
        }
        four.shutdown(); for (int s = 1; s <= 4; s++) db[s].close();
    }
}
