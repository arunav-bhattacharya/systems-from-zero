package sfz.found.l01.demo

import java.nio.file.Files
import java.nio.file.StandardOpenOption.APPEND

/**
 * The record (one file) and one copy of it (the sum of Adam on the page "Sales today").
 * The message of the refund is lost. First a person types the right sum, and then the page is built again from the record.
 */
private val record = Files.createTempFile("payments", ".txt")

private fun write(line: String) { Files.writeString(record, line + "\n", APPEND) }
private fun dollars(line: String): Int = line.split(' ').let { (_, shop, d) -> if (shop == "adam") d.toInt() else 0 }
private fun truth(): Int = Files.readAllLines(record).sumOf(::dollars)

/** The sum, and how far it is: it has all lines up to line [upTo]. */
private class Page(var sum: Int = 0, var upTo: Int = 0) {
    /** Reads the lines after [upTo], and adds each one. At most [most] lines. */
    fun read(most: Int = Int.MAX_VALUE, tell: Boolean = false) {
        for (line in Files.readAllLines(record).drop(upTo).take(most)) {
            sum += dollars(line); upTo++
            if (tell) println("$upTo %-14s sum $sum".format(line))
        }
    }
}

private fun show(what: String, sum: Int) = println("%-10s %4d %4d%s".format(what, sum, truth(), if (sum == truth()) "" else " WRONG"))
private fun title(text: String) { println("-- $text"); println("%-10s %4s %4s".format("", "page", "file")) }

fun main() {
    listOf("pay-1 adam 500", "pay-2 adam 20", "pay-3 rosa 20", "pay-4 adam -40").forEach(::write)

    title("1. a person types the sum")
    var typed = 520                                       // the message of pay-4 is lost
    show("pay-4 lost", typed)
    typed = 480
    show("typed 480", typed)
    write("pay-5 adam 70")                                // and the message of pay-5 is lost too
    show("pay-5 lost", typed)

    title("2. read all lines again")
    Files.write(record, Files.readAllLines(record).take(4))   // the day of Adam again, with four lines
    val new = Page()
    new.read(tell = true)
    show("new sum", new.sum)

    title("3. pay-5 in the middle")
    // the page adds messages, and the new sum reads lines: pay-5 counts two times
    val mixed = Page(); mixed.read(most = 2)
    write("pay-5 adam 70"); mixed.sum += 70               // the message
    mixed.read()                                          // and its line
    show("msg + line", mixed.sum)
    // the new sum only reads lines, and notes how far it is
    Files.write(record, Files.readAllLines(record).take(4))
    val good = Page(); good.read(most = 2)
    write("pay-5 adam 70")
    good.read()
    show("only lines", good.sum)

    title("4. the next lost message")
    write("pay-6 adam 30")
    show("pay-6 lost", good.sum)
    good.read(tell = true)                                // one minute later, it looks by itself
    show("next look", good.sum)
    Files.delete(record)
}
