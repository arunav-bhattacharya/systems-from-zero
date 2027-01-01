package sfz.txn.l01.demo

import java.sql.Connection
import java.sql.DriverManager
import java.util.concurrent.locks.LockSupport
import kotlin.concurrent.thread
import kotlin.random.Random

/**
 * Lesson txn-01: the night report, with planned transfers at the same time.
 *
 * The report reads one account after the other, first all main accounts and then all savings accounts, and it adds up
 * what it read. Each account takes 2 ms, as with a network and a printed page, so 2,000 accounts take about 4 seconds.
 * Two reports run side by side: one at Read Committed, and one at Repeatable Read.
 *
 * It needs the database "fernpay" from the first box of the lesson. From the labs folder:
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l01.demo.ReportKt -Pargs="5"             5 nights
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l01.demo.ReportKt -Pargs="3 quiet"       3 reports with no transfers
 * Set SFZ_FERNPAY_URL to point it somewhere else.
 */
internal val url = System.getenv("SFZ_FERNPAY_URL") ?: "jdbc:postgresql://localhost:5432/fernpay"

internal fun connect(): Connection = DriverManager.getConnection(url, "sfz", "sfz")

internal fun Connection.run(sql: String) = createStatement().use { it.executeUpdate(sql) }

internal fun Connection.number(sql: String): Int =
    createStatement().use { st -> st.executeQuery(sql).use { rs -> rs.next(); rs.getInt(1) } }

/** Moves money between the two accounts of one customer: both changes and both bookings, or none of them. */
internal fun transfer(db: Connection, customer: Int, from: String, to: String, amount: Int) {
    db.autoCommit = false
    val taken = db.run("UPDATE accounts SET balance = balance - $amount WHERE customer = $customer AND name = '$from' AND balance >= $amount")
    if (taken == 1) {
        db.run("UPDATE accounts SET balance = balance + $amount WHERE customer = $customer AND name = '$to'")
        val id = db.number("SELECT nextval('transfers')")
        db.run("INSERT INTO bookings (transfer, customer, name, amount) VALUES ($id, $customer, '$from', -$amount), ($id, $customer, '$to', $amount)")
    }
    db.commit()
}

/** One report: a query for each account, in one transaction at [level]. */
private fun report(db: Connection, number: Int, level: Int): Int {
    db.transactionIsolation = level
    db.autoCommit = false                                     // the driver sends BEGIN before the first query
    var sum = 0
    val lines = StringBuilder()
    var next = System.nanoTime()
    db.prepareStatement("SELECT balance FROM accounts WHERE customer = ? AND name = ?").use { ask ->
        for (name in listOf("main", "savings")) for (customer in 1..1000) {
            ask.setInt(1, customer)
            ask.setString(2, name)
            val balance = ask.executeQuery().use { it.next(); it.getInt(1) }
            sum += balance
            lines.append(if (lines.isEmpty()) "" else ",").append("($number,$customer,'$name',$balance)")
            next += 2_000_000                                 // 2 ms for each account
            LockSupport.parkNanos(next - System.nanoTime())
        }
    }
    db.commit()
    db.run("INSERT INTO report_lines VALUES $lines")
    db.run("UPDATE reports SET total = $sum WHERE report = $number")
    db.commit()
    return sum
}

fun main(args: Array<String>) {
    val nights = args.getOrNull(0)?.toInt() ?: 5
    val quiet = args.getOrNull(1) == "quiet"
    val random = Random(args.getOrNull(2)?.toInt() ?: 1)
    var stop = false
    var transfers = 0
    val customers = thread {
        if (!quiet) connect().use { db ->
            while (!stop) {                                   // one planned transfer each 2 seconds, in the middle
                Thread.sleep((-2000 * Math.log(1 - random.nextDouble())).toLong())
                val (from, to) = listOf("main" to "savings", "savings" to "main").random(random)
                transfer(db, 1 + random.nextInt(1000), from, to, 5 * (1 + random.nextInt(6)))
                transfers++
            }
        }
    }
    val levels = listOf("Read Committed" to Connection.TRANSACTION_READ_COMMITTED, "Repeatable Read" to Connection.TRANSACTION_REPEATABLE_READ)
    val sums = levels.associate { it.first to mutableListOf<Int>() }
    val check = connect()
    val first = check.number("SELECT coalesce(max(report), 0) FROM reports")
    println("%-8s %16s %16s %10s".format("night", levels[0].first, levels[1].first, "seconds"))
    for (night in 1..nights) {
        val start = System.nanoTime()
        levels.mapIndexed { i, (name, level) ->
            val number = first + 2 * night - 1 + i
            check.run("INSERT INTO reports VALUES ($number, '$name', clock_timestamp(), NULL)")
            thread { connect().use { sums.getValue(name) += report(it, number, level) } }
        }.forEach { it.join() }
        println("%-8d %,16d %,16d %10.1f".format(night, sums.getValue(levels[0].first).last(), sums.getValue(levels[1].first).last(), (System.nanoTime() - start) / 1e9))
    }
    stop = true
    customers.join()
    for ((name, all) in sums) {
        println("%-16s wrong %3d of %d: %d too low, %d too high, from %,d to %,d".format(name, all.count { it != 100_000 }, nights,
            all.count { it < 100_000 }, all.count { it > 100_000 }, all.min(), all.max()))
    }
    println("$transfers transfers in this time. One SELECT sum(balance) now: %,d".format(check.number("SELECT sum(balance) FROM accounts")))
    check.close()
}
