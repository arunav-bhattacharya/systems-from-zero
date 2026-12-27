package sfz.txn.l07.demo

import java.sql.Connection
import java.sql.DriverManager
import java.sql.SQLException

/**
 * Lesson txn-07: one payment of 30.00 with two plain commits, and a connection that breaks between them.
 *
 * The payment service changes two databases. It commits on `wallets` first. Then the connection to `payouts` breaks
 * (this demo ends that session from the outside, as a restart of the server does), and the second commit fails.
 *
 * It needs the databases from the lesson's Try-its: start env/postgres.yml and create `wallets` and `payouts`.
 * Run from the labs folder:
 *   ./gradlew :sql:demo -Pmain=sfz.txn.l07.demo.PlainPaymentKt
 * Set SFZ_PG_URL (default jdbc:postgresql://localhost:5432/) to point it somewhere else.
 */
private val base = System.getenv("SFZ_PG_URL") ?: "jdbc:postgresql://localhost:5432/"

private fun open(db: String): Connection = DriverManager.getConnection(base + db, "sfz", "sfz")

private fun Connection.update(sql: String) = createStatement().use { it.executeUpdate(sql) }

private fun Connection.number(sql: String): Long =
    createStatement().use { st -> st.executeQuery(sql).use { rs -> rs.next(); rs.getLong(1) } }

private fun log(text: String) = println("txf-1  $text")

fun main() {
    val wallets = open("wallets").apply { autoCommit = false }
    val payouts = open("payouts").apply { autoCommit = false }

    wallets.update("UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17'")
    payouts.update("UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-cafe'")
    val pid = payouts.number("SELECT pg_backend_pid()")

    wallets.commit()
    log("wallets: committed")

    open("payouts").use { it.number("SELECT count(*) FROM (SELECT pg_terminate_backend($pid)) t") } // the connection breaks here
    try {
        payouts.commit()
        log("payouts: committed")
    } catch (e: SQLException) {
        log("payouts: commit failed, SQLSTATE ${e.sqlState}")
        log("${e.message}")
        log("answer to the app: payment failed")
    }

    open("wallets").use { println("w-17   = " + it.number("SELECT balance_minor FROM wallets WHERE id = 'w-17'")) }
    open("payouts").use { println("m-cafe = " + it.number("SELECT balance_minor FROM merchant_balances WHERE id = 'm-cafe'")) }
}
