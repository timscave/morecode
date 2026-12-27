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

`IS DISTINCT FROM` says the same in one go. It treats NULL as a value of its own, so it is always true or
false.

```sql example
SELECT name, city
FROM learners
WHERE city IS DISTINCT FROM 'Lisbon'
ORDER BY id;
```

| name | city |
|---|---|
| Ivo | Oslo |
| Lena | NULL |
| Otis | Turin |
| Ines | Oslo |

## A value in place of NULL

`COALESCE` gives the first of its values that is not NULL.

```sql example
SELECT id, total, refunded, total - COALESCE(refunded, 0) AS kept
FROM orders
ORDER BY id;
```

| id | total | refunded | kept |
|---|---|---|---|
| 1 | 6.90 | NULL | 6.90 |
| 2 | 14.00 | NULL | 14.00 |
| 3 | 3.80 | NULL | 3.80 |
| 5 | 12.50 | 5.50 | 7.00 |
| 6 | 2.20 | NULL | 2.20 |
| 9 | 8.80 | NULL | 8.80 |

Ask first what NULL means in that column. "Nothing was given back" is 0. "We don't know the price" is not.

## The tests you need

| Test | Keeps |
|---|---|
| `total BETWEEN 5 AND 10` | from 5 to 10, both included |
| `status IN ('paid', 'refunded')` | either of the two |
| `name LIKE 'R%'` | names that start with a capital R |
| `name ILIKE '%box%'` | names with "box" in them, in any capitals |
| `NOT (stock > 0)` | the rows for which it is false |

> **More detail.**
>
> - In a `LIKE`, `%` is any number of characters and `_` is exactly one. `ILIKE` is PostgreSQL's own.
> - `BETWEEN` on timestamps is a trap: `BETWEEN '2026-03-01' AND '2026-03-31'` stops at the **first**
>   moment of the 31st. Write `>= '2026-03-01' AND < '2026-04-01'`, with the column in both halves.
> - `NOT` of unknown is unknown, so it brings back no NULL.

## Common mistakes

- **`AND` binds tighter than `OR`.** `a OR b AND c` is `a OR (b AND c)`. When you use both, write the
  brackets.
- **`status = 'paid' OR 'refunded'`** is an error: each side of `OR` is a whole condition. Use `IN`.
- **`COALESCE` around too much.** `COALESCE(total - refunded, 0)` makes every order without a refund 0.
