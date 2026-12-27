SELECT round(sum(unit_price) / NULLIF(count(DISTINCT order_id), 0), 2) AS average_basket
FROM order_items;
