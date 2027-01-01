package sfz.enc.l03.demo

import kotlin.random.Random

/** The same as CopiesDemo.java: six copies, 10,000 customers, and each change goes to a random copy. */
fun main(args: Array<String>) {
    val way = args.firstOrNull() ?: "old"
    val dice = Random(7)
    fun gone(newCopies: Int, changes: Int): Double = (1..10_000).count {
        var doc = SaveDemo.EDITH
        repeat(changes) { i ->
            val isNew = dice.nextInt(6) < newCopies
            doc = change(if (isNew) "keep" else way, doc, "text", if (i % 2 == 0) "large" else "normal")
        }
        "phone" !in doc
    } / 100.0
    println("new copies   1 change   2 changes   5 changes")
    for (n in 1..6) println("   %d of 6  %8.1f%% %10.1f%% %10.1f%%".format(n, gone(n, 1), gone(n, 2), gone(n, 5)))
}
