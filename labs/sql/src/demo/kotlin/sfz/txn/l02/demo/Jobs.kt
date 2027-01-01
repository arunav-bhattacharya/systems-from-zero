package sfz.txn.l02.demo

import java.util.Collections
import kotlin.concurrent.thread

/**
 * Lesson txn-02: three workers and six jobs of one second each. Each job sends one bill.
 *
 * Each worker takes the oldest open job in a transaction, works for one second, marks the job as done, and commits.
 * It needs the database "greenleaf" from the first box of the lesson. From the labs folder:
 *   ./gradlew -q :sql:demo -Pmain=sfz.txn.l02.demo.JobsKt
 */
private const val NEXT = "SELECT id FROM jobs WHERE state = 'open' ORDER BY id LIMIT 1"

private fun test(name: String, lock: String) {
    connect().use { it.run("UPDATE jobs SET state = 'open', worker = NULL, taken_until = NULL") }
    val sent = Collections.synchronizedList(mutableListOf<String>())
    val start = System.nanoTime()
    listOf("A", "B", "C").map { worker ->
        thread {
            connect().use { db ->
                db.autoCommit = false
                while (true) {
                    val job = db.row("$NEXT $lock").firstOrNull()
                    if (job == null) {
                        db.commit()
                        if (db.row("SELECT count(*) FROM jobs WHERE state = 'open'")[0] == 0) break
                        db.commit()
                        Thread.sleep(50)                          // no free job now: look again later
                        continue
                    }
                    Thread.sleep(1000)                            // the work: send the bill
                    sent += "$worker$job"
                    db.run("UPDATE jobs SET state = 'done', worker = '$worker' WHERE id = $job")
                    db.commit()
                }
                db.commit()
            }
        }
    }.forEach { it.join() }
    println("%-24s %4.1f s   %2d mails for 6 bills:  %s".format(name, (System.nanoTime() - start) / 1e9, sent.size, sent.sortedBy { it.drop(1) + it }.joinToString(" ")))
}

fun main(args: Array<String>) {
    repeat(args.getOrNull(0)?.toInt() ?: 1) {
        test("plain SELECT", "")
        test("FOR UPDATE", "FOR UPDATE")
        test("FOR UPDATE SKIP LOCKED", "FOR UPDATE SKIP LOCKED")
    }
    connect().use { it.run("UPDATE jobs SET state = 'open', worker = NULL, taken_until = NULL") }
}
