-- rule: Dosing period has no end date
-- severity: Medium
-- table: ex
SELECT usubjid, 'EX ' || CAST(exseq AS INTEGER) AS record,
       'started ' || exstdtc AS detail
FROM ex
WHERE exendtc IS NULL;
