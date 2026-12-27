Each customer of the café can have a gift card. A row of `card_movements` puts money on it (`amount` is
above 0) or takes it off (below 0). Every card starts at 0.

For each row, return its `id`, the `customer_id`, the `amount`, and the `balance` of that customer's card
right after it.

The movements of a card happen in the order of `moved_at`. Those of one card at the same moment happen in
the order of their id. Order the rows by `customer_id`, then in that order.
