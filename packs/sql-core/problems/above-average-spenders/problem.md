The café wants to invite its best customers to a tasting.

What a customer spent is the sum of `total` over their rows in `orders` with the status `paid`. The average
is taken over the customers who have at least one such order.

Return the `id` and the `name` of the `customers` who spent **more** than that average, with what
they `spent`. A `customer_id` of NULL is nobody we can invite: those orders count nowhere. Order the rows by
`spent`, the highest first, then by the id of the customer.
