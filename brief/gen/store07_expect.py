"""What a reader sees in the seven boxes of the page store-07. All lines are from brief/runs/store-07/boxes.log; a part that is left out is shown as "..."."""
EXPECT = {
 "make": """```text
       indexname       |   ...
-----------------------+-----------------------------------------------
 payments_pkey         | ... btree (payment_no)
 payments_customer_idx | ... btree (customer_id, shop_id, paid_at)

 payments | customers
----------+-----------
      400 |       400
```

The important part. The shop is in the second index, but the customer stands before it. The 400 payments have 400 different customers.

`setseed` makes the random numbers of each run equal, so you get the same rows. `VACUUM` cleans the tables. `ANALYZE` counts values, so that PostgreSQL can choose a good plan.""",
 "plan": """```text
 Sort (actual time=0.338..0.338 rows=14.00 loops=1)
   Sort Key: paid_at DESC
   Buffers: shared hit=4 read=14
   ->  Index Scan using payments_customer_idx ... (... rows=14.00 ...)
         Index Cond: (customer_id = 4242)
         Buffers: shared hit=4 read=14

 Sort (actual time=0.155..0.156 rows=9.00 loops=1)
   Buffers: shared hit=39 read=4 written=2
   ->  Nested Loop (... rows=9.00 ...)
         Buffers: shared hit=39 read=4 written=2
         ->  Index Scan using payments_customer_idx ... (... rows=9.00 ...)
               Buffers: shared hit=16
         ->  Index Scan using shops_pkey on shops s (... rows=1.00 loops=9)
               Buffers: shared hit=23 read=4 written=2
```

The important lines. The first plan uses 18 pages. The second plan has 43 in its first run, because PostgreSQL also looks into its own lists: 16 and 27. Run it again, and you see 40: 13 and 27.

`written` counts pages that the database had to write to the disk, to get room in its memory.

The step for the shops ran nine times, one time for each payment. `rows=1.00` is the average for one loop.""",
 "slow": """```text
 Gather Merge (actual time=528.953..532.674 rows=400.00 loops=1)
   Workers Launched: 2
   ->  Sort (... rows=133.33 loops=3)
         ->  Parallel Seq Scan on payments (... rows=133.33 loops=3)
               Filter: ((paid_at >= ...) AND ... AND (shop_id = 1000))
               Rows Removed by Filter: 3333200
               Buffers: shared hit=9583 read=212689 written=44

 Sort (actual time=330.011..330.026 rows=400.00 loops=1)
   ->  Index Scan using payments_customer_idx ... (... rows=400.00 ...)
         Index Cond: ((shop_id = 1000) AND (paid_at >= ...) AND ...)
         Buffers: shared hit=56 read=49609 written=14357
```

The important lines. 9,583 and 212,689 are 222,272 pages, the whole table. The second plan uses 49,665 pages, the whole index and the 400 rows.

The times are for a disk with no limit. In the film, the disk gives 500 MB in a second, and the scan takes 2.6 s.""",
 "order": """```text
 Index Scan Backward using payments_day_shop ... (... rows=400.00 ...)
   Index Cond: ((paid_at >= ...) AND ... AND (shop_id = 1000))
   Buffers: shared hit=143 read=3518
 Execution Time: 30.894 ms

 Sort (actual time=0.479..0.491 rows=400.00 loops=1)
   Buffers: shared hit=395 read=5
   ->  Bitmap Heap Scan on payments (... rows=400.00 ...)
         Heap Blocks: exact=395
         ->  Bitmap Index Scan on payments_shop_idx (... rows=400.00 ...)
               Index Cond: ((shop_id = 1000) AND (paid_at >= ...) AND ...)
               Buffers: shared read=5
 Execution Time: 0.513 ms
```

The important lines: 3,661 pages and 400 pages. In the next run of the first query, it is 3,652, as in the film. `Backward` means that PostgreSQL reads the index from the end, because you want the newest payment first.""",
 "rich": """```text
 Index Only Scan Backward using payments_shop_idx ... (... rows=400.00 ...)
   Heap Fetches: 0
   Buffers: shared hit=1 read=6

       relname       |  size
---------------------+---------
 payments_open_idx   | 2208 kB
 payments_shop_idx   | 387 MB
 payments_status_idx | 301 MB

 Limit (actual time=0.052..0.472 rows=20.00 loops=1)
   Buffers: shared read=17
   ->  Index Scan using payments_open_idx ... (... rows=20.00 ...)
```

The important lines. The statement uses 7 pages now. The index for the open payments is more than 100 times smaller than the one with all rows. Its plan has no `Index Cond`, because all its entries are open, and it reads the first 20.""",
 "ignored": """```text
   ->  Parallel Seq Scan on customers (... rows=0.33 loops=3)
         Filter: (lower(email) = 'person4242@example.com'::text)
         Buffers: shared read=5696

 Bitmap Heap Scan on customers (... rows=1.00 ...)
   Buffers: shared read=4
   ->  Bitmap Index Scan on customers_lower_idx (... rows=1.00 ...)
         Index Cond: (lower(email) = 'person4242@example.com'::text)

   ->  Parallel Seq Scan on customers (... rows=16.67 loops=3)
         Filter: (phone ~~ '%4242'::text)

   ->  Parallel Seq Scan on payments (... rows=0.33 loops=3)
         Filter: ((payment_no)::numeric = '4242424'::numeric)

 Seq Scan on payments (... rows=5052316.00 ...)
   Filter: (amount >= 5000)
   Rows Removed by Filter: 4947684
```

The important lines of the five plans. Only the second one has an `Index Cond`. The sign `~~` is the word `LIKE` in a plan. `rows=0.33 loops=3` is one row: 0.33 is its share for each of the three processes.""",
 "price": """```text
INSERT 0 1000000
Time: 1362.234 ms (00:01.362)
INSERT 0 1000000
Time: 20537.998 ms (00:20.538)

     indexrelname      | idx_scan
-----------------------+----------
 payments_pkey         |        0
 payments_amount_idx   |        0
 payments_shop_idx     |        1
 payments_open_idx     |        1
 payments_customer_idx |        5
```

The same rows need about 15 times as long here. In the five runs of the table above, it was about 20 times.

Here, the last plan of the second box ran two times. Two indexes have 0 uses. The index on the amount was not used, because you asked for half of the table. The primary key has 0 too, because the decimal number did not fit. But it guards a rule: no number comes two times. So you keep it.""",
}
