SELECT id, customer_id, amount,
  sum(amount) OVER (PARTITION BY customer_id ORDER BY moved_at) AS balance
FROM card_movements
ORDER BY customer_id, moved_at, id;
