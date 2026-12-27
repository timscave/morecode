+++
title = "Text"
topics = ["Dates and text"]
order = 2
problems = ["email-domains"]
+++

People type the same thing in many ways. Bring a text into one form first, then compare it, cut it or group by it.

![An address with spaces and capitals is trimmed, put in small letters and split at the @](visuals/sql-clean-text.json)

## Clean and cut

```sql example
SELECT
  email,
  lower(email) AS small,
  split_part(lower(email), '@', 1) AS name,
  split_part(lower(email), '@', 2) AS domain
FROM customers
WHERE email IS NOT NULL
ORDER BY id;
```

| email | small | name | domain |
|---|---|---|---|
| rosa@mail.test | rosa@mail.test | rosa | mail.test |
| bram@post.test | bram@post.test | bram | post.test |
| dario@mail.test | dario@mail.test | dario | mail.test |
| ROSA@mail.test | rosa@mail.test | rosa | mail.test |

- **`lower`** and `upper` change all letters. Comparing is exact, so `'ROSA' = 'rosa'` is false without it.
- **`trim`** takes the spaces off both ends. It leaves those in the middle.
- **`split_part(text, '@', 2)`** cuts at each `@` and gives the second piece. When there is none, it is an empty text.

## Look for a pattern

```sql example
SELECT title
FROM problems
WHERE title LIKE '%t%' OR title ILIKE 'p%'
ORDER BY title;
```

| title |
|---|
| Lost Keys |
| Night Shift |
| Paper Maze |

In `LIKE`, `%` stands for any text, also none, and `_` for exactly one character. The whole text has to fit. `ILIKE` ignores
capitals, and `LIKE` doesn't: that is why "Two Bowls" is not here.

## Put together

```sql example
SELECT
  name || ' (' || city || ')' AS joined,
  concat(name, ' (', city, ')') AS concat,
  name || ' (' || COALESCE(city, 'no city') || ')' AS with_default
FROM learners
WHERE id IN (1, 4)
ORDER BY id;
```

| joined | concat | with_default |
|---|---|---|
| Nour (Lisbon) | Nour (Lisbon) | Nour (Lisbon) |
| NULL | Lena () | Lena (no city) |

`||` with a NULL gives NULL, and the name is gone too. `concat` reads NULL as an empty text. `COALESCE` lets you say what
stands there instead.

To join the texts of **many rows**, there is `string_agg`:

```sql example
SELECT topic, string_agg(title, ', ' ORDER BY title) AS titles
FROM problems
GROUP BY topic
ORDER BY topic;
```

| topic | titles |
|---|---|
| arrays | Two Bowls |
| graphs | Night Shift, Paper Maze, Train Yard |
| hashing | Lost Keys |

> **More detail.**
>
> - `~` compares with a regular expression: `title ~ '^[A-M]'` is every title from A to M.
>   `substring(email FROM '@(.*)$')` takes out what the brackets match, and `regexp_replace` changes it.
> - `length(text)` counts characters. `left(text, 3)` and `right(text, 3)` take some from one end.
> - A pattern with a known start, `'rosa%'`, can use an index. One with `%` in front reads every row.

## Common mistakes

- **Grouping by the raw text.** Two groups with the same name in the result mean that spaces or capitals are left.
- **An empty text is not NULL.** `'' IS NULL` is false. `NULLIF(trim(city), '')` turns the first into the second.
- **Numbers kept as text** sort as text: `'10'` comes before `'9'`. Turn them into numbers with `::integer`.
