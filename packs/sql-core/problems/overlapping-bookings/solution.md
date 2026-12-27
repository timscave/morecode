## Each starts before the other ends

```sql
SELECT a.room, a.id AS first_id, b.id AS second_id
FROM bookings a
JOIN bookings b
  ON b.room = a.room
  AND a.id < b.id
  AND a.starts_at < b.ends_at
  AND b.starts_at < a.ends_at;
```

They miss each other when `a` is over before `b` starts, `a.ends_at <= b.starts_at`, or `b` before `a`. Neither of the two is
the condition above. It covers all the ways to overlap, one booking inside the other and two equal ones as well.

`<` and not `<=`, because 10 to 11 and 11 to 12 follow each other.

## OVERLAPS

SQL has a word for it. It treats the end as not included, as we need it here.

```sql
SELECT a.room, a.id AS first_id, b.id AS second_id
FROM bookings a
JOIN bookings b ON b.room = a.room AND a.id < b.id
WHERE (a.starts_at, a.ends_at) OVERLAPS (b.starts_at, b.ends_at);
```

`a.starts_at BETWEEN b.starts_at AND b.ends_at` is the test people write first. It sees `a` starting inside `b`, but not `b`
starting inside `a`.
