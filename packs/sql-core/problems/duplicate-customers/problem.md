Some people signed up twice, because they had forgotten that they did. The café wants to keep one row for each of them.

Two rows of `customers` are the same person when their `email` is the same, apart from capitals and from spaces at its
start or end. The names don't matter. Of the rows of one person, the one with the smallest id is kept.

For each row that is **not** kept, return its `id`, and as `keep_id` the id of the row that is kept in its place. Order the
rows by `id`.

A customer whose `email` is NULL gave none. We can't know who that is, so such a row is always kept.
