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
