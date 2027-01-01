package sfz.txn.l02.demo

import java.sql.Connection
import java.sql.DriverManager
import java.sql.SQLException
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread
import kotlin.random.Random

/**
 * Lesson txn-02: 1,000 sales with 20 programs at the same time, with no cure and with each of the four cures.
 *
 * Each sale takes one plant. The program reads the number, works for 2 ms, and writes. So 1,000 sales must take 1,000 plants.
 * It needs the database "greenleaf" from the first box of the lesson. From the labs folder:
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.SalesKt -Pargs="one"         all sales take the same plant
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.SalesKt -Pargs="many"        the sales take 200 different plants, by chance
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.SalesKt -Pargs="views"       a counter, with no work between the read and the write
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.SalesKt -Pargs="one 3 5"     three tests, and a sale stops after 5 tries
 * With no third word, a refused sale begins again until it is done.
 * Set SFZ_GREENLEAF_URL to point it somewhere else.
 */
internal val url = System.getenv("SFZ_GREENLEAF_URL") ?: "jdbc:postgresql://localhost:5432/greenleaf"

internal fun connect(): Connection = DriverManager.getConnection(url, "sfz", "sfz")

internal fun Connection.run(sql: String) = createStatement().use { it.executeUpdate(sql) }

/** The first row of a query, as numbers. */
internal fun Connection.row(sql: String): List<Int> = createStatement().use { st ->
    st.executeQuery(sql).use { rs -> if (rs.next()) (1..rs.metaData.columnCount).map { rs.getInt(it) } else emptyList() }
}

private const val SALES = 1000
private const val PROGRAMS = 20

/** One way to sell one plant. It returns true when the sale is done, and false when it must begin again. */
private class Way(val name: String, val level: Int = Connection.TRANSACTION_READ_COMMITTED, val sell: (Connection, Int, () -> Unit) -> Boolean)

private val ways = listOf(
    Way("no cure") { db, plant, work ->
        val (n) = db.row("SELECT n FROM shelf WHERE id = $plant")
        work()
        db.run("UPDATE shelf SET n = ${n - 1} WHERE id = $plant") == 1
    },
    Way("database calculates") { db, plant, work ->
        work()
        db.run("UPDATE shelf SET n = n - 1 WHERE id = $plant AND n >= 1") == 1
    },
    Way("lock at the read") { db, plant, work ->
        val (n) = db.row("SELECT n FROM shelf WHERE id = $plant FOR UPDATE")
        work()
        db.run("UPDATE shelf SET n = ${n - 1} WHERE id = $plant") == 1
    },
    Way("version") { db, plant, work ->
        val (n, version) = db.row("SELECT n, version FROM shelf WHERE id = $plant")
        work()
        db.run("UPDATE shelf SET n = ${n - 1}, version = ${version + 1} WHERE id = $plant AND version = $version") == 1
    },
    Way("Repeatable Read", Connection.TRANSACTION_REPEATABLE_READ) { db, plant, work ->
        val (n) = db.row("SELECT n FROM shelf WHERE id = $plant")
        work()
        db.run("UPDATE shelf SET n = ${n - 1} WHERE id = $plant") == 1
    },
)

private fun test(way: Way, plants: Int, workMs: Long, limit: Int) {
    connect().use { db ->
        db.run("DROP TABLE IF EXISTS shelf")
        db.run("CREATE TABLE shelf (id int PRIMARY KEY, n int NOT NULL CHECK (n >= 0), version int NOT NULL DEFAULT 1)")
        db.run("INSERT INTO shelf SELECT i, 1000 FROM generate_series(1, $plants) i")
    }
    val tries = AtomicInteger()
    val most = AtomicInteger()
    val stopped = AtomicInteger()                                 // sales that are not done after the last try
    val start = System.nanoTime()
    (1..PROGRAMS).map { p ->
        thread {
            val random = Random(p)
            connect().use { db ->
                db.transactionIsolation = way.level
                db.autoCommit = false
                repeat(SALES / PROGRAMS) {
                    val plant = 1 + random.nextInt(plants)
                    var number = 0
                    do {                                          // until the sale is done, or the limit is reached
                        number++
                        val done = try {
                            way.sell(db, plant) { if (workMs > 0) Thread.sleep(workMs) }.also { db.commit() }
                        } catch (e: SQLException) {
                            db.rollback()
                            if (e.sqlState != "40001") throw e
                            false
                        }
                        if (!done && number == limit) { stopped.incrementAndGet(); break }
                        if (!done) Thread.sleep(random.nextLong(10L * minOf(number, 5)))   // a random wait, longer each time
                    } while (!done)
                    tries.addAndGet(number)
                    most.accumulateAndGet(number, ::maxOf)
                }
            }
        }
    }.forEach { it.join() }
    val seconds = (System.nanoTime() - start) / 1e9
    val gone = connect().use { db -> 1000 * plants - db.row("SELECT sum(n) FROM shelf")[0] }
    println("%-20s taken %,5d   lost %,4d   tries %,6d   most tries for one sale %3d   %5.1f s".format(way.name, gone, SALES - gone - stopped.get(), tries.get(), most.get(), seconds) +
        if (limit < Int.MAX_VALUE) "   not done %,d".format(stopped.get()) else "")
}

fun main(args: Array<String>) {
    val what = args.getOrNull(0) ?: "one"
    val times = args.getOrNull(1)?.toInt() ?: 1
    val limit = args.getOrNull(2)?.toInt() ?: Int.MAX_VALUE
    repeat(times) {
        println("%,d sales, %d programs, %s".format(SALES, PROGRAMS, mapOf("one" to "one plant", "many" to "200 plants", "views" to "one plant, no work between read and write")[what]))
        for (way in if (what == "views") ways.take(2) else ways) test(way, if (what == "many") 200 else 1, if (what == "views") 0 else 2, limit)
    }
    connect().use { it.run("DROP TABLE shelf") }
}
