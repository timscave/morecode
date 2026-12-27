SELECT
  channel,
  sum(total) FILTER (WHERE status = 'paid') AS paid,
  sum(total) FILTER (WHERE status = 'refunded') AS refunded,
  sum(total) FILTER (WHERE status = 'cancelled') AS cancelled
FROM orders
GROUP BY channel;
