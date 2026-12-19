"""UP1218-GEN step 0: the generator's existing-setup overlap keys (screen.existing_keys, unchanged) on the GATED sessions of
the sample months, computed alone to keep memory low (frames filtered to gated dates at read; indicators are per
symbol-day, so unaffected). Educational only - not financial advice."""
import datetime as dt
import json
import sys

import os  # noqa: E402
S = os.environ.get("UP1218_SCRATCH", "<scratch>/up1218")
sys.path.insert(0, S + "/work/gen")
import run_gen as RG  # noqa: E402
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
from mcf.research.generator import screen as SC

MONTHS = ("2025-06", "2025-07", "2025-12", "2026-03")
GD = sorted(d for d in RG.GATED if d[:7] in MONTHS)
_orig = RG.lib.load_month


def load_gated(month, columns=None, context=False):
    p = RG.lib.DATA / "frames" / f"month={month}"
    dd = [dt.date.fromisoformat(d) for d in GD if d[:7] == month]
    t = ds.dataset(str(p), format="parquet").to_table(columns=columns, filter=ds.field("date").isin(dd))
    df = t.to_pandas()
    df["date"] = pd.to_datetime(df["date"]).dt.date
    if context:
        df = df.merge(RG.lib.load_context(month), on=["date", "tod"], how="left")
    return df.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)


RG.lib.load_month = load_gated


class LP:   # the fields existing_keys reads from a Panel
    pass


def main():
    rows = []
    for m in MONTHS:
        f = load_gated(m, columns=["symbol", "date", "tod"])[["symbol", "date"]].drop_duplicates()
        rows.append(f)
    f = pd.concat(rows).reset_index(drop=True)
    P = LP()
    P.sym_names = np.array(sorted(f["symbol"].astype(str).unique()), dtype=object)
    P.sym_codes = pd.Index(P.sym_names).get_indexer(f["symbol"].astype(str))
    P.days = np.array(sorted(f["date"].astype(str).unique()), dtype=object)
    P.day = pd.Index(P.days).get_indexer(f["date"].astype(str))
    P.sd = np.arange(len(f), dtype=np.int64)
    ex, skipped = SC.existing_keys(P, MONTHS)
    out = {k: [[str(P.sym_names[P.sym_codes[i]]), str(P.days[P.day[i]])] for i in v] for k, v in ex.items()}
    json.dump({"months": MONTHS, "gated_days": GD, "existing": out, "not_checked": skipped},
              open(S + "/work/gen/existing_keys.json", "w"))
    print(len(out), "lab setups;", sum(len(v) > 0 for v in out.values()), "with hits;", len(skipped), "not checked")


if __name__ == "__main__":
    main()
