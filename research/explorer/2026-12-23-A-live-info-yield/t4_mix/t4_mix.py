"""T4 family mix + 40-seat PROJECTION (Live, run 1). Research only. Educational only - not financial advice."""
import glob, itertools, json, os, re
import numpy as np, pandas as pd, yaml
from scipy.stats import rankdata
H = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(H); MCF = "/home/user/MCF"
SCREEN = os.path.join(B, "../../accel_1222/r2/activerate/gen_screen.csv")
SEED, ND, SEATS = 1223, 10000, 40
A0, A1, H0 = "2026-12-02", "2026-12-11", "2026-12-14"
R = {"source": "Live (paper run 1); anything under 'projection' is PROJECTION", "note": "HOLD = time-ordered, partly seen"}

b = pd.read_csv(f"{B}/data/setup_sessions.csv.gz")
b = b[(b.account != "graveyard") & (b.seat_inferred == 0) & ~b.date.between("2024-11-01", "2025-02-28")].copy()
# ---- side + family split (amendments 1, 7)
tok = lambda s: (re.findall(r"(?:^|[-_])(long|short)(?=[-_]|$)", s) or [None])[-1]
tr = pd.read_csv(f"{B}/data/trades.csv.gz", usecols=["setup", "side"]).drop_duplicates()
sg = pd.read_csv(f"{B}/data/signals_arena.csv.gz", low_memory=False)
seen = pd.concat([tr, sg[["setup", "side"]].drop_duplicates()]).groupby("setup").side.agg(set).to_dict()
def side(s):
    t = tok(s)
    if t: return t
    v = {("long" if float(x) > 0 else "short") if str(x).lstrip("-").replace(".", "").isdigit() else str(x) for x in seen.get(s, ())}
    return "unknown" if not v else "both" if len(v) > 1 else next(iter(v))
win = lambda s: (re.findall(r"-(OPEN|AM|LAM|MID|LUNCH|PM|LATE)(?=-)", s) or ["NA"])[0]
sd = {s: side(s) for s in b.setup.unique()}
b["fam"] = [f"GEN {win(s)} {sd[s]}" if f == "GEN" else f for s, f in zip(b.setup, b.family)]
b["w"] = np.where(b.date < A0, "PRE", np.where(b.date <= A1, "A", "H"))
# ---- day gate = a market-state input in the setup's config block (`context`) or an index trigger (`signal_symbol`)
blk = {}
for f in glob.glob(f"{MCF}/config/*.yaml"):
    for k, v in ((yaml.safe_load(open(f)) or {}).get("strategies") or {}).items():
        if isinstance(v, dict): blk.setdefault(k, {}).update(v)
def gate(s):
    v = blk.get(s, {})
    for c in ((v.get("gen") or {}).get("spec") or {}).get("conds") or []:
        if c[0] in ("breadth", "breadth_open", "spy_fo", "qqq_fo", "spy_vwap", "qqq_vwap"): return "up-day" if c[1].startswith(">") else "down-day"
    return "other-gate" if v.get("context") or v.get("signal_symbol") else "none"
b["gate"] = b.setup.map({s: gate(s) for s in b.setup.unique()})
# seat age: nth testing session of the setup; setups already there in the first week are left-censored
ds = b.drop_duplicates(["setup", "date"]).sort_values("date")
ds["age"] = ds.groupby("setup").cumcount() + 1
b = b.merge(ds[["setup", "date", "age"]], on=["setup", "date"])
b["cens"] = b.groupby("setup").date.transform("min") <= "2026-10-13"
arena = b[b.w != "PRE"]
assert (arena.active == (arena.sig_submitted > 0)).all()
W = {k: g for k, g in b.groupby("w")}
R["windows"] = {k: dict(sessions=int(g.date.nunique()), seat_sessions=len(g), active=int(g.active.sum()), rate=g.active.mean()) for k, g in W.items()}

rng = np.random.default_rng(SEED)
def mats(g, fams, key):
    x = g.pivot_table(index=key, columns="fam", values="active", aggfunc=["sum", "size"], fill_value=0)
    return (x["sum"].reindex(columns=fams, fill_value=0).to_numpy(float), x["size"].reindex(columns=fams, fill_value=0).to_numpy(float))
rate = lambda g: g.groupby("fam").active.agg(["sum", "size", "mean"]).join(g.groupby("fam").setup.nunique())
ci = lambda v: [float(x) for x in np.nanpercentile(v, [2.5, 97.5])]
allf = sorted(b.fam.unique()); fi = {f: i for i, f in enumerate(allf)}
def draws(g, key):          # multinomial weights over clusters -> per-draw family active / seats
    a, n = mats(g, allf, key)
    w = rng.multinomial(len(a), np.ones(len(a)) / len(a), ND).astype(float)
    return w @ a, w @ n
boot = {k: draws(g, "date") for k, g in W.items()}

# ---- (1)(2) does an earlier family rate predict the later one?
def predict(e, l):
    x, y = rate(W[e]), rate(W[l]); f = [k for k in x.index if k in y.index and x["size"][k] >= 10 and y["size"][k] >= 10]
    p, q, wt, gm = x["mean"][f], y["mean"][f], y["size"][f], W[e].active.mean()
    ix = [fi[k] for k in f]
    (ae, ne), (al, nl) = boot[e], boot[l]
    pb, qb = ae[:, ix] / ne[:, ix], al[:, ix] / nl[:, ix]
    ok = np.isfinite(pb).all(1) & np.isfinite(qb).all(1); pb, qb, wb, gb = pb[ok], qb[ok], nl[ok][:, ix], (ae.sum(1) / ne.sum(1))[ok]
    rx, ry = rankdata(pb, axis=1), rankdata(qb, axis=1); rx -= rx.mean(1, keepdims=True); ry -= ry.mean(1, keepdims=True)
    rho = (rx * ry).sum(1) / np.sqrt((rx**2).sum(1) * (ry**2).sum(1))
    wavg = lambda z, w: (z * w).sum(1) / w.sum(1)
    d = wavg(abs(qb - pb), wb) - wavg(abs(qb - gb[:, None]), wb)
    lx, ly = p - np.average(p, weights=wt), q - np.average(q, weights=wt)
    ng = [k for k in f if not k.startswith("GEN")]; ge = [k for k in f if k.startswith("GEN")]
    return dict(families=len(f), usable_draws=int(ok.sum()), spearman=p.corr(q, method="spearman"), spearman_ci=ci(rho),
        spearman_gen_only=p[ge].corr(q[ge], method="spearman"), n_gen=len(ge), spearman_nongen=p[ng].corr(q[ng], method="spearman"), n_nongen=len(ng),
        mae_family=np.average(abs(q - p), weights=wt), mae_global=np.average(abs(q - gm), weights=wt), mae_diff_ci=ci(d),
        slope_later_on_earlier=float((wt * lx * ly).sum() / (wt * lx**2).sum()))
R["predict"] = {"PRE->ARENA(A+H)": None, "A->HOLD": predict("A", "H")}
W["AR"] = arena; boot["AR"] = draws(arena, "date"); R["predict"]["PRE->ARENA(A+H)"] = predict("PRE", "AR")

# ---- (3) PROJECTION: 40 added seats
ra, rh = rate(W["A"]), rate(W["H"])
hold = W["H"]; ns = hold.date.nunique(); mix = hold.active.mean(); aps = hold.active.sum() / ns
elig = ra[(ra["size"] >= 10) & (ra["setup"] >= 3)].sort_values("mean", ascending=False)
gshare = W["A"].assign(g=W["A"].gate != "none").groupby("fam").g.mean()
def strat_setup(fams):       # setup bootstrap stratified by family
    x = hold.groupby(["fam", "setup"]).active.agg(["sum", "size"]); A = np.zeros((ND, len(allf))); N = A.copy()
    for f, g in x.groupby(level=0):
        w = rng.multinomial(len(g), np.ones(len(g)) / len(g), ND); A[:, fi[f]], N[:, fi[f]] = w @ g["sum"], w @ g["size"]
    return gain_of(A, N, fams)
def gain_of(A, N, fams):
    ix = [fi[f] for f in fams]; r3 = A[:, ix].sum(1) / N[:, ix].sum(1)
    return 100 * SEATS * (r3 - A.sum(1) / N.sum(1)) / (A.sum(1) / ns)
def evaluate(fams, name):
    fams = list(fams); h, a = hold[hold.fam.isin(fams)], W["A"][W["A"].fam.isin(fams)]
    r3, a3 = h.active.mean(), a.active.mean(); gain = 100 * SEATS * (r3 - mix) / aps
    s, u = ci(gain_of(*boot["H"], fams)), ci(strat_setup(fams))
    wide = s if s[1] - s[0] >= u[1] - u[0] else u
    g = lambda x, y: 100 * SEATS * (y.active.mean() - x.active.mean()) / (x.active.sum() / x.date.nunique())
    dates = sorted(hold.date.unique())
    old = h.setup.isin(set(W["A"].setup))
    return dict(name=name, families=fams, n_setups_hold=int(h.setup.nunique()), hold_seat_sessions=len(h), rate_A=a3, rate_A_mix=W["A"].active.mean(),
        rate_H=r3, rate_H_mix=mix, lift_A=a3 - W["A"].active.mean(), lift_H=r3 - mix, lift_kept=(r3 - mix) / (a3 - W["A"].active.mean()),
        added_active_per_session_choice=SEATS * r3, added_active_per_session_mix=SEATS * mix, extra_active_per_week=5 * SEATS * (r3 - mix),
        gain_pct_book=gain, ci_session=s, ci_setup=u, ci_wider=wide,
        daily_extra_active=dict(zip(dates, [round(SEATS * (h[h.date == d].active.mean() - hold[hold.date == d].active.mean()), 2) for d in dates])),
        leave_one_session_out_gain_pct={d: round(g(hold[hold.date != d], h[h.date != d]), 2) for d in dates},
        hold_rate_same_setups=h[old].active.mean(), hold_rate_new_setups=float(h[~old].active.mean()) if (~old).any() else None, n_new_seat_sessions=int((~old).sum()),
        equal_split_rate_H=float(rh["mean"][fams].mean()), gated_seat_share=float((h.gate != "none").mean()),
        per_family={f: dict(A=ra["mean"][f], H=rh["mean"].get(f, np.nan), seats_A=int(ra["size"][f]), seats_H=int(rh["size"].get(f, 0)), setups_A=int(ra["setup"][f])) for f in fams})
top = elig.index[:3]
R["eligible_families"] = {f: dict(rate_A=r["mean"], rate_H=float(rh["mean"].get(f, np.nan)), seats_A=int(r["size"]), seats_H=int(rh["size"].get(f, 0)), setups_A=int(r["setup"]), gated_share=gshare[f]) for f, r in elig.iterrows()}
R["projection"] = evaluate(top, "primary: best 3 on ARENA-A")
ung = [f for f in elig.index if gshare[f] < .5][:3]
R["projection_ungated_added"] = evaluate(ung, "[added] best 3 families with < 50% day-gated seats")
gen3 = [f for f in elig.index if f.startswith("GEN")][:3]
R["projection_GEN_only_added"] = evaluate(gen3, "[added] best 3 GEN families (the source that actually supplies new setups)")
# all 3-family combinations on HOLD, to show what choice skill is worth
e = [f for f in elig.index if f in rh.index]; combos = np.array([100 * SEATS * (rh["sum"][list(c)].sum() / rh["size"][list(c)].sum() - mix) / aps for c in itertools.combinations(e, 3)])
R["choice_vs_random3"] = dict(n_combos=len(combos), median_gain_pct=float(np.median(combos)), best_possible_gain_pct=float(combos.max()), percentile_of_choice=float((combos < R["projection"]["gain_pct_book"]).mean() * 100))

# ---- reps gate (15 active days AND 30 trades): expected arrivals/week if a seat is refilled when its setup arrives. PROJECTION
def arrivals(g, seats, r=None):
    r = g.active.mean() if r is None else r
    s = g.groupby("setup").agg(a=("active", "sum"), t=("trades", "sum"), n=("active", "size")); pooled = s.t.sum() / s.a.sum()
    tpa = (s.t / s.a.where(s.a > 0)).fillna(pooled); T1, T = 15 / r, np.maximum(15, 30 / tpa) / r; w = s.n / s.n.sum()
    return dict(sessions_to_15_active=T1, median_sessions_to_both=float(np.sort(T)[np.searchsorted(np.cumsum(w.to_numpy()[np.argsort(T)]), .5)]),
        per_week_days_only=5 * seats / T1, per_week_both=5 * seats * float((w / T).sum()), seats_needing_more_than_30_sessions=float(w[T > 30].sum()))
t3 = hold[hold.fam.isin(top)]
R["reps_gate_projection"] = {"whole_book_formula_check": arrivals(hold, len(hold) / ns), "current_mix_40": arrivals(hold, SEATS), "best3_40": arrivals(t3, SEATS)}

# ---- new seats: are early seats quieter? same family x date cells, setups first seated after 10-13
def young(g, lab):
    out = {}
    g = g[~g.cens]; bins = {"age 1": (1, 1), "age 1-5": (1, 5), "age 6-15": (6, 15), "age 16+": (16, 999)}
    out["raw_rate"] = {k: [float(g[g.age.between(*v)].active.mean()), int(g.age.between(*v).sum())] for k, v in bins.items()}
    c = g.assign(y=g.age <= 5).pivot_table(index=["date", "fam"], columns="y", values="active", aggfunc=["sum", "size"], fill_value=0)
    c = c[(c["size"][True] > 0) & (c["size"][False] > 0)]
    d = c["size"][True] * (c["sum"][True] / c["size"][True] - c["sum"][False] / c["size"][False]); D = pd.DataFrame({"d": d, "n": c["size"][True]}).groupby("date").sum().to_numpy(float)
    w = rng.multinomial(len(D), np.ones(len(D)) / len(D), ND)
    out["matched_young_minus_old"] = float(D[:, 0].sum() / D[:, 1].sum()); out["ci_session"] = ci((w @ D[:, 0]) / (w @ D[:, 1])); out["young_seat_sessions_matched"] = int(D[:, 1].sum()); out["sessions"] = len(D)
    return out
R["new_seats"] = {"ARENA": young(arena, "ARENA"), "ALL_55_sessions": young(b, "ALL")}
new = hold[~hold.setup.isin(set(W["A"].setup))]
R["new_seats"]["new_in_HOLD"] = dict(setups=int(new.setup.nunique()), seat_sessions=len(new), rate=new.active.mean(), never_seated_before_HOLD_rate=float(new[~new.setup.isin(set(W["PRE"].setup))].active.mean()),
    never_seated_before_HOLD_n=int((~new.setup.isin(set(W["PRE"].setup))).sum()), rate_expected_from_family=float(new.fam.map(rate(hold[hold.setup.isin(set(W["A"].setup))])["mean"]).mean()))
adj = R["new_seats"]["ARENA"]["matched_young_minus_old"]
R["reps_gate_projection"]["best3_40_if_first_5_sessions_quieter_loss_active_days"] = SEATS * 5 * adj

# ---- day gates
gh = hold.groupby(["gate", "date"]).active.agg(["sum", "size"]); ga = arena.groupby(["gate", "w"]).active.agg(["mean", "size"])
R["day_gates"] = {"rate_by_gate": {f"{g}|{w}": [float(r["mean"]), int(r["size"])] for (g, w), r in ga.iterrows()},
    "top3_gate_seats_hold": {k: int(v) for k, v in t3.gate.value_counts().items()},
    "daily_rate_hold": {g: {d: round(r["sum"] / r["size"], 3) for (_, d), r in x.iterrows()} for g, x in gh.groupby(level=0)}}
dr = arena.pivot_table(index="date", columns="gate", values="active", aggfunc="mean")
R["day_gates"]["corr_daily_rate_up_vs_down"] = float(dr["up-day"].corr(dr["down-day"])); R["day_gates"]["daily_rate_sd_arena"] = dr.std().to_dict()
# 2-year screen day-rate: long-run check for the chosen GEN families
sc = pd.read_csv(SCREEN).set_index("setup").screen_day_rate
q = hold.drop_duplicates("setup").assign(sc=lambda x: x.setup.map(sc)); q = q[q.sc.notna()]
R["screen_long_run_check"] = {"source": "2-year screen (not Live)", "gen3_mean_screen_day_rate": float(q[q.fam.isin(gen3)].sc.mean()), "n_gen3": int(q.fam.isin(gen3).sum()), "all_GEN_mean": float(q.sc.mean()), "n_GEN": len(q), "GEN_live_rate_HOLD": float(hold[hold.family == "GEN"].active.mean())}
# can the chosen families take 40 more seats? joiners, exits, overlap, record
T = pd.read_csv(f"{B}/data/trades.csv.gz"); T = T[T.account != "graveyard"]
j = b[b.fam.isin(top) & ~b.cens & (b.age <= 5)]; allj = b[~b.cens & (b.age <= 5)]
def dupshare(sel):           # share of a setup's symbol+side+date trades that another setup of the same group also took
    k = sel[["setup", "symbol", "side", "date"]].drop_duplicates(); return float((k.groupby(["symbol", "side", "date"]).setup.transform("size") > 1).mean())
HT = T[T.date >= H0]; HT3 = HT[HT.setup.isin(set(t3.setup))]
def rec(x):
    d = x.groupby("date").r.agg(["sum", "size"]); i = d["sum"].idxmax(); m_ = x.groupby("date").r.mean(); r_ = d.drop(i)
    return dict(trades=len(x), days=len(d), total_R=x.r.sum(), avg_R=x.r.mean(), avg_R_wo_best_day=r_["sum"].sum() / r_["size"].sum(), best_day_share=(d["sum"].max() / x.r.sum()) if x.r.sum() > 0 else "n/a (total R <= 0)", day_t=float(m_.mean() / m_.std() * np.sqrt(len(m_))))
R["supply"] = dict(top3_setups_A=int(W["A"][W["A"].fam.isin(top)].setup.nunique()), top3_setups_H=int(t3.setup.nunique()), top3_setups_last_day=int(t3[t3.date == t3.date.max()].setup.nunique()),
    top3_sides=t3.setup.map(sd).drop_duplicates().tolist(), top3_new_setups_in_HOLD=0,
    first5_sessions_rate_top3_members=float(j.active.mean()), first5_n=len(j), first5_setups=int(j.setup.nunique()), first5_rate_all=float(allj.active.mean()), first5_n_all=len(allj),
    symbol_overlap_within_top3=dupshare(HT3), symbol_overlap_whole_book=dupshare(HT), distinct_symbols_per_day_top3=float(HT3.groupby("date").symbol.nunique().mean()),
    live_record_testing={f: rec(T[T.family == f]) for f in top})
# setup-level persistence A -> HOLD (same setups)
x = W["A"].groupby("setup").active.agg(["mean", "size"]).join(hold.groupby("setup").active.agg(["mean", "size"]), lsuffix="A", rsuffix="H", how="inner"); x = x[(x.sizeA >= 5) & (x.sizeH >= 5)]
x["fam"] = x.index.map(b.drop_duplicates("setup").set_index("setup").fam); z = x[["meanA", "meanH"]] - x.groupby("fam")[["meanA", "meanH"]].transform("mean"); m = x.groupby("fam").meanA.transform("size") >= 3
R["setup_persistence_added"] = dict(n=len(x), spearman=x.meanA.corr(x.meanH, method="spearman"), within_family_pearson=z[m].meanA.corr(z[m].meanH), n_within=int(m.sum()))
# blocked share by signal unit (descriptive; cannot show crowding of seats that never existed)
sg = sg[(sg.account != "graveyard") & (sg.date >= H0)]; FIX = ["lot_cap", "opposite_side", "halted", "halt", "shock", "already_in_symbol", "twin", "slots", "buying_power"]
sg["fx"] = sg.bucket.isin(FIX) | (sg.reason.astype(str) == "daily loss limit"); sg["sub"] = sg.bucket.eq("submitted")
un = sg.groupby(["account", "setup", "symbol", "side", "date"])[["fx", "sub"]].any().reset_index(); un["blk"] = un.fx & ~un["sub"]
f3 = un.setup.isin(set(t3.setup)); R["blocked_units_hold"] = dict(top3=float(un[f3].blk.mean()), n_top3=int(f3.sum()), rest=float(un[~f3].blk.mean()), n_rest=int((~f3).sum()))
R["configs"] = {"planned": 3, "added": ["best 3 GEN families", "early seats of top-3 members", "top-3 symbol overlap", "best 3 ungated families", "new-seat matched age ARENA", "new-seat matched age all sessions", "setup-level persistence", "2-year screen check"], "total": 11}
R["seat_order"] = "not tested (no data on order in line)"
P = R["projection"]; loo = list(P["leave_one_session_out_gain_pct"].values())
R["bar"] = dict(size_ok=P["gain_pct_book"] >= 5, ci_ok=P["ci_wider"][0] > 0, loo_ok=min(loo) > 0, blocked_ok="not measurable for seats that never existed")
R["verdict"] = "FAIL" if P["gain_pct_book"] <= 0 else "PROMISING"
rd = lambda o: {k: rd(v) for k, v in o.items()} if isinstance(o, dict) else [rd(v) for v in o] if isinstance(o, list) else round(float(o), 4) if isinstance(o, (float, np.floating)) else bool(o) if isinstance(o, np.bool_) else o
json.dump(rd(R), open(f"{H}/results.json", "w"), indent=1)

# ---- chart
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, (ax, a2) = plt.subplots(1, 2, figsize=(13, 6.4), gridspec_kw=dict(width_ratios=[1.45, 1])); ink, mut, blue = "#22262b", "#9aa3ad", "#2a78d6"
E_ = [f for f in elig.index if f in rh.index][::-1]
for i, f in enumerate(E_):
    c = blue if f in top else mut; ax.plot([ra["mean"][f] * 100, rh["mean"][f] * 100], [i, i], color=c, lw=2, zorder=1)
    ax.scatter(ra["mean"][f] * 100, i, s=52, facecolor="white", edgecolor=c, lw=2, zorder=2); ax.scatter(rh["mean"][f] * 100, i, s=52, color=c, zorder=2)
ax.axvline(mix * 100, color=ink, lw=1, ls=":"); ax.text(mix * 100 + 1, -0.85, f"whole book, later window {mix*100:.0f}%", fontsize=9, color=ink)
ax.set_yticks(range(len(E_)), E_, fontsize=9); ax.set_ylim(-1.2, len(E_) - .4); ax.set_xlabel("Seat-days with at least one trade (%)"); ax.set_title("Hollow = Dec 2-11 (used to choose), solid = Dec 14-22\nBlue = the 3 families chosen", fontsize=10, loc="left")
lab = ["40 seats,\nsame mix as now", "40 seats,\nbest 3 (as chosen,\nDec 2-11 rate)", "40 seats,\nbest 3 (what they\ndid Dec 14-22)"]; v = [SEATS * mix, SEATS * P["rate_A"], SEATS * P["rate_H"]]
a2.bar(lab, v, color=[mut, "#cfe0f6", blue], width=.6)
for i, y in enumerate(v): a2.text(i, y + .3, f"{y:.1f}", ha="center", fontsize=12, color=ink)
a2.set_ylabel("Active setups per day from 40 added seats (PROJECTION)"); a2.set_title(f"Raw, before counting repeated trades: {P['gain_pct_book']:+.1f}%, 95% range {P['ci_wider'][0]:+.0f}% to {P['ci_wider'][1]:+.0f}%", fontsize=10, loc="left")
for q_ in (ax, a2): q_.spines[["top", "right"]].set_visible(False)
fig.suptitle("Busy families stayed busy, but they are the same few gap-fade shorts, so 40 more seats there is a ceiling, not a plan", fontsize=13, x=.01, ha="left", fontweight="bold")
fig.text(.01, .01, "Source: Live paper trades, testing accounts, 15 sessions; right panel is a PROJECTION. Educational only - not financial advice.", fontsize=9, color="#555")
fig.tight_layout(rect=(0, .035, 1, .97)); fig.savefig(f"{B}/charts/t4_mix.png", dpi=130)
