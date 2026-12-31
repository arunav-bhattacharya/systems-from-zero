"""Lesson conc-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/conc03.py

Each number in this lesson comes from a run on the test Mac (Apple M2 Max, 12 cores, macOS 27.0.1,
OpenJDK 25.0.5). The runs are listed in brief/RETROFIT.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/concurrency/src"
P = "java/workbench/concurrency/l03"
K = "kotlin/workbench/concurrency/l03"
read = lambda p: (ROOT / p).read_text()
demo = lambda name: f"./gradlew :concurrency:demo -Pmain=workbench.concurrency.l03.{name}"
def kt(name):
    """The Kotlin twin of a Java demo: Foo.kt with a top-level main, class FooKt."""
    return {"lang": "kotlin", "title": f"{name}.kt", "src": read(f"{lab}/demo/{K}/{name}.kt"),
            "run": demo(f"{name}Kt"), "file": f"{lab}/demo/{K}/{name}.kt"}
def jv(name):
    return {"lang": "java", "title": f"{name}.java", "src": read(f"{lab}/demo/{P}/{name}.java"),
            "run": demo(name), "file": f"{lab}/demo/{P}/{name}.java", "alt": kt(name)}
def pair(java, kotlin):
    """A Java fence and its Kotlin twin, side by side, as the validator expects."""
    return f"```java\n{java}\n```\n\n```kotlin\n{kotlin}\n```"

# ------------------------------------------------------------------ part 1
S0 = f"""Run `RaceDemo`, and the total is wrong in each run. Two threads share one counter, and each thread adds 1 to the counter 1,000,000 times.

{pair('''static volatile int count = 0;

Runnable work = () -> {
    for (int i = 0; i < 1_000_000; i++) count++;
};
Thread a = new Thread(work), b = new Thread(work);
a.start(); b.start();
a.join(); b.join();
System.out.println(count);   // 2,000,000?''', '''@Volatile var count = 0

val work = { repeat(1_000_000) { count++ } }
val a = thread { work() }
val b = thread { work() }
a.join(); b.join()
println(count)               // 2,000,000?''')}

`join()` waits for a thread to end, so `main` prints the final value of the counter. The correct total is 2,000,000. On the test Mac (Apple M2 Max, 12 cores, JDK 25), one launch of `RaceDemo` printed these lines:

```text
run 1: expected 2,000,000, got 1,604,271 (lost 395,729)
run 2: expected 2,000,000, got 1,994,160 (lost 5,840)
run 3: expected 2,000,000, got 1,535,209 (lost 464,791)
run 4: expected 2,000,000, got 1,182,917 (lost 817,083)
run 5: expected 2,000,000, got 1,374,866 (lost 625,134)
```

Three launches gave 15 totals, and no total was 2,000,000. The lowest total was 997,235, and the highest was 1,994,160. The program printed no exception and no warning. Your totals will be different.

This bug is a race condition: the result depends on the order in which the threads take their turns.

Why is `volatile` on the field? `volatile` makes each thread read the newest value of the field. It does not make `count++` safe: the field was `volatile` in all 15 runs. Without `volatile`, runs 3 to 5 of each launch printed 2,000,000 on the test Mac. The bug was still there. A probable cause: the JIT compiler keeps `count` in a register of the processor for the full loop, so the race does not show.

Why do small tests pass? With 1,000 increments for each thread, all five runs printed 2,000. The two threads did not collide. A test with threads that do not collide proves nothing about thread safety.

Next action: run the box below, and write the total that you expect before each run."""

RUNS = [("Run 1", 1_604_271), ("Run 2", 1_994_160), ("Run 3", 1_535_209), ("Run 4", 1_182_917), ("Run 5", 1_374_866)]
rows0 = [(n, v, f"{v:,}", "sky") for n, v in RUNS]
aria0 = ("Bars: five runs of RaceDemo printed 1,604,271, then 1,994,160, then 1,535,209, then 1,182,917, then 1,374,866. "
         "The correct total is 2,000,000, and no run reached it.")
FIG0 = figure("Five runs gave five different totals, and each total was too low",
              "The total that `RaceDemo` printed in each run. The dashed mark is the correct total: 2,000,000.",
              bars(rows0, 2_000_000, aria0, accent=3, ref=(2_000_000, "correct: 2,000,000")),
              bars(rows0, 2_000_000, aria0, accent=3, wide=False, ref=(2_000_000, "correct: 2,000,000")),
              "One launch on the test Mac (Apple M2 Max, 12 cores, JDK 25). Run 4 lost the most: 817,083 increments. Your totals will be different.")

# ------------------------------------------------------------------ part 2
S1 = """`count++` is three steps: a read, an add and a write. The bytecode shows them. Bytecode is the list of instructions that the Java compiler makes from your code, and the JVM runs these instructions. The JDK tool `javap` prints them. On the test Mac, `javap` printed these instructions for the loop body of `RaceDemo`:

```text
getstatic  count   // read the value of count
iconst_1           // load the number 1
iadd               // add
putstatic  count   // write the result to count
```

A thread can stop between two of these instructions. On a computer with more than one core, a second thread can run the same instructions at the same time.

Follow two threads that each do one increment. `count` starts at 41.

1. T1 reads `count`: 41.
2. T2 reads `count`: 41.
3. T1 adds 1 and writes 42.
4. T2 adds 1 and writes 42.

Two increments ran, and the counter moved by one. This is a lost update. A later thread reads 42, and nothing in the program records the loss.

The pattern has a name: read-modify-write. The code reads a value, calculates a new value from it, and writes the new value. The code assumes that no other thread changed the value between the read and the write. `count++` on a Kotlin `var` compiles to the same three steps.

The fix is to make the three steps one step that no other thread can divide. Such a step is atomic: a second thread sees it before it starts or after it ends, and never between.

In the simulator below, you are the scheduler: the part of the operating system that decides which thread runs next.

Next action: in the simulator, click the threads until the run ends with `count = 1`."""

SIM = {
 "title": "Two increments can end with count = 1",
 "intro": "You are the scheduler. Click a thread to run its next line. Make the run end with count = 1.",
 "vars": {"count": 0},
 "threads": [
  {"name": n, "steps": [
   {"op": "read", "var": "count", "reg": "r", "code": "int r = count;"},
   {"op": "add", "reg": "r", "n": 1, "code": "r = r + 1;"},
   {"op": "write", "var": "count", "reg": "r", "code": "count = r;"}]} for n in ("T1", "T2")],
 "goal": {"var": "count", "eq": 1, "say": "Lost update. The two threads read 0 before the first write, so two increments gave 1."}
}

# ------------------------------------------------------------------ part 3
S2 = f"""Use one map call for the full update: `merge`. Two calls on a thread-safe map still lose updates.

A bank adds each deposit to a balance:

{pair('''void deposit(long cents) {
    balanceCents += cents;     // read, add, write
}''', '''fun deposit(cents: Long) {
    balanceCents += cents      // read, add, write
}''')}

`+=` is a read, an add and a write, the same as `count++`. A usual idea is to keep the balances in a `ConcurrentHashMap`. This JDK map is thread-safe: many threads can call it at the same time, and each call is atomic.

`LostDepositDemo` tests the idea. Eight threads each put 200,000 deposits of one cent into one account, in three ways:

{pair('''balanceCents += 1;                                   // 1. a plain field
balances.put(ACCOUNT, balances.get(ACCOUNT) + 1);    // 2. a thread-safe map, two calls
balances.merge(ACCOUNT, 1L, Long::sum);              // 3. the same map, one call''', '''balanceCents += 1                                    // 1. a plain field
balances[ACCOUNT] = balances.getValue(ACCOUNT) + 1   // 2. a thread-safe map, two calls
balances.merge(ACCOUNT, 1L, Long::plus)              // 3. the same map, one call''')}

On the test Mac, one run printed:

```text
balanceCents += 1    expected 1,600,000 cents, got 392,607 (lost 1,207,393)
put(get() + 1)       expected 1,600,000 cents, got 201,537 (lost 1,398,463)
merge(1, Long::sum)  expected 1,600,000 cents, got 1,600,000 (lost 0)
```

In three runs, the map with two calls kept between 186,109 and 234,686 cents of 1,600,000. In each run, it lost more than the plain field.

Why does a thread-safe map lose deposits? The map makes each call atomic. It makes no promise about two calls. Between `get` and `put`, a second thread can get the same old balance. Then the two threads put the same new balance, and one deposit is lost.

`merge(ACCOUNT, 1L, Long::sum)` does the read, the add and the write as one atomic step on that key. It was exact in all three runs. This result does not show that `merge` is fast. It shows only that `merge` loses nothing.

Next action: run the box below, and compare the three lines with your guess."""

rows2 = [("Plain field", 392_607, "392,607", "sky"), ("Map: get, then put", 201_537, "201,537", "sky"), ("Map: merge", 1_600_000, "1,600,000", "mint")]
aria2 = ("Bars: of 1,600,000 cents, the plain field kept 392,607, the map with get and then put kept 201,537, "
         "and the map with merge kept all 1,600,000.")
FIG2 = figure("Two calls on a thread-safe map kept only 201,537 of 1,600,000 cents",
              "Cents in the account after 1,600,000 deposits of one cent, for each way to write the deposit.",
              bars(rows2, 1_600_000, aria2, accent=1), bars(rows2, 1_600_000, aria2, accent=1, wide=False),
              "One run of `LostDepositDemo` on the test Mac. `merge` was exact in three runs of three.")

# ------------------------------------------------------------------ part 4
S3 = f"""Make the check and the action one call: `putIfAbsent`. A check and a later action leave a gap, and a second thread can act in the gap.

A phone app sends a payment and gets no reply on a slow network, so it sends the payment again. Two copies of one payment arrive, and two threads can handle them at the same time. So the bank keeps a map of recorded payments, and its code checks the map first:

{pair('''if (!recordedBy.containsKey(paymentId)) {   // check
    checkPayment(payment);                  // a slow step
    recordedBy.put(paymentId, me);          // act
    record(payment);                        // the money moves
}''', '''if (!recordedBy.containsKey(paymentId)) {   // check
    checkPayment(payment)                   // a slow step
    recordedBy[paymentId] = me              // act
    record(payment)                         // the money moves
}''')}

Two threads can check before the first thread acts. Each thread sees a new payment and records it, so the money moves two times. This form is check-then-act: the code tests a condition and then acts, and it assumes that the condition is still true.

`DoublePostingDemo` makes the gap easy to see. Eight threads each get the same 1,000 payments, and a short loop takes the place of the slow step. On the test Mac, three runs printed:

```text
payments: 1,000  times recorded: 2,394  duplicates: 1,394
payments: 1,000  times recorded: 2,396  duplicates: 1,396
payments: 1,000  times recorded: 1,869  duplicates: 869
```

The fix is one call that does the check and the action:

{pair('''checkPayment(payment);                                // slow, and not in a gap
if (recordedBy.putIfAbsent(paymentId, me) == null) {  // check and act in one call
    record(payment);                                  // only one thread gets here
}''', '''checkPayment(payment)                                 // slow, and not in a gap
if (recordedBy.putIfAbsent(paymentId, me) == null) {  // check and act in one call
    record(payment)                                   // only one thread gets here
}''')}

`putIfAbsent` returns the previous value, or `null` if the key was not there. For one key, only one caller gets `null`. With this change, three runs on the test Mac each recorded exactly 1,000 payments.

The limit: this fix works in one running program. It does not cover two copies of the program on two computers.

Next action: run the box below, and write the number of duplicates."""

def gap_wide():
    s = Svg(700, 186, "Timeline with two rows. Teller A checks payment p7 and sees that it is new. Teller B checks p7 in the gap "
            "before A records it, and also sees that it is new. Then A records p7, and B records p7 again.")
    s.card(100, 20, 150, 46, "A: check p7", "sky", sub="new")
    s.card(160, 86, 150, 46, "B: check p7", "sky", sub="new")
    s.card(320, 20, 60, 112, "gap", "acc")
    s.card(390, 20, 150, 46, "A: record p7", "stone", sub="money moves")
    s.card(450, 86, 150, 46, "B: record p7", "stone", sub="moves again")
    s.line(100, 152, 600, 152, "ln", head=True)
    s.text(350, 174, "time", "cap mute")
    return s.svg()

def gap_phone():
    s = Svg(340, 190, "Timeline from top to bottom. Teller A and teller B each check payment p7 and see that it is new. "
            "After the gap, A records p7, and B records p7 again.")
    s.text(85, 16, "Teller A", "cap mute").text(255, 16, "Teller B", "cap mute")
    s.card(10, 26, 150, 46, "check p7", "sky", sub="new")
    s.card(180, 26, 150, 46, "check p7", "sky", sub="new")
    s.card(10, 84, 320, 30, "gap", "acc")
    s.card(10, 126, 150, 46, "record p7", "stone", sub="money moves")
    s.card(180, 126, 150, 46, "record p7", "stone", sub="moves again")
    return s.svg()

FIG3 = figure("Teller B checks payment p7 in the gap, so two tellers record it",
              "Each card is one step of a teller thread, in the order of time.",
              gap_wide(), gap_phone(),
              "The gap is the time between the check and the action. `putIfAbsent` leaves no gap, because the check and the action are one call.")

# ------------------------------------------------------------------ part 5
S4 = """Choose the first fix in this list that fits the job.

1. Do not share. Each thread gets its own counter, and `main` adds the counters after the joins.
2. Use one atomic call of the library: `merge`, `putIfAbsent`, `computeIfAbsent`, `Set.add`, or an atomic class such as `AtomicInteger`.
3. Put a lock around the full group of steps. A lock lets one thread at a time into a piece of code, and the other threads wait.

Each fix does two jobs. It makes the group of steps atomic, so no thread runs between the steps. It also makes the result visible, so the next thread reads the new value.

Which fix covers which job? One atomic call covers one variable or one key. A lock covers a group of steps of any size, and each caller waits for its turn.

A lock has two conditions:

- The lock must cover the reads. A `synchronized` setter with a plain getter is still wrong, because nothing gives the reader the newest value.
- The lock must cover the full action. One lock on `containsKey` and a second lock on `put` leave the same gap.

The limit of one call shows in a transfer. A transfer takes money from one account and puts it into a second account. No map call changes two keys in one step, and two atomic calls in sequence leave a gap. Between the calls, a reader sees money that is in no account. That job needs a lock, and the lesson on `synchronized` gives its rules.

Next action: do the box below, and choose a fix for each of its three jobs."""

def transfer(locked):
    def draw(s, x, y):
        if locked:
            s.rect(x, y, 320, 66, "card lilac").text(x + 160, y + 17, "one step", "cap")
        else:
            for k in (0, 194):
                s.rect(x + k, y, 126, 66, "card lilac").text(x + k + 63, y + 17, "one step", "cap")
        s.card(x + 8, y + 26, 110, 32, "take from a", "sky").card(x + 202, y + 26, 110, 32, "add to b", "sky")
        if locked:
            s.line(x + 160, y + 106, x + 160, y + 78).line(x + 146, y + 78, x + 174, y + 78)
        else:
            s.card(x + 134, y + 26, 52, 32, "gap", "acc")
            s.line(x + 160, y + 106, x + 160, y + 64, "ln", True)
        s.card(x + 80, y + 112, 160, 46, "reader", "stone", sub="waits for the lock" if locked else "money is missing")
    return draw

L4 = ("Two versions of one transfer. With two atomic calls, there is a gap after the money leaves account a and before it is in account b, and a reader comes into the gap and misses the money. "
      "With one lock around the two steps, the reader waits outside.")
V4 = [("Two atomic calls", transfer(False)), ("One lock", transfer(True))]
FIG4 = figure("Two atomic calls leave a gap in a transfer, and one lock closes it",
              "A transfer takes money from account a and adds it to account b. A frame is one step for the other threads.",
              compare(L4, 160, *V4), compare(L4, 160, *V4, wide=False),
              "A transfer changes two balances, and no map call changes two keys in one step.")

# ------------------------------------------------------------------ part 6
S5 = f"""Fix `RaceDemo` in two ways, and each way prints 2,000,000 in each run. The first way is a lock:

{pair('''static synchronized void inc() { count++; }   // in the loop: inc();''', '''private val lock = Any()                      // in the loop: synchronized(lock) { count++ }''')}

The second way is an atomic class:

{pair('''static final AtomicInteger count = new AtomicInteger();   // in the loop: count.incrementAndGet();''', '''private val count = AtomicInteger()                       // in the loop: count.incrementAndGet()''')}

On the test Mac, each fix printed 2,000,000 in ten runs of ten.

Is a fix slow? Each run did 2,000,000 increments on two threads. These are the times of ten runs of each version:

- The broken counter took 13 to 41 ms.
- The `synchronized` counter took 7 to 56 ms.
- The `AtomicInteger` counter took 8 to 16 ms.

The times of the `synchronized` counter changed the most. Its first two runs took 42 to 56 ms, and its later runs took 7 to 15 ms. A probable cause: the JIT compiler makes the code faster while the program runs.

These numbers do not show which fix is faster in your program. They come from one small test with two threads, and all versions ran in one JVM. Make the code correct first. Then measure the speed more than one time.

To measure a run, call `System.nanoTime()` before the two starts and after the two joins.

Next action: do the box below, and write the five totals of each fix."""

def ranges(wide):
    data = [("Broken counter", 13, 41, "stone"), ("synchronized", 7, 56, "sky"), ("AtomicInteger", 8, 16, "acc")]
    label = ("Range bars for ten runs. The broken counter took 13 to 41 milliseconds, the synchronized counter 7 to 56, "
             "and the AtomicInteger counter 8 to 16.")
    top = 60
    if wide:
        s = Svg(700, 150, label)
        left, span = 140, 430
        for v in (0, 20, 40, 60):
            x = left + span * v / top
            s.line(x, 22, x, 124, "axis")
            s.text(x, 142, f"{v} ms", "cap sm mute")
        for i, (name, lo, hi, hue) in enumerate(data):
            y = 28 + i * 32
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left + span * lo / top, y, span * (hi - lo) / top, 24, "bar " + hue, rx=3)
            s.text(690, y + 16, f"{lo} to {hi} ms", "lbl num", "end")
        return s.svg()
    s = Svg(340, 166, label)
    left, span = 10, 216
    s.line(left, 142, left + span, 142, "axis")
    for v in (0, 30, 60):
        x = left + span * v / top
        s.line(x, 142, x, 147, "axis")
        s.text(max(x, 22), 160, f"{v} ms", "cap sm mute")
    for i, (name, lo, hi, hue) in enumerate(data):
        y = 4 + i * 44
        s.text(left, y + 15, name, "lbl", "start")
        s.rect(left + span * lo / top, y + 20, span * (hi - lo) / top, 18, "bar " + hue, rx=3)
        s.text(330, y + 34, f"{lo} to {hi} ms", "lbl num", "end")
    return s.svg()

FIG5 = figure("Each fix gave the correct total, and the AtomicInteger counter took 8 to 16 ms",
              "The shortest and the longest time of ten runs, in milliseconds. Each run did 2,000,000 increments on two threads.",
              ranges(True), ranges(False),
              "Measured on the test Mac, with all three versions in one JVM. The broken counter printed a wrong total in each run.")

# ------------------------------------------------------------------ the record
L = {
 "id": "conc-03",
 "format": 2,
 "title": "Race conditions: why count++ lies",
 "minutes": 55,
 "goal": "By the end, you can find the two forms of race condition in real code: read-modify-write and check-then-act. You can fix each form with one atomic step.",
 "before": [
  {"id": "conc-01", "idea": "A thread is one path of work in a program, and all threads of a program share its memory."},
  {"id": "conc-02", "idea": "`join()` waits for a thread to end. After `join()` returns, the caller sees each value that the thread wrote."}
 ],
 "warmup": {
  "q": "Two threads each run `count++` 1,000,000 times on one shared `int count`. The program does this 15 times on a Mac with 12 cores. How many of the 15 runs print 2,000,000?",
  "options": ["All 15 runs, because `count++` is one statement", "About half of the runs", "No run", "Only the first run of each launch"],
  "answer": 2,
  "why": "On the test Mac, no run of 15 printed 2,000,000. The totals were between 997,235 and 1,994,160. `count++` is a read, an add and a write, and the two threads frequently read the same old value. Your totals will be different."
 },
 "sections": [
  {"h": "Two threads lose updates on one counter", "body": S0, "figure": FIG0,
   "try": {"title": "See the counter lose updates", "minutes": 4,
    "steps": ["Open `RaceDemo` in the labs project, and write the total that you expect.",
              "Run the command of the box from the `labs` folder.",
              "Add `-Pargs=1000` to the command, and run it again."],
    "code": jv("RaceDemo"),
    "expect": "With 1,000,000 increments for each thread, each run prints a total below 2,000,000. On the test Mac, the totals of 15 runs were between 997,235 and 1,994,160. With 1,000 increments for each thread, all five runs printed 2,000. The bug is the same in the two cases. With 1,000 increments, it does not show."}},
  {"h": "Inside count++: a read, an add and a write", "body": S1, "sim": SIM,
   "refs": [{"title": "Thread interference (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/interfere.html", "kind": "read"}],
   "try": {"title": "Read the bytecode of count++", "minutes": 3,
    "steps": ["Run `RaceDemo` one time, so that Gradle compiles the class.",
              "Run the command of the box from the `labs` folder.",
              "Find `lambda$main$0` in the output, and mark the read, the add and the write."],
    "code": {"lang": "bash", "title": "javap", "src": "javap -c -p concurrency/build/classes/java/demo/workbench/concurrency/l03/RaceDemo.class\n"},
    "expect": "The loop body has four instructions in this order: `getstatic`, `iconst_1`, `iadd`, `putstatic`. The first is the read, the third is the add, and the fourth is the write. The numbers after `#` can be different on your computer."}},
  {"h": "A thread-safe map still loses deposits", "body": S2, "figure": FIG2,
   "try": {"title": "Lose deposits in three ways", "minutes": 4,
    "steps": ["Read `LostDepositDemo`, and write which of its three lines you expect to be exact.",
              "Run the command of the box three times, and compare the losses.",
              "In version 2, replace the `put` line with a `compute` call, and run the demo. Java: `balances.compute(ACCOUNT, (k, v) -> v + 1);`. Kotlin: `balances.compute(ACCOUNT) { _, v -> (v ?: 0L) + 1 }`."],
    "code": jv("LostDepositDemo"),
    "expect": "The first two lines lose most of the 1,600,000 cents, and the loss is different in each run. `merge` is exact. `compute` is also exact: on the test Mac, three runs gave 1,600,000. `compute` runs your function in the map, as one step on that key."}},
  {"h": "Check-then-act records one payment two times", "body": S3, "figure": FIG3,
   "try": {"title": "Record a payment two times, then one time", "minutes": 4,
    "steps": ["Run `DoublePostingDemo` with the command of the box, and write the number of duplicates.",
              "Replace the check and the `put` with one call: `if (recordedBy.putIfAbsent(payment, me) == null) recorded.incrementAndGet();`. In Kotlin, write `\"teller-$c\"` in the place of `me`.",
              "Keep the spin loop before the new line, and run the demo three times."],
    "code": jv("DoublePostingDemo"),
    "expect": "Before the change, the demo records many payments more than one time. On the test Mac, three runs recorded 2,394, 2,396 and 1,869 payments for 1,000. After the change, three runs each recorded exactly 1,000. Each teller still runs the slow step, and only one teller records each payment."}},
  {"h": "Three fixes, and the limit of one call", "body": S4, "figure": FIG4,
   "try": {"title": "Choose a fix for three jobs", "minutes": 2,
    "steps": ["Read the three jobs: a visit counter, a seat that sells one time, and a transfer between two accounts.",
              "For each job, write the first fix of the list that fits."],
    "expect": "The counter needs one atomic class, such as `AtomicInteger`. The seat needs one atomic call: `putIfAbsent`. The transfer needs a lock, because it changes two balances."}},
  {"h": "Fix the counter, then measure the time", "body": S5, "figure": FIG5,
   "try": {"title": "Fix RaceDemo in two ways", "minutes": 4,
    "steps": ["In `RaceDemo`, add the lock of the first code pair, and use it in the loop.",
              "Run the demo, and write the five totals.",
              "Undo the change. Then change `count` to an `AtomicInteger`, as in the second code pair.",
              "Run the demo again, and write the five totals."],
    "expect": "Each version prints 2,000,000 in all five runs. On the test Mac, ten runs of each version printed 2,000,000. With an `AtomicInteger`, set the counter to zero with `count.set(0)`, and print `count.get()`."}}
 ],
 "analogy": "Two cashiers share one paper tally of the sales of the day. Each cashier reads the total, adds one sale, and writes the new total. If the two cashiers read 41 at the same moment, the two cashiers write 42, and one sale is gone. One pen is the fix: a cashier reads, adds and writes only while that cashier holds the pen. The picture breaks at speed: a thread does these steps millions of times in one second, so a rare collision occurs in almost each run.",
 "in_your_world": "You meet read-modify-write in each counter, balance, stock level and rate limit that more than one thread changes. You meet check-then-act in each cache and in each check for a duplicate. If more than one copy of a service runs, the atomic step moves to the database that the copies share. Make the payment id a unique key, insert it first, and read a duplicate-key error as \"recorded before\".",
 "mistake": "The usual mistake is to trust the name `ConcurrentHashMap`. The map makes each call atomic, and the bug is between two calls: `get` and then `put`, or `containsKey` and then `put`. The bug shows on a busy day, as a balance that is too low or a payment that is recorded two times. Search the code for `containsKey(` with a `put(` after it. Replace the two calls with `putIfAbsent`, `computeIfAbsent` or `merge`.",
 "compare": {
  "title": "The same race and the same fix in Java and Kotlin",
  "java": {"title": "AccountBalance.java", "src": "public class AccountBalance {\n    private long balanceCents;\n\n    // Wrong: balanceCents += cents is a read, an add and a write\n    public void depositBroken(long cents) { balanceCents += cents; }\n\n    // Correct: one thread at a time, and readers take the same lock\n    public synchronized void deposit(long cents) { balanceCents += cents; }\n    public synchronized long balance() { return balanceCents; }\n}"},
  "kotlin": {"title": "AccountBalance.kt", "src": "class AccountBalance {\n    private var balanceCents = 0L\n\n    // Wrong: compiles to the same read, add and write\n    fun depositBroken(cents: Long) { balanceCents += cents }\n\n    // Correct: Kotlin has no synchronized modifier; the annotation does the same job\n    @Synchronized fun deposit(cents: Long) { balanceCents += cents }\n    @Synchronized fun balance(): Long = balanceCents\n}"},
  "note": "The two classes have the same race and the same fix. Kotlin has no `synchronized` modifier, so the fix is the `@Synchronized` annotation. `+=` on a Kotlin `var` compiles to the same read, add and write. `AtomicInteger` and `ConcurrentHashMap.merge` work the same from the two languages."
 },
 "worked": {
  "title": "Find and fix the race in a check for duplicates",
  "steps": [
   {"say": "A payment desk ignores a payment that it recorded before. It runs on four threads, and in this example one record takes about 80 ms. `ConcurrentHashMap.newKeySet()` gives a thread-safe set. Find the form of the race before you read the next step.",
    "code": "class PaymentDesk {\n    private final Set<String> recorded = ConcurrentHashMap.newKeySet();\n\n    void handle(Payment p) {\n        if (recorded.contains(p.id())) return;   // check\n        bank.record(p);                          // about 80 ms\n        recorded.add(p.id());                    // act\n    }\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "class PaymentDesk {\n    private val recorded: MutableSet<String> = ConcurrentHashMap.newKeySet()\n\n    fun handle(p: Payment) {\n        if (p.id in recorded) return             // check\n        bank.record(p)                           // about 80 ms\n        recorded += p.id                         // act\n    }\n}"},
   {"say": "The form is check-then-act, with a gap of about 80 ms. Two threads that handle two copies of one payment in that gap pass the `contains` check. Then the payment is recorded two times. The set is thread-safe, and that does not help: the race is between the calls.", "code": "", "lang": ""},
   {"say": "Claim the id first, in one atomic call. `Set.add` returns `false` if the id was in the set, so only one thread goes past the first line. If the record fails, remove the id, so that a retry can record the payment.",
    "code": "void handle(Payment p) {\n    // 1. claim the id: add() returns false if it was in the set\n    if (!recorded.add(p.id())) return;\n    try {\n        bank.record(p);                     // 2. record\n    } catch (RuntimeException ex) {\n        recorded.remove(p.id());            // 3. release after a failure\n        throw ex;\n    }\n}", "lang": "java",
    "alt_lang": "kotlin", "alt_code": "fun handle(p: Payment) {\n    // 1. claim the id: add() returns false if it was in the set\n    if (!recorded.add(p.id)) return\n    try {\n        bank.record(p)                      // 2. record\n    } catch (ex: RuntimeException) {\n        recorded.remove(p.id)               // 3. release after a failure\n        throw ex\n    }\n}"},
   {"say": "This fix works in one running program. It does not cover a restart, and it does not cover a second copy of the program on a second computer. For those cases, put the claim in the database that all copies share. Insert the payment id into a table with a unique key before you record the payment. A duplicate-key error then means \"recorded before\".",
    "code": "INSERT INTO recorded_payment (payment_id, received_at)\nVALUES (?, CURRENT_TIMESTAMP);   -- a second insert with the same id fails", "lang": "sql"}
  ]
 },
 "lab": {
  "title": "Make threads collide, then fix two races",
  "minutes": 15,
  "files": [f"{lab}/main/{P}/Hammer.java", f"{lab}/main/{P}/HitCounter.java", f"{lab}/main/{P}/SeatMap.java"],
  "run": "./gradlew :concurrency:test --tests 'workbench.concurrency.l03.*'",
  "steps": [
   "Read the three classes. `Hammer` starts threads at the same moment, `HitCounter` counts page visits, and `SeatMap` sells each seat one time.",
   "Run the tests, and read the messages. On the test Mac, all five tests failed before the fix.",
   "Write `Hammer.run` with two `CountDownLatch` objects: `ready` with the count `threads`, and `go` with the count 1.",
   "Fix `HitCounter` so that `hit()` and `total()` are safe. Then fix `SeatMap.book` with one map call and no `synchronized`.",
   "Run the tests three times, and write the result of each run."
  ],
  "hints": [
   "In `Hammer`, each thread calls `ready.countDown()`, then `go.await()`, then the task. The caller calls `ready.await()`, then `go.countDown()`, and then joins each thread.",
   "In the lambda of a thread, `go.await()` throws `InterruptedException`. Catch it, call `Thread.currentThread().interrupt()`, and return.",
   "`putIfAbsent` returns the previous value, or `null` if the key was not there. Keep the call to `priceTheSeat()` before it."
  ],
  "done_when": "All five tests in `RaceConditionsTest` pass in three runs in sequence."
 },
 "drill": {
  "title": "Write the start-line harness from memory",
  "minutes": 5,
  "prompt": "Close this page and the lab. In an empty file, write `static void collide(int n, Runnable task)`. It starts `n` threads, releases them at the same moment, and returns after all threads end. Then compare your code with the answer.",
  "answer": {"lang": "java", "src": "static void collide(int n, Runnable task) throws InterruptedException {\n    CountDownLatch ready = new CountDownLatch(n);\n    CountDownLatch go = new CountDownLatch(1);\n    List<Thread> threads = new ArrayList<>();\n    for (int i = 0; i < n; i++) {\n        Thread t = new Thread(() -> {\n            ready.countDown();\n            try { go.await(); }\n            catch (InterruptedException e) { Thread.currentThread().interrupt(); return; }\n            task.run();\n        });\n        t.start();\n        threads.add(t);\n    }\n    ready.await();      // all threads wait at the start line\n    go.countDown();     // release them\n    for (Thread t : threads) t.join();\n}",
   "alt": {"lang": "kotlin", "src": "fun collide(n: Int, task: () -> Unit) {\n    val ready = CountDownLatch(n)\n    val go = CountDownLatch(1)\n    val threads = List(n) {\n        thread {\n            ready.countDown()\n            try { go.await() } catch (e: InterruptedException) { Thread.currentThread().interrupt(); return@thread }\n            task()\n        }\n    }\n    ready.await()      // all threads wait at the start line\n    go.countDown()     // release them\n    threads.forEach { it.join() }\n}"}}
 },
 "recap": [
  "A race condition gives a wrong result with no error, and a small test hides it.",
  "`count++` is a read, an add and a write, and a second thread can run between them.",
  "A thread-safe map makes each call atomic. Use `merge` to do a read-modify-write in one call.",
  "Check-then-act leaves a gap. Use `putIfAbsent` to check and act in one call.",
  "Fix a race with no sharing, with one atomic call, or with a lock that also covers the reads.",
  "Make the code correct first. Then measure its speed more than one time."
 ],
 "quiz": [
  {"q": "Two cash machines run `account.balance = account.balance - amount;` on one account at the same time. Each machine takes 10 from a balance of 100. What can the balance be at the end?",
   "options": ["Only 80, because one Java statement is one atomic step", "80 or 90: the two threads can read the same 100", "Only 90, because the second write always wins", "A number below 80, because the two writes add up"],
   "answer": 1,
   "why": "The statement is a read, a subtraction and a write. If the two threads read 100, each thread writes 90, and one withdrawal is lost."},
  {"q": "`counts` is a `ConcurrentHashMap<String, Integer>`. Many threads run `counts.put(k, counts.getOrDefault(k, 0) + 1)`, and the totals are too low. What is the smallest correct fix?",
   "options": ["Make the field of the map `volatile`", "Put the map in `Collections.synchronizedMap`", "Use `counts.merge(k, 1, Integer::sum)`", "Change the map to a plain `HashMap` with a larger size"],
   "answer": 2,
   "why": "`merge` does the read, the add and the write as one atomic step on that key. `volatile` changes only how threads see the field that holds the map. A synchronized map also makes each call atomic by itself, so the gap between the two calls stays."},
  {"q": "A test runs 2 threads that each call `hit()` 1,000 times, and it checks for a total of 2,000. The test passed 100 times. What does that show?",
   "options": ["The counter is thread-safe for two threads", "The JIT compiler removed the race", "The counter is safe for 1,000 calls or fewer", "Almost nothing about thread safety"],
   "answer": 3,
   "why": "On the test Mac, the broken counter printed the correct total in five runs of five with 1,000 increments for each thread. The threads did not collide. Use more threads, more calls and a start latch."},
  {"q": "A cache runs `if (cache.get(id) == null) cache.put(id, loadFromDb(id));` on a `ConcurrentHashMap`. Two threads ask for the same absent `id` at the same time. What can occur?",
   "options": ["Each of the two threads calls `loadFromDb`", "The second thread waits until the first thread ends", "The map throws `ConcurrentModificationException`", "Only one thread at a time can call `get`, so the code is safe"],
   "answer": 0,
   "why": "This is check-then-act. Each thread sees `null`, loads the value and puts it. `computeIfAbsent(id, this::loadFromDb)` does the check and the load as one step on that key."},
  {"q": "`main` starts thread `t`, and `t` sets `result = 42`. When is it safe for `main` to read `result`?",
   "options": ["Directly after `t.start()` returns", "After `t.join()` returns", "After `Thread.sleep(100)` returns", "At any time, because a write of an `int` is atomic"],
   "answer": 1,
   "why": "`join()` waits for `t` to end, and then `main` sees each value that `t` wrote. `sleep` only makes that probable.",
   "from": "conc-02"}
 ],
 "terms": [
  {"term": "Race condition", "plain": "A bug where the result depends on the order in which threads take their turns."},
  {"term": "Lost update", "plain": "Two threads read the same old value and each thread writes, so one change is gone."},
  {"term": "Read-modify-write", "plain": "Read a value, calculate a new value from it, and write the new value."},
  {"term": "Check-then-act", "plain": "Test a condition and then act, with the assumption that the condition is still true."},
  {"term": "Atomic", "plain": "One step that no thread can divide. A second thread sees it before it starts or after it ends."},
  {"term": "Thread-safe", "plain": "Correct when many threads use it at the same time."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our map of recorded payments is a ConcurrentHashMap, so the program cannot record a payment two times.\" Explain why that is wrong, and what you change.",
  "answer": "ConcurrentHashMap makes each call atomic, so `containsKey` is safe and `put` is safe. The program runs them as two steps, and a second thread can run the same check between them. Then each thread sees a new payment and records it. The fix is one call that checks and acts: `putIfAbsent(paymentId, me) == null`."
 },
 "deeper": {
  "minutes": 10,
  "body": "A data race and a race condition are two different things.\n\nA data race is a term of the [Java Language Specification, chapter 17](https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html). Two threads access one variable, one access or more is a write, and no happens-before order is between the accesses. A happens-before order is a guarantee such as the one that `join()` gives.\n\nA race condition is a logic bug: the program is wrong for some orders of the steps of its threads. The payment desk of the worked example has no data race after the fix, because each access goes through the thread-safe set. It still has a race condition. Between the claim and the release after a failure, other threads see a payment that is recorded and then not recorded.\n\n`long` and `double` have one more rule. Section 17.7 of the specification lets a JVM write a `long` or a `double` that is not `volatile` as two writes of 32 bits. A second thread can then read half of the old value and half of the new value. The specification gives the guarantee of one write only for a `volatile` field."
 },
 "sources": [
  {"title": "Java Language Specification, chapter 17: Threads and Locks", "url": "https://docs.oracle.com/javase/specs/jls/se25/html/jls-17.html"},
  {"title": "Thread interference (The Java Tutorials)", "url": "https://docs.oracle.com/javase/tutorial/essential/concurrency/interfere.html"},
  {"title": "ConcurrentHashMap (Java SE 25 API)", "url": "https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/concurrent/ConcurrentHashMap.html"},
  {"title": "Java Concurrency in Practice, Goetz et al., chapter 2", "url": "https://jcip.net/"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/conc03_stage.py)
from conc03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/conc-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
