SELECT round(avg(cost), 2) AS average_basket
FROM (
  SELECT sum(quantity * unit_price) AS cost
  FROM order_items
  GROUP BY order_id
) baskets;
