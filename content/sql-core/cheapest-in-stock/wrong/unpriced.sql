SELECT name, price
FROM products
WHERE stock > 0
ORDER BY price, id
LIMIT 3;
