SELECT name, price
FROM products
WHERE price IS NOT NULL
ORDER BY price, id
LIMIT 3;
