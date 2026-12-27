SELECT
  name,
  CASE
    WHEN price IS NULL THEN 'ask us'
    WHEN price < 10 THEN 'regular'
    WHEN price < 3 THEN 'small treat'
    ELSE 'splurge'
  END AS band
FROM products;
