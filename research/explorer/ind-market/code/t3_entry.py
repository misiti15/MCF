"""I11 / T3 Live, step 2 (BLIND): the market readings at entry for every closed Live trade (run kind "paper"), Graveyard included as its own account.
This script never reads R, P/L, exit or price columns of the journals: the SQL selects ids, setup, side, date, symbol and signal time only.
usage: MCF_ROOT=/home/user/mcf-code python t3_entry.py JOURNALS BARS1 SCRATCH       env END=YYYY-MM-DD (default 2026-12-31)
Reading = the market-wide reading at the last 1-min bar COMPLETE at the signal time (mkt_entry.py: build.py's own market_minute()); the Compass = its latest 15-min mark closed by then.
Market-wide readings need only SPY / QQQ / IWM and Hunch's 200 names (breadth vote), so a traded symbol outside the 200 loses nothing.
writes SCRATCH/t3_entry.parquet (account, id, setup, side, date, symbol, sig, minute k, the 6 readings unsigned) and t3_entry_coverage.csv. Educational only - not financial advice."""
import glob, os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import mkt_entry as E  # noqa: E402
A = "2026-10-06"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices

if __name__ == "__main__":
    J, B1, SC = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]); SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-31"); P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); out = int((~t.date.between(A, end)).sum()); t = t[t.date.between(A, end)].reset_index(drop=True)
    t["side"] = t.side.map({"long": 1, "short": -1, "buy": 1, "sell": -1, 1: 1, -1: -1}).astype(int) if t.side.dtype == object else t.side.astype(int)
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | outside {A}..{end}: {out} | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    days = sorted(t.date.unique()); G, gd = E.grid(B1, days); di = {d: i for i, d in enumerate(gd)}; print("grid sessions", len(gd), "| names with bars per session: min", int(G["n_names"].min()), "max", int(G["n_names"].max()))
    t["k"] = -1
    for r in E.READ: t[r] = np.nan
    for d, g in t.groupby("date"):
        k = E.minute_at(g.sig.dt.tz_convert("UTC").dt.tz_localize(None).to_numpy(dtype="datetime64[ns]"), d); a = E.at(G, di, d, k); t.loc[g.index, "k"] = k
        for r in E.READ: t.loc[g.index, r] = a[r]
    t["before_0951"] = t.k < 20; t = t.drop(columns="signal_time"); t.to_parquet(SC / "t3_entry.parquet", index=False); t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live")
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbols=g.symbol.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, signal_before_0951=int(g.before_0951.sum()), signal_after_1600=int((g.k >= 390).sum()),
        **{f"no_{r}": int(g[r].isna().sum()) for r in E.READ}, distinct_minutes=g.groupby(["date", "k"]).ngroups, distinct_date_5min_side=g.groupby(["date", g.sig.dt.floor("5min"), "side"]).ngroups, long_share=float((g.side == 1).mean()))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print(t[E.READ].describe(percentiles=[.01, .5, .99]).round(4).T.to_string())
    print("signal second within its 5-min bar:", (t.sig.dt.minute % 5 * 60 + t.sig.dt.second).describe(percentiles=[.5, .9, .99]).round(0).to_dict()); print("signal minute k:", t.k.describe(percentiles=[.01, .5, .99]).round(0).to_dict())
