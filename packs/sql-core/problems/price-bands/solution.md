## CASE

`CASE` stops at the first branch that is true. When it reaches `price < 10`, everything below 3 is
already gone.

```sql
SELECT
  name,
  CASE
    WHEN price IS NULL THEN 'ask us'
    WHEN price < 3 THEN 'small treat'
    WHEN price < 10 THEN 'regular'
    ELSE 'splurge'
  END AS band
FROM products;
```

- **Order matters.** With `price < 10` first, no product would ever be a small treat.
- **`ELSE` takes NULL too.** A product with no price is not below 3 and not below 10, so without the
  first branch it would become a splurge.
- `AS band` names the new column. Without it PostgreSQL calls it `case`.
