package sfz.found.l05.demo

import java.io.BufferedInputStream
import java.io.File
import java.io.RandomAccessFile
import java.nio.channels.Channels
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread
import kotlin.math.exp
import kotlin.random.Random

// The payout job of Fernpay, with a real file, real workers (threads) and a real clock.
// Part 1 checks each payment and adds it to the sum of its shop. Part 2 makes one report for each shop.
// Run from the labs folder, for example with one worker in part 1 and four in part 2:
//   ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l05.demo.PayoutNightDemoKt -P "args=night 1 4"
//
//   night A B     a small night: 960 payments, 48 shops, A workers check, B workers make reports
//   night A B P   the same, but the file is cut into P pieces, and each worker takes the next free piece
//   table         the small night with 1, 2 and 4 workers: first one worker checks, and then as many as in part 2
//   cut N         a file with four lines, cut into N pieces: who reads which line?
//   add N         960,000 payments, only added up, no check: N workers
//   stop          worker 3 stops in the middle of its piece: what happens to its half sums?
//   same          two workers add to the same sums, and then each worker to sums of its own

/** Old cases of fraud. A check compares one payment with each of them, one time for each kind of fraud. */
private const val CASES = 25_000
private const val KINDS = 40
private val OLD_CASES = Random(7).let { r -> DoubleArray(CASES * 3) { r.nextDouble() } }
const val REPORT_IN_CHECKS = 10                     // one report is as much work as ten checks

/** How near is this payment to an old case? Real calculation, and no waiting. It needs nothing from other payments. */
fun check(cents: Long): Double {
    val a = (cents % 997) / 997.0; val b = (cents % 89) / 89.0; val c = (cents % 7) / 7.0
    var nearest = 0.0
    for (kind in 1..KINDS) {
        val weight = 1.0 + kind / 10.0
        var i = 0
        while (i < OLD_CASES.size) {
            val x = OLD_CASES[i] - a; val y = OLD_CASES[i + 1] - b; val z = OLD_CASES[i + 2] - c
            val score = exp(-weight * (x * x + y * y + z * z))
            if (score > nearest) nearest = score
            i += 3
        }
    }
    return nearest
}

/** The work of one report: the same kind of calculation, ten times. It stands for the tables and pictures of a real one. */
fun report(shop: Int, sum: Long): Double = (1..REPORT_IN_CHECKS).sumOf { check(sum + shop + it) }

fun paymentsFile(count: Int, shops: Int): File {
    val f = File.createTempFile("payments", ".csv")
    f.deleteOnExit()
    val r = Random(1)
    f.bufferedWriter().use { w -> for (i in 1..count) w.write("pay-$i,shop${r.nextInt(shops)},${100 + r.nextInt(50_000)}\n") }
    return f
}

/**
 * Reads the lines that BEGIN between [from] and [to] (positions in bytes). So each line has exactly one reader:
 * a worker that starts in the middle of a line jumps to the next one, and it reads its last line to the end.
 */
fun linesOfPiece(file: File, from: Long, to: Long, line: (String) -> Unit) {
    RandomAccessFile(file, "r").use { raf ->
        var at = from
        if (from > 0) raf.seek(from - 1)
        val input = BufferedInputStream(Channels.newInputStream(raf.channel), 1 shl 16)
        if (from > 0) { var b = input.read(); while (b != -1 && b != '\n'.code) { at++; b = input.read() } }
        val text = StringBuilder()
        while (at < to) {
            var b = input.read()
            if (b == -1) break
            while (b != -1 && b != '\n'.code) { text.append(b.toChar()); at++; b = input.read() }
            at++
            line(text.toString()); text.clear()
        }
    }
}

fun piece(size: Long, k: Int, n: Int) = size * k / n to size * (k + 1) / n

class Night(val checkSeconds: Double, val reportSeconds: Double, val busy: DoubleArray, val sums: LongArray, val lines: Int) {
    val total get() = checkSeconds + reportSeconds
}

private fun now() = System.nanoTime() / 1e9

/**
 * The full night. [checkers] workers do part 1: the file has [pieces] pieces (by default one for each worker), and a worker takes the next
 * piece that nobody has taken. [reporters] workers do part 2 in the same way, shop by shop.
 */
fun night(file: File, shops: Int, checkers: Int, reporters: Int, pieces: Int = checkers): Night {
    val busy = DoubleArray(maxOf(checkers, reporters))
    val own = Array(checkers) { LongArray(shops) }                 // each worker has sums of its own
    val lines = IntArray(checkers)
    val nextPiece = AtomicInteger()
    val t0 = now()
    (0 until checkers).map { k -> thread {
        val t = now()
        while (true) {
            val p = nextPiece.getAndIncrement(); if (p >= pieces) break
            val (from, to) = piece(file.length(), p, pieces)
            linesOfPiece(file, from, to) { l ->
                val (_, shop, cents) = l.split(',')
                if (check(cents.toLong()) >= 0) own[k][shop.substring(4).toInt()] += cents.toLong()
                lines[k]++
            }
        }
        busy[k] += now() - t
    } }.forEach { it.join() }
    val sums = LongArray(shops) { s -> own.sumOf { it[s] } }       // the last sum: one worker, a few additions
    val t1 = now()
    val next = AtomicInteger()                                     // the next shop that nobody has taken
    (0 until reporters).map { k -> thread {
        val t = now()
        while (true) { val s = next.getAndIncrement(); if (s >= shops) break; if (report(s, sums[s]) < 0) error("never") }
        busy[k] += now() - t
    } }.forEach { it.join() }
    return Night(t1 - t0, now() - t1, busy, sums, lines.sum())
}

fun main(args: Array<String>) {
    when (args.firstOrNull() ?: "table") {
        "night" -> {
            val (a, b) = args.drop(1).map(String::toInt); val pieces = args.getOrNull(3)?.toInt() ?: a
            val f = paymentsFile(960, 48); warmUp()
            val n = night(f, 48, a, b, pieces)
            println("960 payments, 48 shops, %d cores in this computer".format(Runtime.getRuntime().availableProcessors()))
            println("part 1, checks:  %d worker%s  %5.1f s".format(a, if (a == 1) " " else "s", n.checkSeconds))
            println("part 2, reports: %d worker%s  %5.1f s".format(b, if (b == 1) " " else "s", n.reportSeconds))
            println("together:                   %5.1f s".format(n.total))
            n.busy.forEachIndexed { i, s -> println("worker %d: busy %3.0f%% of the time".format(i + 1, 100 * s / n.total)) }
            println("lines: %d, sum of all shops: %,d cents".format(n.lines, n.sums.sum()))
        }
        "table" -> {
            val f = paymentsFile(960, 48); warmUp()
            val counts = args.drop(1).map(String::toInt).ifEmpty { listOf(1, 2, 4) }
            println("workers   one worker checks          the file is cut")
            println("          checks reports together    checks reports together")
            val right = night(f, 48, 1, 4).sums
            for (n in counts) {
                val a = night(f, 48, 1, n); val b = night(f, 48, n, n)
                check(a.sums.contentEquals(right) && b.sums.contentEquals(right) && a.lines == 960 && b.lines == 960)
                println("%4d %13.1f %7.1f %8.1f %9.1f %7.1f %8.1f".format(n, a.checkSeconds, a.reportSeconds, a.total, b.checkSeconds, b.reportSeconds, b.total))
            }
            println("each run: 960 lines read, and the same sum for each shop")
        }
        "cut" -> {
            val n = args[1].toInt()
            val f = File.createTempFile("four", ".csv"); f.deleteOnExit()
            val text = "pay-1,rosa,500\npay-2,adam,20\npay-3,rosa,40\npay-4,eli,7\n"; f.writeText(text)
            println("${f.length()} characters in the file, $n pieces")
            val sums = (0 until n).map { k ->
                val (from, to) = piece(f.length(), k, n); val own = java.util.TreeMap<String, Long>()
                println("piece ${k + 1}, positions $from to ${to - 1}: " + text.substring(from.toInt(), to.toInt()).replace("\n", " / "))
                linesOfPiece(f, from, to) { l -> println("   worker ${k + 1} reads $l"); val (_, s, c) = l.split(','); own.merge(s, c.toLong(), Long::plus) }
                println("   its sums: $own"); own
            }
            println("the last sum: " + sums.flatMap { it.entries }.groupBy({ it.key }, { it.value }).toSortedMap().mapValues { it.value.sum() })
        }
        "add" -> {
            val f = paymentsFile(960_000, 4_800)
            println("960,000 payments, 4,800 shops, %,d bytes. Only read and add, no check".format(f.length()))
            for (n in args.drop(1).map(String::toInt)) {
                lateinit var all: LongArray
                val times = (1..9).map {
                    val own = Array(n) { LongArray(4_800) }
                    val t = now()
                    (0 until n).map { k -> thread { val (from, to) = piece(f.length(), k, n)
                        linesOfPiece(f, from, to) { l -> val (_, s, c) = l.split(','); own[k][s.substring(4).toInt()] += c.toLong() } } }.forEach { it.join() }
                    val m = now(); all = LongArray(4_800) { s -> own.sumOf { it[s] } }
                    (now() - t) to (now() - m)
                }.sortedBy { it.first }
                println("workers: %d, time: %.3f s (the middle of 9 runs), the last sum alone: %.6f s, all cents: %,d".format(n, times[4].first, times[4].second, all.sum()))
            }
        }
        "stop" -> {
            val f = paymentsFile(960, 48); val right = LongArray(48); val rows = Array(4) { ArrayList<String>() }
            for (k in 0 until 4) { val (from, to) = piece(f.length(), k, 4); linesOfPiece(f, from, to) { rows[k] += it } }
            fun add(sums: LongArray, lines: List<String>) { for (l in lines) { val (_, s, c) = l.split(','); sums[s.substring(4).toInt()] += c.toLong() } }
            rows.forEach { add(right, it) }
            println("960 payments in 4 pieces. Worker 3 stops after 100 of its ${rows[2].size} lines, and worker 1 reads piece 3 again")
            val kept = LongArray(48); add(kept, rows[2].take(100)); rows.forEach { add(kept, it) }
            val clean = LongArray(48); rows.forEach { add(clean, it) }
            println("half sums kept:        ${960 + 100} lines counted, ${(0 until 48).count { kept[it] != right[it] }} of 48 shops have a wrong sum")
            println("half sums thrown away: 960 lines counted, ${(0 until 48).count { clean[it] != right[it] }} of 48 shops have a wrong sum")
        }
        "same" -> {
            val shared = LongArray(1); val start = java.util.concurrent.CountDownLatch(1)
            val w = (0 until 2).map { thread { start.await(); for (i in 1..1_000_000) { addOne(shared) } } }
            start.countDown(); w.forEach { it.join() }
            val own = LongArray(2 * 64)                             // far apart, so that the two do not disturb each other
            (0 until 2).map { k -> thread { val mine = LongArray(1); for (i in 1..1_000_000) { addOne(mine) }; own[k * 64] = mine[0] } }.forEach { it.join() }
            println("two workers, each one adds 1 cent, a million times")
            println("one sum for both:       %,d cents".format(shared[0]))
            println("a sum for each, at the end one addition: %,d cents".format(own[0] + own[64]))
        }
    }
}

/** Read the sum, calculate, write the sum: three steps, and another worker can come in between. */
private fun addOne(sum: LongArray) { val old = sum[0]; val new = old + 1; sum[0] = new; Thread.onSpinWait() }

private fun warmUp() { repeat(100) { check(it.toLong()) } }
