SELECT lower(split_part(email, '@', 1)) AS domain, count(*) AS people
FROM learners WHERE email IS NOT NULL GROUP BY 1 ORDER BY people DESC, domain;
