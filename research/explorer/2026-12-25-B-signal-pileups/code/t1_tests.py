"""B12 main tests P1-P4, the listed descriptive cuts, RECENT apart, and the chart. Usage: python t1_tests.py smoke | main | cuts | recent | chart (real modes need the FIT finalists on file: the plan's reading order). Educational only - not financial advice."""
import sys
from pathlib import Path
import numpy as np, pandas as pd, lib
from scipy import stats as st
MODE = sys.argv[1]; SM = MODE == "smoke"; HERE = Path(__file__).resolve().parents[1]; RES = lib.DATA / "t1_smoke" if SM else HERE / "results"; RES.mkdir(exist_ok=True)
if not SM: assert any("finalist" in f.name.lower() for f in (HERE / "results").iterdir()), "finalists not written yet: P1 / P2 may not be read"
E, B = lib.load(); ALL3 = lib.MAIN + ("RECENT",); REC = ("RECENT",); Q = lib.pool(E, B); QR = lib.pool(E, B, REC); rng = np.random.default_rng(5); rows = []
def ev(periods=lib.MAIN, **k):
    V = lib.events(E, periods=periods, **k)
    if SM:                                                                       # made-up events: random pile-free bars, random side
        P = QR if periods == REC else Q; P = P[P.period.isin(periods) & ~P.date.isin(E[E.n >= 50].date)]; f = P.sample(frac=1, random_state=len(V)).drop_duplicates("date").head(len(V)); n = len(f); side = rng.choice([-1, 1], n)
        V = f[["date", "day", "bar", "minute", "period", "rg", "year", "l30"]].assign(side=side, n=rng.integers(50, 200, n), share=rng.random(n), id="x", mech=rng.choice(["a", "b"], n), ran=(side * np.sign(f.l30)).astype(int)).sort_values("date").reset_index(drop=True)
    return lib.with_match_vars(V, B)
def add(test, cut, sample, r, **k):
    rows.append(dict(test=test, cut=cut, sample=sample) | k | {a: r.get(a) for a in ("mean", "se", "t", "p", "lo", "hi", "days", "n", "sd", "wo_best", "best_day", "best_share", "left_out", "control_days", "max_reuse")})
def p1(V, cut, sample, h=60, sym="SPY"): add("P1", cut, sample, lib.day_mean(V.side * lib.fwd(V.date, V.minute, h, sym), V.date), horizon=h, sym=sym)
def p2(V, cut, sample, h=60, sym="SPY", by=None, on=lib.MATCH, name="P2"):
    V = V.reset_index(drop=True); C, G = lib.controls(V, QR if (V.period == "RECENT").all() else Q, on=on); r, F = lib.excess(V, C, G, h, by=by, sym=sym)
    if by is None: d = lib.day_mean(F.excess, F.date); r |= {a: d[a] for a in ("wo_best", "best_day", "best_share")}
    k = (G.dist <= lib.MAXDIST).to_numpy(); s = G[k][lib.MATCH].mul(V.side[k], axis=0).mean(); add(name, cut, sample, r, horizon=h, sym=sym); rows[-1] |= {f"gap_{m}": s[m] for m in lib.MATCH} | dict(dist=G.dist[k].median()); return F
def both(V, cut, sample, **k):
    if len(V) < 10: return print("skipped, fewer than 10 events:", cut, sample, len(V))
    p1(V, cut, sample, **k); p2(V, cut, sample, **k)
def p4(V, sample):
    """rank correlation of the signed 60 minutes with pile size; size as in the plan (share of the rule with the largest count), and the largest share as lib.events reports it"""
    x = pd.Series(V.side * lib.fwd(V.date, V.minute), index=V.index); own = V.share if SM else V.merge(E[E.kind == "fresh"][["date", "bar", "side", "id", "share"]].rename(columns=dict(share="own")), on=["date", "bar", "side", "id"], how="left", validate="1:1").own
    assert own.notna().all(); print(sample, "largest rule's share differs from the largest share on", int((own != V.share).sum()), "of", len(V))
    for nm, z in (("share of eligible names, largest rule", own), ("largest share of any rule", V.share)):
        a, b = (pd.Series(np.asarray(q, float)).groupby(V.year.to_numpy()).rank(pct=True) for q in (z, x)); r, p = st.pearsonr(a, b); n = len(V); q = 1.96 / (n - 3) ** .5; add("P4", nm, sample, dict(mean=r, se=1 / (n - 3) ** .5, t=np.arctanh(r) * (n - 3) ** .5, p=p, lo=np.tanh(np.arctanh(r) - q), hi=np.tanh(np.arctanh(r) + q), days=n, n=n), horizon=60, sym="SPY")
def headline(P, tag):
    V = ev(P); S = [(tag, V)] + ([(p, V[V.period == p].reset_index(drop=True)) for p in P] if len(P) > 1 else []); keep = []
    for s, v in S:
        p1(v, "main", s); F = p2(v, "main", s); keep.append(F.assign(sample=s)); p2(v, "main (long minus short)", s, by="side", name="P3")
        for w, nm in ((1, "long piles"), (-1, "short piles")): both(v[v.side == w].reset_index(drop=True), nm, s)
    W = lib.events(E, 20, periods=P)
    if SM: W = V
    for s, v in [(tag, W)] + ([(p, W[W.period == p].reset_index(drop=True)) for p in P] if len(P) > 1 else []): p4(v, s)
    keep[0].to_csv(RES / f"t1_events_{tag.replace(' + ', '_').lower()}.csv", index=False, float_format="%.4f"); return V
def cuts(V, tag, P):
    def sub(m, nm): both(V[np.asarray(m)].reset_index(drop=True), nm, tag)
    for h in (15, 30, 120, "close"): both(V, f"exit {h}", tag, h=h)
    for s in ("QQQ", "IWM"): both(V, s, tag, sym=s)
    sub(V.n >= 100, "of these events, N >= 100"); both(ev(P, nmin=100), "first fresh pile with N >= 100", tag); both(ev(P, minshare=.05), ">= 5% of eligible stocks", tag); both(ev(P, unit="side"), "first pile per day and side", tag)
    if not SM:
        S = lib.events(E, unit="side", periods=P).groupby("date").size(); two = V.date.map(S).eq(2); sub(two, "days with piles on both sides (known only later)"); sub(~two, "days with piles on one side (known only later)")
        o = E[(E.n >= 50) & (E.kind != "fresh")]; first = V.date.map(o.groupby("date").bar.min()).fillna(99); fs = pd.Series(pd.MultiIndex.from_arrays([V.date, V.side]).map(o.groupby(["date", "side"]).bar.min().to_dict())).fillna(99)
        sub(first >= V.bar, "no earlier window or gate pile that day"); sub(first < V.bar, "after an earlier window or gate pile"); sub(fs < V.bar, "after an earlier window or gate pile, same side")
        for k in ("gate", "window"): both(ev(P, kind=k), f"{k} pile instead of fresh", tag)
    sub(V.ran > 0, "SPY's last 30 min ran the setups' way"); sub(V.ran < 0, "SPY's last 30 min ran against")
    for m in sorted(V.mech.unique()): sub(V.mech == m, f"class: {m or 'GEN module (no class)'}")
    p2(V, "matched on SPY's last 30 min only", tag, on=["l30"])
    ys = sorted(V.year.unique())
    if len(ys) > 1:
        n0 = len(rows); [sub(V.year == y, f"year {y}") for y in ys]; R = pd.DataFrame(rows[n0:])
        for t, g in R.groupby("test"): m, se = g["mean"].mean(), np.sqrt((g.se ** 2).sum()) / len(g); add(t, "equal weight per year", tag, dict(mean=m, se=se, t=m / se, p=2 * st.norm.sf(abs(m / se)), lo=m - 1.96 * se, hi=m + 1.96 * se, days=int(g.days.sum()), n=int(g.n.sum())), horizon=60, sym="SPY")
    if "2022" in ys: sub(V.year != "2022", "without 2022")
def save(name):
    D = pd.DataFrame(rows); D.to_csv(RES / name, index=False, float_format="%.5g"); print(D[["test", "cut", "sample", "horizon", "sym", "mean", "lo", "hi", "t", "p", "n", "left_out", "sd", "wo_best", "best_share"]].round(3).to_string()); print(name, len(D), "rows")
def path(V, sym="SPY"):
    """signed SPY move (bp) from the entry to entry + 0..120 minutes, flat after 15:55; one row per event"""
    return np.column_stack([V.side * lib.fwd(V.date, V.minute, h, sym) for h in range(0, 121)])
def chart():
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    V = ev(); R = ev(REC); COST = 2.2; INK, MUT = "#191919", "#666666"; plt.rcParams |= {"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": MUT, "xtick.color": MUT, "ytick.color": MUT}
    fig, ax = plt.subplots(1, 3, figsize=(14, 6.6), sharey=True); out = []
    for a, (nm, v, q) in zip(ax, (("2021-2022", V[V.period == "FIT"], Q), ("2023 to Sept 2024", V[V.period == "CHECK"], Q), ("March 2025 to Dec 2026", R, QR))):
        v = v.reset_index(drop=True); C, G = lib.controls(v, q); k = (G.dist <= lib.MAXDIST).to_numpy(); X = path(v[k]); c = C[k[C.ev]]; Y = path(c.assign(side=v.side.to_numpy()[c.ev])); m = X.mean(0); se = X.std(0, ddof=1) / len(X) ** .5; w = st.t.ppf(.975, len(X) - 1) * se; y = Y.mean(0); x = np.arange(121)
        a.axhspan(-COST, COST, color="#efefef", lw=0, zorder=0); a.axhline(0, color="#b8b8b8", lw=1); a.fill_between(x, m - w, m + w, color="#257de0", alpha=.16, lw=0); a.plot(x, m, color="#257de0", lw=2.2, label=f"After a pile-up"); a.plot(x, y, color="#f47230", lw=2.2, ls=(0, (5, 2)), label="Similar moments without a pile-up"); a.axvline(60, color="#b8b8b8", lw=1, ls=":")
        a.set_title(nm, loc="left", fontsize=12.5, fontweight="bold", color=INK, pad=24); a.text(0, 1.02, "Not evidence: the setups were picked on these years" if q is QR else "The main test uses these two periods", transform=a.transAxes, color=MUT, fontsize=10.5); a.text(.02, .02, f"{int(k.sum())} of {len(v)} pile-up days (those with a close match)", transform=a.transAxes, color=MUT, fontsize=10.5); a.set_xlim(0, 120); a.set_xticks(range(0, 121, 30)); a.set_xlabel("Minutes after entry")
        for z in ("top", "right", "left"): a.spines[z].set_visible(False)
        a.spines["bottom"].set_color("#b8b8b8"); a.grid(axis="y", color="#efefef", lw=.8); a.set_axisbelow(True); a.tick_params(length=0); a.patch.set_alpha(1); [l.set_alpha(.45) for l in a.lines[1:3] if q is QR]; out.append(pd.DataFrame(dict(sample=nm, minute=x, pile=m, lo=m - w, hi=m + w, similar=y, events=len(v), matched_events=int(k.sum()))))
    ax[0].set_ylabel("Average S&P 500 move, in hundredths of a percent\n(up = the way the stocks were signalling)"); L = max(abs(np.array(ax[0].get_ylim()))); ax[0].set_ylim(-L, L); D = pd.concat(out); D.to_csv(RES / "t1_chart_path.csv", index=False, float_format="%.4f"); print(D[D.minute.isin([15, 30, 60, 120])].round(2).to_string())
    h = [plt.Line2D([], [], color="#257de0", lw=2.2), plt.Rectangle((0, 0), 1, 1, fc="#257de0", alpha=.16), plt.Line2D([], [], color="#f47230", lw=2.2, ls=(0, (5, 2))), plt.Rectangle((0, 0), 1, 1, fc="#e4e4e4")]; fig.legend(h, ["After a pile-up", "95% range of the blue line", "Similar moments without a pile-up", "Smaller than the round-trip cost (0.022%)"], loc="upper left", bbox_to_anchor=(.055, .885), ncol=4, frameon=False, fontsize=10.5, labelcolor=INK)
    fig.text(.06, .955, TITLE, fontsize=17, fontweight="bold", color=INK, va="center"); fig.text(.06, .905, "First time each day that one setup signalled 50 or more stocks within the same five minutes. Dotted line = the 60-minute exit used in the main test.", fontsize=11.5, color=MUT, va="center")
    fig.text(.06, .022, "S&P 500 = SPY, entered two minutes after the pile-up, before costs; flat after 15:55. Similar moments = 5 bars from other days at about the same time, with a similar market move.\nBoth lines use the same pile-up days. Educational only, not financial advice.", fontsize=9.5, color=MUT, va="bottom"); fig.subplots_adjust(left=.075, right=.985, top=.735, bottom=.165, wspace=.07); fig.savefig(RES / "after_a_pile.png" if SM else HERE / "charts/after_a_pile.png", dpi=200, facecolor="white")
TITLE = "What the S&P 500 does after a pile-up of stock signals"
if MODE in ("main", "smoke"): headline(lib.MAIN, "FIT + CHECK"); save("t1_main.csv")
if MODE in ("cuts", "smoke"):
    rows = []; V = ev(); cuts(V, "FIT + CHECK", lib.MAIN); save("t1_cuts.csv")
if MODE in ("recent", "smoke"):
    rows = []; V = headline(REC, "RECENT")
    if not SM: [both(ev(REC, kind=k), f"{k} pile instead of fresh", "RECENT") for k in ("gate", "window")]
    save("t1_recent.csv")
if MODE in ("chart", "smoke"): chart()
