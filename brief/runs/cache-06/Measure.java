import redis.clients.jedis.*;
import redis.clients.jedis.params.SetParams;
import redis.clients.jedis.util.CompareCondition;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.*;

/** The measurements of the film that are not in the demos: eight o'clock second by second, phones that give up, a second look, and locks that end too early.
 *  Run: brief/runs/cache-06/measure.sh. Four servers, 25 connections each, one question = 200 ms (a stand-in for the database), Redis is real. */
public class Measure {
    static final String PAGE = "concert:7", LOCK = "lock:concert:7";
    static RedisClient[] redis = new RedisClient[4];
    static Semaphore[] line = new Semaphore[4];
    static AtomicInteger questions = new AtomicInteger();
    static AtomicLong lastQuestion = new AtomicLong(), firstPage = new AtomicLong();
    static volatile long zero;
    static long ms() { return (System.nanoTime() - zero) / 1_000_000; }
    static void sleep(long ms) { try { Thread.sleep(ms); } catch (InterruptedException e) { throw new RuntimeException(e); } }

    /** What a server does for one phone. It does not know if the phone is still there. */
    static void serve(int s, boolean secondLook) {
        if (redis[s].get(PAGE) != null) return;
        line[s].acquireUninterruptibly();
        try {
            if (secondLook && redis[s].get(PAGE) != null) return;
            questions.incrementAndGet(); sleep(200);
            lastQuestion.accumulateAndGet(ms(), Math::max);
        } finally { line[s].release(); }
        redis[s].set(PAGE, "page", SetParams.setParams().ex(3600));
        firstPage.compareAndSet(0, ms());
    }

    static void eight(String title, int phones, long giveUp, boolean secondLook) throws Exception {
        redis[0].del(PAGE, LOCK); questions.set(0); lastQuestion.set(0); firstPage.set(0);
        for (int i = 0; i < 4; i++) line[i] = new Semaphore(25, true);
        var start = new CountDownLatch(1); var gaveUp = new AtomicInteger(); var again = new AtomicLong(); var last = new AtomicLong(); var never = new AtomicInteger();
        var perSecond = new AtomicIntegerArray(60); var late = new ArrayList<String>();
        try (var servers = Executors.newVirtualThreadPerTaskExecutor(); var people = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < phones; i++) { int s = i % 4; people.submit(() -> {
                start.await();
                for (int n = 1; n <= 5; n++) {
                    long t = ms(); var answer = servers.submit(() -> serve(s, secondLook));
                    try {
                        answer.get(giveUp, TimeUnit.MILLISECONDS);
                        perSecond.incrementAndGet((int) (ms() / 1000)); last.accumulateAndGet(ms(), Math::max);
                        if (n > 1) again.accumulateAndGet(ms() - t, Math::max);
                        return null;
                    } catch (TimeoutException e) { if (n == 1) gaveUp.incrementAndGet(); }
                }
                never.incrementAndGet(); return null; }); }
            sleep(300); zero = System.nanoTime(); start.countDown();
            for (long at : new long[]{100, 300, 1000, 5000}) { sleep(Math.max(0, at - ms())); long t = ms(); int q = questions.get(); boolean there = redis[1].get(PAGE) != null; late.add("a new phone at " + t + " ms: " + (there ? "the page is there" : "not in the cache")); }
        }
        System.out.println("== " + title);
        System.out.println("questions to the database: " + questions + "   first page in the cache: " + firstPage + " ms   last question ends: " + lastQuestion + " ms   last phone has the page: " + last + " ms");
        var b = new StringBuilder("phones with an answer in each second:"); for (int i = 0; i <= last.get() / 1000; i++) b.append(' ').append(perSecond.get(i)); System.out.println(b);
        if (giveUp < 60_000) System.out.println("phones that gave up after " + giveUp + " ms: " + gaveUp + "   their second try took at most: " + again + " ms   phones with no page after 5 tries: " + never);
        late.forEach(System.out::println);
    }

    /** Server 1 needs 6 seconds, and then the database answers with an error. The lock ends after 5 seconds. Each later loader needs 2 seconds. */
    static void slow(boolean onlyMine) throws Exception {
        redis[0].del(PAGE, LOCK); questions.set(0); var log = Collections.synchronizedList(new ArrayList<String>()); zero = System.nanoTime();
        var t = new ArrayList<Thread>();
        for (int i = 0; i < 4; i++) { int s = i; t.add(Thread.startVirtualThread(() -> {
            String me = "server-" + (s + 1); sleep(s * 20);
            while (redis[s].get(PAGE) == null) {
                if (redis[s].set(LOCK, me, SetParams.setParams().nx().px(5000)) != null) {
                    int q = questions.incrementAndGet(); log.add(String.format("%6d ms  %s has the lock and loads (question %d)", ms(), me, q));
                    sleep(q == 1 ? 6000 : 2000);
                    if (q > 1) redis[s].set(PAGE, "page", SetParams.setParams().ex(3600));
                    String owner = redis[s].get(LOCK);
                    long gone = onlyMine ? redis[s].delex(LOCK, CompareCondition.valueEq(me)) : redis[s].del(LOCK);
                    log.add(String.format("%6d ms  %s: %s. The lock belongs to %s. Deleted: %d", ms(), me, q == 1 ? "an error, no page" : "page in the cache", owner, gone));
                    return;
                }
                sleep(50);
            } })); }
        for (var x : t) x.join();
        System.out.println("== the first loader needs 6 s, the lock ends after 5 s, " + (onlyMine ? "DELEX ... IFEQ: delete only my own lock" : "DEL: delete any lock")); log.stream().sorted().forEach(System.out::println); System.out.println("questions: " + questions);
    }

    /** 4 servers ask for the lock, server 1 takes it and dies. */
    static void dies() throws Exception {
        redis[0].del(PAGE, LOCK); zero = System.nanoTime(); redis[0].set(LOCK, "server-1", SetParams.setParams().nx().px(5000));
        while (redis[1].set(LOCK, "server-2", SetParams.setParams().nx().px(5000)) == null) sleep(50);
        System.out.println("== server 1 dies with the lock: server 2 gets it after " + ms() + " ms"); redis[0].del(LOCK);
    }

    /** A server that missed the page comes to the lock after the first one has finished. Does it load again? */
    static void lookAgain(boolean look) {
        redis[0].del(PAGE, LOCK); int q = 0;
        boolean missed2 = redis[1].get(PAGE) == null;                                        // server 2 looks: nothing
        redis[0].set(LOCK, "server-1", SetParams.setParams().nx().px(5000)); q++; redis[0].set(PAGE, "page", SetParams.setParams().ex(3600)); redis[0].delex(LOCK, CompareCondition.valueEq("server-1"));   // server 1: all done
        if (missed2 && redis[1].set(LOCK, "server-2", SetParams.setParams().nx().px(5000)) != null && !(look && redis[1].get(PAGE) != null)) q++;   // server 2 gets the free lock
        System.out.println("== server 2 comes late to the free lock, " + (look ? "and looks again: " : "and does not look again: ") + q + " questions"); redis[0].del(LOCK);
    }

    public static void main(String[] a) throws Exception {
        for (int i = 0; i < 4; i++) { var p = new ConnectionPoolConfig(); p.setMaxTotal(32); p.setMaxIdle(32); redis[i] = RedisClient.builder().hostAndPort("localhost", Integer.parseInt(System.getenv().getOrDefault("REDIS_PORT", "6379"))).poolConfig(p).build(); }
        eight("warm-up (the first run of Java is slow, so some phones look after the first page is there)", 5000, 600_000, false);
        for (int i = 1; i <= 3; i++) eight("5,000 phones, all wait, run " + i, 5000, 600_000, false);
        for (int i = 1; i <= 3; i++) eight("5,000 phones, each gives up after 5 s and asks again, run " + i, 5000, 5000, false);
        for (int i = 1; i <= 3; i++) eight("5,000 phones, each server looks again after the line for a connection, run " + i, 5000, 600_000, true);
        dies(); lookAgain(false); lookAgain(true); slow(false); slow(true);
        for (var r : redis) r.close();
    }
}
