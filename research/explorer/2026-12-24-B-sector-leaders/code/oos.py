"""B4 task OOS: the one run that opens VALID / TEST. Primary test, the two frozen finalists against every PREREG bar, T2 survivors (none), chart.
No other config is scored. 10-year ETF bars, event-study returns. Educational only - not financial advice."""
import json, os
import numpy as np, pandas as pd
import lib
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
CS = {630: "10:30", 690: "11:30", 780: "13:00"}; HALT = ["2020-03-09", "2020-03-12", "2020-03-16", "2020-03-18"]
r2 = lambda x: round(float(x), 2); r4 = lambda x: round(float(x), 4)
F = json.load(open(f"{lib.RES}/finalists.json")); assert len(F["finalists"]) == 2 and F["t2_survivors"] == []   # part (3): no T2 survivor, nothing to score
d = lib.load("ALL"); d = d[d.c.isin(CS) & (d.group == "CORE")].copy()
assert not ((d.date >= "2024-11-01") & (d.date < "2025-04-01")).any() and d.date.min() >= "2016-04-01"
PER = {"ALL": lambda i: i > "", "FIT": lambda i: i < "2022", "UNSEEN": lambda i: i < "2021", "VALID": lambda i: (i >= "2022") & (i < "2024-11"), "TEST": lambda i: i >= "2025-04"}
P = {l: lib.pick(d, l).set_index(["date", "c"]) for l in ("leader", "laggard")}
spy = d.drop_duplicates("date").set_index("date").spy_day
# ---- 1. primary (same definition as t1_fit.py)
def prim(entry):
    o = {l: pd.DataFrame({"g": lib.gross(p, "hed", "eod", entry), "k": p.cost_h, "sf": p.cost_h_sf}).assign(gR=lambda x: x.g / p.r_unit, kR=lambda x: x.k / p.r_unit, sfR=lambda x: x.sf / p.r_unit) for l, p in P.items()}
    j = o["leader"].join(o["laggard"], lsuffix="_a", rsuffix="_b", how="inner").dropna(); x = {}
    for n, w in (("gap", (1, -1, 1, 1)), ("leader leg", (1, 0, 1, 0)), ("laggard leg", (0, -1, 0, 1))):
        x[n] = pd.DataFrame({k: (w[0] * j[k + "_a"] + w[1] * j[k + "_b"]) if k[0] == "g" else (w[2] * j[k + "_a"] + w[3] * j[k + "_b"]) for k in ("g", "k", "sf", "gR", "kR", "sfR")})
    return x
def line(x, part, entry, cut):
    m, se, t = lib.nw_t(x.g); s = lib.summary(x.g); K = x.k.mean(); lo, hi = m - 1.96 * se, m + 1.96 * se; b = 1 if m >= 0 else -1; q = lib.summary(b * x.g)
    tag = "TOO SMALL TO TRADE" if lo > -K and hi < K else "TRADABLE SIZE" if lo > K or hi < -K else "SIZE UNRESOLVED"
    return dict(part=part, entry=entry, cut=cut, days=len(x), m_bp=r2(m), nw_se=r2(se), nw_t=r2(t), lo95=r2(lo), hi95=r2(hi), K_full=r2(K), K_sf=r2(x.sf.mean()), follow_sf_bp=r2(m - x.sf.mean()), follow_full_bp=r2(m - K), fade_sf_bp=r2(-m - x.sf.mean()), fade_full_bp=r2(-m - K),
        m_R=r4(x.gR.mean()), K_R=r4(x.kR.mean()), K_sf_R=r4(x.sfR.mean()), day_t=r2(s["t"]), wo_best1=r2(s["wo1"]), wo_best2=r2(s["wo2"]), best_share_in_sign_of_m=r2(q["best_share"]), sign_m_wo_its_best2=r2(b * q["wo2"]), detect_2p8=r2(2.8 * se), size_tag=tag)
rows = []; D = {}
for e, nm in (("e", "main"), ("imm", "immediate"), ("late", "late")):
    x = prim(e)
    for part, j in x.items():
        a = j.groupby(level="date").mean(); i = a.index; D[part, nm] = a
        rows += [line(a[f(i)], part, nm, k) for k, f in PER.items()] + [line(a[~i.isin(HALT)], part, nm, "ALL w/o 4 halt days")]
        if part == "gap":
            u = spy.reindex(i); rows += [line(a[u > 0], part, nm, "SPY-up days"), line(a[u < 0], part, nm, "SPY-down days")]
            rows += [line(j.xs(c, level="c"), part, nm, f"ALL c={CS[c]}") for c in CS]
        if nm == "main": rows += [line(a[i.str[:4] == y], part, nm, y) for y in sorted(set(i.str[:4]))]
T = pd.DataFrame(rows); g = T[T.part == "gap"].set_index(["entry", "cut"])
old = pd.read_csv(f"{lib.RES}/t1_primary_fit.csv").set_index(["entry", "cut"])
for e in ("main", "immediate", "late"):
    for a, b in (("FIT", "ALL FIT"), ("UNSEEN", "UNSEEN 2016-04..2020-12")): assert abs(g.loc[(e, a), "m_bp"] - old.loc[(e, b), "m_bp"]) < .011 and g.loc[(e, a), "days"] == old.loc[(e, b), "days"]
t, tl = g.nw_t["main", "ALL"], g.nw_t["late", "ALL"]; s3 = np.sign([g.m_bp["main", k] for k in ("FIT", "VALID", "TEST")]); sg = np.sign(t)
verdict = "NO EFFECT SEEN" if abs(t) < 2 else "UNSTABLE" if not (s3 == sg).all() else ("PERSISTS" if sg > 0 else "REVERTS")
if verdict != "NO EFFECT SEEN" and not (np.sign(tl) == sg and abs(tl) >= 2): verdict += " (NOT CONFIRMED with the late entry)"
T["verdict"] = np.where((T.part == "gap") & (T.entry == "main") & (T.cut == "ALL"), verdict + " / " + g.size_tag["main", "ALL"], ""); T.to_csv(f"{lib.RES}/primary.csv", index=False)
# ---- 2. finalists. Bars without a stated sample are judged on ALL days; the VALID + TEST value is printed beside them.
bars, per = [], []
for f in F["finalists"]:
    ho, s, fm = f["id"].split("|")[4], f["side"], f["id"].split("|")[2]; e = d[(d.c == f["c_minutes"])]; x = lib.pick(e, f["leg"]); x = x[x.z.abs() >= 2].set_index("date")
    k = "cost_h" if fm == "hed" else "cost"; gr = lambda form, en="e": s * lib.gross(x, form, ho, en); n = (gr(fm) - x[k]).dropna(); i = n.index; ru = x.r_unit.reindex(i)
    S = {"finalist": n, "finalist before cost": gr(fm).reindex(i), "finalist spread+fees only": (gr(fm) - x[k + "_sf"]).reindex(i), "finalist immediate entry": (gr(fm, "imm") - x[k]).reindex(i), "finalist late entry": (gr(fm, "late") - x[k]).reindex(i),
         "hedged twin before cost": gr("hed").reindex(i), "hedged twin spread+fees only": (gr("hed") - x.cost_h_sf).reindex(i), "hedged twin full cost": (gr("hed") - x.cost_h).reindex(i)}
    el = e[e.elig].assign(r=lambda q: s * lib.gross(q, fm, ho)); el = el[el.date.isin(i)]; oth = el[el.sym.values != x.sym.reindex(el.date).values].groupby("date").r.mean().reindex(i)
    S["finalist minus other sectors, same minute"] = S["finalist before cost"] - oth
    P2 = {**PER, "VALID+TEST": lambda q: q >= "2022"}; cut = {a: h(i) for a, h in P2.items()} | {"ALL w/o 4 halt days": ~i.isin(HALT), "SPY-up days": (spy.reindex(i) > 0).values, "SPY-down days": (spy.reindex(i) < 0).values} | {y: i.str[:4] == y for y in sorted(set(i.str[:4]))}
    M = {}
    for a, v in S.items():
        for b, w in cut.items():
            q, z = lib.summary(v[w]), lib.summary((v / ru)[w]); M[a, b] = q | {"R": z["mean"], "Rt": z["t"]}
            per.append(dict(finalist=f["id"], series=a, cut=b, days=q["n"], mean_bp=r2(q["mean"]), se=r2(q["se"]), day_t=r2(q["t"]), wo_best1=r2(q["wo1"]), wo_best2=r2(q["wo2"]), best_share=r2(q["best_share"]), mean_R=r4(z["mean"]), R_day_t=r2(z["t"]), R_wo_best1=r4(z["wo1"]), detect_pass=r2(3.94 * q["se"]), detect_promising=r2(3.08 * q["se"])))
    A, O, tw = M["finalist", "ALL"], M["finalist", "VALID+TEST"], M["hedged twin before cost", "VALID+TEST"]
    assert abs(M["finalist", "FIT"]["mean"] - f["full_cost"]["bp"]) < .006 and M["finalist", "FIT"]["n"] == f["fit"]["days"]
    ym = n.groupby(i.str[:4]).mean(); by = n.groupby(i.str[:4]).sum().idxmax(); wy = n[i.str[:4] != by].mean(); mm = lambda a, b: M[a, b]["mean"]
    B = [(f"{p} mean full cost bp", mm("finalist", p), "> 0", mm("finalist", p) > 0, "period") for p in ("FIT", "UNSEEN", "VALID", "TEST")]
    B += [("VALID+TEST day t full cost", O["t"], ">= 3.1 (PROMISING 2.24)", O["t"] >= 3.1, "t")]
    for lab, q, use in (("ALL", A, 1), ("VALID+TEST, shown only", O, 0)): B += [(f"w/o best day bp, {lab}", q["wo1"], "> 0", q["wo1"] > 0, use), (f"w/o best 2 days bp, {lab}", q["wo2"], "> 0", q["wo2"] > 0, use), (f"best-day share, {lab}", q["best_share"], "< 0.5", q["best_share"] < .5, use)]
    B += [("calendar years positive", (ym > 0).sum(), ">= 7 of 11", (ym > 0).sum() >= 7, 1), (f"w/o best year ({by}) bp", wy, "> 0", wy > 0, 1)]
    for c in ("before cost", "full cost"): B += [(f"hedged twin {q}, {c} bp", mm("hedged twin " + c, q), "> 0", mm("hedged twin " + c, q) > 0, int(c == "full cost")) for q in ("SPY-up days", "SPY-down days")]
    o = "finalist minus other sectors, same minute"; B += [("beats other sectors, same minute, ALL bp", mm(o, "ALL"), "> 0", mm(o, "ALL") > 0, 1), ("beats other sectors, VALID+TEST, shown only", mm(o, "VALID+TEST"), "> 0", mm(o, "VALID+TEST") > 0, 0)]
    B += [("late entry full cost, ALL bp", mm("finalist late entry", "ALL"), "> 0", mm("finalist late entry", "ALL") > 0, 1), ("late entry full cost, VALID+TEST, shown only", mm("finalist late entry", "VALID+TEST"), "> 0", mm("finalist late entry", "VALID+TEST") > 0, 0)]
    drift = not (tw["mean"] > 0 and tw["t"] >= 2); B += [("hedged twin VALID+TEST before cost bp", tw["mean"], "> 0", tw["mean"] > 0, "drift"), ("hedged twin VALID+TEST before cost day t", tw["t"], ">= 2", tw["t"] >= 2, "drift")]
    miss = sum(1 for b in B if b[4] == 1 and not b[3]); allper = all(b[3] for b in B if b[4] == "period")
    v = "PASS" if allper and O["t"] >= 3.1 and not miss and not drift else "PROMISING" if allper and O["t"] >= 2.24 and miss + drift <= 1 else "FAIL"; v += " / MARKET DRIFT" if drift else ""
    bars += [dict(finalist=f["id"], bar=b[0], value=round(float(b[1]), 3), needs=b[2], met="yes" if b[3] else "no", counts_in_verdict="no" if b[4] == 0 else "yes", verdict=v) for b in B]
pd.DataFrame(bars).to_csv(f"{lib.RES}/finalists_scored.csv", index=False); pd.DataFrame(per).to_csv(f"{lib.RES}/finalists_by_period.csv", index=False)
# ---- 3. chart
INK, MUT, BLUE, RED = "#0b0b0b", "#52514e", "#2a78d6", "#e34948"; plt.rcParams["font.family"] = "DejaVu Sans"
yrs = [c for c in g.loc["main"].index if c.isdigit()]; q = pd.concat([g.loc["main"].loc[yrs], g.loc["main"].loc[["ALL"]]]); xs = np.r_[np.arange(len(yrs)), len(yrs) + .7]; K = q.K_full.iloc[-1]
fig, ax = plt.subplots(figsize=(11, 6.4), facecolor="#fcfcfb"); ax.set_facecolor("#fcfcfb"); fig.subplots_adjust(left=.085, right=.80, top=.80, bottom=.17)
ax.axhline(0, color="#a5a39c", lw=1)
for v in (K, -K): ax.axhline(v, color=RED, lw=1.8, ls=(0, (5, 3)))
ax.vlines(xs, q.lo95, q.hi95, color=BLUE, lw=2); ax.plot(xs[:-1], q.m_bp[:-1], "o", color=BLUE, ms=9, mec="#fcfcfb", mew=1.5); ax.plot(xs[-1:], q.m_bp[-1:], "D", color=BLUE, ms=10, mec="#fcfcfb", mew=1.5)
for a, m in zip(xs, q.m_bp): ax.annotate((f"{m:+.1f}" if a < len(yrs) else f"{m:+.2f}").replace("-", "\u2212"), (a, m), xytext=(8, 0), textcoords="offset points", va="center", fontsize=9.5, color=INK)
ax.axvline(len(yrs) + .05, color="#e1e0d9", lw=1); lim = max(20, np.ceil(max(q.hi95.max(), -q.lo95.min(), K) / 5) * 5 + 1); ax.set_ylim(-lim, lim); ax.set_xlim(-.6, xs[-1] + .75)
lab = {"2016": "2016\nfrom Apr", "2024": "2024\nto Oct", "2025": "2025\nfrom Apr", "2026": "2026\nto Dec"}; ax.set_xticks(xs, [lab.get(y, y) for y in yrs] + ["All\nyears"]); ax.tick_params(length=0, colors=MUT, labelsize=10)
ax.set_ylabel("Leader minus laggard, basis points per day\n(100 basis points = 1%)", color=MUT, fontsize=10); [ax.spines[k].set_visible(False) for k in ax.spines]; ax.grid(axis="y", color="#e1e0d9", lw=.6); ax.set_axisbelow(True)
R = lambda y, s: ax.annotate(s, (1, y), xycoords=("axes fraction", "data"), xytext=(8, 0), textcoords="offset points", va="center", fontsize=9.5, color=INK, annotation_clip=False)
R(K, f"Cost of the trade: {K:.1f}\nAbove this line, following\nthe leader would pay"); R(-K, "Below this line, betting\nthe gap closes would pay"); R(0, "Zero: no edge\nin either direction")
fig.text(.085, .945, "Sector leaders do not pull far enough ahead to pay for the trade" if q.size_tag.iloc[-1].startswith("TOO") else "Do sector leaders keep leading? Gap by year against its cost", fontsize=15, weight="bold", color=INK)
fig.text(.085, .865, "Rest-of-day return of the leading sector ETF minus the lagging one, market move removed, before costs.\nRanked at 10:30, 11:30 and 13:00, held to 15:55. Dot = average day; bar = 95% range.", fontsize=10.5, color=MUT, linespacing=1.4)
fig.text(.085, .03, "10-year ETF bars, 2016-04 to 2026-12-23; Nov 2024 to Mar 2025 left out. Educational only - not financial advice", fontsize=9, color=MUT)
os.makedirs(lib.HERE + "/../charts", exist_ok=True); fig.savefig(lib.HERE + "/../charts/primary_by_year.png", dpi=200, facecolor=fig.get_facecolor())
if __name__ == "__main__":
    pd.set_option("display.width", 330, "display.max_columns", 60, "display.max_rows", 400); print(verdict); print(T.drop(columns="verdict").to_string()); b = pd.DataFrame(bars); print(b.to_string())
    z = pd.DataFrame(per); print(z[~z.cut.str.isdigit() | z.series.isin(["finalist"])].drop(columns="finalist").to_string())
