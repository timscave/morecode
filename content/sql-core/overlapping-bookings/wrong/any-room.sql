SELECT a.room, a.id AS first_id, b.id AS second_id
FROM bookings a JOIN bookings b ON a.id < b.id
  AND a.starts_at < b.ends_at AND b.starts_at < a.ends_at;
