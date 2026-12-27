SELECT id, name
FROM learners
WHERE invited_by <> 1 OR invited_by = NULL;
