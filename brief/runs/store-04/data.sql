-- The table of the film and of the page: 10,000,000 payments of one year. About 1.4 GB and one minute.
-- g is the order in which the payments came, one day after the other. payment_no is the number on the paper of the customer.
-- Each shop gets its numbers in blocks of 100, in advance. So the numbers do not come in order. The 83 only gives the block of our example to shop 7.
CREATE TABLE payments AS
SELECT no AS payment_no,
       (no / 100 + 83) % 2500 AS shop,
       date '2025-12-01' + g / 27400 AS day,
       100 + no % 9900 AS amount,
       rpad('paper ' || no, 100, '.') AS receipt
FROM (SELECT g, (g * 6180339::bigint % 10000000)::int + 1 AS no FROM generate_series(1, 10000000) g) s;
VACUUM ANALYZE payments;
