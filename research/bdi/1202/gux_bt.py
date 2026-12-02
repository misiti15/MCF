"""GUX-1202: Gap-Up Day Gap-Holder VWAP Reclaim Long. ONE config, rule fixed in research/bdi/1202/GUX_PREREG.md (pushed in
cf72d95631 before this ran); lineage 14, bar t_required(14) = 2.30. Engine: 2-year lab frames (E2 screen), production costs with
the time-of-day entry multiplier (mcf.research.gates.prod_r, as gates.lab_trades / SECPERSIST-1201), t1s1, one trade per
symbol-day. Control CTRL = identical rule on SPY gap < +0.30% sessions. Locked block 2024-11-01..2025-02-28 never read.
Usage: python gux_bt.py -> gux_bt_out.txt. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import pyarrow.dataset as ds
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[2]
ROOT = Path("/home/user/MCF"); sys.path.insert(0, str(ROOT / "research" / "history2y")); sys.path.insert(0, str(REPO))
import lib  # noqa: E402
from mcf.research.gates import prod_r, t_required  # noqa: E402
LK = ("2024-11-01", "2025-02-28"); GEOM = "t1s1"; BAR = t_required(14); assert abs(BAR - 2.297) < 0.01
EXCL = {"SPY", "QQQ", "IWM", "DIA", "SQQQ", "SPXS", "SPXU", "SDS", "SH", "PSQ", "QID", "SOXS", "TZA", "SRTY", "TECS", "FAZ", "UVXY", "UVIX",
        "VXX", "VIXY", "SDOW", "LABD", "TSLQ", "NVDQ", "TSDD", "DUST", "YANG", "TQQQ", "SPXL", "UPRO", "SSO", "QLD", "SOXL", "TNA", "TECL",
        "FAS", "LABU", "NVDL", "TSLL", "MUU", "NUGT", "YINN", "UDOW", "SVIX", "SVXY", "CONL", "MSTU", "ETHU", "BITX"}
out = []
def p(*a): out.append(" ".join(str(x) for x in a)); print(out[-1], flush=True)
rows = []
cols = ["symbol", "date", "tod", "close", "gap", "fromOpen", "vwapDistPct", "atr_d", "adv20", "r_long_t1s1", "win_long_t1s1"]
for m in lib.months():
    assert m not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={m}"), format="parquet").to_table(
        columns=cols, filter=(ds.field("tod") <= 1100)).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    c = pd.read_parquet(lib.DATA / "context" / f"month={m}.parquet", columns=["date", "tod", "spy_fo"]); c["date"] = pd.to_datetime(c.date).dt.strftime("%Y-%m-%d")
    sg = f[(f.symbol == "SPY") & (f.tod == 950)].set_index("date").gap
    f = f.sort_values(["symbol", "date", "tod"])
    f["prev_v"] = f.groupby(["symbol", "date"]).vwapDistPct.shift(1)
    f = f[~f.symbol.isin(EXCL) & (f.adv20 >= 95e6) & (f.close >= 5) & (f.atr_d > 0) & f.gap.between(1.5, 8.0) & f.tod.between(955, 1100)]
    f = f[(f.vwapDistPct > 0) & (f.prev_v <= 0)]
    f = f[((1 + f.gap / 100) * (1 + f.fromOpen / 100) - 1) * 100 >= f.gap / 2]
    f = f.merge(c, on=["date", "tod"], how="left"); f = f[f.spy_fo >= -0.10]
    f["spy_gap"] = f.date.map(sg)
    f = f.dropna(subset=["spy_gap"]).sort_values(["symbol", "date", "tod"]).drop_duplicates(["symbol", "date"])
    rows.append(f); print(m, len(f), flush=True)
F = pd.concat(rows, ignore_index=True)
F = F[np.isfinite(F.r_long_t1s1.to_numpy(float))]
F["r"] = prod_r(F.r_long_t1s1.to_numpy(float), F.win_long_t1s1.to_numpy(float), F.close.to_numpy(float), F.atr_d.to_numpy(float), GEOM,
                tod=F.tod.to_numpy(float))
F["gross"] = F.r_long_t1s1
F["grp"] = np.where(F.spy_gap >= 0.30, "GUX", "CTRL")
F["split"] = np.where(F.date <= "2025-12-31", "TRAIN", np.where(F.date <= "2026-10-05", "VALID", "LATE"))
def st(x):
    if not len(x): return dict(n=0)
    g = x.groupby("date").r.sum(); mu = x.r.mean(); se = np.sqrt(((g - x.groupby("date").size() * mu) ** 2).sum()) / len(x)
    b = g.idxmax(); nb = (x.date == b).sum()
    return dict(n=len(x), days=g.size, avg=round(mu, 4), t=round(mu / se, 2) if se > 0 else np.nan,
                wo=round((g.sum() - g[b]) / max(1, len(x) - nb), 4), best_share=round(g[b] / g.sum(), 2) if g.sum() > 0 else np.nan,
                gross=round(x.gross.mean(), 4), win=round((x.r > 0).mean(), 3), worst_day=round(g.min(), 2), green_days=round((g > 0).mean(), 2))
p(f"GUX-1202 | configs 1 (lineage 14) | bar t {BAR:.2f} | signals {len(F)} (GUX {int((F.grp == 'GUX').sum())}, CTRL {int((F.grp == 'CTRL').sum())}); "
  f"SPY gap-up sessions {F[F.grp == 'GUX'].date.nunique()}")
R = {}
for g in ("GUX", "CTRL"):
    for sp in ("TRAIN", "VALID", "LATE"):
        R[(g, sp)] = s = st(F[(F.grp == g) & (F.split == sp)]); p(f"{g:4s} {sp:5s} {s}")
V = F[(F.grp == "GUX") & (F.split == "VALID")]
if len(V):
    V = V.assign(tb=pd.cut(V.tod, [950, 1000, 1015, 1030, 1100]), gb=pd.cut(V.gap, [1.5, 3, 5, 8]))
    p("GUX VALID by entry time: " + ", ".join(f"{k} n {int(v['count'])} {v['mean']:+.3f}" for k, v in V.groupby("tb", observed=True).r.agg(["count", "mean"]).iterrows()))
    p("GUX VALID by stock gap: " + ", ".join(f"{k} n {int(v['count'])} {v['mean']:+.3f}" for k, v in V.groupby("gb", observed=True).r.agg(["count", "mean"]).iterrows()))
sv, sc, stn = R[("GUX", "VALID")], R[("CTRL", "VALID")], R[("GUX", "TRAIN")]
ok = bool(sv.get("n", 0) and sv["avg"] > 0 and sv["t"] >= BAR and stn.get("avg", -1) > 0 and sv["wo"] > 0
          and sv["best_share"] == sv["best_share"] and sv["best_share"] < 0.5 and sv["avg"] - sc.get("avg", 0) >= 0.03 and sv["days"] >= 30)
p(f"PASS {ok} (VALID avg {sv.get('avg')} t {sv.get('t')} >= {BAR:.2f}; TRAIN avg {stn.get('avg')} > 0; VALID w/o best {sv.get('wo')} > 0; "
  f"best share {sv.get('best_share')} < 0.5; GUX - CTRL {sv.get('avg', 0) - sc.get('avg', 0):+.4f} >= +0.03; VALID days {sv.get('days')} >= 30)")
p("Educational only - not financial advice.")
(HERE / "gux_bt_out.txt").write_text("\n".join(out) + "\n")
