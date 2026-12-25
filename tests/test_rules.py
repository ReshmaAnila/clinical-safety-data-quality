"""Give the rules small tables with known mistakes and check they are caught."""
import sys
from pathlib import Path

import duckdb
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from check import RULES, read_rule, run_rules
from load import tidy

AE = dict(usubjid="P1", aeseq=1, aedecod="HEADACHE", aestdtc="2014-01-05", aeendtc="2014-01-06",
          aesev="MILD", aeser="N", aeout="RECOVERED/RESOLVED", aerel="NONE", aeacn="NONE",
          aesdth="N", aeshosp="N", aeslife="N", aesdisab="N", aescong="N")


def failures(ae=(), **tables):
    con = duckdb.connect()
    data = {
        "ae": pd.DataFrame(list(ae) or [AE]),
        "dm": pd.DataFrame([dict(usubjid="P1", actarm="Placebo", dthfl="N", dthdtc="2099-01-01")]),
        "ds": pd.DataFrame([dict(usubjid="P1", dsseq=1, dsdecod="COMPLETED", dsterm="DONE")]),
        "ex": pd.DataFrame([dict(usubjid="P1", exseq=1, exdose=0.0, exstdtc="2014-01-01",
                                 exendtc="2014-02-01")]),
        **{k: pd.DataFrame(v) for k, v in tables.items()},
    }
    for name, df in data.items():
        con.register(f"{name}_df", df)
        con.execute(f"CREATE TABLE {name} AS SELECT * FROM {name}_df")
    summary, _ = run_rules(con)
    return set(summary.loc[summary["failed"] > 0, "rule_id"])


def test_clean_data_passes_every_rule():
    assert failures() == set()


@pytest.mark.parametrize("change, rule", [
    ({"aeshosp": "Y"}, "01"),
    ({"aeout": "FATAL"}, "02"),
    ({"usubjid": "P9"}, "03"),
    ({"aeendtc": "2014-01-01"}, "04"),
    ({"aestdtc": "2100-01-01", "aeendtc": "2100-01-02"}, "05"),
    ({"aestdtc": "2014-01"}, "06"),
    ({"aerel": None}, "07"),
    ({"aeendtc": None}, "09"),
    ({"aeacn": None}, "10"),
])
def test_each_mistake_is_caught(change, rule):
    # A valid second row keeps every column as text when the changed value is missing.
    other = {**AE, "aeseq": 2, "aedecod": "RASH"}
    assert failures([{**AE, **change}, other]) == {rule}


def test_duplicate_is_caught():
    assert failures([AE, {**AE, "aeseq": 2}]) == {"08"}


def test_exposure_rules():
    row = dict(usubjid="P1", exseq=1, exdose=54.0, exstdtc="2014-01-01", exendtc=None)
    assert failures(ex=[row, {**row, "exseq": 2, "exendtc": "2014-03-01"}]) == {"11", "12"}


def test_withdrawal_without_event():
    dm = [dict(usubjid=p, actarm="Placebo", dthfl="N", dthdtc="2099-01-01") for p in ("P1", "P2")]
    ds = [dict(usubjid="P2", dsseq=1, dsdecod="ADVERSE EVENT", dsterm="AE")]
    assert failures(dm=dm, ds=ds) == {"13"}


def test_every_rule_file_is_labelled():
    for path in RULES.glob("*.sql"):
        read_rule(path)


def test_tidy_fixes_sas_zero_and_blank_text():
    df = tidy(pd.DataFrame({"EXDOSE": [5.4e-79, 54.0], "EXENDTC": ["", "2014-01-01"]}))
    assert df["exdose"].tolist() == [0.0, 54.0]
    assert df["exendtc"].isna().tolist() == [True, False]
