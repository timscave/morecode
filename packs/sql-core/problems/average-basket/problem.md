How much does somebody spend in one visit?

`order_items` has one row for each product in an order. What a row costs is its `quantity` times its
`unit_price`, and an order costs the sum of its rows.

Return one row with one column, `average_basket`: the average cost of an order, rounded to 2 decimals.
If there are no items at all, it is NULL.
