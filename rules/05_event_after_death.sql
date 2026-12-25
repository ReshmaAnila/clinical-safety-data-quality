-- rule: Adverse event starts after the participant died
-- severity: High
-- table: ae
SELECT a.usubjid, 'AE ' || CAST(a.aeseq AS INTEGER) AS record,
       'started ' || a.aestdtc || ', died ' || d.dthdtc AS detail
FROM ae a
JOIN dm d ON d.usubjid = a.usubjid
WHERE LENGTH(a.aestdtc) >= 10 AND LEFT(a.aestdtc, 10) > LEFT(d.dthdtc, 10);
