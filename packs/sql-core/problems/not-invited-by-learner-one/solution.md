## Ask for NULL by name

`invited_by <> 1` looks like the whole answer. But NULL means "unknown", and "is unknown different from
1?" has the answer "unknown". `WHERE` keeps a row only when its condition is **true**, so everybody who
came without an invitation is dropped.

```sql
SELECT id, name
FROM learners
WHERE invited_by <> 1 OR invited_by IS NULL;
```

`invited_by = NULL` does not help: that is unknown for every row. The test is `IS NULL`.

## A comparison that knows NULL

`IS DISTINCT FROM` treats NULL as a value of its own, so its answer is always true or false.

```sql
SELECT id, name
FROM learners
WHERE invited_by IS DISTINCT FROM 1;
```
