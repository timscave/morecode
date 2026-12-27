## Hint 1

A `LEFT JOIN` keeps every customer, also those that find no order. How do you recognise them afterwards?

## Hint 2

Where there was no order, `orders.id` is NULL. A real order always has an id.

## Hint 3

If you prefer `NOT IN`: look at what one NULL in the list does to it.
