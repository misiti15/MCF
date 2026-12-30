"""I5 / T3 Live, step 2 (BLIND): the relative-strength readings at entry for every closed Live trade (run kind "paper"), Graveyard included as its own account.
This script never reads R, P/L, exit or price columns of the journals: the SQL below selects ids, setup, side, date, symbol and signal time only.
usage: t3_entry.py JOURNALS LIVE1 BARS1|none SCRATCH       env END=YYYY-MM-DD (last COMPLETE session; later trades are dropped and counted), ONLY=YYYY-MM-DD[,..] (dry run on these days)
  JOURNALS  *.db (the 9 testing accounts) and graveyard/*.db            LIVE1  <date>.parquet from fetch_live.py (1-min SIP bars, traded symbols + SPY + QQQ)
  BARS1     the 200 Hunch names' 1-min bars (code/fetch.py layout), for the universe median of rs_open_univ; "none" = that reading stays missing
writes SCRATCH/t3_entry.parquet (one row per trade: account, id, setup, side, date, symbol, sig, 5 readings unsigned, legs, flags) and SCRATCH/t3_univ_median.parquet.
Definitions: rs_entry.py (PREREG.md T3). Educational only - not financial advice."""
import glob, os, sqlite3, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent)); import rs_entry as E  # noqa: E402
A = "2026-10-06"
NAME = {"mcf-data": "Testing H", "mcf-data-testing": "Testing G", "mcf-data-testing2": "Testing A", "mcf-data-explore1": "Testing B", "mcf-data-livelab": "Testing C", "mcf-data-testingd": "Testing D", "mcf-data-testinge": "Testing E",
        "mcf-data-testingf": "Testing F", "mcf-data-gen": "Setup Generator", "mcf-data-graveyard": "Graveyard"}
SQL = "select t.id, t.symbol, t.strategy as setup, t.side, t.date, t.signal_time from trades t join runs r on r.id = t.run_id where r.kind = 'paper' and t.exit_time is not null"    # no R, no P/L, no prices


def trades(J, end, only=None):
    P = []
    for f in sorted(glob.glob(str(J / "*.db")) + glob.glob(str(J / "graveyard" / "*.db"))):
        c = sqlite3.connect(f"file:{f}?mode=ro", uri=True); q = pd.read_sql(SQL, c); c.close(); q.insert(0, "account", NAME[Path(f).stem]); P.append(q)
    t = pd.concat(P, ignore_index=True); t["date"] = t.date.str[:10]; n = len(t); late = int((t.date > end).sum()); t = t[t.date.between(A, end)]
    if only: t = t[t.date.isin(only)]
    t["sig"] = pd.to_datetime(t.signal_time, utc=True, format="mixed"); print(f"closed Live trades {n} | after END={end}: {late} dropped | kept {len(t)} ({(t.account == 'Graveyard').sum()} Graveyard), sessions {t.date.nunique()}, no signal time {int(t.sig.isna().sum())}")
    return t.drop(columns="signal_time").reset_index(drop=True)


def main():
    J, L1, B1, SC = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]); SC.mkdir(parents=True, exist_ok=True); end = os.environ.get("END", "2026-12-29"); only = [x for x in os.environ.get("ONLY", "").split(",") if x]
    t = trades(J, end, only); dates = sorted(t.date.unique()); U = None
    if B1 != "none":
        root = os.environ.get("MCF_ROOT", "/home/user/MCF"); hs = [x for x in (l.split("#")[0].strip() for l in open(f"{root}/research/hunch/universe200.txt")) if x]
        U = E.univ_table(B1, dates, hs); U.to_parquet(SC / "t3_univ_median.parquet", index=False); U = {d: g.medfo.to_numpy() for d, g in U.groupby("date")}
        print("universe median built:", len(U), "sessions; sessions with no bars1 rows:", sum(1 for d in dates if not np.isfinite(U[d]).any()))
    F, nofile = [], []
    for d, g in t.groupby("date"):
        f = L1 / f"{d}.parquet"
        if not f.exists(): nofile.append(d); continue
        b = pd.read_parquet(f, columns=["symbol", "t", "o", "c"]); b = b[b.symbol.isin(set(g.symbol) | {"SPY", "QQQ"})]; by = {s: E.legs(x.t, x.o.to_numpy(), x.c.to_numpy(), d) for s, x in b.groupby("symbol")}
        for s, u in g.groupby("symbol"):
            q = E.ns(u.sig); own, spy, qqq = (E.at(by.get(k), q) for k in (s, "SPY", "QQQ")); m = E.clock_min(q, d)
            med = np.where((m >= 0) & (m < 390), U[d][np.clip(m, 0, 389)], np.nan) if U is not None and d in U else None
            x = E.combine(own, spy, qqq, med); x.index = u.index
            for k in E.LEG: x[k] = own[k].to_numpy(); x["spy_" + k] = spy[k].to_numpy()
            x["qqq_own950"] = qqq.own950.to_numpy(); x["stale_s"] = own.stale_s.to_numpy(); x["spy_stale_s"] = spy.stale_s.to_numpy(); x["nbars"] = own.nbars.to_numpy(); x["before_0951"] = q < E.day0(d) + 21 * E.M1
            x["no_anchor"] = ~x.before_0951 & (own.nbars.to_numpy() > 0) & ~np.isfinite(own.own950.to_numpy()); F.append(x)
    t = t.join(pd.concat(F)) if F else t; t["sig"] = t.sig.dt.tz_convert("UTC"); t.to_parquet(SC / "t3_entry.parquet", index=False)
    if not F: print("no bar files found:", nofile); return
    # coverage: readings only, nothing about outcomes
    t["pool"] = np.where(t.account == "Graveyard", "Live Graveyard", "Live")
    c = t.groupby("pool").apply(lambda g: pd.Series(dict(trades=len(g), sessions=g.date.nunique(), symbol_days=g.groupby(["symbol", "date"]).ngroups, no_bar_file=int(g.date.isin(nofile).sum()), no_bars_by_signal=int((~(g.nbars > 0)).sum()),
        signal_before_0951=int(g.before_0951.fillna(False).sum()), no_0950_anchor=int(g.no_anchor.fillna(False).sum()), **{f"no_{k}": int(g[k].isna().sum()) for k in E.READ},
        stale_median_s=g.stale_s.median(), stale_p99_s=g.stale_s.quantile(.99), share_last_close_older_3min=float((g.stale_s > 180).mean()))))
    c.T.to_csv(SC / "t3_entry_coverage.csv"); pd.set_option("display.width", 220); print(c.T.round(3).to_string()); print("days without a bar file:", nofile); print(t[E.READ].describe(percentiles=[.01, .5, .99]).round(4).T.to_string())
    print("signal second within its 5-min bar:", (t.sig.dt.minute % 5 * 60 + t.sig.dt.second).describe(percentiles=[.5, .9, .99]).round(0).to_dict())


if __name__ == "__main__": main()
