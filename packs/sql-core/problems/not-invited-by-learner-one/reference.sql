SELECT id, name
FROM learners
WHERE invited_by IS DISTINCT FROM 1;
