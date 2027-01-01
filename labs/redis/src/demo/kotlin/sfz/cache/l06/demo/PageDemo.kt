package sfz.cache.l06.demo

import redis.clients.jedis.RedisClient
import redis.clients.jedis.params.SetParams

/** Ask, load, put: four reads of the page of one concert. The database is a stand-in that needs 200 ms. */
private var questions = 0

private fun askDatabase(id: String): String {
    questions++
    Thread.sleep(200)                                          // here: the SQL query for the page
    return "Concert 7, City Hall, 45 euros"
}

private fun page(redis: RedisClient, id: String): String {
    var page = redis.get(id)                                   // 1. ask the cache
    if (page == null) {
        page = askDatabase(id)                                 // 2. load from the database
        redis.set(id, page, SetParams.setParams().ex(3_600))   // 3. put it into the cache
    }
    return page
}

fun main() {
    val port = System.getenv("REDIS_PORT")?.toInt() ?: 6379
    RedisClient.builder().hostAndPort("localhost", port).build().use { redis ->
        redis.del("concert:7")
        for (i in 1..4) {
            val start = System.nanoTime()
            val page = page(redis, "concert:7")
            println("read %d: %6.1f ms  questions to the database: %d  (%s)".format(i, (System.nanoTime() - start) / 1e6, questions, page))
        }
    }
}
