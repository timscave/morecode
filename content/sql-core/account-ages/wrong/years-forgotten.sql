SELECT id, name, extract(month FROM age(DATE '2026-07-01', joined_on))::integer AS months FROM learners;
