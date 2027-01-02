"""KH-20 skeptic (meaning lens), script 1. BAR STUDY: Live session bars / 2-year history bars, tiers never mixed.
Educational only - not financial advice. Reads only the builder's scratch tables (no bar pack, no Alpaca).

P1  the 12 pre-registered configurations re-derived from the builder's columns + exact Holm over all 12
P2  KH-04 PH6 ("names gone from the last 20 packs") split by today's list status, by entity
P3  is the tier gap (repeat ratio 1.77 Live vs 1.52 2-year) inside the 2-year tier's own window-to-window swing?
P4  attrition hazard with an honest interval (5 events), cohort check
P7  the dropped names' mover rows against analyst C's quote gate
Run: /home/user/kh20-scratch/venv/bin/python code/skeptic_meaning_1.py
"""
import json
import numpy as np
import pandas as pd
import sys
sys.path.append("/home/user/kh20-scratch/skeptic_meaning_lib")  # scipy only, kept out of the shared venv
from scipy import stats

S = "/home/user/kh20-scratch/build"
RUN = "/home/user/MCF-research/research/kestrel/runs/2027-01-01-KH-survivorship-bend"
OUT = {}


def day_t(d):
    d = np.asarray(d, float)
    d = d[~np.isnan(d)]
    sd = d.std(ddof=1)
    return float(d.mean() / (sd / np.sqrt(len(d)))) if sd > 0 else float("nan")


def wo_best(d, k):
    d = np.asarray(d, float)
    sgn = 1 if d.mean() >= 0 else -1
    o = np.argsort(-sgn * d)
    return float(d[o[k:]].mean())


def block_t(d, b=5):
    d = np.asarray(d, float)
    n = len(d) // b
    m = [d[i * b:(i + 1) * b].mean() for i in range(n)]
    if len(d) - n * b >= 3:
        m.append(d[n * b:].mean())
    elif len(d) - n * b > 0:
        m[-1] = d[(n - 1) * b:].mean()
    return day_t(m)


def rates(u, x, need_rep):
    """per-session R1..R6 for universe suffix x from the builder's columns"""
    m = u[u[f"y_{x}"].notna()].copy()
    for c in (f"y_{x}", f"rep5_{x}", f"top50_or_{x}", f"top50_gap_{x}", f"top50_score_{x}"):
        m[c] = m[c].astype(float)
    m["yr"] = m[f"y_{x}"] * m[f"rep5_{x}"]
    m["yo"] = m[f"y_{x}"] * m[f"top50_or_{x}"]
    m["yg"] = m[f"y_{x}"] * m[f"top50_gap_{x}"]
    m["ys"] = m[f"y_{x}"] * m[f"top50_score_{x}"]
    g = m.groupby("session").agg(n=("symbol", "size"), y=(f"y_{x}", "sum"), rep=(f"rep5_{x}", "sum"), yr=("yr", "sum"),
                                 yo=("yo", "sum"), yg=("yg", "sum"), ys=("ys", "sum"))
    r = pd.DataFrame(index=g.index)
    r["R1"] = 100 * g.y / g.n
    r["R2"] = 100 * g.yr / g.rep
    r["R3"] = r.R2 / r.R1
    r["R4"] = (g.yo / g.y) / (50 / g.n)
    r["R5"] = (g.yg / g.y) / (50 / g.n)
    r["R6"] = 100 * g.ys / g.y
    r["gap_recall"] = 100 * g.yg / g.y
    r["n"] = g.n
    return r


ses = pd.read_csv(f"{S}/sessions.csv")
rep_ok = set(ses[ses.scored_repeat == True].session)
ent = pd.read_csv(f"{S}/entities.csv")

# ---------------------------------------------------------------- P1
ul = pd.read_parquet(f"{S}/universe_live.parquet")
cols2 = ["session", "symbol", "entity", "in_pgone", "gap", "prev_close", "atr14", "adv20", "atr_pct"] + \
        [f"{c}_{x}" for x in ("p", "pg") for c in ("y", "rep5", "top50_or", "top50_gap", "top50_score", "n_E")]
uy = pd.read_parquet(f"{S}/universe_2y.parquet", columns=cols2)
RL = {x: rates(ul, x, True) for x in ("t", "sl", "sr")}
RY = {x: rates(uy, x, True) for x in ("p", "pg")}
cfg = [("L1", RL, "t", "sl", "R1", False), ("L2", RL, "t", "sl", "R2", True), ("L3", RL, "t", "sl", "R3", True),
       ("L4", RL, "t", "sl", "R4", False), ("L5", RL, "t", "sl", "R5", False), ("L6", RL, "t", "sl", "R6", False),
       ("L7", RL, "t", "sr", "R3", True), ("L8", RL, "t", "sr", "R6", False),
       ("Y1", RY, "p", "pg", "R1", False), ("Y2", RY, "p", "pg", "R3", False), ("Y3", RY, "p", "pg", "R5", False),
       ("Y4", RY, "p", "pg", "R6", False)]
rows = []
for name, R, a, b, r, rep in cfg:
    f, s = R[a][r], R[b][r]
    if rep:
        keep = [x for x in f.index if x in rep_ok]
        f, s = f.loc[keep], s.loc[keep]
    d = (f - s).values
    t = day_t(d)
    p = float(2 * stats.t.sf(abs(t), len(d) - 1))
    rows.append(dict(cfg=name, n=len(d), full=f.mean(), surv=s.mean(), d=d.mean(), rel_pct=100 * d.mean() / s.mean(), t=t,
                     p=p, wo1=wo_best(d, 1), wo2=wo_best(d, 2), block_t=block_t(d),
                     best_share=float(np.sign(d.mean()) * (np.sign(d.mean()) * d).max() / abs(d.sum())) if d.sum() != 0 else np.nan,
                     zero_share=float((d == 0).mean())))
c = pd.DataFrame(rows)
o = np.argsort(c.p.values)
holm = np.empty(len(c))
run = 0
for k, i in enumerate(o):
    run = max(run, min(1.0, (len(c) - k) * c.p.values[i]))
    holm[i] = run
c["holm_p"] = holm
pd.set_option("display.width", 250)
print("P1 twelve configurations (d = full - survivor-style)\n", c.round(5).to_string(index=False))
c.to_csv(f"{RUN}/analyst_skeptic_meaning_cells.csv", index=False) if False else None
OUT["P1"] = c.to_dict("records")
# Y3 split: recall part vs pool arithmetic
dr = (RY["p"].gap_recall - RY["pg"].gap_recall).values
print("Y3 recall-only difference (points of gap-list recall): mean %.4f t %.2f" % (dr.mean(), day_t(dr)))
OUT["Y3_recall_only"] = dict(mean=float(dr.mean()), t=day_t(dr))

# ---------------------------------------------------------------- P2  KH-04 PH6 split
good = ses[(ses.good == True)].sort_values("session")
g_to_1223 = good[good.session <= "2026-12-23"].session.tolist()
cut = g_to_1223[-20]
ent["gone20"] = ent.last_pack < cut
dev = uy[(uy.session >= "2025-04-07") & (uy.session <= "2026-05-21")].merge(
    ent[["symbol", "gone20", "list_status", "successor"]], on="symbol", how="left")
print("\nP2 DEV sessions:", dev.session.nunique(), "cut date (20th-last good session to 12-23):", cut)


def pooled(x):
    rp = x[x.rep5_p == 1]
    return dict(names=int(x.symbol.nunique()), rows=len(x), base=100 * x.y_p.mean(), rep_rows=len(rp),
                rep_rate=100 * rp.y_p.mean() if len(rp) else np.nan,
                ratio=(rp.y_p.mean() / x.y_p.mean()) if len(rp) and x.y_p.mean() > 0 else np.nan)


def grp(x):
    if not x.gone20:
        return "still in last 20 packs"
    if x.list_status == "active":
        return "gone20, ACTIVE on 2027-01-02 list"
    if x.list_status == "inactive":
        return "gone20, inactive on list"
    return "gone20, off list, rename carried" if isinstance(x.successor, str) else "gone20, OFF list (dead)"


dev["grp"] = dev.apply(grp, axis=1) if False else np.where(~dev.gone20, "still in last 20 packs",
    np.where(dev.list_status == "active", "gone20, ACTIVE on 2027-01-02 list",
    np.where(dev.list_status == "inactive", "gone20, inactive on list",
    np.where(dev.successor.notna(), "gone20, off list, rename carried", "gone20, OFF list (dead)"))))
t2 = {"gone20 all": pooled(dev[dev.gone20])}
for k, x in dev.groupby("grp"):
    t2[k] = pooled(x)
print(pd.DataFrame(t2).T.round(3).to_string())
OUT["P2"] = t2
# why are the "active" gone20 names gone from the packs? last 20-session profile from entities
q = ent[ent.symbol.isin(dev[dev.grp == "gone20, ACTIVE on 2027-01-02 list"].symbol.unique())]
print("active-but-gone20 names: n %d; last10 true range %% median %.2f (pack screen ~1%%); last_pack median %s; share with last10_tr < 1.0: %.2f"
      % (len(q), q.last10_tr_pct.median(), q.last_pack.sort_values().iloc[len(q) // 2], (q.last10_tr_pct < 1.0).mean()))
OUT["P2_quiet_profile"] = dict(n=len(q), last10_tr_med=float(q.last10_tr_pct.median()), share_lt1=float((q.last10_tr_pct < 1.0).mean()),
                               share_lt1p2=float((q.last10_tr_pct < 1.2).mean()))
# entity-level view of the dead gone20 names and of the quiet ones: repeat rows, repeats, per-name ratio
for gname in ("gone20, OFF list (dead)", "gone20, ACTIVE on 2027-01-02 list"):
    x = dev[dev.grp == gname]
    pn = x.groupby("symbol").apply(lambda z: pd.Series(dict(rows=len(z), movers=z.y_p.sum(), rep_rows=(z.rep5_p == 1).sum(),
                                                            repeats=((z.rep5_p == 1) & (z.y_p == 1)).sum())))
    pn["rep_rate"] = 100 * pn.repeats / pn.rep_rows.replace(0, np.nan)
    pn["base"] = 100 * pn.movers / pn.rows
    top = pn.sort_values("rep_rows", ascending=False)
    share_top5 = top.repeats.head(5).sum() / max(1, top.repeats.sum())
    # leave-one-name-out range of the pooled ratio
    loo = []
    for s_ in pn.index:
        z = pn.drop(s_)
        loo.append((z.repeats.sum() / z.rep_rows.sum()) / (z.movers.sum() / z.rows.sum()))
    print(f"{gname}: names {len(pn)}, names with a repeat row {(pn.rep_rows > 0).sum()}, top-5 names' share of repeats {share_top5:.2f}, "
          f"leave-one-out ratio {min(loo):.2f}..{max(loo):.2f}")
    if len(pn) <= 12:
        print(pn.round(2).to_string())
    OUT[f"P2_entity_{gname}"] = dict(names=len(pn), loo_min=float(min(loo)), loo_max=float(max(loo)), top5_share=float(share_top5))
# day-clustered: per-session A5-style difference (repeat rate of group - base of group) is too thin; instead
# per-session repeat rate of quiet-gone vs still-there repeat rows
for gname in ("gone20, OFF list (dead)", "gone20, ACTIVE on 2027-01-02 list"):
    a = dev[(dev.grp == gname) & (dev.rep5_p == 1)].groupby("session").y_p.mean()
    b = dev[(dev.grp == "still in last 20 packs") & (dev.rep5_p == 1)].groupby("session").y_p.mean()
    d = (100 * (a - b.reindex(a.index))).dropna().values
    print(f"  per-session repeat rate, {gname} minus still-there: sessions {len(d)}, mean {d.mean():+.2f} pts, day t {day_t(d):.2f}, "
          f"w/o best {wo_best(d, 1):+.2f}, w/o top 2 {wo_best(d, 2):+.2f}")
    OUT[f"P2_dayt_{gname}"] = dict(n=len(d), mean=float(d.mean()), t=day_t(d), wo1=wo_best(d, 1), wo2=wo_best(d, 2))

# ---------------------------------------------------------------- P3 tier gap vs window swing
r3 = RY["p"].R3.sort_index()
W = 52
roll = r3.rolling(W).mean().dropna()
live3 = RL["t"].R3.loc[[x for x in RL["t"].index if x in rep_ok]]
print("\nP3 2-year PACK repeat ratio, mean of sessions %.4f; rolling %d-session window means: min %.3f p10 %.3f median %.3f p90 %.3f max %.3f"
      % (r3.mean(), W, roll.min(), roll.quantile(.1), roll.median(), roll.quantile(.9), roll.max()))
print("   Live TRUE (52 sessions) %.4f; share of 2-year windows >= Live value: %.3f; non-overlapping 52-blocks: %s"
      % (live3.mean(), (roll >= live3.mean()).mean(), [round(r3.iloc[i:i + W].mean(), 3) for i in range(0, len(r3) - W + 1, W)]))
print("   last 52 sessions of the 2-year tier (to 2026-10-05): %.3f ; last 88: %.3f" % (r3.iloc[-52:].mean(), r3.iloc[-88:].mean()))
# Welch t Live vs 2y sessions
tt = stats.ttest_ind(live3.values, r3.values, equal_var=False)
print("   Welch t Live sessions vs all 2-year sessions: t %.2f p %.4f ; vs last 88: t %.2f" % (tt.statistic, tt.pvalue,
      stats.ttest_ind(live3.values, r3.iloc[-88:].values, equal_var=False).statistic))
# A5 difference too
a5y = (RY["p"].R2 - RY["p"].R1).sort_index()
a5l = (RL["t"].R2 - RL["t"].R1).loc[live3.index]
ra5 = a5y.rolling(W).mean().dropna()
print("   A5 (repeat - base, pts): 2y mean %.3f, rolling-52 range %.2f..%.2f; Live %.3f; share of windows >= Live %.3f"
      % (a5y.mean(), ra5.min(), ra5.max(), a5l.mean(), (ra5 >= a5l.mean()).mean()))
OUT["P3"] = dict(y_mean=float(r3.mean()), roll_min=float(roll.min()), roll_max=float(roll.max()), roll_p90=float(roll.quantile(.9)),
                 live=float(live3.mean()), share_ge=float((roll >= live3.mean()).mean()), last52=float(r3.iloc[-52:].mean()),
                 last88=float(r3.iloc[-88:].mean()), welch_t=float(tt.statistic),
                 blocks=[float(r3.iloc[i:i + W].mean()) for i in range(0, len(r3) - W + 1, W)],
                 a5_y=float(a5y.mean()), a5_live=float(a5l.mean()), a5_roll_max=float(ra5.max()), a5_share_ge=float((ra5 >= a5l.mean()).mean()))

# ---------------------------------------------------------------- P4 attrition hazard
ul["dropped"] = ~ul.in_slist.astype(bool)
first = ul[ul.session == ul.session.min()]
ever = ul.entity.nunique()
k = int(ul[ul.dropped].entity.nunique())
lo, hi = stats.chi2.ppf(.025, 2 * k) / 2, stats.chi2.ppf(.975, 2 * k + 2) / 2
n_first = len(first)
k_first = int(first.dropped.sum())
lo1, hi1 = stats.chi2.ppf(.025, 2 * k_first) / 2, stats.chi2.ppf(.975, 2 * k_first + 2) / 2
print("\nP4 cohort 2026-10-06: %d eligible names, %d off the 2027-01-02 list = %.2f%% in 57 sessions (exact Poisson 95%%: %.2f%%..%.2f%%)"
      % (n_first, k_first, 100 * k_first / n_first, 100 * lo1 / n_first, 100 * hi1 / n_first))
mean_nE = ul.groupby("session").size().mean()
print("   all sessions: %d dropped entities of %d ever eligible (mean n_E %.0f); Poisson 95%% for 5 events: %.2f..%.2f"
      % (k, ever, mean_nE, lo, hi))
# distance of the 2-year tier from its pull (2026-11-17): first session 2025-04-07 ~ 19.4 months, mid ~ 10.5 months
per_q_pt, per_q_lo, per_q_hi = k_first / n_first, lo1 / n_first, hi1 / n_first  # per ~2.7 months (57 sessions ~ 0.9 quarter)
scale_q = 63 / 57
for lab, months in (("2-year tier far end (2025-04, 19.4 months before the pull)", 19.4), ("2-year tier middle (10 months)", 10.0),
                    ("KH-04 DEV mid-point (13 months)", 13.0)):
    qn = months / 3
    print("   MODEL missing share at %s: %.1f%% (%.1f%%..%.1f%%)" % (lab, 100 * per_q_pt * scale_q * qn, 100 * per_q_lo * scale_q * qn,
                                                                   100 * per_q_hi * scale_q * qn))
OUT["P4"] = dict(n_first=n_first, k_first=k_first, pct=100 * k_first / n_first, lo=100 * lo1 / n_first, hi=100 * hi1 / n_first,
                 k_all=k, ever=int(ever), per_quarter_pct=[100 * per_q_lo * scale_q, 100 * per_q_pt * scale_q, 100 * per_q_hi * scale_q])
# model bias range for the repeat rate: missing share x (rate gap), rate gap candidates
gaps = {"Live dropped (0 of 8, one stock) vs kept 7.27": -7.27, "P-GONE 6.28 vs 6.37": -0.09,
        "dead gone20 names all sessions 6.55 vs 6.29": 0.26, "KH-04 lead as published 9.64 vs 6.36": 3.28}
for lab, g_ in gaps.items():
    for share in (per_q_lo * scale_q * 19.4 / 3, per_q_pt * scale_q * 19.4 / 3, per_q_hi * scale_q * 19.4 / 3):
        pass
    sh = [per_q_lo * scale_q * 19.4 / 3, per_q_pt * scale_q * 19.4 / 3, per_q_hi * scale_q * 19.4 / 3]
    print("   MODEL repeat-rate bias at the far end, gap %s: %+.3f pts (%+.3f..%+.3f) = %+.1f%% (%+.1f%%..%+.1f%%) of 6.37"
          % (lab, sh[1] * g_, sh[0] * g_, sh[2] * g_, 100 * sh[1] * g_ / 6.37, 100 * sh[0] * g_ / 6.37, 100 * sh[2] * g_ / 6.37))
    OUT.setdefault("P4_model", {})[lab] = [sh[0] * g_, sh[1] * g_, sh[2] * g_]

# ---------------------------------------------------------------- P7 dropped movers vs C's quote gate
qc = pd.read_csv(f"{RUN}/analyst_c/ph_c1_quotes.csv")
dm = ul[ul.dropped & ((ul.y_t == 1) | (ul.top50_score_t == 1) | (ul.top50_gap_t == 1) | (ul.top50_or_t == 1))][
    ["session", "symbol", "y_t", "y_up_t", "y_dn_t", "top50_score_t", "top50_or_t", "top50_gap_t", "gap", "or20", "mv_up", "mv_dn", "atr_pct"]]
dm = dm.merge(qc[qc.role == "dropped"][["session", "symbol", "spread_bp", "spread_frac_stop", "pass_30bp", "pass_gate"]], on=["session", "symbol"], how="left")
print("\nP7 dropped names' list rows (Live session bars) with analyst C's 09:50 quote gate\n", dm.round(3).to_string(index=False))
OUT["P7"] = dm.to_dict("records")
mv = dm[dm.y_t == 1]
print("   movers %d, of which pass 30 bp %d, pass both gates %d" % (len(mv), int(mv.pass_30bp.sum()), int(mv.pass_gate.sum())))

json.dump(OUT, open(f"{RUN}/skeptic_meaning/p1_p7.json", "w"), indent=1, default=str)
