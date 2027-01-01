"""The eight parts of lesson dist-01: one part for each chapter of the film (videos/films/dist-01), with Frank, taxi 88, the key 7f3a and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """When a request gets no answer, do not say that it failed. The other side can have done the work.

These are the parts of a payment at Fernpay:

| Part | What it does |
|---|---|
| phone | sends a request: 40 dollars from Frank to taxi 88 |
| network | carries the request and the answer |
| server | a computer that does the work for many phones |
| table `payments` | one row for each payment, in PostgreSQL |
| log | a file in which the server writes what it does |

And this is what happened at the airport:

| Time | Phone | Server |
|---|---|---|
| 14:02:11 | sends the first request | takes 40, balance 160 |
| in the same moment | changes from the mobile network to the wifi | its answer goes to the old address |
| 14:02:21 | gives up: "No network" | |
| 14:02:31 | the new tap, a new request | takes 40, balance 120 |

Each tap made a new request, and nothing in it said "this is the same payment". So each check said yes. The balance was high enough, and two taxis for 40 dollars on one day are possible.

Some libraries for payments make a key for each call, and use it again when the library itself tries again. That does not help here. A new tap is a new call, and it gets a new key.

In the boxes, `docker compose -f env/pay.yml` starts a small copy of all parts on your computer. `dc` is a short name for this. `curl` plays the phone. `-d` is the text of the request, and `-m 2` is the limit of two seconds. `-sS` shows only errors and the answer.

Next action: start the parts, and pay two times."""

P1 = """A request can be in three places, and in each one it can be lost or late. The phone cannot see which of these six cases it has.

This is the result of the six runs. The last column is the same request again, with no key:

| Case | Phone | Paid after 2 s | Paid 6 s later | After a new try |
|---|---|---|---|---|
| 1 on the way there, lost | timed out | no | no | 1 payment |
| 2 on the way there, late | timed out | no | yes | 2 payments |
| 3 in the server, it loses power | timed out | no | no | 1 payment |
| 4 in the server, it stops for a time | timed out | no | yes | 2 payments |
| 5 on the way back, lost | timed out | yes | yes | 2 payments |
| 6 on the way back, late | timed out | yes | yes | 2 payments |

The phone printed the same line each time. Only the milliseconds were a little different:

```text
curl: (28) Operation timed out
  after MS0 milliseconds
  with 0 bytes received
```

Three things follow from the table:

- "No answer" was a yes in four of six cases. This does not say how often each case happens in real life. It says only that each one is possible.
- A look into the table after two seconds finds two payments. Six seconds later, it finds four. So a "not there" can become a "paid" later.
- In the cases 2 and 4, the server works for a phone that gave up. Nobody tells it.

What is behind the cases in real life?

| Case | For example |
|---|---|
| lost | the phone changes its network, a cable or a switch breaks |
| late | a full line: each packet waits in a queue behind others |
| loses power | a broken power supply, or somebody pulls the plug |
| stops for a time | too much work, or a program that cleans its memory |

Next action: run the box. Before each case, say if you expect a payment."""

P2 = """A call over a network has three ends: yes, no, and unknown. Give the third one its own place in your program.

Inside one program, a call gives a result or an error, or the full program ends. Two computers can break one at a time. When one part breaks and the others go on and do not know it, this is a partial failure.

This was the old code of the app. The fault is in the line with "No network":

```java
try {
  show(send(request));   // Paid
} catch (HttpTimeoutException e) {
  // wrong: it is unknown
  show("No network");
}
```

Not each error is unknown. Ask one question: can the request have left the phone?

| Error | Did the server get it? | Result |
|---|---|---|
| connection refused | no, no program listens there | sure: not paid |
| connection not open before the limit | no, this try did not go out | sure: not paid |
| timeout after the request | maybe | unknown |
| connection reset, after the request | maybe, it can die after the payment | unknown |
| answer with the code 500, 502 or 504 | maybe, something behind it broke | unknown |
| "refused: balance too small" | yes, and this is a real answer | sure: not paid |

"Sure" is true only for this one try. If an earlier try is still on its way, the payment stays unknown.

Be careful with `curl`: both timeouts have the number 28, and only the text is different. "Connection timed out" means that the connection did not open. "Operation timed out ... with 0 bytes received" means that the request went out.

The demo `SilenceDemo` is from the lab of this lesson. It plays the six cases in calculated time, so each run prints the same lines. In the lab, the phone is a shop, and the server is the `issuer`, the bank of the card. "Charged" means paid.

Next action: run the box, and compare the two errors of `curl`."""

P3 = """A receipt of TCP says that the bytes are in the other computer. It does not say that a program read them. And no limit for the wait tells you if a server is late or dead.

TCP is the set of rules for a connection. It brings the bytes in order, and sends them again until a receipt comes. The receipt comes from the kernel, the core of the operating system. Two tests show what it means:

| Test | Receipt | Paid |
|---|---|---|
| The program of the server is stopped, then it dies | for all 93 bytes | no |
| The way back is cut, the connection was open | for 0 of 93 bytes | yes |

So the receipt does not help in either direction. In the second test, the kernel of the server threw away each packet to the phone. The server saw a normal request and wrote `paid 40`. The phone saw a dead server. A new connection did not open, because TCP needs both directions for this.

Linux sends bytes with no receipt again and again. By default, it gives up after 15 tries, and by its documentation this is after 924.6 seconds at least. Frank does not wait for 15 minutes.

Now the limit. In each second, 50 payments came in, and the server stopped for four seconds. No answer got lost:

| Limit | Good answers after the limit, of 1,000 |
|---|---|
| 0.5 s | LA |
| 1 s | LB |
| 2 s | LC |
| 3 s | LD |
| 5 s | 0 |

In four seconds, 4 x 50 = 200 payments came in and waited. The ones at the start of the stop waited longest. Five seconds were enough in this test, because the stop was four seconds long. The next one can be longer.

How do you choose a limit, then?

1. Measure your answers. Take a limit that is longer than 99 of 100 of them.
2. Ask how long a person waits. For a payment, this is some seconds.
3. Treat each payment behind the limit as unknown.

The lesson "Load balancers and time limits" shows the different limits of one call. How servers find out that another one is dead is in the lesson "Detecting failure".

Next action: run the box. The helper `look` looks into the kernel of the server while its program is stopped."""

P4 = """A new try with no key helps the people with no answer, and some of them pay two times.

Calculate it with 1,000 payments, when 10 of 100 requests and 10 of 100 answers get lost:

| Step | Calculation | Payments |
|---|---|---|
| requests lost | 1,000 : 10 | 100 |
| arrive, and are paid | 1,000 - 100 | 900 |
| answers lost | 900 : 10 | 90 |
| no answer | 100 + 90 | 190, and 90 are paid |
| a new try for these 90 arrives | 90 - 9 | about 81 pay two times |

The test gave 177 with no answer, and 82 of them were paid. After one new try, C2 people had paid two times. With a loss of 20 of 100, it was DARK with no answer and DPAID of them paid.

These losses are much higher than in real life. They are high so that one test shows enough cases. With a loss of 1 of 100, about 20 of 1,000 payments have no answer, and still about half of them are paid.

Nobody must tap for a copy. A request can arrive two times for other reasons:

| Who sends it again | When |
|---|---|
| a proxy, a program between phone and server | no answer from one server, so it asks the next one |
| a library in the app | it tries again by itself after an error |
| a queue, a list of work | nobody said "done", so it gives out the same work again |
| a person | the screen says "No network" |

Nginx is a known proxy. After a request went out, it sends a `POST` to the next server only if you allow it with `non_idempotent`. The reason: a `POST` often changes something.

TCP removes copies, but only inside one connection. A new try opens a new connection, so for TCP it is a new request.

Next action: run the box, and look at the last number of each line."""

P5 = """Make one key for each payment, before the first try. Save it together with the money, in one transaction. Then a second request with the same key takes nothing.

The app:

1. The bill of the taxi comes on the screen. The app makes a long random text, for example a UUID. This is the key.
2. It saves the key with this bill in the phone.
3. It sends the key with each try for this bill, also after somebody closed the app.

The server does this for each request:

```sql
BEGIN;
INSERT INTO payments
  (key, account, paid_to,
   amount, state)
VALUES ('7f3a', 'frank',
  'taxi 88', 40, 'paid')
ON CONFLICT (key) DO NOTHING
RETURNING id;
-- a row came back: the key is new
UPDATE accounts
SET balance = balance - 40
WHERE name = 'frank'
  AND balance >= 40;
-- only after UPDATE 0: too little money
UPDATE payments SET state = 'refused'
WHERE key = '7f3a';
COMMIT;
```

`ON CONFLICT (key) DO NOTHING` means: if the key is there, insert nothing and give no error. Then no row comes back. So the server skips both `UPDATE`, reads the old row, and sends the old answer.

The program must look at the first `UPDATE`. `UPDATE 1` means that the money is taken. `UPDATE 0` means too little money, and without the next command, the row stays `paid`.

| What can happen | What the server does | Measured |
|---|---|---|
| a crash between key and money | saves none of them | 0 payments, 200 dollars. The new try pays |
| two requests at the same moment | the later one waits for the first one | 1.0 s and 0.7 s, both get payment 8001 |
| the same key, 45 and not 40 dollars | refuses, with the code 422 | "this key belongs to a payment of 40" |
| not enough money | saves `refused` with the key | the new try gets `refused` too |

After `refused` or `cancelled`, Frank can decide to pay again. This is a new decision, so the app makes a new key.

With the key, all six cases end with one payment.

A bill on two phones gets two keys. If each bill has its own number, add a rule for it:

```sql
CREATE UNIQUE INDEX ON payments (bill)
WHERE state IN ('open', 'paid');
```

A refused or cancelled payment does not block the bill. Write `ON CONFLICT DO NOTHING` with no `(key)`, because this catches both rules. Then the server answers: "this bill has a payment already: paid, payment 8001". In the test, 20 phones paid one bill at the same moment: one payment, and 19 such answers.

Here the key stays in the row for ever. Stripe deletes keys of its older interface after 24 hours or later, and then the same key counts as new. So finish each open payment before this. Stripe also saves an error 500 with the key. If you get the same one each time, a person must look at it. More is in the lesson "Rate limiting and idempotency keys".

Next action: run the box. The second half closes the app in the middle and opens it again."""

P6 = """Somebody must come back to each unknown payment. On the phone, this is the app. On the server, it is a job.

The plan of the app:

| Second | What it does | The screen |
|---|---|---|
| 0 to 2 | try 1 | the wheel |
| 2 to 3 | waits 1 s | "We check your payment" |
| 3 to 5, 7 to 9, 13 to 15 | tries 2, 3 and 4 | the same |
| 15 | stops | "We do not know it yet" |

The waits get longer, so that a server with too much work can get well. Add a random part, so that not all phones come back at the same moment.

If Frank pays cash now, the late request can still take his money. So the app first sends `cancel` with the key. Measured in both orders:

| First at the server | Answer to `cancel` | Cash? |
|---|---|---|
| `cancel` | `cancelled`, and the late request takes nothing | safe |
| the request | `paid` | not needed |

The server saves the key as cancelled, or it finds the payment. If `cancel` gets no answer, cash is not safe. Send it again.

When the money is at another bank, the server must ask it over a network. The bank has its own database, so one transaction cannot hold both. So the order is:

1. Save the payment as `open`, with the key, and `COMMIT`.
2. Send the request to the bank, with the same key.
3. Change `open` to the answer of the bank.

What if the server crashes in between?

| Crash | What is true | Who repairs it |
|---|---|---|
| before 1 | nothing happened, no answer | the app tries again |
| between 1 and 2 | open here, the bank knows nothing | the job |
| between 2 and 3 | open here, paid at the bank | the job |

The job runs each minute, and takes each payment that is open for more than a minute:

| Case | Job sends | Bank | Result |
|---|---|---|---|
| the bank knows the key | pay, key `7f3a` | the old answer | paid |
| the bank does not know it | pay, key `8c21` | pays now | paid |
| open for more than 10 minutes | cancel, key `91d0` | writes "cancelled" | not paid |
| the same, but the bank has paid | cancel, key `a4f7` | the old answer | paid |

Why does it cancel, and not only ask? "The bank does not know it" can change one second later, when a late request arrives. After `cancel`, the key is taken, and the bank refuses it. Does your bank have no `cancel`? Then keep the payment open, and let a person ask the bank.

Two jobs at the same time are harmless, because both send the same key. Set an alarm for a payment that stays open for an hour.

Next action: run the box. `net2` is the network between the server and the bank."""

P7 = """The key helps from now on. The payments of the past need a search, a question to the customer, and a way to give the money back.

This is the rule of Olivia for a pair: the same account, the same receiver, the same amount, and less than five minutes between them. In the nine payments of the test, it finds two pairs:

| Pair | Time between them | The truth |
|---|---|---|
| Frank, taxi 88, 40 | 20 s | one taxi, paid two times |
| Tom, kiosk 7, 4 | 45 s | two coffees |

Grace also paid 40 dollars two times on this day, but to taxi 12 and to taxi 30. So the rule does not take her. A tighter time finds fewer false pairs, and misses people who waited longer before they tapped again. No rule knows the truth, so ask the customer.

Giving money back is a payment too, and it can also run two times. So its key comes from the payment that it repairs: `back-8006`. The box runs it two times, and the account changes only the first time. The 40 dollars come from taxi 88, because it got 80 for one ride. The box changes only the account of Frank.

You do not need a key for each request:

| Request | A second time | Key? |
|---|---|---|
| show my balance | changes nothing | no |
| set my address to this one | gives the same address | no |
| pay, order, send a message | counts again | yes |
| pay bill 2026-118, and the server lets each bill in one time | is refused | no, the rule for the bill does it |

And this is the short list:

| Do | Because |
|---|---|
| Make the key before the first try | after a timeout, it is too late |
| Save the key and the money in one transaction | a crash can come between them |
| Say "We check your payment" | "No network" sounds like "not paid" |
| Keep the payment open until somebody knows | an unknown result does not go away by itself |

Next action: run the last box. Then look for a request in your own app that moves money, and find the line that makes its key."""

ANALOGY = ("You write to a friend: \"Tonight, eight o'clock?\" No message comes back. Maybe yours got lost. Maybe his phone is off. Maybe he said yes, and his message got lost. Your phone looks the same each time.\n\n"
           "So you do not think \"he said no\". You ask the same question again. If he said yes before, he finds the dinner in his calendar, and says yes again. It is still one dinner.\n\n"
           "The picture stops here. Your friend understands that both messages mean the same dinner. A server sees two requests. The key tells it that they are one payment.")


def sections(figs, tries, refs):
    return [
        {"h": "Two lines in the log", "q": "Why did Frank pay two times, and nobody stopped it?", "next": "Where can a request get stuck?",
         "steps": [1, 3], "body": P0, "figure": figs["frank"], "refs": refs["pay"], "try": tries["start"]},
        {"h": "Six cases, one silence", "q": "Where can a request get stuck, and what does the phone see?", "next": "What does the program say then?",
         "steps": [4, 9], "still": "9.96", "body": P1, "figure": figs["six"], "refs": refs["net"], "try": tries["six"]},
        {"h": "Yes, no, unknown", "q": "Which errors are sure, and which are not?", "next": "Does TCP not know it?",
         "steps": [10, 12], "still": "11.96", "body": P2, "figure": figs["three"], "refs": refs["book"], "try": tries["errors"], "box": "analogy"},
        {"h": "The receipt and the limit", "q": "Does TCP know it, or a longer limit?", "next": "What if the phone simply tries again?",
         "steps": [13, 15], "still": "13.96", "body": P3, "figure": figs["receipt"], "refs": refs["tcp"], "try": tries["tcp"]},
        {"h": "Try again, and pay two times", "q": "What does a new try with no key do?", "next": "How does the server see that it is the same payment?",
         "steps": [16, 17], "still": "16.96", "body": P4, "figure": figs["count"], "refs": refs["copies"], "try": tries["count"], "box": "mistake"},
        {"h": "One key for each payment", "q": "How does the server see that it is the same payment?", "next": "Who comes back to a payment that stays unknown?",
         "steps": [18, 20], "still": "19.96", "body": P5, "figure": figs["key"], "refs": refs["key"], "try": tries["key"]},
        {"h": "The open payments", "q": "Who comes back to a payment that stays unknown?", "next": "And the payments of the past?",
         "steps": [21, 24], "still": "24.96", "body": P6, "figure": figs["open"], "refs": refs["job"], "try": tries["bank"]},
        {"h": "Give the money back", "q": "How do you repair the payments of the past?", "next": "Build it in the lab",
         "steps": [25, 28], "still": "28.96", "body": P7, "figure": figs["back"], "refs": refs["pg"], "try": tries["back"], "box": "world"},
    ]
