SELECT COALESCE(round(sum(quantity * unit_price) / NULLIF(count(DISTINCT order_id), 0), 2), 0) AS average_basket
FROM order_items;
