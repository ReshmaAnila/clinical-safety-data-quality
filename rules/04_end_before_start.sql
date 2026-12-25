-- rule: Adverse event ends before it starts
-- severity: High
-- table: ae
-- Only full dates (YYYY-MM-DD) can be compared safely.
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record,
       aestdtc || ' to ' || aeendtc AS detail
FROM ae
WHERE LENGTH(aestdtc) >= 10 AND LENGTH(aeendtc) >= 10
  AND LEFT(aeendtc, 10) < LEFT(aestdtc, 10);
