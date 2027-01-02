package sfz.found.l03.demo

/** Questions about the same night that need more than one table. Each answer is a count of the simulation in RetryStormDemo.kt. */
private fun line(name: String, app: App, rule: RetryRule, after: Int = app.faultTo) {
    val run = play(app, rule)
    println("%-58s %s".format(name, goodAgain(run, after)?.let { "good again from second $it" } ?: "never in ${app.seconds} seconds"))
}

private fun rows(run: List<Row>, look: List<Int>) {
    println("second  payments  requests   good   late  waiting")
    for (r in run) if (r.t in look) println("%6d %9d %9d %6d %6d %8d".format(r.t, r.payments, r.requests, r.good, r.late, r.waiting))
}

fun main() {
    val app = App()
    println("== 1. two hours, and a queue that holds 50,000")
    rows(play(app.copy(seconds = 7_200), UpTo4()), listOf(9, 60, 600, 3_600, 7_199))
    println("== 2. both servers start again at second 100, for 30 seconds, with an empty queue")
    rows(play(app.copy(seconds = 400, restart = 100..129), UpTo4()), listOf(99, 129, 130, 131, 132, 133, 135, 140, 399))
    println("== 3. from second 100 on, only 200 of 800 payments may come in; later all of them again")
    for (pause in listOf(30, 60, 120, 300))
        line("only 200 for $pause seconds", app.copy(seconds = 900, letIn = mapOf(100 until 100 + pause to 200)), UpTo4(), 100 + pause)
    rows(play(app.copy(seconds = 400, letIn = mapOf(100..219 to 200)), UpTo4()), listOf(99, 100, 106, 110, 150, 160, 165, 170, 219, 220, 230, 399))
    println("== 4. how many payments in a second can the storm live on?")
    for (n in listOf(200, 240, 260, 300, 400))
        line("from second 100 on, $n payments", app.copy(seconds = 3_600, letIn = mapOf(100..3_599 to n)), UpTo4(), 100)
    println("== 5. a short fault and a long one")
    for (len in listOf(2, 4, 5, 6, 8, 10, 12, 15, 20, 30)) {
        line("fault of $len s, retries at once", app.copy(seconds = 600, faultTo = 10 + len), UpTo4())
        line("fault of $len s, retries after a pause", app.copy(seconds = 600, faultTo = 10 + len), Pause())
    }
    println("== 6. a look at an old request is not free")
    for (cost in listOf(0.0, 0.05, 0.1, 0.2, 0.3, 0.5)) {
        line("skip costs $cost of a payment, 3 retries", app.copy(seconds = 600, skipOld = true, skipCost = cost), UpTo4())
        line("skip costs $cost of a payment, budget", app.copy(seconds = 600, skipOld = true, skipCost = cost), Budget())
    }
    println("== 7. a budget of another size, with no skip")
    for (part in listOf(0.05, 0.1, 0.2, 0.25, 0.3, 0.5)) line("budget of ${(part * 100).toInt()} percent", app.copy(seconds = 1_200), Budget(part))
    println("== 8. on a quiet night, and with a third server")
    line("400 payments, one of two servers gone, 3 retries", app.copy(payments = 400), UpTo4())
    println("good answers in the fault, second 20: ${play(app.copy(payments = 400), UpTo4())[20].good} of 400")
    line("800 payments, three servers, one gone, 3 retries", app.copy(canDo = 1_500, canDoInFault = 1_000), UpTo4())
    println("good answers in the fault, second 20: ${play(app.copy(canDo = 1_500, canDoInFault = 1_000), UpTo4())[20].good} of 800")
    println("== 9. the fault with each rule: payments of the 30 seconds and good answers in them")
    for ((name, a, r) in listOf(Triple("retry", app, UpTo4()), Triple("none", app, None), Triple("budget", app, Budget()), Triple("skip", app.copy(skipOld = true), UpTo4()), Triple("both", app.copy(skipOld = true), Budget()))) {
        val run = play(a, r).filter { it.t in 10..39 }
        println("%-8s %,d payments, %,d good".format(name, run.sumOf { it.payments }, run.sumOf { it.good }))
    }
    println("== 10. the line is cut for one second, and each request gets a no at once")
    for ((name, r) in listOf("retries at once" to UpTo4(), "retries after a pause" to Pause())) {
        val c = Count(); play(app.copy(seconds = 60, faultFrom = 0, faultTo = 0, cut = 10_000..10_999), r, c)
        println("%-24s %,d payments, %,d not paid".format(name, c.payments, c.payments - c.seen))
    }
    println("== 11. payments that were made when the phone did not wait any more, in ten minutes")
    for ((name, a, r) in listOf(Triple("retry", app, UpTo4()), Triple("budget", app, Budget()), Triple("both", app.copy(skipOld = true), Budget()))) {
        val c = Count(); play(a.copy(seconds = 600), r, c)
        println("%-8s %,d payments, %,d saw paid, %,d made too late".format(name, c.payments, c.seen, c.madeTooLate))
    }
    println("== 12. a request of a payment that is already made costs less work than a new payment")
    for (cost in listOf(1.0, 0.5, 0.2, 0.1, 0.08, 0.06, 0.05, 0.02, 0.0))
        line("a repeat costs $cost of a payment, 3 retries", app.copy(seconds = 600, repeatCost = cost), UpTo4())
    for (cost in listOf(0.1, 0.05)) line("a repeat costs $cost, two hours", app.copy(seconds = 7_200, repeatCost = cost), UpTo4())
    println("== 13. the full evening: second 1,200 = 21:20 both servers start again, second 7,200 = 23:00 only 200 of 800 for 5 minutes")
    val evening = play(app.copy(seconds = 7_800, restart = 1_200..1_229, letIn = mapOf(7_200..7_499 to 200)), UpTo4())
    rows(evening, listOf(9, 60, 1_199, 1_230, 1_231, 1_232, 1_233, 3_600, 7_199, 7_440, 7_460, 7_499, 7_500, 7_799))
    println("good answers from second 60 to 7,199: %,d".format(evening.filter { it.t in 60..7_199 }.sumOf { it.good }))
}
