# Clinical Safety Data Quality Checks

[![Tests](https://github.com/ReshmaAnila/clinical-safety-data-quality/actions/workflows/tests.yml/badge.svg)](https://github.com/ReshmaAnila/clinical-safety-data-quality/actions/workflows/tests.yml)

This project runs 13 SQL checks on data from a clinical trial, using DuckDB and Python. The data is a public test set in SDTM, the format drug companies use when they submit trials. It has 254 treated participants and 1,191 adverse event records.

Safety teams look at serious events first, so if the "serious" flag is wrong, urgent cases can get lost among the minor ones. That's the main thing these checks look for, along with missing dates, events recorded after a death, and doses that don't match the treatment group.

## What the checks found

Only 3 of 36 serious adverse event records were flagged as serious. The other 33 met a standard seriousness criterion, such as hospitalisation or death, but were marked "not serious". They include all three deaths in the study.

Some records are repeated, so this was also checked by [counting each event once](analysis/serious_events_deduplicated.sql). That gives 29 missed out of 32, across 23 participants.

A report that only used the flag would have missed 92% of the serious records.

![Bar chart: serious events as recorded and after the check. Placebo 0 and 13, low dose 2 and 14, high dose 1 and 9](charts/serious_events.png)

## Results

| Severity | Check | Failed | Checked |
|---|---|---:|---:|
| Critical | Meets a seriousness criterion but not flagged serious | 33 | 1,191 |
| Critical | Death recorded in one table but not the others | 0 | 306 |
| Critical | Adverse event for an unknown participant | 0 | 1,191 |
| Critical | Dose doesn't match the treatment group | 0 | 591 |
| High | Start date missing or incomplete | 26 | 1,191 |
| High | Relationship to the study drug missing | 4 | 1,191 |
| High | Event ends before it starts | 0 | 1,191 |
| High | Event starts after death | 0 | 1,191 |
| High | Left because of an adverse event, but none recorded | 0 | 596 |
| Medium | Action taken with the drug missing | 1,191 | 1,191 |
| Medium | Possible duplicate event | 230 | 1,191 |
| Medium | Dosing period has no end date | 6 | 591 |
| Medium | Resolved event has no end date | 0 | 1,191 |

Every failing record is listed in [`results/failed_records.csv`](results/failed_records.csv), so a data manager can follow it up.

## Next steps

1. Send the 33 seriousness mismatches for medical review first. I flag them and don't overwrite them, because that decision belongs to the safety team.
2. Ask why "action taken" is empty in every row. A field that is 100% missing points to a collection or export problem, not individual mistakes.
3. Don't delete the 230 possible duplicates. In [229 of them the outcome differs](analysis/duplicate_breakdown.sql), for example "not recovered" and later "recovered". They look like status updates, so removing them blindly could lose the final outcome. I would agree a rule for which record to keep.

## How it works

```mermaid
flowchart LR
    A[CDISC files] --> B[load.py<br>fix SAS problems]
    B --> C[(DuckDB)]
    C --> D[13 SQL rules]
    D --> E[Summary by severity]
    D --> F[List of failed records]
```

When a new version of the data arrives, the same three commands can be run again and the results compared with the last set.

- Each rule is one SQL file that returns only failing records, with its severity at the top. To add a check, add a file.
- Loading fixes two hidden SAS problems: zero doses are read as 5.4e-79, and missing text arrives as an empty string.
- Tests plant known mistakes and confirm the right rule catches each one.

SQL used: CTEs, joins, `EXISTS`, `QUALIFY` with window functions, `FILTER`, and NULL-safe comparisons.

There is also a [query comparing common events by treatment](analysis/common_events_by_treatment.sql). Itching (pruritus) affected 36.1% of the high dose group and 9.3% of the placebo group.

## Run it yourself

```bash
pip install -r requirements.txt
python src/load.py        # download the data and build the database
python src/check.py       # run the checks
python src/make_chart.py  # draw the chart
```

To run the tests: `pip install pytest`, then `pytest`.

## Limitations

- This is public test data based on a real study and has been altered for sharing. The findings show what the checks can catch. They are not claims about the original trial.
- Counts are event records, not participants, unless stated.
- The seriousness check uses five criteria: death, hospitalisation, life-threatening, disability and birth defect. The older cancer and overdose fields are not included.
- Partial dates are flagged, but left out of the date order checks.

## Data source

[CDISC SDTM/ADaM Pilot Project](https://github.com/cdisc-org/sdtm-adam-pilot-project). The data belongs to CDISC and is used under its terms. This repository downloads the original files and does not include a copy.
