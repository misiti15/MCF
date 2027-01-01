"""KH-16 skeptic (statistics) 02 - lane B (stall or continue): are the matched controls comparable?
Educational only - not financial advice.  Bar study; HOLDOUT (141 sessions: 2-year history bars + Live session bars)
and DEV (2-year history bars) shown apart.  Post hoc, descriptive, every row counted; pairs are the builder's
(not re-matched) except where a row says "re-weighted" or "subset"."""
import os, math, sys
import numpy as np, pandas as pd
P = "/home/user/kh16-scratch/panel/"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skeptic_stats")
rng = np.random.default_rng(162)
def nw(x, lags=5):
    x = np.asarray(x, float); n = len(x); d = x-x.mean(); v = (d*d).sum()/n
    for j in range(1, lags+1): v += 2*(1-j/(lags+1))*(d[j:]*d[:-j]).sum()/n
    return math.sqrt(v/n)
def st(name, block, s, n_ev=None, note=""):
    s = s.dropna().sort_index(); x = s.to_numpy(float); n = len(x)
    if n < 3: return {"row": name, "block": block, "sessions": n}
    m = x.mean(); se = x.std(ddof=1)/math.sqrt(n); sg = 1 if m >= 0 else -1; o = np.argsort(-sg*x)
    return {"row": name, "block": block, "n": n_ev, "sessions": n, "mean": m, "day_t": m/se, "nw5_t": m/nw(x) if n > 8 else np.nan,
            "ci_lo": m-1.96*se, "ci_hi": m+1.96*se, "wo_best": np.delete(x, o[:1]).mean(), "wo_top2": np.delete(x, o[:2]).mean(),
            "median": np.median(x), "note": note}
rows, bal = [], []
def load(block):
    if block == "dev":
        ev = pd.read_parquet(P+"events_dev.parquet"); pr = pd.read_parquet(P+"pairs_dev.parquet"); pa = pd.read_parquet(P+"paths_dev.parquet", columns=["session","symbol","L","C","O"])
    else:
        ev = pd.read_parquet(P+"holdout_outcomes_events.parquet"); pr = pd.read_parquet(P+"holdout_outcomes_pairs.parquet"); pa = pd.read_parquet(P+"holdout_outcomes_paths.parquet", columns=["session","symbol","L","C","O"])
    return ev, pr, pa
for block in ("holdout", "dev"):
    ev, pr, pa = load(block)
    for side, kind in (("dn", "main"), ("dn", "placebo"), ("up", "mirror")):
        sg = 1.0 if side == "dn" else -1.0
        e = ev[ev.side == side].copy()
        for h in ("5", "15", "30", "60"):
            e["a"+h] = sg*(e.o_next-e["c"+h])/e.atr14
        e["atrp"] = e.atr14/e.pc
        e["over"] = sg*(e.line_px-e.x_bar)/e.pc*100           # overshoot of the crossing bar's extreme beyond the line, % of pc
        e["bar_rng"] = sg*(e.o_bar-e.x_bar)/e.atr14            # open of the crossing bar to its extreme, atr14
        e["slip"] = sg*(e.line_px-e.o_next)/e.atr14            # how far past the line the outcome starts, atr14
        if kind == "main":
            # pre-event speed from the minute paths: close 15 bars before the event bar minus the line, atr14 (needs a path)
            k = pa.set_index(["session", "symbol"])
            idx = pd.MultiIndex.from_frame(e[["session", "symbol"]]); has = idx.isin(k.index)
            pre = np.full(len(e), np.nan); m = e.m.to_numpy(); lp = e.line_px.to_numpy(); at = e.atr14.to_numpy()
            Cs = k.C.reindex(idx).to_numpy()
            for i in np.flatnonzero(has):
                c = np.asarray(Cs[i], float); j = m[i]-15
                if j >= 0:
                    seg = c[max(0, j-3):j+1]; seg = seg[np.isfinite(seg)]
                    if len(seg): pre[i] = (seg[-1]-lp[i])/at[i]
            e["pre15"] = pre
        else:
            e["pre15"] = np.nan
        keyc = ["a5", "a15", "a30", "a60", "atrp", "over", "bar_rng", "slip", "pre15", "adv20", "t10", "tu10", "tier", "pc"]
        k = e.set_index(["session", "symbol", "line"])[keyc]
        pm = pr[(pr.kind == kind) & (pr.ctl_rank > 0)].copy()
        X = k.reindex(pd.MultiIndex.from_frame(pm[["session", "x_symbol", "x_line"]])).add_prefix("x_").reset_index(drop=True)
        C = k.reindex(pd.MultiIndex.from_frame(pm[["session", "ctl_symbol", "ctl_line"]])).add_prefix("c_").reset_index(drop=True)
        pm = pd.concat([pm.reset_index(drop=True), X, C], axis=1)
        q = pm[pm.x_a30.notna() & pm.c_a30.notna()].copy()
        tcol = "c_t10" if side == "dn" else "c_tu10"
        q["c_fall_atr"] = q.ctl_fall_atr; q["x_mm"] = q.x_m; q["c_mm"] = q.ctl_m
        q["c_trips30"] = (q[tcol] > q.ctl_m) & (q[tcol] <= q.ctl_m+30)
        q["c_trips_ever"] = q[tcol] > q.ctl_m
        def pv(qq, h="30", w=None):
            g = qq.groupby(["session", "x_symbol"]).agg(xa=("x_a"+h, "first"), ca=("c_a"+h, "mean")).reset_index()
            g["d"] = g.xa-g.ca
            return g.groupby("session").d.mean(), len(g)
        tag = f"{kind}"
        s, n = pv(q); rows.append(st(f"{tag}: pair value as scored (B1/B24/B25)", block, s, n))
        # ---- balance of X against its controls (pair rows; session-mean of the difference) ----
        for c in ("atrp", "over", "bar_rng", "slip", "pre15", "mm", "adv20", "fall_atr"):
            g = q.groupby(["session", "x_symbol"]).agg(x=("x_"+c, "first"), cc=("c_"+c, "mean")).dropna()
            if not len(g): continue
            d = (g.x-g.cc).groupby(level=0).mean(); x = d.to_numpy()
            bal.append({"block": block, "kind": kind, "var": c, "x_mean": g.x.mean(), "ctl_mean": g.cc.mean(), "x_median": g.x.median(), "ctl_median": g.cc.median(),
                        "diff_session_mean": x.mean(), "day_t": x.mean()/(x.std(ddof=1)/math.sqrt(len(x))), "pooled_sd_x": g.x.std(),
                        "std_diff": (g.x.mean()-g.cc.mean())/g.x.std()})
        bal.append({"block": block, "kind": kind, "var": "ctl trips within 30 min (share of pair rows)", "x_mean": np.nan, "ctl_mean": q.c_trips30.mean()})
        bal.append({"block": block, "kind": kind, "var": "ctl trips later the same day (share of pair rows)", "x_mean": np.nan, "ctl_mean": q.c_trips_ever.mean()})
        bal.append({"block": block, "kind": kind, "var": "ctl event AFTER X minute (share)", "x_mean": np.nan, "ctl_mean": (q.ctl_m > q.x_m).mean()})
        # ---- subsets that attack the match ----
        s, n = pv(q[~q.c_trips30]); rows.append(st(f"{tag}: controls that do NOT trip within 30 min (selected on the future: biased to continuation)", block, s, n))
        s, n = pv(q[q.c_trips30]); rows.append(st(f"{tag}: controls that DO trip within 30 min (both sides restricted: biased to stall)", block, s, n))
        s, n = pv(q[q.ctl_line.isin(["0700", "0750", "0800"])]); rows.append(st(f"{tag}: far controls only (lines 7.0-8.0)", block, s, n))
        s, n = pv(q[q.ctl_line.isin(["0900", "0950"])]); rows.append(st(f"{tag}: near controls only (lines 9.0-9.5)", block, s, n))
        # symmetric crossing bar: the control's crossing bar may not reach its own 10% line; give X the same room (overshoot < 0.5% of pc)
        s, n = pv(q[q.x_over < 0.5]); rows.append(st(f"{tag}: X crossing bar overshoots the line by < 0.5% of pc (same room the control bar has)", block, s, n))
        s, n = pv(q[q.x_over >= 0.5]); rows.append(st(f"{tag}: X crossing bar overshoots by >= 0.5% of pc (plunge bars; no control can look like this)", block, s, n))
        # caliper on volatility: control's atr% within 20% of X's (equal-% falls in equal-vol names)
        s, n = pv(q[(q.c_atrp/q.x_atrp).between(0.8, 1.25)]); rows.append(st(f"{tag}: control atr% within 0.8-1.25x of X's", block, s, n))
        s, n = pv(q[(q.ctl_m <= q.x_m)]); rows.append(st(f"{tag}: control event at or before X's minute", block, s, n))
        if kind == "main":
            for h in ("5", "15", "60"):
                s, n = pv(q[q["x_a"+h].notna() & q["c_a"+h].notna()], h); rows.append(st(f"{tag}: h = {h} (B3-B5 re-derived)", block, s, n))
        # regression adjustment on pair rows (all three designs, so main can be set against its no-rule twins): d = x_a30 - c_a30 on covariate gaps, session-clustered
        r = q.dropna(subset=["x_atrp", "c_atrp", "x_over", "c_over", "x_slip", "c_slip"]).copy()
        r["d"] = r.x_a30-r.c_a30
        Z = np.column_stack([np.ones(len(r)), np.log(r.x_atrp/r.c_atrp), r.x_over-r.c_over, r.x_slip-r.c_slip, (r.x_m-r.ctl_m)/30.0])
        w = 1.0/r.groupby(["session", "x_symbol"]).d.transform("size").to_numpy()
        W = w[:, None]
        bta = np.linalg.solve(Z.T@(Z*W), Z.T@(r.d.to_numpy()*w))
        res = r.d.to_numpy()-Z@bta
        bread = np.linalg.inv(Z.T@(Z*W)); meat = np.zeros((Z.shape[1],)*2)
        for _, ii in r.groupby("session").indices.items():
            u = (Z[ii]*(w[ii]*res[ii])[:, None]).sum(0); meat += np.outer(u, u)
        G = r.session.nunique(); V = bread@meat@bread*G/(G-1)
        for nm_, b_, s_ in zip(["intercept = adjusted pair value at equal atr%, overshoot, start slip, minute", "log atr% ratio", "overshoot gap (% of pc)", "start-slip gap (atr14)", "minute gap / 30"], bta, np.sqrt(np.diag(V))):
            rows.append({"row": f"{tag}: regression-adjusted, {nm_}", "block": block, "n": len(r), "sessions": G, "mean": b_, "day_t": b_/s_, "ci_lo": b_-1.96*s_, "ci_hi": b_+1.96*s_})
    del ev, pr, pa
df = pd.DataFrame(rows); df.to_csv(os.path.join(OUT, "02_lane_b_rows.csv"), index=False, float_format="%.5f")
bl = pd.DataFrame(bal); bl.to_csv(os.path.join(OUT, "02_lane_b_balance.csv"), index=False, float_format="%.5f")
pd.set_option("display.width", 330, "display.max_columns", 40, "display.max_colwidth", 110, "display.max_rows", 300)
print(df.drop(columns=["note"]).round(4).to_string()); print(bl.round(4).to_string())
