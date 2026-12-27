+++
title = "Subqueries"
topics = ["Subqueries and CTEs"]
order = 1
problems = ["longer-than-its-topic", "latest-order", "above-average-spenders"]
+++

A query in brackets can stand where a value, a list or a table is expected.

![Three places for a query in brackets: as one value, as a list, and as a table](visuals/sql-subquery-places.json)

## Three places

- **One value**, compared with or shown: `total > (SELECT avg(total) FROM orders)`. It must give one
  column and at most one row.
- **A list**, for `IN` and `EXISTS`.
- **A table**, in `FROM` or a join. It needs a name behind the brackets.

## The example in code

```sql example
SELECT id, total
FROM orders
WHERE total > (SELECT avg(total) FROM orders)
ORDER BY id;
```

| id | total |
|---|---|
| 2 | 14.00 |
| 5 | 12.50 |
| 9 | 8.80 |

`WHERE total > avg(total)` is an error. `WHERE` looks at one row, and an average needs them all, so it has
to be worked out in a query of its own.

## One that depends on the row

![For each problem the inner query runs again, with the topic of that problem](visuals/sql-correlated.json)

The inner query may use a column of the outer one. It is then worked out **again for each row**, and is
called correlated.

```sql example
SELECT title, topic, minutes
FROM problems p
WHERE minutes > (
  SELECT avg(minutes)
  FROM problems same_topic
  WHERE same_topic.topic = p.topic
)
ORDER BY id;
```

| title | topic | minutes |
|---|---|---|
| Train Yard | graphs | 45 |

Read it as a loop: for each problem `p`, find the average of its topic, and compare.

> **More detail.**
>
> With 100,000 rows, that can mean 100,000 small queries. An [index](wiki:database-indexing) on what they
> look up makes each of them cheap. Otherwise work out all the averages once with `GROUP BY`, and join
> them.
>
> An inner query can use the outer one, and never the other way round. That also goes for one in `FROM`,
> which can't see its neighbours unless you write `LATERAL` before it.

## Use it when

- Each row is compared with something about **all** the rows, or about its group.
- "Has at least one" or "has none": `EXISTS` and `NOT EXISTS`.
- You need a result that is already grouped: the average of sums, the number of groups.

## Common mistakes

- **More than one row where one value is expected.** It is an error, and only on the day the data has two.
  "The latest order" needs a rule for a tie.
- **No row at all** gives NULL, and every comparison with that is unknown.
- **A name from the outside by accident.** If the inner table has no column `customer_id`, SQL takes it
  from the outer one and says nothing. Write the table's name before each column.
