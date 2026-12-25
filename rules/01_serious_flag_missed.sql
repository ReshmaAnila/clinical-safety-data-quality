-- rule: Event meets a seriousness criterion but is not flagged as serious
-- severity: Critical
-- table: ae
SELECT usubjid, 'AE ' || CAST(aeseq AS INTEGER) AS record,
       aedecod || ': serious = ' || COALESCE(aeser, 'missing')
       || ', hospitalised = ' || COALESCE(aeshosp, 'missing') AS detail
FROM ae
WHERE 'Y' IN (aesdth, aeshosp, aeslife, aesdisab, aescong)
  AND aeser IS DISTINCT FROM 'Y';
