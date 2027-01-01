package sfz.cache.l06.demo;

import redis.clients.jedis.ConnectionPoolConfig;
import redis.clients.jedis.RedisClient;
import redis.clients.jedis.params.SetParams;
import redis.clients.jedis.util.CompareCondition;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.Semaphore;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;

/**
 * Eight o'clock: many phones ask for one page at the same moment. How many questions reach the database?
 * Arguments: plain | server | lock | early, then the number of phones and of servers.
 */
public class SaleDemo {
    static final String PAGE = "concert:7", LOCK = "lock:concert:7";
    static final AtomicInteger questions = new AtomicInteger();

    /** One server of the shop: 25 connections to the database, and its own list of the pages that it loads now. */
    static final class Server {
        final String name;
        final RedisClient redis;
        final Semaphore connections = new Semaphore(25, true);
        final ConcurrentHashMap<String, CompletableFuture<String>> loading = new ConcurrentHashMap<>();

        Server(int number) {
            name = "server-" + number;
            ConnectionPoolConfig pool = new ConnectionPoolConfig();
            pool.setMaxTotal(32);
            pool.setMaxIdle(32);
            int port = Integer.parseInt(System.getenv().getOrDefault("REDIS_PORT", "6379"));
            redis = RedisClient.builder().hostAndPort("localhost", port).poolConfig(pool).build();
        }

        String loadAndPut() {                                  // one question to the database: 200 ms
            connections.acquireUninterruptibly();              // wait for a free connection
            try {
                questions.incrementAndGet();
                sleep(200);
            } finally {
                connections.release();
            }
            String page = "Concert 7, City Hall, 45 euros";
            redis.set(PAGE, page, SetParams.setParams().ex(3_600));
            return page;
        }

        String plain() {                                       // ask, load, put: nobody knows of the others
            String page = redis.get(PAGE);
            return page != null ? page : loadAndPut();
        }

        String onePerServer() {                                // the first one loads, the others wait for its result
            String page = redis.get(PAGE);
            return page != null ? page : oneOfMany(() -> {
                String again = redis.get(PAGE);                // somebody was quicker?
                return again != null ? again : loadAndPut();
            });
        }

        String onePerShop() {                                  // the same, and one lock in Redis for all servers
            String page = redis.get(PAGE);
            return page != null ? page : oneOfMany(this::loadWithLock);
        }

        String loadWithLock() {
            String me = name + "-" + UUID.randomUUID();        // a name that nobody else has
            while (true) {
                if (redis.set(LOCK, me, SetParams.setParams().nx().px(5_000)) != null) {
                    try {
                        String again = redis.get(PAGE);        // somebody was quicker?
                        return again != null ? again : loadAndPut();
                    } finally {
                        redis.delex(LOCK, CompareCondition.valueEq(me));   // only my own lock
                    }
                }
                sleep(50);                                     // another server loads: look again soon
                String page = redis.get(PAGE);
                if (page != null) return page;
            }
        }

        String beforeTheEnd() {                                // load new in the last ten seconds, and nobody waits
            String page = redis.get(PAGE);
            if (page == null) return onePerShop();
            if (redis.pttl(PAGE) < 10_000) {
                String me = name + "-" + UUID.randomUUID();
                if (redis.set(LOCK, me, SetParams.setParams().nx().px(5_000)) != null) {
                    Thread.startVirtualThread(() -> {
                        try {
                            if (redis.pttl(PAGE) < 10_000) loadAndPut();   // somebody was quicker?
                        } finally {
                            redis.delex(LOCK, CompareCondition.valueEq(me));
                        }
                    });
                }
            }
            return page;                                       // the page that is still there
        }

        private String oneOfMany(java.util.function.Supplier<String> load) {
            CompletableFuture<String> mine = new CompletableFuture<>();
            CompletableFuture<String> first = loading.putIfAbsent(PAGE, mine);
            if (first != null) return first.join();            // somebody loads already: wait for the result
            try {
                String page = load.get();
                mine.complete(page);
                return page;
            } catch (RuntimeException | Error e) {
                mine.completeExceptionally(e);                 // the others must not wait for ever
                throw e;
            } finally {
                loading.remove(PAGE, mine);
            }
        }
    }

    public static void main(String[] args) throws Exception {
        String way = args.length > 0 ? args[0] : "plain";
        int phones = args.length > 1 ? Integer.parseInt(args[1]) : 100;
        int servers = args.length > 2 ? Integer.parseInt(args[2]) : 1;
        List<Server> shop = new ArrayList<>();
        for (int i = 1; i <= servers; i++) shop.add(new Server(i));
        RedisClient redis = shop.get(0).redis;
        try (var evening = Executors.newVirtualThreadPerTaskExecutor()) {   // the servers worked all evening:
            for (int i = 0; i < 20_000; i++) {                              // their connections to Redis are open
                Server server = shop.get(i % servers);
                evening.submit(() -> server.redis.get("another page"));
            }
        }
        redis.del(PAGE, LOCK);
        if (way.equals("early")) redis.set(PAGE, "Concert 7, City Hall, 45 euros", SetParams.setParams().ex(8));

        AtomicLong slowest = new AtomicLong();
        CountDownLatch eight = new CountDownLatch(1);
        try (var threads = Executors.newVirtualThreadPerTaskExecutor()) {
            for (int i = 0; i < phones; i++) {
                Server server = shop.get(i % servers);
                threads.submit(() -> {
                    eight.await();
                    long start = System.nanoTime();
                    switch (way) {
                        case "server" -> server.onePerServer();
                        case "lock" -> server.onePerShop();
                        case "early" -> server.beforeTheEnd();
                        default -> server.plain();
                    }
                    slowest.accumulateAndGet((System.nanoTime() - start) / 1_000_000, Math::max);
                    return null;
                });
            }
            Thread.sleep(300);                                 // all phones are ready
            eight.countDown();
        }
        sleep(way.equals("early") ? 500 : 0);                  // the load beside the work
        System.out.printf("%s, %d phones, %d servers: %d questions, slowest answer %d ms%n",
                way, phones, servers, questions.get(), slowest.get());
        shop.forEach(s -> s.redis.close());
    }

    static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException e) { throw new RuntimeException(e); }
    }
}
