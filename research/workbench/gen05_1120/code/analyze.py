"""Tables for results.json from diag.py output (E1) + live_decomp.json (Live) + the E3 session-replay runs.
Usage: python analyze.py DIAGDIR LIVE.json E3DIR OUT.json. Educational only - not financial advice."""
import json, sys, gzip
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from robust_stats import rstats

LIVE_FIRST, CHECK_LO, CHECK_HI = "2026-10-09", "2026-11-18", "2026-12-07"
COMP = {"LOO_c1": ("C1 breadth_open < 0.35", lambda x: x.breadth_open < 0.35),
        "LOO_c2": ("C2 macd_hist >= 0.079", lambda x: x.macd_hist >= np.float32(0.079)),
        "LOO_c3": ("C3 or_high_dist_atr <= -0.38", lambda x: x.or_high_dist_atr <= np.float32(-0.38)),
        "LOO_c4": ("C4 upper_wick >= 0.71", lambda x: x.upper_wick >= np.float32(0.71)),
        "LOO_win": ("window 13:00-15:00 (vs 09:50-12:55)", lambda x: x.tod >= 1300)}


def legs(t):
    return {"2Y": t[t.date < LIVE_FIRST], "LIVE_ERA": t[t.date >= LIVE_FIRST]}


def three(t, dt, col="r"):
    d = t.date.map(dt).fillna("NA")
    return {"all": rstats(t, col), "nonDA": rstats(t[d != "DA"], col), "DA": rstats(t[d == "DA"], col)}


def verdict(p, c, min_n=10):
    if not c["n"]:
        return "FAIL (no trades)"
    if c["n"] < min_n:
        return f"FAIL (only {c['n']} trades: no evidence)"
    a, b = p["avg"], c["avg"]
    meets = b >= a - 0.01 or (a > 0 and b >= 0.95 * a)
    wo_ok = p["wo_best"] is None or c["wo_best"] is None or c["wo_best"] >= p["wo_best"] - max(0.02, 0.10 * abs(p["wo_best"]))
    w_ok = c["worst_day"] >= p["worst_day"] - max(0.02, 0.10 * abs(p["worst_day"]))
    return "PASS" if (meets and wo_ok and w_ok) else "FAIL" + ("" if meets else " avgR") + ("" if wo_ok else " w/o-best") + ("" if w_ok else " worst-day")


def paired(a, b):
    da, db = a.groupby("date").r.sum(), b.groupby("date").r.sum()
    i = da.index.union(db.index)
    d = db.reindex(i, fill_value=0) - da.reindex(i, fill_value=0)
    t = float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))) if len(d) > 2 and d.std() > 0 else None
    return {"days": int(len(d)), "mean_R_per_day": round(float(d.mean()), 3), "t": None if t is None else round(t, 2)}


def e3_trades(d):
    fs = sorted(Path(d).glob("explore1/*/trades.csv.gz"))
    if not fs:
        return None
    parts = [pd.read_csv(f) for f in fs]
    parts = [p for p in parts if len(p)]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["date", "r_multiple"])


def main(ddir, live, e3dir, out):
    D = Path(ddir)
    W = pd.read_parquet(D / "trade.parquet"); Bk = pd.read_parquet(D / "booked.parquet")
    dj = json.load(open(D / "daytype.json")); dt = dj["daytype"]
    res = {"engines": {"Live": "journals, LR8 r", "E1": "2-year backtest = WB-TOP30-1204 lab-frame engine (walk_ext walk, "
                       "bench10 LR8 costs + borrow); LIVE_ERA = the same engine on 2026-10-09..2026-12-03 bars",
                       "E3": "Session replay (python -m mcf.replay run --alone, explore1 rules, lab symbols x live universe)"},
           "note": "Educational only - not financial advice.", "live": json.load(open(live))}
    days = pd.Series(dt)
    res["daytypes"] = {k: days[(days.index < LIVE_FIRST)].value_counts().to_dict() for k in ["2Y"]}
    res["daytypes"]["LIVE_ERA"] = days[days.index >= LIVE_FIRST].value_counts().to_dict()
    res["spy_pm_1120"] = dj["spy_pm"].get("2026-11-20")
    # parent, booked + trade level
    res["parent"] = {}
    for lg, x in legs(Bk[Bk["var"] == "PARENT"]).items():
        res["parent"][lg + "_booked"] = three(x, dt)
    for lg, x in legs(W[W["var"] == "PARENT"]).items():
        res["parent"][lg + "_trade"] = three(x, dt)
    # decomposition vs matched controls (trade level)
    par = W[W["var"] == "PARENT"][["mid", "date", "tod", "symbol", "r"]]
    dec = {}
    for c in ("C_MIN", "C_NAME"):
        cm = W[W["var"] == c].groupby("mid").r.mean().rename("ctrl")
        m = par.merge(cm, left_on="mid", right_index=True)
        m["excess"] = m.r - m.ctrl
        dec[c] = {}
        for lg, x in legs(m).items():
            dec[c][lg] = {"n_matched": int(len(x)), "parent_R": round(float(x.r.sum()), 2), "control_implied_R": round(float(x.ctrl.sum()), 2),
                          "share_explained": round(float(x.ctrl.sum() / x.r.sum()), 3) if x.r.sum() else None,
                          "control": three(x, dt, "ctrl"), "excess": three(x, dt, "excess")}
        x = m[m.date == "2026-11-20"]
        dec[c]["2026-11-20"] = {"n": int(len(x)), "parent_avg": round(float(x.r.mean()), 3) if len(x) else None,
                                "control_avg": round(float(x.ctrl.mean()), 3) if len(x) else None}
    res["decomposition"] = dec
    # components: leave-one-out split true / false
    comp = {}
    for v, (nm, f) in COMP.items():
        x = W[W["var"] == v]
        comp[v] = {"component": nm}
        for lg, y in legs(x).items():
            tr = f(y).to_numpy()
            comp[v][lg] = {"true": three(y[tr], dt), "false": three(y[~tr], dt)}
            # same-session difference (mean R true - mean R false on days with both), t over days
            dd = y.assign(tr=tr, dtp=y.date.map(dt).fillna("NA"))
            for k, z in (("nonDA", dd[dd.dtp != "DA"]), ("DA", dd[dd.dtp == "DA"])):
                g = z.groupby(["date", "tr"]).r.mean().unstack()
                if True in g and False in g:
                    d = (g[True] - g[False]).dropna()
                    tt = float(d.mean() / (d.std(ddof=1) / np.sqrt(len(d)))) if len(d) > 2 and d.std() > 0 else None
                    comp[v][lg]["same_day_diff_" + k] = {"days": int(len(d)), "diff": round(float(d.mean()), 3) if len(d) else None,
                                                         "t": None if tt is None else round(tt, 2)}
    res["components"] = comp
    ex = {}
    for v in ("PARENT", "EXIT_hold", "EXIT_t1s1"):
        ex[v] = {lg: three(y, dt) for lg, y in legs(W[W["var"] == v]).items()}
    res["exit_component"] = ex
    # copies: CHECK (E1 lab replay 11-18..12-03) and 2Y, booked
    cp = {}
    for leg, sel in (("CHECK_E1", lambda t: t[(t.date >= CHECK_LO)]), ("2Y_E1", lambda t: t[t.date < LIVE_FIRST])):
        P = sel(Bk[Bk["var"] == "PARENT"]); ps = rstats(P)
        cp[leg] = {"PARENT": ps}
        for c in ("WB1", "WB2"):
            C = sel(Bk[Bk["var"] == c]); cs = rstats(C); cs["verdict"] = verdict(ps, cs); cs["paired_vs_parent"] = paired(P, C)
            cp[leg][c] = cs
    # E3 session replay
    e3 = {}
    for k in ("parent", "wb1", "wb2"):
        x = e3_trades(Path(e3dir) / k)
        if x is None:
            e3[k] = None; continue
        from mcf.costs import with_cost_r  # LR8 basis, as every report (rule 32)
        x = with_cost_r(x)
        x["r"] = x["r_multiple"]; x["date"] = x["date"].astype(str)
        e3[k] = x
    if e3.get("parent") is not None:
        ps = rstats(e3["parent"]); cp["CHECK_E3"] = {"PARENT": ps}
        for k, c in (("wb1", "WB1"), ("wb2", "WB2")):
            if e3.get(k) is not None:
                cs = rstats(e3[k]); cs["verdict"] = verdict(ps, cs); cs["paired_vs_parent"] = paired(e3["parent"], e3[k])
                cp["CHECK_E3"][c] = cs
    res["copies"] = cp
    if e3.get("parent") is not None:  # E3 vs live parity on the CHECK sessions
        lv = pd.DataFrame(res["live"]["per_day"])
        lt = pd.read_pickle(Path(live).with_name("gen05_lots.pkl")) if Path(live).with_name("gen05_lots.pkl").exists() else None
        par3 = e3["parent"][["date", "symbol", "r"]].rename(columns={"r": "r3"})
        par_e = {"e3_trades": int(len(par3))}
        if lt is not None:
            lt = lt[lt.date.astype(str) >= CHECK_LO].assign(date=lambda z: z.date.astype(str))
            m = lt.merge(par3, on=["date", "symbol"], how="left")
            mm = m.dropna(subset=["r3"])
            par_e.update(live_lots=int(len(lt)), found_in_e3=int(len(mm)), live_avg_matched=round(float(mm.r.mean()), 3),
                         e3_avg_matched=round(float(mm.r3.mean()), 3))
        sk = Path(e3dir) / "parent/explore1/2026-11-20/signals.csv.gz"
        if sk.exists():
            s = pd.read_csv(sk)
            par_e["e3_1120_signals"] = s.reason.value_counts().head(5).to_dict()
        res["e3_parity"] = par_e
    ck = "CHECK_E3" if "CHECK_E3" in cp else "CHECK_E1"
    res["copy_verdicts"] = {c: ("PASS" if cp[ck].get(c, {}).get("verdict") == "PASS" and cp["2Y_E1"][c]["verdict"] == "PASS"
                                else f"FAIL (check {ck}: {cp[ck].get(c, {}).get('verdict')}; 2y: {cp['2Y_E1'][c]['verdict']})")
                            for c in ("WB1", "WB2")}
    res["configurations_tried"] = 37
    json.dump(res, open(out, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(*sys.argv[1:5])
