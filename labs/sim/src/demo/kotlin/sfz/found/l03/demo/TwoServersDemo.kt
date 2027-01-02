package sfz.found.l03.demo

import kotlin.random.Random

/**
 * Two servers, and each one is down on 1 day in 100. How often are both down?
 * First each one has its own reasons. Then both need the same drive, and this drive is down on 1 day in 1,000.
 */
fun main() {
    val days = 1_000_000
    val random = Random(1)
    var one = 0; var both = 0; var bothWithDrive = 0
    repeat(days) {
        val first = random.nextInt(100) == 0
        val other = random.nextInt(100) == 0
        val drive = random.nextInt(1_000) == 0
        if (first) one++
        if (first && other) both++
        if (drive || first && other) bothWithDrive++
    }
    println("%,d days".format(days))
    println("server 1 is down:            %,6d days".format(one))
    println("both are down:               %,6d days".format(both))
    println("both are down, or the drive: %,6d days".format(bothWithDrive))
}
