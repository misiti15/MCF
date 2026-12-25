"""B11 t2: descriptive paths after a morning index spike (PREREG "Descriptive"). No pass route. 10-year index bars, before costs.
Reversal return = return AGAINST the spike, next bar's open -> horizon close, bp (positive = given back). One value per day (SPY, QQQ averaged).
Race: from the trigger close, half the spike given back vs half added, by 15:55, on bar highs/lows; one bar touching both = tie.
Race baseline: same index, year, clock and % distances on every non-spike day; sign random (both signs averaged) or = that day's
own prior 15-minute move. Educational only - not financial advice."""
import numpy as np, pandas as pd, lib
HZ = [15, 30, 60, 120, "1555"]; COST = 3.0; PRIM = ["FIT", "CHECK"]; ST = ["back", "add", "tie", "neither"]
D = {s: lib.bars(s) for s in ("SPY", "QQQ")}
P = {s: {c: lib.wide(D[s], c) for c in "ohlc"} for s in D}
for s in P:                                             # empty bar: high/low = its filled open
    for c in "hl": P[s][c] = P[s][c].fillna(P[s]["o"])
def outcomes(e):
    """adds reversal at each horizon and the 5-minute path (in the spike's direction) out to 235 minutes"""
    out = []
    for r in e.itertuples():
        w = P[r.sym]; o = w["o"].at[r.date, r.close_min]; c = w["c"].loc[r.date]
        d = {f"r{h}": -r.dir * (c[lib.FLAT if h == "1555" else r.close_min + h - 5] / o - 1) * 1e4 for h in HZ}
        d.update({f"p{t}": r.dir * (c[r.close_min + t - 5] / o - 1) * 1e4 for t in range(5, 240, 5)}); out.append(d)
    return pd.concat([e.reset_index(drop=True), pd.DataFrame(out)], axis=1)
def race(H, L, C0, size, sign):
    """H, L: days x bars after the trigger; C0 trigger close; size = spike as a fraction of price; sign = its direction"""
    up = H >= (C0 * (1 + size / 2))[:, None]; dn = L <= (C0 * (1 - size / 2))[:, None]; n = H.shape[1]
    fu = np.where(up.any(1), up.argmax(1), n); fd = np.where(dn.any(1), dn.argmax(1), n)
    fb, fa = np.where(sign > 0, fd, fu), np.where(sign > 0, fu, fd)
    return np.select([(fb == n) & (fa == n), fb == fa, fb < fa], [3, 2, 0], 1)
def stat(x):
    """x: day-indexed series. Trims are in the direction of the mean ('best day' for whichever side it favours)"""
    x = x.dropna(); n = len(x); m = x.mean(); se = x.std() / np.sqrt(n); y = x * np.sign(m)
    return dict(days=n, mean_bp=m, lo95=m - 1.96 * se, hi95=m + 1.96 * se, day_t=m / se, median_bp=x.median(), pct_reversed=100 * (x > 0).mean(),
                mean_wo_best_day=x.drop(y.idxmax()).mean(), best_day=y.idxmax(), best_day_share_pct=100 * y.max() / y.sum())
day = lambda e, c: e.groupby("date")[c].mean()
CELLS = [("W15 k3", 15, 3, None), ("W15 k2.5", 15, 2.5, None), ("W15 k4", 15, 4, None), ("W15 k6", 15, 6, None),
         ("W30 k3", 30, 3, None), ("W30 k4", 30, 4, None), ("W15 size1pct", 15, 0, 0.01)]
E = {n: outcomes(pd.concat([lib.events(s, W, k, D[s], z) for s in D])) for n, W, k, z in CELLS}
e = E["W15 k3"]; e["year"] = e.date.str[:4]; pr = e[e.split.isin(PRIM)]; rc = e[e.split == "RECENT"]
# --- horizons, cuts, years, wider cells
S = {"FIT+CHECK": pr, "FIT": e[e.split == "FIT"], "CHECK": e[e.split == "CHECK"], "RECENT": rc, "RECENT w/o the 2 mornings": rc[~rc.date.isin(lib.DISCOVERY)]}
rows = [dict(cell="W15 k3", sample=s, cut=c, horizon=h, **stat(day(x, f"r{h}"))) for s, a in S.items()
        for c, x in (("all", a), ("up spikes", a[a.dir > 0]), ("down spikes", a[a.dir < 0])) for h in HZ]
rows += [dict(cell="W15 k3", sample=s, cut=i, horizon="1555", **stat(day(a[a.sym == i], "r1555"))) for s, a in S.items() for i in D]
pd.DataFrame(rows).round(2).to_csv(lib.RES + "/t2_horizons.csv", index=False)
pd.DataFrame([dict(year=y, **stat(day(x, "r1555"))) for y, x in e.groupby("year")] +
             [dict(year=y + " w/o the discovery morning", **stat(day(rc[(rc.year == y) & ~rc.date.isin(lib.DISCOVERY)], "r1555"))) for y in ("2025", "2026")]
             ).round(2).to_csv(lib.RES + "/t2_years.csv", index=False)
pd.DataFrame([dict(cell=n, horizon=h, **stat(day(x[x.split.isin(PRIM)], f"r{h}"))) for n, x in E.items() if n != "W15 k3" for h in HZ]
             ).round(2).to_csv(lib.RES + "/t2_cells.csv", index=False)
# --- race and its ordinary-day baseline
R, B = [], []
for r in e.itertuples():
    w = P[r.sym]; cols = list(range(r.close_min, lib.FLAT + 1, 5)); c = w["c"]; size = abs(np.exp(-r.move) - 1)   # spike in dollars / trigger close
    f = lambda idx, sg: race(w["h"].loc[idx, cols].values, w["l"].loc[idx, cols].values, c.loc[idx, r.m].values, size, sg)
    R.append(np.eye(4)[f([r.date], np.array([r.dir]))[0]])
    SP = set(e.date[e.sym == r.sym]) if r.Index == 0 or e.sym[r.Index - 1] != r.sym else SP
    idx = [d for d in c.index if d[:4] == r.year and d not in SP]; sg = np.sign((c.loc[idx, r.m] - c.loc[idx, r.m - 15]).values)
    ran = (np.eye(4)[f(idx, np.ones(len(idx)))] + np.eye(4)[f(idx, -np.ones(len(idx)))]).mean(0) / 2
    k = sg != 0; B.append(np.r_[ran, np.eye(4)[f(idx, sg)][k].mean(0)])
rc4 = pd.DataFrame(np.c_[np.array(R), np.array(B)], columns=ST + ["rand_" + x for x in ST] + ["prior_" + x for x in ST]); e = pd.concat([e, rc4], axis=1)
rows = []
for s, a in {"FIT+CHECK": e[e.split.isin(PRIM)], "RECENT": e[e.split == "RECENT"], "RECENT w/o the 2 mornings": e[(e.split == "RECENT") & ~e.date.isin(lib.DISCOVERY)]}.items():
    for c, x in (("all", a), ("up spikes", a[a.dir > 0]), ("down spikes", a[a.dir < 0]), ("SPY", a[a.sym == "SPY"]), ("QQQ", a[a.sym == "QQQ"])):
        g = x.groupby("date")[list(rc4)].mean(); m = g.mean(); o = dict(sample=s, cut=c, events=len(x), days=len(g))
        for p, lab in (("", "spike"), ("rand_", "ordinary_random_sign"), ("prior_", "ordinary_prior_move_sign")):
            o.update({f"{lab}_{t}_pct": 100 * m[p + t] for t in ST}); o[f"{lab}_back_share_of_decided_pct"] = 100 * m[p + "back"] / (m[p + "back"] + m[p + "add"])
        for lab, q in (("random", "rand_"), ("prior", "prior_")):                                       # (back - add) spike minus baseline, by day
            z = (g.back - g["add"]) - (g[q + "back"] - g[q + "add"]); o[f"t_vs_{lab}"] = z.mean() / (z.std() / np.sqrt(len(z)))
        rows.append(o)
pd.DataFrame(rows).round(2).to_csv(lib.RES + "/t2_race.csv", index=False)
# --- how rare were the two mornings
e["move_bp"] = (e.move.abs() * 1e4); e["mult"] = e.z.abs(); e["back_x_spike"] = e.r1555 / e.move_bp
biggest = {}
for s in P:
    C = np.log(P[s]["c"]); mv = (C - C.shift(3, axis=1)).abs(); biggest[s] = mv[[m for m in mv if m + 5 >= 605 and m + 5 <= 720]].max(axis=1) * 1e4
rows = []
for s in D:
    x = e[e.sym == s]; u = x[x.dir > 0]
    for d in lib.DISCOVERY:
        q = x[x.date == d].iloc[0]; o = dict(sym=s, date=d, dir=q.dir, trigger_close=f"{q.close_min//60}:{q.close_min%60:02d}", spikes=len(x), up_spikes=len(u), sessions=len(P[s]["c"]))
        for c in ("move_bp", "mult", "r1555", "back_x_spike"): o[c] = q[c]; o[c + "_rank"] = int((x[c] > q[c]).sum() + 1); o[c + "_rank_up"] = int((u[c] > q[c]).sum() + 1)
        o["biggest15_bp"] = biggest[s][d]; o["biggest15_rank_all_sessions"] = int((biggest[s] > biggest[s][d]).sum() + 1)
        o["both_bigger_and_more_reversed"] = int(((x.move_bp >= q.move_bp) & (x.r1555 >= q.r1555)).sum()); rows.append(o)
pd.DataFrame(rows).round(2).to_csv(lib.RES + "/t2_two_mornings.csv", index=False)
top = pd.concat([e[e.sym == s].nlargest(12, "r1555") for s in D])[["sym", "date", "dir", "close_min", "move_bp", "mult", "r1555", "back_x_spike"]]; top.round(2).to_csv(lib.RES + "/t2_top_reversals.csv", index=False)
g = e.groupby("date").r1555.mean(); print("day-level reversal rank", {d: (int((g > g[d]).sum() + 1), round(g[d], 1)) for d in lib.DISCOVERY}, "of", len(g), "sessions", len(P["SPY"]["c"]))
# POST HOC: the trigger can fire before the jump is over. Same ranking from the END of the morning's biggest 15-minute move (known only
# in hindsight, so a description, never a trade): from that close, the largest give-back inside 60 minutes and the give-back at 15:55.
rows = []
for s in D:
    w = P[s]; C = np.log(w["c"]); mv = (C - C.shift(3, axis=1))[[m for m in C if m + 5 >= 605 and m + 5 <= 720]]; q = []
    for d, m in mv.abs().idxmax(axis=1).items():
        g = np.sign(mv.at[d, m]); c0 = w["c"].at[d, m]; nx = range(m + 5, m + 65, 5)
        ext = c0 - w["l"].loc[d, nx].min() if g > 0 else w["h"].loc[d, nx].max() - c0
        q.append((d, g, m + 5, abs(mv.at[d, m]) * 1e4, ext / c0 * 1e4, -g * (w["c"].at[d, lib.FLAT] / c0 - 1) * 1e4))
    q = pd.DataFrame(q, columns="date dir close_min big15_bp back60_bp back1555_bp".split()); q["sym"] = s; q["sessions"] = len(q); q["back60_frac"] = q.back60_bp / q.big15_bp
    for c in ("big15_bp", "back60_bp", "back1555_bp", "back60_frac"): q[c + "_rank"] = q[c].rank(ascending=False, method="min").astype(int)
    q["spike_day"] = q.date.isin(set(e.date[e.sym == s])); rows.append(q[q.date.isin(lib.DISCOVERY)])
    print(s, "big jumps (>= 85 bp in 15 min):", len(b := q[q.big15_bp >= 85]), "gave back half within 60 min:", (b.back60_frac >= .5).sum(), "median fraction", round(b.back60_frac.median(), 2), "net given back at 15:55:", (b.back1555_bp > 0).sum())
pd.concat(rows).round(2).to_csv(lib.RES + "/t2_two_mornings_from_peak.csv", index=False)
# --- chart data and chart
T = list(range(5, 235, 5)) + [235]; path = []
for lab, x in (("up", pr[pr.dir > 0]), ("down", pr[pr.dir < 0])):
    g = x.groupby("date")[[f"p{t}" for t in T]].mean(); se = g.std() / np.sqrt(len(g))
    path.append(pd.DataFrame(dict(spike=lab, days=len(g), minutes=T, mean_bp=g.mean().values, lo95=(g.mean() - 1.96 * se).values, hi95=(g.mean() + 1.96 * se).values)))
print(e[e.date.isin(lib.DISCOVERY)][["sym", "date", "r15", "r60", "r1555"] + ST].round(1).to_string())
path = pd.concat(path); path.round(2).to_csv(lib.RES + "/t2_path.csv", index=False)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.size": 17, "font.family": "DejaVu Sans"}); INK, MUT = "#0b0b0b", "#52514e"
fig, ax = plt.subplots(1, 2, figsize=(16, 9), sharey=True, facecolor="#fcfcfb")
for a, lab, col in zip(ax, ("up", "down"), ("#257de0", "#f47230")):
    q = path[path.spike == lab]; t = np.r_[0, q.minutes]; z = lambda v: np.r_[0, v]; a.set_facecolor("#fcfcfb")
    a.axhspan(-COST, COST, color="#d9d8d3", lw=0, zorder=1); a.axhline(0, color=MUT, lw=1, zorder=2)
    a.fill_between(t, z(q.lo95), z(q.hi95), color=col, alpha=.2, lw=0, zorder=3); a.plot(t, z(q.mean_bp), color=col, lw=3.5, zorder=4)
    a.set_title(f"After a jump {'UP' if lab == 'up' else 'DOWN'} ({q.days.iloc[0]} days)", loc="left", fontsize=20, color=INK, weight="bold", pad=12)
    a.set_xticks([0, 60, 120, 180, 235], ["0", "1h", "2h", "3h", "3h55"]); a.set_xlim(0, 235); a.set_xlabel("Time after getting in", color=MUT)
    a.spines[["top", "right"]].set_visible(False); a.spines[["left", "bottom"]].set_color("#c3c2b7"); a.tick_params(colors=MUT, length=0); a.grid(axis="y", color="#e6e5e0", lw=1, zorder=0); a.set_axisbelow(True)
L = np.ceil(max(path.hi95.max(), -path.lo95.min()) / 5) * 5 + 5; ax[0].set_ylim(-L, L)
ax[0].set_ylabel("Average move since getting in\n(bp; 1 bp = 0.01%)", color=MUT)
for a in ax:
    a.text(5, L - .6, "above 0: the jump kept going", color=MUT, va="top"); a.text(5, -L + .6, "below 0: the jump was given back", color=MUT, va="bottom")
fig.text(.02, .975, "After a sharp morning move in SPY / QQQ, what came next?", ha="left", va="top", fontsize=26, weight="bold", color=INK)
size = pr.move.abs().mul(1e4).groupby(pr.date).mean().median()
fig.text(.02, .845, f"Line = average, shading = 95% range, gray strip = cost of one round trip (about 3 bp). The typical jump itself was {size:.0f} bp.\nBoth panels are drawn in the jump's own direction.", color=MUT, fontsize=17, va="bottom", linespacing=1.4)
fig.text(.02, .02, "10-year index bars, 2016 to Oct 2024, before costs. Jump = 15-minute move at least 3x the usual size, 10:05 to 12:00.\nEducational only, not financial advice.", color=MUT, fontsize=14)
fig.tight_layout(rect=(.01, .09, .99, .83)); fig.savefig(lib.HERE + "/../charts/spike_paths.png", dpi=110)
