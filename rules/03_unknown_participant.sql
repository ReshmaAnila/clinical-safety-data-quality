-- rule: Adverse event belongs to a participant who is not in demographics
-- severity: Critical
-- table: ae
SELECT a.usubjid, 'AE ' || CAST(a.aeseq AS INTEGER) AS record, a.aedecod AS detail
FROM ae a
LEFT JOIN dm d ON d.usubjid = a.usubjid
WHERE d.usubjid IS NULL;
