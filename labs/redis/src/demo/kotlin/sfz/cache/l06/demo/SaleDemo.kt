package sfz.cache.l06.demo

import redis.clients.jedis.ConnectionPoolConfig
import redis.clients.jedis.RedisClient
import redis.clients.jedis.params.SetParams
import redis.clients.jedis.util.CompareCondition
import java.util.UUID
import java.util.concurrent.CompletableFuture
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.CountDownLatch
import java.util.concurrent.Executors
import java.util.concurrent.Semaphore
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong

/**
 * Eight o'clock: many phones ask for one page at the same moment. How many questions reach the database?
 * Arguments: plain | server | lock | early, then the number of phones and of servers.
 */
private const val PAGE = "concert:7"
private const val LOCK = "lock:concert:7"
private val questions = AtomicInteger()

/** One server of the shop: 25 connections to the database, and its own list of the pages that it loads now. */
private class SaleServer(number: Int) {
    private val name = "server-$number"
    private val connections = Semaphore(25, true)
    private val loading = ConcurrentHashMap<String, CompletableFuture<String>>()
    val redis: RedisClient = RedisClient.builder()
        .hostAndPort("localhost", System.getenv("REDIS_PORT")?.toInt() ?: 6379)
        .poolConfig(ConnectionPoolConfig().apply { maxTotal = 32; maxIdle = 32 })
        .build()

    private fun loadAndPut(): String {                         // one question to the database: 200 ms
        connections.acquireUninterruptibly()                   // wait for a free connection
        try {
            questions.incrementAndGet()
            Thread.sleep(200)
        } finally {
            connections.release()
        }
        val page = "Concert 7, City Hall, 45 euros"
        redis.set(PAGE, page, SetParams.setParams().ex(3_600))
        return page
    }

    /** Ask, load, put: nobody knows of the others. */
    fun plain(): String = redis.get(PAGE) ?: loadAndPut()

    /** The first one loads, the others wait for its result. The second look: somebody was quicker? */
    fun onePerServer(): String = redis.get(PAGE) ?: oneOfMany { redis.get(PAGE) ?: loadAndPut() }

    /** The same, and one lock in Redis for all servers. */
    fun onePerShop(): String = redis.get(PAGE) ?: oneOfMany { loadWithLock() }

    private fun loadWithLock(): String {
        val me = "$name-${UUID.randomUUID()}"                  // a name that nobody else has
        while (true) {
            if (redis.set(LOCK, me, SetParams.setParams().nx().px(5_000)) != null) {
                try {
                    return redis.get(PAGE) ?: loadAndPut()     // somebody was quicker?
                } finally {
                    redis.delex(LOCK, CompareCondition.valueEq(me))   // only my own lock
                }
            }
            Thread.sleep(50)                                   // another server loads: look again soon
            redis.get(PAGE)?.let { return it }
        }
    }

    /** Load new in the last ten seconds, and nobody waits. */
    fun beforeTheEnd(): String {
        val page = redis.get(PAGE) ?: return onePerShop()
        if (redis.pttl(PAGE) < 10_000) {
            val me = "$name-${UUID.randomUUID()}"
            if (redis.set(LOCK, me, SetParams.setParams().nx().px(5_000)) != null) {
                Thread.startVirtualThread {
                    try {
                        if (redis.pttl(PAGE) < 10_000) loadAndPut()        // somebody was quicker?
                    } finally {
                        redis.delex(LOCK, CompareCondition.valueEq(me))
                    }
                }
            }
        }
        return page                                            // the page that is still there
    }

    private fun oneOfMany(load: () -> String): String {
        val mine = CompletableFuture<String>()
        loading.putIfAbsent(PAGE, mine)?.let { return it.join() }   // somebody loads already: wait for the result
        try {
            return load().also { mine.complete(it) }
        } catch (e: Throwable) {
            mine.completeExceptionally(e)                      // the others must not wait for ever
            throw e
        } finally {
            loading.remove(PAGE, mine)
        }
    }
}

fun main(args: Array<String>) {
    val way = args.getOrElse(0) { "plain" }
    val phones = args.getOrElse(1) { "100" }.toInt()
    val servers = args.getOrElse(2) { "1" }.toInt()
    val shop = (1..servers).map { SaleServer(it) }
    val redis = shop[0].redis
    Executors.newVirtualThreadPerTaskExecutor().use { evening ->   // the servers worked all evening:
        repeat(20_000) { i ->                                      // their connections to Redis are open
            evening.submit { shop[i % servers].redis.get("another page") }
        }
    }
    redis.del(PAGE, LOCK)
    if (way == "early") redis.set(PAGE, "Concert 7, City Hall, 45 euros", SetParams.setParams().ex(8))

    val slowest = AtomicLong()
    val eight = CountDownLatch(1)
    Executors.newVirtualThreadPerTaskExecutor().use { threads ->
        repeat(phones) { i ->
            val server = shop[i % servers]
            threads.submit {
                eight.await()
                val start = System.nanoTime()
                when (way) {
                    "server" -> server.onePerServer()
                    "lock" -> server.onePerShop()
                    "early" -> server.beforeTheEnd()
                    else -> server.plain()
                }
                slowest.accumulateAndGet((System.nanoTime() - start) / 1_000_000, Math::max)
            }
        }
        Thread.sleep(300)                                      // all phones are ready
        eight.countDown()
    }
    if (way == "early") Thread.sleep(500)                      // the load beside the work
    println("%s, %d phones, %d servers: %d questions, slowest answer %d ms"
        .format(way, phones, servers, questions.get(), slowest.get()))
    shop.forEach { it.redis.close() }
}
