Practising together is easier when you live in the same place.

Find every pair of rows of `learners` with the same `city`. Return the names of the two as `first` and
`second`, and the `city`. `first` is the one with the smaller id.

Each pair appears once, and nobody is their own partner. A learner whose `city` is NULL has no partner, as
we don't know where they live. Order the rows by `city`, then by the id of `first`, then by the id of
`second`.
