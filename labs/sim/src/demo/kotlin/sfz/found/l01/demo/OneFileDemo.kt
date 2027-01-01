package sfz.found.l01.demo

import java.io.RandomAccessFile
import java.nio.file.Files
import java.nio.file.Path
import java.util.Locale
import kotlin.random.Random

/**
 * All payments of one day in one file, one line for each payment: key, shop, dollars.
 * To find one payment, the program reads from the top. An index (each key, and the position where its line begins) makes this one jump.
 * To know the sales of a shop, the program reads all lines. A cache keeps the answer.
 * Each time is the middle one of five runs, after a warm-up.
 */
fun main(args: Array<String>) {
    Locale.setDefault(Locale.US)
    val n = args.firstOrNull()?.toInt() ?: 1_000_000      // try -Pargs=5000000
    val rnd = Random(1)                                   // the same start, so the same payments in each run
    val file = Files.createTempFile("payments", ".txt")
    val adam = mapOf(n / 4 to 500, n / 2 to 20, n - 1 to -40)
    Files.newBufferedWriter(file).use { w ->
        for (i in 1..n) w.write(if (i in adam) "pay-%07d adam %d\n".format(i, adam[i])
                                else "pay-%07d shop-%05d %d\n".format(i, rnd.nextInt(1, 20_000), rnd.nextInt(1, 200)))
    }
    val last = "pay-%07d".format(n)
    println("file:    %,d lines\n         %.0f MB".format(n, Files.size(file) / 1e6))

    fun scan(key: String): String = Files.newBufferedReader(file).useLines { lines -> lines.first { it.startsWith("$key ") } }
    println("scan:    %.0f ms".format(middle { scan(last) }))

    val build = middle { buildIndex(file, n) }
    var index = buildIndex(file, n)
    val saved = Files.createTempFile("index", ".txt")
    Files.newBufferedWriter(saved).use { w -> for ((key, position) in index) w.write("$key $position\n") }
    println("index:   %.0f ms, %.0f MB".format(build, Files.size(saved) / 1e6))

    RandomAccessFile(file.toFile(), "r").use { f ->
        val buf = ByteArray(64)
        fun lineAt(position: Long): String { f.seek(position); val k = f.read(buf); return String(buf, 0, k).substringBefore('\n') }
        val keys = List(10_000) { "pay-%07d".format(rnd.nextInt(1, n + 1)) }
        val ms = middle(25) { keys.forEach { lineAt(index.getValue(it)) } }
        println("look up 10,000: %.0f ms".format(ms))
        val before = lineAt(index.getValue(last))
        index = HashMap()                                 // delete the index
        index = buildIndex(file, n)                       // and build it again
        check(lineAt(index.getValue(last)) == before)
        println("built again: same line")
    }

    fun sum(shop: String): Int = Files.newBufferedReader(file).useLines { lines ->
        lines.filter { it.substring(12, it.lastIndexOf(' ')) == shop }.sumOf { it.substringAfterLast(' ').toInt() }
    }
    val kept = HashMap<String, Int>()                     // the cache: shop -> sum
    println("sum:     adam %d, %.0f ms".format(sum("adam"), middle { sum("adam") }))
    kept["adam"] = sum("adam")
    val t = System.nanoTime(); repeat(10_000) { kept.getValue("adam") }
    println("kept, 10,000 times: %.1f ms".format((System.nanoTime() - t) / 1e6))

    fun rebuild(): Map<String, Int> {                     // the sums of all shops, from the first line
        val sums = HashMap<String, Int>()
        Files.newBufferedReader(file).useLines { lines -> for (l in lines) sums.merge(l.substring(12, l.lastIndexOf(' ')), l.substringAfterLast(' ').toInt(), Int::plus) }
        return sums
    }
    println("rebuild: %.0f ms".format(middle { rebuild() }))
    println("%,d shops, adam %d".format(rebuild().size, rebuild()["adam"]))
    Files.delete(file); Files.delete(saved)
}

/** Reads the file one time, and notes for each key the position where its line begins. */
private fun buildIndex(file: Path, n: Int): HashMap<String, Long> {
    val index = HashMap<String, Long>(n * 2)
    var position = 0L
    Files.newBufferedReader(file).useLines { lines ->
        for (line in lines) { index[line.substringBefore(' ')] = position; position += line.length + 1 }
    }
    return index
}

/** The middle time of five runs in milliseconds, after [warm] runs that nobody counts. */
private fun middle(warm: Int = 3, work: () -> Unit): Double {
    repeat(warm) { work() }
    return List(5) { val t = System.nanoTime(); work(); (System.nanoTime() - t) / 1e6 }.sorted()[2]
}
