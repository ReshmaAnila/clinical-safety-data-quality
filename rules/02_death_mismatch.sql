-- rule: Death recorded in one table but not in the others
-- severity: Critical
-- table: dm
WITH deaths AS (
    SELECT d.usubjid,
           COALESCE(d.dthfl = 'Y', FALSE) AS in_dm,
           EXISTS (SELECT 1 FROM ae a WHERE a.usubjid = d.usubjid AND a.aeout = 'FATAL') AS in_ae,
           EXISTS (SELECT 1 FROM ds s WHERE s.usubjid = d.usubjid AND s.dsdecod = 'DEATH') AS in_ds
    FROM dm d
)
SELECT usubjid, 'Participant' AS record,
       'demographics = ' || in_dm || ', adverse events = ' || in_ae
       || ', disposition = ' || in_ds AS detail
FROM deaths
WHERE NOT (in_dm = in_ae AND in_ae = in_ds);
