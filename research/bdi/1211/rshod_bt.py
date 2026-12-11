"""RSHOD-WEAKTAPE-LONG 2-year screen (Setup Generator panel), rules frozen in RSHOD_PREREG.md (sha256 checked; pushed in
ca6dfcfdb8 before scoring). Configs 1. Run with PYTHONPATH=/home/user/MCF (panel data lives there, read-only).
Usage: python rshod_bt.py. Educational only - not financial advice."""
import hashlib, json, sys
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
assert hashlib.sha256((HERE / "RSHOD_PREREG.md").read_bytes()).hexdigest() == (HERE / "RSHOD_PREREG.sha256").read_text().split()[0]
from mcf.research.generator import data as GD
from mcf.research.generator.spec import Spec
from mcf.research.generator.screen import evaluate, first_rows, spec_mask_idx
BAR = 1.35
def main():
    P = GD.load(workers=2)
    assert not any(str(d)[:7] in ("2024-11", "2024-12", "2025-01", "2025-02") for d in P.days)
    MIR = Spec("long", "LUNCH", "holdtr", 150e6, [("breadth_open", "<", 0.5), ("flow3", ">=", 0.37), ("fromOpen_atr", ">=", 0.78), ("new_hod", "==", 1.0)])
    PAR = Spec("short", "LUNCH", "holdtr", 150e6, [("breadth_open", ">", 0.5), ("flow3", "<=", -0.37), ("fromOpen_atr", "<=", -0.78), ("new_lod", "==", 1.0)])
    assert MIR.key() == "e608e6266c84ebf5"
    out = []
    def p(*a): out.append(" ".join(str(x) for x in a)); print(*a, flush=True)
    def trades(sp):
        o = f"{sp.side}_{sp.geom}"; idx = first_rows(P.sd, spec_mask_idx(P, sp)); r = P.a["r_" + o][idx].astype(float); ok = np.isfinite(r)
        idx = idx[ok]; X = pd.DataFrame({"r": r[ok], "date": [str(P.days[d]) for d in P.day[idx]], "reg": P.day_regime[P.day[idx]], "split": P.split[P.day[idx]]})
        X["ctl"] = P.control(o, idx); return X
    def dayt(g): return float(g.mean() / (g.std(ddof=1) / np.sqrt(len(g)))) if len(g) > 2 and g.std() > 0 else np.nan
    res = {}
    for nm, sp in (("RSHOD mirror long", MIR), ("parent GEN-261026-03 short (comparison)", PAR)):
        ev = evaluate(P, sp); X = trades(sp); res[nm] = X
        g = X.groupby("date").r.sum(); gm = X.groupby("date").r.mean(); top = g.sort_values(ascending=False)
        bshare = top.iloc[0] / g[g > 0].sum() if (g > 0).any() else np.nan
        mo = X.groupby(X.date.str[:7]).r.mean(); posm = float((mo > 0).mean())
        wob = X[X.date != top.index[0]].r.mean(); wot2 = X[~X.date.isin(top.index[:2])].r.mean()
        up, dn, fl = (X[X.reg == k].r.mean() for k in (2, 0, 1))
        ex = {s: float((X.r - X.ctl)[(X.split == k) & np.isfinite(X.ctl)].mean()) for k, s in ((0, "TRAIN"), (1, "VALID"))}
        p(f"== {nm}: key {sp.key()}")
        p(f"  all {ev['all']} | TRAIN {ev['train']} | VALID {ev['valid']} | per day {ev['per_day']}")
        p(f"  day t {dayt(gm):+.2f}; w/o best day {wob:+.4f} (best {top.index[0]} {top.iloc[0]:+.2f}R, share {bshare:.0%}); w/o top-2 {wot2:+.4f}")
        p(f"  sessions up {up:+.4f} (n {(X.reg == 2).sum()}) / flat {fl:+.4f} (n {(X.reg == 1).sum()}) / down {dn:+.4f} (n {(X.reg == 0).sum()}); excess vs random TRAIN {ex['TRAIN']:+.4f} VALID {ex['VALID']:+.4f}")
        p(f"  positive months {posm:.0%} ({int((mo > 0).sum())}/{len(mo)}); late 2026-10.. avg {X[X.date >= '2026-10-01'].r.mean():+.4f} (n {(X.date >= '2026-10-01').sum()})")
        res[nm + "_stats"] = dict(ev=ev, dayt=dayt(gm), wob=wob, bshare=bshare, up=up, dn=dn, ex=ex, posm=posm)
    M, Pa = res["RSHOD mirror long"], res["parent GEN-261026-03 short (comparison)"]
    gm, gp = M.groupby("date").r.sum(), Pa.groupby("date").r.sum(); j = pd.concat([gm, gp], axis=1, keys=["m", "p"]).fillna(0)
    both = j[(j.m != 0) & (j.p != 0)]
    p(f"coverage: daily R corr (union days) {j.m.corr(j.p):+.2f}; common days {len(both)}; mirror R on parent's losing days {j.m[j.p < 0].sum():+.2f} over {int((j.p < 0).sum())} days (parent {j.p[j.p < 0].sum():+.2f})")
    s = res["RSHOD mirror long_stats"]; ev = s["ev"]
    ok = (ev["all"]["n"] >= 100 and ev["all"]["days"] >= 30 and ev["all"]["exp_r"] > 0 and s["dayt"] >= BAR and (ev["train"]["exp_r"] or -1) > 0
          and (ev["valid"]["exp_r"] or -1) > 0 and s["up"] > 0 and s["dn"] > 0 and s["ex"]["TRAIN"] > 0 and s["ex"]["VALID"] > 0 and s["posm"] >= 0.54
          and s["wob"] > 0 and s["bshare"] < 0.5)
    near = (not ok) and ev["all"]["exp_r"] > 0 and (ev["valid"]["exp_r"] or -1) > 0 and s["up"] > 0
    p(f"RSHOD-WEAKTAPE-LONG PASS {ok}; near-miss {near} (configs 1, lineage N 1, BAR90 day t >= {BAR})")
    p("Educational only - not financial advice.")
    (HERE / "rshod_bt_out.txt").write_text("\n".join(out) + "\n")

if __name__ == "__main__":
    main()
