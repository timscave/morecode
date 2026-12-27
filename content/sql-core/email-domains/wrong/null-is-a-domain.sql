SELECT lower(split_part(email, '@', 2)) AS domain, count(*) AS people
FROM learners GROUP BY 1 ORDER BY people DESC, domain;
