"""OV-07 features + scoring (PREREG.md). Educational only - not financial advice.
Engine label: 2-year backtest-type history (Alpaca OPRA daily option bars + harness 1-minute stock caches), trades scored
with the swarm_1207 harness stock_r (09:50 entry, 1-ATR stop, exit 15:55, LR8 costs)."""
import glob, json, os, sys
import numpy as np, pandas as pd
R = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/wt_ov_NEWDATA/research"
sys.path.insert(0, f"{R}/swarm_1207/harness"); sys.path.insert(0, f"{R}/overnight_1207/OV-08")
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/opt/data_od")
import swarmlib as S
from ovstats import summ
from optdata import implied_vol

D, OUT = sys.argv[1], sys.argv[2]
raw = pd.read_parquet(f"{D}/opt/raw_daily.parquet")
spot = raw.set_index(["sym", "date"]).c
rows = []
for f in glob.glob(f"{D}/opt/o_*.parquet"):
    u, e = os.path.basename(f)[2:-8].rsplit("_", 1)
    x = pd.read_parquet(f)
    if not len(x):
        continue
    x["u"] = u; x["E"] = pd.Timestamp(e)
    x["cp"] = x.occ.str[len(u) + 6]; x["K"] = x.occ.str[-8:].astype(int) / 1000
    rows.append(x)
O = pd.concat(rows, ignore_index=True)
O = O[O.date.apply(lambda d: not ("2024-11-01" <= d <= "2025-02-28"))]
O["dte"] = (O.E - pd.to_datetime(O.date)).dt.days
O = O[O.dte >= 0]
vol = O.pivot_table(index=["u", "date"], columns="cp", values="v", aggfunc="sum").fillna(0).reset_index()
vol.columns.name = None
# ATM IV: nearest expiry with 5..14 DTE, strike nearest the raw close, mean of call and put IV (non-synchronous closes)
O["S"] = [spot.get((u, d), np.nan) for u, d in zip(O.u, O.date)]
A = O[(O.dte >= 3) & (O.dte <= 21) & O.S.notna()].copy()
A["kd"] = (A.K - A.S).abs()
A = A.sort_values("kd").groupby(["u", "date", "E", "cp"]).head(1)
A["iv"] = [implied_vol(p, s, k, max(t, 0.5) / 365, call=(c == "C")) for p, s, k, t, c in zip(A.c, A.S, A.K, A.dte, A.cp)]
iv = A.groupby(["u", "date", "E"]).agg(iv=("iv", "mean"), dte=("dte", "first"), n=("iv", "count")).reset_index()
iv = iv[(iv.n == 2) & iv.iv.between(0.03, 4)]
F = vol.sort_values(["u", "date"]).copy()
F["seg"] = F.groupby("u").date.transform(lambda s: (pd.to_datetime(s).diff().dt.days > 7).cumsum())
F["lcp"] = np.log((F.C + 1) / (F.P + 1)); F["ltot"] = np.log(F.C + F.P + 1)
g = F.groupby(["u", "seg"])
F["cpz_raw"] = F.lcp - g.lcp.transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
F["uvol_raw"] = F.ltot - g.ltot.transform(lambda s: np.log(np.exp(s.shift(1)).rolling(20, min_periods=10).mean()))
# dIV on D-1: same expiry as chosen for D-1 (nearest with dte 5..14), D-1 vs previous session
ivc = iv[(iv.dte >= 5) & (iv.dte <= 14)].sort_values("dte").groupby(["u", "date"]).head(1)[["u", "date", "E", "iv"]]
F["prev_date"] = g.date.shift(1)
m = F[["u", "date", "prev_date"]].merge(ivc, on=["u", "date"], how="left")
m = m.merge(iv[["u", "date", "E", "iv"]].rename(columns={"date": "prev_date", "iv": "iv_prev"}), on=["u", "prev_date", "E"], how="left")
F["div_raw"] = (m.iv - m.iv_prev).values * 100
F["atm_iv"] = m.iv.values
# shift: features from D-1 apply to day D (next session in the same segment)
for c in ("cpz", "uvol", "div"):
    F[c] = g[f"{c}_raw"].shift(0)
F["D"] = g.date.shift(-1)
X = F[F.D.notna()][["u", "D", "cpz", "uvol", "div", "C", "P", "atm_iv"]].rename(columns={"u": "symbol", "D": "date"})
T = pd.read_parquet(f"{D}/tgt_opt94.parquet")
ev = X.merge(T, on=["symbol", "date"], how="inner")
ev = ev[(ev.date >= "2024-03-01")]
S.no_locked(ev.date)
ev["split"] = np.where(ev.date <= "2025-09-30", "TRAIN", "TEST")
ev["r_long"] = S.stock_r(ev, 1, "rod"); ev["r_short"] = S.stock_r(ev, -1, "rod")
ev["absmove"] = ev.f_rod_atr.abs()
ev["combo"] = ev.groupby("date").cpz.transform(lambda s: (s - s.mean()) / s.std()) + ev.groupby("date")["div"].transform(lambda s: (s - s.mean()) / s.std())
ev.to_parquet(f"{D}/ov07_events.parquet")

def quint(x, f):
    q = x.groupby("date")[f].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False) if s.notna().sum() >= 20 else pd.Series(np.nan, index=s.index))
    return q

res = {"coverage": {"names": int(ev.symbol.nunique()), "events": {k: int((ev.split == k).sum()) for k in ("TRAIN", "TEST")},
                    "days": {k: int(ev[ev.split == k].date.nunique()) for k in ("TRAIN", "TEST")},
                    "feature_nonnull": {c: round(float(ev[c].notna().mean()), 3) for c in ("cpz", "uvol", "div")}},
       "configs": [], "baselines": {}, "size_check": {}}
rng = np.random.default_rng(7)
cfgs = [("C1_cpz", "cpz", None), ("C2_uvol", "uvol", None), ("C3_div", "div", None), ("C4_cpz_if_uvol_top3", "cpz", "uvol"), ("C5_combo", "combo", None)]
for name, f, cond in cfgs:
    x = ev[ev[f].notna()].copy()
    if cond:
        t3 = x.groupby("date")[cond].transform(lambda s: s.rank(pct=True))
        x = x[t3 > 2 / 3]
        x["q"] = x.groupby("date")[f].transform(lambda s: pd.qcut(s.rank(method="first"), 5, labels=False) if s.notna().sum() >= 10 else pd.Series(np.nan, index=s.index))
    else:
        x["q"] = quint(x, f)
    x = x[x.q.isin([0, 4])]
    tr = x[x.split == "TRAIN"]
    spread = tr[tr.q == 4].groupby("date").f_rod_atr.mean().sub(tr[tr.q == 0].groupby("date").f_rod_atr.mean()).dropna()
    d = 1 if spread.mean() > 0 else -1
    x["r"] = np.where((x.q == 4) == (d > 0), x.r_long, x.r_short)
    x["r_rand"] = np.where(rng.random(len(x)) < 0.5, x.r_long, x.r_short)
    rec = {"config": name, "feature": f, "direction": "long top / short bottom" if d > 0 else "short top / long bottom",
           "train_spread_atr": round(float(spread.mean()), 4), "train_spread_t": round(float(spread.mean() / spread.std() * np.sqrt(len(spread))), 2)}
    for k in ("TRAIN", "TEST"):
        y = x[x.split == k]
        rec[k] = summ(y.r, y.date)
        rec[k + "_random_side"] = summ(y.r_rand, y.date)
        rec[k + "_top_leg"] = summ(y[y.q == 4].r, y[y.q == 4].date); rec[k + "_bottom_leg"] = summ(y[y.q == 0].r, y[y.q == 0].date)
        sp = y[y.q == 4].groupby("date").f_rod_atr.mean().sub(y[y.q == 0].groupby("date").f_rod_atr.mean()).dropna()
        rec[k + "_spread_atr"] = round(float(sp.mean()), 4); rec[k + "_spread_t"] = round(float(sp.mean() / sp.std() * np.sqrt(len(sp))), 2)
    res["configs"].append(rec)
for k in ("TRAIN", "TEST"):
    y = ev[ev.split == k]
    res["baselines"][k] = {"all_long": summ(y.r_long, y.date), "all_short": summ(y.r_short, y.date)}
    z = y[y.uvol.notna()]
    res["size_check"][k] = {"spearman_uvol_absmove": round(float(z.uvol.rank().corr(z.absmove.rank())), 4), "n": int(len(z)),
                            "absmove_top_quint": round(float(z[z.uvol >= z.uvol.quantile(0.8)].absmove.mean()), 4),
                            "absmove_bottom_quint": round(float(z[z.uvol <= z.uvol.quantile(0.2)].absmove.mean()), 4)}
json.dump(res, open(OUT, "w"), indent=1, default=float)
for c in res["configs"]:
    print(c["config"], c["direction"], "TRAIN", c["TRAIN"]["avg_r"], c["TRAIN"]["day_t"], c["TRAIN_spread_atr"], c["TRAIN_spread_t"],
          "| TEST", c["TEST"]["avg_r"], c["TEST"]["day_t"], c["TEST"]["n"], c["TEST_spread_atr"], c["TEST_spread_t"], "rand", c["TEST_random_side"]["avg_r"])
print(json.dumps(res["coverage"])); print(json.dumps(res["size_check"])); print(json.dumps(res["baselines"])[:800])
