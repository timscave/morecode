## Hint 1

Three tables have to meet: the category is in one, the amounts in another, the status in the third.

## Hint 2

Every category must stay, so start from `products` and use `LEFT JOIN`.

## Hint 3

After `LEFT JOIN orders o ON … AND o.status = 'paid'`, an item of a cancelled order is still there. Only its order is NULL. Its amount must not be added.
