WITH s AS (
  SELECT c.id, c.name, COALESCE(sum(o.total), 0) AS spent
  FROM customers c LEFT JOIN orders o ON o.customer_id = c.id AND o.status = 'paid'
  GROUP BY c.id
)
SELECT id, name, spent FROM s
WHERE spent > (SELECT avg(spent) FROM s)
ORDER BY spent DESC, id;
