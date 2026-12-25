-- Are the possible duplicates exact copies, or the same event with a changed value?
WITH grouped AS (
    SELECT COUNT(*) - 1 AS extra_records,
           COUNT(DISTINCT aeout) > 1 AS outcome_differs,
           COUNT(DISTINCT COALESCE(aerel, '')) > 1 AS causality_differs
    FROM ae
    GROUP BY usubjid, aedecod, aestdtc, aeendtc, aesev
    HAVING COUNT(*) > 1
)
SELECT CASE WHEN outcome_differs THEN 'Outcome differs'
            WHEN causality_differs THEN 'Only causality differs'
            ELSE 'Outcome and causality match' END AS duplicate_type,
       SUM(extra_records)::INTEGER AS extra_records
FROM grouped
GROUP BY duplicate_type
ORDER BY extra_records DESC;
