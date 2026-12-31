"""SETUP PULSE 3: the STOCK-1030 reading per session (PREREG.md), reusing Setup Pulse 2's extractor unchanged.

Usage: sp3_reading.py <code worktree> <data dir with frames/month=YYYY-MM + context> <out csv> [months...]
The data dir is a history2y-shaped directory (stored 2-year history frames; for 2026-12 the stored 12-01..12-03 rows
plus sessions rebuilt with the same pipeline, see fetch_build.py). Never reads the locked block (months default to
2026-09..2026-12; build_month refuses locked months). Readings only - no outcome column is written.
Educational only - not financial advice. Research only: not wired into trading or workflows."""
import sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "setup_pulse_1230"))
import sp2_extract as X  # noqa: E402

T = 1030


def readings(code_root: str, data_dir: str, months) -> pd.DataFrame:
    sys.path.insert(0, code_root)
    from mcf.research.arena import data as AD
    AD._lib().DATA = Path(data_dir)
    S = X.load_setups(code_root)
    side = {k: s["side"] for k, s in enumerate(S)}
    out = []
    for m in months:
        d = X.month_job((m, code_root))
        d = d[(d["T"] == T) & (d["st_nf"] >= 0)]
        d = d.assign(rate=d["st_nf"] / d["elig"], side=d["k"].map(side))
        out.append(d.groupby(["date", "side"])["rate"].mean().unstack())
    P = pd.concat(out).sort_index()
    df = pd.DataFrame({"Ps": P["short"], "Pl": P["long"], "D": P["short"] - P["long"]})
    med = df["D"].shift(1).rolling(20, min_periods=20).median()
    df["median20"] = med
    df["call"] = np.where(med.isna(), "", np.where(df["D"] > med, "DOWN", "UP"))
    return df


if __name__ == "__main__":
    months = sys.argv[4:] or ["2026-09", "2026-10", "2026-11", "2026-12"]
    df = readings(sys.argv[1], sys.argv[2], months)
    df.round(6).to_csv(sys.argv[3])
    print(df.tail(25).to_string())
