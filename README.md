# Clinical Safety Data Quality Checks

[![Tests](https://github.com/ReshmaAnila/clinical-safety-data-quality/actions/workflows/tests.yml/badge.svg)](https://github.com/ReshmaAnila/clinical-safety-data-quality/actions/workflows/tests.yml)

**Can the safety data from a clinical trial be trusted before anyone analyses it?**

An automated framework that runs 13 SQL checks on clinical trial data in the industry-standard SDTM format, using **SQL (DuckDB) and Python**. It covers 254 treated participants and 1,191 adverse event records.

## Why this matters

Drug safety teams act on serious events first. If the "serious" flag is wrong, the most urgent cases sit in the same pile as headaches and mild rashes, and nothing on screen looks broken.

The difficult part was not writing the checks. It was deciding what a failed check means. The 230 possible duplicates looked like an easy clean-up, until comparing their outcomes showed that nearly all were updates to the same event.

**Skills shown:** SQL, DuckDB, Python, designing data quality rules, automated testing, explaining findings to non-technical teams

## Key finding

**Only 3 of 36 serious adverse event records were flagged as serious.** The other 33 met a standard seriousness criterion, such as hospitalisation or death, but were marked "not serious". They include all three deaths in the study.

**Do duplicate records inflate this? No.** [Counting each event once](analysis/serious_events_deduplicated.sql), 29 of 32 serious events were still missed, across 23 participants.

This matters because serious events must be reported to regulators quickly. A report that relied on the flag alone would have missed 92% of them.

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

## What I would do next

1. **Send the 33 seriousness mismatches for medical review first.** I flag them and don't overwrite them, because that decision belongs to the safety team.
2. **Ask why "action taken" is empty in every row.** A field that is 100% missing points to a collection or export problem, not individual mistakes.
3. **Don't delete the 230 possible duplicates.** In [229 of them the outcome differs](analysis/duplicate_breakdown.sql), for example "not recovered" and later "recovered". They look like status updates, so removing them blindly could lose the final outcome. I would agree a rule for which record to keep.

## How it works

```
CDISC files -> src/load.py -> DuckDB -> rules/*.sql -> src/check.py -> results/
```

- **Each rule is one SQL file** that returns only failing records, with its severity at the top. To add a check, add a file.
- **Loading fixes two hidden SAS problems:** zero doses are read as 5.4e-79, and missing text arrives as an empty string.
- **Tests plant known mistakes** and confirm the right rule catches each one.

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
