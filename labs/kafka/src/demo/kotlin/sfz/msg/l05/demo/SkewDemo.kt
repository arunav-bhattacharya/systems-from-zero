package sfz.msg.l05.demo

import org.apache.kafka.common.utils.Utils
import kotlin.random.Random

/**
 * Counts where the default partitioner would put 100,000 payments on a topic of 12 partitions, for two keys:
 * the merchant id (one big merchant takes 30% of the payments) and the account id (50,000 accounts).
 * No broker: the same arithmetic as the producer, toPositive(murmur2(key)) % 12. The seed is fixed, so each run
 * prints the same numbers.
 */
fun main() {
    val partitions = 12
    val rnd = Random(42)
    val payments = (1..100_000).map {
        val merchant = if (rnd.nextInt(100) < 30) "m-1" else "m-${rnd.nextInt(2, 2_001)}"
        val account = "acct-${rnd.nextInt(1, 50_001)}"
        merchant to account
    }
    fun spread(name: String, keys: List<String>) {
        val counts = IntArray(partitions)
        for (k in keys) counts[Utils.toPositive(Utils.murmur2(k.toByteArray(Charsets.UTF_8))) % partitions]++
        val average = keys.size / partitions.toDouble()
        println("key = $name")
        println("  records per partition: ${counts.joinToString(" ")}")
        println("  busiest %d, average %.0f, skew %.2f".format(counts.max(), average, counts.max() / average))
    }
    spread("merchant id", payments.map { it.first })
    spread("account id", payments.map { it.second })
}
