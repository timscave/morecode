+++
title = "CASE"
topics = ["Basics"]
order = 4
problems = ["price-bands", "money-kept"]
+++

`CASE` picks a value for each row. It tries its branches from the top, and the first true one wins.

![Four prices run down the branches of a CASE: each stops at the first one that is true](visuals/sql-case-branches.json)

## The first true branch wins

When a row reaches the second branch, the first one was not true. So you don't repeat it: after
`price < 3`, a plain `price < 10` already means "from 3, but below 10".

It also means that the order counts. With `price < 10` on top, nothing ever reaches `price < 3`.

## The example in code

```sql example
SELECT
  name,
  price,
  CASE
    WHEN price IS NULL THEN 'ask us'
    WHEN price < 3 THEN 'small treat'
    WHEN price < 10 THEN 'regular'
    ELSE 'splurge'
  END AS band
FROM products
ORDER BY id;
```

| name | price | band |
|---|---|---|
| Espresso | 2.20 | small treat |
| Flat White | 3.80 | regular |
| Croissant | 2.50 | small treat |
| Rye Loaf | 5.50 | regular |
| Grid Notebook | 7.00 | regular |
| Breakfast Box | NULL | ask us |
| Weekend Crate | 21.00 | splurge |
