package sfz.enc.l03.demo

import com.fasterxml.jackson.databind.node.ObjectNode
import com.fasterxml.jackson.module.kotlin.readValue
import java.sql.Connection

/** What the old program knows. It has no phone. */
data class OldSettings(val lang: String, val text: String)

/** The old program: only the two fields of OldSettings come back. */
fun oldSave(stored: String, field: String, value: String): String {
    val s: OldSettings = mapper.readValue(stored)
    return mapper.writeValueAsString(if (field == "text") s.copy(text = value) else s.copy(lang = value))
}

/** The repaired one: a tree holds all fields, also the unknown ones. */
fun keepSave(stored: String, field: String, value: String): String =
    mapper.writeValueAsString((mapper.readTree(stored) as ObjectNode).put(field, value))

fun change(way: String, stored: String, field: String, value: String) =
    if (way == "old") oldSave(stored, field, value) else keepSave(stored, field, value)

/** The same as SaveDemo.java: -Pargs="old", "keep" or "field", and "two" for two programs at the same moment. */
fun main(args: Array<String>) {
    val way = args.firstOrNull() ?: "old"
    val two = "two" in args
    SaveDemo.open().use { db: Connection ->
        SaveDemo.edith(db)
        println("before: " + SaveDemo.read(db))
        if (way == "field") {
            if (two) SaveDemo.bothAtOnce()                         // two connections, two commands together
            else SaveDemo.writeField(db, "text", "large")
        } else {
            val first = SaveDemo.read(db)
            val second = SaveDemo.read(db)                         // with "two", both read before one writes
            if (way == "old") println("reads:  " + mapper.readValue<OldSettings>(first))
            SaveDemo.writeAll(db, change(way, first, "text", "large"))
            if (two) SaveDemo.writeAll(db, change(way, second, "lang", "fr"))
        }
        println("after:  " + SaveDemo.read(db))
    }
}
