"""A10 T2, gates G1a and G5, Track A (2-year screen only). Frozen rules: PREREG, AMENDMENTS, ADDENDUM.
  python -B score.py se     SEs and smallest visible gaps -> se.json (prints no gap)
  python -B score.py gaps   refuses to run without se.json -> results.json
Choices the frozen text leaves open, fixed here before any gap was read:
 - Windows of rule 16 are counted back from 2026-10-07 on clean days. G1a: 7 windows of 49. G5: back-to-back 22-day score windows, each
   with the 27 days before it as pick window (16 windows, df 15); the 7 non-overlapping 27+22 windows are a printed sensitivity.
 - Spec score = total excess R / trades over the window; block bootstrap is circular; G5 picks are held fixed in the bootstrap.
 - No-floor gap = mean over days of (total excess / trades, kept - rejected), cells weighted by kept specs; pooled over days shown beside it.
   G5 without a floor drops the H2 floor; ranking still needs the H1 floor (a variant ranks every spec with any H1 trade).
 - Best days = the 1 or 2 days whose removal shrinks the gap most in its own direction, one at a time.
Educational only - not financial advice."""
import json, math, os, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE, P = Path(__file__).resolve().parent, Path(os.environ["A10_PANEL"])
ND, NB, B = 49, 27, 4000
CELLS = ["long capped", "long open", "short capped", "short open"]
rnd = lambda x, k=4: None if x is None or not np.isfinite(x) else round(float(x), k)


# ---------- t distribution (no scipy) ----------
def t_p(t, df):
    x = np.linspace(0, math.pi / 2, 200001)                    # t = sqrt(df) tan(a): density is cos(a)^(df-1)
    y = np.cos(x) ** (df - 1)
    a = math.atan(abs(t) / math.sqrt(df))
    return float(y[x >= a].sum() / y.sum())


def t_q(df, p=.05):
    lo, hi = 0., 50.
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if t_p(m, df) > p else (lo, m)
    return lo


# ---------- data ----------
def load():
    f = pd.read_parquet(P / "specs.parquet")
    m = np.load(P / "march.npz")
    f["mar_n"], f["mar_s"] = m["n"], m["s"]
    keep = (f.in_registry & ~f.lab_seed & f.rankable).to_numpy()
    ix = np.flatnonzero(keep)
    ix = ix[~f.key.iloc[ix].duplicated().to_numpy()]
    fl = pd.read_csv(P / "days.csv", dtype=str, keep_default_na=False).set_index("date")["flag"]
    out = []
    for name, ks in (("forward", "NSGC"), ("history", "NSC")):
        z = np.load(P / f"{name}.npz")
        assert (z["key"] == f.key.to_numpy(str)).all() and (z["run"] == f.run.to_numpy(str)).all()
        ok = (fl.loc[z["days"]] == "").to_numpy()
        d = {k: z[k][np.ix_(ix, np.flatnonzero(ok))].astype(np.float32) for k in ks}
        if name == "forward":
            d["CG"] = z["CG"][np.ix_(ix, np.flatnonzero(ok))]
            d["XG"] = d["G"] - d.pop("CG")
            d.pop("G")
        d["X"] = d["S"] - d.pop("C")
        d["days"] = z["days"][ok]
        out.append(d)
    g = f.iloc[ix].reset_index(drop=True)
    g["cell"] = (g.side == "short") * 2 + g.geom.isin(["hold", "holdtr"])
    g["active"] = g.per_day.between(1, 40)
    assert len(g) == 43413 and g.active.sum() == 28450 and out[0]["N"].shape[1] == ND and out[0]["days"][NB - 1] == "2026-11-13"
    g["pos"] = (g.train_exp_r > 0) & (g.valid_exp_r > 0)
    assert (g.active & g.pos).sum() == 284 and ((g.active & g.pos) == g.tier1).all()
    return g, out[0], out[1]


# ---------- gap engine ----------
def elig(N, trades, days):
    return (N.sum(1) >= trades) & ((N > 0).sum(1) >= days)


class Gap:
    """Kept v rejected inside side x exit cells, weighted by kept specs; cells with < 10 on either side dropped (minc)."""

    def __init__(s, cell, kept, rej, minc=10):
        s.c = []
        for c in range(4):
            k, r = np.flatnonzero(kept & (cell == c)), np.flatnonzero(rej & (cell == c))
            if min(len(k), len(r)) >= minc:
                s.c.append((c, k, r))
        s.w = np.array([len(k) for _, k, _ in s.c], float)
        s.n = [(CELLS[c], len(k), len(r)) for c, k, r in s.c]
        s.testable = kept.sum() >= 30 and rej.sum() >= 30 and len(s.c) >= 2

    def side(s, X, N, W, j):
        """Cell-weighted mean of spec scores under day weights W (days x draws); j = 1 kept, 2 rejected."""
        out = 0
        for q, w in zip(s.c, s.w):
            i = q[j]
            tot, cnt = 0, 0
            for h in np.array_split(i, max(1, len(i) // 2000)):
                n = N[h] @ W
                with np.errstate(all="ignore"):
                    v = np.where(n > 0, (X[h] @ W) / n, 0)
                tot, cnt = tot + v.sum(0, dtype=float), cnt + (n > 0).sum(0)
            with np.errstate(all="ignore"):
                out = out + w * tot / cnt
        return out / s.w.sum()

    def gap(s, X, N, W=None):
        one = W is None or W.ndim == 1
        W = np.ones((N.shape[1], 1), np.float32) if W is None else np.asarray(W, np.float32).reshape(N.shape[1], -1)
        v = s.side(X, N, W, 1) - s.side(X, N, W, 2)
        return float(v[0]) if one else v

    def spec_w(s, m, j):
        v = np.zeros(m)
        for q, w in zip(s.c, s.w):
            v[q[j]] = w / len(q[j]) / s.w.sum()
        return v

    def record(s, S, N, j):
        """Group record: mean of spec averages; robust figures on the same weighting."""
        D = N.shape[1]
        f = lambda W: s.side(S, N, W.astype(np.float32), j)
        full = float(f(np.ones((D, 1)))[0])
        o = np.argsort(f(1 - np.eye(D)))                      # biggest fall when left out = best day
        w1, w2 = np.ones((D, 1)), np.ones((D, 1))
        w1[o[:1]], w2[o[:2]] = 0, 0
        v = s.spec_w(len(N), j)
        con = (v / np.maximum(N.sum(1), 1)) @ S
        with np.errstate(all="ignore"):
            dm = (v @ S) / (v @ N)
        dm = dm[np.isfinite(dm)]
        return dict(avg_r=rnd(full), wo_best_day=rnd(f(w1)[0]), wo_top2_days=rnd(f(w2)[0]), best_day=int(o[0]),
                    best_day_share=rnd(con.max() / con.sum(), 3) if con.sum() > 0 else "n/a (total not positive)",
                    day_t=rnd(dm.mean() / (dm.std(ddof=1) / math.sqrt(len(dm))), 2), green_days=int((dm > 0).sum()), days=len(dm))

    def nofloor(s, X, N):
        D = N.shape[1]
        num, den, pool = np.zeros(D), np.zeros(D), 0
        for (c, k, r), w in zip(s.c, s.w):
            xk, nk, xr, nr = (a.sum(0, dtype=float) for a in (X[k], N[k], X[r], N[r]))
            ok = (nk > 0) & (nr > 0)
            num[ok] += w * (xk[ok] / nk[ok] - xr[ok] / nr[ok])
            den[ok] += w
            pool += w * (xk.sum() / nk.sum() - xr.sum() / nr.sum())
        ok = den > 0
        return dict(per_day_mean=rnd((num[ok] / den[ok]).mean()), pooled_over_days=rnd(pool / s.w.sum()), days=int(ok.sum()))


def boot_w(D, block, seed):
    rng = np.random.default_rng(seed)
    nb = math.ceil(D / block)
    st = rng.integers(0, D, (B, nb))
    idx = ((st[:, :, None] + np.arange(block)) % D).reshape(B, -1)[:, :D]
    W = np.zeros((D, B), np.float32)
    np.add.at(W, (idx.ravel(), np.repeat(np.arange(B), D)), 1)
    return W


def boot_se(G, X, N):
    out = []
    for b in (1, 5):
        W = boot_w(N.shape[1], b, 10 + b)
        out.append(float(np.nanstd(np.concatenate([G.gap(X, N, W[:, i:i + 500]) for i in range(0, B, 500)]), ddof=1)))
    return out


# ---------- the two gates ----------
def g1a(g, N, kept=None, pop=None, tr=15, dy=5):
    pop = g.active.to_numpy() if pop is None else pop
    kept = g.pos.to_numpy() if kept is None else kept
    e = pop & elig(N, tr, dy)
    return Gap(g.cell.to_numpy(), e & kept, e & ~kept)


def g5(g, d, a, b, c, pop=None, f1=(8, 3), f2=(8, 3), minc=10):
    """Rank on days a:b, compare on b:c. Best fifth of each cell on net excess per trade."""
    pop = g.active.to_numpy() if pop is None else pop
    N1, N2, cell = d["N"][:, a:b], d["N"][:, b:c], g.cell.to_numpy()
    e = pop & elig(N1, *f1) & (elig(N2, *f2) if f2 else True)
    with np.errstate(all="ignore"):
        sc = d["X"][:, a:b].sum(1) / N1.sum(1)
    kept = np.zeros(len(g), bool)
    for k in range(4):
        i = np.flatnonzero(e & (cell == k))
        kept[i[np.argsort(-sc[i], kind="stable")[:round(len(i) / 5)]]] = True
    return Gap(cell, kept, e & ~kept, minc), e, kept


def windows(H):
    L = H["N"].shape[1]
    w1 = [(e - ND, e) for e in range(L, ND - 1, -ND)][::-1]
    w5 = [(e - 22 - NB, e - 22, e) for e in range(L, 48, -22)][::-1]
    w5b = [(a, a + NB, b) for a, b in w1]
    return w1, w5, w5b


def se_phase():
    g, F, H = load()
    w1, w5, w5b = windows(H)
    out = {"label": "2-year screen. SEs and smallest visible gaps, saved before any gap was read. Educational only - not financial advice"}
    for name in ("G1a", "G5"):
        G, d2 = (g1a(g, F["N"]), slice(None)) if name == "G1a" else (g5(g, F, 0, NB, ND)[0], slice(NB, ND))
        N, X, XG = F["N"][:, d2], F["X"][:, d2], F["XG"][:, d2]
        net, gr = boot_se(G, X, N), boot_se(G, XG, N)
        if name == "G1a":
            hs = [g1a(g, H["N"][:, a:b]).gap(H["X"][:, a:b], H["N"][:, a:b]) for a, b in w1]
            alt = {}
            hs0 = [g1a(g, H["N"][:, a:a + ND]).gap(H["X"][:, a:a + ND], H["N"][:, a:a + ND]) for a in range(0, H["N"].shape[1] - ND + 1, ND)]
            alt["windows counted from 2025-03-24 instead"] = dict(sd=rnd(np.std(hs0, ddof=1), 5), windows=len(hs0))
        else:
            f5 = lambda w: g5(g, H, *w)[0].gap(H["X"][:, w[1]:w[2]], H["N"][:, w[1]:w[2]])
            hs = [f5(w) for w in w5]
            hb = [f5(w) for w in w5b]
            alt = {"7 separate 27+22-day windows instead": dict(sd=rnd(np.std(hb, ddof=1), 5), windows=len(hb))}
        assert np.isfinite(hs).all()
        sd = float(np.std(hs, ddof=1))
        se = max(*net, sd)
        out[name] = dict(testable=bool(G.testable), cells=G.n, cells_dropped=4 - len(G.c), kept=int(G.w.sum()), rejected=int(sum(c[2] for c in G.n)),
                         boot_1day=rnd(net[0], 5), boot_5day=rnd(net[1], 5), history_sd=rnd(sd, 5), history_windows=len(hs), df=len(hs) - 1, history_alt=alt,
                         se_net=se, smallest_visible_gap_net=rnd(3.4 * se), boot_gross_1day=rnd(gr[0], 5), boot_gross_5day=rnd(gr[1], 5),
                         se_gross=max(gr) * se / max(net), smallest_visible_gap_gross=rnd(3.4 * max(gr) * se / max(net)))
    json.dump(out, open(HERE / "se.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def describe(G, d, sl=slice(None), days=None):
    """All views of one comparison on days sl."""
    N, X, XG, S = d["N"][:, sl], d["X"][:, sl], d["XG"][:, sl], d["S"][:, sl]
    days = d["days"][sl]
    o = dict(kept=int(G.w.sum()), rejected=int(sum(c[2] for c in G.n)), cells=G.n)
    if not G.c:
        return o
    for k, A in (("net", X), ("gross", XG)):
        full = G.gap(A, N)
        sg = np.sign(full)
        loo = sg * G.gap(A, N, 1 - np.eye(len(days)))
        top = np.argsort(loo)[:2]
        w1, w2 = np.ones(len(days)), np.ones(len(days))
        w1[top[0]] = 0; w2[top] = 0
        o[f"gap_{k}"], o[f"gap_{k}_wo_best_day"], o[f"gap_{k}_wo_best2_days"] = rnd(full), rnd(G.gap(A, N, w1)), rnd(G.gap(A, N, w2))
        o[f"gap_{k}_best_days"] = [str(days[i]) for i in top]
        o[f"gap_{k}_no_floor"] = G.nofloor(A, N)
        o[f"gap_{k}_by_cell"] = {CELLS[c]: rnd(Gap.gap(_one(G, i), A, N)) for i, (c, _, _) in enumerate(G.c)}
        o[f"excess_{k}_kept"], o[f"excess_{k}_rejected"] = (rnd(G.side(A, N, np.ones((len(days), 1), np.float32), j)[0]) for j in (1, 2))
    o["gap_raw_r"] = rnd(G.gap(S, N))
    for j, n in ((1, "kept"), (2, "rejected")):
        r = G.record(S, N, j)
        r["best_day"] = str(days[r["best_day"]])
        r["trades"] = int(sum(N[q[j]].sum(dtype=float) for q in G.c))
        r["share_of_specs_above_0"] = rnd(np.mean(np.concatenate([S[q[j]].sum(1) / np.maximum(N[q[j]].sum(1), 1) for q in G.c]) > 0), 3)
        o[f"raw_r_{n}"] = r
    return o


def _one(G, i):
    q = Gap.__new__(Gap)
    q.c, q.w = [G.c[i]], G.w[[i]]
    return q


def drops(g, N, kept, pop, tr, dy):
    rows = []
    n, k = N.sum(1), (N > 0).sum(1)
    for c in [None, 0, 1, 2, 3]:
        for lab, m in (("kept", kept), ("rejected", ~kept)):
            i = pop & m & (True if c is None else (g.cell == c).to_numpy())
            few, thin = i & (n < tr), i & (n >= tr) & (k < dy)
            rows.append(dict(cell="all" if c is None else CELLS[c], side=lab, specs=int(i.sum()), too_few_trades=int(few.sum()), too_few_days=int(thin.sum()),
                             dropped_share=rnd((few | thin).sum() / max(1, i.sum()), 3)))
    return rows


def gaps_phase():
    se = json.load(open(HERE / "se.json"))
    g, F, H = load()
    N, act, pos = F["N"], g.active.to_numpy(), g.pos.to_numpy()
    R = {"label": "2-year screen, Track A, forward days 2026-10-08..12-23 (49 clean sessions). Educational only - not financial advice", "se_first": se}
    G = g1a(g, N)
    a = describe(G, F)
    for h, sl in (("H1", slice(0, NB)), ("H2", slice(NB, ND))):
        a[h] = dict(gap_net=rnd(G.gap(F["X"][:, sl], N[:, sl])), gap_gross=rnd(G.gap(F["XG"][:, sl], N[:, sl])),
                    raw_r_kept=G.record(F["S"][:, sl], N[:, sl], 1)["avg_r"], raw_r_rejected=G.record(F["S"][:, sl], N[:, sl], 2)["avg_r"])
    a["drops"] = drops(g, N, pos, act, 15, 5)
    G5, e5, k5 = g5(g, F, 0, NB, ND)
    s2 = slice(NB, ND)
    b = describe(G5, F, s2)
    N1, N2 = N[:, :NB], N[:, s2]
    b["drops"] = [dict(cell=c, specs=int(m.sum()), fails_H1_floor=int((m & ~elig(N1, 8, 3)).sum()), fails_H2_floor_only=int((m & elig(N1, 8, 3) & ~elig(N2, 8, 3)).sum()),
                       dropped_share=rnd((m & ~e5).sum() / m.sum(), 3)) for c, m in [("all", act)] + [(CELLS[k], act & (g.cell == k).to_numpy()) for k in range(4)]]
    # H2 floor only bites after ranking on H1: re-rank without it
    Gn, en, kn = g5(g, F, 0, NB, ND, f2=None)
    b["drops_after_ranking_without_H2_floor"] = dict(kept=rnd((kn & ~elig(N2, 8, 3)).sum() / kn.sum(), 3), rejected=rnd((en & ~kn & ~elig(N2, 8, 3)).sum() / (en & ~kn).sum(), 3))
    Ga = g5(g, F, 0, NB, ND, f1=(1, 1), f2=None)[0]
    for k, A in (("net", "X"), ("gross", "XG")):
        b[f"gap_{k}_no_floor"] = Gn.nofloor(F[A][:, s2], N2)
        b[f"gap_{k}_no_floor_any_H1_trade"] = Ga.nofloor(F[A][:, s2], N2)
    ps = {}
    for n, o in (("G1a", a), ("G5", b)):
        z = se[n]
        o["se_net"], o["df"], q = rnd(z["se_net"], 5), z["df"], t_q(z["df"])
        o["t"], o["p"] = rnd(o["gap_net"] / z["se_net"], 2), t_p(o["gap_net"] / z["se_net"], z["df"])
        o["range95_net"] = [rnd(o["gap_net"] + s * q * z["se_net"]) for s in (-1, 1)]
        o["range95_gross"] = [rnd(o["gap_gross"] + s * q * z["se_gross"]) for s in (-1, 1)]
        ps[n] = o["p"]
    lo, hi = sorted(ps, key=ps.get)
    a_ = {lo: min(1, 2 * ps[lo])}
    a_[hi] = min(1, max(a_[lo], ps[hi]))
    for n, o in (("G1a", a), ("G5", b)):
        o["holm_p"] = a_[n]
        s = np.sign(o["gap_net"])
        o["checks"] = {"testable": se[n]["testable"], "holm_below_0.05": o["holm_p"] < .05, "unadjusted_below_0.05": o["p"] < .05,
                       "same_sign_wo_best_and_best2": bool(np.sign(o["gap_net_wo_best_day"]) == s == np.sign(o["gap_net_wo_best2_days"])),
                       "same_sign_no_floor": bool(np.sign(o["gap_net_no_floor"]["per_day_mean"]) == s == np.sign(o["gap_net_no_floor"]["pooled_over_days"])),
                       "gross_same_sign": bool(np.sign(o["gap_gross"]) == s)}
    a["checks"]["H1_H2_same_sign"] = bool(np.sign(a["H1"]["gap_net"]) == np.sign(a["H2"]["gap_net"]) == np.sign(a["gap_net"]))
    b["checks"]["kept_raw_r_above_0_and_wo_best2"] = bool(b["raw_r_kept"]["avg_r"] > 0 and b["raw_r_kept"]["wo_top2_days"] > 0)
    for n, o in (("G1a", a), ("G5", b)):
        c = {k: v for k, v in o["checks"].items() if k not in ("holm_below_0.05", "unadjusted_below_0.05", "gross_same_sign")}
        up = o["gap_net"] > 0
        res = "NOT SHOWN" + (" (UNDERPOWERED)" if se[n]["smallest_visible_gap_net"] > .05 else "")
        if o["checks"]["holm_below_0.05"] and all(c.values()):
            res = ("WORKS" if up else "LEAK") if o["checks"]["gross_same_sign"] else "COST ONLY"
        o["result"] = res
        for lab, x in se[n]["history_alt"].items():
            s_ = max(se[n]["boot_1day"], se[n]["boot_5day"], x["sd"])
            o.setdefault("alt_se", {})[lab] = dict(se=rnd(s_, 5), df=x["windows"] - 1, p=t_p(o["gap_net"] / s_, x["windows"] - 1))
    R["G1a"], R["G5"] = a, b
    # ---- sensitivities and descriptions: no p, cannot change the verdict ----
    brief = lambda o: {k: v for k, v in o.items() if k in ("kept", "rejected", "gap_net", "gap_gross", "gap_raw_r", "gap_net_wo_best_day", "gap_net_wo_best2_days", "gap_net_no_floor", "raw_r_kept", "raw_r_rejected", "excess_net_kept", "excess_net_rejected")}
    nm = int(np.load(P / "march.npz")["sessions"])
    tn = g.train_n - g.mar_n
    te = (g.train_exp_r * g.train_n - g.mar_s) / tn.where(tn > 0)
    ac2 = ((g.all_n - g.mar_n) / (426 - nm)).between(1, 40) & (tn >= 30)
    p2 = ((te > 0) & (g.valid_exp_r > 0)).to_numpy()
    pl = (g.how == "exact").to_numpy()
    sens = {}
    m1 = brief(describe(g1a(g, N, p2, ac2.to_numpy()), F))
    m1["labels"] = dict(kept_before_floor=int((p2 & ac2).sum()), also_kept_in_main=int((p2 & ac2 & act & pos).sum()), main_kept=284)
    sens["G1a labels without 2025-03-03..03-21"] = m1
    sens["G1a plain-redraw keys only"] = brief(describe(g1a(g, N, pop=act & pl), F))
    sens["G1a 30-trade floor"] = brief(describe(g1a(g, N, tr=30), F))
    sens["G5 labels without 2025-03-03..03-21 (only the activity filter moves)"] = brief(describe(g5(g, F, 0, NB, ND, ac2.to_numpy())[0], F, s2))
    sens["G5 plain-redraw keys only"] = brief(describe(g5(g, F, 0, NB, ND, act & pl)[0], F, s2))
    sens["G5 30-trade floor (15 in each half)"] = brief(describe(g5(g, F, 0, NB, ND, f1=(15, 3), f2=(15, 3))[0], F, s2))
    t1 = describe(g5(g, F, 0, NB, ND, act & pos)[0], F, s2)
    t1m = describe(g5(g, F, 0, NB, ND, act & pos, minc=3)[0], F, s2)
    sens["G5 inside as-of tier 1 only (cells with >= 10 a side)"] = brief(t1)
    sens["G5 inside as-of tier 1 only (cells with >= 3 a side)"] = brief(t1m)
    R["sensitivities"] = sens
    cell = g.cell.to_numpy()
    e = elig(N, 15, 5)
    b1 = Gap(cell, e & act & pos, e & ~act & pos, 1)
    R["G1b"] = dict(note="kept = tier 1, rejected = both blocks > 0 but outside 1-40 trades a day; cells of any size; description", specs_rejected=int((~act & pos).sum()),
                    too_rare=int((pos & (g.per_day < 1)).sum()), too_busy=int((pos & (g.per_day > 40)).sum()), drops=drops(g, N, act, pos, 15, 5)[:2], **brief(describe(b1, F)))
    tf, vf = (g.train_exp_r <= 0).to_numpy(), (g.valid_exp_r <= 0).to_numpy()
    stage = np.select([(g.per_day < 1).to_numpy(), (g.per_day > 40).to_numpy(), tf & vf, tf, vf], ["too rare", "too busy", "both fail", "train fails", "valid fails"], "kept (tier 1)")
    R["by_reason"] = {}
    t = np.flatnonzero(e & (stage == "kept (tier 1)"))
    kw = np.bincount(cell[t], minlength=4)
    for x in ["kept (tier 1)", "train fails", "valid fails", "both fail", "too rare", "too busy"]:
        m = stage == x
        q = Gap(cell, e & m, e & m, 1)
        q.w = np.array([kw[c] for c, _, _ in q.c], float)             # same side x exit mix as tier 1
        one = np.ones((ND, 1), np.float32)
        r = q.record(F["S"], N, 1)
        r["best_day"] = str(F["days"][r["best_day"]])
        R["by_reason"][x] = dict(specs=int(m.sum()), eligible=int((e & m).sum()), dropped_share=rnd(1 - (e & m).sum() / m.sum(), 3), excess_net=rnd(q.side(F["X"], N, one, 1)[0]),
                                 excess_gross=rnd(q.side(F["XG"], N, one, 1)[0]), raw_r=r)
    json.dump(R, open(HERE / "results.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in R.items() if k != "se_first"}, indent=1))


if __name__ == "__main__":
    {"se": se_phase, "gaps": gaps_phase}[sys.argv[1]]()
