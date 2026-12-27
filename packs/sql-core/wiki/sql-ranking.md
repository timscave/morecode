+++
title = "Ranking"
topics = ["Window functions"]
order = 1
problems = ["leaderboard", "top-three-wages", "practice-quartiles"]
+++

Three functions number the rows of a window. They differ only in what they do with equal rows.

![Five wages, two of them equal: row_number gives 1 to 5, rank gives 1, 2, 3, 3, 5, dense_rank 1, 2, 3, 3, 4](visuals/sql-three-ranks.json)

## What happens in a tie

| Function | Equal rows | The next one |
|---|---|---|
| `row_number()` | different numbers | goes on by one |
| `rank()` | the same number | skips, as in a race |
| `dense_rank()` | the same number | goes on by one |

## The example in code

```sql example
SELECT
  name,
  hourly_wage,
  row_number() OVER (ORDER BY hourly_wage DESC, id) AS row_number,
  rank() OVER (ORDER BY hourly_wage DESC) AS rank,
  dense_rank() OVER (ORDER BY hourly_wage DESC) AS dense_rank
FROM staff
WHERE hourly_wage IS NOT NULL
ORDER BY hourly_wage DESC, id;
```

| name | hourly_wage | row_number | rank | dense_rank |
|---|---|---|---|---|
| Greta | 24.00 | 1 | 1 | 1 |
| Wren | 18.00 | 2 | 2 | 2 |
| Tomas | 17.50 | 3 | 3 | 3 |
| Pavel | 15.00 | 4 | 4 | 4 |
| Suki | 15.00 | 5 | 4 | 4 |
| Zeno | 13.50 | 6 | 6 | 5 |

`row_number` has to choose between two equal rows. Give it a second column, or chance chooses.

## Which one do you need?

- **One row for each**, whatever happens: `row_number`. The latest order, a page of 20.
- **Places, as in a race**: `rank`. "How many are better than me, plus one."
- **The three highest different values**: `dense_rank`.

`PARTITION BY` starts the numbering again for each group. It is how you get the
[top N per group](wiki:sql-top-n-per-group).

## Equal parts

`ntile(4)` cuts the ordered rows into 4 parts of the same size and numbers those. If it does not come out
even, the first parts get one more.

```sql example
SELECT name, hourly_wage, ntile(3) OVER (ORDER BY hourly_wage DESC, id) AS third
FROM staff
WHERE hourly_wage IS NOT NULL
ORDER BY hourly_wage DESC, id;
```

| name | hourly_wage | third |
|---|---|---|
| Greta | 24.00 | 1 |
| Wren | 18.00 | 1 |
| Tomas | 17.50 | 2 |
| Pavel | 15.00 | 2 |
| Suki | 15.00 | 3 |
| Zeno | 13.50 | 3 |

> **More detail.**
>
> `ntile` counts rows. When a cut falls between two equal rows, they land in two parts.
>
> For a point on a scale from 0 to 1, there are `percent_rank()` and `cume_dist()`. For the value at a point,
> such as the median, there is `percentile_cont(0.5) WITHIN GROUP (ORDER BY …)`, an aggregate and no window
> function.

## Common mistakes

- **NULL is first** with `ORDER BY … DESC`, and takes place 1. Filter it out, or write `NULLS LAST`.
- **`WHERE rank = 1` in the same query.** The rank does not exist yet when `WHERE` runs.
- **`ORDER BY` left out of `rank()`**: all rows are equal then, and everybody is first.
