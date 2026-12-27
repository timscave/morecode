The till says how much each order was. The bookkeeper wants to know how much of it the café kept.

For every row of `orders`, return its `id` and a column `kept`:

- a cancelled order (`status` is `cancelled`) was never paid, so the café kept 0;
- for any other order it is the `total` minus what was `refunded`.

`refunded` is NULL when nothing was given back. A refund can be for a part of the total only.
