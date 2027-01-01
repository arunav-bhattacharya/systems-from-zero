package sfz.cache.l06.demo;

import redis.clients.jedis.RedisClient;
import redis.clients.jedis.params.SetParams;

/** Ask, load, put: four reads of the page of one concert. The database is a stand-in that needs 200 ms. */
public class PageDemo {
    static int questions = 0;

    static String askDatabase(String id) throws InterruptedException {
        questions++;
        Thread.sleep(200);                                     // here: the SQL query for the page
        return "Concert 7, City Hall, 45 euros";
    }

    static String page(RedisClient redis, String id) throws InterruptedException {
        String page = redis.get(id);                           // 1. ask the cache
        if (page == null) {
            page = askDatabase(id);                            // 2. load from the database
            redis.set(id, page, SetParams.setParams().ex(3_600)); // 3. put it into the cache
        }
        return page;
    }

    public static void main(String[] args) throws InterruptedException {
        int port = Integer.parseInt(System.getenv().getOrDefault("REDIS_PORT", "6379"));
        try (RedisClient redis = RedisClient.builder().hostAndPort("localhost", port).build()) {
            redis.del("concert:7");
            for (int i = 1; i <= 4; i++) {
                long start = System.nanoTime();
                String page = page(redis, "concert:7");
                System.out.printf("read %d: %6.1f ms  questions to the database: %d  (%s)%n",
                        i, (System.nanoTime() - start) / 1e6, questions, page);
            }
        }
    }
}
