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

## Use it when

- A number becomes a word: bands, grades, "late" or "on time".
- Two kinds of rows are worked out in two ways, such as cancelled orders that count as 0.
- You want your own order: `ORDER BY CASE difficulty WHEN 'easy' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END`.

> **More detail.**
>
> The last one uses the short form, `CASE column WHEN value THEN …`, which compares one column with each
> value. It can't find NULL, because it compares with `=`.
>
> `CASE` is a value, so it can stand wherever a value can: in `SELECT`, `WHERE`, `ORDER BY`, and inside a
> sum, which gives [conditional totals](wiki:sql-conditional-totals).

## Common mistakes

- **NULL falls to `ELSE`.** A product without a price is not `< 3` and not `< 10`. Give NULL its own
  branch when it can happen.
- **No `ELSE`**: a row that fits no branch gets NULL.
- **Branches of two types.** `THEN 0 … ELSE 'none'` is an error, as a column has one type.
- **Forgetting `END`**, or the name after it.
