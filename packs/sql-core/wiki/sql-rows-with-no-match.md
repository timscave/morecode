+++
title = "Rows with no match"
topics = ["Joins"]
order = 2
problems = ["customers-who-never-ordered", "unsold-in-march"]
+++

"Never ordered", "not solved yet", "sold nothing in March": the answer is the rows that find **no**
partner. It is called an anti-join.

![Five customers look for an order; three find one, and the two that find none are the answer](visuals/sql-anti-join.json)

## Three ways to ask

`NOT EXISTS` reads like the question, and nothing in the data can break it:

```sql example
SELECT c.id, c.name
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM orders o WHERE o.customer_id = c.id)
ORDER BY c.id;
```

| id | name |
|---|---|
| 4 | Dario |
| 5 | Rosa |

A `LEFT JOIN` keeps every customer, and `IS NULL` then picks those that found nothing:

```sql example
SELECT c.id, c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL
ORDER BY c.id;
```

| id | name |
|---|---|
| 4 | Dario |
| 5 | Rosa |

The third way is `NOT IN`, and it has a trap.

## NOT IN and one NULL

```sql example
SELECT c.id, c.name
FROM customers c
WHERE c.id NOT IN (SELECT customer_id FROM orders)
ORDER BY c.id;
```

| id | name |
|---|---|

Nothing at all, and no error. One order has a `customer_id` of NULL. "Is 4 different from every id in the
list?" can't be answered when one of them is unknown, so no customer passes.

Leave NULL out of the list, with `WHERE customer_id IS NOT NULL`, or use `NOT EXISTS`.

> **More detail.**
>
> `IN` has no such trap. If 1 is in the list, the answer is yes, whatever else is in it. If it is not, the
> answer is unknown in place of false, and `WHERE` drops both.
>
> `EXISTS` and `IN` are also the way to ask for rows **with** a match when you need nothing from the other
> table. A join would repeat a customer for each of their orders.

## Use it when

- The question says never, no, without, not yet, missing.
- "Nothing in March" is the same question about fewer rows: put the conditions on March and on the status
  **inside** the brackets of `NOT EXISTS`, or into the `ON`.
- A group with 0 in it: `LEFT JOIN`, and then `count(o.id)`.

```sql example
SELECT c.id, c.name, count(o.id) AS orders
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
GROUP BY c.id
ORDER BY c.id;
```

| id | name | orders |
|---|---|---|
| 1 | Rosa | 3 |
| 2 | Bram | 1 |
| 3 | Ilse | 1 |
| 4 | Dario | 0 |
| 5 | Rosa | 0 |

## Common mistakes

- **Asking "is there another one?"** `WHERE o.status <> 'paid'` finds customers with an order that was not
  paid. They may well have a paid one too.
- **Testing a column that can be NULL anyway.** After the left join, test the primary key.
- **Conditions on the second table in `WHERE`**, next to the `IS NULL`. They can't both be true.
