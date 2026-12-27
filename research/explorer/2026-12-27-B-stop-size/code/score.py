"""B17 scoring (PREREG.md). python score.py counts | main | recent    env B16_DATA. `recent` needs results/survivors.json committed. Educational only - not financial advice.
Everything is kept as sums per cell and day; every luck line redraws the same blocks of 10 sessions for all cells and recomputes each cell's own error (studentised)."""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(os.environ["B16_DATA"]); HERE = Path(__file__).resolve(); RES = HERE.parents[1] / "results"; sys.path.insert(0, str(HERE.parent)); NB, BLOCK, MARGIN = 2000, 10, 2.
TAG = {"25": .25, "50": .5, "100": 1.}; WIDE = ("50", "100"); X = "HT"; KB = 9
EV = dict(zip(range(17), "random minute|opening-range break|day-high break|yesterday's-high break|coil break|1 ATR day|10% day|gap 3%+ at 09:55|gap filled|VWAP cross|VWAP stretch|thrust bar|volume, no move|RSI exit|six-bar run|own news (z 2)|pullback".split("|")))
CTRL, POOL = 1, 10000                                                                     # codes: control 1 long / 0 short; events event*100 + up*10 + follow; pool 10000 + group
def prep(e, groups):
    """cell codes and control strata (side x 9 time bins x 3 ATR bins)"""
    f, st, sr = e.fam.to_numpy(int), e["style"].to_numpy(int), e.src.to_numpy(); e["c"] = np.where(sr == 0, f * 10 + (st > 0), np.where(sr == 2, (e.side > 0) * 1, 0)); names = sorted(set(groups)); m = np.array([names.index(x) for x in groups])
    if (sr == 1).any(): e.loc[sr == 1, "c"] = POOL + m[f[sr == 1]]
    lab = {CTRL: "random minute, long", 0: "random minute, short"} | {ev * 100 + u * 10 + w: f"{EV[ev]} {'up' if u else 'down'}, {'follow' if w else 'fade'}" for ev in EV if ev not in (0, 4, 16) for u in (0, 1) for w in (0, 1)} | {POOL + i: "pool: " + n for i, n in enumerate(names)}
    q = np.quantile(e.atrbp[sr == 2], [1 / 3, 2 / 3]); e["g"] = ((e.side > 0) * 27 + np.minimum((e.k - 3) // 7, KB - 1) * 3 + np.searchsorted(q, e.atrbp)).astype(int); assert set(e.c.unique()) <= set(lab); return lab
def load(rg):
    from stops import pool_rules
    lo, hi = dict(old=("2021-04-01", "2024-09-30"), new=("2025-05-28", "2026-12-23"))[rg]; days = np.load(D / f"days_{rg}.npy", allow_pickle=True); keep = np.flatnonzero((days >= lo) & (days <= hi)); e = pd.read_parquet(D / f"trades_{rg}.parquet", filters=[("t", ">=", int(keep[0])), ("t", "<=", int(keep[-1]))]); e["d"] = e.t.astype(int) - keep[0]
    ok = e[[f"g{x}{s}" for x in X for s in TAG]].notna().all(axis=1); print("rows", len(e), "dropped (no print at entry, or no later price)", int((~ok).sum())); e = e[ok].reset_index(drop=True); lab = prep(e, pool_rules()[2]); cube = np.load(D / f"cube_{rg}.npy", mmap_mode="r"); import pickle; from panel import HALF, BAD
    cal = pickle.load(open(D / f"meta_{rg}.pkl", "rb"))["days"]; U = np.array([x not in HALF | BAD for x in cal]); spy = (cube[0, 0][U][:, 77] / cube[0, 0][U][:, 4] - 1)[keep]; n = e.c[(e.c >= 100) & (e.c < POOL)].nunique(); assert n == 56, n; return e, len(keep), lab, spy > 0
def costs(e, basis="study"):
    """bp per exit x stop. study = backtest entry cost + LR8 exits + 1.4 bp; lr8 = LR8 only (1 bp entry, 0.4 bp fees); strict = B13; none = a stop exit costs the same as any market exit"""
    ct = e.cent.to_numpy(float); tier = np.where(e.gap3, 3., 1.) if basis != "lr8" else 1.; ent = 1. if basis == "lr8" else (ct + 1) * np.where(e.k < 11, 1.4, 1.); mkt = ct + 1 if basis == "strict" else np.maximum(ct, 1.); stp = {"strict": 3 * ct + 4, "none": mkt}.get(basis, np.maximum(2 * ct, 4.)); add = .4 if basis == "lr8" else 1.4; out = {}
    for x in X:
        for s in TAG: k = e[f"k{x}{s}"].to_numpy(); out[x, s] = tier * (ent + np.where(k == 2, stp, np.where(k == 1, 0., mkt))) + add
    return out
def sums(e, T, C):
    """day sums per cell and per control stratum. N net R; D net R minus net R at 0.25; B stop effect, net bp; P price part, bp; Q price part with SPY removed; G gross R"""
    cells = np.sort(e.c.unique()); ci = np.searchsorted(cells, e.c); d = e.d.to_numpy(); ctl = (e.src == 2).to_numpy(); f = lambda v, i, n, m=None: np.bincount((i * T + d) if m is None else (i[m] * T + d[m]), v if m is None else v[m], minlength=n * T).reshape(n, T); one = np.ones(len(e)); Z, S = {"n": f(one, ci, len(cells))}, {"n": f(one, e.g.to_numpy(), 54, ctl)}; u0 = .25 * e.atrbp.to_numpy(float)
    for x in X:
        g0, h0, c0 = e[f"g{x}25"].to_numpy(float), e[f"h{x}25"].to_numpy(float), C[x, "25"]
        for s, a in TAG.items():
            u = a * e.atrbp.to_numpy(float); g, c = e[f"g{x}{s}"].to_numpy(float), C[x, s]; v = dict(N=(g - c) / u, G=g / u, K=(e[f"k{x}{s}"] == 2).to_numpy(float), C=c / u)
            if s != "25": v |= dict(D=(g - c) / u - (g0 - c0) / u0, B=(g - g0) - (c - c0), P=g - g0, Q=e[f"h{x}{s}"].to_numpy(float) - h0)
            for w, y in v.items():
                Z[w, x, s] = f(y, ci, len(cells))
                if w in "NPQ": S[w, x, s] = f(y, e.g.to_numpy(), 54, ctl)
    share = np.zeros((len(cells), 54)); np.add.at(share, (ci, e.g.to_numpy()), 1); return cells, Z, S, share / share.sum(1, keepdims=True)
def draws(T, seed=17): g = np.random.default_rng(seed); s = g.integers(0, T, (NB, T // BLOCK + 1)); i = ((s[:, :, None] + np.arange(BLOCK)) % T).reshape(NB, -1)[:, :T]; return np.stack([np.bincount(r, minlength=T) for r in i]).astype(np.float64)
def infl(z, n): N = np.maximum(n.sum(-1), 1); m = z.sum(-1) / N; return m, (z - m[..., None] * n) / N[..., None]    # mean and each day's influence on it
def stud(m, u, W):
    """t and studentised centred draws, from day influences"""
    se = np.sqrt((u ** 2).sum(-1)); b = u @ W.T; v = (u ** 2) @ W.T - b ** 2 / u.shape[-1]; block = np.std(b, axis=-1, ddof=1); k = np.maximum(block / se, 1.); return m / (se * k), b / np.sqrt(np.maximum(v, 1e-18)) / (k[..., None] if np.ndim(k) else k), se * k
def table(e, T, C, W, up, lab):
    cells, Z, S, sh = sums(e, T, C); n = Z["n"]; R = []; line = {"N": [], "B": []}; elig = (n.sum(1) >= 300) & ((n > 0).sum(1) >= 150); test = (cells >= 100) & elig
    for x in X:
        for s in TAG:
            z = Z["N", x, s]; m, u = infl(z, n); t, b, se = stud(m, u, W); cm, cu = infl(S["N", x, s], S["n"]); xm = m - sh @ cm; xt = stud(xm, u - sh @ cu, W)[0]; best, ib = z.max(1), z.argmax(1); o2 = np.sort(z, 1); i2 = np.argsort(z, 1); r_ = np.arange(len(n))
            with np.errstate(all="ignore"): de = np.where(n >= 3, z / n, np.nan)
            r = dict(c=cells, name=[lab[c] for c in cells], exit=x, stop=TAG[s], n=n.sum(1).astype(int), days=(n > 0).sum(1), eligible=elig, grossR=Z["G", x, s].sum(1) / n.sum(1), costR=Z["C", x, s].sum(1) / n.sum(1), netR=m, day_t=t, R_se=se, day_eq=np.nanmean(de, 1), days3=np.isfinite(de).sum(1), wo_best=(z.sum(1) - best) / (n.sum(1) - n[r_, ib]), wo_top2=(z.sum(1) - o2[:, -2:].sum(1)) / (n.sum(1) - n[r_, i2[:, -1]] - n[r_, i2[:, -2]]), best_share=np.where(z.sum(1) > 0, best / np.where(z.sum(1) > 0, z.sum(1), 1), np.nan), up_days=z[:, up].sum(1) / n[:, up].sum(1), down_days=z[:, ~up].sum(1) / n[:, ~up].sum(1), vs_random=xm, vs_random_t=xt, stopped=Z["K", x, s].sum(1) / n.sum(1))
            if s in WIDE:
                line["N"].append(b[test]); m, u = infl(Z["B", x, s], n); t, b, se = stud(m, u, W); line["B"].append(np.abs(b[test])); r |= dict(effect_bp=m, effect_t=t, effect_se=se, price_bp=Z["P", x, s].sum(1) / n.sum(1), price_nospy=Z["Q", x, s].sum(1) / n.sum(1), dR=Z["D", x, s].sum(1) / n.sum(1))
            R.append(pd.DataFrame(r))
    o = pd.concat(R, ignore_index=True); o["crit_R"], o["crit_B"] = (float(np.quantile(np.concatenate(line[w]).max(0), .95)) for w in "NB"); return o, (cells, Z, S, sh, W, up, test)
def survive(o): return o.eligible & (o.c >= 100) & (o.stop > .25) & (o.day_t > o.crit_R) & (o.effect_t > o.crit_B) & (o.dR > 0) & (o.day_eq > 0) & (o.days3 >= 100) & (o.wo_best > 0) & (o.best_share < .5) & (o.up_days > 0) & (o.down_days > 0) & (o.vs_random > 0) & (o.vs_random_t > 1.645)
def answer(pack, x="H"):
    """the question itself: price part in bp, equal weight per cell, with one luck line over all rows shown as tested"""
    cells, Z, S, sh, W, up, test = pack; ev = test & (cells < POOL); po = test & (cells >= POOL); fo = ev & (cells % 10 == 1); fa = ev & (cells % 10 == 0); n = Z["n"]; R, L = [], []
    for s in WIDE:
        pm, pu = infl(Z["P", x, s], n); qm, qu = infl(Z["Q", x, s], n); cm, cu = infl(S["P", x, s], S["n"]); bm, bu = infl(Z["B", x, s], n); rm, ru = infl(S["P", x, s].sum(0), S["n"].sum(0)); xm, xu = pm - sh @ cm, pu - sh @ cu; av = lambda v, k: v[k].mean(0); hd = lambda m_, k: float((Z["P", x, s][:, m_].sum(1) / np.maximum(n[:, m_].sum(1), 1))[k].mean())
        rows = [("events", ev, True, av(pm, ev), av(pu, ev)), ("events, follow minus fade", None, True, av(pm, fo) - av(pm, fa), av(pu, fo) - av(pu, fa)), ("events minus random", ev, True, av(xm, ev), av(xu, ev)), ("random minutes", None, True, rm, ru)] + ([("pool", po, True, av(pm, po), av(pu, po)), ("pool minus random", po, True, av(xm, po), av(xu, po))] if po.any() else [])
        for nm, k, _, m, u in rows:
            t, b, se = stud(np.float64(m), u, W); L.append(np.abs(b)); R.append(dict(what=nm, exit=x, stop=TAG[s], price_bp=m, t=t, se=se) | (dict(price_nospy=av(qm, k), up_days=hd(up, k), down_days=hd(~up, k), effect_net_bp=av(bm, k), netR=float((Z["N", x, s].sum(1) / n.sum(1))[k].mean()), netR_25=float((Z["N", x, "25"].sum(1) / n.sum(1))[k].mean())) if nm in ("events", "pool") else {}))
    o = pd.DataFrame(R); cr = float(np.quantile(np.max(L, 0), .95)); o["lo"], o["hi"], o["crit"] = o.price_bp - cr * o.se, o.price_bp + cr * o.se, cr; o["label"] = [label(r) for r in o.itertuples()]; return o
def label(r):
    if r.what not in ("events", "pool"): return "above zero" if r.lo > 0 else "below zero" if r.hi < 0 else "not shown"
    if r.lo > 0 and min(r.price_nospy, r.up_days, r.down_days) > 0: return "BETTER" + (", too small to matter" if r.hi < MARGIN else "")
    if r.hi < 0: return "WORSE" + (", too small to matter" if r.lo > -MARGIN else "")
    return "NO MATERIAL DIFFERENCE" if max(abs(r.lo), abs(r.hi)) < MARGIN else "UNCLEAR"
def confirm(o, S, crit=.05):
    """RECENT label for frozen survivors: Holm one-sided p from the studentised draws (p column) over all of them; pool survivors cannot be confirmed"""
    keep = [(a["c"], a["exit"], a["stop"]) for a in S if a["c"] < POOL]; q = o[[(r.c, r.exit, r.stop) in keep for r in o.itertuples()]].copy(); q = q.sort_values("p"); run, h = 0., []
    for i, p in enumerate(q.p): run = max(run, min(1., p * (len(q) - i))); h.append(run)
    q["holm"] = h; ok = (q.netR > 0) & (q.day_eq > 0) & (q.wo_best > 0) & (q.best_share < .5) & (q.effect_bp > 0) & (q.dR > 0) & (q.up_days > 0) & (q.down_days > 0) & (q.vs_random > 0); q["label"] = np.where(ok & (q.holm < crit) & (q.p_effect < crit), "PASS", np.where(ok, "PROMISING", "DID NOT REPEAT")); return q
def pvals(o, pack):
    cells, Z, S, sh, W, up, test = pack; o["p"] = o["p_effect"] = np.nan
    for r in o[(o.stop > .25) & (o.c >= 100)].itertuples():
        i = int(np.searchsorted(cells, r.c)); s = {v: k for k, v in TAG.items()}[r.stop]
        for w, col in (("N", "p"), ("B", "p_effect")): m, u = infl(Z[w, r.exit, s][i], Z["n"][i]); t, b, _ = stud(m, u, W); o.loc[r.Index, col] = (1 + (b >= t).sum()) / (NB + 1)
    return o
if __name__ == "__main__":
    w = sys.argv[1]; pd.set_option("display.width", 260, "display.max_columns", 50, "display.max_rows", 500); rg = "new" if w == "recent" else "old"; sys.path.insert(0, str(HERE.parents[2] / "2026-12-27-B-edge-before-costs/code"))
    if w == "recent":
        subprocess.run(["git", "ls-files", "--error-unmatch", str(RES / "survivors.json")], check=True, cwd=RES); assert not subprocess.run(["git", "status", "--porcelain", str(RES / "survivors.json")], capture_output=True, text=True, cwd=RES).stdout, "commit survivors first"
    e, T, lab, up = load(rg); W = draws(T)
    if w == "counts":                                                                        # every day's outcomes get a random sign, so no average is revealed
        g = np.random.default_rng(5).choice([-1., 1.], T)[e.d]; C0 = {k: np.zeros(len(e)) for k in costs(e)}
        for x in X:
            for s in TAG: e[f"g{x}{s}"] *= g; e[f"h{x}{s}"] *= g
        o, pk = table(e, T, C0, W, up, lab); o = o[o.stop > .25]; o["visible_R"] = (o.crit_R + .84) * o.R_se; o["visible_effect_bp"] = (o.crit_B + .84) * o.effect_se; o[["c", "name", "exit", "stop", "n", "days", "eligible", "visible_R", "visible_effect_bp"]].to_csv(RES / "counts.csv", index=False, float_format="%.4f"); a = answer(pk); a["visible_bp"] = (a.crit + .84) * a.se; a[["what", "stop", "visible_bp"]].to_csv(RES / "counts_answer.csv", index=False, float_format="%.4f")
        print(o[["name", "exit", "stop", "n", "days", "eligible", "visible_R", "visible_effect_bp"]].round(3).to_string()); print(a[["what", "stop", "visible_bp"]].round(3).to_string()); sys.exit()
    o, pk = table(e, T, costs(e), W, up, lab); o["survives"] = survive(o); o = pvals(o, pk) if w == "recent" else o; o.to_csv(RES / f"{w}.csv", index=False, float_format="%.5f"); a = pd.concat([answer(pk, x) for x in X]); a.to_csv(RES / f"{w}_answer.csv", index=False, float_format="%.5f"); print(a.round(3).to_string()); print(o[["name", "exit", "stop", "n", "netR", "day_t", "effect_bp", "effect_t", "price_bp", "dR", "vs_random", "survives"]].round(3).to_string())
    if w == "main": json.dump([dict(c=int(r.c), name=r.name_, exit=r.exit, stop=r.stop) for r in o[o.survives].rename(columns={"name": "name_"}).itertuples()], open(RES / "survivors.json", "w"), indent=1); print("survivors", int(o.survives.sum()))
    else: q = confirm(o, json.load(open(RES / "survivors.json"))); q.to_csv(RES / "confirm.csv", index=False); print(q)
    for b in ("lr8", "strict", "none"): q, pk2 = table(e, T, costs(e, b), W, up, lab); q[["c", "name", "exit", "stop", "netR", "day_t", "effect_bp"]].to_csv(RES / f"{w}_cost_{b}.csv", index=False, float_format="%.5f"); print(b, "best net R cells", q[(q.stop > .25) & (q.c >= 100)].nlargest(3, "netR")[["name", "exit", "stop", "netR", "day_t"]].round(3).values.tolist())
    f = e.copy()                                                                             # exit T, the other order inside a bar: target first
    for s, v in TAG.items(): m = f[f"b{s}"] == 1; d = .5 * f.atrbp[m] - f.loc[m, f"gT{s}"]; f.loc[m, f"gT{s}"] += d; f.loc[m, f"hT{s}"] += d; f.loc[m, f"kT{s}"] = 1
    answer(table(f, T, costs(f), W, up, lab)[1], "T").to_csv(RES / f"{w}_answer_target_first.csv", index=False, float_format="%.5f"); k = (e.late25 + e.late50 + e.late100) == 0; print("late exits share", {s: float(e[f"late{s}"].mean()) for s in TAG}); answer(table(e[k].reset_index(drop=True), T, costs(e[k]), W, up, lab)[1]).to_csv(RES / f"{w}_answer_no_late.csv", index=False, float_format="%.5f")
