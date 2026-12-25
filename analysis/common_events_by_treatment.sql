-- Share of participants with each event that started on or after their first dose.
-- Counts each participant once per event. Shows the 10 with the largest high dose vs placebo difference.
WITH arms AS (
    SELECT actarm, COUNT(*) AS n FROM dm WHERE actarm <> 'Screen Failure' GROUP BY actarm
),
events AS (
    SELECT DISTINCT a.usubjid, d.actarm, a.aedecod
    FROM ae a
    JOIN dm d ON d.usubjid = a.usubjid
    WHERE LENGTH(a.aestdtc) >= 10 AND LEFT(a.aestdtc, 10) >= LEFT(d.rfstdtc, 10)
),
rates AS (
    SELECT e.aedecod, e.actarm, 100.0 * COUNT(*) / MAX(r.n) AS pct
    FROM events e JOIN arms r ON r.actarm = e.actarm
    GROUP BY e.aedecod, e.actarm
)
SELECT aedecod AS event,
       ROUND(COALESCE(MAX(pct) FILTER (WHERE actarm = 'Placebo'), 0), 1)              AS placebo_pct,
       ROUND(COALESCE(MAX(pct) FILTER (WHERE actarm = 'Xanomeline Low Dose'), 0), 1)  AS low_dose_pct,
       ROUND(COALESCE(MAX(pct) FILTER (WHERE actarm = 'Xanomeline High Dose'), 0), 1) AS high_dose_pct
FROM rates
GROUP BY aedecod
ORDER BY COALESCE(MAX(pct) FILTER (WHERE actarm = 'Xanomeline High Dose'), 0)
       - COALESCE(MAX(pct) FILTER (WHERE actarm = 'Placebo'), 0) DESC, event
LIMIT 10;
