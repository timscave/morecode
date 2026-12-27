SELECT
  channel,
  COALESCE(sum(DISTINCT total) FILTER (WHERE status = 'paid'), 0) AS paid,
  COALESCE(sum(DISTINCT total) FILTER (WHERE status = 'refunded'), 0) AS refunded,
  COALESCE(sum(DISTINCT total) FILTER (WHERE status = 'cancelled'), 0) AS cancelled
FROM orders
GROUP BY channel;
