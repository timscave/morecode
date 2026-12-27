+++
title = "GROUP BY and HAVING"
topics = ["Aggregation"]
order = 1
problems = ["submissions-per-learner", "often-solved-problems", "solved-them-all"]
+++

`GROUP BY` puts the rows with the same value together. Each group becomes one row of the result.

![Six orders form a group for each channel, each group becomes one row, and HAVING drops the smaller one](visuals/sql-groups.json)

## The word "each"

"How many orders for **each** channel" is `GROUP BY channel`. What comes after "each" is what you group
by, and what comes before it is the aggregate.

Group by two columns, and there is a group for each pair of values that occurs.

## The example in code

```sql example
SELECT channel, count(*) AS orders, sum(total) AS money
FROM orders
GROUP BY channel
ORDER BY channel;
```

| channel | orders | money |
|---|---|---|
| counter | 4 | 21.70 |
| online | 2 | 26.50 |
