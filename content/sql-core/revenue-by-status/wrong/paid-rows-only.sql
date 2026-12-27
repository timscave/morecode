SELECT
  channel,
  sum(total) AS paid,
  COALESCE(sum(total) FILTER (WHERE status = 'refunded'), 0) AS refunded,
  COALESCE(sum(total) FILTER (WHERE status = 'cancelled'), 0) AS cancelled
FROM orders
WHERE status = 'paid'
GROUP BY channel;
