"""KNOWNANSWER main scoring. usage: ka_main.py RUNS TAG POPS  (POPS: comma list of CAL,OLD8,WIDE,HOLD; HOLD = OLD8+WIDE
children, scored once). Engine label FASTSIG-KA (runs_lfo) or FASTSIG-LEAK (runs_leak). Educational only - not financial
advice."""
import json, math, sys, time
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ka_score as S  # noqa: E402

KA = S.KA
RUNS, TAG, POPS = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
DAYS = sys.argv[4].split(",") if len(sys.argv) > 4 and sys.argv[4] != "-" else None
GROUP = {"CAL": ["CAL16"], "OLD8": ["OLD8"], "WIDE": ["WIDE"], "HOLD": ["OLD8", "WIDE"]}
t0 = time.time()
T, P, Sg, W = S.load_engine(RUNS, DAYS)
tasks_all = pd.DataFrame(json.load(open(KA / "data/tasks_all.json")), columns=["setup", "account", "day"])
# cover = whole sessions whose (non-Graveyard unless run) tasks all finished
done = set(zip(T.setup, T.account, T.day))
import glob as _g
failed = set()
for f in _g.glob(str(KA / "out/drive_lfo_keep*.log")):
    for line in open(f):
        if line.startswith("ERR "):
            x = line.split()
            failed.add((x[1], x[2], x[3]))
fail_setups = {s for s, a, d in failed}
done |= {(s, a, d) for s, a, d in zip(tasks_all.setup, tasks_all.account, tasks_all.day) if s in fail_setups}
ta = tasks_all[tasks_all.account != "graveyard"]   # Addendum B: Graveyard out of the cover (479 setup-sessions had no leak-free source)
T = T[T.account != "graveyard"]
full_days = sorted(d for d, g in ta.groupby("day") if all((s, a, d) in done for s, a in zip(g.setup, g.account)))
if DAYS is None:
    DAYS = full_days
T = T[T.day.isin(DAYS)]
keep = set(zip(T.setup, T.account, T.day))
P = P[[(s, a, d) in keep for s, a, d in zip(P.setup, P.account, P.date)]]
snaps, BD, E = S.etb_tables()
pred, book = S.stack(P, W[[(s, a, str(d)) in keep for s, a, d in zip(W.setup, W.account, W.date)]], snaps, BD, E)
Se = S.engine_signals(Sg[[(s, a, str(d)) in keep for s, a, d in zip(Sg.setup, Sg.account, Sg.date)]], snaps, BD, E)
L, Sl = S.live_side(keep)
print("loaded", len(T), "tasks", len(DAYS), "days", len(pred), "pred lots", len(L), "live lots", round(time.time() - t0), "s", flush=True)
hold_fams = {S.root(p) for p, g in S.PAR.items() if g in ("OLD8", "WIDE")}
tax = S.book_tax(hold_fams)
json.dump(tax, open(KA / f"out/tax_{TAG}.json", "w"), indent=1)

pred = S.add_feat(pred, "signal_time"); book = S.add_feat(book, "signal_time")
L = S.add_feat(L.assign(date=L.date.astype(str)), "signal_time")
Se = S.add_feat(Se, None); Sl = S.add_feat(Sl, None)
speed = {"tasks": int(len(T)), "wall_s_per_setup_session_mean": float(T.wall.mean()), "wall_median": float(T.wall.median()),
         "cpu_mean": float(T.cpu.mean()), "cpu_median": float(T.cpu.median()), "wall_p90": float(T.wall.quantile(0.9))}
out = {"failed_setups": sorted(fail_setups), "engine": TAG, "days": DAYS, "n_days": len(DAYS), "speed": speed,
       "quotes": {k: float(T[k].sum()) for k in T.columns if k.startswith("q_")}}


def rows_for(names_map, D, kind):
    """concatenate child rows: names_map child -> (parent, gates)."""
    parts = []
    byp = {p: g for p, g in D.groupby("setup")}
    for c, (p, gs) in names_map.items():
        g = byp.get(p)
        if g is None or not len(g):
            continue
        m = S.gate_mask(g, gs)
        if m.any():
            parts.append(g[m].assign(setup=c))
    return pd.concat(parts, ignore_index=True) if parts else D.iloc[:0]


def population(names_map, label, parent_of):
    names = list(names_map)
    cp, cb, cl = rows_for(names_map, pred, "pred"), rows_for(names_map, book, "book"), rows_for(names_map, L, "live")
    ce, cs = rows_for(names_map, Se, "esig"), rows_for(names_map, Sl, "lsig")
    o = {"label": label, "n_setups": len(names)}
    m = S.score_named(cp[["setup", "symbol", "entry_time", "r", "account"]], cl, names)
    ps = pd.DataFrame(m.pop("per_setup"))
    o["old"] = {k: m.get(k) for k in ("live_trades", "pred_trades", "matched", "match", "extra", "r_bias", "r_bias_ci",
                                      "level_bias_trade_weighted", "setup_n", "setup_pearson", "setup_spearman",
                                      "setup_sign_agree", "setup_mean_abs_err", "setup_level_bias", "bars")}
    ok = ps[(ps.count_live >= 10) & (ps.count_pred >= 10)].copy()
    ok["d"] = ok.mean_pred - ok.mean_live
    o["old"]["setup_level_bias_ci95_parent_cluster"] = S.cluster_ci(ok, parent_of)
    o["old"]["share_optimistic"] = float((ok.d > 0).mean()) if len(ok) else None
    nz = ok[ok.mean_live.abs() < 0.15]
    o["old"]["near_zero"] = {"n": int(len(nz)), "sign_agree": float((np.sign(nz.mean_pred) == np.sign(nz.mean_live)).mean()) if len(nz) else None}
    # parent-cluster CI on trade-weighted level bias
    si, mk = S.sig_identity(ce, cs)
    o["signal_identity"] = {k: v for k, v in si.items() if k != "gate_confusion"}
    o["gate_confusion"] = si["gate_confusion"]
    mk2 = mk.assign(l=mk._merge != "right_only", e=mk._merge != "left_only", b=mk._merge == "both")
    byday = mk2.groupby("date").agg(live=("l", "sum"), eng=("e", "sum"), both=("b", "sum"))
    byday["match"] = byday.both / byday.live; byday["extra"] = (byday.eng - byday.both) / byday.live
    byday.to_csv(KA / f"out/sig_by_day_{TAG}_{label}.csv")
    o["signal_identity_by_day"] = {"p5_match": float(byday.match.quantile(0.05)), "median_match": float(byday.match.median()),
                                   "p95_extra": float(byday.extra.quantile(0.95)), "median_extra": float(byday.extra.median())}
    # B1 decomposition on lots: missing live lots / extra engine lots by cause (engine vs book)
    L2 = cl.reset_index(drop=True).copy(); L2["entry_utc"] = S.SM._utc(L2.entry_time.astype(str)); L2["date"] = L2.date.astype(str)
    P2 = cp.reset_index(drop=True).copy(); P2["entry_utc"] = S.SM._utc(P2.entry_time.astype(str))
    P2["date"] = P2.entry_utc.dt.tz_convert(S.NY).dt.strftime("%Y-%m-%d")
    pr = S.SM._match(L2, P2)
    mi, mj = {a for a, _ in pr}, {b for _, b in pr}
    kk = ["setup", "account", "date", "symbol", "bucket"]
    ecl = mk.dropna(subset=["cls_e"]).drop_duplicates(kk).set_index(kk).cls_e.to_dict()
    lcl = mk.dropna(subset=["cls_l"]).drop_duplicates(kk).set_index(kk).cls_l.to_dict()
    def cause(c):
        return {None: "no signal that bucket", "book": "book", "pass": "timing / fill (both passed)"}.get(c, "gate: " + str(c))
    miss = L2.loc[[i for i in L2.index if i not in mi]]
    ext = P2.loc[[j for j in P2.index if j not in mj]]
    mc = pd.Series([cause(ecl.get(tuple(r))) for r in miss[kk].itertuples(index=False)]).value_counts()
    xc = pd.Series([cause(lcl.get(tuple(r))) for r in ext[kk].itertuples(index=False)]).value_counts()
    nL = max(len(L2), 1)
    o["b1_decomposition"] = {"live_lots": int(len(L2)), "missing_by_engine_side_cause": (mc / nL).round(4).to_dict(),
                             "extra_by_live_side_cause": (xc / nL).round(4).to_dict(),
                             "extra_R_by_cause": ext.assign(c=[cause(lcl.get(tuple(r))) for r in ext[kk].itertuples(index=False)]).groupby("c").r.sum().round(2).to_dict() if len(ext) else {},
                             "missing_R_by_cause": miss.assign(c=[cause(ecl.get(tuple(r))) for r in miss[kk].itertuples(index=False)]).groupby("c").r.sum().round(2).to_dict() if len(miss) else {}}
    o["verdicts"] = S.verdict_agree(cp, cl.assign(date=cl.date.astype(str)), names)
    # book tax score
    res = {}
    for v in ("cell3", "cell2"):
        ts = S.tax_score(cp, cb, tax, v).merge(ps[["setup", "count_live", "mean_live"]], on="setup")
        tsk = ts[(ts.count_live >= 10) & (ts.bf_n >= 10)].copy()
        tsk["d"] = tsk.pred - tsk.mean_live
        res[v] = {"n": int(len(tsk)), "setup_bias": float(tsk.d.mean()) if len(tsk) else None,
                  "setup_bias_ci95_parent_cluster": S.cluster_ci(tsk, parent_of),
                  "pearson": float(np.corrcoef(tsk.pred, tsk.mean_live)[0, 1]) if len(tsk) > 2 else None,
                  "sign_agree": float((np.sign(tsk.pred) == np.sign(tsk.mean_live)).mean()) if len(tsk) else None,
                  "cover80": float(((tsk.mean_live >= tsk.lo80) & (tsk.mean_live <= tsk.hi80))[tsk.lo80.notna()].mean()) if len(tsk) else None,
                  "cover95": float(((tsk.mean_live >= tsk.lo95) & (tsk.mean_live <= tsk.hi95))[tsk.lo95.notna()].mean()) if len(tsk) else None,
                  "bookfree_bias": float((tsk.bf_avg - tsk.mean_live).mean()) if len(tsk) else None}
        ts.to_csv(KA / f"out/taxscore_{TAG}_{label}_{v}.csv", index=False)
    o["book_tax_score"] = res
    # book-bound share of error: setup-days where live skipped the parent for a book reason
    bound = set(zip(Sl[Sl.cls == "book"].setup, Sl[Sl.cls == "book"].account, Sl[Sl.cls == "book"].date))
    ep = cp.assign(par=cp.setup.map(lambda c: names_map[c][0])); el = cl.assign(par=cl.setup.map(lambda c: names_map[c][0]))
    k = ["setup", "par", "account", "date"]
    g = ep.groupby(k).r.sum().rename("rp").to_frame().join(el.groupby(k).r.sum().rename("rl"), how="outer").fillna(0).reset_index()
    g["bound"] = [(p, a, d) in bound for p, a, d in zip(g.par, g.account, g.date)]
    g["err"] = (g.rp - g.rl).abs()
    o["book_bound"] = {"share_setup_days_bound": float(g.bound.mean()) if len(g) else None,
                       "share_abs_R_error_on_bound_days": float(g.err[g.bound].sum() / g.err.sum()) if g.err.sum() else None,
                       "net_R_error_bound": float((g.rp - g.rl)[g.bound].sum()), "net_R_error_unbound": float((g.rp - g.rl)[~g.bound].sum())}
    return o, ps, ok


parent_of_self = lambda s: s
RES = {}
for pop in POPS:
    groups = GROUP[pop]
    parents = sorted(p for p, g in S.PAR.items() if g in groups and p in set(T.setup))
    # parents themselves
    pm = {p: (p, ()) for p in parents}
    o, ps, ok = population(pm, f"{pop}_parents", parent_of_self)
    RES[f"{pop}/parents"] = o
    ps.to_csv(KA / f"out/per_setup_{TAG}_{pop}_parents.csv", index=False)
    # children
    specs = S.child_specs(parents)
    pc = pred.groupby("setup").size().to_dict()
    nm, seen = {}, {}
    byp = {p: g for p, g in pred.groupby("setup")}
    for p, gs in specs:
        g = byp.get(p)
        if g is None:
            continue
        m = S.gate_mask(g, gs)
        n = int(m.sum())
        if n < 10 or not (0.10 <= n / pc[p] <= 0.90):
            continue
        sig = (p, tuple(np.flatnonzero(m)))
        if sig in seen:
            continue
        seen[sig] = 1
        nm[f"{p}||{'+'.join(gs)}"] = (p, gs)
    json.dump({k: [v[0], list(v[1])] for k, v in nm.items()}, open(KA / f"out/children_{TAG}_{pop}.json", "w"), indent=0)
    par_of = lambda c: c.split("||")[0]
    o, ps, ok = population(nm, f"{pop}_children", par_of)
    o["n_parents_with_children"] = len({v[0] for v in nm.values()})
    RES[f"{pop}/children"] = o
    ps.to_csv(KA / f"out/per_setup_{TAG}_{pop}_children.csv", index=False)
    # filter-effect identity: child minus parent avg R, engine vs live
    pp = pd.read_csv(KA / f"out/per_setup_{TAG}_{pop}_parents.csv").set_index("setup")
    sdl = L.groupby("setup").r.std()
    rows = []
    for c, (p, gs) in nm.items():
        r = ps[ps.setup == c]
        if not len(r) or p not in pp.index:
            continue
        r = r.iloc[0]
        if not (r.count_live >= 10 and r.count_pred >= 10):
            continue
        dl = r.mean_live - pp.loc[p, "mean_live"]; de = r.mean_pred - pp.loc[p, "mean_pred"]
        se = sdl.get(p, np.nan) * math.sqrt(max(1 / r.count_live - 1 / pp.loc[p, "count_live"], 0))
        rows.append({"child": c, "parent": p, "d_live": dl, "d_eng": de, "se_live": se})
    D = pd.DataFrame(rows)
    if len(D):
        big = D[D.d_live.abs() > D.se_live]
        RES[f"{pop}/children"]["filter_effect"] = {
            "n": int(len(D)), "pearson": float(np.corrcoef(D.d_eng, D.d_live)[0, 1]),
            "sign_agree_all": float((np.sign(D.d_eng) == np.sign(D.d_live)).mean()),
            "n_clear": int(len(big)), "sign_agree_clear": float((np.sign(big.d_eng) == np.sign(big.d_live)).mean()) if len(big) else None,
            "pearson_clear": float(np.corrcoef(big.d_eng, big.d_live)[0, 1]) if len(big) > 2 else None}
        D.to_csv(KA / f"out/filter_effect_{TAG}_{pop}.csv", index=False)
    # GEN-like children
    gen = {c: v for c, v in nm.items() if v[0].startswith("GEN-")}
    if len(gen) >= 3:
        o, ps2, _ = population(gen, f"{pop}_GENchildren", par_of)
        RES[f"{pop}/GEN_children"] = o
    print(pop, "done", round(time.time() - t0), "s", flush=True)
out["results"] = RES
json.dump(out, open(KA / f"out/score_{TAG}_{'_'.join(POPS)}.json", "w"), indent=1, default=str)
for k, v in RES.items():
    oo = v["old"]; si = v["signal_identity"]
    print(k, v["n_setups"], "| sig", round(si["match"], 4), round(si["extra"], 4), "gate", round(si["gate_identity"], 4) if si["gate_identity"] == si["gate_identity"] else None,
          "| lots", round(oo["match"], 4), round(oo["extra"], 4), "| bias m", None if oo["r_bias"] is None else round(oo["r_bias"], 4),
          "tw", round(oo["level_bias_trade_weighted"], 4), "set", oo["setup_level_bias"] and round(oo["setup_level_bias"], 4), oo["setup_level_bias_ci95_parent_cluster"],
          "| r", oo["setup_pearson"] and round(oo["setup_pearson"], 3), "sign", oo["setup_sign_agree"], "n", oo["setup_n"])
