## Compare with a value of the same topic

The query in brackets is worked out for each problem, with the topic of that problem. This is a
**correlated** subquery: it uses `p`, which belongs to the query outside.

```sql
SELECT id, title, topic, minutes
FROM problems p
WHERE minutes > (
  SELECT avg(minutes)
  FROM problems same_topic
  WHERE same_topic.topic = p.topic
);
```

`avg` skips NULL, and a comparison with a NULL on the left is not true. So both rules about unknown minutes
are kept without a word.

## Work out the averages once

```sql
SELECT p.id, p.title, p.topic, p.minutes
FROM problems p
JOIN (
  SELECT topic, avg(minutes) AS average
  FROM problems
  GROUP BY topic
) t ON t.topic = p.topic
WHERE p.minutes > t.average;
```

With many rows this is mostly faster, because no average is worked out twice. A [window
function](wiki:sql-window-functions) does it without the join: `avg(minutes) OVER (PARTITION BY topic)`.
