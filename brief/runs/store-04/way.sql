-- The way of number 4,242,424 through the real tree: three pages of the index, then one page of the table.
-- bt_page_items shows a key as bytes, the lowest byte first. The function key() makes a number of them.
CREATE FUNCTION pg_temp.key(d text) RETURNS int LANGUAGE sql AS $$ SELECT ('x' || substr(d, 10, 2) || substr(d, 7, 2) || substr(d, 4, 2) || substr(d, 1, 2))::bit(32)::int $$;
CREATE FUNCTION pg_temp.signs(p int) RETURNS TABLE (place int, from_number int, to_page text) LANGUAGE sql AS
$$ SELECT itemoffset, CASE WHEN data = '' THEN NULL ELSE pg_temp.key(data) END, ctid::text FROM bt_page_items('payments_no_idx', p) $$;
\set want 4242424
SELECT root, level FROM bt_metap('payments_no_idx') \gset
\echo == top page :root
SELECT count(*) AS signs FROM pg_temp.signs(:root);
SELECT * FROM pg_temp.signs(:root) LIMIT 4;
SELECT * FROM pg_temp.signs(:root) WHERE from_number <= :want ORDER BY place DESC LIMIT 1;
SELECT * FROM pg_temp.signs(:root) WHERE from_number > :want ORDER BY place LIMIT 1;
SELECT split_part(trim(to_page, '()'), ',', 1) AS mid FROM pg_temp.signs(:root) WHERE from_number <= :want ORDER BY place DESC LIMIT 1 \gset
\echo == page :mid, place 1 is the limit at the right end
SELECT count(*) AS entries FROM pg_temp.signs(:mid);
SELECT * FROM pg_temp.signs(:mid) WHERE place > 1 AND from_number <= :want ORDER BY place DESC LIMIT 1;
SELECT * FROM pg_temp.signs(:mid) WHERE place > 1 AND from_number > :want ORDER BY place LIMIT 1;
SELECT split_part(trim(to_page, '()'), ',', 1) AS leaf FROM pg_temp.signs(:mid) WHERE place > 1 AND from_number <= :want ORDER BY place DESC LIMIT 1 \gset
\echo == bottom page :leaf, place 1 is the limit at the right end
SELECT count(*) AS entries, min(from_number), max(from_number) FROM pg_temp.signs(:leaf) WHERE place > 1;
SELECT * FROM pg_temp.signs(:leaf) WHERE from_number BETWEEN :want - 1 AND :want + 1;
SELECT btpo_prev, btpo_next FROM bt_page_stats('payments_no_idx', :leaf);
\echo == the row in the table
SELECT ctid, payment_no, shop, day, amount FROM payments WHERE payment_no = :want;
