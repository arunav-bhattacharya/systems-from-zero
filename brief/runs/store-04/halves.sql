-- Search by halves in a sorted list of whole numbers from 1 to n: look in the middle, throw one half away, and do it again.
CREATE FUNCTION pg_temp.halves(n int, want int) RETURNS TABLE (look int, first int, last int, middle int, answer text) LANGUAGE plpgsql AS $$
BEGIN
  look := 0; first := 1; last := n;
  LOOP
    look := look + 1; middle := (first + last) / 2;
    answer := CASE WHEN middle = want THEN 'found' WHEN middle > want THEN 'too high' ELSE 'too low' END;
    RETURN NEXT;
    EXIT WHEN middle = want;
    IF middle > want THEN last := middle - 1; ELSE first := middle + 1; END IF;
  END LOOP;
END $$;
SELECT * FROM pg_temp.halves(100, 42);
SELECT * FROM pg_temp.halves(10000000, 4242424);
-- the most looks that a list of n numbers can need: the number of times that you can double 1 until it is larger than n
SELECT n, ceil(log(2, n + 1)) AS most_looks FROM (VALUES (100), (200), (1000), (1000000), (10000000), (27323)) AS v(n);
