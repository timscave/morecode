The owner wants one line for each way to order, with the money next to each other.

For each `channel` in the table `orders`, return the `channel` and three sums of `total`:

- `paid`, of the orders with the status `paid`;
- `refunded`, of those with the status `refunded`;
- `cancelled`, of those with the status `cancelled`.

If a channel has no order with some status, that sum is 0, not NULL. A channel with no order at all does
not appear.
