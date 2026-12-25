-- rule: Same participant, event, start date, end date and severity more than once
-- severity: Medium
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record,
       aedecod || ' starting ' || aestdtc AS detail
FROM ae
QUALIFY ROW_NUMBER() OVER (
    PARTITION BY usubjid, aedecod, aestdtc, aeendtc, aesev ORDER BY aeseq) > 1;
