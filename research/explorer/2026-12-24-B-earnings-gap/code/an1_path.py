"""Analyst 1 (AFTER THE FACT, description only): the no-stop path of loud news gaps from the 10:00 open, always signed WITH the gap.
Groups: V1 (loud, holds), C2 (loud, does not hold; contains V9), V9 (loud, failed gap; signed with the gap, so a minus sign means the fade pays).
Price at HH:MM = last print before that minute (a print may be older if the name did not trade or was halted); 15:55 = the 15:55 bar close, as in PREREG.
Cost = the PREREG round trip for a time exit, on the spreads measured at 10:00 and 15:55 (earlier horizons therefore use the 15:55 exit spread). V9's cost is that of the fade side.
Usage: EG_DATA=<dir> python an1_path.py -> ../results/path.csv, ../charts/path.png. Label: 1-minute event backtest. Educational only - not financial advice."""
import os
import numpy as np, pandas as pd
import score as S
D = S.D; HZ = {"10:05": 34, "10:15": 44, "10:30": 59, "11:00": 89, "12:00": 149, "13:00": 209, "14:00": 269, "15:00": 329, "15:55": 385}; H = list(HZ); IX = list(HZ.values())
def ffill(a): return pd.DataFrame(a).ffill(axis=1).to_numpy()
def labels(T):
    """PREREG earnings label (same steps as s4_labels.py, which only labelled V1 / V2 / V9 rows)."""
    import s4_labels as L4
    G = {k: g for k, g in L4.cal().groupby("sym")}; out = []
    for d, s in zip(T.day, T.sym):
        g = G.get(s); lab = "unknown"
        if g is not None:
            p = L4.PREV[d]; dt = g.date.to_numpy(str); w = g.when.to_numpy(str); src = g.src.to_numpy(str); near = (dt <= d) & (dt >= p)
            ok = near & (((dt == d) & np.isin(w, ["pre", "none"])) | ((dt == p) & np.isin(w, ["post", "none"])) | ((dt > p) & (dt < d)))
            if (near & (w != "none")).any(): ok &= w != "none"
            if ok.any(): lab = "earnings"
            elif not near.any():
                a, b = (str((pd.Timestamp(d) + pd.Timedelta(days=k)).date()) for k in (-120, 120))
                if any(((src == q) & (dt >= a) & (dt < d)).any() and ((src == q) & (dt > d) & (dt <= b)).any() for q in set(src)): lab = "not"
        out.append(lab)
    return np.array(out)
def paths(T):
    P = np.full((len(T), 9), np.nan); M = P.copy()
    for (s, d), g in T.groupby(["src", "day"]):
        z = np.load(f"{D}/day{s}/{d}.npz"); i = g.i.to_numpy(); c = z["c"][np.r_[i, -1]]; o = z["o"][np.r_[i, -1], 30].astype(float); c = ffill(np.where(np.arange(390) < 30, np.nan, c))[:, IX]
        r = (c / o[:, None] - 1) * 1e4; P[g.index] = r[:-1]; M[g.index] = r[-1]
    return P, M
def line(d, v):
    """Day-mean statistics of v (one value per day), plus cost."""
    x = pd.DataFrame(dict(day=d, v=v)).dropna(); g = x.groupby("day").v; m, s = g.mean(), g.sum(); n = len(m); 
    if n < 2: return dict(n=len(x), days=n)
    return dict(n=len(x), days=n, mean=m.mean(), t=m.mean() / (m.std(ddof=1) / np.sqrt(n)), wo_best_day=m.sort_values()[:-1].mean(), best_day_share=s.max() / s.sum() if s.sum() > 0 else np.nan, pooled=x.v.mean(), median_trade=x.v.median())
if __name__ == "__main__":
    A = pd.read_parquet(D + "/trades.parquet"); A = A[A.loud & A.exit.notna()].reset_index(drop=True); W = pd.read_parquet(D + "/trades_v9.parquet"); W = W[W.exit.notna()].reset_index(drop=True)
    A["lab"] = labels(A); k = A.earn.notna(); assert (A.lab[k] == A.earn[k]).all(), "label mismatch"; W["lab"] = W.earn; A["grp"] = np.where(A.hold, "V1", "C2"); W["grp"] = "V9"
    T = pd.concat([A, W], ignore_index=True); T["gs"] = np.sign(T.gap); P, M = paths(T); assert not np.isnan(P[:, -1]).any() and not np.isnan(M).any()
    q = T.kind == "time"; assert np.allclose(T.side[q] * P[q, -1], T.gross[q], atol=.05), "15:55 path must equal the scored gross of unstopped trades"
    g = T.gs.to_numpy()[:, None]; raw, hed = P * g, (P - M) * g; w = T.w.to_numpy()[:, None]; px = T.entry * (1 + P[:, -1] / 1e4)
    T["cb"] = [S.costs(d, s, e, x, "time", a, b, r) for d, s, e, x, a, b, r in zip(T.day, T.side, T.entry, px, T.s10, T.s15, T.ssr)]
    new = T.block != "OLD"; ab = T.gap.abs(); one = {"up gaps": T.gs > 0, "down gaps": T.gs < 0, "earnings": T.lab == "earnings", "not earnings": T.lab == "not", "type unknown": T.lab == "unknown", "gap 5-10%": ab < .1, "gap 10-20%": (ab >= .1) & (ab < .2), "gap 20%+": ab >= .2,
         "down gaps, uptick rule on": (T.gs < 0) & T.ssr.astype(bool), "down gaps, uptick rule off": (T.gs < 0) & ~T.ssr.astype(bool)}
    C = {("all", "new"): new, ("all", "OLD"): ~new, **{("all", b): T.block == b for b in ("N1", "N2", "N3")}, **{(n, "new"): m & new for n, m in one.items()}, **{(n, b): m & (T.block == b) for n, m in one.items() for b in ("N1", "N2", "N3")}}
    R = []
    for gr in ("V1", "C2", "V9"):
        for (cut, bl), m in C.items():
            m = ((T.grp == gr) & m).to_numpy(); d = T.day[m]; fs = -1 if gr == "V9" else 1; cost, cR = line(d, T.cb[m])["mean"], line(d, (T.cb / T.w)[m])["mean"]
            for j, h in enumerate(H):
                for u, X in (("bp", raw), ("bp minus SPY", hed), ("R", raw / w), ("R minus SPY", hed / w)):
                    R.append(dict(group=gr, cut=cut, block=bl, kind="from 10:00", to=h, unit=u, **line(d, X[m, j]), cost=cR if u[0] == "R" else cost, net_t=line(d, fs * X[m, j] - (T.cb / T.w if u[0] == "R" else T.cb)[m]).get("t")))
                    if j and cut == "all" and u[:2] == "bp": R.append(dict(group=gr, cut=cut, block=bl, kind="leg from " + H[j - 1], to=h, unit=u, **line(d, X[m, j] - X[m, j - 1])))
    R = pd.DataFrame(R); sg = np.where(R.group == "V9", -1, 1); R["gross_minus_cost"] = sg * R["mean"] - R.cost      # V9: what the FADE would keep
    R.insert(0, "label", "1-minute event backtest, after the fact"); R.round(4).to_csv(S.RES + "/path.csv", index=False)
    pd.set_option("display.width", 250, "display.max_rows", 999); f = R[R.kind == "from 10:00"]
    print("cells", len(f), "legs", len(R) - len(f), "|t|>=2:", int((f.t.abs() >= 2).sum()), " >=3.3:", int((f.t.abs() >= 3.3).sum())); b = f[(f.unit == "bp minus SPY") & (f.block == "new")]
    print("bp-minus-SPY, new evidence: cells", len(b), "|t|>=2", int((b.t.abs() >= 2).sum()), ">=3.3", int((b.t.abs() >= 3.3).sum()))
    for u in ("bp minus SPY", "bp", "R minus SPY"):
        for gr in ("V1", "C2", "V9"):
            x = f[(f.unit == u) & (f.group == gr) & ((f.cut == "all") | (f.block == "new"))]; x = x.assign(k=x.cut + "|" + x.block, v=x["mean"].map("{:.1f}".format if u[0] == "b" else "{:.3f}".format) + " (" + x.t.map("{:.1f}".format) + ")")
            y = x.pivot(index="k", columns="to", values="v").loc[x.k.unique()]; y["n/days"] = x.drop_duplicates("k").set_index("k").apply(lambda r: f"{r.n}/{r.days}", axis=1); y["cost"] = x.groupby("k").cost.first().round(2); print("\n", u, gr); print(y.to_string())
    print(R[(R.kind != "from 10:00") & (R.block == "new")].round(2).drop(columns=["label", "cost", "gross_minus_cost"]).to_string())
    print(f[(f.group == "V1") & f.cut.isin(["all", "down gaps", "down gaps, uptick rule on", "down gaps, uptick rule off"]) & f.to.isin(["10:15", "15:00", "15:55"]) & (f.unit != "R")].round(3).drop(columns=["label", "kind", "group"]).to_string())
    print(f[(f.cut == "all") & (f.block == "new") & (f.to == "15:55")].round(3).drop(columns="label").to_string())
    for cols, s in (("one-block sets", f[f.block.isin(["N1", "N2", "N3"])]),):
        for u in ("bp", "bp minus SPY", "R", "R minus SPY"):
            z = s[s.unit == u].pivot_table(index=["group", "cut", "to"], columns="block", values="gross_minus_cost"); ok = z[(z > 0).all(axis=1)]; print(f"\n{u}: gross beats cost in all three blocks: {len(ok)} of {len(z)}")
            if len(ok): print(ok.join(f[(f.unit == u) & (f.block == "new")].set_index(["group", "cut", "to"])[["n", "days", "mean", "t", "wo_best_day", "best_day_share", "median_trade", "cost", "net_t"]]).round(2).to_string())
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "DejaVu Sans"; ink, mut = "#191919", "#666666"; mins = np.array([0] + [k + 1 - 30 for k in IX]); fig, ax = plt.subplots(figsize=(10, 5.8), dpi=150); fig.subplots_adjust(left=.075, right=.76, top=.8, bottom=.17); ENDS = []
    for gr, col, nm in (("V1", "#257de0", "Gap held at 10:00\n(the tested rule)"), ("C2", "#f47230", "Gap did not hold\n(everything else)"), ("V9", "#00b894", "Gap clearly failed\n(part of orange)")):
        x = b[(b.group == gr) & (b.cut == "all")]; y = np.r_[0, x["mean"]]; se = np.r_[0, (x["mean"] / x.t).abs()]; (gr == "V1") and ax.fill_between(mins, y - 1.96 * se, y + 1.96 * se, color=col, alpha=.1, lw=0); ax.plot(mins, y, color=col, lw=2, solid_capstyle="round", marker="o", ms=6, mec="white", mew=1.2)
        ENDS.append((y[-1], col, f"{nm}\n{f'{y[-1]:+.0f}'.replace('-', chr(8722))} bp, {x.n.iloc[0]:,} trades"))
    cst = b[(b.group == "V1") & (b.cut == "all")].cost.iloc[0]; ax.axhline(cst, color=mut, lw=1.5, ls=(0, (6, 4)), zorder=1); ax.text(4, cst + 1.5, f"Round-trip cost of the rule: {cst:.0f} bp", color=mut, fontsize=9, va="bottom"); ax.axhline(0, color="#bbbbbb", lw=1)
    pos = []
    for yv, col, tx in sorted(ENDS): pos.append(max(yv, pos[-1] + 13 if pos else -1e9))
    for (yv, col, tx), p in zip(sorted(ENDS), pos): ax.annotate(tx, (mins[-1] + 3, yv), xytext=(mins[-1] + 17, p), color=ink, fontsize=9, va="center", annotation_clip=False, arrowprops=dict(arrowstyle="-", color=col, lw=1.5))
    tk = [0, 30, 60, 120, 180, 240, 300, 355]; ax.set_xticks(tk, ["10:00", "10:30", "11:00", "12:00", "13:00", "14:00", "15:00", "15:55"]); ax.set_xlim(0, 358); ax.grid(axis="y", color="#e8e8e8", lw=.8); ax.set_axisbelow(True); ax.tick_params(colors=mut, length=0, labelsize=9)
    for s in ax.spines.values(): s.set_visible(False)
    fig.text(.03, .935, "News gaps that hold drift only about as much as it costs to trade them", fontsize=13.5, color=ink, weight="bold")
    fig.text(.03, .855, "Average move in the direction of the gap from the 10:00 open, minus the S&P 500's move, in basis points (100 = 1%).\nNo stop, before costs. Shaded: 95% range of the blue line. 5%+ gaps on 5x normal early volume, 2016-2026.", fontsize=9, color=mut, linespacing=1.4)
    fig.text(.03, .03, "1-minute event backtest, looked at after the fact. New York time. 2024-11 to 2025-02 left out.\nEducational only — not financial advice", fontsize=8.5, color=mut); os.makedirs(S.HERE + "/../charts", exist_ok=True); fig.savefig(S.HERE + "/../charts/path.png")
