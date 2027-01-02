"""The seven parts of lesson found-04: one part for each chapter of the film (videos/films/found-04), with David, Emma, Postly and the same numbers.
The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """When small jobs are late and no server is broken, look at the queue first: what stands in front of them?

Emma is a developer at Postly, an app to share photos. These are the numbers that we use in all parts:

| Thing | Number |
|---|---|
| people | 20,000,000 |
| new posts | 20 in a second |
| reads (somebody opens the app) | 2,000 in a second |
| followers of a person, on average | 200 |
| four servers together can copy | 10,000 in a second |
| followers of David | 5 |
| followers of the singer | 3,000,000 |

For each new post, Postly makes one copy for each follower. All copies wait in one queue, and the oldest one goes first. So David pays for the work of the singer:

- His own work: 5 copies, less than a thousandth of a second.
- His wait: 3,000,000 / 10,000 = 300 seconds.

An alarm that asks "does the server work?" stays green here. Ask also: how old is the oldest job in the queue?

Next action: play this noon, and compare the two lines at the end."""

P1 = """Write the load down as numbers, with one line for each question. "A lot of traffic" is not a number.

| Question | Postly |
|---|---|
| How many in a second, on average and at the peak? | 20 and 60 posts, 2,000 reads |
| How large is each one? | a photo: 2,000,000 bytes |
| How many reads for each write? | 2,000 / 20 = 100 |
| How many for each person: middle, p99, largest? | the last line needs a real count |

Each such number is a load parameter. The same rate can be two different systems:

- 2,000 payments of 2,000 bytes: 4 million bytes in a second.
- 2,000 downloads of 50 million bytes: 100 billion bytes in a second.

The last line is the one that people forget. An average hides the largest account. Three million new followers, for 20 million people, change the average from 200 to 200.15.

So sort the accounts by size, and take three places: the middle (p50), p99, and the last one. In the small network of the box, they are 21, 457 and 67,725. Twice the average is 102, and it tells you nothing about 67,725.

Such a row, with many small values and a few very large ones, is normal: followers of people, orders of shops, files of customers.

Next action: run the box, and read only the first lines. Guess the largest number first."""

P2 = """Keep each post one time, and make the list at each read. This is the simplest design, and it is the one to begin with.

The list with the newest posts of all people that you follow is the home timeline. We say home list. The posts are the record, and a home list comes out of them.

One read costs one lookup for each person that you follow:

| | One | In one second |
|---|---|---|
| a new post | 1 write | 20 writes |
| a read | 200 lookups | 2,000 x 200 = 400,000 lookups |

This is called fan-out on read: one read opens into many lookups.

The cost is also time. A read is ready when its slowest lookup is ready. Say one lookup in a hundred is slow. Then a read with 200 lookups is quick only if all 200 are quick. This is so for 13 of 100 reads (0.99 x 0.99 x ..., 200 times), if the lookups are slow at different moments. The other 87 wait.

Each follow has two sides. So the average person has 200 followers, and also follows 200 people.

For some thousand people, this design is enough. Search works in this way too: nobody can prepare the answer to a question that nobody knows yet.

Next action: read the program in the box, and find the line that counts."""

P3 = """Make the list one time, when somebody writes, if people read more often than they write.

Each person gets a home list that is ready. A new post goes into the record, and then its number goes into the home list of each follower. This is fan-out on write. Only the number is copied, and the photo stays in the record.

| In one second | Collect at each read | Copy at each post |
|---|---|---|
| copies | 0 | 20 x 200 = 4,000 |
| lookups | 2,000 x 200 = 400,000 | 2,000 x 1 = 2,000 |
| together | 400,000 | 6,000 |

400,000 / 6,000 is about 67. The reason is in one single post, with its hundred reads:

- collect: 100 x 200 = 20,000 lookups
- copy: 200 copies + 100 lookups = 300 jobs

The app must still get each post by its number. With 20 posts on the first page, this can be 2,000 x 20 = 40,000 more lookups. Then it is 46,000 against 400,000, about 9 times less. An app that writes each second and reads one time in a day has the opposite reason, so there you collect.

A home list is a copy. If it is lost, build it again from the record. If somebody deletes a post, the app can delete it in the record only, and leave it out when it shows the list.

Now choose the servers for the peak. If a peak is higher than you planned, the queue helps: the copies come late, and no copy is lost. But it must get empty again:

| | Posts in a second | Copies in a second | The queue |
|---|---|---|---|
| average | 20 | 4,000 | empty |
| evening | 40 | 8,000 | empty |
| New Year, midnight | 60 | 12,000 | 2,000 more in each second |

At midnight, five servers make 12,500 copies, and this leaves no free time. Six make 15,000, so they are busy for 80%.

In 2012, Twitter told such numbers: 5,000 posts in a second on average, 7,000 in the busy hours, and over 12,000 in large events.

Next action: run the box, and look at the last column."""

P4 = """Count the copies of your largest account before you build. One post of the singer makes 3,000,000 copies, and everybody who writes after that waits.

| After the post of the singer | One queue | Ten times the servers | Small posts first |
|---|---|---|---|
| David waits | 299 s | 29 s | less than 1 s |
| the last fan waits | 300 s | 30 s | 500 s |
| other posts that need more than 5 s | 9,835 | 521 | 0 |
| copies for the singer | 3,000,000 | 3,000,000 | 3,000,000 |

This is called the celebrity problem. One account is so large that it holds up all others.

Why 500 seconds in the last column? The servers make 10,000 copies in a second, and 4,000 of them are for new small posts. So 6,000 are left for the singer: 3,000,000 / 6,000 = 500.

A second queue for small posts is a good help. But look at the last line of the table: the work is the same in all three columns.

Next action: run both tries, and compare the lines of David and the singer."""

P5 = """Copy the posts of small accounts, and collect those of the few large ones. This mix is called a hybrid.

A read then has three steps:

1. Take the home list: one lookup.
2. Look into the row of each large account that this person follows: one lookup for each.
3. Put all together, the newest first.

Find the line between the two ways from a promise:

```text
copies in a second x seconds
10,000 x 5 = 50,000 followers
```

An account with more followers than this threshold is not copied. Take a smaller number if other copies also wait, or if two accounts just under the line can write in the same second.

The box shows both sides of the price, in the small network. There, the servers make only 5,000 copies in a second, so the threshold is 25,000:

| Small network, 100 reads for each post | Work for each post | Slowest post |
|---|---|---|
| collect at each read | 5,080 | at once |
| copy at each post | 151 | 13.5 s |
| hybrid, 25,000 | 359 | 4.7 s |

Only 5 of 100,000 accounts are over the line. The hybrid does 2.4 times the work of the copies alone. You pay this, so that no post holds up the others. The hybrid of this demo also leaves out some copies for people who follow more than 2,000 accounts: see the small text above.

Next action: run the box. First the noon of Postly with the hybrid, and then the small network."""

P6 = """Use the sheet of the load to choose, and not the name of a famous design.

| Your numbers | Design |
|---|---|
| some thousand people | collect at each read |
| a question that nobody knows before, such as a search | collect |
| many reads for each write, no large accounts | copy |
| many reads for each write, and a few large accounts | hybrid |

The hybrid has three costs that the sums do not show:

- Two ways in the code. Say an account grows over the line. Its old posts are in the home lists, and its new ones are not. But the record has all of them. So a read finds the old ones two times, and must show each one time.
- A hot row. All fans read the row of the singer. Keep copies of this one row on several computers. The lesson "Partitioning: consistent hashing and hot keys" builds this.
- A line that you must watch. A new account can become large in a few days, as the singer did.

The same question comes back in each system with customers: how large is the largest one? One shop with half of all orders does to your job in the night what the singer did to David.

Next action: run the box. It counts a small list, and you can use the same line for your own file."""

ASIDE = {"title": "An account that follows very many people",
 "body": "The other end of the same problem is a person who follows 8,000 accounts. Each post of 8,000 people goes into one home list. At Postly, 8,000 people write about 700 posts in a day, and nobody reads so many. Most of these copies are made for nothing. If many people follow so many accounts, their lists also keep the servers busy.\n\nBluesky, a real app, leaves some of these copies out on purpose. Its rule: 2,000 divided by the number of accounts that you follow. With 8,000, this is 2,000 / 8,000 = one of four copies. With 2,000 or fewer, all copies come.\n\nThis is a choice that you must say openly: the list is not complete. The lab builds this rule."}

ANALOGY = ("A newspaper can come to each door, or it can hang on one board on the square. At the door, the newspaper pays for each reader. At the board, the newspaper walks one time, and each reader walks each time. For a letter to five neighbours, you go to five doors. For a paper with three million readers, one person never can.\n\n"
           "So a copy in each home list is a paper at each door, and one post in the record is the board.\n\n"
           "The picture stops here. A paper comes one time in a day. In an app, people read very often and write only sometimes, and this decides which way is cheaper.")


def sections(figs, tries, refs):
    return [
        {"h": "One queue for all copies", "q": "Why does a photo for five friends need five minutes?", "next": "How do you describe the load?",
         "steps": [1, 4], "body": P0, "no_figure": "Seven numbers and one division are a table. The film shows the queue.", "try": tries["noon"], "box": "analogy"},
        {"h": "Describe the load", "q": "Which numbers decide what you need?", "next": "How do you make the list of a person?",
         "steps": [5, 8], "still": "7.96", "body": P1, "figure": figs["spread"], "refs": refs["load"], "try": tries["spread"]},
        {"h": "Collect when somebody reads", "q": "What does the simplest design cost?", "next": "Can you make the list one time?",
         "steps": [9, 11], "still": "9.96", "body": P2, "figure": figs["read"], "try": tries["read"]},
        {"h": "Copy when somebody writes", "q": "When are copies cheaper, and for how many must you plan?", "next": "And if three million people follow you?",
         "steps": [12, 14], "still": "12.96", "body": P3, "figure": figs["write"], "refs": refs["load"], "try": tries["peak"]},
        {"h": "The largest account", "q": "What does one large account do to all others?", "next": "How do the two designs work together?",
         "steps": [15, 17], "still": "15.96", "body": P4, "figure": figs["wait"], "try": tries["tries"], "box": "mistake"},
        {"h": "Two designs together", "q": "Who is copied, and who is collected?", "next": "What does this cost?",
         "steps": [18, 20], "still": "18.96", "body": P5, "figure": figs["hybrid"], "aside": ASIDE, "refs": refs["lossy"], "try": tries["hybrid"]},
        {"h": "The price, and the choice", "q": "Which design fits your numbers?", "next": "Build both designs in the lab",
         "steps": [21, 25], "still": "21.96", "body": P6, "no_figure": "Four cases with their design are a table, and the map is in the film.", "try": tries["own"], "box": "world"},
    ]
