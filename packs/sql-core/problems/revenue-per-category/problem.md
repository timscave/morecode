Is it the coffee that pays the rent, or the notebooks?

For each `category` in the table `products`, return the `category` and its `revenue`: the sum of
`quantity` times `unit_price` over the rows of `order_items` with a product of that category, for
`orders` with the status `paid` only.

A category that sold nothing has a revenue of 0, and is in the answer too. Order the rows by `revenue`,
the highest first, then by `category` from A to Z.
