+++
title = "Top N per group"
topics = ["Window functions"]
order = 4
problems = ["top-three-wages", "first-and-last-order"]
+++

"The two best paid of each role", "the latest order of each customer": number the rows inside each group, and keep
the small numbers.

![Staff numbered inside each role by their wage; the first two of each role stay](visuals/sql-top-two.json)

## Number inside, filter outside

`LIMIT 2` cuts the whole result, not each group. And a window function can't stand in `WHERE`. So it takes two
steps.

```sql example
SELECT role, name, hourly_wage
FROM (
  SELECT
    role,
    name,
    hourly_wage,
    row_number() OVER (PARTITION BY role ORDER BY hourly_wage DESC, id) AS place
  FROM staff
  WHERE hourly_wage IS NOT NULL
) ranked
WHERE place <= 2
ORDER BY role, place;
```

| role | name | hourly_wage |
|---|---|---|
| baker | Wren | 18.00 |
| baker | Tomas | 17.50 |
| barista | Pavel | 15.00 |
| barista | Suki | 15.00 |
| manager | Greta | 24.00 |

## Two people or two wages?

The function decides what "top 2" means when wages are equal:

- `row_number`: exactly two people, and your order says who.
- `rank`: everybody with fewer than two people ahead of them.
- `dense_rank`: everybody who earns one of the two highest wages.

Read the question for the word it uses. "Three highest **wages**" is `dense_rank`.

## Just the first one

PostgreSQL has a short way to keep the first row of each group:

```sql example
SELECT DISTINCT ON (customer_id) customer_id, id, total
FROM orders
WHERE customer_id IS NOT NULL
ORDER BY customer_id, ordered_at DESC, id DESC;
```

| customer_id | id | total |
|---|---|---|
| 1 | 9 | 8.80 |
| 2 | 2 | 14.00 |
| 3 | 6 | 2.20 |

The `ORDER BY` starts with what is in the brackets, and what comes after it says which row is first.

> **More detail.**
>
> With many groups, and few rows wanted from each, a **lateral** join is often the fastest. For each customer it
> runs a small query with a `LIMIT`:
> `FROM customers c CROSS JOIN LATERAL (SELECT … FROM orders o WHERE o.customer_id = c.id ORDER BY … LIMIT 2) last`.

## Common mistakes

- **`max` for each column.** `max(id)` and `max(total)` can come from two different orders. To get a whole row, number
  the rows.
- **NULL on top.** With `DESC` it is number 1.
- **A group with nothing in it** has no row to number. Start from the table of groups and left join, if it should be in
  the answer.
