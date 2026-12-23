"""LP1: live-path replay output + C1 fill model / C2 dated shortability / C3 latch re-application. See PREREG.md."""
import sys, os, json, itertools
import pandas as pd, numpy as np
B = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fastval/baseline"
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B); import score_method as SM
MARGIN = 0.005
RAW = pd.read_parquet(D + "/replay_all_lots.parquet")
RAW["entry_utc"] = SM._utc(RAW.entry_time); RAW["exit_utc"] = SM._utc(RAW.exit_time)
RAW["rc"] = RAW.exit_reason.str.replace("scaled+", "", regex=False)
RAW["rc"] = np.where(RAW.rc.isin(["target", "stop", "flatten"]), RAW.rc, "other")
CV = pd.read_csv(B + "/tools/replay_aslive_cover.csv")
ETB = pd.read_csv(D + "/etb_dated.csv"); ETBK = set(zip(ETB.day, ETB.symbol))

def fit_c1(kind):
    """mean live - replay R on CALIBRATION matched pairs (scope all)."""
    names = SM.setups_for("calibration")
    L = SM.load_live(); L = L[L.setup.isin(names)]
    P = RAW[RAW.setup.isin(names)].copy(); P["date"] = P.entry_utc.dt.tz_convert(SM.NY).dt.strftime("%Y-%m-%d")
    L = L[SM._cover_mask(L, CV)].reset_index(drop=True); P = P[SM._cover_mask(P, CV)].reset_index(drop=True)
    pr = SM._match(L, P); a = [x for x, _ in pr]; b = [y for _, y in pr]
    lv = L.loc[a].reset_index(drop=True); pv = P.loc[b].reset_index(drop=True)
    d = pd.DataFrame({"side": pv.side.values, "rc": pv.rc.values, "g": (lv.r - pv.r).values})
    if kind == "global":
        return {"_": float(d.g.mean()) - MARGIN}, len(d)
    side_m = d.groupby("side").g.mean().to_dict()
    cells = {}
    for (s, rc), g in d.groupby(["side", "rc"]):
        cells[(s, rc)] = float(g.g.mean()) if len(g) >= 30 else float(side_m[s])
    cells = {k: v - MARGIN for k, v in cells.items()}
    cells["side"] = {s: v - MARGIN for s, v in side_m.items()}
    return cells, len(d)

def apply(c1, c2, c3, fits):
    P = RAW.copy()
    if c1 == "global":
        P["r"] = P.r + fits["global"][0]["_"]
    elif c1 == "cell":
        cm = fits["cell"][0]
        P["r"] = P.r + [cm.get((s, rc), cm["side"].get(s, 0.0)) for s, rc in zip(P.side, P.rc)]
    if c2:
        P = P[~((P.side == -1) & [(d, s) in ETBK for d, s in zip(P.date, P.symbol)])]
    if c3:
        keep = []
        for (acc, day), g in P.sort_values("entry_utc").groupby(["account", "date"]):
            latch_all = (day >= "2026-12-02") or acc == "primary"
            taken = []
            for i, row in g.iterrows():
                t = row.entry_utc
                closed = [(s, r) for (s, r, x) in taken if x < t]
                acct = sum(r for _, r in closed)
                if acct <= -20: continue
                if latch_all and sum(r for s, r in closed if s == row.setup) <= -2: continue
                taken.append((row.setup, row.r, row.exit_utc)); keep.append(i)
        P = P.loc[keep]
    return P

fits = {"global": fit_c1("global"), "cell": fit_c1("cell")}
print("C1 fits", {k: (v[1], {str(a): round(b, 4) if isinstance(b, float) else b for a, b in v[0].items()}) for k, v in fits.items()})
SEC = pd.read_csv(B + "/tools/replay_aslive_seconds.csv"); SPS = float((SEC.seconds / SEC.n_setups.clip(lower=1)).median())
def summ(m):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items() if k not in ("per_setup",)}
if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "calibration"
    grid = [(a, b, c) for a in ["none", "global", "cell"] for b in [False, True] for c in [False, True]]
    if which == "holdout":
        grid = [tuple(json.load(open(D + "/chosen.json"))["config"])]
    res = {}
    for cfg in grid:
        P = apply(*cfg, fits)
        P24 = P[P.setup.isin(SM.setups_for("all"))]
        for scope in ["all", "clean"]:
            m = SM.score(P24, cover=CV, which=which, scope=scope, seconds_per_setup_session=SPS)
            res[f"{cfg}|{scope}"] = m
            s = summ(m); print(which, cfg, scope, {k: s.get(k) for k in ["match", "extra", "r_bias", "r_bias_ci", "setup_pearson", "setup_sign_agree", "bars"]}, flush=True)
        if which == "holdout":
            P24.to_parquet(D + "/lp1_holdout_pred.parquet")
    json.dump({"configs_tried": len(grid), "results": res, "c1": {k: {str(a): b for a, b in v[0].items()} for k, v in fits.items()}},
              open(D + f"/lp1_{which}_scores.json", "w"), indent=1, default=str)
