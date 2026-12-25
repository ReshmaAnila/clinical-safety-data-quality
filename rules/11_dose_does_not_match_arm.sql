-- rule: Placebo participant has an active dose, or the reverse
-- severity: Critical
-- table: ex
SELECT e.usubjid, 'EX ' || CAST(e.exseq AS INTEGER) AS record,
       d.actarm || ' given ' || e.exdose || ' mg' AS detail
FROM ex e
JOIN dm d ON d.usubjid = e.usubjid
WHERE (d.actarm = 'Placebo') <> (e.exdose = 0);
