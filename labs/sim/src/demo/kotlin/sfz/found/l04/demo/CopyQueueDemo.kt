package sfz.found.l04.demo

// One noon at Postly: a singer with 3,000,000 followers writes a post at second 0, and David with 5 followers at second 1.
// Twenty other people write a post in each second, and each one has 200 followers.
// Run from the labs folder: ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l04.demo.CopyQueueDemoKt -P args=one
//   one     all copies wait in one queue, the oldest copy goes first; the servers make 10,000 copies in a second
//   more    the same, with ten times the servers
//   small   posts with fewer than 50,000 followers go first
//   mix     a post with more than 50,000 followers is stored one time and not copied
//   evening and peak: no singer; 40 or 60 posts in a second
// The clock is simulated in steps of one millisecond, with no random part, so the output is the same on every machine.

private const val SINGER = 3_000_000
private const val LARGE = 50_000
private const val PROMISE = 5.0

private class Post(val name: String, val at: Int, var left: Int, val followers: Int = left) { var first = -1; var last = -1 }

fun main(args: Array<String>) {
    val rule = args.getOrNull(0) ?: "one"
    val perMs = if (rule == "more") 100 else 10
    val postsPerSecond = when (rule) { "evening" -> 40; "peak" -> 60; else -> 20 }
    val calm = rule == "evening" || rule == "peak"
    val small = ArrayDeque<Post>(); val large = ArrayDeque<Post>()
    val all = ArrayList<Post>(); var waiting = 0L; var made = 0L; var empty = -1
    fun add(p: Post) { all += p; waiting += p.left; if (rule == "small" && p.followers > LARGE) large += p else small += p }
    val end = if (calm) 60 else 600
    println("rule: $rule, %,d copies in a second, $postsPerSecond other posts in a second".format(perMs * 1000))
    println("%8s %14s %16s".format("second", "copies made", "copies that wait"))
    val show = (if (calm) listOf(1, 10, 30, 60) else listOf(1, 10, 29, 31, 60, 120, 240, 299, 301, 400, 499, 501, 600)).toSet()
    for (ms in 0 until end * 1000) {
        if (ms == 0 && !calm) { val p = Post("the singer", 0, if (rule == "mix") 1 else SINGER, SINGER); add(p) }
        if (ms == 1000 && !calm) add(Post("David", ms, 5))
        if (ms * postsPerSecond / 1000 != (ms - 1) * postsPerSecond / 1000 || ms == 0) add(Post("other", ms, 200))
        var can = perMs
        while (can > 0) {
            val q = if (small.isNotEmpty()) small else if (large.isNotEmpty()) large else break
            val p = q.first(); if (p.first < 0) p.first = ms + 1
            val n = minOf(can, p.left); p.left -= n; can -= n; waiting -= n; made += n
            if (p.left == 0) { p.last = ms + 1; q.removeFirst() }
        }
        if (waiting < 1000 && empty < 0 && ms > 1000) empty = ms / 1000
        if ((ms + 1) % 1000 == 0 && (ms + 1) / 1000 in show) { println("%8d %,14d %,16d".format((ms + 1) / 1000, made, waiting)); made = 0 } else if ((ms + 1) % 1000 == 0) made = 0
    }
    if (!calm) for (p in all.filter { it.name != "other" })
        println("%-11s %,d followers: first copy after %.3f s, last copy after %.3f s".format(p.name + ",", p.followers, (p.first - p.at) / 1000.0, (p.last - p.at) / 1000.0))
    val others = all.filter { it.name == "other" && it.last > 0 }
    println("posts of other people that needed more than %.0f s: %,d of %,d".format(PROMISE, others.count { (it.last - it.at) / 1000.0 > PROMISE }, others.size))
    if (!calm) println("the queue is short again (under 1,000 copies) at second $empty")
}
