"""REWORK-1205 ADD1: SQZR2 crowded day-2 fade short on bench frames (PREREG_ADD1.md). Engine: round-4 r4lib.outcomes
(frame t1s1 labels, LIVE-L / LR8 costs + borrow). FINRA SVR from research-data finra_shvol_<year>.parquet (open block only).
    python sqzr2_run.py WIN FINRA_DIR OUTDIR      WIN = T3 | T2
Educational only - not financial advice."""
import glob, os, re, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "research/pyramid_1124/round4_1204"))
import r4lib as L4  # noqa: E402

BC = Path(os.environ.get("BENCH", "/tmp/claude-0/s/804116598332/scratchpad/bench_cache"))
WIN = {"T3": ("t3", "2021-01-04", "2022-12-30"), "T2": ("t2", "2023-01-03", "2024-09-13")}
LOCK = ("2024-11-01", "2025-02-28")
CFGS = [(j, c) for j in (0.10, 0.15) for c in (0.10, 0.20)]
ETP = re.compile(r"ETF|ETN|Fund|Trust|ProShares|Direxion|GraniteShares|Tradr|Defiance|T-Rex|Leverage|2X|3X|Bull|Bear|iShares|SPDR|Invesco|Vanguard|Daily|Index", re.I)


def main():
    w, fdir, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    sub, lo, hi = WIN[w]
    U = pd.read_csv(ROOT / "data/universe.csv", usecols=["symbol", "name"])
    stocks = set(U[~U.name.fillna("").str.contains(ETP)].symbol.astype(str))
    D = pd.read_parquet(BC / sub / "data/daily.parquet"); D["date"] = D.date.astype(str); D = D.sort_values(["symbol", "date"])
    D["j1"] = D.groupby("symbol").close.pct_change().groupby(D.symbol).shift(1)
    D["prev"] = D.groupby("symbol").date.shift(1)
    J1 = D.set_index(["symbol", "date"])[["j1", "prev"]]
    yrs = range(int(lo[:4]) - 1, int(hi[:4]) + 1)
    Fv = pd.concat([pd.read_parquet(fdir / f"finra_{y}.parquet") for y in yrs if (fdir / f"finra_{y}.parquet").exists()])
    Fv["date"] = Fv.date.dt.strftime("%Y-%m-%d")
    assert not ((Fv.date >= LOCK[0]) & (Fv.date <= LOCK[1])).any()
    Fv = Fv[Fv.totalvolume >= 1e5].copy()
    Fv["svr"] = Fv.shortvolume / Fv.totalvolume
    Fv["pct"] = Fv.groupby("date").svr.rank(pct=True)
    P = Fv.set_index(["symbol", "date"]).pct
    cols = ["symbol", "date", "tod", "close", "fromOpen", "vwapDistPct", "atr_d", "adv20", "r_short_t1s1", "win_short_t1s1"]
    rows = []
    for mdir in sorted((BC / sub / "data/frames").glob("month=*")):
        m = mdir.name.split("=")[1]
        if not (lo[:7] <= m <= hi[:7]) or m in ("2024-11", "2024-12", "2025-01", "2025-02"):
            continue
        f = pd.concat([pd.read_parquet(p, columns=cols) for p in sorted(mdir.glob("*.parquet"))], ignore_index=True)
        f["date"] = f.date.astype(str); f["symbol"] = f.symbol.astype(str)
        f = f[(f.date >= lo) & (f.date <= hi)]
        spy = f[f.symbol == "SPY"].set_index(["date", "tod"]).fromOpen
        e = f[f.symbol.isin(stocks) & (f.adv20 >= 95e6) & (f.close >= 5) & (f.tod >= 950) & (f.tod <= 1100)].copy()
        idx = pd.MultiIndex.from_arrays([e.symbol, e.date])
        jj = J1.reindex(idx)
        e["j1"] = jj.j1.to_numpy(); e["prev"] = jj.prev.to_numpy()
        e = e[e.j1 >= 0.10]
        if not len(e):
            continue
        e["pct"] = P.reindex(pd.MultiIndex.from_arrays([e.symbol, e.prev.astype(str)])).to_numpy()
        e["spy_fo"] = spy.reindex(pd.MultiIndex.from_arrays([e.date, e.tod])).to_numpy()
        conf = (e.fromOpen < 0) & (e.vwapDistPct < 0) & (e.spy_fo <= 0.5)
        e = e[conf].sort_values(["symbol", "date", "tod"]).drop_duplicates(["symbol", "date"])
        rows.append(e)
    E = pd.concat(rows, ignore_index=True)
    assert not ((E.date >= LOCK[0]) & (E.date <= LOCK[1])).any()
    E = E[np.isfinite(E.r_short_t1s1.astype(float)) & (E.atr_d > 0)]
    E = E[L4.etb_ok(E.symbol)]
    g, kind, net, net8 = L4.outcomes(E, "t1s1", -1)
    E["gross"], E["kind"], E["livel"], E["lr8"] = g, kind, net, net8
    T = []
    for j, c in CFGS:
        x = E[(E.j1 >= j) & (E.pct >= 1 - c)].copy(); x["cfg"] = f"S2-J{int(j*100)}-C{int(c*100)}"; T.append(x)
    T = pd.concat(T, ignore_index=True)
    T.drop(columns=["prev"]).to_parquet(out / f"sqzr2_{w}.parquet")
    print(w, T.groupby("cfg").size().to_dict(), "| base J>=10% T1 rows without crowding:", len(E))


if __name__ == "__main__":
    main()
