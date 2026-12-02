"""Round 5: one table of bench trades (FIT / CHECK / T2) with LIVE-L net R and the point-in-time gate features.

Gate features (all known at the signal bar's close; prior days only for daily ones):
  atrp       daily ATR / price, %                         (frame atr_d, close)
  ret5s      side x (5-day return rank - 0.5)              (closes d-6..d-1, cross-sectional pct rank per date)
  orw        opening-range width / daily ATR               (range 09:30-10:00; for a signal before 10:00 the range so far)
  gaps       side x (gap rank - 0.5)                       (gap at the open, rank over the universe that day)
  secs       side x sector ETF 30-minute return, %         (sector map from FIT daily residual returns, sectormap below)
  spys       side x SPY % from open                        (lab context spy_fo)
  vwaps      side x sign-mean of SPY and QQQ VWAP distance (SPY frame vwapDistPct, context qqq_vwap)
  vxxs       side x VXX 30-minute return, %                (a rising VXX is risk-off)
  brs        side x (breadth - 0.5)                        (lab context breadth)
  form_r     the setup's mean net R per trade over the prior 20 sessions (NaN if < 5 trades), prior days only
  form_n     the setup's trades over the prior 20 sessions / 20
  + side, tod, family (one-hot in the models)
Costs: LIVE-L (research/primshorts_1126/cells_live.json via round4/common.livel), kind 1 = stop exit, else market.
    python assemble.py <r5 scratch>  -> <scratch>/all.parquet
Educational only - not financial advice."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import importlib.util  # noqa: E402
import bench  # noqa: E402
_spec = importlib.util.spec_from_file_location("r4common", HERE.parent / "round4" / "common.py")
r4 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(r4)
livel, no_locked = r4.livel, r4.no_locked

FIT_M = ["2024-10", "2025-03", "2025-04", "2025-05", "2025-06", "2025-07", "2025-08", "2025-09"]
FEATS = ["atrp", "ret5s", "orw", "gaps", "secs", "spys", "vwaps", "vxxs", "brs", "form_r", "form_n"]


def split_of(d):
    s = pd.Series(d).astype(str)
    m = s.str[:7]
    return np.where(s <= "2024-09-30", "T2", np.where(m.isin(FIT_M), "FIT", "CHECK"))


def sectormap(daily_fit: pd.DataFrame) -> dict:
    """symbol -> sector ETF: highest correlation of daily residual (vs SPY, beta-adjusted) returns over FIT only."""
    px = daily_fit.pivot(index="date", columns="symbol", values="close").sort_index()
    r = px.pct_change(fill_method=None)
    spy = r["SPY"]
    def resid(s):
        ok = s.notna() & spy.notna()
        if ok.sum() < 60:
            return None
        b = np.cov(s[ok], spy[ok])[0, 1] / spy[ok].var()
        return (s - b * spy).where(ok)
    E = {e: resid(r[e]) for e in bench.SECTORS if e in r}
    out = {}
    for s in r.columns:
        rs = resid(r[s])
        if rs is None:
            continue
        cs = {e: rs.corr(v) for e, v in E.items() if v is not None}
        out[s] = max(cs, key=lambda k: -9 if np.isnan(cs[k]) else cs[k])
    return out


def ret5_rank(daily: pd.DataFrame) -> pd.DataFrame:
    d = daily.sort_values(["symbol", "date"]).copy()
    d["date"] = pd.to_datetime(d["date"])
    g = d.groupby("symbol")
    c1, c6, d6 = g.close.shift(1), g.close.shift(6), g.date.shift(6)
    d["ret5"] = np.where((d.date - d6).dt.days <= 12, c1 / c6 - 1, np.nan)   # no window across the locked gap
    d["ret5_rank"] = d.groupby("date").ret5.rank(pct=True)
    d["date"] = d.date.dt.date
    return d[["symbol", "date", "ret5_rank"]]


def form(t: pd.DataFrame, sessions) -> pd.DataFrame:
    """Per setup x session: prior-20-session mean net R (>= 5 trades) and count / 20, from trades with date < session."""
    cal = pd.Index(sorted(sessions))
    rows = []
    for s, g in t.groupby("setup"):
        d = g.groupby("date").net.agg(["sum", "count"]).reindex(cal, fill_value=0)
        sm = d["sum"].rolling(20, min_periods=1).sum().shift(1); n = d["count"].rolling(20, min_periods=1).sum().shift(1)
        rows.append(pd.DataFrame({"setup": s, "date": cal, "form_r": np.where(n >= 5, sm / n.replace(0, np.nan), np.nan),
                                  "form_n": n / 20}))
    return pd.concat(rows)


def main(S: Path):
    import lib  # via bench path setup
    inv = pd.read_csv(HERE / "out" / "inventory.csv")
    A = pd.concat([pd.read_parquet(p) for p in sorted((S / "tr").glob("tr_*.parquet"))], ignore_index=True)
    T = sorted((S / "t2").glob("t2_tr_*.parquet"))
    if T:
        A = pd.concat([A, *[pd.read_parquet(p) for p in T]], ignore_index=True)
    A["date"] = pd.to_datetime(A["date"]).dt.date
    no_locked(A["date"].unique())
    A["split"] = split_of(A.date)
    A = A.merge(inv[["setup", "family", "active", "account"]], on="setup", how="left")
    A["cost"] = livel(A.entry.to_numpy(float), A.w_bps.to_numpy(float), (A.kind == 1).astype(int).to_numpy())
    A["net"] = A.gross - A.cost
    # daily tables: open history (lib.daily drops the locked block) + T2 (5-minute bars)
    d1 = lib.daily()[["symbol", "date", "open", "close"]]
    d2 = pd.read_parquet(S / "t2" / "t2_daily.parquet").rename(columns={"open_d": "open", "close_d": "close"})[["symbol", "date", "open", "close"]] \
        if (S / "t2" / "t2_daily.parquet").exists() else d1.iloc[:0]
    d2["date"] = pd.to_datetime(d2["date"]).dt.date
    d2 = d2[pd.Series(d2.date).astype(str).between("2022-10-01", "2024-09-13").to_numpy()]
    D = pd.concat([d2, d1], ignore_index=True)
    no_locked(D.date.unique())
    A = A.merge(ret5_rank(D), on=["symbol", "date"], how="left")
    fitd = d1[pd.Series(split_of(d1.date)).eq("FIT").to_numpy()]
    smap = sectormap(fitd)
    pd.Series(smap, name="etf").rename_axis("symbol").to_csv(HERE / "out" / "sectormap.csv")
    spy = D[D.symbol == "SPY"].assign(spy_oc=lambda x: (x.close / x.open - 1) * 100)[["date", "spy_oc"]]
    A = A.merge(spy, on="date", how="left")
    # features
    s = A.side.to_numpy(float)
    A["atrp"] = A.atr_d / A.close * 100
    A["ret5s"] = s * (A.ret5_rank - 0.5)
    A["gaps"] = s * (A.gap_rank - 0.5)
    etf = A.symbol.map(smap)
    sec = np.full(len(A), np.nan)
    for e in bench.SECTORS:
        m = (etf == e).to_numpy()
        if f"{e}_r30" in A:
            sec[m] = A.loc[m, f"{e}_r30"].to_numpy(float)
    sec = np.where(np.isnan(sec), A.get("SPY_r30", np.nan), sec)          # ETFs themselves / unmapped: SPY
    A["secs"] = s * sec
    A["spys"] = s * A.spy_fo
    A["vwaps"] = s * (np.sign(A.spy_vwap.fillna(0)) + np.sign(A.qqq_vwap.fillna(0))) / 2
    A["vxxs"] = s * A.VXX_r30
    A["brs"] = s * (A.breadth - 0.5)
    F = []
    for sp, g in A.groupby("split"):
        F.append(form(g, g.date.unique()).assign(split=sp))
    A = A.merge(pd.concat(F), on=["split", "setup", "date"], how="left")
    keep = ["split", "setup", "family", "active", "account", "side", "geom", "symbol", "date", "tod", "xtod", "kind", "entry",
            "w_bps", "gross", "cost", "net", "spy_oc", *FEATS, "vwapDistPct", "volumeRatio", "rng_atr", "heat", "r30_own"]
    A = A.reindex(columns=keep).sort_values(["date", "tod", "setup", "symbol"], kind="mergesort").reset_index(drop=True)
    A.to_parquet(S / "all.parquet")
    print(A.groupby("split").size())          # outcomes of CHECK / T2 are not printed before the PREREG commit
    print(A[A.split == "FIT"].groupby("active").agg(n=("net", "size"), days=("date", "nunique"), gross=("gross", "mean"),
                                             cost=("cost", "mean"), net=("net", "mean")))
    print(A[FEATS].isna().mean().round(3).to_dict())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
