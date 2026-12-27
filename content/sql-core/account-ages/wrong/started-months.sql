SELECT id, name,
  ((2026 * 12 + 7) - (extract(year FROM joined_on) * 12 + extract(month FROM joined_on)))::integer AS months
FROM learners;
