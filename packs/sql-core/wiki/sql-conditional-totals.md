+++
title = "Conditional totals"
topics = ["Aggregation"]
order = 3
problems = ["solvers-per-problem", "revenue-by-status", "acceptance-rate"]
+++

An aggregate can look at a part of its group. So one row can hold the paid total next to the refunded one.

![Orders grouped by channel; each amount goes to the column of its status, and what is left empty becomes 0](visuals/sql-pivot.json)

## A condition for each column

`FILTER (WHERE …)` after an aggregate says which rows it takes. The other aggregates in the query still see
the whole group.

```sql example
SELECT
  channel,
  COALESCE(sum(total) FILTER (WHERE status = 'paid'), 0) AS paid,
  COALESCE(sum(total) FILTER (WHERE status = 'refunded'), 0) AS refunded
FROM orders
GROUP BY channel
ORDER BY channel;
```

| channel | paid | refunded |
|---|---|---|
| counter | 19.50 | 0 |
| online | 14.00 | 12.50 |

A `WHERE` for the whole query could not do this: it would take the refunded orders away from every
column.

## The same with CASE

Databases without `FILTER` put a `CASE` inside the sum, and it works here as well.

```sql example
SELECT
  channel,
  sum(CASE WHEN status = 'paid' THEN total ELSE 0 END) AS paid,
  count(CASE WHEN status = 'paid' THEN 1 END) AS paid_orders
FROM orders
GROUP BY channel
ORDER BY channel;
```

| channel | paid | paid_orders |
|---|---|---|
| counter | 19.50 | 3 |
| online | 14.00 | 1 |

The `count` has no `ELSE`, and that is what makes it work: the other rows give NULL, which it skips. With
`ELSE 0` it would count them all.

## A percentage

A share is a conditional count over a whole one.

```sql example
SELECT
  problem_id,
  round(100.0 * count(*) FILTER (WHERE status = 'accepted') / count(*), 1) AS rate
FROM submissions
WHERE status IS NOT NULL
GROUP BY problem_id
ORDER BY problem_id;
```

| problem_id | rate |
|---|---|
| 1 | 75.0 |
| 2 | 50.0 |
| 3 | 100.0 |
| 4 | 50.0 |

**Write `100.0`.** PostgreSQL divides whole numbers into a whole number, so `1 / 2` is 0. One decimal
number in the division is enough, and it has to be there before the division happens.

> **More detail.**
>
> - `avg(CASE WHEN status = 'accepted' THEN 1.0 ELSE 0 END)` is the same share, from 0 to 1.
> - `x::numeric` turns a value into a decimal number too. It is PostgreSQL's short way to write
>   `CAST(x AS numeric)`.
> - When the bottom can be 0, write `/ NULLIF(count(*), 0)`: the result is then NULL, not an error.

## Common mistakes

- **Dividing first.** `accepted / total * 100` is 0 or 100 with whole numbers.
- **The wrong whole.** Decide whether a submission still being judged belongs below the line.
- **`GROUP BY channel, status`** to get columns. It gives rows, one below the other.
- **Forgetting that a sum of nothing is NULL.** Use `COALESCE`, or a `CASE` with `ELSE 0`.
