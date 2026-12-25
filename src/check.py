"""Run every rule in rules/ and report the records that fail.

Each rule is a SQL file that returns failing records only. To add a check, add a file.
"""
import re
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RULES, RESULTS = ROOT / "rules", ROOT / "results"
SEVERITY = ["Critical", "High", "Medium"]


def read_rule(path):
    text = path.read_text(encoding="utf-8")
    info = dict(re.findall(r"^-- (rule|severity|table): (.+)$", text, flags=re.M))
    if set(info) != {"rule", "severity", "table"} or info["severity"] not in SEVERITY:
        raise ValueError(f"{path.name} needs valid rule, severity and table comments")
    return info, text


def run_rules(con, folder=RULES):
    summary, failures = [], []
    for path in sorted(folder.glob("*.sql")):
        info, sql = read_rule(path)
        failed = con.execute(sql).df()
        checked = con.execute(f"SELECT COUNT(*) FROM {info['table']}").fetchone()[0]
        summary.append({
            "rule_id": path.stem[:2], "severity": info["severity"], "rule": info["rule"],
            "table": info["table"], "checked": checked, "failed": len(failed),
            "failed_percent": round(100 * len(failed) / checked, 1),
        })
        failed.insert(0, "severity", info["severity"])
        failed.insert(0, "rule_id", path.stem[:2])
        failures.append(failed)
    summary = pd.DataFrame(summary)
    summary["severity"] = pd.Categorical(summary["severity"], SEVERITY, ordered=True)
    summary = summary.sort_values(["severity", "failed"], ascending=[True, False])
    failures = pd.concat([f for f in failures if len(f)] or failures[:1], ignore_index=True)
    failures = failures.sort_values(["rule_id", "usubjid", "record"], ignore_index=True)
    return summary, failures


def main():
    RESULTS.mkdir(exist_ok=True)
    with duckdb.connect(str(ROOT / "data" / "study.duckdb"), read_only=True) as con:
        summary, failures = run_rules(con)
        for path in sorted((ROOT / "analysis").glob("*.sql")):
            result = con.execute(path.read_text(encoding="utf-8")).df()
            result.to_csv(RESULTS / f"{path.stem}.csv", index=False)
            print(f"\n{path.stem}\n{result.to_string(index=False)}")
    summary.to_csv(RESULTS / "summary.csv", index=False)
    failures.to_csv(RESULTS / "failed_records.csv", index=False)
    print(f"\n{summary.to_string(index=False)}")


if __name__ == "__main__":
    main()
