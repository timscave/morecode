Is the flat white what the coffee is all about, or only a small part of it?

The revenue of a product is the sum of `quantity` times `unit_price` over its rows in `order_items`. For
each row of `products` that was sold at least once, return its `category`, its `name`, its `revenue`, and
its `share`: what percentage it is of the revenue of all products in that category, rounded to 1 decimal.

A product that was not sold is not in the answer. Prices are above 0, so a category with a sale has a
revenue.
