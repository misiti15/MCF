"""TURNS_1130 stage 3: CHECK and T2, scored once with the FIT-frozen orientations, cuts and models (PREREG.md).
Usage (repo root): python research/turns_1130/score_oos.py BUILD_DIR
Educational only - not financial advice."""
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, "research/turns_1130")
import common as C  # noqa: E402

W = Path(sys.argv[1]); HERE = Path("research/turns_1130")
LBAR = 4.29
SPL = ("FIT", "CHECK", "T2")


def load():
    I = pd.read_parquet(W / "intraday.parquet"); D = pd.read_parquet(W / "daily.parquet")
    C.no_locked(I.date.unique()); C.no_locked(D.date.unique())
    I = I[I.k == 0].copy()
    cls = C.classes()
    for E, clock in ((I, "I"), (D, "D")):
        E["per"] = E.date.map(C.period)
        E["cls"] = E.symbol.map(cls).fillna("stock")
        m = (0.5 if clock == "I" else 1.0) * E.atr
        E["cost"] = C.livel(E.ent, m, E.y3)
        E["lt_net"] = E.ltR - E.cost
    return I[I.per != "none"].copy(), D[D.per != "none"].copy()


def ind_stats(E, f, sg, cuts):
    x = E[f].astype(float).replace([np.inf, -np.inf], np.nan); ok = x.notna()
    xs, ys, ds = sg * x[ok].to_numpy(), E.y[ok].to_numpy(), E.date[ok].to_numpy()
    if len(xs) < 50:
        return None, None
    t, g = C.clustered_rank_t(xs, ys, ds)
    b = np.searchsorted(cuts, xs, side="right")
    rates = pd.Series(ys).groupby(b).mean()
    top = b == len(cuts)
    mono = pd.Series(rates.index).corr(pd.Series(rates.values), method="spearman") if len(rates) > 2 else np.nan
    lt = E.lt_net[ok].to_numpy()
    mon = pd.Series(ds).str[:7]
    msign = []
    for mth, idx in pd.Series(range(len(xs))).groupby(mon.to_numpy()):
        ii = idx.to_numpy()
        if len(ii) >= 40 and len(np.unique(ys[ii])) > 1:
            msign.append(C.auc(ys[ii], xs[ii]) > 0.5)
    base = ys.mean()
    y3 = E.y3[ok].to_numpy(); dec = y3 != 0
    return dict(n=int(len(xs)), base=float(base), auc=C.auc(ys, xs), t=t,
                auc_decided=C.auc(ys[dec], xs[dec]), turn_given_decided=float(ys[dec].mean()),
                top_turn_given_decided=float(ys[dec & top].mean()) if (dec & top).any() else np.nan,
                auc_move=C.auc(dec.astype(int), xs), top_n=int(top.sum()),
                top_rate=float(ys[top].mean()) if top.any() else np.nan,
                lift=float(ys[top].mean() - base) if top.any() else np.nan,
                top_lt_net=float(lt[top].mean()) if top.any() else np.nan,
                top_lt_gross=float(E.ltR[ok].to_numpy()[top].mean()) if top.any() else np.nan,
                top_cost=float(E.cost[ok].to_numpy()[top].mean()) if top.any() else np.nan,
                mono=float(mono) if mono == mono else None, months_right=float(np.mean(msign)) if msign else None,
                n_months=len(msign)), g


def main():
    I, D = load()
    fr = json.load(open(HERE / "fit_frozen.json"))
    out = {"events": {}, "indicators": [], "models": {}}
    L = ["TURNS_1130 stage 3: CHECK and T2 scored once (FIT shown for reference). Educational only - not financial advice.", ""]
    for clock, E0, feats in (("I", I, C.FEAT_I), ("D", D, C.FEAT_D)):
        for dirn in ("DOWN", "UP"):
            E = E0[E0.dirn == dirn]
            L.append(f"===== clock {clock} {dirn}")
            for s in SPL:
                e = E[E.per == s]
                st = C.rstats(e.lt_net, e.date)
                cst = e.cost.mean()
                out["events"][f"{clock}|{dirn}|{s}"] = dict(n=len(e), days=int(e.date.nunique()), turn=float(e.y.mean()),
                                                           against=float((e.y3 == 1).mean()), neither=float((e.y3 == 0).mean()),
                                                           lt_gross=float(e.ltR.mean()), cost=float(cst), lt=st,
                                                           breakeven_hit=float((1 + cst) / 2),
                                                           fw={h: float(e[h].mean()) for h in (("fw15", "fw30", "fw60", "fwbp15", "fwbp30", "fwbp60") if clock == "I" else ("fw1", "fw3", "fw5"))})
                L.append(f"{s:6s} events {len(e):7d} days {e.date.nunique():4d} turn {e.y.mean():.3f} against {(e.y3 == 1).mean():.3f} "
                         f"neither {(e.y3 == 0).mean():.3f} | LT gross {e.ltR.mean():+.3f} cost {cst:.3f} net {st['mean']:+.3f} (t {st['t']:.2f}) "
                         f"break-even hit {(1 + cst) / 2:.3f}")
                for cl in ("stock", "ETF", "levETF"):
                    ec = e[e.cls == cl]
                    if len(ec) >= 30:
                        L.append(f"         {cl:6s} n {len(ec):6d} turn {ec.y.mean():.3f} LT net {ec.lt_net.mean():+.3f}")
            L.append(f"{'feature':13s} {'or':>3s} | {'FIT AUC':>7s} | {'CHK AUC':>7s} {'t':>6s} {'top':>5s} {'lift':>6s} {'LTnet':>6s} | "
                     f"{'T2 AUC':>7s} {'t':>6s} {'top':>5s} {'lift':>6s} {'LTnet':>6s} | {'OOS t':>6s} {'mono C/T':>9s} {'mo%':>4s} | stk/ETF/lev AUC (OOS)")
            for f in feats:
                key = f"{clock}|{dirn}|{f}"; sg = fr["orient"][key]; cuts = fr["cuts"][key]
                row = dict(clock=clock, dirn=dirn, feature=f, orient=sg)
                gs = []
                for s in SPL:
                    st, g = ind_stats(E[E.per == s], f, sg, cuts)
                    row[s] = st
                    if s != "FIT" and g is not None:
                        gs.append(g)
                gg = np.concatenate(gs)
                row["oos_t"] = float(gg.sum() / math.sqrt((gg ** 2).sum()))
                row["p"] = float(2 * norm.sf(abs(row["oos_t"])))
                eo = E[E.per.isin(["CHECK", "T2"])]
                x = eo[f].astype(float).replace([np.inf, -np.inf], np.nan)
                row["cls_auc"] = {}
                for cl in ("stock", "ETF", "levETF"):
                    m = (eo.cls == cl) & x.notna()
                    row["cls_auc"][cl] = C.auc(eo.y[m], sg * x[m]) if m.sum() >= 100 else None
                out["indicators"].append(row)
                c, t2 = row["CHECK"], row["T2"]
                ca = row["cls_auc"]
                fa = row["FIT"]["auc"] if row["FIT"] else np.nan
                mo = np.nanmean([v for v in (c.get("months_right"), t2.get("months_right")) if v is not None])
                L.append(f"{f:13s} {int(sg):+3d} | {fa:7.3f} | {c['auc']:7.3f} {c['t']:6.2f} {c['top_rate']:5.3f} {c['lift']:+6.3f} {c['top_lt_net']:+6.3f} | "
                         f"{t2['auc']:7.3f} {t2['t']:6.2f} {t2['top_rate']:5.3f} {t2['lift']:+6.3f} {t2['top_lt_net']:+6.3f} | "
                         f"{row['oos_t']:6.2f} {str(round(c['mono'], 2) if c['mono'] is not None else '-'):>4s}/{str(round(t2['mono'], 2) if t2['mono'] is not None else '-'):>4s} {mo * 100:4.0f} | "
                         + "/".join(f"{ca[k]:.3f}" if ca[k] else "-" for k in ("stock", "ETF", "levETF")))
            # models
            key = f"{clock}_{dirn}"; mf = fr["models"][key]; M = pickle.load(open(HERE / f"model_{key}.pkl", "rb"))
            L.append(f"\nMODEL {key} features {mf['features']}")
            for kind in ("lr", "tree"):
                thr = mf["thr_lr" if kind == "lr" else "thr_tr"]
                for s in SPL:
                    e = E[E.per == s]
                    X = e[mf["features"]].astype(float).replace([np.inf, -np.inf], np.nan)
                    p = M[kind].predict_proba(X)[:, 1]
                    y = e.y.to_numpy()
                    brier = float(np.mean((p - y) ** 2)); brier0 = float(np.mean((y.mean() - y) ** 2))
                    dec = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False)
                    cal = pd.DataFrame({"p": p, "y": y}).groupby(dec.to_numpy()).mean()
                    sel = p >= thr
                    st = C.rstats(e.lt_net[sel], e.date[sel])
                    mon = e[sel].groupby(e[sel].date.str[:7]).lt_net.mean()
                    res = dict(auc=C.auc(y, p), brier=brier, brier_base=brier0, top_n=int(sel.sum()),
                               top_turn=float(y[sel].mean()) if sel.any() else None, base=float(y.mean()),
                               top_lt_gross=float(e.ltR[sel].mean()) if sel.any() else None,
                               top_cost=float(e.cost[sel].mean()) if sel.any() else None,
                               top_lt=st, months_pos=float((mon > 0).mean()) if len(mon) else None,
                               calib=[[round(a, 3), round(b, 3)] for a, b in zip(cal.p, cal.y)])
                    out["models"][f"{key}|{kind}|{s}"] = res
                    L.append(f"  {kind:4s} {s:6s} AUC {res['auc']:.3f} Brier {brier:.4f} (base {brier0:.4f}) | top-20% n {sel.sum():6d} "
                             f"turn {res['top_turn'] or 0:.3f} vs base {y.mean():.3f} | LT gross {res['top_lt_gross'] or 0:+.3f} "
                             f"cost {res['top_cost'] or 0:.3f} net {st['mean']:+.3f} t {st['t']:.2f} best-day {st['best_share']} "
                             f"w/o best {st['wo_best']:+.3f} months+ {res['months_pos']}")
                    if s != "FIT":
                        L.append("        calib (pred, actual) by decile: " + " ".join(f"{a:.2f}/{b:.2f}" for a, b in res["calib"]))
            L.append("")
    # Holm over all single tests
    rows = out["indicators"]; ps = np.array([r["p"] for r in rows]); order = np.argsort(ps); m = len(ps)
    holm = np.zeros(m, bool)
    for i, j in enumerate(order):
        if ps[j] <= 0.05 / (m - i):
            holm[j] = True
        else:
            break
    for r, h in zip(rows, holm):
        r["holm"] = bool(h)
        r["pass_bar"] = bool(r["CHECK"]["auc"] > 0.5 and r["T2"]["auc"] > 0.5 and r["oos_t"] >= LBAR)
        r["clears_cost"] = bool(r["CHECK"]["top_lt_net"] > 0 and r["T2"]["top_lt_net"] > 0)
    L.append("\nSELF-CHECK (Addendum A): AUC among decided events only (turn vs against; 'neither' dropped) and AUC for 'any barrier hit'")
    for r in sorted(rows, key=lambda r: -r["oos_t"])[:30]:
        c, t2 = r["CHECK"], r["T2"]
        L.append(f"  {r['clock']} {r['dirn']:4s} {r['feature']:13s} AUC all C/T {c['auc']:.3f}/{t2['auc']:.3f} | decided-only C/T {c['auc_decided']:.3f}/{t2['auc_decided']:.3f} "
                 f"(top-q turn|decided {c['top_turn_given_decided']:.3f}/{t2['top_turn_given_decided']:.3f} vs base {c['turn_given_decided']:.3f}/{t2['turn_given_decided']:.3f}) | move AUC C/T {c['auc_move']:.3f}/{t2['auc_move']:.3f}")
    L.append(f"RANKING by pooled OOS t (bar {LBAR}; Holm over {m} tests). pass = AUC>0.5 on CHECK and T2 and OOS t>=bar")
    rk = sorted(rows, key=lambda r: -r["oos_t"])
    for r in rk:
        L.append(f"  {r['clock']} {r['dirn']:4s} {r['feature']:13s} OOS t {r['oos_t']:6.2f} AUC C/T {r['CHECK']['auc']:.3f}/{r['T2']['auc']:.3f} "
                 f"top-q turn C/T {r['CHECK']['top_rate']:.3f}/{r['T2']['top_rate']:.3f} (base {r['CHECK']['base']:.3f}/{r['T2']['base']:.3f}) "
                 f"top-q LT net C/T {r['CHECK']['top_lt_net']:+.3f}/{r['T2']['top_lt_net']:+.3f} holm {int(r['holm'])} pass {int(r['pass_bar'])} cost-clear {int(r['clears_cost'])}")
    json.dump(out, open(HERE / "results.json", "w"), indent=1, default=float)
    open(HERE / "oos_out.txt", "w").write("\n".join(L) + "\n\nEducational only - not financial advice.\n")
    print("\n".join(L[-60:]))


if __name__ == "__main__":
    main()
