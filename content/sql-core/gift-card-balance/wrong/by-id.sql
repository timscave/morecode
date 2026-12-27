SELECT id, customer_id, amount, sum(amount) OVER (PARTITION BY customer_id ORDER BY id) AS balance
FROM card_movements
ORDER BY customer_id, moved_at, id;
