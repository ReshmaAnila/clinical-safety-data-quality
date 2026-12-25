-- How much would the serious event count change if the flag were corrected?
WITH checked AS (
    SELECT usubjid, aeser = 'Y' AS flagged,
           'Y' IN (aeser, aesdth, aeshosp, aeslife, aesdisab, aescong) AS should_be
    FROM ae
)
SELECT d.actarm AS treatment, COUNT(DISTINCT d.usubjid) AS participants,
       COUNT(*) FILTER (WHERE c.flagged)   AS serious_as_recorded,
       COUNT(*) FILTER (WHERE c.should_be) AS serious_after_check
FROM dm d
LEFT JOIN checked c ON c.usubjid = d.usubjid
WHERE d.actarm <> 'Screen Failure'
GROUP BY d.actarm
ORDER BY d.actarm;
