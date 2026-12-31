"""SETUP PULSE 3: journal-only forward log of the STOCK-1030 reading (PREREG.md definition, unchanged).

Appends one row per session to reading_log.csv (date, Ps, Pl, D, median20, call). It reads market bars (GET only) and
writes that one CSV: no orders, no config, no journal writes, not wired into trading or any workflow - run by hand:

    python research/setup_pulse_1231/shadow_log.py <code worktree> <scratch dir> [YYYY-MM-DD ...]   (default: today)

For each month touched it rebuilds that month's frames to date with fetch_build.py (warm-up 45 calendar days before
the month), computes the reading with sp3_reading.py's code, and takes the call from the previous 20 logged sessions.
Symbols: the lab list of the last stored 2-year history month. The study this log came from FAILED its bar
(RESULTS.md): the log is a record only and a DOWN / UP call must not be used to switch anything.
Educational only - not financial advice."""
import subprocess, sys
from datetime import date, timedelta
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
LOG = HERE / "reading_log.csv"


def main():
    code, scratch = sys.argv[1], Path(sys.argv[2])
    want = sorted(sys.argv[3:] or [date.today().isoformat()])
    log = pd.read_csv(LOG, dtype={"date": str}).set_index("date")
    sys.path.insert(0, str(HERE))
    import sp3_reading as RD
    for month in sorted({d[:7] for d in want}):
        first = date.fromisoformat(month + "-01")
        end = (first + timedelta(days=32)).replace(day=1)
        out = scratch / month
        syms = out / "syms.txt"
        out.mkdir(parents=True, exist_ok=True)
        if not syms.exists():
            import glob
            src = sorted(glob.glob(str(Path(code) / "research/history2y/data/frames/month=*")))[-1]
            s = pd.concat(pd.read_parquet(f, columns=["symbol"]) for f in glob.glob(src + "/*.parquet"))["symbol"].astype(str)
            syms.write_text("\n".join(sorted(set(s))))
        subprocess.run([sys.executable, str(HERE / "fetch_build.py"), code, str(out), str(syms),
                        (first - timedelta(days=45)).isoformat(), end.isoformat(), first.isoformat()], check=True)
        import glob
        fr = pd.concat(pd.read_parquet(f) for f in glob.glob(str(out / "parts" / "*.parquet")))
        fr["date"] = pd.to_datetime(fr["date"].astype(str)).dt.date
        (out / "data" / "frames" / f"month={month}").mkdir(parents=True, exist_ok=True)
        fr.to_parquet(out / "data" / "frames" / f"month={month}" / "part-000.parquet")
        ctx = out / "data" / "context" / f"month={month}.parquet"          # context columns are not used by STOCK-1030
        ctx.parent.mkdir(exist_ok=True)
        pd.DataFrame({"date": pd.Series([], dtype="object"), "tod": pd.Series([], dtype="int64"),
                      **{k: pd.Series([], dtype="float64") for k in ("spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap")}}).to_parquet(ctx)
        r = RD.readings(code, str(out / "data"), [month])
        r.index = pd.to_datetime(r.index.astype(str), format="%Y%m%d").strftime("%Y-%m-%d")
        for d in want:
            if d[:7] != month or d not in r.index or d in log.index:
                continue
            prev = log.loc[log.index < d, "D"].tail(20)
            med = float(prev.median()) if len(prev) == 20 else np.nan
            D = float(r.at[d, "D"])
            log.loc[d] = [r.at[d, "Ps"], r.at[d, "Pl"], D, med, "" if np.isnan(med) else ("DOWN" if D > med else "UP")]
            print(d, log.loc[d].to_dict())
    log.sort_index().round(6).to_csv(LOG)


if __name__ == "__main__":
    main()
