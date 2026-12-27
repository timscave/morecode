+++
title = "A table joined to itself"
topics = ["Joins"]
order = 3
problems = ["paid-more-than-the-manager", "study-partners", "bought-together"]
+++

Some questions are about two rows of one table: somebody and their manager, two people in one city. Name
the table twice, and join it like any other.

![Staff on one side as people, the same staff on the other side as managers, joined by manager_id](visuals/sql-self-join.json)

## One table, two roles

The names say which role each copy plays. Without them you can't tell the two `name` columns apart, and
neither can the database.

```sql example
SELECT person.name, boss.name AS manager
FROM staff person
JOIN staff boss ON boss.id = person.manager_id
ORDER BY person.id;
```

| name | manager |
|---|---|
| Pavel | Greta |
| Suki | Greta |
| Tomas | Greta |
| Wren | Tomas |
| Yara | Pavel |
| Zeno | Pavel |

Greta has no manager and is not in the result. A `LEFT JOIN` would keep her.

## Pairs

```sql example
SELECT a.name AS first, b.name AS second, a.city
FROM learners a
JOIN learners b ON b.city = a.city AND a.id < b.id
ORDER BY a.id, b.id;
```

| first | second | city |
|---|---|---|
| Nour | Mei | Lisbon |
| Ivo | Ines | Oslo |

![Two learners of one city make four pairs; a smaller id in front leaves one](visuals/sql-pairs.json)

`a.id < b.id` leaves out the pair of somebody with themselves, and one of the two directions. With `<>`
every pair comes twice.

## Pairs inside a group

"In the same order", "on the same day": what the two share goes into the join, and the pair rule stays.

```sql example
SELECT a.product_id AS product, b.product_id AS with_product, count(*) AS orders
FROM order_items a
JOIN order_items b ON b.order_id = a.order_id AND a.product_id < b.product_id
GROUP BY a.product_id, b.product_id
ORDER BY orders DESC, product, with_product;
```

| product | with_product | orders |
|---|---|---|
| 1 | 3 | 1 |
| 2 | 3 | 1 |
| 4 | 5 | 1 |

> **More detail.**
>
> - A self join on a day finds "the day before": `b.day = a.day - 1`. [LAG](wiki:sql-lag-and-lead) mostly
>   does it with less work.
> - One self join climbs one step: person, manager. For the whole chain up to the top, whatever its
>   length, you need a [recursive query](wiki:sql-recursive-ctes).
> - A group of `n` rows makes `n × (n − 1) / 2` pairs: 45 for 10 rows, 499,500 for 1,000.

## Common mistakes

- **Comparing names in place of ids.** Two people called Rosa are never smaller than each other, so the
  pair is lost.
- **The join the wrong way round.** `person.id = boss.manager_id` makes the boss the one who is managed.
  Check one row by hand.
- **Forgetting the rows with NULL.** `NULL = NULL` is not true, so two learners without a city are no pair.
  That is mostly what you want.
