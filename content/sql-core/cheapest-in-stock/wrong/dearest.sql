SELECT name, price
FROM products
WHERE stock > 0 AND price IS NOT NULL
ORDER BY price DESC, id
LIMIT 3;
