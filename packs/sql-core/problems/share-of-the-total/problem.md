In many shops a few products bring in most of the money. Is it the same here?

The revenue of a product is the sum of `quantity` times `unit_price` over its rows in `order_items`. For
each row of `products` that was sold at least once, return:

- its `name` and its `revenue`;
- `share`, what percentage it is of the revenue of all products together;
- `running_share`, the percentage that this product and all the ones before it in the answer make together.

Round both percentages to 1 decimal. Work out `running_share` from the exact amounts, not from the rounded
shares. Order the rows by `revenue`, the highest first, then by the id of the product.
