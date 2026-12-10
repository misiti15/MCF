"""P2-A2 entry gates G1-G4. Mode 'fit' reads FIT rows only; mode 'verdict' scores FROZEN configs on VALIDATE + Live.
Educational only - not financial advice."""
import sys, json, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A2")
from a2_score import evaluate, fit_eligible, passes
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A2/work"
mode = sys.argv[1]
bt = pd.read_parquet(W + "/bt_aug.parquet")
lv = pd.read_parquet(W + "/live_aug.parquet")
THR_BT = {(s, p): bt[(bt.sim_split == "FIT") & (bt.side == s)].crowd.quantile(p / 100) for s in (1, -1) for p in (80, 90, 95)}
THR_LV = {(s, p): lv[(lv.window == "pre_1102") & (lv.side == s)].crowd.quantile(p / 100) for s in (1, -1) for p in (80, 90, 95)}


def configs():
    c = []
    for p in (80, 90, 95):
        for sc in ("all", "long", "short"):
            c.append(dict(id=f"G1_p{p}_{sc}", rule="G1", p=p, scope=sc))
    for k in ("G2", "G3"):
        for th in (0.4, 0.6, 0.8, 1.0):
            for t0 in (1100, 1300):
                c.append(dict(id=f"{k}_{th}_{t0}", rule=k, theta=th, t0=t0))
    for p in (80, 90):
        c.append(dict(id=f"G4_p{p}", rule="G4", p=p))
    return c


def apply(D, c, thr):
    side = D.side.to_numpy()
    if c["rule"] == "G1":
        t = np.where(side > 0, thr[(1, c["p"])], thr[(-1, c["p"])])
        rem = D.crowd.to_numpy() >= t
        scope = np.ones(len(D), bool) if c["scope"] == "all" else (side > 0 if c["scope"] == "long" else side < 0)
    elif c["rule"] in ("G2", "G3"):
        f = D.bounce if c["rule"] == "G2" else D["drop"]
        scope = side < 0 if c["rule"] == "G2" else side > 0
        rem = ((D.tod >= c["t0"]) & (f >= c["theta"])).fillna(False).to_numpy()
    else:
        scope = side > 0
        rem = (D.tod.between(1100, 1229) & (D.crowd >= thr[(1, c["p"])])).to_numpy()
    X = D.loc[scope, ["setup", "date"]].copy()
    X["r_base"] = D.r_lr8.to_numpy()[scope]
    X["r_rule"] = np.where(rem[scope], np.nan, X.r_base)
    return X


if mode == "fit":
    F = bt[bt.sim_split == "FIT"]
    res = []
    for c in configs():
        P, p = evaluate(apply(F, c, THR_BT), 30, True)
        res.append(dict(**c, eligible=fit_eligible(p, True), **p))
    R = pd.DataFrame(res); R.to_csv(W + "/../fit_gates.csv", index=False)
    pd.set_option("display.width", 250)
    print(R[["id", "eligible", "affected", "improved", "worse", "kept_share", "base_avg_r", "rule_avg_r", "base_wo_best", "rule_wo_best", "d_avg", "worst_d"]].to_string(index=False))
    print({k: float(v) for k, v in THR_BT.items()}, {k: float(v) for k, v in THR_LV.items()})
else:
    FZ = json.load(open(W + "/../FROZEN.json"))
    V = bt[bt.sim_split == "VALIDATE"]; L = lv[lv.window == "LIVE_OOS_1102_1208"]
    out, per = [], []
    for c in [x for x in FZ["configs"] if x["rule"].startswith("G")]:
        for nm, D, thr, mr in (("FIT", bt[bt.sim_split == "FIT"], THR_BT, 30), ("VALIDATE", V, THR_BT, 30), ("LIVE", L, THR_LV, 10)):
            P, p = evaluate(apply(D, c, thr), mr, True, boot=(nm == "LIVE"))
            out.append(dict(id=c["id"], split=nm, source="Live" if nm == "LIVE" else "2-year backtest (5-min lab engine)", **p))
            if len(P):
                per.append(P.assign(id=c["id"], split=nm))
            if nm == "VALIDATE":
                PV = p
            if nm == "VALIDATE":   # non-GEN information view
                X = apply(D, c, thr); X = X[~X.setup.str.startswith("GEN")]
                _, pn = evaluate(X, mr, True)
                out.append(dict(id=c["id"], split="VALIDATE_nonGEN", source="2-year backtest (5-min lab engine)", **pn))
        out[-1]["verdict"] = json.dumps(passes(PV, p))
    pd.DataFrame(out).to_csv(W + "/../verdict_gates.csv", index=False)
    pd.concat(per).to_csv(W + "/../verdict_gates_persetup.csv", index=False)
    print(pd.DataFrame(out).to_string())
