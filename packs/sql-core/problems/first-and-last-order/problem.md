Do people spend more once they know the café?

For each `customer_id` in the table `orders`, return the `customer_id`, `first_total`, the `total` of their
first order, and `last_total`, the `total` of their last one.

First and last go by `ordered_at`. Of several orders at the same moment, the one with the smaller id came
first. Somebody with a single order has the same number twice. Orders with a `customer_id` of NULL belong to
nobody and are left out.
