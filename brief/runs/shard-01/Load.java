import java.security.MessageDigest;
import java.sql.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/**
 * New payments for the four servers of up.sh. The program chooses the server of each payment, in one of four ways.
 * java -cp postgresql-42.7.14.jar Load.java WAY WHEN RATE SECONDS [sale]
 * WAY   by_date, by_hash, by_shop, by_list, by_own (as by_list, and shop 42 alone on server 5), one (all to server 1), big (all to the server "big")     WHEN  today, or year: each payment gets a random day of the last year, as in the test of Alice
 * RATE  payments that come in each second, or 0: as many as possible     sale  so many times more payments for shop 42
 */
public class Load {
    static final int FIRST_PORT = 55440;        // server 1 has the port 55441
    static final double CPU = Double.parseDouble(System.getenv().getOrDefault("CPU", "0.7"));     // the processors of one server
    static final int WORKERS = Integer.parseInt(System.getenv().getOrDefault("WORKERS", "24"));   // the connections to one server
    static int servers = 4;
    static final Map<Integer, Integer> list = new HashMap<>();      // shop to server, for by_list

    /** A number from 0 to 65,535 for a text: the first two bytes of its MD5. The same as the function hash() in make.sql. */
    static int hash(String text) {
        try { byte[] b = MessageDigest.getInstance("MD5").digest(text.getBytes()); return (b[0] & 255) * 256 + (b[1] & 255); }
        catch (Exception e) { throw new RuntimeException(e); }
    }
    static int byDate(LocalDate day) { return (day.getMonthValue() - 1) / 3 + 1; }
    static int byHash(long payment) { return hash("" + payment) % 4 + 1; }
    static int byShop(int shop) { return hash("" + shop) % 4 + 1; }

    static int[] ids = new int[1000]; static double[] upto = new double[1000], share = new double[1000];
    static void shops(double sale) {        // the sizes of make.sql: the largest shop is 42, with 13.4 of 100 payments
        double sum = 0, h = 0;
        for (int k = 1; k <= 1000; k++) { ids[k - 1] = k == 1 ? 42 : k == 42 ? 1 : k; share[k - 1] = 1.0 / k * (k == 1 ? sale : 1); sum += share[k - 1]; }
        for (int k = 0; k < 1000; k++) { share[k] /= sum; h += share[k]; upto[k] = h; }
        upto[999] = 1.1;
    }
    /** The list of the shops: the largest shop first, each one to the server with the least payments until now. own = true: shop 42 alone on server 5. */
    static double[] makeList(boolean own) {
        double[] work = new double[6];
        for (int k = 0; k < 1000; k++) {
            int best = 1;
            for (int s = 2; s <= 4; s++) if (work[s] < work[best] - 1e-12) best = s;
            if (own && ids[k] == 42) best = 5;
            list.put(ids[k], best); work[best] += share[k];
        }
        return work;
    }
    static int shopOf(double x) { int i = Arrays.binarySearch(upto, x); return ids[i < 0 ? -i - 1 : i + 1]; }

    static boolean big;             // all payments to one server: "big", with the port 55449
    static String url(int s) { return "jdbc:postgresql://127.0.0.1:" + (big ? 55449 : FIRST_PORT + s) + "/sfz"; }
    static long cpu(int s) throws Exception {
        var p = new ProcessBuilder("docker", "exec", "sfz-shard01-" + (big ? "big" : "" + s), "cat", "/sys/fs/cgroup/cpu.stat").start();
        return Long.parseLong(new String(p.getInputStream().readAllBytes()).split("\\s+")[1]);
    }

    public static void main(String[] a) throws Exception {
        if (a[0].equals("list")) { shops(1); makeList(false); for (int id : ids) System.out.println(id + "," + list.get(id)); return; }     // the list of the shops, for move.sh
        String way = a[0]; boolean year = a[1].equals("year"); int rate = Integer.parseInt(a[2]), seconds = Integer.parseInt(a[3]);
        double sale = a.length > 4 ? Double.parseDouble(a[4]) : 1; boolean own = way.equals("by_own"); big = way.equals("big"); boolean one = big || way.equals("one");
        shops(1); makeList(own); shops(sale); if (own) servers = 5; if (one) servers = 1;
        String table = own ? "by_list" : one ? "by_date" : way;
                var saved = new AtomicIntegerArray(6); var next = new AtomicLong(3_000_000); var errors = new AtomicInteger();
        @SuppressWarnings("unchecked") ConcurrentLinkedQueue<double[]>[] times = new ConcurrentLinkedQueue[6];
        for (int i = 0; i < 6; i++) times[i] = new ConcurrentLinkedQueue<>();
        // each server has its own workers and its own line: a slow server holds only its own payments
        record Pay(long id, int shop, LocalDate day, long due) {}
        @SuppressWarnings("unchecked") LinkedBlockingQueue<Pay>[] line = new LinkedBlockingQueue[6];
        for (int i = 1; i <= servers; i++) line[i] = new LinkedBlockingQueue<>(rate == 0 ? 64 : Integer.MAX_VALUE);
        var stop = new AtomicBoolean(); var threads = new ArrayList<Thread>(); var go = new CountDownLatch(1);
        for (int s = 1; s <= servers; s++) for (int w = 0; w < WORKERS; w++) {
            final int me = s; var c = DriverManager.getConnection(url(s), "sfz", "sfz");
            var t = new Thread(() -> {
                try (var st = c.prepareStatement("INSERT INTO " + table + ".payments (id, shop_id, invoice, amount, paid_at) VALUES (?, ?, ?, ?, ?)")) {
                    go.await();
                    while (!stop.get()) {
                        Pay p = line[me].poll(20, TimeUnit.MILLISECONDS); if (p == null) continue;
                        st.setLong(1, p.id); st.setInt(2, p.shop); st.setInt(3, (int) p.id); st.setInt(4, 50); st.setObject(5, p.day.atTime(12, 0).atOffset(ZoneOffset.UTC));
                        st.executeUpdate(); saved.incrementAndGet(me);
                        times[me].add(new double[] { p.shop, (System.nanoTime() - p.due) / 1e6 });
                    }
                    c.close();
                } catch (Exception e) { if (errors.getAndIncrement() == 0) e.printStackTrace(); }
            });
            threads.add(t); t.start();
        }
        LocalDate today = LocalDate.of(2026, 10, 5), from = LocalDate.of(2025, 10, 1);
        var rnd = new Random(1); int[] came = new int[6]; long[] cpu0 = new long[6];
        for (int s = 1; s <= servers; s++) cpu0[s] = cpu(s);
        long t0 = System.nanoTime(), end = t0 + seconds * 1_000_000_000L, n = 0; go.countDown();
        while (System.nanoTime() < end) {
            long due = System.nanoTime();
            if (rate > 0) { due = t0 + n * 1_000_000_000L / rate; if (due > System.nanoTime()) { Thread.sleep(0, 200_000); continue; } }
            long id = next.getAndIncrement(); int shop = shopOf(rnd.nextDouble()); LocalDate day = year ? from.plusDays(rnd.nextInt(365)) : today; n++;
            int s = switch (way) { case "by_date" -> byDate(day); case "by_hash" -> byHash(id); case "by_shop" -> byShop(shop); case "one", "big" -> 1; default -> list.get(shop); };
            came[s]++; line[s].put(new Pay(id, shop, day, due));
        }
        double sec = (System.nanoTime() - t0) / 1e9; int[] done = new int[6]; double[] busy = new double[6];
        for (int s = 1; s <= servers; s++) done[s] = saved.get(s);
        for (int s = 1; s <= servers; s++) busy[s] = (cpu(s) - cpu0[s]) / 1e6 / ((System.nanoTime() - t0) / 1e9) / CPU * 100;
        stop.set(true); for (var t : threads) t.join();
        int all = Arrays.stream(done).sum(), c = Arrays.stream(came).sum();
        System.out.printf("%s, days: %s, %s%s: saved %,.0f in a second%s%n", way, a[1], rate == 0 ? "as many as possible" : String.format("%,d come in each second", rate), sale == 1 ? "" : ", shop 42 with " + a[4] + " times its payments", all / sec, rate == 0 ? "" : String.format(", %,d still wait after %d s", c - all, seconds));
        System.out.printf("  %-9s %12s %14s %8s %14s%n", "server", "of 100 new", "saved / s", "busy %", "middle wait ms");
        for (int s = 1; s <= servers; s++) {
            double[] w = times[s].stream().mapToDouble(x -> x[1]).sorted().toArray();
            System.out.printf("  %-9d %12.1f %14.0f %8.0f %14s%n", s, 100.0 * came[s] / c, done[s] / sec, Math.min(100, busy[s]), w.length == 0 || rate == 0 ? "-" : String.format("%.1f", w[w.length / 2]));
        }
        if (sale > 1 || own) { var o = new ArrayList<Double>(); int home = list.get(42), side = own ? 1 : home; for (var x : times[side]) if (x[0] != 42) o.add(x[1]); Collections.sort(o); System.out.printf("  the other shops on server %d: middle wait %.1f ms, 99 of 100 below %.1f ms%n", side, o.get(o.size() / 2), o.get(o.size() * 99 / 100)); }
        if (errors.get() > 0) System.out.println("  errors: " + errors.get());
        if (System.getenv("KEEP") == null) for (int s = 1; s <= servers; s++) try (var k = DriverManager.getConnection(url(s), "sfz", "sfz"); var st = k.createStatement()) { st.execute("DELETE FROM " + table + ".payments WHERE id >= 3000000"); st.execute("VACUUM ANALYZE " + table + ".payments"); st.execute("CHECKPOINT"); }
    }
}
