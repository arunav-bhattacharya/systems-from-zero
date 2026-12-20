package sfz.enc.l01.demo

import com.fasterxml.jackson.module.kotlin.jacksonObjectMapper
import com.fasterxml.jackson.module.kotlin.readValue

/** JSON has no schema: the reader decides what a field it does not know, or a missing field, means. */
fun main() {
    val mapper = jacksonObjectMapper()
    val newer = """{"paymentId":"1849204436731904017","merchant":"Fern Bakery","amountMinor":4000,""" +
        """"currency":"EUR","tags":["card","3ds"],"tipMinor":200}"""
    val older = """{"paymentId":"1849204436731904017","merchant":"Fern Bakery","amountMinor":4000,"currency":"EUR"}"""

    for ((name, text) in listOf("a field the class does not know" to newer, "a field that is missing" to older)) {
        println("== $name")
        try {
            println("   read: ${mapper.readValue<Authorization>(text)}")
        } catch (e: Exception) {
            val msg = e.message!!.lineSequence().first()
            val why = if ("for JSON property " in msg) "no value for " + msg.substringAfter("for JSON property ").substringBefore(" due")
            else msg.substringBefore(" (class")
            println("   ${e.javaClass.simpleName}: $why")
        }
    }
}
