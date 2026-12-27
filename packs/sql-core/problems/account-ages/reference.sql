SELECT
  id,
  name,
  (extract(year FROM age(DATE '2026-07-01', joined_on)) * 12
    + extract(month FROM age(DATE '2026-07-01', joined_on)))::integer AS months
FROM learners;
