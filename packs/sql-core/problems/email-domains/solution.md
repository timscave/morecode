## Split, lower, group

```sql
SELECT lower(split_part(email, '@', 2)) AS domain, count(*) AS people
FROM learners
WHERE email IS NOT NULL
GROUP BY lower(split_part(email, '@', 2))
ORDER BY people DESC, domain;
```

- **Group by the cleaned text.** After grouping by the raw domain, `Mail.test` and `mail.test` are two rows that look
  the same.
- **NULL stays NULL** through both functions, and all of them would form a group of their own.

## With a pattern

`substring(… FROM …)` returns what a regular expression finds: here everything after the `@`.

```sql
SELECT substring(lower(email) FROM '@(.*)$') AS domain, count(*) AS people
FROM learners
WHERE email IS NOT NULL
GROUP BY 1
ORDER BY people DESC, domain;
```

`GROUP BY 1` means the first column of the `SELECT`. It is handy for a long expression, and changes its meaning when
somebody puts another column in front.
