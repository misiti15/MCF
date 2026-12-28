"""KH-03 Analyst B - exploratory follow-up of the one positive cut (EX group, up shocks, 30 minutes). DEV only.
Educational only - not financial advice. Post-hoc, counted, cannot be a finalist."""
import sys, math, numpy as np, pandas as pd
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
S, OUT = sys.argv[1], sys.argv[2]
import importlib.util
rows = pd.read_parquet(f"{S}/rows_dev.parquet"); shocks = pd.read_parquet(f"{S}/shocks_dev.parquet")
plc = pd.read_parquet(f"{S}/placebo_dev.parquet")
for d in (rows, shocks, plc):
    assert set(d["split"]) == {"dev"} and d["session"].max() <= "2026-05-21" and d["session"].min() >= "2025-03-03"
assert plc.parent_session.min() >= "2025-03-31" and plc.session.min() >= "2025-03-31", plc.session.min()

def day_t(x):
    x = np.asarray(x, float); n = len(x); sd = x.std(ddof=1) if n > 2 else 0
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))
def tstats(df, col):
    d = df[["session", col]].dropna(); g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), g["count"].sum(); gs = g.sort_values("sum", ascending=False)
    wo = lambda k: gs.iloc[k:]["sum"].sum() / gs.iloc[k:]["count"].sum()
    return dict(n=int(n), sess=len(g), avg=tot / n, day_t=day_t(g["mean"]), wo_best=wo(1), wo_top2=wo(2),
                best_share=(gs["sum"].iloc[0] / tot if tot > 0 else np.nan))
ev = shocks[(shocks.def_id == "IBIT_1m_K3") & (shocks.n_valid_STK_30 >= 3)].event_id
tab = []
def add(lab, d, col): s = tstats(d, col); s.update(row=lab, col=col); tab.append(s)
for delay in (1, 2, 5):
    r = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == delay) & rows.event_id.isin(ev) & rows.valid_30 & (rows.group == "EX") & (rows.side > 0)]
    for col in ("t1_gross_R_30", "t1_R_lr8_30", "t1_R_strict_30", "t2_gross_R_30", "t2_R_strict_30", "H_bp_30", "raw_bp_30"):
        add(f"EX long 30, delay {delay}", r, col)
r = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.event_id.isin(ev) & rows.valid_30 & (rows.group == "EX") & (rows.side > 0)]
sess = sorted(rows[rows.def_id == "IBIT_1m_K3"].session.unique()); mid = sess[len(sess) // 2]
for lab, d in ((f"first half (< {mid})", r[r.session < mid]), (f"second half (>= {mid})", r[r.session >= mid]),
               ("without April 2025", r[~r.session.str.startswith("2025-04")])):
    for col in ("t1_gross_R_30", "t1_R_strict_30", "t2_R_strict_30", "H_bp_30"): add("EX long 30, " + lab, d, col)
for sym, d in r.groupby("symbol"):
    for col in ("t1_gross_R_30", "t1_R_strict_30", "H_bp_30"): add("EX long 30, " + sym, d, col)
for tier, d in r.groupby("cost_tier"):
    add("EX long 30, tier " + tier, d, "t1_R_strict_30")
# placebo: same group, placebo minutes whose trigger return was up (side > 0), parent = an up P0 event
p = plc[(plc.def_id == "IBIT_1m_K3") & (plc.group == "EX") & plc.valid_30 & (plc.side > 0)]
for col in ("t1_gross_R_30", "t1_R_strict_30", "H_bp_30", "raw_bp_30"): add("PLACEBO minutes, EX, up minute, 30 (clustered on placebo session)", p, col)
pa = plc[(plc.def_id == "IBIT_1m_K3") & (plc.group == "EX") & plc.valid_30]
pa = pa.assign(long_gross_R=pa.side * pa.t1_gross_R_30 * 0 + (pa.F_30 - pa.F_e) / pa.one_r, long_raw_bp=np.log(pa.F_30 / pa.F_e) * 1e4)
for col in ("long_gross_R", "long_raw_bp"): add("PLACEBO minutes, EX, always-long no stop, 30 (unconditional drift)", pa, col)
# down side for symmetry, and the 1x controls
rd = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.event_id.isin(ev) & rows.valid_30 & (rows.group == "EX") & (rows.side < 0)]
for col in ("t1_gross_R_30", "H_bp_30", "raw_bp_30"): add("EX short all 30 (the other side)", rd, col)
rc = rows[(rows.def_id == "IBIT_1m_K3") & (rows.delay == 2) & rows.valid_30 & (rows.group == "CTL") & (rows.symbol != "BITO")]
for sd, sl in ((1, "up"), (-1, "down")):
    add(f"1x controls FBTC+GBTC, {sl} shocks, 30", rc[rc.side == sd], "H_bp_30"); add(f"1x controls FBTC+GBTC, {sl} shocks, 30", rc[rc.side == sd], "raw_bp_30")
t = pd.DataFrame(tab)[["row", "col", "n", "sess", "avg", "day_t", "wo_best", "wo_top2", "best_share"]]
t.to_csv(f"{OUT}/12_ex_long30_exploratory.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 300)
print(t.to_string(index=False, float_format=lambda v: f"{v:.3f}"))
