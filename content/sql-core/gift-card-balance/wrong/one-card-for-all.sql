SELECT id, customer_id, amount, sum(amount) OVER (ORDER BY moved_at, id) AS balance
FROM card_movements
ORDER BY customer_id, moved_at, id;
