"""GW9 gapup - step 2: descriptive 2-year Move Hunt by SPY open type. Source: 2-year history bars (lab frames; build.py).
python desc.py <scratch> TRAIN   -> idea formation on TRAIN only (<= 2025-12-31), run BEFORE PREREG.md
python desc.py <scratch> ALL     -> the full catalogue description, run AFTER the pre-registered test was scored.
Cells scanned in the TRAIN panel are counted as configurations in PREREG.md. Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, "/home/user/MCF")
from mcf.research.gates import prod_r
S = Path(sys.argv[1]); WHICH = sys.argv[2]
sd = pd.read_csv(S / "spy_days.csv").set_index("date")
def dt(d): g = sd.spy_gap.reindex(d).to_numpy(); return np.where(g >= 0.30, "gap-up", np.where(g <= -0.30, "gap-down", "flat"))
C = pd.read_parquet(S / "cat2y.parquet"); P = pd.read_parquet(S / "panel.parquet")
if WHICH == "TRAIN": C = C[C.date <= "2025-12-31"]; P = P[P.date <= "2025-12-31"]; sdd = sd[sd.index <= "2025-12-31"]
else: sdd = sd
C["dt"] = dt(C.date); P["dt"] = dt(P.date)
print(f"[{WHICH}] sessions {sdd.shape[0]} | by SPY open type:", pd.Series(dt(sdd.index)).value_counts().to_dict(), "| universe names/day median", int(P[P.tod == 950].groupby("date").size().median()))
g = sdd[sdd.spy_gap >= 0.30]
print(f"gap-up sessions: SPY 09:30->09:50 avg {g.spy_fo950.mean():+.3f}% ({(g.spy_fo950 > 0).mean():.0%} up); open->15:00 avg {g.spy_fo1500.mean():+.3f}% ({(g.spy_fo1500 > 0).mean():.0%} up); "
      f"09:50->15:00 avg {(g.spy_fo1500 - g.spy_fo950).mean():+.3f}% ({((g.spy_fo1500 - g.spy_fo950) > 0).mean():.0%} up)")
o = sdd[sdd.spy_gap < 0.30]
print(f"other sessions : 09:50->15:00 avg {(o.spy_fo1500 - o.spy_fo950).mean():+.3f}% ({((o.spy_fo1500 - o.spy_fo950) > 0).mean():.0%} up)")
C["sg"] = np.where(C.side == "long", 1, -1); C["gap_with"] = np.sign(C.gap) == C.sg; C["fo_with"] = np.sign(C.fromOpen) == C.sg; C["vw_with"] = np.sign(C.vwapDistPct) == C.sg
C["early"] = C.tod <= 1000; C["spy_with"] = np.sign(C.spy_fo) == C.sg
print("\n== catalogue (top 25 per side per session, decision 09:50..14:30, 90-min window) by SPY open type x side")
print(C.groupby(["dt", "side"]).apply(lambda x: pd.Series({"moves": len(x), "move_atr": x.move_atr.mean(), "median": x.move_atr.median(), "min_to_extreme": x.move_min.median(),
      "decided<=10:00": x.early.mean(), "decided>=12:00": (x.tod >= 1200).mean(), "stock_gap_with": x.gap_with.mean(), "fromOpen_with": x.fo_with.mean(), "vwap_side_with": x.vw_with.mean(),
      "spy_fo_with": x.spy_with.mean(), "|gap|_med": x.gap.abs().median(), "volRatio_med": x.volumeRatio.median(), "atrPct_med": x.atrPct.median()}), include_groups=False).round(2).to_string())
G = C[C.dt == "gap-up"]
print("\ngap-up catalogue: stock gap bucket x side (n, mean move ATR)")
print(G.groupby([pd.cut(G.gap, [-50, -1.5, 0, 1.5, 4, 50]), "side"], observed=True).move_atr.agg(["size", "mean"]).round(2).unstack().to_string())
print("\ngap-up catalogue: decision-time mix (share of moves) long / short")
print(G.groupby([pd.cut(G.tod, [900, 1000, 1030, 1130, 1300, 1430]), "side"], observed=True).size().unstack().pipe(lambda x: x / x.sum()).round(2).to_string())
# ---------------------------------------------------------------- panel: what was known at the decision bar -> next 90 min
P = P[P.ret90_atr.notna()].copy()
P["gapb"] = pd.cut(P.gap, [-50, -1.5, -0.3, 0.3, 1.5, 4, 50], labels=["<=-1.5", "-1.5..-0.3", "flat", "0.3..1.5", "1.5..4", ">4"])
P["fob"] = pd.cut(P.fromOpen, [-50, -1.0, -0.25, 0.25, 1.0, 50], labels=["<=-1", "-1..-.25", "flat", ".25..1", ">1"])
P["spyb"] = np.where(P.spy_fo >= 0.10, "spy+", np.where(P.spy_fo <= -0.10, "spy-", "spy0"))
for side in ("long", "short"):
    P[f"net_{side}"] = prod_r(P[f"r_{side}_t1s1"].to_numpy(float), P[f"win_{side}_t1s1"].to_numpy(float), P.close.to_numpy(float), P.atr_d.to_numpy(float), "t1s1", tod=P.tod.to_numpy(float))
def cell(x):
    d = x.groupby("date").net_long.mean(); e = x.groupby("date").net_short.mean()
    t = lambda v: v.mean() / (v.std() / np.sqrt(len(v))) if len(v) > 2 and v.std() > 0 else np.nan
    return pd.Series({"n": len(x), "days": x.date.nunique(), "ret90_atr": x.ret90_atr.mean(), "up_atr": x.up_atr.mean(), "dn_atr": x.dn_atr.mean(),
                      "long_R": x.net_long.mean(), "long_day_t": t(d), "short_R": x.net_short.mean(), "short_day_t": t(e)})
for tod in (950, 1000, 1030):
    X = P[P.tod == tod]
    print(f"\n== panel, decision bar {tod}: next-90-min by SPY open type (all liquid names; R = E2 t1s1 after production + TOD costs)")
    print(X.groupby("dt").apply(cell, include_groups=False).round(3).to_string())
    Xg = X[X.dt == "gap-up"]
    print(f"-- gap-up sessions, by stock gap x SPY-from-open state at {tod}")
    print(Xg.groupby(["gapb", "spyb"], observed=True).apply(cell, include_groups=False).round(3).to_string())
    print(f"-- gap-up sessions, by stock gap x stock fromOpen at {tod}")
    print(Xg.groupby(["gapb", "fob"], observed=True).apply(cell, include_groups=False).round(3).to_string())
    print(f"-- OTHER sessions (control), by stock gap x stock fromOpen at {tod}")
    print(X[X.dt != "gap-up"].groupby(["gapb", "fob"], observed=True).apply(cell, include_groups=False).round(3).to_string())
print("Educational only - not financial advice.")
