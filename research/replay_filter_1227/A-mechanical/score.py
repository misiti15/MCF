"""REPLAY-FILTER-1227 swarm A, mechanical flags (PREREG.md F3 + descriptive churn / rare-trigger variants).
Predictor = Session replay per-setup aggregates (git history of docs/live/replay.json); outcome = Live journals
(origin/mcf-data* journal.db, run kind paper, LR8 costs via mcf.costs.with_cost_r), on later DISJOINT sessions.
Cost share and spread are not in the stored replay aggregates -> not testable here (reported).
Never reads bars or the locked block. Educational only - not financial advice."""
from __future__ import annotations
import json, sqlite3, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from mcf.costs import with_cost_r  # noqa
from mcf.research.shadow_calib import BRANCHES  # noqa
OUT = Path(__file__).parent
GIT = "/home/user/MCF"
SNAP_B, SNAP_A = "51d391b033", "62ba876db9"   # 09-01..10-21 snapshot ; 11-17..12-17 weekly


def replay(sha):
    d = json.loads(subprocess.run(["git", "-C", GIT, "show", f"{sha}:docs/live/replay.json"], capture_output=True, check=True).stdout)
    rows = [{"setup": k, "rp_n": v.get("trades", 0), "rp_sess": v.get("sessions"), "rp_avg": v.get("avg_r")} for k, v in d["setups"].items()]
    return pd.DataFrame(rows), d["window"]


def live():
    out = []
    for acct, br in BRANCHES.items():
        try:
            raw = subprocess.run(["git", "-C", GIT, "show", f"origin/{br}:journal.db"], capture_output=True, check=True).stdout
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
                    t["r"] = t["r_multiple"].astype(float); t["account"] = acct
                    out.append(t[["account", "strategy", "side", "date", "r"]])
            con.close()
    L = pd.concat(out, ignore_index=True)
    L["date"] = L["date"].astype(str).str[:10]
    L = L[L.r.notna()]
    return L.rename(columns={"strategy": "setup"})


def tstat(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    return float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if len(x) > 2 and x.std(ddof=1) > 0 else float("nan")


def grp(tr):
    if not len(tr):
        return {}
    day = tr.groupby("date").r.sum(); dm = tr.groupby("date").r.mean()
    tot = float(tr.r.sum()); bd = day.idxmax()
    wob = tr[tr.date != bd].r.mean()
    top2 = day.nlargest(2).index; wo2 = tr[~tr.date.isin(top2)].r.mean()
    return {"trades": len(tr), "total_r": round(tot, 2), "avg_r_pooled": round(float(tr.r.mean()), 4),
            "avg_wo_best_day": round(float(wob), 4), "best_day_share": round(float(day.max() / tot), 2) if tot > 0 else None,
            "avg_wo_top2": round(float(wo2), 4), "day_t": round(tstat(dm.values), 2)}


def score(name, P, Lo, flag, note=""):
    """P: per-setup predictor frame with flag column; Lo: outcome-window live trades (with adj)."""
    per = Lo.groupby("setup").agg(n=("r", "size"), avg=("r", "mean"), adj=("adj", "mean"))
    wob = {}
    for s, g in Lo.groupby("setup"):
        day = g.groupby("date").r.sum(); wob[s] = g[g.date != day.idxmax()].r.mean() if len(day) > 1 else np.nan
    per["wob"] = pd.Series(wob)
    D = P.merge(per, left_on="setup", right_index=True)
    D = D[(D.rp_n >= 10) & (D.n >= 10)].copy()
    D["flag"] = flag(D)
    f, k = D[D.flag], D[~D.flag]
    bad = D.avg <= 0; good = (D.avg > 0) & (D.wob > 0)
    base = float(bad.mean()) if len(D) else np.nan
    prec = float((f.avg <= 0).mean()) if len(f) else np.nan
    fd = D[D.flag & good]
    ft, kt = Lo[Lo.setup.isin(f.setup)], Lo[Lo.setup.isin(k.setup)]
    dd = (ft.groupby("date").r.mean() - kt.groupby("date").r.mean()).dropna()
    r = {"config": name, "note": note, "eligible": len(D), "flagged": len(f), "kept": len(k),
         "flag_avg_eq": round(f.avg.mean(), 4) if len(f) else None, "kept_avg_eq": round(k.avg.mean(), 4),
         "diff_eq": round(f.avg.mean() - k.avg.mean(), 4) if len(f) else None,
         "diff_mktadj": round(f.adj.mean() - k.adj.mean(), 4) if len(f) else None,
         "paired_day_t": round(tstat(dd.values), 2) if len(dd) > 2 else None, "paired_days": len(dd),
         "flag_group": grp(ft), "kept_group": grp(kt),
         "base_rate_bad": round(base, 3), "precision": round(prec, 3) if len(f) else None,
         "later_good": int(good.sum()), "false_discards": int(len(fd)),
         "false_discard_share": round(len(fd) / good.sum(), 3) if good.sum() else None,
         "false_discard_names": fd.setup.tolist(), "flagged_names": f.setup.tolist()}
    fg = r["flag_group"]
    b = [r["diff_eq"] is not None and r["diff_eq"] <= -0.05 and r["diff_mktadj"] <= -0.05,
         r["paired_day_t"] is not None and r["paired_day_t"] <= -2.0,
         bool(fg) and fg["avg_wo_best_day"] <= 0,
         r["precision"] is not None and prec >= base + 0.15 and (r["false_discard_share"] or 0) <= 0.25,
         len(f) >= 8 and len(k) >= 8]
    r["bars"] = b
    r["verdict"] = "PASS" if all(b) else ("PROMISING-ish" if b[0] and b[2] and b[3] and r["paired_day_t"] is not None and -2 < r["paired_day_t"] <= -1.5 else "FAIL")
    return r


def mkt_adj(Lo):
    Lo = Lo.copy()
    Lo["dir"] = np.sign(pd.to_numeric(Lo.side, errors="coerce"))
    Lo["adj"] = Lo.r - Lo.groupby(["date", "dir"]).r.transform("mean")
    return Lo


def main():
    L = live()
    first = L.groupby("setup").date.min()
    res = []
    F3 = lambda D: (D.rp_n / D.rp_sess > 15) & (D.rp_avg <= 0)
    CH = lambda D: (D.rp_n / D.rp_sess > 15)
    def RARE(D):
        tps = D.rp_n / D.rp_sess
        return tps <= tps.quantile(0.25)
    # split B
    PB, wB = replay(SNAP_B)
    miss = int(PB.rp_sess.isna().sum())
    LoB = mkt_adj(L[L.date >= "2026-10-22"])
    newB = PB[PB.setup.map(first).fillna("9999") > "2026-10-21"]
    for nm, P in (("B", PB), ("B-new", newB)):
        for fn, f, note in (("F3", F3, "prereg"), ("churn>15", CH, "descriptive"), ("rare-bottomQ-trades/sess", RARE, "descriptive")):
            res.append(score(f"{nm}:{fn}", P.dropna(subset=["rp_sess"]), LoB, f, note))
    # split A
    PA, wA = replay(SNAP_A)
    LoA = mkt_adj(L[(L.date >= "2026-12-18") & (L.date <= "2026-12-24")])
    for fn, f, note in (("F3", F3, "prereg"), ("churn>15", CH, "descriptive"), ("rare-bottomQ-trades/sess", RARE, "descriptive")):
        res.append(score(f"A:{fn}", PA.dropna(subset=["rp_sess"]), LoA, f, note))
    # split A live benchmark (Live record 11-17..12-17)
    E = L[(L.date >= "2026-11-17") & (L.date <= "2026-12-17")]
    PL = E.groupby("setup").agg(rp_n=("r", "size"), rp_sess=("date", "nunique"), rp_avg=("r", "mean")).reset_index()
    for fn, f, note in (("F3", F3, "Live benchmark"), ("churn>15", CH, "Live benchmark"), ("rare-bottomQ-trades/sess", RARE, "Live benchmark")):
        res.append(score(f"A-LIVEBENCH:{fn}", PL, LoA, f, note))
    meta = {"replay_B_window": wB, "replay_A_window": wA, "replay_B_setups": len(PB), "B_missing_sessions": miss,
            "B_new_in_replay": len(newB), "live_trades_total": len(L), "live_last_date": L.date.max(),
            "not_testable": "cost share and spread: not stored in replay aggregates (per-setup trades/sessions/avg R only)"}
    (OUT / "results.json").write_text(json.dumps({"meta": meta, "results": res}, indent=1, default=str))
    print(json.dumps(meta))
    for r in res:
        print(r["config"], r["eligible"], r["flagged"], r["kept"], r["diff_eq"], r["diff_mktadj"], r["paired_day_t"],
              r["precision"], r["base_rate_bad"], r["false_discards"], r["later_good"], r["flag_group"].get("avg_wo_best_day") if r["flag_group"] else None, r["bars"], r["verdict"])


if __name__ == "__main__":
    main()
