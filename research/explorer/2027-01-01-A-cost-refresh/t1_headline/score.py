"""A22 cost refresh - track T1 headline. Educational only - not financial advice.
Live (paper, run 1), 10 journals, costs in. Research only: reads the builder's scored tables, writes csv / json / png here.
E = frozen LIVE-L predicted cost minus realised cost (R per trade); E < 0 = backtests under-charge.
Run: python score.py [PACK_DIR]
"""
import json, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PACK = sys.argv[1] if len(sys.argv) > 1 else "/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack"
SEED, NDRAW = 20270101, 2000          # A3
MISS_T, PASS_T = 0.03, 0.015
HOLIDAY_WEEKS = ("2026-12-21", "2026-12-31")

B = json.load(open(f"{ROOT}/build/winsor_bounds.json")); LO, HI = B["lo"], B["hi"]
PRIM = json.load(open(f"{ROOT}/build/cells_primary.json"))
d = pd.read_parquet(f"{PACK}/scored.parquet")
d["cell"] = d.pb + "|" + d.kind
d["real_c"] = d.real_R.clip(LO, HI)                      # A1 frozen bounds
d["e"] = d.liveL_R - d.real_c                            # primary per-trade error
d["e_res"] = d.res_R - d.real_c                          # LR8-research on the same trades
d["e_bps"] = d.e * d.w_bps                               # same error in bps of price (R x stop width)
d["holdtr"] = d.strategy.str.contains("holdtr")
T = d[d.window == "TEST"].copy(); F = d[d.window == "FIT"]; G = d[d.window == "GAP"]
DATES = sorted(T.date.unique()); assert len(DATES) == 21
rng = np.random.default_rng(SEED)
IDX = rng.integers(0, len(DATES), size=(NDRAW, len(DATES)))
W = np.zeros((NDRAW, len(DATES))); np.add.at(W, (np.repeat(np.arange(NDRAW), len(DATES)), IDX.ravel()), 1.0)
CONFIGS = []


def stat(g, col="e", w=None, dates=DATES, Wm=W):
    """mean of col (optionally trade-weighted) + session-clustered bootstrap range (same draws everywhere) + session t."""
    if len(g) == 0:
        return dict(n=0, E=np.nan, lo=np.nan, hi=np.nan, t_sess=np.nan, n_sess=0)
    ww = np.ones(len(g)) if w is None else np.asarray(w, float)
    x = g[col].to_numpy()
    s = pd.DataFrame({"d": g.date.to_numpy(), "sx": ww * x, "sw": ww}).groupby("d").sum().reindex(dates).fillna(0.0)
    sx, sw = s.sx.to_numpy(), s.sw.to_numpy()
    den = Wm @ sw
    dr = np.where(den > 0, (Wm @ sx) / np.where(den > 0, den, 1), np.nan)
    lo, hi = np.nanpercentile(dr, [5, 95])
    sm = (sx / np.where(sw > 0, sw, np.nan)); sm = sm[~np.isnan(sm)]
    t = sm.mean() / (sm.std(ddof=1) / np.sqrt(len(sm))) if len(sm) > 2 and sm.std(ddof=1) > 0 else np.nan
    return dict(n=int(len(g)), E=float(sx.sum() / sw.sum()), lo=float(lo), hi=float(hi), t_sess=float(t), n_sess=int(len(sm)))


def flag(r):
    if abs(r["E"]) > MISS_T:
        return "MISS" if (r["lo"] > 0 or r["hi"] < 0) else "UNRESOLVED"
    return "ok"


def loo(g):
    """A5(b): E without the most extreme session (the one whose removal moves E most) and its share of the summed error."""
    s = g.groupby("date").e.agg(["sum", "count"]); tot, n = s["sum"].sum(), s["count"].sum()
    without = (tot - s["sum"]) / (n - s["count"])
    k = (without - tot / n).abs().idxmax()
    return k, float(without[k]), float(s.loc[k, "sum"] / tot)


# ---------------- pooled, configs 1-2 ----------------
pooled = stat(T); CONFIGS.append("1 frozen LIVE-L, A1 bounds (primary)")
pooled_res = stat(T, "e_res"); CONFIGS.append("2 LR8-research on the same trades")
fit_check = float(F.e.mean())

# ---------------- cells ----------------
rows = []
fit_share = F.cell.value_counts(normalize=True)
fit_w = F.groupby("cell").wb.value_counts(normalize=True)


def cell_row(name, g, typ, primary, fitg):
    r = dict(cell=name, type=typ, primary=primary, n_FIT=len(fitg), **stat(g))
    r["flag"] = flag(r) if len(g) else ""
    r["real_R"] = g.real_c.mean(); r["liveL_R"] = g.liveL_R.mean()
    r["E_lr8res"] = g.e_res.mean()
    r["E_bps"] = g.e_bps.mean(); r["real_bps"] = (g.real_c * g.w_bps).mean()
    r["med_price"] = g.ref_price.median(); r["med_w_bps"] = g.w_bps.median()
    r["fit_med_price"] = fitg.ref_price.median(); r["fit_med_w_bps"] = fitg.w_bps.median()
    k, ew, sh = loo(g); r["xsess"] = k; r["E_wo_xsess"] = ew; r["xsess_share"] = sh
    r["one_day"] = bool(r["flag"] == "MISS" and abs(ew) <= MISS_T)
    # A6(b): re-weight to the FIT stop-width mix
    fs = fitg.wb.value_counts(normalize=True); ts = g.wb.value_counts(normalize=True)
    w = g.wb.map(fs / ts).fillna(0.0)
    rb = stat(g, w=w); r["E_fitwidth"] = rb["E"]; r["E_fitwidth_lo"] = rb["lo"]; r["E_fitwidth_hi"] = rb["hi"]
    r["mix_not_drift"] = bool(r["flag"] == "MISS" and abs(rb["E"]) <= MISS_T)
    return r


ORDER = [f"{p}|{k}" for p in ["5-10", "10-20", "20-50", "50-100", "100+"] for k in ["stop", "market", "target"]]
for c in ORDER:
    r = cell_row(c, T[T.cell == c], "price x kind", c in PRIM["primary_cells"], F[F.cell == c])
    r["E_GAP"] = G[G.cell == c].e.mean(); rows.append(r)
for nm, sv in [("long", 1), ("short", -1)]:
    r = cell_row(nm, T[T.side == sv], "side", True, F[F.side == sv]); r["E_GAP"] = G[G.side == sv].e.mean(); rows.append(r)
for k in ["stop", "market", "target"]:
    r = cell_row(f"all|{k}", T[T.kind == k], "kind (info)", False, F[F.kind == k]); r["E_GAP"] = G[G.kind == k].e.mean(); rows.append(r)
r = cell_row("POOLED", T, "pooled", False, F); r["E_GAP"] = G.e.mean(); rows.append(r)
cells = pd.DataFrame(rows)
cells.round(5).to_csv(f"{HERE}/cells.csv", index=False)
prim = cells[cells.primary]
n_miss, n_unres = int((prim.flag == "MISS").sum()), int((prim.flag == "UNRESOLVED").sum())

# A6(a): pooled re-weighted to FIT cell shares
ts = T.cell.value_counts(normalize=True)
a6a = stat(T, w=T.cell.map(fit_share / ts).fillna(0.0))

# ---------------- sensitivities ----------------
sens = {}
lo_o, hi_o = T.real_R.quantile([0.01, 0.99])
T["e_own"] = T.liveL_R - T.real_R.clip(lo_o, hi_o); sens["own-window clip (PREREG original)"] = stat(T, "e_own")
CONFIGS.append("4 sensitivity: own-window 1/99 clip")
T["e_raw"] = T.liveL_R - T.real_R; sens["no winsorising"] = stat(T, "e_raw"); CONFIGS.append("5 sensitivity: no clip")
i24 = DATES.index("2026-12-24"); W24 = W.copy(); W24[:, i24] = 0
sens["without 12-24 (half day)"] = stat(T[T.date != "2026-12-24"], Wm=W24); CONFIGS.append("6 sensitivity: without 12-24")
sens["Testing accounts only (9 journals)"] = stat(T[T.group == "Testing"]); CONFIGS.append("7 sensitivity: Testing only")
sens["Graveyard alone"] = stat(T[T.group == "Graveyard"])           # reporting cut (A7)
# A9 bound: moved stops kept (the triggered filter), clipped by A1
A = pd.read_parquet(f"{PACK}/scored_all.parquet")
A = A[(A.window == "TEST") & (A["drop"].isin(["", "moved_stop"])) & A.real_R.notna() & A.liveL_R.notna()].copy()
A["e"] = A.liveL_R - A.real_R.clip(LO, HI)
sens["A9 bound: moved stops kept (one-direction bound)"] = stat(A); CONFIGS.append("8 A9 bound run: moved stops kept")
A["cell"] = A.pb + "|" + A.kind
a9_stop = stat(A[A.kind == "stop"])
ms = A[A["drop"] == "moved_stop"]
a9_info = dict(n_added=int(len(ms)), share_at_lower_bound=float((ms.real_R <= LO).mean()), stop_kind_E_with_moved=a9_stop)
# [added] stop cells without the trailing-stop (holdtr) family
sens["[added] without holdtr family (all kinds)"] = stat(T[~T.holdtr])
added_stop = dict(stop_all=stat(T[T.kind == "stop"]), stop_ex_holdtr=stat(T[(T.kind == "stop") & ~T.holdtr]),
                  stop_holdtr_only=stat(T[(T.kind == "stop") & T.holdtr]),
                  fit_stop_holdtr_only=dict(n=int((F.holdtr & (F.kind == "stop")).sum()),
                                            E=float(F[F.holdtr & (F.kind == "stop")].e.mean())))
CONFIGS.append("[added] 9 stop cells without the holdtr trailing-stop family (no verdict)")
pd.DataFrame([{"run": k, **v} for k, v in
              [("primary (A1 bounds)", pooled), ("LR8-research, same trades", pooled_res),
               ("A6(a) re-weighted to FIT cell shares", a6a)] + list(sens.items())]).round(5).to_csv(f"{HERE}/sensitivities.csv", index=False)

clip_share = {w_: dict(at_lo=float((g.real_R <= LO).mean()), at_hi=float((g.real_R >= HI).mean()))
              for w_, g in [("FIT", F), ("GAP", G), ("TEST", T)]}

# ---------------- sessions ----------------
def sess(g):
    return pd.Series({"n": len(g), "real_R": g.real_c.mean(), "liveL_R": g.liveL_R.mean(), "E": g.e.mean(),
                      "E_lr8res": g.e_res.mean(), "E_bps": g.e_bps.mean(),
                      "n_testing": int((g.group == "Testing").sum()), "E_testing": g[g.group == "Testing"].e.mean(),
                      "n_graveyard": int((g.group == "Graveyard").sum()), "E_graveyard": g[g.group == "Graveyard"].e.mean(),
                      "share_stop": (g.kind == "stop").mean(), "share_market": (g.kind == "market").mean(),
                      "share_target": (g.kind == "target").mean(), "med_w_bps": g.w_bps.median()})
S = d[d.window.isin(["GAP", "TEST"])].groupby(["window", "date"]).apply(sess).reset_index()
S["note"] = np.where(S.date.isin(["2026-11-27", "2026-12-24"]), "half day", "")
S.loc[(S.date >= HOLIDAY_WEEKS[0]) & (S.date <= HOLIDAY_WEEKS[1]), "note"] += " holiday week"
S["note"] = S.note.str.strip()
S.round(5).to_csv(f"{HERE}/sessions.csv", index=False)
ST = S[S.window == "TEST"]
wk = T.assign(week=pd.to_datetime(T.date).dt.strftime("%G-W%V")).groupby("week").agg(n=("e", "size"), E=("e", "mean"), first=("date", "min"), last=("date", "max"))

# ---------------- verdict (strict PREREG rule) ----------------
E, lo, hi = pooled["E"], pooled["lo"], pooled["hi"]
range_inside = (lo >= -MISS_T) and (hi <= MISS_T)
if abs(E) > MISS_T: verdict = "FAIL"
elif abs(E) <= PASS_T and range_inside and n_miss == 0: verdict = "PASS"
else: verdict = "PROMISING"


def cls(s_):
    e_, l_, h_ = s_["E"], s_["lo"], s_["hi"]
    if abs(e_) > MISS_T: return "FAIL"
    return "PASS-size" if abs(e_) <= PASS_T and l_ >= -MISS_T and h_ <= MISS_T else "PROMISING-size"


out = dict(
    label="Live (paper, run 1), 10 journals, TEST 2026-12-02..12-31, costs in. E = frozen LIVE-L minus realised, R/trade; E<0 = backtests under-charge",
    verdict=verdict, verdict_note=("PASS, %d cells unresolved" % n_unres) if verdict == "PASS" and n_unres else "",
    direction="backtests UNDER-charge" if E < 0 else "backtests OVER-charge",
    pooled=pooled, pooled_lr8_research=pooled_res, pooled_bps=float(T.e_bps.mean()),
    realised_R=float(T.real_c.mean()), predicted_R=float(T.liveL_R.mean()),
    realised_bps=float((T.real_c * T.w_bps).mean()), predicted_bps=float((T.liveL_R * T.w_bps).mean()),
    n_primary=int(len(prim)), n_MISS=n_miss, n_UNRESOLVED=n_unres,
    miss_cells=prim[prim.flag == "MISS"].cell.tolist(), unresolved_cells=prim[prim.flag == "UNRESOLVED"].cell.tolist(),
    a6a_fit_cell_share_reweighted=a6a, a6a_class=cls(a6a), pooled_class=cls(pooled),
    testing_only=sens["Testing accounts only (9 journals)"], testing_class=cls(sens["Testing accounts only (9 journals)"]),
    graveyard_only=sens["Graveyard alone"], graveyard_class=cls(sens["Graveyard alone"]),
    sensitivities=sens, a9_info=a9_info, added_stop_holdtr=added_stop,
    clip_share=clip_share, own_window_bounds=[float(lo_o), float(hi_o)], frozen_bounds=[LO, HI],
    fit_in_sample_E=fit_check,
    gap=dict(n=int(len(G)), E=float(G.e.mean()), E_lr8res=float(G.e_res.mean()), sessions=S[S.window == "GAP"][["date", "n", "E"]].round(5).to_dict("records")),
    sessions=dict(n=len(ST), n_negative=int((ST.E < 0).sum()), min=float(ST.E.min()), max=float(ST.E.max()), median=float(ST.E.median()),
                  first11=float(T[T.date <= "2026-12-16"].e.mean()), last10=float(T[T.date > "2026-12-16"].e.mean())),
    weeks=wk.round(5).reset_index().to_dict("records"),
    bootstrap="session-clustered, 21 TEST dates, 2,000 draws, seed 20270101, percentile 5/95; somewhat too narrow with 21 clusters",
    parity_gate="FAILED strict reading in one non-primary cell (5-10|stop, 0.002R); track run on coordinator instruction",
    configs=CONFIGS)
json.dump(out, open(f"{HERE}/verdict.json", "w"), indent=1, default=float)

# ---------------- chart ----------------
C = cells[cells.type.isin(["price x kind", "side", "pooled"])].iloc[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9.5, 8.2), dpi=130)
XT = 0.045
INK, SUB, BLUE, RED = "#191919", "#666666", "#257de0", "#c0392b"
ax.axvspan(-MISS_T, MISS_T, color="#f1f1f1", zorder=0)
ax.axvline(0, color=SUB, lw=1, zorder=1)
for i, r in C.iterrows():
    miss = r.flag == "MISS"; col = RED if miss else BLUE
    info = (r.type == "price x kind" and not r.primary)
    ax.plot([r.lo, r.hi], [i, i], color=col, lw=2, alpha=0.45 if info else 1, solid_capstyle="round", zorder=2)
    ax.plot(r.E, i, "o" if not miss else "D", ms=9 if r.cell == "POOLED" else 7, mfc="white" if info else col, mec=col, mew=1.5, zorder=3)
    tag = {"MISS": "  MISS", "UNRESOLVED": "  unresolved", "ok": ""}[r.flag] + ("  (info, <200 trades)" if info else "")
    ax.text(XT, i, f"{r.E:+.3f}R{tag}", va="center", ha="left", fontsize=8.5, color=INK)
lab = {"long": "Longs", "short": "Shorts", "POOLED": "ALL TRADES"}
def nice(c):
    if c in lab: return lab[c]
    p, k = c.split("|"); return f"${p}  {k} exit"
ax.set_yticks(range(len(C))); ax.set_yticklabels([f"{nice(c)}  (n={n:,})" for c, n in zip(C.cell, C.n)], fontsize=9, color=INK)
xl = max(0.12, float(np.nanmax(np.abs(C[["lo", "hi"]].to_numpy()))) + 0.01); ax.set_xlim(-0.09, 0.115); ax.set_xticks([-0.075, -0.05, -0.03, 0, 0.03])
ax.set_xlabel("Model cost minus real cost, R per trade (left of zero = backtests charge too little)", fontsize=9.5, color=INK)
ax.set_title("Does the backtest cost model still match real trades in December?\n"
             "Live (paper, run 1), 12-02..12-31, 10 journals, costs in.\n"
             "Dot = average gap, bar = 90% range (21 sessions), grey band = within 0.03R",
             fontsize=10, loc="left", x=-0.33, color=INK)
ax.text(-0.33, -0.1, "Red diamond = MISS (gap > 0.03R and range excludes zero). Hollow = fewer than 200 trades (information only).\n"
        "Ranges are somewhat too narrow with 21 sessions. Educational only — not financial advice", transform=ax.transAxes, fontsize=7.5, color=SUB, va="top")
for s_ in ["top", "right", "left"]: ax.spines[s_].set_visible(False)
ax.tick_params(axis="y", length=0); ax.tick_params(axis="x", colors=SUB); ax.grid(axis="x", color="#e6e6e6", lw=0.6); ax.set_axisbelow(True)
fig.tight_layout(); fig.savefig(f"{HERE}/cells.png"); plt.close(fig)

# ---------------- print ----------------
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)
print("FIT in-sample E", round(fit_check, 5), "bounds", LO, HI, "own", lo_o, hi_o)
print("VERDICT", verdict, "| pooled", pooled, "| bps", out["pooled_bps"], "| real/pred R", out["realised_R"], out["predicted_R"], "bps", out["realised_bps"], out["predicted_bps"])
print("LR8res", pooled_res); print("A6a", a6a)
for k, v in sens.items(): print(k, v)
print("a9", a9_info); print("added", json.dumps(added_stop, default=float))
print("clip", clip_share)
print(cells[["cell", "primary", "n", "n_FIT", "E", "lo", "hi", "t_sess", "flag", "E_lr8res", "E_bps", "real_R", "liveL_R", "xsess", "E_wo_xsess", "xsess_share",
             "one_day", "E_fitwidth", "mix_not_drift", "med_price", "fit_med_price", "med_w_bps", "fit_med_w_bps", "E_GAP"]].round(4).to_string())
print(S.round(4).to_string()); print(wk.round(4)); print(out["sessions"]); print(out["gap"])
