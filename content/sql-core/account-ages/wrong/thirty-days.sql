SELECT id, name, (DATE '2026-07-01' - joined_on) / 30 AS months FROM learners;
