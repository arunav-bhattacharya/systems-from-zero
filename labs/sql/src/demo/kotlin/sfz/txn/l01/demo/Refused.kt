package sfz.txn.l01.demo

import java.sql.Connection
import java.sql.SQLException
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicIntegerArray
import kotlin.concurrent.thread
import kotlin.random.Random

/**
 * Lesson txn-01: a transaction that the database refuses, and the program that tries it again.
 *
 * It needs the database "fernpay" from the first box of the lesson. From the labs folder:
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l01.demo.RefusedKt                      all three parts, about 1 minute
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l01.demo.RefusedKt -Pargs="bank"        only the parts with the bank
 */
fun <T> atMostFive(db: Connection, tries: AtomicInteger = AtomicInteger(), work: () -> T): T {
    for (number in 1..5) {
        tries.set(number)
        try {
            val answer = work()
            db.commit()
            return answer
        } catch (e: SQLException) {
            db.rollback()
            if (e.sqlState != "40001" || number == 5) throw e
            Thread.sleep(Random.nextLong(10L * number))       // a random wait, longer each time
        }
    }
    error("never here")
}

private fun serializable(): Connection = connect().apply {
    autoCommit = false
    transactionIsolation = Connection.TRANSACTION_SERIALIZABLE
}

/** The rule of Fernpay: after a payment, both accounts of a customer together still have 50 dollars or more. */
private fun together(db: Connection, customer: Int) = db.number("SELECT sum(balance) FROM accounts WHERE customer = $customer")

/** [programs] programs pay or put money back, for [customers] customers, [each] transactions for each program. */
private fun load(programs: Int, customers: Int, each: Int) {
    val needed = AtomicIntegerArray(7)                        // needed[n]: done with try number n. needed[6]: gave up
    val start = System.nanoTime()
    (1..programs).map { p ->
        thread {
            val random = Random(p)
            serializable().use { db ->
                repeat(each) {
                    val customer = 1 + random.nextInt(customers)
                    val name = if (random.nextBoolean()) "main" else "savings"
                    val tries = AtomicInteger()
                    try {
                        atMostFive(db, tries) {
                            val sum = together(db, customer)
                            Thread.sleep(2)                   // the program works with the answer
                            val own = db.number("SELECT balance FROM accounts WHERE customer = $customer AND name = '$name'")
                            val change = if (sum - 40 >= 50 && own >= 40) -40 else 40
                            db.run("UPDATE accounts SET balance = balance + ($change) WHERE customer = $customer AND name = '$name'")
                        }
                        needed.incrementAndGet(tries.get())
                    } catch (e: SQLException) {
                        needed.incrementAndGet(6)
                    }
                }
            }
        }
    }.forEach { it.join() }
    val all = programs * each
    println("%,d customers, %d programs: %,d transactions in %.1f s. Refused one time or more: %,d".format(customers, programs, all, (System.nanoTime() - start) / 1e9, all - needed[1]))
    println("   done with try 1: %,d   try 2: %,d   try 3: %,d   try 4: %,d   try 5: %,d   not done: %,d".format(needed[1], needed[2], needed[3], needed[4], needed[5], needed[6]))
    connect().use { println("   customers under 50 dollars: " + it.number("SELECT count(*) FROM (SELECT 1 FROM accounts GROUP BY customer HAVING sum(balance) < 50) x")) }
}

/** A bank that counts. It pays one time for each payment number that it knows, and each time if it gets no number. */
private class Bank {
    var calls = 0
    var sent = 0
    private val known = mutableSetOf<Int>()
    fun pay(amount: Int, number: Int? = null) {
        calls++
        if (number == null || known.add(number)) sent += amount
    }
    override fun toString() = "the bank got $calls calls and sent $sent dollars"
}

/** In the same moment, the phone of Ivy takes 20 dollars from her savings, with the same rule. */
private fun phone() = serializable().use { db ->
    if (together(db, 9) - 20 >= 50) db.run("UPDATE accounts SET balance = balance - 20 WHERE customer = 9 AND name = 'savings'")
    db.commit()
}

private fun reset() = connect().use { db ->
    db.run("UPDATE accounts SET balance = 50 WHERE customer = 9")
    db.run("CREATE TABLE IF NOT EXISTS orders (number int PRIMARY KEY, amount int NOT NULL, sent boolean NOT NULL)")
    db.run("TRUNCATE orders")
}

private fun bankInside() {
    reset()
    val bank = Bank()
    val tries = AtomicInteger()
    serializable().use { db ->
        atMostFive(db, tries) {
            check(together(db, 9) - 20 >= 50)
            bank.pay(20)                                      // the trap: this call runs again with each try
            if (tries.get() == 1) phone()
            db.run("UPDATE accounts SET balance = balance - 20 WHERE customer = 9 AND name = 'main'")
        }
    }
    connect().use { println("call inside:   ${tries.get()} tries, $bank, and the main account of Ivy paid ${50 - it.number("SELECT balance FROM accounts WHERE customer = 9 AND name = 'main'")}") }
}

private fun bankAfter() {
    reset()
    val bank = Bank()
    val tries = AtomicInteger()
    serializable().use { db ->
        atMostFive(db, tries) {
            check(together(db, 9) - 20 >= 50)
            if (tries.get() == 1) phone()
            db.run("UPDATE accounts SET balance = balance - 20 WHERE customer = 9 AND name = 'main'")
            db.run("INSERT INTO orders VALUES (7001, 20, false)")     // the order for the bank, in the same transaction
        }
        bank.pay(20, number = 7001)                           // after COMMIT. We play that its answer gets lost
        for (number in listOf(db.number("SELECT number FROM orders WHERE NOT sent"))) {
            bank.pay(20, number)                              // so the order is still open, and the program sends it again
            db.run("UPDATE orders SET sent = true WHERE number = $number")
        }
        db.commit()
    }
    connect().use { println("call after:    ${tries.get()} tries, $bank, and the main account of Ivy paid ${50 - it.number("SELECT balance FROM accounts WHERE customer = 9 AND name = 'main'")}") }
}

fun main(args: Array<String>) {
    if (args.getOrNull(0) != "bank") {
        load(8, 1000, 1000)
        load(8, 10, 1000)
    }
    bankInside()
    bankAfter()
    connect().use { it.run("UPDATE accounts a SET balance = (SELECT sum(amount) FROM bookings b WHERE b.customer = a.customer AND b.name = a.name)") }
}
