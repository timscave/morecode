Was the café closed on those days, or did nobody come? Find the days first.

Return each `day` between the first and the last day with a sale on which there was no sale. A sale is a row of
`orders` with the status `paid`, and its day is the date of `ordered_at`.

A day that only has cancelled or refunded orders had no sale. If there was never a sale, or one on every day, the
answer has no rows. Order the rows by `day`.
