"""KH-15 analyst C, rows 9-11: C2 lead time, C3 tradability, C4 the one descriptive trade form (R after LR8, engine
"KH-04 bar-return event study with costs"; the builder's tf_* columns, no new simulator).  DEV-score only.
Educational only - not financial advice."""
import numpy as np, pandas as pd
from common import *

X = ["y_up", "y_dn", "m_ext_u", "m_ext_d", "shr2_u", "shr2_d", "shr6_u", "shr6_d", "c_ref", "atr_pct", "hs_x_bp", "etb", "one_r",
     "cost_lr8_R", "cost_lr8_R_ref", "cost_quote_R_ref", "cost_strict_R", "tf_side", "tf_side_src", "tf_valid", "tf_stopped",
     "tf_gross_R", "tf_R_lr8", "tf_R_strict", "tf_R_quote", "up_atr", "dn_atr", "z1", "adv20"]
u = p0_units(X); u["uid"] = np.arange(len(u))
pairs = pd.read_parquet(f"{S}/analyst_c_pairs_dev.parquet")       # my own matcher (c0_p0_rebuild.py); DEV only
assert (pairs.merge(u[["uid", "session", "t", "symbol"]], on=["uid", "session", "t", "symbol"]).shape[0] == len(pairs))
p = rd("pool15_dev", ["session", "t", "symbol", "y"] + X)
c = pairs[["uid", "session", "t", "ctl_symbol"]].merge(p.rename(columns={"symbol": "ctl_symbol"}), on=["session", "t", "ctl_symbol"], validate="many_to_one")
assert len(c) == len(pairs)
out = []

# ------------------------------------------------------------------ C2 lead time
def hits_long(d):
    a = []
    for s in ("u", "d"):
        h = d[d["y_up" if s == "u" else "y_dn"]]
        a.append(pd.DataFrame({"session": h.session, "uid": h.uid, "lead": h[f"m_ext_{s}"] - (h.t + 1), "shr2": h[f"shr2_{s}"],
                               "shr6": h[f"shr6_{s}"], "move_atr": h["up_atr" if s == "u" else "dn_atr"], "side": s}))
    return pd.concat(a, ignore_index=True)
hu, hc = hits_long(u), hits_long(c)
c2 = []
for k, unit in (("lead", "min"), ("shr2", "share"), ("shr6", "share"), ("move_atr", "ATR")):
    for nm, h in (("tagged hits", hu), ("matched-control hits", hc)):
        r = sess_stats(h.groupby("session")[k].mean(), n=len(h), label=f"C2 {k} {nm}", unit=unit)
        r.update(pooled_median=float(h[k].median()), pooled_mean=float(h[k].mean()), p25=float(h[k].quantile(.25)), p75=float(h[k].quantile(.75)))
        c2.append(r)
    d = (hu.groupby("session")[k].mean() - hc.groupby("session")[k].mean()).dropna()
    c2.append(sess_stats(d, n=len(hu), label=f"C2 {k} tagged minus control hits", unit=unit))
c2x = {"tagged_hits_lead_le_5min_pct": float((hu.lead <= 5).mean() * 100), "tagged_hits_lead_le_15min_pct": float((hu.lead <= 15).mean() * 100),
       "control_hits_lead_le_5min_pct": float((hc.lead <= 5).mean() * 100), "control_hits_lead_le_15min_pct": float((hc.lead <= 15).mean() * 100),
       "tagged_hit_units": int(u.y.sum()), "tagged_hit_sides": len(hu), "control_hit_rows": int(c.y.sum()),
       "tagged_hits_z1_ge3_pct": float((u[u.y].z1 >= 3).mean() * 100), "tagged_all_z1_ge3_pct": float((u.z1 >= 3).mean() * 100),
       "tagged_hits_z1_lt1_pct": float((u[u.y].z1 < 1).mean() * 100), "tagged_all_z1_lt1_pct": float((u.z1 < 1).mean() * 100)}
save("c2_leadtime.csv", pd.DataFrame(c2).round(4)); save("c2_extra.json", c2x)

# ------------------------------------------------------------------ C3 tradability (hs_x proxy only; no quotes pulled)
def trad(d, label):
    sp_bp = 2 * d.hs_x_bp
    gate = (sp_bp <= 30) & (2 * d.hs_x_bp * d.c_ref / 1e4 <= 0.25 * d.one_r)
    return dict(cell=label, n=len(d), sessions=d.session.nunique(), lr8_le_015R_pct=float((d.cost_lr8_R_ref <= 0.15).mean() * 100),
                quote_le_015R_pct=float((d.cost_quote_R_ref <= 0.15).mean() * 100), median_lr8_R=float(d.cost_lr8_R_ref.median()),
                median_quote_R=float(d.cost_quote_R_ref.median()), median_price=float(d.c_ref.median()), median_atr_pct=float(d.atr_pct.median()),
                median_hs_bp=float(d.hs_x_bp.median()), spread_gate_pass_pct=float(gate.mean() * 100), etb_pct=float(d.etb.mean() * 100),
                median_adv20_musd=float(d.adv20.median() / 1e6))
c3 = [trad(u, "C3 tagged names (P0 units)"), trad(u[u.y], "C3 tagged hits"), trad(c, "C3 matched controls (level beside)"),
      trad(c[c.y], "C3 matched-control hits (level beside)")]
for g in KEPT:
    c3.append(trad(u[u.group == g], f"C3 tagged names {g} (breakdown)"))
# per-session stats of the two gate shares for tagged names
for k, f in (("lr8_le_015R", lambda d: d.cost_lr8_R_ref <= 0.15), ("spread_gate", lambda d: (2 * d.hs_x_bp <= 30) & (2 * d.hs_x_bp * d.c_ref / 1e4 <= 0.25 * d.one_r))):
    for nm, d in (("tagged names", u), ("tagged hits", u[u.y])):
        out.append(sess_stats(f(d).groupby(d.session).mean() * 100, n=len(d), label=f"C3 {k} share, {nm}", unit="%"))
save("c3_tradability.csv", pd.DataFrame(c3).round(4))

# ------------------------------------------------------------------ C4 the one trade form
def c4(uu, cc, label, rcol="tf_R_lr8", short_etb=True):
    rows = []
    for side, nm in ((1, "long"), (-1, "short")):
        a = uu[uu.tf_valid & (uu.tf_side == side)]
        b = cc[cc.tf_valid & (cc.tf_side == side)]
        if side == -1 and short_etb:
            a, b = a[a.etb], b[b.etb]
        cm = b.groupby("uid")[rcol].mean()
        a = a.assign(ctl=a.uid.map(cm))
        m = a.dropna(subset=["ctl"]).assign(d=lambda x: x[rcol] - x.ctl)
        r = trade_stats(a, rcol, f"C4 {label} {nm}: tagged, {rcol}")
        r.update(stopped_pct=float(a.tf_stopped.mean() * 100), win_pct=float((a[rcol] > 0).mean() * 100), gross_R=float(a.tf_gross_R.mean()))
        rows.append(r)
        r = trade_stats(b, rcol, f"C4 {label} {nm}: matched controls (same side), {rcol}")
        r.update(stopped_pct=float(b.tf_stopped.mean() * 100), win_pct=float((b[rcol] > 0).mean() * 100), gross_R=float(b.tf_gross_R.mean()))
        rows.append(r)
        r = sess_stats(m.groupby("session").d.mean(), n=len(m), label=f"C4 {label} {nm}: tagged minus matched controls, {rcol}", unit="R")
        r["units_without_same_side_control"] = int(a.ctl.isna().sum())
        rows.append(r)
    return rows
us, cs = u[u.tf_side_src == "c_t30"], c[c.tf_side_src == "c_t30"]
c4r = []
c4r += c4(us, cs, "REGISTERED (side from t-30, shocks from 10:00)")
c4r += c4(us, cs, "REGISTERED cost line LR8-strict", "tf_R_strict")
c4r += c4(us, cs, "REGISTERED cost line at the quote", "tf_R_quote")
c4r += c4(us, cs, "REGISTERED all shorts beside (no etb cut)", short_etb=False)[3:]
c4r += c4(u, c, "BUILDER DEVIATION (09:50-09:59 side from the open included; POST-HOC)")
c4r += c4(u, c, "BUILDER DEVIATION at the quote (POST-HOC)", "tf_R_quote")
# pooled long + borrowable short, registered form
for rcol in ("tf_gross_R", "tf_R_lr8", "tf_R_strict", "tf_R_quote"):
    a = us[us.tf_valid & ((us.tf_side == 1) | us.etb)]
    r = trade_stats(a, rcol, f"C4 REGISTERED long + borrowable short pooled: tagged, {rcol}")
    r.update(stopped_pct=float(a.tf_stopped.mean() * 100)); c4r.append(r)
c4x = {"p0_units": len(u), "side_zero_or_missing": int((u.tf_side == 0).sum()), "valid": int(u.tf_valid.sum()),
       "side_src_open_units": int((u.tf_side_src == "open").sum()), "registered_valid": int(us.tf_valid.sum()),
       "registered_long": int((us.tf_valid & (us.tf_side == 1)).sum()), "registered_short": int((us.tf_valid & (us.tf_side == -1)).sum()),
       "registered_short_etb": int((us.tf_valid & (us.tf_side == -1) & us.etb).sum()),
       "avg_cost_lr8_R": float(us[us.tf_valid].eval("tf_gross_R - tf_R_lr8").mean()), "avg_cost_strict_R": float(us[us.tf_valid].eval("tf_gross_R - tf_R_strict").mean()),
       "avg_cost_quote_R": float(us[us.tf_valid].eval("tf_gross_R - tf_R_quote").mean())}
# by group, registered form, LR8 (breakdown)
bg = []
for g in KEPT:
    for side, nm in ((1, "long"), (-1, "short")):
        a = us[(us.group == g) & us.tf_valid & (us.tf_side == side)]
        if side == -1: a = a[a.etb]
        r = trade_stats(a, "tf_R_lr8", f"C4 {g} {nm} (breakdown)"); bg.append(r)
C4 = pd.DataFrame(c4r)
save("c4_trade_form.csv", C4.round(4)); save("c4_by_group.csv", pd.DataFrame(bg).round(4)); save("c4_extra.json", c4x)
save("c3_session_stats.csv", pd.DataFrame(out).round(4))
pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 110); pd.set_option("display.max_rows", 200)
cols = ["cell", "n", "sessions", "avg", "wo_best", "wo_top2", "best_share", "day_t", "carry_t"]
print(pd.DataFrame(c2)[cols + ["pooled_median", "p25", "p75"]].round(3).to_string()); print(c2x)
print(pd.DataFrame(c3).round(2).T.to_string()); print(pd.DataFrame(out)[cols].round(2).to_string())
print(C4[cols + ["stopped_pct", "win_pct", "gross_R", "units_without_same_side_control"]].round(3).to_string()); print(c4x)
print(pd.DataFrame(bg)[cols].round(3).to_string())
