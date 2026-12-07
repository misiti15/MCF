"""Lane D scoring: T3 for every pre-registered config, T2 + X (2024-26 minus locked block) for T3 passes.
Educational only - not financial advice. python run_d.py -> library.jsonl, results.json"""
import json, math, sys, time, gc
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "harness"))
import swarmlib as S  # noqa: E402
import families as F  # noqa: E402
from features import ETFS, IDX  # noqa: E402

D = S.SCR / "D_context"
LIB = HERE / "library.jsonl"
N, NT = F.n_configs()
BAR = S.deflated_bar(N)
FWD = [c for h in ("rod", "60", "d1", "d2", "d3") for c in (f"f_{h}_atr", f"f_{h}_pct", f"mfe_{h}_atr", f"mae_{h}_atr")]
BASE = ["symbol", "date", "tod", "px", "o", "pc", "atr", "adv20", "gap_pct", "r_open_atr", "rng_atr", "rvol_t", "beta60",
        "sector", "br_open", "br_vwap", "disp", "sec_r_open_atr", "dow", "tom_rank", "tom_rrank", "opex", "triple",
        "opex_week", "post_opex_mon", "pre_hol", "post_hol"]
_cache = {}


def panel(w, tod):
    k = (w, tod)
    if k not in _cache:
        if tod == 1600:
            P = pd.read_parquet(D / f"ddaily_{w}.parquet")
        else:
            import pyarrow.parquet as pq
            names = pq.read_schema(D / f"dsnap_{w}_{tod}.parquet").names
            cols = [c for c in names if c in BASE or c in FWD or c.startswith(("x_", "spyp_"))]
            P = pd.read_parquet(D / f"dsnap_{w}_{tod}.parquet", columns=cols)
        P["symbol"] = P.symbol.astype(str)
        S.no_locked(P.date)
        _cache[k] = P
    return _cache[k]


def drop_cache(w):
    for k in [k for k in _cache if k[0] == w]:
        del _cache[k]
    gc.collect()


def umask(mode):
    if mode == "idx":
        return lambda P: P.symbol.isin(IDX) & P["atr"].notna()
    return lambda P: S.default_universe(P) & ~P.symbol.isin(ETFS)


def eval_win(P, fn, side, h, outcome, mode, extra=None):
    m = fn(P).fillna(False).astype(bool).to_numpy()
    if extra is not None:
        m &= extra(P, side).fillna(False).astype(bool).to_numpy()
    um = umask(mode)
    res = S.evaluate(P[m], P, side, h, outcome, universe_mask=um, group="ETF" if mode == "idx" else "A")
    if mode in ("idx", "stk") and res.get("n", 0) >= 5:
        U = P[um(P)]
        f = S.outcome_fn(outcome, side, h)
        uh = f(U)
        base = pd.Series(uh).groupby(U.tod.to_numpy()).mean()
        ev = P[m]; ev = ev[um(ev)]
        eh = f(ev)
        ok = ~np.isnan(eh)
        z, nd = S.day_z(eh[ok] - base.reindex(ev.tod.to_numpy()[ok]).to_numpy(), ev.date.to_numpy()[ok])
        res["z_dm_daymatched"] = res.get("z_dm")
        res["z_dm"] = round(z, 2) if not math.isnan(z) else None
        res["z_mode"] = "day-clustered t of (hit - slot base); market-wide trigger"
    return res


def rec_of(t, side, h, wins, extra_desc="", fam=None, pid=None, layer=None):
    r = {"lane": "D_context", "pattern_id": pid or f"{t['pid']}_s{side:+d}_{h}", "family": fam or t["family"],
         "desc": t["desc"] + extra_desc, "side": int(side), "horizon": h, "outcome": t.get("outcome", "dir"),
         "tods": [int(t["tod"])], "n_tried_lane": N, "mechanism": F.FAM[fam or t["family"]], "mode": t["mode"],
         "windows": wins, "ts": pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%MZ"),
         "disclaimer": "Educational only - not financial advice."}
    if layer:
        r["layers"] = layer
    r.update(S.classify(wins, N))
    return r


def horizons(tod):
    return ["d1", "d2", "d3"] if tod == 1600 else ["rod", "60", "d1"]


def range_panel(P, med):
    Q = P.copy()
    rng = (Q.mfe_rod_atr - Q.mae_rod_atr).clip(lower=0)
    Q["f_rod_atr"] = rng - med
    Q["f_rod_pct"] = Q.f_rod_atr * Q.atr / Q.px
    return Q


def main():
    t0 = time.time()
    if LIB.exists():
        LIB.unlink()
    configs = []   # (trigger, side, h, extra, layer)
    for t in F.triggers():
        for h in horizons(t["tod"]):
            for s in (1, -1):
                configs.append((t, s, h))
    # ---- T3 pass over everything
    t3 = {}
    for i, (t, s, h) in enumerate(configs):
        t3[i] = eval_win(panel("T3", t["tod"]), t["fn"], s, h, "dir", t["mode"])
    print("T3 scored", len(configs), round(time.time() - t0), "s", flush=True)
    # controls (range)
    ctrl = []
    for c in F.controls():
        P = panel("T3", 1000)
        um = umask(c["mode"])(P)
        med = float(((P.mfe_rod_atr - P.mae_rod_atr).clip(lower=0))[um].median())
        c["med"] = med
        ctrl.append(c)
    # layers: top 10 by |z|
    cand = [(abs(r.get("z_dm") or 0), i) for i, r in t3.items() if r.get("n", 0) >= 100 and r.get("z_dm") is not None]
    cand.sort(reverse=True)
    top = []
    seen = set()
    for z, i in cand:
        t, s, h = configs[i]
        key = (t["pid"], h)          # the two sides of one trigger are mirror images; take the better one once
        if key in seen:
            continue
        seen.add(key)
        sd = s if (t3[i].get("lift") or 0) > 0 else -s
        top.append((t, sd, h))
        if len(top) == 10:
            break
    lay = []
    for t, s, h in top:
        for ln, ld, lf in F.layers(t["tod"]):
            lay.append((t, s, h, ln, ld, lf))
    assert len(lay) == F.N_LAYERS
    t3l = [eval_win(panel("T3", t["tod"]), t["fn"], s, h, "dir", t["mode"], extra=lf) for t, s, h, ln, ld, lf in lay]
    t3c = [eval_win(range_panel(panel("T3", 1000), c["med"]), c["fn"], c["side"], "rod", "dir", c["mode"]) for c in ctrl]
    # ---- which go forward
    def passes(r):
        return (r.get("z_dm") or 0) >= BAR and r.get("n", 0) >= 100
    fw = [i for i, r in t3.items() if passes(r)]
    fwl = [j for j, r in enumerate(t3l) if passes(r)]
    print("T3 passes:", len(fw), "layers:", len(fwl), "controls:", [passes(r) for r in t3c], "bar", round(BAR, 2), flush=True)
    out = {"T2": {}, "X": {}}
    outl = {"T2": {}, "X": {}}
    outc = {"T2": {}, "X": {}}
    drop_cache("T3")
    for w in ("T2", "X"):
        for i in fw:
            t, s, h = configs[i]
            out[w][i] = eval_win(panel(w, t["tod"]), t["fn"], s, h, "dir", t["mode"])
        for j in fwl:
            t, s, h, ln, ld, lf = lay[j]
            outl[w][j] = eval_win(panel(w, t["tod"]), t["fn"], s, h, "dir", t["mode"], extra=lf)
        for k, c in enumerate(ctrl):
            outc[w][k] = eval_win(range_panel(panel(w, 1000), c["med"]), c["fn"], c["side"], "rod", "dir", c["mode"])
        drop_cache(w)
        print(w, "done", round(time.time() - t0), "s", flush=True)
    recs = []
    for i, (t, s, h) in enumerate(configs):
        wins = {"T3": t3[i]}
        if i in fw:
            wins["T2"], wins["X"] = out["T2"][i], out["X"][i]
        recs.append(rec_of(t, s, h, wins))
    for j, (t, s, h, ln, ld, lf) in enumerate(lay):
        wins = {"T3": t3l[j]}
        if j in fwl:
            wins["T2"], wins["X"] = outl["T2"][j], outl["X"][j]
        recs.append(rec_of(t, s, h, wins, extra_desc=f" + layer: {ld}", fam="D22_layers",
                           pid=f"D22_{t['pid']}_s{s:+d}_{h}_{ln}", layer=[t["pid"], ln]))
    for k, c in enumerate(ctrl):
        wins = {"T3": t3c[k], "T2": outc["T2"][k], "X": outc["X"][k]}
        for w in wins.values():   # range outcome: direction payoffs are meaningless
            w.pop("stock_r", None); w.pop("options", None)
        r = rec_of(c, c["side"], "rod", wins, pid=c["pid"])
        r["outcome"] = f"range_rod_vs_T3_median:{c['med']:.3f}"
        r["note"] = "positive control: outcome = rest-of-day range (mfe - mae, ATR) above (side +1) / below (side -1) the T3 slot median; stock_r / options removed (not a direction trade)"
        recs.append(r)
    assert len(recs) == N, (len(recs), N)
    for r in recs:
        if r["windows"]["T3"].get("n", 0) < 30:   # summarise tiny rows
            for w in r["windows"].values():
                for k in ("stock_r", "options", "x_sub_hit"):
                    w.pop(k, None)
        S.write_result(r, LIB)
    json.dump({"n_configs": N, "bar": BAR, "t3_pass": len(fw) + len(fwl),
               "verdicts": pd.Series([r["verdict"] for r in recs]).value_counts().to_dict(),
               "top_layers_from": [f"{t['pid']}_s{s:+d}_{h}" for t, s, h in top]},
              open(HERE / "results.json", "w"), indent=1)
    print("done", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    main()
