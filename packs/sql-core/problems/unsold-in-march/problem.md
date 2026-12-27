Which products can come off the menu?

Return the `id` and the `name` of every row of `products` that was not sold in March 2026.

A product was sold in March 2026 when a row of `order_items` puts it in one of the `orders` with the status
`paid` and an `ordered_at` in that month. The first moment of the month counts, and so does its last evening:
`2026-03-31 21:00:00` is still March. A product may have been sold in another month, or never.
