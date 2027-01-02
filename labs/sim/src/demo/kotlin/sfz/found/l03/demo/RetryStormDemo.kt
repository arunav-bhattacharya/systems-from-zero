package sfz.found.l03.demo

// The night of the lesson as a small simulation. It counts requests, and it does not wait for real:
// three minutes of the app need less than a second here. It has no connection to the files of the lab,
// but it has a finished retry budget. Do the lab first if you want to write the budget yourself.

import java.util.ArrayDeque
import java.util.PriorityQueue
import kotlin.random.Random

/** Who may send a request again after its wait is over? [number] is the number of the request that got no answer: 1 is the first one. */
interface RetryRule {
    fun onPayment() {}
    fun allow(number: Int): Boolean
    /** A pause before the retry, in ms. */
    fun pauseMs(number: Int): Int = 0
}

/** No retry at all. */
object None : RetryRule {
    override fun allow(number: Int) = false
}

/** One request and up to three retries, each one at once. */
open class UpTo4 : RetryRule {
    override fun allow(number: Int) = number < 4
}

/** The same four requests, with a pause of 1, 2 and 4 seconds, each one with a random part: between half of it and all of it. */
class Pause(private val random: Random = Random(1)) : UpTo4() {
    override fun pauseMs(number: Int): Int {
        val full = 1_000 shl (number - 1)
        return full / 2 + random.nextInt(full / 2 + 1)
    }
}

/** One counter for all phones. A payment puts a part of a coin into the jar, and a retry takes a full coin out. */
class Budget(private val part: Double = 0.1, private val jarHolds: Double = 10.0) : UpTo4() {
    private var coins = 0.0
    override fun onPayment() { coins = minOf(jarHolds, coins + part) }
    override fun allow(number: Int): Boolean {
        if (!super.allow(number) || coins < 1.0) return false
        coins -= 1.0
        return true
    }
}

/** The app: two servers, each one can do 500 requests in a second. Times are in seconds, [waitMs] is in ms. */
data class App(
    val seconds: Int = 200,
    val payments: Int = 800,
    val canDo: Int = 1_000,
    /** A phone stops waiting after this time. */
    val waitMs: Int = 2_000,
    /** One server is gone from second [faultFrom] to second [faultTo]. Then the other one works alone. */
    val faultFrom: Int = 10,
    val faultTo: Int = 40,
    val canDoInFault: Int = 500,
    /** The server throws a request away if its phone does not wait any more. */
    val skipOld: Boolean = false,
    /** The price of such a look: a part of the work of one payment. */
    val skipCost: Double = 0.0,
    /** The work of a request whose payment is already made: 1 is the full work of a payment, 0 is free. */
    val repeatCost: Double = 1.0,
    /** The queue has an end. A request that finds it full is lost, and its phone waits for nothing. */
    val queueHolds: Int = 50_000,
    /** In these seconds nothing works, and at the end the queue is empty: both servers start again. */
    val restart: IntRange = IntRange.EMPTY,
    /** From second to second: only this many payments may come in. */
    val letIn: Map<IntRange, Int> = emptyMap(),
    /** In these ms, each request gets a "no" at once: the line to the app is cut. */
    val cut: IntRange = IntRange.EMPTY,
)

/** What is left at the end: payments whose phone saw "paid", and payments that were made when nobody waited any more. */
class Count(var payments: Int = 0, var seen: Int = 0, var madeTooLate: Int = 0)

/** One second of the run. good: answers to a phone that still waits. late: answers that nobody waits for. */
data class Row(val t: Int, val payments: Int, val requests: Int, val good: Int, val late: Int, val waiting: Int)

fun play(app: App, rule: RetryRule, count: Count? = null): List<Row> {
    class Request(val payment: Int, val number: Int, val until: Int)

    val queue = ArrayDeque<Request>()
    val clocks = ArrayDeque<Request>()                                   // the phones that wait, the oldest first
    val paused = PriorityQueue<Pair<Int, Request>>(compareBy { it.first })
    val answered = HashSet<Int>()                                        // only the payments of the last seconds
    val made = HashSet<Int>()                                            // only if somebody needs it
    val rows = ArrayList<Row>()
    var next = 0
    var newPart = 0.0
    var work = 0.0
    var payments = 0; var requests = 0; var good = 0; var late = 0

    fun send(payment: Int, number: Int, now: Int) {
        requests++
        if (now in app.cut) { if (rule.allow(number)) paused += (now + 10 + rule.pauseMs(number)) to Request(payment, number + 1, 0); return }
        val r = Request(payment, number, now + app.waitMs)
        if (queue.size < app.queueHolds) queue.addLast(r)
        clocks.addLast(r)
    }

    for (now in 0 until app.seconds * 1_000) {
        val t = now / 1_000
        // 1. new payments come, and each one sends its first request
        newPart += (app.letIn.entries.firstOrNull { t in it.key }?.value ?: app.payments) / 1_000.0
        while (newPart >= 1.0) { newPart -= 1.0; rule.onPayment(); send(next++, 1, now); payments++ }
        while (paused.isNotEmpty() && paused.peek().first <= now) { val r = paused.poll().second; send(r.payment, r.number, now) }
        // 2. the servers take requests from the queue, the oldest first. They cannot see if a phone still waits
        val off = t in app.restart
        if (off) queue.clear()
        work += (if (off) 0 else if (t in app.faultFrom until app.faultTo) app.canDoInFault else app.canDo) / 1_000.0
        while (work >= 1.0 && queue.isNotEmpty()) {
            val r = queue.pollFirst()
            if (app.skipOld && now > r.until) { work -= app.skipCost; continue }
            work -= if (app.repeatCost < 1.0 && !made.add(r.payment)) app.repeatCost else 1.0
            if (now <= r.until && answered.add(r.payment)) good++ else late++
            if (count != null && made.add(r.payment)) { if (now <= r.until) count.seen++ else count.madeTooLate++ }
        }
        if (queue.isEmpty()) work = minOf(work, 1.0)
        // 3. a phone whose wait is over sends a retry, or it gives up
        while (clocks.isNotEmpty() && clocks.peekFirst().until <= now) {
            val r = clocks.pollFirst()
            if (answered.remove(r.payment)) continue
            if (!rule.allow(r.number)) continue
            val pause = rule.pauseMs(r.number)
            if (pause == 0) send(r.payment, r.number + 1, now) else paused += (now + pause) to Request(r.payment, r.number + 1, 0)
        }
        if (now % 1_000 == 999) {
            rows += Row(t, payments, requests, good, late, queue.size)
            payments = 0; requests = 0; good = 0; late = 0
        }
    }
    count?.payments = next
    return rows
}

/** The first second after the fault from which each later second has at least 95 good answers for 100 payments. */
fun goodAgain(run: List<Row>, after: Int): Int? {
    val rest = run.filter { it.t >= after }
    val bad = rest.indexOfLast { it.good < 0.95 * it.payments }
    return if (bad == rest.lastIndex) null else rest[bad + 1].t
}

private val LOOK = listOf(9, 10, 13, 15, 20, 39, 40, 41, 60, 100, 120, 199)

private fun show(name: String, app: App, rule: RetryRule, look: List<Int> = LOOK) {
    val run = play(app, rule)
    println("-- $name")
    println("second  payments  requests   good   late  waiting")
    for (r in run) if (r.t in look) println("%6d %9d %9d %6d %6d %8d".format(r.t, r.payments, r.requests, r.good, r.late, r.waiting))
    if (!app.restart.isEmpty() || app.letIn.isNotEmpty()) return
    println(goodAgain(run, app.faultTo)?.let { "the fault ends at second ${app.faultTo}, good again from second $it" }
        ?: "the fault ends at second ${app.faultTo}, never good again in this run")
}

/**
 * 800 payments in a second, and two servers that can do 1,000 together. From second 10 to second 40 one server is
 * gone. A phone waits 2 seconds for its answer. The word after the command chooses the rule.
 */
fun main(args: Array<String>) {
    val app = App()
    when (val rule = args.firstOrNull() ?: "retry") {
        "retry" -> show("up to 3 retries, at once", app, UpTo4())
        "none" -> show("no retry", app, None)
        "pause" -> show("up to 3 retries, after a pause of 1, 2 and 4 s with a random part", app, Pause())
        "budget" -> show("1 retry for 10 payments", app, Budget())
        "skip" -> show("up to 3 retries, and the servers skip old requests", app.copy(skipOld = true), UpTo4())
        "both" -> show("1 retry for 10 payments, and the servers skip old requests", app.copy(skipOld = true), Budget())
        "restart" -> show("up to 3 retries, and both servers start again at second 100", app.copy(restart = 100..129), UpTo4(), listOf(99, 100, 129, 130, 131, 132, 133, 134, 140, 199))
        "quarter" -> show("up to 3 retries, and only 200 payments may come in from second 100 to 399", app.copy(seconds = 500, letIn = mapOf(100..399 to 200)), UpTo4(), listOf(99, 100, 110, 200, 300, 340, 350, 399, 400, 410, 499))
        else -> println("I do not know the word $rule. Take one of: retry, none, pause, budget, skip, both, restart, quarter")
    }
}
