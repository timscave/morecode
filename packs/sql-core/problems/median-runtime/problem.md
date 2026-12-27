One very slow submission pulls the average up. The median does not care: half of the values are below it, and
half are above.

For each problem in the table `submissions` with at least one accepted row that has a `runtime_ms`, return the
`problem_id` and `median_ms`: the median of the `runtime_ms` of those rows. Accepted means that the `status` is
`accepted`. A `runtime_ms` of NULL was not measured, and does not count.

The median of an odd number of values is the one in the middle. Of an even number, it is the average of the two
in the middle.
