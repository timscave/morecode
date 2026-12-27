+++
title = "Aggregation"
topics = ["Aggregation"]
overview = "Many rows become one"
problems = [
  "submissions-per-learner",
  "often-solved-problems",
  "solvers-per-problem",
  "revenue-by-status",
  "average-basket",
  "solved-them-all",
  "acceptance-rate",
]
+++

An aggregate takes many rows and gives one value: how many, how much, the first, the last. `GROUP BY`
says for whom.

## What does your problem ask?

- Something "for each", or only the groups that pass a test: [GROUP BY and HAVING](wiki:sql-group-by-and-having)
- How many, and of what: rows, values or different values: [Counting the right thing](wiki:sql-counting)
- Several totals next to each other, or a percentage: [Conditional totals](wiki:sql-conditional-totals)

## The example in code

```sql example
SELECT
  count(*) AS orders,
  sum(total) AS money,
  round(avg(total), 2) AS average,
  min(total) AS smallest,
  max(ordered_at) AS latest
FROM orders;
```

| orders | money | average | smallest | latest |
|---|---|---|---|---|
| 6 | 48.20 | 8.03 | 2.20 | 2026-03-06 08:20:00 |

With no `GROUP BY`, the whole table is one group, so there is always exactly one row.

## What NULL and no rows do

- **Every aggregate skips NULL**, apart from `count(*)`, which counts rows and looks at no value.
- **Of no rows**, `count` is 0 and all the others are NULL. When you want 0, write
  `COALESCE(sum(total), 0)`.
- **`avg` divides by the values it saw**, not by the rows. If NULL should count as 0, say so first:
  `avg(COALESCE(refunded, 0))`.

```sql example
SELECT round(avg(refunded), 2) AS of_the_known, round(avg(COALESCE(refunded, 0)), 2) AS of_all
FROM orders;
```

| of_the_known | of_all |
|---|---|
| 5.50 | 0.92 |

> **More detail.**
>
> There are more of them than these five. `string_agg(name, ', ')` joins texts, `array_agg` makes a list,
> and `bool_or` and `bool_and` say whether some row or every row passes a test. The first two take their
> own order: `string_agg(name, ', ' ORDER BY name)`.
