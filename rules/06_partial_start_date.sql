-- rule: Adverse event start date is missing or incomplete
-- severity: High
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record,
       'start date = ' || COALESCE(aestdtc, 'missing') AS detail
FROM ae
WHERE aestdtc IS NULL OR LENGTH(aestdtc) < 10;
