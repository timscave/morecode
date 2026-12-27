SELECT round(avg(quantity * unit_price), 2) AS average_basket
FROM order_items;
