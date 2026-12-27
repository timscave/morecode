SELECT DISTINCT
  name,
  CASE
    WHEN price IS NULL THEN 'ask us'
    WHEN price < 3 THEN 'small treat'
    WHEN price < 10 THEN 'regular'
    ELSE 'splurge'
  END AS band
FROM products;
