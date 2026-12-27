+++
title = "Filters and NULL"
topics = ["Basics"]
order = 2
problems = ["big-orders", "not-invited-by-learner-one", "money-kept"]
+++

`WHERE` keeps a row when its condition is **true**. With a missing value in it, a condition is often
neither true nor false.

![Six learners and the test city <> 'Lisbon': three pass, two fail, and the one with no city is unknown and dropped as well](visuals/sql-null-filter.json)

## NULL is not a value

NULL means "we don't know". So the answer to a question about it is "we don't know" too, and `WHERE` drops
that row just as it drops a false one.

- `city = NULL` is never true, not even for a row whose city is NULL. Write `city IS NULL`.
- `city <> 'Lisbon'` does not find people without a city. Add `OR city IS NULL`.
- `total - refunded` is NULL when `refunded` is.

## The example in code

```sql example
SELECT name, city
FROM learners
WHERE city <> 'Lisbon' OR city IS NULL
ORDER BY id;
```

| name | city |
|---|---|
| Ivo | Oslo |
| Lena | NULL |
| Otis | Turin |
| Ines | Oslo |
