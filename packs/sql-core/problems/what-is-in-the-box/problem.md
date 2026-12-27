A Weekend Crate holds two Breakfast Boxes, and each of those holds two croissants. How many croissants go
into the crate?

A row of `product_parts` says that one piece of `product_id` contains `quantity` pieces of `part_id`. A
part can have parts of its own, to any depth. What has no parts is an **ingredient**.

For each row of `products` that has parts, return the names as `product` and `ingredient`, and the
`quantity`: how many pieces of that ingredient go into one piece of the product, over all its parts and
their parts. An ingredient can be reached in more than one way; add those up. Only ingredients are in the
answer, not the parts that have parts themselves.

No product contains itself, at any depth. All names are different.
