-- rule: Action taken with the study drug is missing
-- severity: Medium
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record, aedecod AS detail
FROM ae
WHERE aeacn IS NULL;
