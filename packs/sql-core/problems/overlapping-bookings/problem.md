The café rents out its rooms by the hour. Two groups were standing in front of the same door today.

A row of `bookings` holds a `room` from `starts_at` until `ends_at`. Two bookings overlap when they are for the same room
and there is some time at which both hold it. If one ends at the moment the other starts, they do **not** overlap.

Return each pair of bookings that overlap: the `room`, and the two ids as `first_id` and `second_id`, with the smaller one in
`first_id`. Each pair appears once. Every booking ends after it starts.
