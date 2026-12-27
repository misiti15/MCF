"""REPLAY-FILTER-1227 swarm A / tail: pre-registered bottom-tail tests (research/replay_filter_1227/PREREG.md).
Predictor = Session replay per-setup aggregates (earlier window); outcome = Live trades (later, disjoint sessions),
R after costs via mcf.costs.with_cost_r (LR8 basis). Journals read from origin/mcf-data* (run kind paper).
  python research/replay_filter_1227/A-tail/run.py   -> results.json, per_setup.csv, summary.txt here
Educational only - not financial advice."""
from __future__ import annotations
import json, sqlite3, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from mcf.costs import with_cost_r          # noqa: E402
from mcf.research.shadow_calib import BRANCHES  # noqa: E402
OUT = Path(__file__).parent

def live():
    out = []
    for acct, br in BRANCHES.items():
        try:
            raw = subprocess.run(["git", "-C", str(ROOT), "show", f"origin/{br}:journal.db"], capture_output=True, check=True).stdout
        except subprocess.CalledProcessError:
            continue
        with tempfile.NamedTemporaryFile(suffix=".db") as f:
            f.write(raw); f.flush()
            con = sqlite3.connect(f.name)
            runs = pd.read_sql("SELECT id, kind FROM runs", con)
            ids = runs.loc[runs.kind == "paper", "id"].tolist()
            if ids:
                t = pd.read_sql("SELECT * FROM trades WHERE run_id=? AND exit_time IS NOT NULL", con, params=[int(min(ids))])
                if len(t):
                    t = with_cost_r(t)
                    t["r"] = t["r_multiple"].astype(float)  # after costs (LR8 basis)
                    t["account"] = acct
                    out.append(t[["account", "strategy", "date", "side", "r"]])
            con.close()
    d = pd.concat(out, ignore_index=True)
    d["date"] = d.date.astype(str).str[:10]
    return d

def rep(ref):
    d = json.loads(subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:docs/live/replay.json"], capture_output=True, check=True).stdout)
    return d["window"], d["setups"]

def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")

def grp(tr):
    if not len(tr):
        return {}
    day = tr.groupby("date").r.sum(); dm = tr.groupby("date").r.mean()
    tot = float(tr.r.sum()); bd = day.idxmax()
    top2 = day.nlargest(2).index
    wo = tr[tr.date != bd]; wo2 = tr[~tr.date.isin(top2)]
    return {"trades": len(tr), "total_r": round(tot, 2), "pooled_avg_r": round(float(tr.r.mean()), 4),
            "avg_r_wo_best_day": round(float(wo.r.mean()), 4) if len(wo) else None,
            "best_day_share": round(float(day.max() / tot), 3) if tot > 0 else None,
            "avg_r_wo_top2": round(float(wo2.r.mean()), 4) if len(wo2) else None,
            "day_t": round(tstat(dm.values), 2), "days": int(day.size)}

def evaluate(name, pred, out_tr, flag):
    """pred: DataFrame setup -> pred cols; out_tr: outcome live trades (with madj); flag: bool Series by setup."""
    per = out_tr.groupby("strategy").agg(n_live=("r", "size"), live=("r", "mean"), madj=("madj", "mean"))
    wob = {}
    for s, g in out_tr.groupby("strategy"):
        day = g.groupby("date").r.sum(); w = g[g.date != day.idxmax()]
        wob[s] = w.r.mean() if len(w) else np.nan
    per["live_wo_best"] = pd.Series(wob)
    per = per.join(pred, how="inner")
    per = per[(per.n_live >= 10) & (per.rep_n >= 10)]
    per["flag"] = flag.reindex(per.index).fillna(False).astype(bool)
    F, K = per[per.flag], per[~per.flag]
    trF = out_tr[out_tr.strategy.isin(F.index)]; trK = out_tr[out_tr.strategy.isin(K.index)]
    dd = (trF.groupby("date").r.mean() - trK.groupby("date").r.mean()).dropna()
    ddm = (trF.groupby("date").madj.mean() - trK.groupby("date").madj.mean()).dropna()
    bad = per.live <= 0; good = (per.live > 0) & (per.live_wo_best > 0)
    prec = float(bad[per.flag].mean()) if len(F) else float("nan")
    fd = per[per.flag & good].index.tolist()
    r = {"config": name, "eligible": len(per), "flagged": len(F), "kept": len(K),
         "flag_ew_live": round(float(F.live.mean()), 4) if len(F) else None, "kept_ew_live": round(float(K.live.mean()), 4) if len(K) else None,
         "diff_ew": round(float(F.live.mean() - K.live.mean()), 4) if len(F) and len(K) else None,
         "diff_ew_madj": round(float(F.madj.mean() - K.madj.mean()), 4) if len(F) and len(K) else None,
         "diff_pooled": round(float(trF.r.mean() - trK.r.mean()), 4) if len(trF) and len(trK) else None,
         "paired_day_t": round(tstat(dd.values), 2), "paired_days": int(dd.size), "paired_day_t_madj": round(tstat(ddm.values), 2),
         "flag_group": grp(trF), "kept_group": grp(trK),
         "precision_later_bad": round(prec, 3), "base_rate_bad": round(float(bad.mean()), 3),
         "later_good_n": int(good.sum()), "false_discards": len(fd), "false_discard_share": round(len(fd) / good.sum(), 3) if good.sum() else None,
         "false_discard_names": fd}
    b1 = r["diff_ew"] is not None and r["diff_ew"] <= -0.05 and r["diff_ew_madj"] <= -0.05
    b2 = r["paired_day_t"] <= -2.0
    b3 = bool(r["flag_group"]) and r["flag_group"]["avg_r_wo_best_day"] is not None and r["flag_group"]["avg_r_wo_best_day"] <= 0
    b4 = len(F) > 0 and prec >= r["base_rate_bad"] + 0.15 and (r["false_discard_share"] or 0) <= 0.25
    b5 = len(F) >= 8 and len(K) >= 8
    r["bars"] = {"1_diff": b1, "2_t": b2, "3_wobest": b3, "4_prec_fd": b4, "5_n": b5}
    r["pass"] = all(r["bars"].values())
    r["nominal_only"] = r["pass"] and abs(r["paired_day_t"]) < 2.9
    r["promising_partial"] = b1 and b3 and b4 and b5 and -2.0 < r["paired_day_t"] <= -1.5
    return r, per

def madj(tr):
    m = tr.groupby(["date", "side"]).r.transform("mean")
    tr = tr.copy(); tr["madj"] = tr.r - m
    return tr

def flags(pred, f1q=0.25):
    q = pred.rep_avg.quantile(f1q)
    return {"F1": pred.rep_avg <= q, "F2": (pred.rep_avg <= -0.05) & (pred.rep_n >= 20),
            "F3": (pred.rep_tps > 15) & (pred.rep_avg <= 0)}

def predframe(setups):
    p = pd.DataFrame({k: {"rep_avg": v["avg_r"], "rep_n": v["trades"], "rep_sess": v.get("sessions")} for k, v in setups.items()}).T
    p = p.astype(float); p["rep_tps"] = p.rep_n / p.rep_sess
    return p

def main():
    L = live()
    res, tables = [], []
    # split B: snapshot 09-01..10-21 vs live >= 10-22
    wB, sB = rep("HEAD")
    pB = predframe(sB)
    first = L.groupby("strategy").date.min()
    outB = madj(L[L.date >= "2026-10-22"])
    def run(split, pred, out_tr, note=""):
        el = pred[pred.rep_n >= 10]
        el = el[el.index.isin(out_tr.groupby("strategy").size().loc[lambda s: s >= 10].index)]
        for fn, fl in flags(el).items():
            r, per = evaluate(f"{split}-{fn}", pred, out_tr, fl); r["note"] = note; res.append(r)
            per = per.assign(split=split, flag_name=fn); tables.append(per)
        return el
    run("B", pB, outB, f"replay {wB}; live 2026-10-22..")
    newB = pB[pB.index.isin(first[first > "2026-10-21"].index)]
    run("B-new", newB, outB, "setups whose first live trade > 2026-10-21")
    # split A: weekly 1217 vs live 12-18..12-24 ; plus Live benchmark on live 11-17..12-17
    wA, sA = rep("origin/claude/replay-weekly-1217")
    pA = predframe(sA)
    outA = madj(L[(L.date >= "2026-12-18") & (L.date <= "2026-12-24")])
    run("A", pA, outA, f"replay {wA}; live 12-18..12-24 (5 sessions)")
    e = L[(L.date >= "2026-11-17") & (L.date <= "2026-12-17")]
    pAL = e.groupby("strategy").agg(rep_avg=("r", "mean"), rep_n=("r", "size"), rep_sess=("date", "nunique"))
    pAL["rep_tps"] = pAL.rep_n / pAL.rep_sess
    run("A-LiveBench", pAL, outA, "Live 11-17..12-17 as predictor (benchmark)")
    # descriptive F1 cut variants on B (sensitivity only)
    elB = pB[(pB.rep_n >= 10) & pB.index.isin(outB.groupby("strategy").size().loc[lambda s: s >= 10].index)]
    for q in (0.10, 0.20, 0.33):
        r, _ = evaluate(f"B-F1-q{int(q*100)} (descriptive)", pB, outB, elB.rep_avg <= elB.rep_avg.quantile(q)); res.append(r)
    (OUT / "results.json").write_text(json.dumps({"configs": len(res), "results": res, "missing_sessions_B": int(pB.rep_sess.isna().sum())}, indent=1, default=str))
    pd.concat(tables).to_csv(OUT / "per_setup.csv")
    lines = ["config elig F/K diffEW diffMadj pooled dayT(paired) flagWoBest prec/base FD pass"]
    for r in res:
        fg = r["flag_group"] or {}
        lines.append(f"{r['config']} {r['eligible']} {r['flagged']}/{r['kept']} {r['diff_ew']} {r['diff_ew_madj']} {r['diff_pooled']} {r['paired_day_t']}({r['paired_days']}d) {fg.get('avg_r_wo_best_day')} {r['precision_later_bad']}/{r['base_rate_bad']} {r['false_discards']}/{r['later_good_n']} {r['pass']} {[k for k,v in r['bars'].items() if not v]}")
    (OUT / "summary.txt").write_text("\n".join(lines) + "\n\nEducational only - not financial advice.\n")
    print("\n".join(lines))

if __name__ == "__main__":
    main()
