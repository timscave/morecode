SELECT split_part(email, '@', 2) AS domain, count(*) AS people
FROM learners WHERE email IS NOT NULL GROUP BY 1 ORDER BY people DESC, domain;
