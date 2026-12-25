-- rule: Event is recorded as resolved but has no end date
-- severity: Medium
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record, aedecod AS detail
FROM ae
WHERE aeout = 'RECOVERED/RESOLVED' AND aeendtc IS NULL;
