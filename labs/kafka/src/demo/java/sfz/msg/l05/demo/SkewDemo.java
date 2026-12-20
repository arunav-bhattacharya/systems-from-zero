package sfz.msg.l05.demo;

import org.apache.kafka.common.utils.Utils;

import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Random;

/**
 * Counts where the default partitioner would put 100,000 payments on a topic of 12 partitions, for two keys:
 * the merchant id (one big merchant takes 30% of the payments) and the account id (50,000 accounts).
 * No broker: the same arithmetic as the producer, toPositive(murmur2(key)) % 12. The seed is fixed, so each run
 * prints the same numbers. (java.util.Random, so the numbers differ from the Kotlin twin's kotlin.random.Random.)
 */
public class SkewDemo {
    static final int PARTITIONS = 12;

    public static void main(String[] args) {
        Random rnd = new Random(42);
        List<String> merchants = new ArrayList<>();
        List<String> accounts = new ArrayList<>();
        for (int i = 0; i < 100_000; i++) {
            merchants.add(rnd.nextInt(100) < 30 ? "m-1" : "m-" + (2 + rnd.nextInt(1_999)));
            accounts.add("acct-" + (1 + rnd.nextInt(50_000)));
        }
        spread("merchant id", merchants);
        spread("account id", accounts);
    }

    static void spread(String name, List<String> keys) {
        int[] counts = new int[PARTITIONS];
        for (String k : keys) counts[Utils.toPositive(Utils.murmur2(k.getBytes(StandardCharsets.UTF_8))) % PARTITIONS]++;
        double average = keys.size() / (double) PARTITIONS;
        int busiest = Arrays.stream(counts).max().orElseThrow();
        System.out.println("key = " + name);
        System.out.println("  records per partition: " + String.join(" ", Arrays.stream(counts).mapToObj(String::valueOf).toList()));
        System.out.printf("  busiest %d, average %.0f, skew %.2f%n", busiest, average, busiest / average);
    }
}
