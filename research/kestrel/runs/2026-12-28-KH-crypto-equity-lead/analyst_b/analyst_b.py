"""KH-03 Analyst B - trade forms and execution realism, DEV block only.
Educational only - not financial advice.
Opens ONLY rows_dev / shocks_dev parquet (asserts the date range). Bar study on 2-year history bars, not Live trades.
Engine label: "KH-03 bar-return event study with costs" (builder columns; no simulator written here).
"""
import sys, math, json
import numpy as np, pandas as pd

S = sys.argv[1] if len(sys.argv) > 1 else "/home/user/kh03-scratch"
OUT = sys.argv[2]
pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 400)

rows = pd.read_parquet(f"{S}/rows_dev.parquet")
shocks = pd.read_parquet(f"{S}/shocks_dev.parquet")
for d in (rows, shocks):
    assert set(d["split"]) == {"dev"}, set(d["split"])
    assert d["session"].min() >= "2025-03-31" and d["session"].max() <= "2026-05-21", (d.session.min(), d.session.max())
print("DEV only:", rows.session.min(), rows.session.max(), len(rows), "rows;", len(shocks), "shocks")

MINF = {"STK": 3, "MIN": 3, "LEV": 2, "ETH": 2, "EX": 3, "TRE": 2, "CTL": 2}
SETG = {"STK": ["EX", "MIN", "TRE"], "MIN": ["MIN"], "LEV": ["LEV"], "EX": ["EX"], "TRE": ["TRE"], "CTL": ["CTL"]}
ETHSET = ["BMNR", "SBET", "ETHU", "COIN", "HOOD"]
NCFG = {"registered": set(), "exploratory": set()}


def day_t(x):
    x = np.asarray(x, float); n = len(x)
    if n <= 2: return 0.0
    sd = x.std(ddof=1)
    return 0.0 if not sd > 0 else float(x.mean() / (sd / math.sqrt(n)))


def tstats(df, col):
    """Per-trade average with the session as the cluster (PREREG 6.3; mcf/analytics/robust.py conventions)."""
    d = df[["session", col]].dropna()
    if len(d) == 0: return dict(n=0)
    g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    tot, n = g["sum"].sum(), g["count"].sum()
    gs = g.sort_values("sum", ascending=False)
    def wo(k):
        r = gs.iloc[k:]
        return r["sum"].sum() / r["count"].sum() if len(gs) > k and r["count"].sum() else np.nan
    return dict(n=int(n), sess=len(g), avg=tot / n, day_t=day_t(g["mean"]), wo_best=wo(1), wo_top2=wo(2),
                best_share=(gs["sum"].iloc[0] / tot if tot > 0 else np.nan), win=float((d[col] > 0).mean()))


def estats(ev, col):
    """Event-level (hedged drift): per-session mean of event values, then mean over sessions (PREREG 6)."""
    d = ev[["session", col]].dropna()
    g = d.groupby("session")[col].agg(["sum", "count", "mean"])
    m = g["mean"]; ms = m.sort_values(ascending=False)
    tot = m.sum()
    return dict(n=int(g["count"].sum()), sess=len(g), avg=m.mean(), day_t=day_t(m), wo_best=ms.iloc[1:].mean(),
                wo_top2=ms.iloc[2:].mean(), best_share=(ms.iloc[0] / tot if tot > 0 else np.nan))


def cell_rows(def_id, sset, h, delay=2):
    """valid follower-rows of a cell: events with >= MINF valid followers at the REGISTERED delay 2."""
    ev = shocks[(shocks.def_id == def_id) & (shocks[f"n_valid_{sset}_{h}"] >= MINF[sset])].event_id
    r = rows[(rows.def_id == def_id) & (rows.delay == delay) & rows.event_id.isin(ev) & rows[f"valid_{h}"]]
    if sset == "ETH": r = r[r.symbol.isin(ETHSET)]
    else: r = r[r.group.isin(SETG[sset])]
    return r


def add(tab, label, df, col, **kw):
    s = tstats(df, col); s.update(kw); s["row"] = label; s["col"] = col; tab.append(s)


def show(tab, name, cols=None):
    t = pd.DataFrame(tab)
    lead = [c for c in t.columns if c not in ("n", "sess", "avg", "day_t", "wo_best", "wo_top2", "best_share", "win", "col")]
    t = t[lead + [c for c in ("col", "n", "sess", "avg", "day_t", "wo_best", "wo_top2", "best_share", "win") if c in t.columns]]
    t.to_csv(f"{OUT}/{name}.csv", index=False)
    print(f"\n=== {name} ===")
    print(t.to_string(index=False, float_format=lambda v: f"{v:.4f}"))
    return t


P0 = "IBIT_1m_K3"
# ------------------------------------------------------------------ 0. costs first (no outcome)
r15 = cell_rows(P0, "STK", 15)
lev15 = cell_rows(P0, "LEV", 15)
allf = pd.concat([r15, lev15])
c = allf.groupby("group").agg(rows=("symbol", "size"), names=("symbol", "nunique"),
        one_r_bp=("one_r", lambda x: np.nan), strict_bp=("cost_strict_bp", "median"), lr8_bp=("cost_lr8_bp", "median"),
        strict_R=("cost_strict_R", "median"), lr8_R=("cost_lr8_R", "median"),
        strict_R_mean=("cost_strict_R", "mean"), lr8_R_mean=("cost_lr8_R", "mean"),
        t2_strict_R=("t2_cost_strict_R", "median"), t2_lr8_R=("t2_cost_lr8_R", "median"), price=("F_e", "median"))
allf = allf.assign(one_r_bp=allf.one_r / allf.F_e * 1e4)
c["one_r_bp"] = allf.groupby("group").one_r_bp.median()
tot = allf[allf.group != "LEV"]
c.loc["STK"] = [len(tot), tot.symbol.nunique(), tot.one_r_bp.median(), tot.cost_strict_bp.median(), tot.cost_lr8_bp.median(),
                tot.cost_strict_R.median(), tot.cost_lr8_R.median(), tot.cost_strict_R.mean(), tot.cost_lr8_R.mean(),
                tot.t2_cost_strict_R.median(), tot.t2_cost_lr8_R.median(), tot.F_e.median()]
c.to_csv(f"{OUT}/00_costs_by_group.csv"); print("\n=== 00 costs by group (P0 rows, no outcome) ===\n", c.round(4).to_string())
pn = allf.groupby(["group", "symbol"]).agg(rows=("symbol", "size"), etb=("etb", "first"), price=("F_e", "median"),
        one_r_bp=("one_r_bp", "median"), strict_bp=("cost_strict_bp", "median"), lr8_bp=("cost_lr8_bp", "median"),
        strict_R=("cost_strict_R", "median"), lr8_R=("cost_lr8_R", "median"), bT=("bT", "median"), bS=("bS", "median"),
        dv_med20_m=("dv_med20", lambda x: x.median() / 1e6), high_tier=("cost_tier", lambda x: (x == "high").mean()))
pn.to_csv(f"{OUT}/00_costs_by_name.csv"); print("\n=== 00 costs by name ===\n", pn.round(3).to_string())

# ------------------------------------------------------------------ 1. registered trade forms at P0 (STK), h = 15 (+5, 30)
tab = []
for h in (15, 5, 30):
    r = cell_rows(P0, "STK", h)
    for lab, d in [("T1-long (up shocks)", r[r.side > 0]),
                   ("T1-short ETB only (registered)", r[(r.side < 0) & r.etb]),
                   ("T1-short all names (beside)", r[r.side < 0]),
                   ("T2 pair, long follower", r[r.side > 0]), ("T2 pair, short follower", r[r.side < 0]),
                   ("T2 pair, short follower ETB only", r[(r.side < 0) & r.etb]),
                   ("T2 pair, both", r)]:
        f = "t2" if lab.startswith("T2") else "t1"
        for cost in ("gross_R", "R_lr8", "R_strict"):
            add(tab, lab, d, f"{f}_{cost}_{h}", h=h)
T1 = show(tab, "01_registered_trade_forms")
NCFG["registered"] |= {"T1-long", "T1-short", "T2"}
NCFG["exploratory"] |= {"T1/T2 at h=5", "T1/T2 at h=30"}

# ------------------------------------------------------------------ 2. by group, side
tab = []
for h in (15, 5, 30):
    for sset in ("EX", "MIN", "TRE", "LEV"):
        r = cell_rows(P0, "STK" if sset != "LEV" else "LEV", h)
        r = r[r.group == sset]
        for sd, sl in ((1, "long"), (-1, "short")):
            d = r[r.side == sd]
            if sd < 0:
                e = d[d.etb]
                for cost in ("gross_R", "R_lr8", "R_strict"):
                    if len(e): add(tab, "T1", e, f"t1_{cost}_{h}", h=h, group=sset, side="short ETB")
            for f in ("t1", "t2"):
                for cost in ("gross_R", "R_lr8", "R_strict"):
                    add(tab, f.upper(), d, f"{f}_{cost}_{h}", h=h, group=sset, side=sl + (" all" if sd < 0 else ""))
G = show(tab, "02_by_group_side")
NCFG["exploratory"] |= {f"group {g} x side" for g in ("EX", "MIN", "TRE", "LEV")}

# ------------------------------------------------------------------ 3. D17 cost tiers
tab = []
for h in (15,):
    r = cell_rows(P0, "STK", h)
    for tier in ("low", "high"):
        for sl, d in (("long", r[(r.side > 0)]), ("short ETB", r[(r.side < 0) & r.etb]), ("both", r)):
            d = d[d.cost_tier == tier]
            for f in ("t1", "t2"):
                for cost in ("gross_R", "R_lr8", "R_strict"):
                    add(tab, f.upper(), d, f"{f}_{cost}_{h}", h=h, tier=tier, side=sl)
            add(tab, "H bp (row-level)", d, f"H_bp_{h}", h=h, tier=tier, side=sl)
            add(tab, "raw bp (row-level)", d, f"raw_bp_{h}", h=h, tier=tier, side=sl)
show(tab, "03_cost_tiers_D17")
NCFG["registered"] |= {"D17 (shared with A)"}

# ------------------------------------------------------------------ 4. is the move bigger than its round-trip cost?
tab = []
for h in (5, 15, 30):
    for sset in ("STK", "EX", "MIN", "TRE", "LEV"):
        r = cell_rows(P0, "STK" if sset != "LEV" else "LEV", h)
        if sset not in ("STK", "LEV"): r = r[r.group == sset]
        for sl, d in (("both", r), ("long", r[r.side > 0]), ("short", r[r.side < 0])):
            def sm(col):  # mean of per-session means (row-level), and day t
                m = d.groupby("session")[col].mean(); return m.mean(), day_t(m)
            raw, traw = sm(f"raw_bp_{h}"); H, tH = sm(f"H_bp_{h}"); trig, ttr = sm(f"trig_bp_{h}")
            absmv = d[f"raw_bp_{h}"].abs().median()
            cs, cl = d.cost_strict_bp.mean(), d.cost_lr8_bp.mean()
            t2c = (d.t2_cost_strict_R * d.one_r / d.F_e * 1e4).mean()
            tab.append(dict(h=h, set=sset, side=sl, rows=len(d), sess=d.session.nunique(), raw_carry_bp=raw, raw_t=traw,
                            hedged_bp=H, hedged_t=tH, trig_cont_bp=trig, trig_t=ttr, med_abs_move_bp=absmv,
                            cost_strict_bp=cs, cost_lr8_bp=cl, pair_cost_strict_bp=t2c,
                            strict_over_raw=cs / raw if raw > 0 else np.nan, lr8_over_raw=cl / raw if raw > 0 else np.nan,
                            pair_cost_over_hedged=t2c / H if H > 0 else np.nan,
                            strict_over_med_abs=cs / absmv))
CM = pd.DataFrame(tab); CM.to_csv(f"{OUT}/04_cost_vs_move.csv", index=False)
print("\n=== 04 cost vs expected move (row-level, per-session mean then mean) ===\n", CM.round(3).to_string(index=False))
NCFG["registered"] |= {"D16 cost beside raw carry (shared with A)"}

# ------------------------------------------------------------------ 5. D8 / D9 entry delay
tab = []; tabe = []
for delay in (1, 2, 5):
    for h in (5, 15, 30):
        r = cell_rows(P0, "STK", h, delay)
        ev = r.groupby(["session", "event_id"])[[f"H_bp_{h}", f"raw_bp_{h}", f"trig_bp_{h}"]].mean().reset_index()
        for col in (f"H_bp_{h}", f"raw_bp_{h}", f"trig_bp_{h}"):
            s = estats(ev, col); s.update(delay=delay, h=h, col=col, rows=len(r)); tabe.append(s)
        if h != 15: continue
        for lab, d in [("T1-long", r[r.side > 0]), ("T1-short ETB", r[(r.side < 0) & r.etb]), ("T2 both", r),
                       ("T2 long", r[r.side > 0]), ("T2 short", r[r.side < 0])]:
            f = "t2" if lab.startswith("T2") else "t1"
            for cost in ("gross_R", "R_lr8", "R_strict"):
                add(tab, lab, d, f"{f}_{cost}_{h}", h=h, delay=delay)
        for g in ("EX", "MIN", "TRE"):
            d = r[r.group == g]
            for lab, dd in [("T1-long", d[d.side > 0]), ("T1-short ETB", d[(d.side < 0) & d.etb]), ("T2 both", d)]:
                f = "t2" if lab.startswith("T2") else "t1"
                for cost in ("gross_R", "R_strict"):
                    add(tab, lab + " " + g, dd, f"{f}_{cost}_{h}", h=h, delay=delay)
E = pd.DataFrame(tabe)[["delay", "h", "col", "n", "sess", "rows", "avg", "day_t", "wo_best", "wo_top2", "best_share"]]
E.to_csv(f"{OUT}/05_delay_event_level.csv", index=False)
print("\n=== 05 entry delay, event-level bp (D8 = delay 1, registered = 2, D9 = 5) ===\n", E.round(3).to_string(index=False))
show(tab, "05_delay_trade_forms")
NCFG["registered"] |= {"D8", "D9"}
NCFG["exploratory"] |= {"delay x group"}
# what the follower does between the delays (price path around the entry, signed by side, bp from F_ref)
r1, r2, r5 = (cell_rows(P0, "STK", 15, d).set_index(["event_id", "symbol"]) for d in (1, 2, 5))
j = r2[["session", "group", "side", "F_ref", "F_t", "F_e", "bT", "T_ref", "T_t", "T_e"]].join(
    r1[["F_e", "T_e"]].rename(columns={"F_e": "F_e1", "T_e": "T_e1"}), how="inner").join(
    r5[["F_e", "T_e"]].rename(columns={"F_e": "F_e5", "T_e": "T_e5"}), how="inner")
pp = pd.DataFrame({"session": j.session, "group": j.group,
                   "ref_to_close_t": j.side * np.log(j.F_t / j.F_ref) * 1e4,
                   "close_t_to_open_t1": j.side * np.log(j.F_e1 / j.F_t) * 1e4,
                   "open_t1_to_open_t2": j.side * np.log(j.F_e / j.F_e1) * 1e4,
                   "open_t2_to_open_t5": j.side * np.log(j.F_e5 / j.F_e) * 1e4,
                   "trig_ref_to_close_t": j.side * np.log(j.T_t / j.T_ref) * 1e4,
                   "trig_open_t1_to_open_t2": j.side * np.log(j.T_e / j.T_e1) * 1e4,
                   "trig_open_t2_to_open_t5": j.side * np.log(j.T_e5 / j.T_e) * 1e4})
tabp = []
for g, d in [("STK", pp)] + [(g, pp[pp.group == g]) for g in ("EX", "MIN", "TRE")]:
    for col in pp.columns[2:]:
        m = d.groupby("session")[col].mean(); tabp.append(dict(group=g, leg=col, rows=len(d), sess=len(m), avg_bp=m.mean(), day_t=day_t(m)))
PP = pd.DataFrame(tabp); PP.to_csv(f"{OUT}/05_path_around_entry.csv", index=False)
print("\n=== 05 follower path around the entry (signed bp) ===\n", PP.round(3).to_string(index=False))

# ------------------------------------------------------------------ 6. D15 speed of repricing
tab = []
for sset in ("STK", "EX", "MIN", "TRE", "LEV", "CTL"):
    base = "STK" if sset in ("STK", "EX", "MIN", "TRE") else sset
    r = cell_rows(P0, base, 30)
    r = r[r.valid_5 & r.valid_15]
    if sset in ("EX", "MIN", "TRE"): r = r[r.group == sset]
    for sl, d in (("both", r), ("up", r[r.side > 0]), ("down", r[r.side < 0])):
        o = dict(set=sset, side=sl, rows=len(d), events=d.event_id.nunique())
        for lab, f, i in (("close_t", "fmv_t_bp", "imp_t_bp"), ("entry", "fmv_e_bp", "imp_e_bp"), ("+5", "fmv_bp_5", "imp_bp_5"),
                          ("+15", "fmv_bp_15", "imp_bp_15"), ("+30", "fmv_bp_30", "imp_bp_30")):
            num, den = (d.side * d[f]), (d.side * d[i])
            o[f"share_{lab}"] = num.sum() / den.sum()
            en, ed = num.groupby(d.event_id).sum(), den.groupby(d.event_id).sum()
            o[f"med_ev_{lab}"] = (en / ed)[ed > 0].median()
            if lab == "close_t": o["implied_bp_close_t"] = den.mean(); o["made_bp_close_t"] = num.mean()
        tab.append(o)
SP = pd.DataFrame(tab); SP.to_csv(f"{OUT}/06_speed_D15.csv", index=False)
print("\n=== 06 D15 speed of repricing ===\n", SP.round(3).to_string(index=False))
NCFG["registered"] |= {"D15"}

# ------------------------------------------------------------------ 7. stop fills on 1-minute bars
tab = []
for sset in ("STK", "EX", "MIN", "TRE", "LEV"):
    for h in (5, 15, 30):
        r = cell_rows(P0, "STK" if sset != "LEV" else "LEV", h)
        if sset in ("EX", "MIN", "TRE"): r = r[r.group == sset]
        st = r[r[f"t1_stopped_{h}"]]
        gap = (st.side * (st.stop_px - st.t1_fill) > 1e-9)
        slip_R = (st.side * (st.stop_px - st.t1_fill) / st.one_r)
        same = (st.t1_stop_min == st.m_e)
        ns = r[~r[f"t1_stopped_{h}"]]
        tab.append(dict(set=sset, h=h, rows=len(r), stop_rate=len(st) / len(r), stop_rate_long=r[r.side > 0][f"t1_stopped_{h}"].mean(),
                        stop_rate_short=r[r.side < 0][f"t1_stopped_{h}"].mean(), gap_share_of_stops=gap.mean(),
                        mean_gap_R=slip_R[gap].mean() if gap.any() else 0.0, worst_fill_R=-(1 + slip_R.max()) if len(st) else np.nan,
                        stop_in_entry_bar=same.mean(), med_min_to_stop=(st.t1_stop_min - st.m_e).median(),
                        avg_gross_R_stopped=st[f"t1_gross_R_{h}"].mean(), avg_gross_R_not_stopped=ns[f"t1_gross_R_{h}"].mean(),
                        one_r_bp=(r.one_r / r.F_e * 1e4).median(),
                        stop_extra_cost_R=(np.maximum(0.02, 4e-4 * st.t1_fill) / st.one_r).mean()))
ST = pd.DataFrame(tab); ST.to_csv(f"{OUT}/07_stop_fills.csv", index=False)
print("\n=== 07 stop fills ===\n", ST.round(3).to_string(index=False))
# no-stop version of T1 (exploratory): time exit only, same costs
tab = []
r = cell_rows(P0, "STK", 15)
r = r.assign(nostop_gross_R=r.side * (r.F_15 - r.F_e) / r.one_r)
r["nostop_R_strict"] = r.nostop_gross_R - r.cost_strict_R
r["nostop_R_lr8"] = r.nostop_gross_R - r.cost_lr8_R
for lab, d in [("long", r[r.side > 0]), ("short ETB", r[(r.side < 0) & r.etb])]:
    for col in ("nostop_gross_R", "nostop_R_lr8", "nostop_R_strict", "t1_gross_R_15"):
        add(tab, "T1 without the stop (exploratory) " + lab, d, col, h=15)
show(tab, "07_no_stop_exploratory")
NCFG["exploratory"] |= {"T1 without stop"}

# ------------------------------------------------------------------ 8. borrow
r = pd.concat([cell_rows(P0, "STK", 15), cell_rows(P0, "LEV", 15)])
dn = r[r.side < 0]
b = dn.groupby(["group", "symbol"]).agg(down_rows=("symbol", "size"), etb=("etb", "first")).reset_index()
b.to_csv(f"{OUT}/08_borrow.csv", index=False)
print("\n=== 08 borrow (down-shock rows) ===\n", b.to_string(index=False))
print("STK down rows", (dn.group != "LEV").sum(), "ETB", ((dn.group != "LEV") & dn.etb).sum(), "| LEV down rows", (dn.group == "LEV").sum(),
      "ETB", ((dn.group == "LEV") & dn.etb).sum())

# ------------------------------------------------------------------ 9. clock
ev = shocks[(shocks.def_id == P0) & (shocks.n_valid_STK_15 >= 3)]
print("\n=== 09 clock === events", len(ev), "first 30 min (t 20..49):", ((ev.t >= 20) & (ev.t < 50)).sum(),
      "last 30 min (t 326..355):", (ev.t >= 326).sum())
bins = [20, 50, 120, 240, 326, 356]; labs = ["09:50-10:19", "10:20-11:29", "11:30-13:29", "13:30-14:55", "14:56-15:25"]
r = cell_rows(P0, "STK", 15)
r = r.assign(bucket=pd.cut(r.t, bins, right=False, labels=labs).astype(str))
tab = []
for bk in labs:
    d = r[r.bucket == bk]
    e = d.groupby(["session", "event_id"]).H_bp_15.mean().reset_index()
    s = estats(e, "H_bp_15"); s.update(row="H bp event-level", bucket=bk, col="H_bp_15"); tab.append(s)
    add(tab, "T1-long", d[d.side > 0], "t1_gross_R_15", bucket=bk); add(tab, "T1-long", d[d.side > 0], "t1_R_strict_15", bucket=bk)
    add(tab, "T1-short ETB", d[(d.side < 0) & d.etb], "t1_gross_R_15", bucket=bk)
    add(tab, "T1-short ETB", d[(d.side < 0) & d.etb], "t1_R_strict_15", bucket=bk)
    add(tab, "T2 both", d, "t2_gross_R_15", bucket=bk); add(tab, "T2 both", d, "t2_R_strict_15", bucket=bk)
show(tab, "09_clock_exploratory")
NCFG["exploratory"] |= {"clock buckets"}

# ------------------------------------------------------------------ 10. trade forms in the other registered cells (exploratory)
tab = []
for def_id, sset in ((P0, "MIN"), ("IBIT_1m_K4", "STK"), ("IBIT_1m_K4", "MIN"), ("IBIT_5m_K3", "STK"), ("IBIT_5m_K3", "MIN"),
                     (P0, "LEV"), ("ETHA_1m_K3", "ETH")):
    for h in (5, 15, 30):
        r = cell_rows(def_id, sset, h)
        for lab, d in [("T1-long", r[r.side > 0]), ("T1-short ETB", r[(r.side < 0) & r.etb]), ("T1-short all", r[r.side < 0]),
                       ("T2 both", r), ("T2 long", r[r.side > 0]), ("T2 short", r[r.side < 0])]:
            if len(d) == 0:
                tab.append(dict(row=lab, cell=f"{def_id} {sset}", h=h, n=0)); continue
            f = "t2" if lab.startswith("T2") else "t1"
            for cost in ("gross_R", "R_lr8", "R_strict"):
                add(tab, lab, d, f"{f}_{cost}_{h}", cell=f"{def_id} {sset}", h=h)
show(tab, "10_other_cells_exploratory")
NCFG["exploratory"] |= {f"trade forms in {d} {s}" for d, s in ((P0, "MIN"), ("K4", "STK"), ("K4", "MIN"), ("5m", "STK"), ("5m", "MIN"), (P0, "LEV"), ("ETHA", "ETH"))}

# ------------------------------------------------------------------ 11. per name (one exploratory table)
tab = []
r = pd.concat([cell_rows(P0, "STK", 15), cell_rows(P0, "LEV", 15)])
for (g, sym), d in r.groupby(["group", "symbol"]):
    for sl, dd in (("long", d[d.side > 0]), ("short", d[d.side < 0])):
        o = dict(group=g, symbol=sym, side=sl, etb=bool(d.etb.iloc[0]))
        for col in ("t1_gross_R_15", "t1_R_strict_15", "t2_gross_R_15", "t2_R_strict_15"):
            s = tstats(dd, col); o["n"] = s["n"]; o["sess"] = s["sess"]; o[col] = s["avg"]; o[col + "_t"] = s["day_t"]
        tab.append(o)
PN = pd.DataFrame(tab); PN.to_csv(f"{OUT}/11_per_name_exploratory.csv", index=False)
print("\n=== 11 per name (h = 15) ===\n", PN.round(3).to_string(index=False))
NCFG["exploratory"] |= {"per-name table"}

json.dump({k: sorted(v) for k, v in NCFG.items()}, open(f"{OUT}/configs.json", "w"), indent=1)
print("\nCONFIGS registered", len(NCFG["registered"]), sorted(NCFG["registered"]))
print("CONFIGS exploratory", len(NCFG["exploratory"]), sorted(NCFG["exploratory"]))
