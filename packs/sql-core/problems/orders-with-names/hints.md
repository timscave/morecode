## Hint 1

The answer needs columns of two tables. A join puts each order next to its customer.

## Hint 2

An inner join drops the orders that find no customer. Which join keeps every row of the first table?

## Hint 3

After a `LEFT JOIN`, the columns of an order without a customer are NULL. `COALESCE` puts a word in their place.
