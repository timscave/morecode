Which mail services do our learners use?

The domain of an address is what comes after the `@`. Capitals make no difference in it: `Mail.test` and `mail.test`
are one domain. For each domain in the `email` of the table `learners`, return the `domain` in small letters, and
`people`, the number of rows with it.

An `email` is NULL when a learner gave none, and that is no domain. Every other one has exactly one `@`. Order the
rows by `people`, the most first, then by `domain` from A to Z.
