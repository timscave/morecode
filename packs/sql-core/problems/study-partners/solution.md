## A smaller id on one side

```sql
SELECT a.name AS first, b.name AS second, a.city
FROM learners a
JOIN learners b ON b.city = a.city AND a.id < b.id
ORDER BY a.city, a.id, b.id;
```

The condition on the ids does two things at once:

- nobody meets themselves, because an id is not smaller than itself;
- of (Nour, Mei) and (Mei, Nour), only the one with the smaller id in front is left.

`a.id <> b.id` does the first of these only, and every pair comes twice. Comparing the **names** instead
drops two people who are both called Rosa.

NULL needs no extra test: `NULL = NULL` is unknown, so two learners without a city never meet.
