package sfz.found.l01.demo

import java.nio.file.Files
import java.nio.file.StandardOpenOption.APPEND

/**
 * One day in the shop of Adam, with three programs:
 *   the payment program writes one line for each payment, and then sends a message to the page program,
 *   the page program adds the amount of each message to the sum that it keeps,
 *   the report program reads all lines in the evening, and adds them.
 * The message of the last payment gets lost, because the page program starts again at this moment.
 */
fun main() {
    val file = Files.createTempFile("payments", ".txt")
    val page = HashMap<String, Int>()                     // shop -> the sum on the page "Sales today"

    fun pay(line: String, pageHears: Boolean = true) {
        Files.writeString(file, line + "\n", APPEND)      // 1. the line
        val (_, shop, dollars) = line.split(' ')
        if (pageHears) page.merge(shop, dollars.toInt(), Int::plus)   // 2. the message
        println("%-15s %s".format(line, if (pageHears) "page ${page[shop]}" else "no answer"))
    }

    fun report(shop: String) = Files.readAllLines(file).map { it.split(' ') }.filter { it[1] == shop }.sumOf { it[2].toInt() }

    println("the day")
    pay("pay-1 adam 500")
    pay("pay-2 adam 20")
    pay("pay-3 rosa 20")
    pay("pay-4 adam -40", pageHears = false)              // a customer brings a drill back
    println("the evening")
    println("page:   adam ${page["adam"]}")
    println("report: adam ${report("adam")}")
    Files.delete(file)
}
