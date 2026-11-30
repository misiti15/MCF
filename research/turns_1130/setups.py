"""TURNS_1130 setups (PREREG.md, geometry fixed there; triggers frozen in ADDENDUM_A.md).
Entry = first bar k in 0..12 after the stretch bar where the trigger fires, next 1-minute open; stop = swing extreme
beyond by 0.10 ATR (at least 0.25 ATR); target 2R; else 15:55. Control = random k on the same events (500 draws).
Usage (repo root): python research/turns_1130/setups.py BUILD_DIR fit|oos
  fit -> FIT only (exploration of trigger candidates, counted as configs)
  oos -> the frozen setups in FROZEN below on CHECK and T2, once.
Educational only - not financial advice."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, "research/turns_1130")
import common as C  # noqa: E402

W = Path(sys.argv[1]); MODE = sys.argv[2]; HERE = Path("research/turns_1130")
NDRAW = 500
FIT_CANDS = json.load(open(HERE / "setup_fit_candidates.json")) if (HERE / "setup_fit_candidates.json").exists() else {}
FROZEN = json.load(open(HERE / "setups_frozen.json")) if (HERE / "setups_frozen.json").exists() else {}


def load(splits):
    I = pd.read_parquet(W / "intraday.parquet")
    C.no_locked(I.date.unique())
    I["per"] = I.date.map(C.period)
    I = I[I.per.isin(splits)].copy()
    I["cls"] = I.symbol.map(C.classes()).fillna("stock")
    I["cost"] = C.livel(I.ent, I.risk, I.skind)
    I["net"] = I.sR - I.cost
    I["lr8"] = I.sR - C.lr8_cost(I.ent, I.risk, I.skind, I.smin, I.sx)
    I["ev"] = pd.factorize(I.symbol + "|" + I.date + "|" + I.dirn)[0]
    z = I[I.k == 0].set_index("ev")
    for c in ("speed", "stretch_atr", "tod", "vol3_tod", "rsi2"):
        I[c + "0"] = I.ev.map(z[c])
    return I.sort_values(["ev", "k"]).reset_index(drop=True)


def score(I, name, spec, rng):
    X = I[I.dirn == spec["dirn"]]
    m = X.eval(spec["trigger"]).fillna(False).to_numpy()
    first = X[m].groupby("ev").head(1)
    res = {}
    for s in sorted(X.per.unique()):
        f = first[first.per == s]
        if len(f) < 5:
            res[s] = dict(n=len(f)); continue
        st = C.rstats(f.net, f.date)
        # random-k control on the same events
        Xe = X[(X.per == s) & X.ev.isin(f.ev)]
        g = Xe.groupby("ev")
        start = g.cumcount().to_numpy() == 0
        starts = np.flatnonzero(start); counts = g.size().loc[Xe.ev.iloc[starts]].to_numpy()
        netv = Xe.net.to_numpy()
        draws = np.empty(NDRAW)
        for i in range(NDRAW):
            idx = starts + np.floor(rng.random(len(starts)) * counts).astype(int)
            draws[i] = netv[idx].mean()
        k0 = X[(X.per == s) & (X.k == 0)]
        ctrl_all = float(X[X.per == s].groupby("ev").net.mean().mean())
        mon = f.groupby(f.date.str[:7]).net.mean()
        res[s] = dict(st, gross=float(f.sR.mean()), cost=float(f.cost.mean()), lr8=float(f.lr8.mean()),
                      win=float((f.net > 0).mean()), target_rate=float((f.skind == 2).mean()),
                      ctrl_mean=float(draws.mean()), ctrl_pct=float((draws < st["mean"]).mean() * 100), ctrl_all=ctrl_all,
                      k0_all_mean=float(k0.net.mean()), k0_all_n=int(len(k0)), mean_k=float(f.k.mean()),
                      months_pos=float((mon > 0).mean()), n_months=int(len(mon)),
                      cls={c: (int((f.cls == c).sum()), float(f.net[f.cls == c].mean()) if (f.cls == c).any() else None)
                           for c in ("stock", "ETF", "levETF")})
    return res


def fmt(name, spec, res):
    L = [f"{name}: dirn {spec['dirn']} trigger [{spec['trigger']}]"]
    for s, r in res.items():
        if "mean" not in r:
            L.append(f"   {s:6s} n {r['n']}"); continue
        L.append(f"   {s:6s} n {r['n']:6d} days {r['days']:4d} net {r['mean']:+.3f} (gross {r['gross']:+.3f}, cost {r['cost']:.3f}, LR8 {r['lr8']:+.3f}) "
                 f"t {r['t']:.2f} win {r['win']:.2f} tgt {r['target_rate']:.2f} | best-day {r['best_share']} w/o best {r['wo_best']:+.3f} | "
                 f"random-k ctrl {r['ctrl_mean']:+.3f} pct {r['ctrl_pct']:.0f} | all-events random-k {r.get('ctrl_all', float('nan')):+.3f} | all-events k0 {r['k0_all_mean']:+.3f} | months+ {r['months_pos']:.2f} "
                 f"| cls {r['cls']}")
    return L


def main():
    rng = np.random.default_rng(1130)
    if MODE == "fit":
        I = load(["FIT"])
        L = ["TURNS_1130 setup exploration, FIT only. Educational only - not financial advice."]
        for name, spec in FIT_CANDS.items():
            L += fmt(name, spec, score(I, name, spec, rng))
        open(HERE / "setups_fit_out.txt", "w").write("\n".join(L) + "\n")
    else:
        I = load(["FIT", "CHECK", "T2"])
        L = ["TURNS_1130 frozen setups: CHECK and T2 scored once (FIT for reference). Educational only - not financial advice."]
        out = {}
        for name, spec in FROZEN.items():
            res = score(I, name, spec, rng); out[name] = res
            L += fmt(name, spec, res)
            c, t2 = res.get("CHECK", {}), res.get("T2", {})
            if "mean" in c and "mean" in t2:
                fc = I[(I.per.isin(["CHECK", "T2"])) & (I.dirn == spec["dirn"])]
                m = fc.eval(spec["trigger"]).fillna(False).to_numpy()
                fo = fc[m].groupby("ev").head(1)
                po = C.rstats(fo.net, fo.date)
                ok = (c["mean"] > 0 and t2["mean"] > 0 and c["n"] >= 100 and t2["n"] >= 100 and po["t"] >= 2.5
                      and c["ctrl_pct"] >= 95 and t2["ctrl_pct"] >= 95 and (c["best_share"] or 1) < 0.5
                      and (t2["best_share"] or 1) < 0.5 and c["wo_best"] > 0 and t2["wo_best"] > 0)
                out[name]["pooled_oos"] = po; out[name]["pass"] = bool(ok)
                L.append(f"   pooled OOS net {po['mean']:+.3f} t {po['t']:.2f} -> {'PASS' if ok else 'FAIL'}")
        json.dump(out, open(HERE / "setups_results.json", "w"), indent=1, default=float)
        open(HERE / "setups_oos_out.txt", "w").write("\n".join(L) + "\n\nEducational only - not financial advice.\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
