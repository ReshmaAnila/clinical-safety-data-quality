-- rule: Relationship to the study drug is missing
-- severity: High
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record, aedecod AS detail
FROM ae
WHERE aerel IS NULL;
