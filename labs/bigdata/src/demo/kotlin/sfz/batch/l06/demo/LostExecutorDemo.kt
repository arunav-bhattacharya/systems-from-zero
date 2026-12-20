package sfz.batch.l06.demo

import org.apache.logging.log4j.Level
import org.apache.logging.log4j.core.config.Configurator
import org.apache.spark.ShuffleDependency
import org.apache.spark.SparkEnv
import org.apache.spark.TaskContext
import org.apache.spark.api.java.JavaSparkContext
import org.apache.spark.scheduler.SparkListener
import org.apache.spark.scheduler.SparkListenerTaskEnd
import org.apache.spark.shuffle.FetchFailedException
import scala.Tuple2

/**
 * A stage 2 task cannot fetch the shuffle files of stage 1, as when the executor that wrote them is
 * gone. The task reports a fetch failure (the exception that Spark throws when a shuffle block is
 * missing), and the scheduler runs stage 1 again before it runs stage 2 again.
 */
fun main() {
    val spark = demoSpark("local[2,4]")
    Configurator.setLevel("org.apache.spark", Level.OFF)    // no stack trace for the planned failure
    val sc = JavaSparkContext(spark.sparkContext())
    spark.sparkContext().addSparkListener(object : SparkListener() {
        override fun onTaskEnd(taskEnd: SparkListenerTaskEnd) {
            val info = taskEnd.taskInfo()
            println("  stage %d (attempt %d), partition %d: %s".format(
                taskEnd.stageId(), taskEnd.stageAttemptId(), info.index(),
                if (info.successful()) "ok" else "FAILED (${taskEnd.reason().javaClass.simpleName})"))
        }
    })

    // stage 1: count the payments of each of 5 merchants in 4 partitions; stage 2: the sums
    val counts = sc.parallelize((0 until 40_000).toList(), 4)
        .mapToPair { i -> Tuple2(i % 5, 1) }
        .reduceByKey { a, b -> a + b }
    val shuffleId = (counts.rdd().dependencies().head() as ShuffleDependency<*, *, *>).shuffleId()

    val checked = counts.mapPartitions { rows ->
        val ctx = TaskContext.get()
        // the first try of stage 2, partition 0, finds the files of map task 0 gone
        if (ctx.partitionId() == 0 && ctx.stageAttemptNumber() == 0) {
            throw FetchFailedException(SparkEnv.get().blockManager().blockManagerId(), shuffleId, 0L, 0, 0,
                "shuffle files of map task 0 are gone", null)
        }
        rows
    }
    println("running:")
    val result = checked.collect().associate { it._1() to it._2() }.toSortedMap()
    spark.sparkContext().listenerBus().waitUntilEmpty()
    println("result: $result")
    spark.stop()
}
