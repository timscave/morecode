A report shows orders that seem to have been paid twice. The orders are fine. The query is not.

For each row of `orders` that is not `cancelled`, return:

- `order_id`, its id;
- `billed`, the sum of `quantity` times `unit_price` over its rows in `order_items`;
- `paid`, the sum of the `amount` of its rows in `payments`.

An order can have several items and several payments, as friends often split the bill. Where there are none,
the sum is 0. Order the rows by the id of the order.
