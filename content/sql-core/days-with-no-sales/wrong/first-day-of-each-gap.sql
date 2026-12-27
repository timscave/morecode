WITH sales AS (SELECT DISTINCT ordered_at::date AS day FROM orders WHERE status = 'paid')
SELECT day + 1 AS day FROM (SELECT day, lead(day) OVER (ORDER BY day) AS next FROM sales) s
WHERE next > day + 1
ORDER BY day;
