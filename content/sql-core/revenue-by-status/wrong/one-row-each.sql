SELECT
  channel,
  CASE WHEN status = 'paid' THEN sum(total) ELSE 0 END AS paid,
  CASE WHEN status = 'refunded' THEN sum(total) ELSE 0 END AS refunded,
  CASE WHEN status = 'cancelled' THEN sum(total) ELSE 0 END AS cancelled
FROM orders
GROUP BY channel, status;
