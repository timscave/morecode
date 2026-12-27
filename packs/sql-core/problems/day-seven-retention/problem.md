Who is still practising a week after they joined?

All the rows of `learners` with the same `joined_on` are one group. For each of these groups, return:

- `joined_on`;
- `learners`, how many people it has;
- `returned`, how many of them have at least one row in `submissions` on **exactly** the 7th day after `joined_on`. For
  somebody who joined on 2 March that is 9 March, at any time of the day;
- `retention`, the percentage of the group that returned, rounded to 1 decimal.

A group of which nobody returned is in the answer, with 0. Order the rows by `joined_on`.
