-- Does the key finding survive if each event is counted once?
-- One event = same participant, same term, same start date.
WITH events AS (
    SELECT usubjid, aedecod, aestdtc, BOOL_OR(aeser = 'Y') AS flagged
    FROM ae
    WHERE 'Y' IN (aeser, aesdth, aeshosp, aeslife, aesdisab, aescong)
    GROUP BY usubjid, aedecod, aestdtc
)
SELECT COUNT(*) AS serious_events,
       COUNT(*) FILTER (WHERE flagged) AS flagged,
       COUNT(*) FILTER (WHERE NOT flagged) AS missed,
       COUNT(DISTINCT usubjid) AS participants
FROM events;
