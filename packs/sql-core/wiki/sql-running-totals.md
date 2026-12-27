+++
title = "Running totals and frames"
topics = ["Window functions"]
order = 2
problems = ["gift-card-balance", "first-and-last-order", "share-of-the-total", "seven-day-average"]
+++

Put an `ORDER BY` into the window of a sum, and it adds up as it goes: each row gets the total up to itself.

![A gift card: each movement is added to the sum of the ones before it](visuals/sql-running-sum.json)

## The example in code

```sql example
SELECT
  id,
  customer_id,
  amount,
  sum(amount) OVER (PARTITION BY customer_id ORDER BY moved_at, id) AS balance
FROM card_movements
ORDER BY customer_id, moved_at, id;
```

| id | customer_id | amount | balance |
|---|---|---|---|
| 1 | 1 | 20.00 | 20.00 |
| 2 | 1 | -6.90 | 13.10 |
| 3 | 1 | -5.00 | 8.10 |
| 4 | 2 | 10.00 | 10.00 |
| 5 | 2 | -4.00 | 6.00 |

`PARTITION BY` keeps the cards apart. Without the `ORDER BY`, each row would show the final sum of its card.

## The frame

A frame says which rows of the window count for the current one.

| Frame | Adds up |
|---|---|
| none, with an `ORDER BY` | from the start to here, with all rows equal to this one |
| `ROWS UNBOUNDED PRECEDING` | from the start to here |
| `ROWS 6 PRECEDING` | this row and the 6 before it |
| `RANGE INTERVAL '6 days' PRECEDING` | the rows of the last 7 days |
| `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | all of them |

The first line holds a trap. Two movements at the same moment are equal, so both show the sum after the two of
them. Order by something that no two rows share.

## Rows are not days

![Three days with a sale, and two without: three rows back are five days, a range of three days is what was asked](visuals/sql-rows-range.json)

`ROWS` counts rows. When a day is missing, "6 rows back" is more than a week. `RANGE` looks at the value and
takes what is near enough, however many rows that is.

```sql example
WITH daily AS (
  SELECT ordered_at::date AS day, sum(total) AS revenue
  FROM orders
  WHERE status <> 'cancelled'
  GROUP BY ordered_at::date
)
SELECT
  day,
  revenue,
  sum(revenue) OVER (ORDER BY day ROWS 1 PRECEDING) AS two_rows,
  sum(revenue) OVER (ORDER BY day RANGE INTERVAL '1 day' PRECEDING) AS two_days
FROM daily
ORDER BY day;
```

| day | revenue | two_rows | two_days |
|---|---|---|---|
| 2026-03-02 | 20.90 | 20.90 | 20.90 |
| 2026-03-03 | 16.30 | 37.20 | 37.20 |
| 2026-03-06 | 8.80 | 25.10 | 8.80 |

> **More detail.**
>
> The other way is to give every day a row first, with [`generate_series`](wiki:sql-dates-and-buckets), and
> then to count rows. It also works in databases that have no `RANGE` with an interval.
>
> An average of the days that have a row is not the average of the week. Divide the sum by 7 when days
> without a sale should count as 0.

## First and last

`first_value(total)` and `last_value(total)` read one row of the frame. By default the frame ends at the current
row, so `last_value` gives the row itself. Use the last line of the table above, or turn the order round and take
`first_value`.

## Common mistakes

- **A tie in the order**, without anything to break it.
- **`sum(amount) OVER ()` for a running total.** That is the sum of everything, which is right for a share:
  `amount / sum(amount) OVER ()`.
- **Filtering first.** `WHERE` runs before the window, so a balance after `WHERE moved_at >= '2026-03-01'` starts
  at 0. Work out the balance inside, and filter outside.
