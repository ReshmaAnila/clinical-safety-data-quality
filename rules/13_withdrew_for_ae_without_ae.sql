-- rule: Left the study because of an adverse event, but none is recorded
-- severity: High
-- table: ds
SELECT s.usubjid, 'DS ' || CAST(s.dsseq AS INTEGER) AS record, s.dsterm AS detail
FROM ds s
WHERE s.dsdecod = 'ADVERSE EVENT'
  AND NOT EXISTS (SELECT 1 FROM ae a WHERE a.usubjid = s.usubjid);
