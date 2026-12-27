WITH spending AS (
  SELECT customer_id, sum(total) AS spent
  FROM orders
  WHERE status = 'paid' AND customer_id IS NOT NULL
  GROUP BY customer_id
)
SELECT c.id, c.name, s.spent
FROM spending s
JOIN customers c ON c.id = s.customer_id
WHERE s.spent > (SELECT avg(spent) FROM spending)
ORDER BY s.spent DESC, c.id;
