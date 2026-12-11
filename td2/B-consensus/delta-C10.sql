-- Delta diagnostic for the wrong consensus on C10 (age at the time of the order).
-- Run on td1/data/boutique.sqlite, read-only:
--   python3 td2/B-consensus/delta_c10.py   (no sqlite3 CLI needed)
--
-- ref    : the reference condition of reference-td1.csv (completed age = 25 on the order day)
-- faulty : the condition shared in effect by qwen3.8-27b and dots-3-note
--          (year difference = 25 AND birthday already passed in the order year;
--           qwen's second branch, year difference = 24, matches no line)


WITH lines AS (
    SELECT o.order_id, o.date, o.customer_id, c.birth_date,
           o.quantity_product * p.price AS revenue_cents,
           CAST(strftime('%Y', substr(o.date, 1, 10)) AS INTEGER)
             - CAST(strftime('%Y', c.birth_date) AS INTEGER) AS year_diff,
           strftime('%m-%d', substr(o.date, 1, 10)) < strftime('%m-%d', c.birth_date) AS birthday_ahead
    FROM orders o
    JOIN product p   ON p.product_id = o.product_id
    JOIN customers c ON c.customer_id = o.customer_id
),
flagged AS (
    SELECT *,
           (year_diff - birthday_ahead) = 25           AS in_ref,
           (year_diff = 25 AND birthday_ahead = 0)     AS in_faulty
    FROM lines
)
-- 1. The exact customers and lines behind the gap
SELECT customer_id, birth_date,
       COUNT(*)                         AS order_lines,
       MIN(substr(date, 1, 10))         AS first_order_day,
       MAX(substr(date, 1, 10))         AS last_order_day,
       SUM(revenue_cents)               AS revenue_cents,
       CASE WHEN in_ref THEN 'missed by faulty' ELSE 'wrongly added by faulty' END AS side
FROM flagged
WHERE in_ref <> in_faulty
GROUP BY customer_id, birth_date, side
ORDER BY customer_id;

-- 2. Reconciliation: reference - faulty must equal the sum of the delta rows
WITH lines AS (
    SELECT o.quantity_product * p.price AS revenue_cents,
           CAST(strftime('%Y', substr(o.date, 1, 10)) AS INTEGER)
             - CAST(strftime('%Y', c.birth_date) AS INTEGER) AS year_diff,
           strftime('%m-%d', substr(o.date, 1, 10)) < strftime('%m-%d', c.birth_date) AS birthday_ahead
    FROM orders o
    JOIN product p   ON p.product_id = o.product_id
    JOIN customers c ON c.customer_id = o.customer_id
)
SELECT SUM(CASE WHEN (year_diff - birthday_ahead) = 25 THEN revenue_cents ELSE 0 END)             AS reference_cents,
       SUM(CASE WHEN year_diff = 25 AND birthday_ahead = 0 THEN revenue_cents ELSE 0 END)          AS faulty_cents,
       SUM(CASE WHEN (year_diff - birthday_ahead) = 25 AND NOT (year_diff = 25 AND birthday_ahead = 0)
                THEN revenue_cents ELSE 0 END)                                                      AS missed_cents,
       SUM(CASE WHEN NOT ((year_diff - birthday_ahead) = 25) AND (year_diff = 25 AND birthday_ahead = 0)
                THEN revenue_cents ELSE 0 END)                                                      AS wrongly_added_cents
FROM lines;
