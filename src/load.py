"""Download the CDISC pilot study files and load them into DuckDB."""
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlretrieve

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DB = DATA / "study.duckdb"
BASE = ("https://raw.githubusercontent.com/cdisc-org/sdtm-adam-pilot-project/HEAD/"
        "updated-pilot-submission-package/900172/m5/datasets/cdiscpilot01/tabulations/sdtm/")
TABLES = {
    "ae": "adverse events",
    "dm": "demographics (one row per participant)",
    "ds": "disposition (how each participant left the study)",
    "ex": "exposure (doses given)",
}


def download(url, path, tries=5):
    """Download a file, waiting and trying again if the site is busy."""
    for attempt in range(tries):
        try:
            urlretrieve(url, path)
            return
        except URLError:
            if attempt == tries - 1:
                raise
            time.sleep(5 * 2 ** attempt)


def tidy(df):
    """Make a SAS transport table safe to query."""
    df = df.copy()
    df.columns = df.columns.str.lower()
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            # pandas reads a SAS zero as about 5.4e-79, so placebo doses are not equal to 0.
            df[col] = df[col].mask(df[col].abs() < 1e-70, 0.0)
        else:
            # SAS stores missing text as an empty string. Use a real NULL instead.
            df[col] = df[col].astype("object").where(df[col].notna(), None)
            df[col] = df[col].map(lambda v: (v.strip() or None) if isinstance(v, str) else None)
    return df


def main():
    DATA.mkdir(exist_ok=True)
    with duckdb.connect(str(DB)) as con:
        for name, meaning in TABLES.items():
            path = DATA / f"{name}.xpt"
            if not path.exists():
                download(f"{BASE}{name}.xpt", path)
            df = tidy(pd.read_sas(path, format="xport", encoding="utf-8"))
            types = {c: "DOUBLE" if pd.api.types.is_numeric_dtype(df[c]) else "VARCHAR"
                     for c in df.columns}
            con.register("incoming", df)
            cols = ", ".join(f'CAST("{c}" AS {t}) AS "{c}"' for c, t in types.items())
            con.execute(f"CREATE OR REPLACE TABLE {name} AS SELECT {cols} FROM incoming")
            con.unregister("incoming")
            print(f"{name}: {len(df):>5,} rows  {meaning}")


if __name__ == "__main__":
    main()
