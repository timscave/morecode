When a regular walks in, the screen should show what they paid last time.

For each row of `customers` with at least one row in `orders`, return `customer_id`, the `name`, and of
their latest order the id as `order_id` and the `total`.

The latest order is the one with the latest `ordered_at`. If a customer has several at that same moment,
take the one with the highest id. Orders with a `customer_id` of NULL belong to nobody.
