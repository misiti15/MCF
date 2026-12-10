"""P2-A2 exit rules X1-X3. 'fit' scores FIT sims (work/fit); 'verdict' scores frozen configs on VALIDATE sims (work/val)
and on Live (Live + 5-min counterfactual exit on Alpaca SIP bars). Educational only - not financial advice."""
import sys, json, glob, numpy as np, pandas as pd
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/A2")
from a2_score import evaluate, fit_eligible, passes
A = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2"
W = A + "/A2/work"
K = ["setup", "symbol", "date", "tod", "side"]
bt = pd.read_parquet(W + "/bt_aug.parquet")
THR = {s: bt[(bt.sim_split == "FIT") & (bt.side == s)].crowd.quantile(.8) for s in (1, -1)}


def load_sims(d):
    S = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(d + "/a2_*.parquet"))])
    M = bt.merge(S, on=K, how="inner")
    assert (M.r_base - M.r_lr8).abs().max() < 1e-6
    return M


def rule_rows(M, cid):
    X = M[["setup", "date", "side", "crowd"]].copy(); X["r_base"] = M.r_base
    r = M["r_" + cid]
    if cid.startswith("X3"):
        r = np.where(M.crowd >= M.side.map(THR), r, M.r_base)
    X["r_rule"] = r
    return X


def live_cf(c):
    lv = pd.read_parquet(W + "/live_aug.parquet"); lv = lv[lv.window == "LIVE_OOS_1102_1208"].copy()
    sl = pd.read_parquet(W + "/spy_live.parquet")
    b = pd.read_parquet(A + "/live_work/bars5.parquet")
    ts = pd.to_datetime(b.timestamp).dt.tz_convert("America/New_York")
    b["start"] = ts; b["date"] = ts.dt.date.astype(str)
    b = b.set_index(["symbol", "date"]).sort_index()
    et = pd.to_datetime(lv.entry_time, utc=True).dt.tz_convert("America/New_York")
    xt = pd.to_datetime(lv.exit_time, utc=True).dt.tz_convert("America/New_York")
    rps = (lv.entry - lv.stop).abs()
    alt = lv.r_lr8.to_numpy(float).copy()
    if c["kind"] in ("X1", "X2"):
        f = "bounce" if c["kind"] == "X1" else "drop"
        hit = sl[(sl.tod >= c["t0"]) & (sl[f] >= c["theta"])].groupby("date").tod.min()
        for j, (i, row) in enumerate(lv.iterrows()):
            if row.side != (-1 if c["kind"] == "X1" else 1) or row.date not in hit.index:
                continue
            tc = int(hit[row.date]); tce = pd.Timestamp(f"{row.date} {tc // 100:02d}:{tc % 100:02d}", tz="America/New_York")
            if not (row.tod < tc and et.iat[j] < tce and xt.iat[j] > tce):
                continue
            try:
                g = b.loc[(row.symbol, row.date)]
            except KeyError:
                continue
            k = g[g.start == tce - pd.Timedelta(minutes=5)]
            if not len(k) or not (rps.iat[j] > 0):
                continue
            px = float(k.close.iat[0])
            alt[j] = row.r_lr8 + row.side * (px - row.exit) / rps.iat[j] - (0.01 + px * 1e-4) / rps.iat[j]
    else:
        thr = {s: lv0.crowd.quantile(.8) for s, lv0 in pd.read_parquet(W + "/live_aug.parquet").query("window == 'pre_1102'").groupby("side")}
        for j, (i, row) in enumerate(lv.iterrows()):
            if row.crowd < thr[row.side] or not (rps.iat[j] > 0):
                continue
            try:
                g = b.loc[(row.symbol, row.date)]
            except KeyError:
                continue
            g = g[(g.start >= et.iat[j].floor("5min") + pd.Timedelta(minutes=5)) & (g.start + pd.Timedelta(minutes=5) <= xt.iat[j])]
            R = rps.iat[j]; e = row.entry; s = row.side; stop = None; mfe = 0.0
            for _, bar in g.iterrows():
                adv = bar.low if s == 1 else bar.high; fav = bar.high if s == 1 else bar.low
                if stop is not None and s * (adv - stop) <= 0:
                    alt[j] = row.r_lr8 + s * (stop - row.exit) / R - (0.03 + stop * 1e-4) / R
                    break
                mfe = max(mfe, s * (fav - e) / R)
                if mfe >= c["tra"]:
                    ts_ = e + s * (mfe - c["trr"]) * R
                    stop = ts_ if stop is None else (max(stop, ts_) if s == 1 else min(stop, ts_))
    X = lv[["setup", "date", "side"]].copy(); X["r_base"] = lv.r_lr8.to_numpy(float); X["r_rule"] = alt
    return X


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    if sys.argv[1] == "fit":
        M = load_sims(W + "/fit")
        cids = [c[2:] for c in M.columns if c.startswith("r_") and c not in ("r_base", "r_lr8")]
        res = []
        for cid in cids:
            P, p = evaluate(rule_rows(M, cid), 30, gate=False)
            res.append(dict(id=cid, eligible=fit_eligible(p, False), **p))
        R = pd.DataFrame(res); R.to_csv(A + "/A2/fit_exits.csv", index=False)
        print(R[["id", "eligible", "affected", "improved", "worse", "base_avg_r", "rule_avg_r", "base_wo_best", "rule_wo_best", "d_avg", "worst_d", "rule_day_t", "base_day_t"]].to_string(index=False))
    else:
        FZ = json.load(open(A + "/A2/FROZEN.json"))
        M = load_sims(W + "/val"); MF = load_sims(W + "/fit")
        out, per = [], []
        for c in [x for x in FZ["configs"] if x["rule"].startswith("X")]:
            for nm, X, mr in (("FIT", rule_rows(MF, c["id"]), 30), ("VALIDATE", rule_rows(M, c["id"]), 30), ("LIVE", live_cf(c), 10)):
                P, p = evaluate(X, mr, gate=False, boot=(nm == "LIVE"))
                out.append(dict(id=c["id"], split=nm, source="Live + 5-min counterfactual exit" if nm == "LIVE" else "2-year backtest (5-min lab engine)", **p))
                if len(P):
                    per.append(P.assign(id=c["id"], split=nm))
                if nm == "VALIDATE":
                    PV = p
                    _, pn = evaluate(X[~X.setup.str.startswith("GEN")], mr, gate=False)
                    out.append(dict(id=c["id"], split="VALIDATE_nonGEN", source="2-year backtest (5-min lab engine)", **pn))
            out[-1]["verdict"] = json.dumps(passes(PV, p))
        pd.DataFrame(out).to_csv(A + "/A2/verdict_exits.csv", index=False)
        pd.concat(per).to_csv(A + "/A2/verdict_exits_persetup.csv", index=False)
        print(pd.DataFrame(out).to_string())
